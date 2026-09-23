from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from hashlib import sha256
import re
from typing import Any

from .resources import ResourceLedger


# --------------------------------------------------------------------------
# Stable identifier grammar for the Phase 1 evidence ledgers (R3).
#
#     <PREFIX>:<SEGMENT>[:<SEGMENT>...]:v<N>
#
#   PREFIX    one of the registered record kinds in ID_PREFIXES.
#   SEGMENT   starts and ends with [A-Za-z0-9]; '.', '_' and '-' allowed
#             internally. At least one segment is required, so a bare
#             "ASM:v1" is not a ledger identity.
#   v<N>      mandatory version suffix, N >= 1, no leading zero.
#
# Live examples: ASM:WAT:EXISTING_FEEDSTOCK:v1, CTR:WAT:SOURCE_BODY:v1,
#                CLM:WAT:ANALYTICAL:v1, SRC:WAT:PNA:PERIODIC:v1
#
# Identifiers are structural labels only. Nothing here asserts that a source
# exists, is correct, or was verified; it asserts only that a record names
# the sources it claims to rest on.
# --------------------------------------------------------------------------

ID_PREFIXES = ("ASM", "CTR", "CLM", "SRC")
DERIVED_ID_NAMESPACE = "AUTO"

_MAX_ID_LENGTH = 256
_ID_SEGMENT = r"[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?"
_ID_VERSION = r"v[1-9][0-9]*"
_IDENTIFIER = re.compile(
    rf"(?P<prefix>[A-Z]{{3}}):(?:{_ID_SEGMENT}:)+(?P<version>{_ID_VERSION})"
)


