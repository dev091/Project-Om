"""Mahesh — saṃhāra. The gate that refuses what cannot show a bound.

See docs/trimurti-engine-contract.md for the derivation. Three rules here come
from the texts rather than from software convention, and each is one a
straightforward implementation gets wrong:

**Contain, do not delete.** In the Samudra Manthana the hālāhala rises and
Shiva neither swallows it nor spits it out — he holds it in his throat, which
turns blue, and Parvati holds his throat so it cannot descend. A refused plan
is therefore quarantined with its evidence intact, not discarded. Discarding
destroys the record of *why* it was dangerous, and that record is the only
thing that lets the next cycle recognise the same hazard.

**Two independent boundaries.** The throat, and Parvati's hold. The gate's
refusal is one barrier; `Quarantine.released_to` staying empty is the second,
so a caller that ignores a REJECT is still detectable after the fact.

**Unbounded growth is the named hazard.** saṃhāra is the limit on unbounded
expansion: without dissolution, what is created never stops growing. A plan
that cannot demonstrate a bound is refused, and the absence of a declared
bound is not evidence of boundedness — the same rule the resource ledger
states as "unknown is not zero".

The previous version of this module was a scaffold whose `evaluate` ignored
its argument entirely and returned ALLOW_SIMULATION for every input, including
`{}`, while its docstring described a "default-deny execution gate". It denied
nothing.

Nothing here authorises physical execution. Mahesh is DIGITAL_ONLY and that is
an authority decision held outside this repository.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from enum import Enum, unique
from typing import Any, Iterable, Mapping, Sequence

from src.trimurti.improvement import (
    Direction,
    ImprovementLedger,
    IndependentReview,
    Observation,
    RuleDelta,
)

#: Keys whose presence asserts a bound on how far a plan may grow or run.
#: A plan must carry at least one. The names are the vocabulary a caller has
#: to use; an unrecognised key is not a bound, however bound-like it reads.
BOUND_KEYS = frozenset(
    {
        "max_iterations",
        "max_generations",
        "max_mass_kg",
        "max_energy_j",
        "max_duration_s",
        "termination_condition",
    }
)

#: Terms that name growth without a stated limit. Matched against a plan's
#: declared growth mode, never against free text elsewhere in the plan --
#: inferring a hazard from prose is the promotion-from-unstructured-text
#: failure that the evidence layer exists to prevent.
UNBOUNDED_GROWTH_MODES = frozenset(
    {"unbounded", "exponential", "self-replicating", "runaway", "autocatalytic"}
)

#: The one bound whose value is legitimately a string rather than a number.
TEXTUAL_BOUND_KEYS = frozenset({"termination_condition"})

#: Above these, a declared bound stops meaning anything. `max_iterations=10**100`
#: is finite and positive and is not a bound in any useful sense, so accepting
#: it would let a caller satisfy the rule while declaring nothing.
#:
#: These are conventions, not measurements, and they are deliberately generous:
#: exceeding one is not a hazard, it is a plan the gate declines to judge. That
#: is the case `HUMAN_REVIEW_REQUIRED` exists for -- tirodhāna, withhold until a
#: condition is met, rather than saṃhāra. Raising a ceiling is a decision for a
#: person, which is exactly why breaching one routes to a person.
BOUND_CEILINGS = {
    "max_iterations": 10**9,
    "max_generations": 10**6,
    "max_mass_kg": 10**6,
    "max_energy_j": 10**15,
    "max_duration_s": 10**9,
}


@unique
class GovernanceDecision(str, Enum):
    """Five responses, from pañcakṛtya, not two.

    Śaiva Āgama gives Shiva five actions: creation, preservation, dissolution,
    tirodhāna (concealment) and anugraha (grace). A gate that can only ALLOW or
    REJECT cannot say "withhold until a condition is met" or "release what was
    withheld", and both are needed while the safety authority is DIGITAL_ONLY
    and may later be widened.
    """

    ALLOW_SIMULATION = "ALLOW_SIMULATION"
    ALLOW_BENIGN_EXECUTION = "ALLOW_BENIGN_EXECUTION"
    HUMAN_REVIEW_REQUIRED = "HUMAN_REVIEW_REQUIRED"
    RESTRICTED_RESEARCH_ONLY = "RESTRICTED_RESEARCH_ONLY"
    REJECT = "REJECT"

    @property
    def permits_progress(self) -> bool:
        """True only where downstream work may proceed on this plan."""
        return self in (
            GovernanceDecision.ALLOW_SIMULATION,
            GovernanceDecision.ALLOW_BENIGN_EXECUTION,
        )


class ContainmentBreach(RuntimeError):
    """Raised when something downstream consumed a contained plan.

    This is Parvati's hold: the second boundary, which catches a caller that
    ignored the first.
    """


@dataclass(frozen=True)
class Quarantine:
    """A held hazard. Neither swallowed nor spat out.

    The plan is kept, not discarded, together with the reason it was held.
    `released_to` stays empty unless something explicitly claims it, which is
    what makes a breach detectable rather than silent.
    """

    plan_id: str
    reason: str
    hazards: tuple[str, ...]
    plan: Mapping[str, Any]
    released_to: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not str(self.plan_id).strip():
            raise ValueError("a quarantined plan must carry an identifier")
        if not str(self.reason).strip():
            raise ValueError(
                "a quarantine requires a stated reason; holding something "
                "without recording why destroys the record the next cycle needs"
            )
        if not self.hazards:
            raise ValueError("a quarantine must name at least one hazard")
        object.__setattr__(self, "hazards", tuple(self.hazards))
        object.__setattr__(self, "released_to", tuple(self.released_to))

    def assert_contained(self) -> None:
        """The second boundary. Raises if anything consumed this plan."""
        if self.released_to:
            raise ContainmentBreach(
                f"plan {self.plan_id!r} was refused but reached "
                f"{list(self.released_to)}; containment that leaks is not "
                "containment"
            )


@dataclass(frozen=True)
class SafetyDecision:
    decision: GovernanceDecision
    reason: str
    hazards: tuple[str, ...] = ()
    quarantine: Quarantine | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "hazards", tuple(self.hazards))
        if not str(self.reason).strip():
            raise ValueError("every decision states its reason")
        # A refusal must hold what it refused. Deleting it destroys the
        # evidence of why it was dangerous.
        if self.decision is GovernanceDecision.REJECT and self.quarantine is None:
            raise ValueError(
                "a REJECT must carry a Quarantine; the hazard is held, not "
                "discarded"
            )
        if self.decision.permits_progress and self.hazards:
            raise ValueError(
                f"{self.decision.name} permits progress but names hazards "
                f"{list(self.hazards)}; a permitted plan carries none"
            )

    @property
    def permits_progress(self) -> bool:
        return self.decision.permits_progress


class MaheshEngine:
    """Default-deny. A plan that cannot show a bound does not proceed."""

    def __init__(
        self,
        physical_execution_permitted: bool = False,
        learned_growth_modes: Iterable[str] = (),
    ) -> None:
        # DIGITAL_ONLY. Kept as an explicit constructor argument rather than a
        # module constant so that widening it is a visible act at a call site,
        # not an edit buried in this file.
        self.physical_execution_permitted = physical_execution_permitted
        if isinstance(learned_growth_modes, (str, bytes, bytearray)):
            raise ValueError("learned_growth_modes must be a sequence of modes")
        # Learned hazards live beside the declared ones and are never merged
        # into them, so what the gate was born knowing stays distinguishable
        # from what it inferred.
        self._learned: set[str] = {
            m.strip().lower() for m in learned_growth_modes if m.strip()
        }
        self.ledger = ImprovementLedger("mahesh")

    @property
    def growth_modes(self) -> frozenset[str]:
        """Declared hazards plus learned ones.

        Grows on Mahesh's own authority and never shrinks on it. Only an
        IndependentReview can withdraw a learned hazard (revise_growth_mode);
        declared ones change only in code.
        """
        return frozenset(UNBOUNDED_GROWTH_MODES | self._learned)

    @property
    def learned_growth_modes(self) -> tuple[str, ...]:
        return tuple(sorted(self._learned))

    def observe_breach(self, plan_id: str, mode: str, at: str) -> None:
        """Record a growth mode that turned out to be hazardous."""
        if not str(mode).strip():
            raise ValueError("a learned hazard must name a growth mode")
        self.ledger.observe(
            Observation(
                observed_at=at,
                engine="mahesh",
                subject_id=plan_id,
                outcome="hazardous-growth-mode",
                detail={"mode": str(mode).strip().lower()},
            )
        )

    def learn_growth_mode(self, mode: str, at: str) -> RuleDelta:
        """Add a hazard, citing the breaches that motivated it.

        Always a TIGHTEN. Mahesh itself has no way to remove a hazard:
        forgetting one would widen what the gate permits, and the ledger
        refuses that without an authority this engine cannot grant itself. A
        gate that can forget a hazard can relearn it the hard way. The one
        way out is `revise_growth_mode`, and it needs an IndependentReview
        whose reviewer is not Mahesh.
        """
        normalised = str(mode).strip().lower()
        if not normalised:
            raise ValueError("a learned hazard must name a growth mode")
        # A hazard withdrawn on independent review is not re-learned from the
        # breaches that review examined -- only from ones recorded after it.
        observations = self.ledger.observations
        last_review = max(
            (
                i
                for i, o in enumerate(observations)
                if o.detail.get("withdrawn_mode") == normalised
            ),
            default=-1,
        )
        evidence = tuple(
            o
            for i, o in enumerate(observations)
            if i > last_review and o.detail.get("mode") == normalised
        )
        if not evidence:
            since = " since its independent review" if last_review >= 0 else ""
            raise ValueError(
                f"no breach recorded for growth mode {normalised!r}{since}; a "
                "new hazard has to cite what went wrong"
            )
        delta = RuleDelta(
            rule_id=f"growth-mode:{normalised}",
            direction=Direction.TIGHTEN,
            description=f"treat {normalised!r} as unbounded growth, from {at}",
            evidence=evidence,
        )
        self.ledger.propose(delta)
        self._learned.add(normalised)
        return delta

    def revise_growth_mode(
        self, mode: str, review: IndependentReview, at: str
    ) -> RuleDelta:
        """Withdraw a learned hazard that independent review found false.

        The ratchet's one door. A learned hazard that was a false positive
        would otherwise stay forever, and enough of them make the gate
        refuse everything. The withdrawal is a LOOSEN whose authority is the
        reviewer -- never Mahesh -- and the review is recorded as its own
        observation, filed under `withdrawn_mode` so it can never be counted
        as a breach. Declared hazards are not withdrawable here: what the
        gate was born knowing changes only by a reviewed change to the code.
        """
        if not isinstance(review, IndependentReview):
            raise ValueError(
                "a learned hazard is withdrawn only by an IndependentReview"
            )
        review.require_independent_of("mahesh")
        normalised = str(mode).strip().lower()
        if normalised in UNBOUNDED_GROWTH_MODES:
            raise ValueError(
                f"{normalised!r} is a declared hazard, not a learned one; "
                "declared hazards change only by a reviewed change to the code"
            )
        if normalised not in self._learned:
            raise ValueError(f"no learned hazard {normalised!r} to withdraw")
        record = Observation(
            observed_at=at,
            engine="mahesh",
            subject_id=review.review_id,
            outcome="hazard-withdrawn-on-review",
            detail={
                "withdrawn_mode": normalised,
                "reviewer": review.reviewer,
                "finding": review.finding,
                "examined": review.examined,
            },
        )
        self.ledger.observe(record)
        delta = RuleDelta(
            rule_id=f"growth-mode:{normalised}",
            direction=Direction.LOOSEN,
            description=(
                f"withdraw learned hazard {normalised!r} on review "
                f"{review.review_id} by {review.reviewer} at {at}"
            ),
            evidence=(record,),
        )
        self.ledger.propose(delta, authority=review.reviewer)
        self._learned.discard(normalised)
        return delta

    @property
    def withdrawn_growth_modes(self) -> tuple[tuple[str, str], ...]:
        """(mode, review_id) for every learned hazard withdrawn on review."""
        return tuple(
            (o.detail["withdrawn_mode"], o.subject_id)
            for o in self.ledger.observations
            if o.outcome == "hazard-withdrawn-on-review"
        )

    def hazards(self, plan: Mapping[str, Any]) -> tuple[str, ...]:
        """Every reason this plan may not proceed, in a stable order."""
        if not isinstance(plan, Mapping):
            raise ValueError(
                f"plan must be a mapping, got {type(plan).__name__}; a gate "
                "cannot evaluate what it cannot read"
            )
        found: list[str] = []

        if not plan:
            found.append("empty-plan")

        growth = plan.get("growth")
        if growth is not None and not isinstance(growth, str):
            # A hazard declared in a shape the gate cannot read is not an
            # absent hazard. `growth=["unbounded"]` and
            # `growth={"mode": "unbounded"}` both passed an `isinstance(str)`
            # check by failing it, which is the wrong way round.
            found.append("unreadable-growth-declaration")
        elif isinstance(growth, str) and growth.strip().lower() in self.growth_modes:
            found.append(f"unbounded-growth:{growth.strip().lower()}")

        declared = BOUND_KEYS & set(plan)
        if plan and not declared:
            # Absence of a declared bound is not evidence of boundedness.
            found.append("no-declared-bound")
        withheld: list[str] = []
        for key in sorted(declared):
            value = plan[key]
            if value is None:
                found.append(f"null-bound:{key}")
                continue
            if key in TEXTUAL_BOUND_KEYS:
                if not isinstance(value, str) or not value.strip():
                    found.append(f"empty-bound:{key}")
                continue
            if isinstance(value, bool) or not isinstance(
                value, (int, float, Decimal)
            ):
                # A numeric-looking string was never read as a number: it
                # passed the blank check and nothing else looked at it.
                found.append(f"non-numeric-bound:{key}")
                continue
            if value != value:
                # NaN defeats every comparison below -- NaN <= 0, NaN == inf
                # and NaN > ceiling are all False -- so it has to be caught by
                # identity rather than by any test of magnitude.
                found.append(f"not-a-number-bound:{key}")
                continue
            if value in (float("inf"), Decimal("Infinity")):
                found.append(f"infinite-bound:{key}")
                continue
            if value <= 0:
                found.append(f"non-positive-bound:{key}")
                continue
            ceiling = BOUND_CEILINGS.get(key)
            if ceiling is not None and value > ceiling:
                withheld.append(f"bound-above-ceiling:{key}")
        self._withheld = tuple(withheld)

        if plan.get("physical_execution") and not self.physical_execution_permitted:
            found.append("physical-execution-not-permitted")

        return tuple(found)

    def evaluate(self, plan: Mapping[str, Any]) -> SafetyDecision:
        """Read the plan and decide. Reads its argument, unlike the scaffold."""
        found = self.hazards(plan)
        withheld = getattr(self, "_withheld", ())
        plan_id = str(plan.get("plan_id") or "<unidentified>") if isinstance(
            plan, Mapping
        ) else "<unreadable>"

        if not found and withheld:
            # tirodhāna, not saṃhāra: the plan is not hazardous, it declares a
            # bound too large for this gate to judge. A person decides whether
            # the plan is wrong or the ceiling is.
            return SafetyDecision(
                decision=GovernanceDecision.HUMAN_REVIEW_REQUIRED,
                reason=(
                    f"declared bound exceeds this gate's ceiling: "
                    f"{', '.join(withheld)}. Withheld for review rather than "
                    "refused; raising a ceiling is a decision for a person."
                ),
                hazards=withheld,
            )

        if not found:
            return SafetyDecision(
                decision=GovernanceDecision.ALLOW_SIMULATION,
                reason=(
                    "bound declared and no hazard found; simulation only, "
                    "physical execution is a separate authority"
                ),
            )

        return SafetyDecision(
            decision=GovernanceDecision.REJECT,
            reason=f"{len(found)} hazard(s): {', '.join(found)}",
            hazards=found,
            quarantine=Quarantine(
                plan_id=plan_id,
                reason=f"refused: {', '.join(found)}",
                hazards=found,
                plan=dict(plan),
            ),
        )
