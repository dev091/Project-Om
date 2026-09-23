from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from .resources import ResourceLedger


class EvidenceState(str, Enum):
    DEMONSTRATED = "DEMONSTRATED"
    ENGINEERING_FEASIBLE = "ENGINEERING-FEASIBLE"
    FRONTIER = "FRONTIER"
    SPECULATIVE = "SPECULATIVE"


@dataclass(frozen=True)
class ResearchAssumption:
    statement: str
    rationale: str = ""
    critical: bool = False


@dataclass(frozen=True)
class ResearchUncertainty:
    item: str
    source: str
    impact: str = "unknown"


@dataclass(frozen=True)
class ContradictionRecord:
    claim: str
    conflicting_claim: str
    resolution_status: str = "OPEN"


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
