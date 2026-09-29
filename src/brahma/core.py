"""Brahma Engine v0 Phase 1 research kernel.

Simulation-first, evidence-aware, and fail-closed. This module does not claim
physical capabilities that have not been demonstrated.
"""

from __future__ import annotations

from src.council.evidence import EvidenceIndex

from .decomposition import build_multiscale_graph
from .evidence_adapter import BlueprintEvidenceReport, audit_blueprint_evidence
from .feasibility import classify_blueprint, rank_pathways
from .generation import NoResultKind, NoResultReason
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

    def __init__(
        self,
        code_revision: str = "unknown",
        generator=None,
        seeds=(),
        kalpa=None,
        evidence_index: EvidenceIndex | None = None,
        level_charters=(),
    ) -> None:
        self.code_revision = code_revision
        # Generation is optional and off by default, so a kernel built the
        # old way fingerprints exactly as it did before. When a generator is
        # attached it must come with a declared kalpa: creation is bounded,
        # and an unbounded generator is what Mahesh exists to refuse.
        if generator is not None and kalpa is None:
            raise ValueError(
                "a pathway generator requires a declared kalpa; creation is "
                "bounded, and a generator with no cycle bound is exactly what "
                "MaheshEngine refuses"
            )
        self.generator = generator
        self.seeds = tuple(seeds)
        self.kalpa = kalpa
        #: Reasons from the most recent generation, surfaced into the
        #: blueprint's missing_knowledge so an empty pathway list is never
        #: silent.
        self._generation_reasons: tuple[str, ...] = ()
        # The Council evidence layer (architecture section 2.4). ``None`` means
        # no evidence is attached, which makes every blueprint record unsourced
        # by construction -- never implicitly sourced.
        self.evidence_index = evidence_index
        # A team's declaration that one claim describes one decomposition
        # level. Declared, never inferred: a claim whose statement mentions
        # "molecular" does not thereby describe the molecular level.
        if isinstance(level_charters, (str, bytes, bytearray)):
            raise ValueError(
                "level_charters must be a sequence of LevelCharter records, "
                "not a bare string"
            )
        level_charters = tuple(level_charters)
        if level_charters and evidence_index is None:
            raise ValueError(
                "level charters were supplied with no evidence index to "
                "resolve them against; they would silently resolve nothing, "
                "which is worse than being told they cannot be used"
            )
        self.level_charters = level_charters

    def plan(self, request: BrahmaResearchRequest) -> BrahmaResearchBlueprint:
        graph = build_multiscale_graph(
            request, index=self.evidence_index, charters=self.level_charters
        )
        pathways = rank_pathways(self.enumerate_candidate_pathways(request))
        assumptions = self.initial_assumptions(request)
        uncertainties = self.initial_uncertainties(graph)
        contradictions: list[ContradictionRecord] = []
        missing = self.identify_missing_knowledge(graph, pathways)

        # Resolve every citing record against the Council evidence layer. Each
        # unsourced record, dangling citation, unsettled contradiction and
        # over-asserted pathway becomes an explicit missing-knowledge entry, so
        # a reader of the blueprint alone can tell what rests on nothing.
        report = self.audit_evidence(
            assumptions=assumptions, contradictions=contradictions, pathways=pathways
        )
        missing.extend(report.missing_knowledge_entries())

        provenance_inputs: dict = {
            "decomposition_nodes": len(graph),
            "pathway_count": len(pathways),
        }
        if self.evidence_index is not None:
            # Only recorded when evidence is actually attached, so a plan made
            # without an index keeps the fingerprint it had before this wiring.
            provenance_inputs["evidence"] = {
                "cited_source_ids": list(report.cited_source_ids()),
                "attested_source_ids": list(report.attested_source_ids()),
                "unsourced_records": list(report.unsourced_identities()),
                "dangling_records": list(report.dangling_identities()),
            }
        fingerprint = build_provenance_fingerprint(
            request,
            code_revision=self.code_revision,
            inputs=provenance_inputs,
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

    def audit_evidence(
        self,
        *,
        assumptions: list[ResearchAssumption],
        contradictions: list[ContradictionRecord],
        pathways: list[CandidatePathway],
    ) -> BlueprintEvidenceReport:
        """Resolve the blueprint's citing records against the evidence index."""
        return audit_blueprint_evidence(
            _CitingRecords(
                assumptions=assumptions,
                contradictions=contradictions,
                pathways=pathways,
            ),
            self.evidence_index,
        )

    def enumerate_candidate_pathways(self, request: BrahmaResearchRequest) -> list[CandidatePathway]:
        """Generate from supplied seeds, or say why nothing was generated.

        With no generator attached this still returns `[]`, which was always
        correct -- but it now records the reason, so a caller can tell "no
        generator was attached" from "the generator produced nothing".
        Silence about producing nothing was the actual defect.
        """
        if self.generator is None:
            self._generation_reasons = (
                NoResultReason(
                    NoResultKind.ABSENT_ADAPTER,
                    "no pathway generator is attached, so no pathway is proposed; "
                    "inventing one would assert evidence that does not exist",
                ),
            )
            return []
        report = self.generator.generate(self.seeds, self.kalpa)
        self._generation_reasons = report.reasons
        return list(report.pathways)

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
        # Why generation produced what it produced. Without this an empty
        # pathway list reads the same whether no generator was attached, no
        # seed was supplied, or every seed was suppressed.
        missing.extend(self._generation_reasons)
        missing.extend([
            "Resource and energy estimates",
            "Applicable validated simulation models",
        ])
        return missing


class _CitingRecords:
    """The citing records of a blueprint, before the blueprint is assembled.

    ``audit_blueprint_evidence`` accepts any object exposing ``assumptions``,
    ``contradictions`` and ``pathways``; this lets the engine audit the records
    it is about to place on a blueprint without constructing a throwaway one.
    """

    __slots__ = ("assumptions", "contradictions", "pathways")

    def __init__(self, *, assumptions, contradictions, pathways) -> None:
        self.assumptions = assumptions
        self.contradictions = contradictions
        self.pathways = pathways
