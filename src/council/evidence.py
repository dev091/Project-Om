"""Fail-closed claim-to-source evidence contracts.

The records in this module describe provenance and epistemic status. They do
not infer a pathway, turn agreement into evidence, or attach an uncalibrated
numeric confidence to a claim.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from enum import Enum
from hashlib import sha256
import re
from typing import Iterable

from src.brahma.schemas import ContradictionRecord, ResearchAssumption


_ID_SEGMENT = r"[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?"
_IDENTIFIER = re.compile(rf"^[A-Z][A-Z0-9_]*:{_ID_SEGMENT}(?::{_ID_SEGMENT})*$")


def _nonblank(value: str, field_name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must be a nonblank string")
    return value.strip()


def validate_identifier(value: str, prefix: str, field_name: str | None = None) -> str:
    """Return a normalized identifier or raise for an unstable/invalid one."""

    name = field_name or f"{prefix.lower()}_id"
    normalized = _nonblank(value, name)
    if not normalized.startswith(f"{prefix}:") or not _IDENTIFIER.fullmatch(normalized):
        raise ValueError(f"{name} must be a stable {prefix}:... identifier")
    return normalized


def _auto_id(prefix: str, *parts: str) -> str:
    """Compatibility ID for legacy constructors; deterministic, never random."""

    digest = sha256("\x1f".join(parts).encode("utf-8")).hexdigest()[:16]
    return f"{prefix}:AUTO:{digest}"


def _tuple_of_ids(values: Iterable[str], prefix: str, field_name: str) -> tuple[str, ...]:
    result = tuple(validate_identifier(value, prefix, field_name) for value in values)
    if len(result) != len(set(result)):
        raise ValueError(f"{field_name} contains duplicate identifiers")
    return result


class EvidenceGrade(str, Enum):
    DEMONSTRATED = "demonstrated"
    ENGINEERING_FEASIBLE = "engineering_feasible"
    FRONTIER = "frontier"
    SPECULATIVE = "speculative"


# Canonical Phase 1 rubric. Promotion is enforced in ``ClaimLedger.validate``;
# these strings are audit-facing criteria, not a numeric confidence score.
GRADE_PROMOTION_CRITERIA = {
    EvidenceGrade.DEMONSTRATED: (
        "nonblank falsification criteria; direct observation; at least two "
        "distinct source records; no open contradiction"
    ),
    EvidenceGrade.ENGINEERING_FEASIBLE: (
        "nonblank falsification criteria; observation plus calculation; at "
        "least two distinct source records; no open contradiction"
    ),
    EvidenceGrade.FRONTIER: (
        "nonblank falsification criteria; at least one non-speculative "
        "support; no open contradiction"
    ),
    EvidenceGrade.SPECULATIVE: (
        "no promotion asserted; missing evidence and dissent remain visible"
    ),
}


class EvidenceModality(str, Enum):
    """What the cited item contributes, never how persuasive it sounds."""

    SOURCE_REPORT = "source_report"
    OBSERVATION = "observation"
    CALCULATION = "calculation"
    MODEL_INFERENCE = "model_inference"
    EXTRAPOLATION = "extrapolation"
    SPECULATION = "speculation"


class ClaimSemanticScope(str, Enum):
    GENERAL = "general"
    ELEMENT_IDENTITY = "element_identity"
    DIGITAL_CHEMISTRY = "digital_chemistry"
    PHYSICAL_EXECUTION = "physical_execution"
    NUCLEAR_PROCESS = "nuclear_process"


def _grade(value: EvidenceGrade | str) -> EvidenceGrade:
    if isinstance(value, EvidenceGrade):
        return value
    try:
        return EvidenceGrade(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"unknown evidence grade: {value!r}") from exc


def _modality(value: EvidenceModality | str) -> EvidenceModality:
    if isinstance(value, EvidenceModality):
        return value
    aliases = {
        "report": EvidenceModality.SOURCE_REPORT,
        "source": EvidenceModality.SOURCE_REPORT,
        "model": EvidenceModality.MODEL_INFERENCE,
        "simulation": EvidenceModality.MODEL_INFERENCE,
    }
    if value in aliases:
        return aliases[value]
    try:
        return EvidenceModality(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(
            "source_type/modality must be source_report, observation, "
            "calculation, model_inference, extrapolation, or speculation"
        ) from exc


@dataclass(frozen=True)
class SourceRecord:
    source_id: str
    citation: str
    locator: str = ""
    notes: str = ""
    accessed_date: str = ""
    content_sha256: str | None = None
    content_hash_status: str | None = None
    retrieval_authenticated: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, "source_id", validate_identifier(self.source_id, "SRC"))
        object.__setattr__(self, "citation", _nonblank(self.citation, "citation"))
        if self.locator:
            object.__setattr__(self, "locator", self.locator.strip())
        if self.accessed_date:
            try:
                accessed = date.fromisoformat(self.accessed_date)
            except (TypeError, ValueError) as exc:
                raise ValueError("accessed_date must be ISO YYYY-MM-DD") from exc
            if accessed.isoformat() != self.accessed_date or accessed > date.today():
                raise ValueError("accessed_date must be a canonical date that is not in the future")
        if self.content_sha256 is not None and not re.fullmatch(
            r"[0-9a-f]{64}", self.content_sha256
        ):
            raise ValueError("content_sha256 must be 64 lowercase hexadecimal characters")
        if self.content_hash_status not in (None, "EXPLICITLY_UNAVAILABLE"):
            raise ValueError("content_hash_status must be EXPLICITLY_UNAVAILABLE when present")
        if self.content_sha256 is not None and self.content_hash_status is not None:
            raise ValueError("source content hash and hash-unavailable status are mutually exclusive")
        if not isinstance(self.retrieval_authenticated, bool):
            raise ValueError("retrieval_authenticated must be boolean")


@dataclass(frozen=True)
class ClaimRecord:
    claim_id: str
    statement: str
    grade: EvidenceGrade = EvidenceGrade.SPECULATIVE
    support_ids: tuple[str, ...] = ()
    assumption_ids: tuple[str, ...] = ()
    contradiction_ids: tuple[str, ...] = ()
    falsification_criteria: str = ""
    semantic_scope: ClaimSemanticScope = field(init=False, repr=True)
    subject_element_id: str | None = field(init=False, default=None, repr=True)
    asserted_atomic_number_z: int | None = field(init=False, default=None, repr=True)
    _validator_issued: bool = field(init=False, default=False, repr=False, compare=False)
    _validated_source_ids: tuple[str, ...] = field(
        init=False, default=(), repr=False, compare=False
    )

    def __post_init__(self) -> None:
        object.__setattr__(self, "claim_id", validate_identifier(self.claim_id, "CLM"))
        object.__setattr__(self, "statement", _nonblank(self.statement, "statement"))
        object.__setattr__(self, "grade", _grade(self.grade))
        object.__setattr__(self, "support_ids", _tuple_of_ids(self.support_ids, "SUP", "support_ids"))
        object.__setattr__(self, "assumption_ids", _tuple_of_ids(self.assumption_ids, "ASM", "assumption_ids"))
        object.__setattr__(
            self, "contradiction_ids", _tuple_of_ids(self.contradiction_ids, "CTR", "contradiction_ids")
        )
        criteria = self.falsification_criteria.strip()
        if self.grade is not EvidenceGrade.SPECULATIVE and not criteria:
            raise ValueError("promoted claim requires nonblank falsification_criteria")
        object.__setattr__(self, "falsification_criteria", criteria)
        statement_lower = self.statement.lower()
        identity_patterns = (
            r"\b(hydrogen|oxygen)\s+has\s+atomic\s+number\s+([0-9]+)\b",
            r"\bthe\s+atomic\s+number\s+of\s+(hydrogen|oxygen)\s+is\s+([0-9]+)\b",
        )
        identity = next(
            (match for pattern in identity_patterns if (match := re.search(pattern, statement_lower))),
            None,
        )
        if identity is not None:
            name, raw_number = identity.groups()
            symbol, expected = {"hydrogen": ("H", 1), "oxygen": ("O", 8)}[name]
            if len(raw_number) > 1 and raw_number.startswith("0"):
                raise ValueError("PNA element identity uses a non-canonical atomic number")
            atomic_number = int(raw_number)
            if atomic_number != expected:
                raise ValueError("PNA claim contains an element-identity contradiction")
            object.__setattr__(self, "semantic_scope", ClaimSemanticScope.ELEMENT_IDENTITY)
            object.__setattr__(self, "subject_element_id", f"EL:{symbol}")
            object.__setattr__(self, "asserted_atomic_number_z", atomic_number)
        elif re.search(r"\bnuclear\b|\btransmutation\b|\bnuclide production\b", statement_lower):
            object.__setattr__(self, "semantic_scope", ClaimSemanticScope.NUCLEAR_PROCESS)
        elif re.search(r"\bphysical (?:creation|production)\b|\bfrom nothing\b", statement_lower):
            object.__setattr__(self, "semantic_scope", ClaimSemanticScope.PHYSICAL_EXECUTION)
        elif "water" in statement_lower or "chemical" in statement_lower:
            object.__setattr__(self, "semantic_scope", ClaimSemanticScope.DIGITAL_CHEMISTRY)
        else:
            object.__setattr__(self, "semantic_scope", ClaimSemanticScope.GENERAL)


def issue_pna_claim(
    report: object,
    claim_id: str,
    statement: str,
    *,
    support_ids: tuple[str, ...],
    falsification_criteria: str,
) -> ClaimRecord:
    """Issue a FRONTIER PNA claim only from a completed typed domain report."""

    from src.brahma.pna import PNAValidationReport, ReceiptStatus
    from src.brahma.schemas import EvidenceState

    if not isinstance(report, PNAValidationReport):
        raise TypeError("PNA claims require a validator-issued PNAValidationReport")
    required_passes = (
        report.element_balance,
        report.charge_balance,
        report.process_boundary,
        report.provenance_binding,
    )
    if (
        any(receipt.status is not ReceiptStatus.PASS for receipt in required_passes)
        or report.isotope_identity.status is not ReceiptStatus.UNRESOLVED
        or report.nuclide_balance.status is not ReceiptStatus.NOT_EVALUATED
        or report.derived_evidence_state is not EvidenceState.FRONTIER
        or report.physical_execution
    ):
        raise ValueError("PNA report does not satisfy the bounded claim-issuance contract")
    claim = ClaimRecord(
        claim_id,
        statement,
        EvidenceGrade.FRONTIER,
        support_ids=support_ids,
        falsification_criteria=falsification_criteria,
    )
    object.__setattr__(claim, "_validator_issued", True)
    object.__setattr__(claim, "_validated_source_ids", tuple(report.source_binding_ids))
    return claim


@dataclass(frozen=True)
class SupportRecord:
    support_id: str
    claim_id: str
    source_id: str
    modality: EvidenceModality
    independently_corroborated: bool = False
    notes: str = ""

    def __post_init__(self) -> None:
        object.__setattr__(self, "support_id", validate_identifier(self.support_id, "SUP"))
        object.__setattr__(self, "claim_id", validate_identifier(self.claim_id, "CLM"))
        object.__setattr__(self, "source_id", validate_identifier(self.source_id, "SRC"))
        object.__setattr__(self, "modality", _modality(self.modality))
        if not isinstance(self.independently_corroborated, bool):
            raise ValueError("independently_corroborated must be boolean")


# Readable compatibility aliases for callers that use the contract nouns.
SourceType = EvidenceModality
ClaimSupport = SupportRecord


@dataclass(frozen=True)
class EvidenceRecord:
    """Backward-conscious atomic record.

    The original four positional fields remain valid. Stable IDs are accepted
    explicitly and otherwise derived deterministically from legacy content.
    New code should prefer ``SourceRecord`` + ``ClaimRecord`` + ``SupportRecord``.
    """

    claim: str
    source: str
    source_type: EvidenceModality | str
    grade: EvidenceGrade | str
    independently_corrobated: bool | None = None
    notes: str = ""
    claim_id: str | None = None
    source_id: str | None = None
    support_id: str | None = None
    independently_corroborated: bool = False

    def __post_init__(self) -> None:
        claim = _nonblank(self.claim, "claim")
        source = _nonblank(self.source, "source")
        modality = _modality(self.source_type)
        grade = _grade(self.grade)
        corroborated = self.independently_corroborated
        if self.independently_corrobated is not None:
            if not isinstance(self.independently_corrobated, bool):
                raise ValueError("independently_corrobated must be boolean")
            if corroborated and corroborated != self.independently_corrobated:
                raise ValueError("conflicting corroboration spellings")
            corroborated = self.independently_corrobated
        if not isinstance(corroborated, bool):
            raise ValueError("independently_corroborated must be boolean")
        if grade is not EvidenceGrade.SPECULATIVE:
            raise ValueError(
                "legacy evidence records are migration-only and cannot promote "
                "a claim above speculative"
            )
        if corroborated:
            raise ValueError(
                "legacy evidence records cannot self-declare independent corroboration"
            )

        claim_id = self.claim_id if self.claim_id is not None else _auto_id("CLM", claim)
        source_id = self.source_id if self.source_id is not None else _auto_id("SRC", source)
        support_id = (
            self.support_id
            if self.support_id is not None
            else _auto_id("SUP", claim_id, source_id, modality.value)
        )
        object.__setattr__(self, "claim", claim)
        object.__setattr__(self, "source", source)
        object.__setattr__(self, "source_type", modality)
        object.__setattr__(self, "grade", grade)
        object.__setattr__(self, "claim_id", validate_identifier(claim_id, "CLM"))
        object.__setattr__(self, "source_id", validate_identifier(source_id, "SRC"))
        object.__setattr__(self, "support_id", validate_identifier(support_id, "SUP"))
        # Keep the historical misspelling readable while making the corrected
        # spelling canonical for new callers and summaries.
        object.__setattr__(self, "independently_corrobated", corroborated)
        object.__setattr__(self, "independently_corroborated", corroborated)


@dataclass(frozen=True)
class ClaimLedger:
    records: tuple[EvidenceRecord, ...] = field(default_factory=tuple)
    sources: tuple[SourceRecord, ...] = field(default_factory=tuple)
    claims: tuple[ClaimRecord, ...] = field(default_factory=tuple)
    supports: tuple[SupportRecord, ...] = field(default_factory=tuple)
    assumptions: tuple[ResearchAssumption, ...] = field(default_factory=tuple)
    contradictions: tuple[ContradictionRecord, ...] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        for name in (
            "records", "sources", "claims", "supports", "assumptions", "contradictions"
        ):
            object.__setattr__(self, name, tuple(getattr(self, name)))
        self.validate()

    @staticmethod
    def _index(items: Iterable[object], attribute: str) -> dict[str, object]:
        index: dict[str, object] = {}
        for item in items:
            identifier = getattr(item, attribute)
            if identifier in index:
                raise ValueError(f"duplicate {attribute}: {identifier}")
            index[identifier] = item
        return index

    def validate(self) -> None:
        for source in self.sources:
            source.__post_init__()
        for claim in self.claims:
            claim.__post_init__()
        for support in self.supports:
            support.__post_init__()
        source_by_id = self._index(self.sources, "source_id")
        claim_by_id = self._index(self.claims, "claim_id")
        support_by_id = self._index(self.supports, "support_id")
        assumption_by_id = self._index(self.assumptions, "assumption_id")
        contradiction_by_id = self._index(self.contradictions, "contradiction_id")
        self._index([*self.supports, *self.records], "support_id")

        for support in self.supports:
            if support.claim_id not in claim_by_id:
                raise ValueError(f"support {support.support_id} references unknown claim {support.claim_id}")
            if support.source_id not in source_by_id:
                raise ValueError(f"support {support.support_id} references unknown source {support.source_id}")
            claim = claim_by_id[support.claim_id]
            if support.support_id not in claim.support_ids:
                raise ValueError(
                    f"support {support.support_id} does not link back from claim {support.claim_id}"
                )

        for claim in self.claims:
            for support_id in claim.support_ids:
                support = support_by_id.get(support_id)
                if support is None:
                    raise ValueError(f"claim {claim.claim_id} references unknown support {support_id}")
                if support.claim_id != claim.claim_id:
                    raise ValueError(f"support {support_id} belongs to a different claim")
            for assumption_id in claim.assumption_ids:
                assumption = assumption_by_id.get(assumption_id)
                if assumption is None:
                    raise ValueError(f"claim {claim.claim_id} references unknown assumption {assumption_id}")
                if claim.claim_id not in assumption.claim_ids:
                    raise ValueError(f"assumption {assumption_id} does not link back to {claim.claim_id}")
            for contradiction_id in claim.contradiction_ids:
                contradiction = contradiction_by_id.get(contradiction_id)
                if contradiction is None:
                    raise ValueError(f"claim {claim.claim_id} references unknown contradiction {contradiction_id}")
                if claim.claim_id not in contradiction.claim_ids:
                    raise ValueError(f"contradiction {contradiction_id} does not link back to {claim.claim_id}")

        for assumption in self.assumptions:
            if not assumption.claim_ids:
                raise ValueError(
                    f"assumption {assumption.assumption_id} must link to at least one claim"
                )
            if assumption.critical and (
                not assumption.rationale.strip() or not assumption.source_ids
            ):
                raise ValueError(
                    f"critical assumption {assumption.assumption_id} requires "
                    "a rationale and at least one source"
                )
            for claim_id in assumption.claim_ids:
                if claim_id not in claim_by_id:
                    raise ValueError(f"assumption {assumption.assumption_id} references unknown claim {claim_id}")
                if assumption.assumption_id not in claim_by_id[claim_id].assumption_ids:
                    raise ValueError(
                        f"assumption {assumption.assumption_id} does not link back from claim {claim_id}"
                    )
            for source_id in assumption.source_ids:
                if source_id not in source_by_id:
                    raise ValueError(f"assumption {assumption.assumption_id} references unknown source {source_id}")

        for contradiction in self.contradictions:
            if not contradiction.claim_ids:
                raise ValueError(
                    f"contradiction {contradiction.contradiction_id} must link to at least one claim"
                )
            for claim_id in contradiction.claim_ids:
                if claim_id not in claim_by_id:
                    raise ValueError(
                        f"contradiction {contradiction.contradiction_id} references unknown claim {claim_id}"
                    )
                if contradiction.contradiction_id not in claim_by_id[claim_id].contradiction_ids:
                    raise ValueError(
                        f"contradiction {contradiction.contradiction_id} does not link back from claim {claim_id}"
                    )
            for source_id in contradiction.source_ids:
                if source_id not in source_by_id:
                    raise ValueError(
                        f"contradiction {contradiction.contradiction_id} references unknown source {source_id}"
                    )
            for source_id in contradiction.resolution_source_ids:
                if source_id not in source_by_id:
                    raise ValueError(
                        f"contradiction {contradiction.contradiction_id} resolution references "
                        f"unknown source {source_id}"
                    )

        supports_by_claim = {
            claim_id: tuple(
                support for support in self.supports if support.claim_id == claim_id
            )
            for claim_id in claim_by_id
        }
        open_contradictions = {
            claim_id
            for contradiction in self.contradictions
            if contradiction.resolution_status == "OPEN"
            for claim_id in contradiction.claim_ids
        }
        for claim in self.claims:
            supports = supports_by_claim[claim.claim_id]
            substantive = tuple(
                support
                for support in supports
                if support.modality is not EvidenceModality.SPECULATION
            )
            source_locators = tuple(
                source_by_id[support.source_id].locator.strip()
                for support in substantive
            )
            namespace = claim.claim_id.split(":", 2)[1]
            pna_like = namespace.upper().startswith("PNA")
            if pna_like and namespace != "PNA":
                raise ValueError(
                    f"claim {claim.claim_id} uses a forbidden PNA-like alternate namespace"
                )
            if (
                namespace == "PNA"
                and claim.grade is not EvidenceGrade.SPECULATIVE
                and not claim._validator_issued
            ):
                raise ValueError(
                    f"promoted PNA claim {claim.claim_id} requires a validator-issued report"
                )
            if namespace == "PNA" and claim.grade is not EvidenceGrade.SPECULATIVE:
                bound_source_ids = tuple(
                    support.source_id for support in supports
                    if support.modality is not EvidenceModality.SPECULATION
                )
                if set(bound_source_ids) != set(claim._validated_source_ids):
                    raise ValueError(
                        f"promoted PNA claim {claim.claim_id} source links disagree "
                        "with its validator-issued report"
                    )
            if namespace == "PNA" and claim.semantic_scope in {
                ClaimSemanticScope.PHYSICAL_EXECUTION,
                ClaimSemanticScope.NUCLEAR_PROCESS,
            }:
                raise ValueError(
                    f"PNA claim {claim.claim_id} exceeds the digital chemical scope"
                )
            if claim.claim_id.startswith("CLM:PNA:") and claim.grade is not EvidenceGrade.SPECULATIVE:
                from src.brahma.pna import canonical_source_locator

                if claim.grade is EvidenceGrade.DEMONSTRATED:
                    raise ValueError(
                        f"promoted PNA claim {claim.claim_id} cannot be DEMONSTRATED "
                        "without a domain validation receipt"
                    )
                bound_sources = tuple(source_by_id[support.source_id] for support in substantive)
                for source in bound_sources:
                    if (
                        not source.retrieval_authenticated
                        or not source.accessed_date
                        or (
                            source.content_sha256 is None
                            and source.content_hash_status != "EXPLICITLY_UNAVAILABLE"
                        )
                    ):
                        raise ValueError(
                            f"promoted PNA claim {claim.claim_id} requires authenticated source provenance"
                        )
                    canonical_source_locator(source.locator)
            if claim.claim_id.startswith("CLM:PNA:"):
                from src.brahma.pna import canonical_source_locator

                source_identities = {
                    canonical_source_locator(locator) for locator in source_locators if locator
                }
            else:
                source_identities = {
                    locator.rstrip("/") for locator in source_locators if locator
                }
            source_identity_count = len(source_identities)
            modalities = {support.modality for support in substantive}
            if (
                claim.grade is not EvidenceGrade.SPECULATIVE
                and substantive
                and any(not locator for locator in source_locators)
            ):
                raise ValueError(
                    f"promoted claim {claim.claim_id} requires a nonblank locator "
                    "for every substantive source"
                )
            if (
                any(support.independently_corroborated for support in supports)
                and source_identity_count < 2
            ):
                raise ValueError(
                    f"claim {claim.claim_id} cannot self-declare independent corroboration "
                    "from fewer than two distinct sources (by locator)"
                )
            if claim.grade is not EvidenceGrade.SPECULATIVE and not substantive:
                raise ValueError(f"unsupported claim {claim.claim_id} cannot be promoted above speculative")
            if claim.grade is not EvidenceGrade.SPECULATIVE and claim.claim_id in open_contradictions:
                raise ValueError(f"claim {claim.claim_id} has an open contradiction and cannot be promoted")
            if claim.grade is EvidenceGrade.DEMONSTRATED:
                if EvidenceModality.OBSERVATION not in modalities:
                    raise ValueError(
                        f"demonstrated claim {claim.claim_id} requires direct observation; "
                        "model inference cannot become demonstrated"
                    )
                if source_identity_count < 2:
                    raise ValueError(
                        f"demonstrated claim {claim.claim_id} requires two distinct source locators"
                    )
            if claim.grade is EvidenceGrade.ENGINEERING_FEASIBLE:
                required = {EvidenceModality.OBSERVATION, EvidenceModality.CALCULATION}
                if not required.issubset(modalities):
                    raise ValueError(
                        f"engineering-feasible claim {claim.claim_id} requires observation "
                        "and calculation support"
                    )
                if source_identity_count < 2:
                    raise ValueError(
                        f"engineering-feasible claim {claim.claim_id} requires two distinct source locators"
                    )

    def add(self, record: EvidenceRecord) -> None:
        raise TypeError("ClaimLedger is immutable; construct and validate a replacement ledger")

    def claims_without_sources(self) -> list[str]:
        self.validate()
        linked_claims = {support.claim_id for support in self.supports}
        missing = [claim.claim_id for claim in self.claims if claim.claim_id not in linked_claims]
        # Strict records cannot contain blank sources; this clause preserves the
        # historical method's behavior for any pre-validation objects.
        missing.extend(record.claim_id for record in self.records if not record.source.strip())
        return missing

    def unsupported_claims(self) -> list[str]:
        self.validate()
        substantive = {
            support.claim_id
            for support in self.supports
            if support.modality is not EvidenceModality.SPECULATION
        }
        return [claim.claim_id for claim in self.claims if claim.claim_id not in substantive]

    def frontier_or_speculative(self) -> list[EvidenceRecord | ClaimRecord]:
        self.validate()
        legacy = [
            record
            for record in self.records
            if record.grade in {EvidenceGrade.FRONTIER, EvidenceGrade.SPECULATIVE}
        ]
        claims = [
            claim
            for claim in self.claims
            if claim.grade in {EvidenceGrade.FRONTIER, EvidenceGrade.SPECULATIVE}
        ]
        return [*legacy, *claims]

    def verification_summary(self) -> dict[str, object]:
        self.validate()
        total = len(self.records) + len(self.claims)
        source_by_id = {source.source_id: source for source in self.sources}
        corroborated_claims = {
            claim.claim_id
            for claim in self.claims
            if len(
                {
                    source_by_id[support.source_id].locator.strip().rstrip("/")
                    for support in self.supports
                    if support.claim_id == claim.claim_id
                    and support.modality is not EvidenceModality.SPECULATION
                    and source_by_id[support.source_id].locator.strip()
                }
            )
            >= 2
        }
        corroborated = len(corroborated_claims)
        open_contradictions = [
            contradiction.contradiction_id
            for contradiction in self.contradictions
            if contradiction.resolution_status == "OPEN"
        ]
        return {
            "total_claim_records": total,
            "independently_corroborated": corroborated,
            # Compatibility key retained for downstream readers of the typo.
            "independently_corrobated": corroborated,
            "corroboration_fraction": (corroborated / total) if total else 0.0,
            "missing_sources": self.claims_without_sources(),
            "unsupported_claims": self.unsupported_claims(),
            "frontier_or_speculative_count": len(self.frontier_or_speculative()),
            "open_contradictions": open_contradictions,
            "dissent": [
                contradiction.dissent
                for contradiction in self.contradictions
                if contradiction.dissent.strip()
            ],
            "grade_promotion_criteria": {
                grade.value: criterion for grade, criterion in GRADE_PROMOTION_CRITERIA.items()
            },
        }