def _nonblank(value: Any, field_name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must be a nonblank string")
    return value.strip()


def _optional_text(value: Any, field_name: str) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be a string")
    return value.strip()


def parse_identifier(value: Any, prefix: str, field_name: str = "identifier") -> str:
    """Validate a ledger identifier structurally and return it normalized.

    Raises ValueError unless ``value`` carries the requested prefix, at least
    one namespace segment, and a ``v<N>`` version suffix.
    """
    if prefix not in ID_PREFIXES:
        raise ValueError(f"unknown identifier prefix {prefix!r}")
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be a string, got {type(value).__name__}")
    normalized = value.strip()
    if len(normalized) > _MAX_ID_LENGTH:
        raise ValueError(f"{field_name} must be at most {_MAX_ID_LENGTH} characters")
    match = _IDENTIFIER.fullmatch(normalized)
    if match is None:
        raise ValueError(
            f"{field_name} must match {prefix}:<SEGMENT>[:<SEGMENT>...]:v<N>; got {value!r}"
        )
    if match.group("prefix") != prefix:
        raise ValueError(
            f"{field_name} must use the {prefix}: prefix; got {match.group('prefix')!r}"
        )
    return normalized


def _identifier_tuple(values: Any, prefix: str, field_name: str) -> tuple[str, ...]:
    if isinstance(values, (str, bytes, bytearray)):
        raise ValueError(
            f"{field_name} must be a sequence of identifiers, not a bare string"
        )
    try:
        items = list(values)
    except TypeError as exc:
        raise ValueError(f"{field_name} must be an iterable of identifiers") from exc
    normalized = tuple(parse_identifier(item, prefix, field_name) for item in items)
    if len(set(normalized)) != len(normalized):
        raise ValueError(f"{field_name} contains duplicate identifiers")
    return normalized


def _derived_identifier(prefix: str, *parts: str) -> str:
    """Derive a deterministic identifier for a record that declares none.

    The ``AUTO`` namespace keeps derived identities visibly distinct from
    curated ones, so an uncurated record can never be mistaken for a
    registered ledger entry.
    """
    digest = sha256("\x1f".join(parts).encode("utf-8")).hexdigest()[:16]
    return f"{prefix}:{DERIVED_ID_NAMESPACE}:{digest}:v1"


class EvidenceState(str, Enum):
    DEMONSTRATED = "DEMONSTRATED"
    ENGINEERING_FEASIBLE = "ENGINEERING-FEASIBLE"
    FRONTIER = "FRONTIER"
    SPECULATIVE = "SPECULATIVE"


class ContradictionStatus(str, Enum):
    OPEN = "OPEN"
    RESOLVED = "RESOLVED"
    REJECTED = "REJECTED"


@dataclass(frozen=True)
class ResearchAssumption:
    statement: str
    rationale: str = ""
    critical: bool = False
    assumption_id: str | None = None
    claim_ids: tuple[str, ...] = ()
    source_ids: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        statement = _nonblank(self.statement, "statement")
        rationale = _optional_text(self.rationale, "rationale")
        if not isinstance(self.critical, bool):
            raise ValueError("critical must be a boolean")
        assumption_id = (
            _derived_identifier("ASM", statement, rationale, str(self.critical))
            if self.assumption_id is None
            else self.assumption_id
        )
        object.__setattr__(self, "statement", statement)
        object.__setattr__(self, "rationale", rationale)
        object.__setattr__(
            self, "assumption_id", parse_identifier(assumption_id, "ASM", "assumption_id")
        )
        object.__setattr__(
            self, "claim_ids", _identifier_tuple(self.claim_ids, "CLM", "claim_ids")
        )
        object.__setattr__(
            self, "source_ids", _identifier_tuple(self.source_ids, "SRC", "source_ids")
        )

    @property
    def is_sourced(self) -> bool:
        """True only when the assumption names at least one source."""
        return bool(self.source_ids)

    @property
    def has_curated_id(self) -> bool:
        """False when the identifier was derived rather than registered."""
        return not self.assumption_id.startswith(f"ASM:{DERIVED_ID_NAMESPACE}:")


@dataclass(frozen=True)
class ResearchUncertainty:
    item: str
    source: str
    impact: str = "unknown"


@dataclass(frozen=True)
class ContradictionRecord:
    claim: str
    conflicting_claim: str
    resolution_status: ContradictionStatus | str = ContradictionStatus.OPEN
    contradiction_id: str | None = None
    claim_ids: tuple[str, ...] = ()
    source_ids: tuple[str, ...] = ()
    resolution_rationale: str = ""
    resolution_source_ids: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        claim = _nonblank(self.claim, "claim")
        conflicting_claim = _nonblank(self.conflicting_claim, "conflicting_claim")
        try:
            status = ContradictionStatus(self.resolution_status)
        except (TypeError, ValueError) as exc:
            raise ValueError(
                "resolution_status must be one of OPEN, RESOLVED, REJECTED"
            ) from exc
        contradiction_id = (
            _derived_identifier("CTR", claim, conflicting_claim)
            if self.contradiction_id is None
            else self.contradiction_id
        )
        resolution_rationale = _optional_text(
            self.resolution_rationale, "resolution_rationale"
        )
        resolution_source_ids = _identifier_tuple(
            self.resolution_source_ids, "SRC", "resolution_source_ids"
        )

        if status is ContradictionStatus.OPEN:
            # An open contradiction may not carry resolution evidence; that
            # would let a record read as settled while its status says it is
            # not.
            if resolution_rationale or resolution_source_ids:
                raise ValueError(
                    "OPEN contradiction must not carry resolution_rationale or "
                    "resolution_source_ids"
                )
        else:
            if not resolution_rationale:
                raise ValueError(
                    f"{status.value} contradiction requires resolution_rationale"
                )
            if not resolution_source_ids:
                raise ValueError(
                    f"{status.value} contradiction requires resolution_source_ids"
                )

        object.__setattr__(self, "claim", claim)
        object.__setattr__(self, "conflicting_claim", conflicting_claim)
        object.__setattr__(self, "resolution_status", status)
        object.__setattr__(
            self,
            "contradiction_id",
            parse_identifier(contradiction_id, "CTR", "contradiction_id"),
        )
        object.__setattr__(
            self, "claim_ids", _identifier_tuple(self.claim_ids, "CLM", "claim_ids")
        )
        object.__setattr__(
            self, "source_ids", _identifier_tuple(self.source_ids, "SRC", "source_ids")
        )
        object.__setattr__(self, "resolution_rationale", resolution_rationale)
        object.__setattr__(self, "resolution_source_ids", resolution_source_ids)

    @property
    def is_open(self) -> bool:
        return self.resolution_status is ContradictionStatus.OPEN

    @property
    def is_sourced(self) -> bool:
        """True only when the contradiction itself names at least one source."""
        return bool(self.source_ids)

    @property
    def has_curated_id(self) -> bool:
        return not self.contradiction_id.startswith(f"CTR:{DERIVED_ID_NAMESPACE}:")


@dataclass(frozen=True)
class EvidenceLedger:
    """A dedicated, ID-keyed view over a blueprint's assumptions and contradictions.

    The ledger enforces identity uniqueness and exposes what is *not* sourced,
    so a caller must ask for unsourced records explicitly rather than assume
    every entry rests on evidence.
    """

    assumptions: tuple[ResearchAssumption, ...] = ()
    contradictions: tuple[ContradictionRecord, ...] = ()

    def __post_init__(self) -> None:
        # `tuple("")` is `()`, so a bare string would construct an empty
        # ledger from a call-site mistake, and an empty ledger reads as
        # "nothing was assumed" -- a claim, not an absence. A non-empty
        # string was already rejected, but only incidentally: `tuple("abc")`
        # yields characters that fail the isinstance check below for a reason
        # unrelated to the actual error. Both are caught here instead.
        for value, field_name in (
            (self.assumptions, "assumptions"),
            (self.contradictions, "contradictions"),
        ):
            if isinstance(value, (str, bytes, bytearray)):
                raise ValueError(
                    f"ledger {field_name} must be a sequence of records, "
                    "not a bare string"
                )
        assumptions = tuple(self.assumptions)
        contradictions = tuple(self.contradictions)
        for record in assumptions:
            if not isinstance(record, ResearchAssumption):
                raise ValueError("ledger assumptions must be ResearchAssumption records")
        for record in contradictions:
            if not isinstance(record, ContradictionRecord):
                raise ValueError(
                    "ledger contradictions must be ContradictionRecord records"
                )
        _reject_duplicate_ids(
            [record.assumption_id for record in assumptions], "assumption"
        )
        _reject_duplicate_ids(
            [record.contradiction_id for record in contradictions], "contradiction"
        )
        object.__setattr__(self, "assumptions", assumptions)
        object.__setattr__(self, "contradictions", contradictions)

    def assumption(self, assumption_id: str) -> ResearchAssumption:
        wanted = parse_identifier(assumption_id, "ASM", "assumption_id")
        for record in self.assumptions:
            if record.assumption_id == wanted:
                return record
        raise KeyError(wanted)

    def contradiction(self, contradiction_id: str) -> ContradictionRecord:
        wanted = parse_identifier(contradiction_id, "CTR", "contradiction_id")
        for record in self.contradictions:
            if record.contradiction_id == wanted:
                return record
        raise KeyError(wanted)

    def unsourced_assumption_ids(self) -> tuple[str, ...]:
        return tuple(r.assumption_id for r in self.assumptions if not r.is_sourced)

    def unsourced_contradiction_ids(self) -> tuple[str, ...]:
        return tuple(r.contradiction_id for r in self.contradictions if not r.is_sourced)

    def open_contradiction_ids(self) -> tuple[str, ...]:
        return tuple(r.contradiction_id for r in self.contradictions if r.is_open)

    def cited_source_ids(self) -> tuple[str, ...]:
        cited: list[str] = []
        for record in self.assumptions:
            cited.extend(record.source_ids)
        for record in self.contradictions:
            cited.extend(record.source_ids)
            cited.extend(record.resolution_source_ids)
        return tuple(sorted(set(cited)))


def _reject_duplicate_ids(ids: list[str], label: str) -> None:
    duplicates = sorted({value for value in ids if ids.count(value) > 1})
    if duplicates:
        raise ValueError(
            f"ledger contains duplicate {label} ids: {', '.join(duplicates)}"
        )


@dataclass(frozen=True)
class DecompositionNode:
    node_id: str
    level: str
    name: str
    parent_id: str | None = None
    properties: dict[str, Any] = field(default_factory=dict)
    evidence_state: EvidenceState = EvidenceState.SPECULATIVE


@dataclass
class BrahmaResearchRequest:
    intent: str
    target_name: str
    required_properties: dict[str, Any] = field(default_factory=dict)
    constraints: dict[str, Any] = field(default_factory=dict)
    allowed_scope: str = "safe_legal_nonweapon_nonhuman"


@dataclass
class CandidatePathway:
    pathway_id: str
    name: str
    description: str
    evidence_state: EvidenceState
    required_inputs: list[str] = field(default_factory=list)
    estimated_energy_j: float | None = None
    estimated_cost_usd: float | None = None
    equipment: list[str] = field(default_factory=list)
    assumptions: list[ResearchAssumption] = field(default_factory=list)
    uncertainties: list[ResearchUncertainty] = field(default_factory=list)
    blockers: list[str] = field(default_factory=list)
    # Optional resource/energy accounting (Phase 1 R5). Defaults to None,
    # meaning "not estimated" -- never an empty ledger, which would read as
    # "nothing required", and never zero.
    resource_ledger: ResourceLedger | None = None

    def __post_init__(self) -> None:
        # A state above SPECULATIVE is a claim about evidence, so it has to
        # link some. `classify_blueprint` was fail-closed on aggregation but
        # never checked its inputs, so a pathway constructed DEMONSTRATED
        # with zero sources classified as DEMONSTRATED -- the classifier
        # faithfully propagating a claim nothing verified. That is the half
        # of the Phase 1 feasibility gate that stayed open.
        #
        # Refused at construction rather than downgraded at classification.
        # A silent downgrade would leave the false claim sitting in the
        # record and answer a different question than the caller asked; this
        # fails at the point the claim is made.
        #
        # Linkage only. Resolving a SRC: id proves somebody registered a
        # record under that name -- nothing about the source's existence,
        # retrieval, authenticity or correctness. This stops an *unlinked*
        # claim, not an unverified one.
        # Type first. `EvidenceState` subclasses `str`, so a raw
        # "DEMONSTRATED" passes `is not EvidenceState.SPECULATIVE`, compares
        # equal to the member, and `classify_blueprint` honours it -- while
        # `state_overreach()` skips any pathway whose state is not an
        # `EvidenceState` instance. A lookalike therefore classified as a
        # strong claim and was silently excluded from the check that names
        # over-assertion. The first version of this guard also formatted
        # `.name` on it and raised AttributeError instead of ValueError.
        if not isinstance(self.evidence_state, EvidenceState):
            raise ValueError(
                f"pathway {self.pathway_id!r} has evidence_state "
                f"{self.evidence_state!r}, which is not an EvidenceState "
                "member. A string that looks like one is not one."
            )
        if self.evidence_state is not EvidenceState.SPECULATIVE:
            if not any(
                getattr(assumption, "source_ids", None)
                for assumption in self.assumptions
            ):
                raise ValueError(
                    f"pathway {self.pathway_id!r} asserts "
                    f"{self.evidence_state.name} but links no source: no "
                    "assumption carries a source_id. Only SPECULATIVE may be "
                    "asserted without linkage."
                )


@dataclass
class BrahmaResearchBlueprint:
    request: BrahmaResearchRequest
    decomposition_graph: list[DecompositionNode]
    pathways: list[CandidatePathway]
    assumptions: list[ResearchAssumption]
    uncertainties: list[ResearchUncertainty]
    contradictions: list[ContradictionRecord]
    missing_knowledge: list[str]
    evidence_state: EvidenceState
    provenance_fingerprint: str

    @property
    def evidence_ledger(self) -> EvidenceLedger:
        """Build the ID-keyed ledger over this blueprint's records."""
        return EvidenceLedger(
            assumptions=tuple(self.assumptions),
            contradictions=tuple(self.contradictions),
        )
