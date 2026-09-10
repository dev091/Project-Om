from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from hashlib import sha256
import re
from typing import Any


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
