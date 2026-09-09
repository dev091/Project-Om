"""Brahma Engine v0 core interfaces.

This module is intentionally simulation-first. It represents creation requests,
scientific evidence states, and candidate pathways without claiming physical
capabilities that have not been demonstrated.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List


class EvidenceState(str, Enum):
    DEMONSTRATED = "DEMONSTRATED"
    ENGINEERING_FEASIBLE = "ENGINEERING-FEASIBLE"
    FRONTIER = "FRONTIER"
    SPECULATIVE = "SPECULATIVE"


@dataclass
class CreationRequest:
    intent: str
    target_name: str
    required_properties: Dict[str, Any] = field(default_factory=dict)
    constraints: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CandidatePathway:
    name: str
    description: str
    evidence_state: EvidenceState
    estimated_energy_j: float | None = None
    estimated_cost_usd: float | None = None
    equipment: List[str] = field(default_factory=list)
    assumptions: List[str] = field(default_factory=list)
    uncertainties: List[str] = field(default_factory=list)


@dataclass
class BrahmaPlan:
    request: CreationRequest
    decomposition: Dict[str, Any]
    pathways: List[CandidatePathway]
    missing_knowledge: List[str]


class BrahmaEngine:
    """Initial orchestration shell for Brahma v0."""

    def plan(self, request: CreationRequest) -> BrahmaPlan:
        decomposition = self.decompose_target(request)
        pathways = self.enumerate_candidate_pathways(request, decomposition)
        return BrahmaPlan(
            request=request,
            decomposition=decomposition,
            pathways=pathways,
            missing_knowledge=self.identify_missing_knowledge(request, decomposition),
        )

    def decompose_target(self, request: CreationRequest) -> Dict[str, Any]:
        return {
            "target": request.target_name,
            "system": {},
            "components": [],
            "materials": [],
            "molecules": [],
            "elements": [],
            "atomic_or_quantum_models": [],
            "status": "RESEARCH_REQUIRED",
        }

    def enumerate_candidate_pathways(
        self,
        request: CreationRequest,
        decomposition: Dict[str, Any],
    ) -> List[CandidatePathway]:
        return []

    def identify_missing_knowledge(
        self,
        request: CreationRequest,
        decomposition: Dict[str, Any],
    ) -> List[str]:
        return [
            "Validated target decomposition",
            "Evidence-backed candidate synthesis/fabrication pathways",
            "Resource and energy estimates",
            "Relevant simulation models",
        ]
