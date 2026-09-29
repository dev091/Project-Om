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

Brahma learns last, from what Mahesh refused. Only tightening: the cycle never
shrinks the suppression set. The one way back is outside the cycle -- an
IndependentReview (see improvement.py), never the engines themselves.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, unique
from typing import Any, Mapping, Sequence

from src.brahma.generation import GenerationReport, Kalpa, PathwayGenerator, PathwaySeed
from src.brahma.schemas import CandidatePathway
from src.mahesh.core import MaheshEngine, Quarantine
from src.vishnu.core import VerificationResult, VishnuEngine

__all__ = ["CycleResult", "EngineError", "ErrorStage", "TrimurtiCycle"]


@unique
class ErrorStage(Enum):
    """Which verdict-producing call raised. Plain Enum: not a string."""

    GATE = "mahesh.evaluate"
    VERIFY = "vishnu.verify"


@dataclass(frozen=True)
class EngineError:
    """An engine call that raised instead of returning a verdict. Fail-closed.

    Neither a pass, nor a refusal, nor "unobserved": its own outcome. An
    error at the gate admits nothing -- and quarantines nothing, because the
    gate never decided. An error at the verifier verifies nothing -- and is
    not "unobserved", because the observation existed and the measurement
    failed. The exception type and message are kept, so a crash is recorded
    rather than lost; a crash read as a verdict is the failure this prevents.

    Timeouts are not covered. The engines run in-process and synchronously,
    and Python has no safe way to abandon a running call; a deadline belongs
    to the job that runs the cycle.
    """

    subject_id: str
    stage: ErrorStage
    error_type: str
    message: str

    def __post_init__(self) -> None:
        if not isinstance(self.subject_id, str) or not self.subject_id.strip():
            raise ValueError("an engine error identifies what errored")
        if not isinstance(self.stage, ErrorStage):
            raise ValueError(
                f"stage must be an ErrorStage member, got {self.stage!r}; a "
                "string that names a stage is not one"
            )
        if not isinstance(self.error_type, str) or not self.error_type.strip():
            raise ValueError("an engine error names its error_type")
        if not isinstance(self.message, str):
            raise ValueError("an engine error's message is text")

    @classmethod
    def from_exception(
        cls, subject_id: str, stage: ErrorStage, exc: Exception
    ) -> "EngineError":
        # An exception raised with no arguments has an empty str(); its repr
        # still says something, and an empty message reads as "no error".
        return cls(
            subject_id=subject_id,
            stage=stage,
            error_type=type(exc).__name__,
            message=str(exc) or repr(exc),
        )


@dataclass(frozen=True)
class CycleResult:
    """What one turn produced, admitted, held and measured."""

    cycle_id: str
    generation: GenerationReport
    admitted: tuple[CandidatePathway, ...]
    quarantined: tuple[Quarantine, ...]
    verifications: Mapping[str, VerificationResult]
    unobserved: tuple[str, ...]
    errored: tuple[EngineError, ...] = ()

    def __post_init__(self) -> None:
        object.__setattr__(self, "admitted", tuple(self.admitted))
        object.__setattr__(self, "quarantined", tuple(self.quarantined))
        object.__setattr__(self, "unobserved", tuple(self.unobserved))
        object.__setattr__(self, "errored", tuple(self.errored))
        self._check_errored()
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

    def _check_errored(self) -> None:
        """An error is its own outcome, so it overlaps with none of the others."""
        for error in self.errored:
            if not isinstance(error, EngineError):
                raise ValueError(
                    f"errored holds EngineError records, got {type(error).__name__}"
                )
        keys = [(e.subject_id, e.stage) for e in self.errored]
        if len(keys) != len(set(keys)):
            raise ValueError("the same engine error was recorded twice")
        admitted_ids = {p.pathway_id for p in self.admitted}
        at_gate = {e.subject_id for e in self.errored if e.stage is ErrorStage.GATE}
        at_verify = {e.subject_id for e in self.errored if e.stage is ErrorStage.VERIFY}
        if at_gate & admitted_ids:
            raise ValueError(
                f"{sorted(at_gate & admitted_ids)} errored at the gate and were "
                "admitted anyway; an error at the gate admits nothing"
            )
        held_ids = {q.plan_id for q in self.quarantined}
        if at_gate & held_ids:
            raise ValueError(
                f"{sorted(at_gate & held_ids)} errored at the gate and were "
                "quarantined; the gate never decided, so nothing was refused"
            )
        if at_verify - admitted_ids:
            raise ValueError(
                f"{sorted(at_verify - admitted_ids)} errored at the verifier "
                "without being admitted; only an admitted pathway reaches it"
            )
        if at_verify & set(self.verifications):
            raise ValueError(
                f"{sorted(at_verify & set(self.verifications))} both errored "
                "and were verified; an error is not a measurement"
            )
        if at_verify & set(self.unobserved):
            raise ValueError(
                f"{sorted(at_verify & set(self.unobserved))} errored at the "
                "verifier and are listed unobserved; the observation existed"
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
            "errored": len(self.errored),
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
        errored: list[EngineError] = []

        # saṃhāra before sthiti: nothing measures a plan the gate refused.
        for pathway in report.pathways:
            seed = by_id[pathway.pathway_id]
            try:
                decision = self.gate.evaluate(self._plan_for(pathway, seed, kalpa))
            except Exception as exc:  # noqa: BLE001 - fail-closed, and recorded
                # The gate did not decide. Nothing is admitted, nothing is
                # quarantined, and Brahma learns nothing: a crash is not a
                # hazard, and a suppression learned from one is permanent.
                errored.append(
                    EngineError.from_exception(pathway.pathway_id, ErrorStage.GATE, exc)
                )
                continue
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
            try:
                result = self.verifier.verify(specification, observed)
            except Exception as exc:  # noqa: BLE001 - fail-closed, and recorded
                # Measured nothing, so it is neither verified nor unobserved,
                # and nothing enters the verifier's ledger for it.
                errored.append(
                    EngineError.from_exception(pathway.pathway_id, ErrorStage.VERIFY, exc)
                )
                continue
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
            errored=tuple(errored),
        )
