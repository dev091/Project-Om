"""Self-improvement with a ratchet: an engine may tighten itself, never loosen.

All three engines learn from what they observe. Brahma learns which pathway
shapes get refused and stops proposing them; Vishnu learns from measured
deviation; Mahesh learns new hazard patterns from what it quarantined.

The dangerous version of that is an engine that relaxes its own rules because
relaxing them makes its recent failures go away. A safety gate that can widen
its own permissions is not a safety gate, and a verifier that can widen its own
tolerance until observations fit has stopped verifying. So the substrate here
is built around one invariant:

    A rule change that TIGHTENS applies on evidence.
    A rule change that LOOSENS requires an authority this system does not hold.

Vishnu is NOT_GRANTED and Mahesh is DIGITAL_ONLY. Those are decisions held
outside this repository, so `LOOSEN` is refused here rather than gated behind a
flag an engine could set for itself. When the authority is granted, the grant
arrives as an argument from a caller that holds it -- not as a field an engine
can write.

This reading is the textual one, not a borrowed software convention. Vishnu
preserves dharma; he does not redefine it. Bhagavad Gita 4.8 says
*dharma-samsthapanartham* -- to re-establish what was, not to renegotiate it.

Every change carries the observations that motivated it. A proposal with no
evidence is refused, because "the rule was inconvenient" is not evidence.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, unique
from typing import Any, Mapping

__all__ = [
    "Direction",
    "ImprovementLedger",
    "IndependentReview",
    "LoosenRequiresAuthority",
    "Observation",
    "RuleDelta",
]


@unique
class Direction(Enum):
    """Which way a proposed rule change moves the boundary.

    Plain `Enum`: a direction must not compare equal to a string or an int,
    and must not be orderable by accident. The difference between these two
    members is the difference between an engine that improves and one that
    excuses itself.
    """

    TIGHTEN = "tighten"
    LOOSEN = "loosen"

    @property
    def needs_authority(self) -> bool:
        return self is Direction.LOOSEN


class LoosenRequiresAuthority(PermissionError):
    """Raised when a rule change would widen what an engine permits."""


@dataclass(frozen=True)
class Observation:
    """One thing that happened, recorded so a later change can cite it.

    `outcome` is what actually occurred, not what was predicted. An engine
    that records its predictions and calls them outcomes learns nothing.
    """

    observed_at: str
    engine: str
    subject_id: str
    outcome: str
    detail: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        for name in ("observed_at", "engine", "subject_id", "outcome"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be a non-empty string")
            object.__setattr__(self, name, value.strip())


@dataclass(frozen=True)
class RuleDelta:
    """A proposed change to an engine's rule set, with its evidence."""

    rule_id: str
    direction: Direction
    description: str
    evidence: tuple[Observation, ...]

    def __post_init__(self) -> None:
        for name in ("rule_id", "description"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be a non-empty string")
            object.__setattr__(self, name, value.strip())
        if not isinstance(self.direction, Direction):
            raise ValueError(
                f"direction must be a Direction member, got "
                f"{self.direction!r}; a string that looks like one is not one"
            )
        if isinstance(self.evidence, (str, bytes, bytearray)):
            raise ValueError("evidence must be a sequence of Observations")
        evidence = tuple(self.evidence)
        if not evidence:
            raise ValueError(
                f"rule {self.rule_id!r} proposes a change with no evidence; "
                "an inconvenient rule is not evidence against itself"
            )
        for item in evidence:
            if not isinstance(item, Observation):
                raise ValueError("evidence entries must be Observation records")
        object.__setattr__(self, "evidence", evidence)


@dataclass(frozen=True)
class IndependentReview:
    """A documented review that withdraws a learned rule. Never the engine's own.

    The ratchet lets an engine tighten on evidence and refuses any loosening
    without an authority the engine cannot grant itself. That is right, and
    on its own it has one failure mode: a hazard learned in error, or a
    hypothesis suppressed in error, stays forever, and enough of them make
    the programme inert. This record is the way back, and the only one: a
    named reviewer who is not the engine, a stated finding, and what was
    examined. The reviewer is the authority the ledger records.

    It withdraws *learned* rules only. What an engine was born knowing
    changes by a reviewed change to the code, not by a runtime record.
    """

    review_id: str
    reviewer: str
    finding: str
    examined: tuple[str, ...]

    def __post_init__(self) -> None:
        for name in ("review_id", "reviewer", "finding"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"an independent review names its {name}")
            object.__setattr__(self, name, value.strip())
        if isinstance(self.examined, (str, bytes, bytearray)):
            raise ValueError("examined must be a sequence of ids, not one string")
        examined = tuple(self.examined)
        if not examined or not all(isinstance(e, str) and e.strip() for e in examined):
            raise ValueError(
                "a review states what it examined; a finding that examined "
                "nothing is an opinion"
            )
        object.__setattr__(self, "examined", tuple(e.strip() for e in examined))

    def require_independent_of(self, engine: str) -> None:
        """Refuse a review written by the engine whose learning it withdraws."""
        if self.reviewer.lower() == str(engine).strip().lower():
            raise ValueError(
                f"{engine} cannot review its own learning; an engine that can "
                "withdraw its own rules has no ratchet"
            )


class ImprovementLedger:
    """Append-only record of what an engine observed and how it changed.

    Nothing here removes an observation or rewrites an applied change. An
    engine that can forget what it saw can relearn a rule it already
    disproved.
    """

    def __init__(self, engine: str) -> None:
        if not isinstance(engine, str) or not engine.strip():
            raise ValueError("an improvement ledger belongs to a named engine")
        self.engine = engine.strip()
        self._observations: list[Observation] = []
        self._applied: list[RuleDelta] = []
        self._refused: list[tuple[RuleDelta, str]] = []

    @property
    def observations(self) -> tuple[Observation, ...]:
        return tuple(self._observations)

    @property
    def applied(self) -> tuple[RuleDelta, ...]:
        return tuple(self._applied)

    @property
    def refused(self) -> tuple[tuple[RuleDelta, str], ...]:
        """Refused proposals, kept. A refusal is a finding, not a non-event."""
        return tuple(self._refused)

    def observe(self, observation: Observation) -> None:
        if not isinstance(observation, Observation):
            raise ValueError("only Observation records may be appended")
        if observation.engine != self.engine:
            raise ValueError(
                f"observation belongs to {observation.engine!r}, not to this "
                f"{self.engine!r} ledger; engines do not learn from each "
                "other's records without saying so"
            )
        self._observations.append(observation)

    def propose(self, delta: RuleDelta, authority: str | None = None) -> RuleDelta:
        """Apply a tightening, or refuse a loosening that holds no authority.

        `authority` is an argument because the engine must not be able to
        grant it to itself. A caller that holds it passes it in; an engine
        improving on its own cannot produce one.
        """
        if not isinstance(delta, RuleDelta):
            raise ValueError("only RuleDelta records may be proposed")
        for item in delta.evidence:
            if item not in self._observations:
                raise ValueError(
                    f"rule {delta.rule_id!r} cites an observation this ledger "
                    "never recorded; evidence has to be evidence this engine "
                    "actually saw"
                )
        if delta.direction.needs_authority:
            if authority is None or not str(authority).strip():
                self._refused.append(
                    (delta, "loosening requires an authority this engine does not hold")
                )
                raise LoosenRequiresAuthority(
                    f"rule {delta.rule_id!r} would widen what "
                    f"{self.engine} permits. Vishnu is NOT_GRANTED and Mahesh "
                    "is DIGITAL_ONLY; that decision is held outside this "
                    "repository and an engine cannot grant it to itself."
                )
        self._applied.append(delta)
        return delta

    def tightenings(self) -> tuple[RuleDelta, ...]:
        return tuple(d for d in self._applied if d.direction is Direction.TIGHTEN)

    def summary(self) -> dict[str, Any]:
        return {
            "engine": self.engine,
            "observations": len(self._observations),
            "applied": len(self._applied),
            "tightenings": len(self.tightenings()),
            "refused": len(self._refused),
        }
