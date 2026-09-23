"""Council evidence layer: claims, sources, and the support edges between them.

This is the store behind `docs/architecture.md` section 2.4 ("uncertainty,
provenance, and evidence class"). Section 2.3's Brahma reasoning core consumes
it through `src/brahma/evidence_adapter.py`; nothing here imports Brahma, so
the dependency runs one way only.

Three properties are load-bearing and are enforced by construction:

1. **A source identifier is a structural label, not proof of anything.**
   ``SRC:WAT:PNA:PERIODIC:v1`` parsing successfully says the string is well
   formed. It does **not** say the source exists, that it was retrieved, that
   its bytes were hashed, or that the publisher was authenticated. What is
   actually known about a source is carried only by
   :class:`SourceAttestation`, which defaults to
   :attr:`SourceAttestation.IDENTIFIER_ONLY` -- "we have a name for this and
   nothing more". The repository's distinction between a *source id mapping*
   and an *authenticated publisher body* survives here as the difference
   between ``IDENTIFIER_ONLY`` and ``RETRIEVAL_AUTHENTICATED``, and
   :meth:`EvidenceIndex.authenticated_source_ids` is deliberately a different
   method from :meth:`EvidenceIndex.source_ids` so a caller cannot conflate
   them by accident.

2. **No promotion from unstructured text.** Nothing in this module reads a
   claim's ``statement``, a source's ``citation``, or any other free-text field
   to infer an identifier, a binding, a scope, or a grade. A citation exists
   only when a caller wrote a :class:`SupportEdge` naming both endpoints by
   validated identifier. A statement that happens to contain the characters
   ``SRC:X:v1`` binds nothing.

3. **Absence of evidence is never evidence.** A claim with no support edge
   cannot hold a grade above ``SPECULATIVE``; the index rejects the promotion
   rather than downgrading it silently. ``DEMONSTRATED`` additionally requires
   direct observation, two distinct sources, and at least one source whose
   attestation is better than ``IDENTIFIER_ONLY`` -- a set of bare labels
   cannot manufacture a demonstrated claim.

Identifier grammar is shared with the Phase 1 ledgers; see
``src/council/identifiers.py``.

``EvidenceRecord`` and ``ClaimLedger`` below are the original Phase 1 records.
They are retained unchanged for existing callers and are **not** validated:
their ``claim`` and ``source`` fields are free text. New code should use
:class:`SourceRecord`, :class:`ClaimRecord`, :class:`SupportEdge` and
:class:`EvidenceIndex`, which are.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from enum import Enum
import re
from typing import Any, Iterable

from .identifiers import identifier_tuple, parse_identifier


class EvidenceGrade(str, Enum):
    DEMONSTRATED = "demonstrated"
    ENGINEERING_FEASIBLE = "engineering_feasible"
    FRONTIER = "frontier"
    SPECULATIVE = "speculative"


# ---------------------------------------------------------------------------
# Legacy Phase 1 records (unvalidated free text). Retained for compatibility.
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class EvidenceRecord:
    """Original free-text evidence record. Unvalidated; prefer the typed records."""

    claim: str
    source: str
    source_type: str
    grade: EvidenceGrade
    independently_corrobated: bool = False
    notes: str = ""


@dataclass
class ClaimLedger:
    """Original free-text ledger. Unvalidated; prefer :class:`EvidenceIndex`."""

    records: list[EvidenceRecord] = field(default_factory=list)

    def add(self, record: EvidenceRecord) -> None:
        self.records.append(record)

    def claims_without_sources(self) -> list[str]:
        return [r.claim for r in self.records if not r.source.strip()]

    def frontier_or_speculative(self) -> list[EvidenceRecord]:
        return [r for r in self.records if r.grade in {EvidenceGrade.FRONTIER, EvidenceGrade.SPECULATIVE}]

    def verification_summary(self) -> dict:
        total = len(self.records)
        corroborated = sum(r.independently_corrobated for r in self.records)
        return {
            "total_claim_records": total,
            "independently_corrobated": corroborated,
            "corroboration_fraction": (corroborated / total) if total else 0.0,
            "missing_sources": self.claims_without_sources(),
            "frontier_or_speculative_count": len(self.frontier_or_speculative()),
        }


# ---------------------------------------------------------------------------
# Typed evidence records
# ---------------------------------------------------------------------------


class EvidenceModality(str, Enum):
    """What a cited item contributes -- never how persuasive it sounds."""

    SOURCE_REPORT = "source_report"
    OBSERVATION = "observation"
    CALCULATION = "calculation"
    MODEL_INFERENCE = "model_inference"
    EXTRAPOLATION = "extrapolation"
    SPECULATION = "speculation"


#: Modalities that can support a promotion at all. ``SPECULATION`` cannot:
#: citing a guess is not citing evidence.
SUBSTANTIVE_MODALITIES = frozenset(
    m for m in EvidenceModality if m is not EvidenceModality.SPECULATION
)


class SourceAttestation(str, Enum):
    """How much is actually known about a source, independent of its id.

    The ordering is strict and is the only place a "strength" is asserted about
    a source. It describes custody of bytes, not correctness of content: a
    ``RETRIEVAL_AUTHENTICATED`` source may still be wrong.
    """

    #: We have a well-formed identifier and a citation string. Nothing more.
    #: This is the default and the only level a curator can assert unaided.
    IDENTIFIER_ONLY = "identifier_only"
    #: A digest of the retrieved bytes was recorded.
    CONTENT_HASH_RECORDED = "content_hash_recorded"
    #: The retrieval itself was authenticated against the publisher.
    RETRIEVAL_AUTHENTICATED = "retrieval_authenticated"


_ATTESTATION_RANK = {
    SourceAttestation.IDENTIFIER_ONLY: 0,
    SourceAttestation.CONTENT_HASH_RECORDED: 1,
    SourceAttestation.RETRIEVAL_AUTHENTICATED: 2,
}

_SHA256 = re.compile(r"[0-9a-f]{64}")


def _nonblank(value: Any, field_name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must be a nonblank string")
    return value.strip()


def _optional_text(value: Any, field_name: str) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be a string")
    return value.strip()


def _enum(value: Any, enum_cls: type, field_name: str):
    if isinstance(value, enum_cls):
        return value
    try:
        return enum_cls(value)
    except (TypeError, ValueError) as exc:
        allowed = ", ".join(member.value for member in enum_cls)
        raise ValueError(f"{field_name} must be one of {allowed}; got {value!r}") from exc


@dataclass(frozen=True)
class SourceRecord:
    """A named source. The name proves nothing; :attr:`attestation` is the claim."""

    source_id: str
    citation: str
    locator: str = ""
    attestation: SourceAttestation | str = SourceAttestation.IDENTIFIER_ONLY
    content_sha256: str | None = None
    retrieved_at: str = ""
    notes: str = ""

    def __post_init__(self) -> None:
        object.__setattr__(
            self, "source_id", parse_identifier(self.source_id, "SRC", "source_id")
        )
        object.__setattr__(self, "citation", _nonblank(self.citation, "citation"))
        object.__setattr__(self, "locator", _optional_text(self.locator, "locator"))
        object.__setattr__(self, "notes", _optional_text(self.notes, "notes"))
        attestation = _enum(self.attestation, SourceAttestation, "attestation")
        object.__setattr__(self, "attestation", attestation)

        if self.content_sha256 is not None:
            if not isinstance(self.content_sha256, str) or not _SHA256.fullmatch(
                self.content_sha256
            ):
                raise ValueError(
                    "content_sha256 must be 64 lowercase hexadecimal characters"
                )
        retrieved_at = _optional_text(self.retrieved_at, "retrieved_at")
        if retrieved_at:
            try:
                parsed = date.fromisoformat(retrieved_at)
            except ValueError as exc:
                raise ValueError("retrieved_at must be an ISO YYYY-MM-DD date") from exc
            if parsed.isoformat() != retrieved_at or parsed > date.today():
                raise ValueError(
                    "retrieved_at must be a canonical date that is not in the future"
                )
        object.__setattr__(self, "retrieved_at", retrieved_at)

        # An attestation must not outrun, or fall short of, what is recorded.
        # Both directions matter: a source that silently carries a digest while
        # declaring IDENTIFIER_ONLY reads weaker than it is, and one that
        # declares a digest it does not have reads stronger than it is.
        if attestation is SourceAttestation.IDENTIFIER_ONLY:
            if self.content_sha256 is not None or retrieved_at:
                raise ValueError(
                    "IDENTIFIER_ONLY source must not carry content_sha256 or "
                    "retrieved_at; declare the attestation it actually has"
                )
        else:
            if self.content_sha256 is None:
                raise ValueError(
                    f"{attestation.value} source requires content_sha256"
                )
            if not retrieved_at:
                raise ValueError(f"{attestation.value} source requires retrieved_at")

    @property
    def attestation_rank(self) -> int:
        return _ATTESTATION_RANK[self.attestation]

    @property
    def is_identifier_only(self) -> bool:
        """True when nothing beyond a name and citation string is known."""
        return self.attestation is SourceAttestation.IDENTIFIER_ONLY


@dataclass(frozen=True)
class ClaimRecord:
    """A `CLM:` claim. Its grade is checked against its support by the index."""

    claim_id: str
    statement: str
    grade: EvidenceGrade | str = EvidenceGrade.SPECULATIVE
    falsification_criteria: str = ""
    notes: str = ""

    def __post_init__(self) -> None:
        object.__setattr__(
            self, "claim_id", parse_identifier(self.claim_id, "CLM", "claim_id")
        )
        object.__setattr__(self, "statement", _nonblank(self.statement, "statement"))
        grade = _enum(self.grade, EvidenceGrade, "grade")
        object.__setattr__(self, "grade", grade)
        criteria = _optional_text(
            self.falsification_criteria, "falsification_criteria"
        )
        if grade is not EvidenceGrade.SPECULATIVE and not criteria:
            raise ValueError(
                f"promoted claim {self.claim_id} requires nonblank falsification_criteria"
            )
        object.__setattr__(self, "falsification_criteria", criteria)
        object.__setattr__(self, "notes", _optional_text(self.notes, "notes"))
        # Deliberately absent: any reading of `statement` to infer a scope, a
        # subject, an identifier, or a binding. See module docstring, rule 2.

    @property
    def is_promoted(self) -> bool:
        return self.grade is not EvidenceGrade.SPECULATIVE


@dataclass(frozen=True)
class SupportEdge:
    """The only way a claim ever cites a source.

    The edge is keyed by ``(claim_id, source_id, modality)``. It carries no
    identifier of its own: an edge that had one could drift out of agreement
    with the endpoints it names, and keeping the two in sync is a bug surface
    with no corresponding benefit.
    """

    claim_id: str
    source_id: str
    modality: EvidenceModality | str = EvidenceModality.SOURCE_REPORT
    notes: str = ""

    def __post_init__(self) -> None:
        object.__setattr__(
            self, "claim_id", parse_identifier(self.claim_id, "CLM", "claim_id")
        )
        object.__setattr__(
            self, "source_id", parse_identifier(self.source_id, "SRC", "source_id")
        )
        object.__setattr__(
            self, "modality", _enum(self.modality, EvidenceModality, "modality")
        )
        object.__setattr__(self, "notes", _optional_text(self.notes, "notes"))

    @property
    def key(self) -> tuple[str, str, str]:
        return (self.claim_id, self.source_id, self.modality.value)

    @property
    def is_substantive(self) -> bool:
        return self.modality in SUBSTANTIVE_MODALITIES


class EvidenceIndex:
    """A validated, immutable store of sources, claims and support edges.

    Construction validates the whole graph. There is no partially-valid index
    and no mutator: a caller builds a replacement instead, so an index that
    exists is one that passed every rule below.
    """

    __slots__ = ("_sources", "_claims", "_edges")

    def __init__(
        self,
        sources: Iterable[SourceRecord] = (),
        claims: Iterable[ClaimRecord] = (),
        edges: Iterable[SupportEdge] = (),
    ) -> None:
        source_tuple = tuple(sources)
        claim_tuple = tuple(claims)
        edge_tuple = tuple(edges)
        for item, expected in (
            (source_tuple, SourceRecord),
            (claim_tuple, ClaimRecord),
            (edge_tuple, SupportEdge),
        ):
            for record in item:
                if not isinstance(record, expected):
                    raise ValueError(
                        f"index entries must be {expected.__name__} records; "
                        f"got {type(record).__name__}"
                    )

        by_source: dict[str, SourceRecord] = {}
        for record in source_tuple:
            if record.source_id in by_source:
                raise ValueError(f"duplicate source_id: {record.source_id}")
            by_source[record.source_id] = record
        by_claim: dict[str, ClaimRecord] = {}
        for record in claim_tuple:
            if record.claim_id in by_claim:
                raise ValueError(f"duplicate claim_id: {record.claim_id}")
            by_claim[record.claim_id] = record

        seen_edges: set[tuple[str, str, str]] = set()
        for edge in edge_tuple:
            if edge.key in seen_edges:
                raise ValueError(
                    f"duplicate support edge {edge.claim_id} -> {edge.source_id} "
                    f"({edge.modality.value})"
                )
            seen_edges.add(edge.key)
            if edge.claim_id not in by_claim:
                raise ValueError(
                    f"support edge references unknown claim {edge.claim_id}"
                )
            if edge.source_id not in by_source:
                raise ValueError(
                    f"support edge references unknown source {edge.source_id}"
                )

        self._sources = by_source
        self._claims = by_claim
        self._edges = edge_tuple

        self._validate_grades()

    # -- grade rules ------------------------------------------------------

    def _validate_grades(self) -> None:
        for claim in self._claims.values():
            if not claim.is_promoted:
                continue
            substantive = self.substantive_edges(claim.claim_id)
            if not substantive:
                raise ValueError(
                    f"claim {claim.claim_id} is graded {claim.grade.value} with no "
                    "substantive support; absence of evidence is not evidence"
                )
            modalities = {edge.modality for edge in substantive}
            distinct_sources = {edge.source_id for edge in substantive}
            if claim.grade is EvidenceGrade.DEMONSTRATED:
                if EvidenceModality.OBSERVATION not in modalities:
                    raise ValueError(
                        f"demonstrated claim {claim.claim_id} requires direct "
                        "observation; model inference cannot become demonstrated"
                    )
                if len(distinct_sources) < 2:
                    raise ValueError(
                        f"demonstrated claim {claim.claim_id} requires at least two "
                        "distinct sources"
                    )
                if not any(
                    not self._sources[edge.source_id].is_identifier_only
                    for edge in substantive
                ):
                    raise ValueError(
                        f"demonstrated claim {claim.claim_id} rests only on "
                        "IDENTIFIER_ONLY sources; a set of labels is not a "
                        "demonstration"
                    )
            elif claim.grade is EvidenceGrade.ENGINEERING_FEASIBLE:
                required = {EvidenceModality.OBSERVATION, EvidenceModality.CALCULATION}
                if not required.issubset(modalities):
                    raise ValueError(
                        f"engineering-feasible claim {claim.claim_id} requires both "
                        "observation and calculation support"
                    )
                if len(distinct_sources) < 2:
                    raise ValueError(
                        f"engineering-feasible claim {claim.claim_id} requires at "
                        "least two distinct sources"
                    )

    # -- lookups ----------------------------------------------------------

    @property
    def sources(self) -> tuple[SourceRecord, ...]:
        return tuple(self._sources.values())

    @property
    def claims(self) -> tuple[ClaimRecord, ...]:
        return tuple(self._claims.values())

    @property
    def edges(self) -> tuple[SupportEdge, ...]:
        return self._edges

    def has_source(self, source_id: str) -> bool:
        return parse_identifier(source_id, "SRC", "source_id") in self._sources

    def has_claim(self, claim_id: str) -> bool:
        return parse_identifier(claim_id, "CLM", "claim_id") in self._claims

    def source(self, source_id: str) -> SourceRecord:
        return self._sources[parse_identifier(source_id, "SRC", "source_id")]

    def claim(self, claim_id: str) -> ClaimRecord:
        return self._claims[parse_identifier(claim_id, "CLM", "claim_id")]

    def source_ids(self) -> tuple[str, ...]:
        """Every source id in the index. Structural labels only."""
        return tuple(sorted(self._sources))

    def authenticated_source_ids(self) -> tuple[str, ...]:
        """Only sources whose attestation is better than ``IDENTIFIER_ONLY``.

        Deliberately a separate method from :meth:`source_ids`: a caller that
        wants authenticated sources has to ask for them by name.
        """
        return tuple(
            sorted(
                source_id
                for source_id, record in self._sources.items()
                if not record.is_identifier_only
            )
        )

    def edges_for(self, claim_id: str) -> tuple[SupportEdge, ...]:
        wanted = parse_identifier(claim_id, "CLM", "claim_id")
        return tuple(edge for edge in self._edges if edge.claim_id == wanted)

    def substantive_edges(self, claim_id: str) -> tuple[SupportEdge, ...]:
        return tuple(edge for edge in self.edges_for(claim_id) if edge.is_substantive)

    def unsupported_claim_ids(self) -> tuple[str, ...]:
        """Claims with no substantive support edge, at any grade."""
        return tuple(
            sorted(
                claim_id
                for claim_id in self._claims
                if not self.substantive_edges(claim_id)
            )
        )

    def unattested_source_ids(self) -> tuple[str, ...]:
        """Sources that are a name and nothing more."""
        return tuple(
            sorted(
                source_id
                for source_id, record in self._sources.items()
                if record.is_identifier_only
            )
        )

    def evidence_summary(self) -> dict[str, Any]:
        return {
            "source_count": len(self._sources),
            "claim_count": len(self._claims),
            "support_edge_count": len(self._edges),
            "unsupported_claim_ids": self.unsupported_claim_ids(),
            "unattested_source_ids": self.unattested_source_ids(),
            "authenticated_source_ids": self.authenticated_source_ids(),
            "promoted_claim_ids": tuple(
                sorted(c.claim_id for c in self._claims.values() if c.is_promoted)
            ),
        }


def source_ids_of(values: Any, field_name: str = "source_ids") -> tuple[str, ...]:
    """Validate a caller-supplied sequence of `SRC:` identifiers."""
    return identifier_tuple(values, "SRC", field_name)


def claim_ids_of(values: Any, field_name: str = "claim_ids") -> tuple[str, ...]:
    """Validate a caller-supplied sequence of `CLM:` identifiers."""
    return identifier_tuple(values, "CLM", field_name)
