"""Brahma Engine v0 Phase 1 research kernel.

Simulation-first, evidence-aware, and fail-closed. This module does not claim
physical capabilities that have not been demonstrated.
"""

from __future__ import annotations

from .decomposition import build_multiscale_graph
from .feasibility import classify_blueprint, rank_pathways
from .provenance import build_provenance_fingerprint
from .schemas import (
    BrahmaResearchBlueprint,
    BrahmaResearchRequest,
    CandidatePathway,
    ContradictionRecord,
    ResearchAssumption,
    ResearchUncertainty,
)


class BrahmaEngine:
    """Phase 1 Brahma research kernel.

    The engine converts an intent into a conservative multiscale research
    blueprint. Domain-specific evidence and pathway generators can be injected
    later without changing the canonical contract.
    """

    def __init__(self, code_revision: str = "unknown") -> None:
        self.code_revision = code_revision

    def plan(self, request: BrahmaResearchRequest) -> BrahmaResearchBlueprint:
        graph = build_multiscale_graph(request)
        pathways = rank_pathways(self.enumerate_candidate_pathways(request))
        assumptions = self.initial_assumptions(request)
        uncertainties = self.initial_uncertainties(graph)
        contradictions: list[ContradictionRecord] = []
        missing = self.identify_missing_knowledge(graph, pathways)
        fingerprint = build_provenance_fingerprint(
            request,
            code_revision=self.code_revision,
            inputs={"decomposition_nodes": len(graph), "pathway_count": len(pathways)},
        )
        return BrahmaResearchBlueprint(
            request=request,
            decomposition_graph=graph,
            pathways=pathways,
            assumptions=assumptions,
            uncertainties=uncertainties,
            contradictions=contradictions,
            missing_knowledge=missing,
            evidence_state=classify_blueprint(pathways),
            provenance_fingerprint=fingerprint,
        )

    def enumerate_candidate_pathways(self, request: BrahmaResearchRequest) -> list[CandidatePathway]:
        # Phase 1 deliberately returns no invented pathway. Domain/evidence
        # adapters will populate this in later Phase 1 increments.
        return []

    def initial_assumptions(self, request: BrahmaResearchRequest) -> list[ResearchAssumption]:
        return [
            ResearchAssumption(
                statement="Requested target remains within the declared safe/legal scope",
                rationale=request.allowed_scope,
                critical=True,
                # Registered ledger identity. Deliberately carries no
                # source_ids: this is a declared policy scope, not a sourced
                # finding, and the ledger must report it as unsourced.
                assumption_id="ASM:SCOPE:SAFE_LEGAL_NONWEAPON_NONHUMAN:v1",
            )
        ]

    def initial_uncertainties(self, graph) -> list[ResearchUncertainty]:
        return [
            ResearchUncertainty(
                item=node.level,
                source="unresolved decomposition",
                impact="blocks pathway confidence",
            )
            for node in graph
            if node.name == "UNRESOLVED"
        ]

    def identify_missing_knowledge(self, graph, pathways) -> list[str]:
        missing = [
            f"Resolve {node.level} decomposition"
            for node in graph
            if node.name == "UNRESOLVED"
        ]
        if not pathways:
            missing.append("Evidence-backed candidate synthesis/fabrication pathways")
        missing.extend([
            "Resource and energy estimates",
            "Applicable validated simulation models",
        ])
        return missing
