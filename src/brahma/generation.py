"""Brahma — sṛṣṭi. Bounded generation that cannot assert what it cannot link.

`BrahmaEngine.enumerate_candidate_pathways` returns `[]` and says nothing
about why. That is correct behaviour reported as silence: a caller cannot tell
"no sourced input was supplied" from "the generator is a stub". This module
makes the reason explicit and puts a bound on generation.

Two rules from the texts (see docs/trimurti-engine-contract.md):

**Creation is cyclical and bounded, not open-ended.** Brahma's day, a *kalpa*,
ends in dissolution and the cycle repeats. So a generator declares its bound
before it runs. An unbounded generator is not Brahma; it is precisely what
Mahesh exists to refuse, and `MaheshEngine` rejects a plan carrying no
declared bound.

**A creator who overstates what he made loses standing.** In the Puranic
contest over the infinite *jyotirliṅga*, Brahma claims to have reached the top
and is cursed for the claim -- not for failing, since Vishnu also failed and
said so. So a generated pathway may assert an evidence grade only where it
links a source. That rule already lives in `CandidatePathway.__post_init__`;
this module never constructs above SPECULATIVE without linkage, so the two
agree by construction rather than by coincidence.

**Nothing here invents chemistry.** A pathway is emitted only from a supplied
`PathwaySeed` that already carries its own sourced assumption. Given no seeds,
generation yields nothing and states that as the reason. Inventing a plausible
pathway would be the fabrication this project forbids, and a plausible
fabrication is worse than an empty list because it looks like progress.

Self-improvement: Brahma records which seeds Mahesh refused and stops emitting
that shape. On its own authority the suppression set only grows -- see
src/trimurti/improvement.py; only an IndependentReview can withdraw a learned
suppression (revise_suppression).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, unique
from typing import Any, Iterable, Sequence

from src.brahma.schemas import CandidatePathway, EvidenceState, ResearchAssumption
from src.trimurti.improvement import (
    Direction,
    ImprovementLedger,
    IndependentReview,
    Observation,
    RuleDelta,
)

__all__ = [
    "GenerationReport",
    "Kalpa",
    "NoResultKind",
    "NoResultReason",
    "PathwaySeed",
    "PathwayGenerator",
]


@unique
class NoResultKind(Enum):
    """Why an input produced no pathway. Counted, never parsed out of prose.

    Only kinds that something in this repository actually produces are
    declared. The brief also names an incompatible target, a model
    limitation and a scientifically invalid premise; nothing here detects
    those yet, and declaring a kind with no producer would be a DECLARED
    entry that reads as a capability. Add each one with its producer.
    """

    #: No seed was supplied, or a seed's assumption links no source.
    MISSING_EVIDENCE = "missing-evidence"
    #: The seed's shape was learned as refused by Mahesh.
    SUPPRESSED = "suppressed"
    #: The kalpa's declared bound was reached.
    BUDGET_EXHAUSTED = "budget-exhausted"
    #: No generator is attached to the kernel.
    ABSENT_ADAPTER = "absent-adapter"


class NoResultReason(str):
    """A reason: text for a reader, a `kind` for a count.

    A `str` subclass on purpose. Every existing reader -- the blueprint's
    missing_knowledge, the daily report, tests that search reasons for a
    phrase -- treats a reason as text, and it still is. The classification
    rides along, and `GenerationReport` refuses a reason without one, so free
    text can no longer stand in for a classified reason.
    """

    kind: NoResultKind
    seed_id: str | None

    def __new__(
        cls, kind: NoResultKind, text: str, seed_id: str | None = None
    ) -> "NoResultReason":
        if not isinstance(kind, NoResultKind):
            raise ValueError(
                f"kind must be a NoResultKind member, got {kind!r}; a string "
                "that names a kind is not one"
            )
        if not isinstance(text, str) or not text.strip():
            raise ValueError("a reason states itself; blank text says nothing")
        if seed_id is not None and (
            not isinstance(seed_id, str) or not seed_id.strip()
        ):
            raise ValueError("seed_id, when given, must be a non-empty string")
        reason = super().__new__(cls, text)
        object.__setattr__(reason, "kind", kind)
        object.__setattr__(reason, "seed_id", seed_id)
        return reason

    def __setattr__(self, name: str, value: Any) -> None:
        raise AttributeError("a NoResultReason is immutable")

    def __reduce__(self):
        # copy and pickle rebuild through __new__, so the kind survives.
        return (NoResultReason, (self.kind, str(self), self.seed_id))


@dataclass(frozen=True)
class Kalpa:
    """The declared bound on one generation cycle. Brahma's day.

    Declared before generation, not discovered during it. `MaheshEngine`
    refuses a plan that carries no bound, and this is the bound it means.
    """

    max_pathways: int
    cycle_id: str

    def __post_init__(self) -> None:
        if not isinstance(self.cycle_id, str) or not self.cycle_id.strip():
            raise ValueError("a kalpa must be identified")
        object.__setattr__(self, "cycle_id", self.cycle_id.strip())
        if isinstance(self.max_pathways, bool) or not isinstance(
            self.max_pathways, int
        ):
            raise ValueError("max_pathways must be an int")
        if self.max_pathways <= 0:
            raise ValueError(
                "a kalpa bounds creation, so max_pathways must be positive; "
                "zero or negative declares no cycle at all"
            )

    def as_plan_bound(self) -> dict[str, Any]:
        """The bound in the vocabulary `MaheshEngine` reads."""
        return {"max_generations": self.max_pathways}


@dataclass(frozen=True)
class PathwaySeed:
    """An input a pathway may be generated from, carrying its own evidence.

    The seed supplies the assumption. The generator never manufactures one,
    which is what keeps it from asserting evidence that does not exist.
    """

    seed_id: str
    name: str
    description: str
    assumption: ResearchAssumption
    shape: str

    def __post_init__(self) -> None:
        for name in ("seed_id", "name", "description", "shape"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"seed {name} must be a non-empty string")
            object.__setattr__(self, name, value.strip())
        if not isinstance(self.assumption, ResearchAssumption):
            raise ValueError("a seed carries a ResearchAssumption, not a claim")

    @property
    def is_sourced(self) -> bool:
        return bool(getattr(self.assumption, "source_ids", None))


@dataclass(frozen=True)
class GenerationReport:
    """What was generated, and — always — why anything was not.

    An empty `pathways` with an empty `reasons` is refused: silence about
    producing nothing is the defect this module was written to remove.
    """

    cycle_id: str
    pathways: tuple[CandidatePathway, ...]
    reasons: tuple[str, ...]
    bound: int

    def __post_init__(self) -> None:
        object.__setattr__(self, "pathways", tuple(self.pathways))
        object.__setattr__(self, "reasons", tuple(self.reasons))
        if not self.pathways and not self.reasons:
            raise ValueError(
                "generation produced nothing and gave no reason; a caller "
                "cannot tell an empty input from a broken generator"
            )
        if len(self.pathways) > self.bound:
            raise ValueError(
                f"generated {len(self.pathways)} pathways against a declared "
                f"bound of {self.bound}; the kalpa is the bound, not a hint"
            )
        for reason in self.reasons:
            if not isinstance(reason, NoResultReason):
                raise ValueError(
                    f"reason {reason!r} is not classified; free text cannot be "
                    "counted, routed or acted on -- give it a NoResultKind"
                )

    def reason_counts(self) -> dict[NoResultKind, int]:
        """How many inputs produced nothing, by kind."""
        counts: dict[NoResultKind, int] = {}
        for reason in self.reasons:
            counts[reason.kind] = counts.get(reason.kind, 0) + 1
        return counts


class PathwayGenerator:
    """Bounded, evidence-only generation with a growing suppression set."""

    def __init__(self, suppressed_shapes: Iterable[str] = ()) -> None:
        if isinstance(suppressed_shapes, (str, bytes, bytearray)):
            raise ValueError("suppressed_shapes must be a sequence of shapes")
        self._suppressed: set[str] = {s.strip() for s in suppressed_shapes if s.strip()}
        # Suppressions learned from Mahesh's refusals, kept apart from the
        # ones this generator was constructed with: only a learned one can be
        # withdrawn on review. See revise_suppression.
        self._learned_shapes: set[str] = set()
        self.ledger = ImprovementLedger("brahma")

    @property
    def suppressed_shapes(self) -> tuple[str, ...]:
        return tuple(sorted(self._suppressed))

    def generate(self, seeds: Sequence[PathwaySeed], kalpa: Kalpa) -> GenerationReport:
        """Emit at most `kalpa.max_pathways`, and say why anything was skipped."""
        if isinstance(seeds, (str, bytes, bytearray)):
            raise ValueError("seeds must be a sequence of PathwaySeed records")
        # Materialised once. A generator is walked twice below, and the
        # second walk saw nothing: the caller got "generation produced
        # nothing and gave no reason" while their seed had in fact been
        # validated and then consumed. `if not seeds` is also always False
        # for a generator, so the empty case could not report itself either.
        seeds = tuple(seeds)
        # Checked before anything else, so a suppressed or unsourced seed
        # cannot hide a clash: two seeds sharing an id produced two pathways
        # sharing a pathway_id, and everything downstream keys on that id.
        seen: set[str] = set()
        for candidate in seeds:
            if not isinstance(candidate, PathwaySeed):
                raise ValueError("every seed must be a PathwaySeed record")
            if candidate.seed_id in seen:
                raise ValueError(
                    f"duplicate seed_id {candidate.seed_id!r}; pathway ids are "
                    "derived from it and the cycle keys observations, "
                    "quarantines and verifications on them"
                )
            seen.add(candidate.seed_id)
        pathways: list[CandidatePathway] = []
        reasons: list[NoResultReason] = []

        if not seeds:
            reasons.append(
                NoResultReason(
                    NoResultKind.MISSING_EVIDENCE,
                    "no seed supplied; nothing is generated from nothing, and "
                    "inventing a plausible pathway would assert evidence that "
                    "does not exist",
                )
            )

        for seed in seeds:
            # No type check here. The pass above has already rejected every
            # non-PathwaySeed in this same materialised tuple, so a second
            # copy of that guard is unreachable -- and an unreachable guard
            # reads as load-bearing while mutating it changes nothing.
            if seed.shape in self._suppressed:
                reasons.append(
                    NoResultReason(
                        NoResultKind.SUPPRESSED,
                        f"seed {seed.seed_id}: shape {seed.shape!r} suppressed",
                        seed.seed_id,
                    )
                )
                continue
            if not seed.is_sourced:
                # The jyotirliṅga rule. Not reaching a grade is fine; claiming
                # it is not. An unsourced seed yields nothing rather than a
                # SPECULATIVE placeholder that would still look like output.
                reasons.append(
                    NoResultReason(
                        NoResultKind.MISSING_EVIDENCE,
                        f"seed {seed.seed_id}: assumption links no source, so no "
                        "pathway may be asserted from it",
                        seed.seed_id,
                    )
                )
                continue
            if len(pathways) >= kalpa.max_pathways:
                reasons.append(
                    NoResultReason(
                        NoResultKind.BUDGET_EXHAUSTED,
                        f"seed {seed.seed_id}: kalpa bound of {kalpa.max_pathways} "
                        "reached; creation ends with the cycle",
                        seed.seed_id,
                    )
                )
                continue
            pathways.append(
                CandidatePathway(
                    pathway_id=f"{kalpa.cycle_id}:{seed.seed_id}",
                    name=seed.name,
                    description=seed.description,
                    # SPECULATIVE at emission. A generator has performed no
                    # measurement, so it has nothing to promote a grade with.
                    # Vishnu measures; Brahma proposes.
                    evidence_state=EvidenceState.SPECULATIVE,
                    assumptions=[seed.assumption],
                )
            )

        return GenerationReport(
            cycle_id=kalpa.cycle_id,
            pathways=tuple(pathways),
            reasons=tuple(reasons),
            bound=kalpa.max_pathways,
        )

    # -- self-improvement, ratcheted --------------------------------------

    def observe_refusal(self, seed: PathwaySeed, hazards: Sequence[str], at: str) -> None:
        """Record that Mahesh refused what this shape produced."""
        if not hazards:
            raise ValueError(
                "a refusal with no hazard is not a refusal; record what was "
                "wrong or record nothing"
            )
        self.ledger.observe(
            Observation(
                observed_at=at,
                engine="brahma",
                subject_id=seed.seed_id,
                outcome="refused-by-mahesh",
                detail={"shape": seed.shape, "hazards": tuple(hazards)},
            )
        )

    def suppress(self, shape: str, at: str) -> RuleDelta:
        """Stop emitting a shape, citing the refusals that motivated it.

        This is a TIGHTEN. Brahma itself cannot un-suppress: that would widen
        what it emits, which the ledger refuses without an authority this
        engine cannot grant itself. The one way out is `revise_suppression`,
        with an IndependentReview whose reviewer is not Brahma -- and after
        one, only refusals recorded later can suppress the shape again.
        """
        shape = str(shape).strip()
        if not shape:
            raise ValueError("a suppressed shape must be named")
        observations = self.ledger.observations
        last_review = max(
            (
                i
                for i, o in enumerate(observations)
                if o.detail.get("withdrawn_shape") == shape
            ),
            default=-1,
        )
        evidence = tuple(
            o
            for i, o in enumerate(observations)
            if i > last_review and o.detail.get("shape") == shape
        )
        if not evidence:
            since = " since its independent review" if last_review >= 0 else ""
            raise ValueError(
                f"no refusal recorded for shape {shape!r}{since}; suppression "
                "has to cite what went wrong"
            )
        delta = RuleDelta(
            rule_id=f"suppress:{shape}",
            direction=Direction.TIGHTEN,
            description=f"stop emitting shape {shape!r} at {at}",
            evidence=evidence,
        )
        self.ledger.propose(delta)
        self._suppressed.add(shape)
        self._learned_shapes.add(shape)
        return delta

    def revise_suppression(
        self, shape: str, review: IndependentReview, at: str
    ) -> RuleDelta:
        """Withdraw a learned suppression that independent review found false.

        A hypothesis suppressed in error would otherwise never be proposed
        again, and enough of those leave Brahma with nothing to propose. The
        withdrawal is a LOOSEN on the reviewer's authority -- never Brahma's
        -- recorded under `withdrawn_shape` so it never counts as a refusal.
        A shape suppressed at construction was declared by whoever built this
        generator, and is not withdrawable here.
        """
        if not isinstance(review, IndependentReview):
            raise ValueError(
                "a learned suppression is withdrawn only by an IndependentReview"
            )
        review.require_independent_of("brahma")
        shape = str(shape).strip()
        if shape not in self._learned_shapes:
            if shape in self._suppressed:
                raise ValueError(
                    f"{shape!r} was suppressed at construction, not learned; it "
                    "changes where the generator is built, not by a runtime review"
                )
            raise ValueError(f"no learned suppression {shape!r} to withdraw")
        record = Observation(
            observed_at=at,
            engine="brahma",
            subject_id=review.review_id,
            outcome="suppression-withdrawn-on-review",
            detail={
                "withdrawn_shape": shape,
                "reviewer": review.reviewer,
                "finding": review.finding,
                "examined": review.examined,
            },
        )
        self.ledger.observe(record)
        delta = RuleDelta(
            rule_id=f"suppress:{shape}",
            direction=Direction.LOOSEN,
            description=(
                f"withdraw learned suppression of {shape!r} on review "
                f"{review.review_id} by {review.reviewer} at {at}"
            ),
            evidence=(record,),
        )
        self.ledger.propose(delta, authority=review.reviewer)
        self._suppressed.discard(shape)
        self._learned_shapes.discard(shape)
        return delta
