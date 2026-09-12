from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from hashlib import sha256
import re
from types import MappingProxyType
from typing import Any, Mapping


_ID_SEGMENT = r"[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?"
_IDENTIFIER = re.compile(rf"^[A-Z][A-Z0-9_]*:{_ID_SEGMENT}(?::{_ID_SEGMENT})*$")


def _nonblank(value: str, field_name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must be a nonblank string")
    return value.strip()


def _identifier(value: str, prefix: str, field_name: str) -> str:
    normalized = _nonblank(value, field_name)
    if not normalized.startswith(f"{prefix}:") or not _IDENTIFIER.fullmatch(normalized):
        raise ValueError(f"{field_name} must be a stable {prefix}:... identifier")
    return normalized


def _linked_ids(values: tuple[str, ...], prefix: str, field_name: str) -> tuple[str, ...]:
    normalized = tuple(_identifier(value, prefix, field_name) for value in values)
    if len(normalized) != len(set(normalized)):
        raise ValueError(f"{field_name} contains duplicate identifiers")
    return normalized


def _compatibility_id(prefix: str, *parts: str) -> str:
    """Derive a deterministic ID for callers of the pre-ID schema."""

    digest = sha256("\x1f".join(parts).encode("utf-8")).hexdigest()[:16]
    return f"{prefix}:AUTO:{digest}"


def _freeze(value: Any) -> Any:
    if isinstance(value, Mapping):
        return MappingProxyType({key: _freeze(item) for key, item in value.items()})
    if isinstance(value, (list, tuple)):
        return tuple(_freeze(item) for item in value)
    if isinstance(value, set):
        return frozenset(_freeze(item) for item in value)
    return value


class EvidenceState(str, Enum):
    DEMONSTRATED = "DEMONSTRATED"
    ENGINEERING_FEASIBLE = "ENGINEERING-FEASIBLE"
    FRONTIER = "FRONTIER"
    SPECULATIVE = "SPECULATIVE"


class AllowedScope(str, Enum):
    SAFE_LEGAL_NONWEAPON_NONHUMAN = "safe_legal_nonweapon_nonhuman"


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
        rationale = self.rationale.strip()
        if not isinstance(self.critical, bool):
            raise ValueError("critical must be boolean")
        assumption_id = (
            self.assumption_id
            if self.assumption_id is not None
            else _compatibility_id("ASM", statement, rationale, str(self.critical))
        )
        object.__setattr__(self, "statement", statement)
        object.__setattr__(self, "rationale", rationale)
        object.__setattr__(self, "assumption_id", _identifier(assumption_id, "ASM", "assumption_id"))
        object.__setattr__(self, "claim_ids", _linked_ids(self.claim_ids, "CLM", "claim_ids"))
        object.__setattr__(self, "source_ids", _linked_ids(self.source_ids, "SRC", "source_ids"))


@dataclass(frozen=True)
class ResearchUncertainty:
    item: str
    source: str
    impact: str = "unknown"

    def __post_init__(self) -> None:
        object.__setattr__(self, "item", _nonblank(self.item, "item"))
        object.__setattr__(self, "source", _nonblank(self.source, "source"))
        object.__setattr__(self, "impact", _nonblank(self.impact, "impact"))


@dataclass(frozen=True)
class ContradictionRecord:
    claim: str
    conflicting_claim: str
    resolution_status: ContradictionStatus | str = ContradictionStatus.OPEN
    contradiction_id: str | None = None
    claim_ids: tuple[str, ...] = ()
    source_ids: tuple[str, ...] = ()
    dissent: str = ""
    resolution_rationale: str = ""
    resolution_source_ids: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        claim = _nonblank(self.claim, "claim")
        conflicting_claim = _nonblank(self.conflicting_claim, "conflicting_claim")
        try:
            status = (
                self.resolution_status
                if isinstance(self.resolution_status, ContradictionStatus)
                else ContradictionStatus(self.resolution_status)
            )
        except (TypeError, ValueError) as exc:
            raise ValueError("resolution_status must be OPEN, RESOLVED, or REJECTED") from exc
        contradiction_id = (
            self.contradiction_id
            if self.contradiction_id is not None
            else _compatibility_id("CTR", claim, conflicting_claim)
        )
        claim_ids = self.claim_ids
        if not claim_ids:
            inferred = tuple(
                value
                for value in (claim, conflicting_claim)
                if value.startswith("CLM:") and _IDENTIFIER.fullmatch(value)
            )
            claim_ids = tuple(dict.fromkeys(inferred))
        object.__setattr__(self, "claim", claim)
        object.__setattr__(self, "conflicting_claim", conflicting_claim)
        object.__setattr__(self, "resolution_status", status)
        object.__setattr__(
            self, "contradiction_id", _identifier(contradiction_id, "CTR", "contradiction_id")
        )
        object.__setattr__(self, "claim_ids", _linked_ids(claim_ids, "CLM", "claim_ids"))
        source_ids = _linked_ids(self.source_ids, "SRC", "source_ids")
        resolution_source_ids = _linked_ids(
            self.resolution_source_ids, "SRC", "resolution_source_ids"
        )
        resolution_rationale = self.resolution_rationale.strip()
        if status is not ContradictionStatus.OPEN:
            if not resolution_rationale:
                raise ValueError(
                    "resolved/rejected contradiction requires resolution_rationale"
                )
            if not resolution_source_ids:
                raise ValueError(
                    "resolved/rejected contradiction requires resolution_source_ids"
                )
        object.__setattr__(self, "source_ids", source_ids)
        object.__setattr__(self, "dissent", self.dissent.strip())
        object.__setattr__(self, "resolution_rationale", resolution_rationale)
        object.__setattr__(self, "resolution_source_ids", resolution_source_ids)


@dataclass(frozen=True)
class DecompositionNode:
    node_id: str
    level: str
    name: str
    parent_id: str | None = None
    properties: Mapping[str, Any] = field(default_factory=dict)
    evidence_state: EvidenceState = EvidenceState.SPECULATIVE

    def __post_init__(self) -> None:
        state = (
            self.evidence_state
            if isinstance(self.evidence_state, EvidenceState)
            else EvidenceState(self.evidence_state)
        )
        object.__setattr__(self, "evidence_state", state)
        if not isinstance(self.properties, Mapping):
            raise ValueError("properties must be a mapping")
        object.__setattr__(self, "properties", _freeze(self.properties))
        if state is EvidenceState.DEMONSTRATED:
            raise ValueError("caller-supplied DEMONSTRATED node lacks an evidence receipt")
        charge = self.properties.get("net_charge_e")
        if "neutral" in self.name.lower() and charge is not None and charge != 0:
            raise ValueError("neutral species must declare net_charge_e = 0")


@dataclass(frozen=True)
class BrahmaResearchRequest:
    intent: str
    target_name: str
    required_properties: Mapping[str, Any] = field(default_factory=dict)
    constraints: Mapping[str, Any] = field(default_factory=dict)
    allowed_scope: AllowedScope | str = AllowedScope.SAFE_LEGAL_NONWEAPON_NONHUMAN

    def __post_init__(self) -> None:
        object.__setattr__(self, "intent", _nonblank(self.intent, "intent"))
        object.__setattr__(self, "target_name", _nonblank(self.target_name, "target_name"))
        if not isinstance(self.required_properties, Mapping) or not isinstance(self.constraints, Mapping):
            raise ValueError("required_properties and constraints must be mappings")
        try:
            scope = AllowedScope(self.allowed_scope)
        except (TypeError, ValueError) as exc:
            raise ValueError("allowed_scope is outside the closed safe analytical namespace") from exc
        object.__setattr__(self, "allowed_scope", scope)
        object.__setattr__(self, "required_properties", _freeze(self.required_properties))
        object.__setattr__(self, "constraints", _freeze(self.constraints))
        properties = self.required_properties
        constraints = self.constraints
        known = {"hydrogen": 1, "oxygen": 8, "H": 1, "O": 8}
        if "element" in properties and "atomic_number" in properties:
            expected = known.get(properties["element"])
            if expected is not None and properties["atomic_number"] != expected:
                raise ValueError("element and atomic_number identity contradiction")
        if "mass_number" in properties:
            mass_number = properties["mass_number"]
            if isinstance(mass_number, bool) or not isinstance(mass_number, int) or mass_number < 1:
                raise ValueError("mass_number must be a positive integer")
        if properties.get("isotope_status") == "RESOLVED" and not properties.get("isotopes"):
            raise ValueError("resolved isotope identity requires nonempty typed isotope evidence")
        if "ordinary H2O" in self.intent and properties.get("isotopologue") not in (None, "H2O"):
            raise ValueError("isotopologue contradicts the declared ordinary-water identity")
        if "chemical" in self.intent.lower() and str(constraints.get("process_class", "")).lower().startswith("nuclear"):
            raise ValueError("chemical-rearrangement request cannot declare a nuclear process")
        provenance_fields = {"source_id", "source_url", "content_sha256"}
        if provenance_fields.intersection(constraints):
            from .pna import SourceBinding

            SourceBinding(
                source_id=constraints.get("source_id", ""),
                canonical_url=constraints.get("source_url", ""),
                accessed_date=constraints.get("accessed_date", ""),
                content_sha256=constraints.get("content_sha256"),
                content_hash_status=constraints.get("content_hash_status"),
            )


@dataclass(frozen=True)
class CandidatePathway:
    pathway_id: str
    name: str
    description: str
    evidence_state: EvidenceState
    required_inputs: tuple[str, ...] = field(default_factory=tuple)
    estimated_energy_j: float | None = None
    estimated_cost_usd: float | None = None
    equipment: tuple[str, ...] = field(default_factory=tuple)
    assumptions: tuple[ResearchAssumption, ...] = field(default_factory=tuple)
    uncertainties: tuple[ResearchUncertainty, ...] = field(default_factory=tuple)
    blockers: tuple[str, ...] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        if not isinstance(self.evidence_state, EvidenceState):
            object.__setattr__(self, "evidence_state", EvidenceState(self.evidence_state))
        if self.evidence_state is EvidenceState.DEMONSTRATED:
            raise ValueError("caller-supplied DEMONSTRATED pathway lacks an evidence receipt")
        for name in ("required_inputs", "equipment", "assumptions", "uncertainties", "blockers"):
            object.__setattr__(self, name, tuple(getattr(self, name)))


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

    def __post_init__(self) -> None:
        if not isinstance(self.evidence_state, EvidenceState):
            self.evidence_state = EvidenceState(self.evidence_state)
        if not re.fullmatch(r"[0-9a-f]{64}", self.provenance_fingerprint):
            raise ValueError("provenance_fingerprint must bind a 64-character SHA-256 digest")
        if self.evidence_state is EvidenceState.DEMONSTRATED:
            raise ValueError("caller-supplied DEMONSTRATED blueprint lacks an evidence receipt")
