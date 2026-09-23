"""Bind blueprint records to the Council evidence layer.

This is the wiring `docs/architecture.md` section 2.3 assumes and that Phase 1
did not have: before this module, `git grep council -- src/brahma/` returned
nothing, so the reasoning core and the evidence layer of section 2.4 were two
disconnected halves.

The adapter reads citations that a blueprint record *declares* -- its
``claim_ids`` and ``source_ids`` -- and resolves them against a
:class:`src.council.evidence.EvidenceIndex`. It does four things and refuses a
fifth:

* It reports every record's :class:`CitationStatus` explicitly, so an
  **unsourced record is never indistinguishable from a sourced one**. A record
  that declares nothing is ``UNSOURCED``; it is not omitted, not defaulted to
  ``SOURCED``, and not silently dropped from the report.
* It reports citations that name an identifier the index does not contain as
  ``DANGLING``. A dangling citation is strictly worse than no citation and is
  never counted as support.
* It computes the evidence state a record is *entitled to* from its resolved
  citations (:func:`evidence_backed_state`), which is ``SPECULATIVE`` whenever
  the record cites nothing, cites something missing, or cites a claim under an
  open contradiction.
* It names records whose asserted ``evidence_state`` outruns that entitlement
  (:func:`state_overreach`), which is the check
  `validation/phase1-status.md` records as missing on the feasibility gate.
* It never infers a citation. **Nothing here reads a statement, rationale,
  name, description or any other free-text field to derive an identifier or a
  binding.** A record whose ``statement`` contains the characters
  ``SRC:WAT:PNA:PERIODIC:v1`` cites nothing. The only citation is a declared,
  validated identifier in a declared citation field.

A cited ``SRC:`` identifier is a structural label. It is **not** proof that the
source exists, that it was retrieved, that its bytes were hashed, or that the
publisher was authenticated. Resolving one against the index proves only that
somebody registered a record under that name. What is known about a source is
carried by :class:`src.council.evidence.SourceAttestation`, and this module
keeps the two apart: :attr:`RecordCitation.resolved_source_ids` is a mapping
result, while :attr:`RecordCitation.attested_source_ids` is the subset whose
attestation is better than ``IDENTIFIER_ONLY``. A record can be fully
``SOURCED`` with zero attested sources, and the report says so.

Record shapes
-------------
Citation fields are read defensively. A record type that does not carry
``claim_ids``/``source_ids`` at all (the Phase 1 shape before the R3 ledgers)
declares no citations, and is therefore reported ``UNSOURCED`` -- the
conservative reading, and the correct one. A record that *does* carry the
field must carry a sequence of valid identifiers: a bare string, a malformed
identifier or a duplicate raises rather than being coerced into a citation the
caller did not write.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Iterable, Sequence

from src.council.evidence import EvidenceGrade, EvidenceIndex
from src.council.identifiers import identifier_tuple

from .schemas import EvidenceState


#: Grades a claim can hold, mapped onto the blueprint's evidence states.
_GRADE_TO_STATE = {
    EvidenceGrade.DEMONSTRATED: EvidenceState.DEMONSTRATED,
    EvidenceGrade.ENGINEERING_FEASIBLE: EvidenceState.ENGINEERING_FEASIBLE,
    EvidenceGrade.FRONTIER: EvidenceState.FRONTIER,
    EvidenceGrade.SPECULATIVE: EvidenceState.SPECULATIVE,
}

#: Conservative ordering: larger is weaker, so ``max`` picks the weakest.
_STATE_ORDER = {
    EvidenceState.DEMONSTRATED: 0,
    EvidenceState.ENGINEERING_FEASIBLE: 1,
    EvidenceState.FRONTIER: 2,
    EvidenceState.SPECULATIVE: 3,
}

#: A contradiction blocks unless it was explicitly settled. An unrecognized
#: status blocks too: an unreadable resolution is not a resolution.
_SETTLED_STATUSES = frozenset({"RESOLVED", "REJECTED"})


class CitationStatus(str, Enum):
    """How a blueprint record stands in relation to the evidence index."""

    #: The record declares no source citation at all.
    UNSOURCED = "UNSOURCED"
    #: The record cites at least one identifier the index does not contain.
    DANGLING = "DANGLING"
    #: Every declared citation resolves to a record in the index.
    SOURCED = "SOURCED"


def _declared_ids(record: Any, field_name: str, prefix: str) -> tuple[str, ...]:
    """Read one citation field, or ``()`` when the record does not carry it."""
    if not hasattr(record, field_name):
        return ()
    raw = getattr(record, field_name)
    if raw is None:
        return ()
    return identifier_tuple(raw, prefix, field_name)


def _record_identity(record: Any) -> str:
    """The record's own ledger identifier, or a marker when it has none.

    The marker is not an identifier and deliberately does not parse as one:
    a record without a registered identity must never be addressable as
    though it had one.
    """
    for attribute in ("assumption_id", "contradiction_id", "pathway_id", "node_id"):
        value = getattr(record, attribute, None)
        if isinstance(value, str) and value:
            return value
    return "<unregistered>"


def _resolution_status(record: Any) -> str:
    raw = getattr(record, "resolution_status", "OPEN")
    value = getattr(raw, "value", raw)
    if not isinstance(value, str):
        raise ValueError(
            "resolution_status must be a string or an enum with a string value"
        )
    return value.strip().upper()


def is_settled(record: Any) -> bool:
    """True only for a contradiction explicitly marked RESOLVED or REJECTED."""
    return _resolution_status(record) in _SETTLED_STATUSES


@dataclass(frozen=True)
class RecordCitation:
    """What one blueprint record cites, and what resolved."""

    record_identity: str
    kind: str
    status: CitationStatus
    declared_claim_ids: tuple[str, ...] = ()
    declared_source_ids: tuple[str, ...] = ()
    missing_claim_ids: tuple[str, ...] = ()
    missing_source_ids: tuple[str, ...] = ()
    attested_source_ids: tuple[str, ...] = ()

    @property
    def is_sourced(self) -> bool:
        """True only when every declared citation resolved and at least one exists."""
        return self.status is CitationStatus.SOURCED

    @property
    def resolved_source_ids(self) -> tuple[str, ...]:
        """Declared sources that exist in the index. Mapping only, not attestation."""
        missing = set(self.missing_source_ids)
        return tuple(s for s in self.declared_source_ids if s not in missing)


@dataclass(frozen=True)
class BlueprintEvidenceReport:
    """The audit of one blueprint against one evidence index."""

    citations: tuple[RecordCitation, ...] = ()
    contested_claim_ids: tuple[str, ...] = ()
    overreaching_pathways: tuple[tuple[str, EvidenceState, EvidenceState], ...] = ()
    index_attached: bool = False

    def by_status(self, status: CitationStatus) -> tuple[RecordCitation, ...]:
        return tuple(c for c in self.citations if c.status is status)

    def unsourced_identities(self) -> tuple[str, ...]:
        return tuple(c.record_identity for c in self.by_status(CitationStatus.UNSOURCED))

    def dangling_identities(self) -> tuple[str, ...]:
        return tuple(c.record_identity for c in self.by_status(CitationStatus.DANGLING))

    def sourced_identities(self) -> tuple[str, ...]:
        return tuple(c.record_identity for c in self.by_status(CitationStatus.SOURCED))

    def attested_source_ids(self) -> tuple[str, ...]:
        seen: set[str] = set()
        for citation in self.citations:
            seen.update(citation.attested_source_ids)
        return tuple(sorted(seen))

    def cited_source_ids(self) -> tuple[str, ...]:
        """Every source id named by any record. Structural labels only."""
        seen: set[str] = set()
        for citation in self.citations:
            seen.update(citation.declared_source_ids)
        return tuple(sorted(seen))

    def missing_knowledge_entries(self) -> tuple[str, ...]:
        """Human-readable gaps, suitable for a blueprint's missing_knowledge list.

        Every unsourced and every dangling record produces an entry. Nothing is
        summarized away: a caller reading the blueprint alone still sees which
        record rests on nothing.
        """
        entries: list[str] = []
        if not self.index_attached:
            entries.append(
                "Evidence index for blueprint claims (no Council evidence index "
                "attached; every record is unsourced by construction)"
            )
        for citation in self.by_status(CitationStatus.UNSOURCED):
            entries.append(
                f"Source citations for unsourced {citation.kind} "
                f"{citation.record_identity}"
            )
        for citation in self.by_status(CitationStatus.DANGLING):
            missing = ", ".join(
                (*citation.missing_claim_ids, *citation.missing_source_ids)
            )
            entries.append(
                f"Evidence records for dangling citations on {citation.kind} "
                f"{citation.record_identity}: {missing}"
            )
        for claim_id in self.contested_claim_ids:
            entries.append(
                f"Resolution of the open contradiction over claim {claim_id}"
            )
        for pathway_id, asserted, entitled in self.overreaching_pathways:
            entries.append(
                f"Evidence for pathway {pathway_id} asserting {asserted.value} "
                f"while its citations support only {entitled.value}"
            )
        return tuple(entries)

    def summary(self) -> dict[str, Any]:
        return {
            "index_attached": self.index_attached,
            "record_count": len(self.citations),
            "sourced": self.sourced_identities(),
            "unsourced": self.unsourced_identities(),
            "dangling": self.dangling_identities(),
            "cited_source_ids": self.cited_source_ids(),
            "attested_source_ids": self.attested_source_ids(),
            "contested_claim_ids": self.contested_claim_ids,
            "overreaching_pathways": tuple(
                (pid, asserted.value, entitled.value)
                for pid, asserted, entitled in self.overreaching_pathways
            ),
        }


def cite(record: Any, index: EvidenceIndex | None, *, kind: str) -> RecordCitation:
    """Resolve one record's declared citations against ``index``.

    With no index, every declared citation is unresolvable, so a record that
    declares anything is ``DANGLING`` and a record that declares nothing is
    ``UNSOURCED``. Neither is ever ``SOURCED``: without an index there is
    nothing to have sourced it against.
    """
    declared_claims = _declared_ids(record, "claim_ids", "CLM")
    declared_sources = _declared_ids(record, "source_ids", "SRC")
    # R3 contradictions carry resolution sources separately. They are checked
    # for dangling references but never make the contradiction itself sourced,
    # which agrees with R3's own `is_sourced`.
    resolution_sources = _declared_ids(record, "resolution_source_ids", "SRC")

    if index is None:
        missing_claims = declared_claims
        missing_sources = tuple(
            sorted(set(declared_sources) | set(resolution_sources))
        )
        attested: tuple[str, ...] = ()
    else:
        missing_claims = tuple(
            c for c in declared_claims if not index.has_claim(c)
        )
        missing_sources = tuple(
            sorted(
                s
                for s in set(declared_sources) | set(resolution_sources)
                if not index.has_source(s)
            )
        )
        attested = tuple(
            sorted(
                s
                for s in declared_sources
                if index.has_source(s) and not index.source(s).is_identifier_only
            )
        )

    if missing_claims or missing_sources:
        status = CitationStatus.DANGLING
    elif declared_sources:
        status = CitationStatus.SOURCED
    else:
        status = CitationStatus.UNSOURCED

    return RecordCitation(
        record_identity=_record_identity(record),
        kind=kind,
        status=status,
        declared_claim_ids=declared_claims,
        declared_source_ids=declared_sources,
        missing_claim_ids=missing_claims,
        missing_source_ids=missing_sources,
        attested_source_ids=attested,
    )


def evidence_backed_state(
    record: Any,
    index: EvidenceIndex | None,
    *,
    contested_claim_ids: Iterable[str] = (),
) -> EvidenceState:
    """The strongest evidence state a record's citations actually support.

    ``SPECULATIVE`` whenever the record cites no claim, cites a claim or source
    the index does not contain, or cites a claim that an open contradiction
    names. Otherwise the most conservative state among the cited claims'
    grades. Absence of evidence never reads as evidence.
    """
    citation = cite(record, index, kind="record")
    # With no index attached, every declared citation is unresolvable, so a
    # record that cites anything is already DANGLING here and one that cites
    # nothing falls through to the next guard. Either way ``index.claim`` below
    # is unreachable without an index; there is deliberately no second
    # index-is-None branch saying the same thing in different words.
    if citation.status is CitationStatus.DANGLING:
        return EvidenceState.SPECULATIVE
    if not citation.declared_claim_ids:
        return EvidenceState.SPECULATIVE
    contested = set(contested_claim_ids)
    if contested & set(citation.declared_claim_ids):
        return EvidenceState.SPECULATIVE
    states = [
        _GRADE_TO_STATE[index.claim(c).grade] for c in citation.declared_claim_ids
    ]
    return max(states, key=lambda state: _STATE_ORDER[state])


def state_overreach(
    pathways: Sequence[Any],
    index: EvidenceIndex | None,
    *,
    contested_claim_ids: Iterable[str] = (),
) -> tuple[tuple[str, EvidenceState, EvidenceState], ...]:
    """Pathways whose asserted state is stronger than their citations support.

    Returns ``(pathway_id, asserted, entitled)`` for each. This does not mutate
    the pathway: the assertion stays visible next to what backs it, rather than
    being quietly downgraded.
    """
    contested = tuple(contested_claim_ids)
    findings: list[tuple[str, EvidenceState, EvidenceState]] = []
    for pathway in pathways:
        asserted = getattr(pathway, "evidence_state", None)
        if not isinstance(asserted, EvidenceState):
            continue
        entitled = evidence_backed_state(
            pathway, index, contested_claim_ids=contested
        )
        if _STATE_ORDER[asserted] < _STATE_ORDER[entitled]:
            findings.append((_record_identity(pathway), asserted, entitled))
    return tuple(findings)


def contested_claim_ids(contradictions: Iterable[Any]) -> tuple[str, ...]:
    """Claim ids named by a contradiction that is not explicitly settled."""
    contested: set[str] = set()
    for record in contradictions:
        if is_settled(record):
            continue
        contested.update(_declared_ids(record, "claim_ids", "CLM"))
    return tuple(sorted(contested))


def audit_blueprint_evidence(
    blueprint: Any, index: EvidenceIndex | None = None
) -> BlueprintEvidenceReport:
    """Audit every citing record on a blueprint against the evidence index."""
    citations: list[RecordCitation] = []
    for assumption in getattr(blueprint, "assumptions", ()):
        citations.append(cite(assumption, index, kind="assumption"))
    for contradiction in getattr(blueprint, "contradictions", ()):
        citations.append(cite(contradiction, index, kind="contradiction"))
    pathways = tuple(getattr(blueprint, "pathways", ()))
    for pathway in pathways:
        citations.append(cite(pathway, index, kind="pathway"))
    contested = contested_claim_ids(getattr(blueprint, "contradictions", ()))
    return BlueprintEvidenceReport(
        citations=tuple(citations),
        contested_claim_ids=contested,
        overreaching_pathways=state_overreach(
            pathways, index, contested_claim_ids=contested
        ),
        index_attached=index is not None,
    )
