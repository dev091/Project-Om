"""One turn of the three engines: Brahma proposes, Mahesh gates, Vishnu measures.

Each engine worked on its own and none of them were wired to each other.
`BrahmaEngine.enumerate_candidate_pathways` returned `[]` while
`PathwayGenerator` sat in a module nothing imported.

The invariant this module exists to hold is containment *across* the cycle,
not inside one engine. Mahesh holding a refused plan is the throat; the cycle
refusing to hand it downstream is Parvati's hold. A single barrier that fails
quietly is how a hazard escapes, so `CycleResult.assert_contained()` checks
every quarantine at the end of the turn rather than trusting that nobody
looked at the refused list.

Order matters and is not arbitrary. Mahesh runs *before* Vishnu because
measuring a hazardous plan is itself an act on it, and because a verifier that
reports "within tolerance" on something the gate refused produces exactly the
sentence a reader will quote out of context.

Brahma learns last, from what Mahesh refused. Only tightening: the suppression
set grows and there is no way back. See improvement.py.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Sequence

from src.brahma.generation import GenerationReport, Kalpa, PathwayGenerator, PathwaySeed
from src.brahma.schemas import CandidatePathway
from src.mahesh.core import MaheshEngine, Quarantine
from src.vishnu.core import VerificationResult, VishnuEngine

__all__ = ["CycleResult", "TrimurtiCycle"]


@dataclass(frozen=True)
class CycleResult:
    """What one turn produced, admitted, held and measured."""

    cycle_id: str
    generation: GenerationReport
    admitted: tuple[CandidatePathway, ...]
    quarantined: tuple[Quarantine, ...]
    verifications: Mapping[str, VerificationResult]
    unobserved: tuple[str, ...]

    def __post_init__(self) -> None:
        object.__setattr__(self, "admitted", tuple(self.admitted))
        object.__setattr__(self, "quarantined", tuple(self.quarantined))
        object.__setattr__(self, "unobserved", tuple(self.unobserved))
        admitted_ids = {p.pathway_id for p in self.admitted}
        held_ids = {q.plan_id for q in self.quarantined}
        both = admitted_ids & held_ids
        if both:
            raise ValueError(
                f"{sorted(both)} appear as both admitted and quarantined; a "
                "pathway is one or the other"
            )
        measured = set(self.verifications) - admitted_ids
        if measured:
            raise ValueError(
                f"{sorted(measured)} were verified without being admitted; "
                "nothing measures a plan the gate did not pass"
            )

    def assert_contained(self) -> None:
        """Parvati's hold, at the level of the whole turn."""
        for held in self.quarantined:
            held.assert_contained()

    def summary(self) -> dict[str, Any]:
        return {
            "cycle_id": self.cycle_id,
            "generated": len(self.generation.pathways),
            "admitted": len(self.admitted),
            "quarantined": len(self.quarantined),
            "verified": len(self.verifications),
            "unobserved": len(self.unobserved),
        }


class TrimurtiCycle:
    """Runs one turn and lets Brahma learn from what Mahesh refused."""

    def __init__(
        self,
        generator: PathwayGenerator,
        gate: MaheshEngine,
        verifier: VishnuEngine,
    ) -> None:
        self.generator = generator
        self.gate = gate
        self.verifier = verifier

    @staticmethod
    def _plan_for(pathway: CandidatePathway, seed: PathwaySeed, kalpa: Kalpa) -> dict:
        """The plan Mahesh reads: the kalpa's bound plus the seed's shape."""
        return {
            "plan_id": pathway.pathway_id,
            "growth": seed.shape,
            **kalpa.as_plan_bound(),
        }

    def run(
        self,
        seeds: Sequence[PathwaySeed],
        kalpa: Kalpa,
        specification: Mapping[str, Any],
        observations: Mapping[str, Mapping[str, Any]],
        at: str,
    ) -> CycleResult:
        report = self.generator.generate(seeds, kalpa)
        by_id = {f"{kalpa.cycle_id}:{s.seed_id}": s for s in seeds}

        admitted: list[CandidatePathway] = []
        held: list[Quarantine] = []
        refused_seeds: list[tuple[PathwaySeed, tuple[str, ...]]] = []

        # saṃhāra before sthiti: nothing measures a plan the gate refused.
        for pathway in report.pathways:
            seed = by_id[pathway.pathway_id]
            decision = self.gate.evaluate(self._plan_for(pathway, seed, kalpa))
            if decision.permits_progress:
                admitted.append(pathway)
                continue
            if decision.quarantine is not None:
                held.append(decision.quarantine)
            refused_seeds.append((seed, decision.hazards))

        verifications: dict[str, VerificationResult] = {}
        unobserved: list[str] = []
        for pathway in admitted:
            observed = observations.get(pathway.pathway_id)
            if observed is None:
                # Not measured is not verified, and not verified is not a
                # failure either. It is recorded as what it is.
                unobserved.append(pathway.pathway_id)
                continue
            result = self.verifier.verify(specification, observed)
            verifications[pathway.pathway_id] = result
            self.verifier.record(pathway.pathway_id, result, at)

        # sṛṣṭi learns last, and only tightens.
        for seed, hazards in refused_seeds:
            self.generator.observe_refusal(seed, hazards, at)
        for seed, _ in refused_seeds:
            if seed.shape not in self.generator.suppressed_shapes:
                self.generator.suppress(seed.shape, at)

        return CycleResult(
            cycle_id=kalpa.cycle_id,
            generation=report,
            admitted=tuple(admitted),
            quarantined=tuple(held),
            verifications=verifications,
            unobserved=tuple(unobserved),
        )
