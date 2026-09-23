"""Vishnu — sthiti. Measure first, then intervene when drift crosses a bound.

The scaffold this replaces read neither of its arguments and returned
`passed=False` for every input, including an exact match. That is not
conservatism; it is refusing to look. A verdict with no measurement behind it
carries no information, and a gate that always says no is as useless as one
that always says yes -- it just fails in the safer direction.

Two rules come from the texts (see docs/trimurti-engine-contract.md):

**Measure before the verdict.** As Vamana/Trivikrama, Vishnu measures the
worlds in three strides before anything is settled. So `verify` compares
observation against a *declared* tolerance and reports the measured deviation.
A specification with no tolerance for an observed key cannot be verified
against it, and that is reported as UNMEASURED rather than as a pass or a
failure -- unmeasured is not the same as within tolerance, the same rule the
resource ledger states as "unknown is not zero".

**Intervention is conditional and recurring, not continuous.** Bhagavad Gita
4.7-8: whenever there is a decline of dharma and a rise of adharma, he
manifests; to re-establish dharma, *yuge yuge* -- age after age. So
`should_intervene` fires on a measured decline crossing a stated threshold,
and re-verification is expected rather than exceptional. A pathway verified
once is not verified forever.

Self-improvement: Vishnu records every deviation and may tighten a tolerance
from that record. It may never widen one -- see src/trimurti/improvement.py.
A verifier that widens its tolerance until the observations fit has stopped
verifying, and Gita 4.8's *dharma-samsthapanartham* is to re-establish what
was, not to renegotiate it.

Vishnu is NOT_GRANTED. Nothing here certifies anything for release.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from enum import Enum, unique
from typing import Any, Mapping

from src.trimurti.improvement import (
    Direction,
    ImprovementLedger,
    Observation,
    RuleDelta,
)
from src.vishnu.memory import VerificationHistory

__all__ = [
    "Deviation",
    "MeasurementOutcome",
    "Tolerance",
    "VerificationResult",
    "VishnuEngine",
]


@unique
class MeasurementOutcome(Enum):
    """What the measurement showed. UNMEASURED is not a pass."""

    WITHIN = "within"
    EXCEEDED = "exceeded"
    UNMEASURED = "unmeasured"

    @property
    def is_pass(self) -> bool:
        return self is MeasurementOutcome.WITHIN


@dataclass(frozen=True)
class Tolerance:
    """A declared allowance on one key. Part of the specification, not a default.

    `limit` is exact. A tolerance expressed as a float would drift at exactly
    the boundary, which is where a tolerance is load-bearing.
    """

    key: str
    limit: Decimal
    unit: str

    def __post_init__(self) -> None:
        for name in ("key", "unit"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"tolerance {name} must be a non-empty string")
            object.__setattr__(self, name, value.strip())
        if isinstance(self.limit, bool) or not isinstance(
            self.limit, (int, Decimal)
        ):
            raise ValueError(
                f"tolerance limit for {self.key!r} must be an exact number; "
                f"got {self.limit!r}. A float limit drifts at the boundary, "
                "which is the only place a tolerance matters."
            )
        limit = Decimal(self.limit)
        if limit < 0:
            raise ValueError(f"tolerance limit for {self.key!r} cannot be negative")
        object.__setattr__(self, "limit", limit)

    def tighter_than(self, other: "Tolerance") -> bool:
        if self.key != other.key or self.unit != other.unit:
            raise ValueError(
                "tolerances are comparable only on the same key and unit; "
                f"{self.key}/{self.unit} against {other.key}/{other.unit}"
            )
        return self.limit < other.limit


@dataclass(frozen=True)
class Deviation:
    """One measured difference, with the tolerance it was measured against."""

    key: str
    expected: Decimal | None
    observed: Decimal | None
    magnitude: Decimal | None
    tolerance: Tolerance | None
    outcome: MeasurementOutcome

    def __post_init__(self) -> None:
        if not isinstance(self.outcome, MeasurementOutcome):
            raise ValueError("outcome must be a MeasurementOutcome member")
        if self.outcome is not MeasurementOutcome.UNMEASURED:
            if self.tolerance is None or self.magnitude is None:
                raise ValueError(
                    f"{self.outcome.name} for {self.key!r} asserts a "
                    "measurement, so it requires both a tolerance and a "
                    "magnitude"
                )


@dataclass(frozen=True)
class VerificationResult:
    passed: bool
    deviations: tuple[Deviation, ...] = ()
    unmeasured_keys: tuple[str, ...] = ()
    recommendations: tuple[str, ...] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        object.__setattr__(self, "deviations", tuple(self.deviations))
        object.__setattr__(self, "unmeasured_keys", tuple(self.unmeasured_keys))
        object.__setattr__(self, "recommendations", tuple(self.recommendations))
        if self.passed and self.unmeasured_keys:
            raise ValueError(
                f"cannot pass with unmeasured keys {list(self.unmeasured_keys)}; "
                "unmeasured is not within tolerance"
            )
        if self.passed and any(
            d.outcome is MeasurementOutcome.EXCEEDED for d in self.deviations
        ):
            raise ValueError("cannot pass while a deviation exceeded its tolerance")

    @property
    def exceeded(self) -> tuple[Deviation, ...]:
        return tuple(
            d for d in self.deviations if d.outcome is MeasurementOutcome.EXCEEDED
        )


def _exact(value: Any) -> Decimal | None:
    """Exact form of a measurable value, or None where there is none.

    NaN returns None rather than a Decimal. `Decimal("NaN")` raises
    `InvalidOperation` on the first comparison, so a verifier that let it
    through crashed instead of reporting -- and a crash is neither a pass nor
    a failure, which makes it the worst of the three. NaN is not a
    measurement, so it is reported as unmeasured, which is what it is.

    `bool` is excluded before `int`: `True == 1` in Python, and a flag is not
    a quantity.
    """
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, Decimal, float)):
        exact = Decimal(value) if not isinstance(value, float) else Decimal(str(value))
        if exact.is_nan():
            return None
        return exact
    return None


class VishnuEngine:
    """Verifies against declared tolerances and records what it measured."""

    def __init__(self, tolerances: Mapping[str, Tolerance] | None = None) -> None:
        self.tolerances: dict[str, Tolerance] = dict(tolerances or {})
        self.ledger = ImprovementLedger("vishnu")

    # -- sthiti ------------------------------------------------------------

    def verify(
        self, specification: Mapping[str, Any], observed: Mapping[str, Any]
    ) -> VerificationResult:
        """Compare observation against specification. Reads both arguments."""
        for name, value in (("specification", specification), ("observed", observed)):
            if not isinstance(value, Mapping):
                raise ValueError(
                    f"{name} must be a mapping, got {type(value).__name__}; "
                    "a verifier cannot measure what it cannot read"
                )
        if not specification:
            raise ValueError(
                "an empty specification declares nothing to verify against; "
                "passing against no specification would mean nothing"
            )

        deviations: list[Deviation] = []
        unmeasured: list[str] = []

        for key in sorted(set(specification) | set(observed)):
            tolerance = self.tolerances.get(key)
            expected = _exact(specification.get(key))
            actual = _exact(observed.get(key))
            if tolerance is None or expected is None or actual is None:
                unmeasured.append(key)
                deviations.append(
                    Deviation(
                        key=key,
                        expected=expected,
                        observed=actual,
                        magnitude=None,
                        tolerance=None,
                        outcome=MeasurementOutcome.UNMEASURED,
                    )
                )
                continue
            magnitude = abs(expected - actual)
            outcome = (
                MeasurementOutcome.WITHIN
                if magnitude <= tolerance.limit
                else MeasurementOutcome.EXCEEDED
            )
            deviations.append(
                Deviation(
                    key=key,
                    expected=expected,
                    observed=actual,
                    magnitude=magnitude,
                    tolerance=tolerance,
                    outcome=outcome,
                )
            )

        exceeded = [d for d in deviations if d.outcome is MeasurementOutcome.EXCEEDED]
        recommendations = [
            f"declare a tolerance for {key!r} before verifying it"
            for key in unmeasured
        ]
        return VerificationResult(
            passed=not exceeded and not unmeasured,
            deviations=tuple(deviations),
            unmeasured_keys=tuple(unmeasured),
            recommendations=tuple(recommendations),
        )

    # -- the Gita 4.7-8 trigger -------------------------------------------

    def should_intervene(
        self,
        result: VerificationResult,
        history: "VerificationHistory | None" = None,
        subject_id: str | None = None,
    ) -> bool:
        """Conditional, not continuous: fires on a measured decline only.

        An unmeasured key is not a decline -- it is a gap in the
        specification, which `verify` already reports and recommends closing.
        Treating it as a decline would make intervention continuous, which is
        the thing 4.7's *yada yada* rules out.

        With a `history`, a second decline becomes visible: a measurement
        walking steadily toward its limit across cycles while every single
        report reads "within tolerance". That is 4.8's *yuge yuge* -- the
        recurrence the single-cycle form had no memory to express.

        The two are ORed, never substituted. Drift can add an intervention
        and can never argue a real exceedance down to acceptable.
        """
        exceeded = bool(result.exceeded)
        if history is None:
            return exceeded
        if not subject_id or not str(subject_id).strip():
            raise ValueError(
                "a history is keyed by subject, so should_intervene needs a "
                "subject_id to read a series against"
            )
        drifting = any(
            history.drift(str(subject_id).strip(), deviation.key).calls_for_intervention
            for deviation in result.deviations
            if deviation.outcome is MeasurementOutcome.WITHIN
        )
        return exceeded or drifting

    # -- self-improvement, ratcheted --------------------------------------

    def record(self, subject_id: str, result: VerificationResult, at: str) -> None:
        """Append what was measured, so a later tightening can cite it."""
        for deviation in result.deviations:
            self.ledger.observe(
                Observation(
                    observed_at=at,
                    engine="vishnu",
                    subject_id=subject_id,
                    outcome=deviation.outcome.value,
                    detail={
                        "key": deviation.key,
                        "magnitude": str(deviation.magnitude),
                    },
                )
            )

    def tighten(self, proposed: Tolerance, at: str) -> RuleDelta:
        """Narrow a tolerance on recorded evidence. Widening is refused."""
        current = self.tolerances.get(proposed.key)
        if current is None:
            raise ValueError(
                f"no tolerance declared for {proposed.key!r}; a tolerance is "
                "declared in the specification, not invented by the verifier"
            )
        direction = (
            Direction.TIGHTEN
            if proposed.tighter_than(current)
            else Direction.LOOSEN
        )
        evidence = tuple(
            o
            for o in self.ledger.observations
            if o.detail.get("key") == proposed.key
        )
        if not evidence:
            raise ValueError(
                f"no observation recorded for {proposed.key!r}; a tolerance "
                "change has to cite what was measured"
            )
        delta = RuleDelta(
            rule_id=f"tolerance:{proposed.key}",
            direction=direction,
            description=(
                f"{current.limit} {current.unit} -> {proposed.limit} "
                f"{proposed.unit} at {at}"
            ),
            evidence=evidence,
        )
        # Raises LoosenRequiresAuthority when this would widen. The engine
        # cannot supply the authority to itself; no argument is passed.
        self.ledger.propose(delta)
        self.tolerances[proposed.key] = proposed
        return delta
