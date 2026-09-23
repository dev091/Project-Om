"""Vishnu across cycles: the decline no single measurement shows.

`VishnuEngine.verify` judges one observation against one tolerance, which is
correct and, on its own, blind in a specific way: a measurement can walk
steadily toward its limit for weeks while every day's report reads "within
tolerance". Each report is right. The decline is real. Nothing catches it.

Bhagavad Gītā 4.7-8 says intervention comes *yadā yadā* -- whenever dharma
declines -- and *yuge yuge*, age after age. The recurrence is the part the
single-cycle engine could not express, because it had no memory to recur
against.

## The rule, and why it is this one

**Monotonic approach.** Consecutive measurements moving toward the limit,
never away, with the last strictly closer than the first. A direction, not a
threshold.

That is deliberately weaker than a trend test. A slope, a control chart or a
significance level all need a distribution this project has not established
for any quantity it measures, and a statistic nobody can justify is worse
than no statistic: it produces a number that looks like evidence. Direction
needs no distribution and is checkable by reading the series.

**Drift only ever adds an intervention.** It cannot report "fine" for
something a single measurement already failed, and `should_intervene` ORs
rather than replaces. Preservation tightens; it does not negotiate. Same
ratchet as `src/trimurti/improvement.py`.

**Too few points is INSUFFICIENT, not STABLE.** Two measurements are not a
trend, and calling that stable would be absence of evidence read as evidence
of absence -- the rule the resource ledger states as "unknown is not zero".

The history is append-only and exact. Magnitudes are `Decimal`, since a
series walking toward a limit in small steps is exactly where float drift
would fabricate or hide the direction being measured.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from enum import Enum, unique

__all__ = ["DriftVerdict", "Measurement", "VerificationHistory"]

#: Fewer than this many points is not a trend. Three is the smallest number
#: that can show a direction rather than a single step.
MIN_WINDOW = 3


@unique
class DriftVerdict(Enum):
    """What a series of within-tolerance measurements shows.

    Plain `Enum`: a verdict must not compare equal to its name, and
    INSUFFICIENT must not be mistaken for STABLE by anything that treats
    these as strings.
    """

    APPROACHING = "approaching"
    RECEDING = "receding"
    STABLE = "stable"
    INSUFFICIENT = "insufficient"

    @property
    def calls_for_intervention(self) -> bool:
        return self is DriftVerdict.APPROACHING

    @property
    def is_reassuring(self) -> bool:
        """INSUFFICIENT is deliberately neither. Not knowing is not knowing."""
        return self in (DriftVerdict.RECEDING, DriftVerdict.STABLE)


@dataclass(frozen=True)
class Measurement:
    """One recorded deviation, with the limit it was measured against."""

    subject_id: str
    key: str
    magnitude: Decimal
    limit: Decimal
    at: str

    def __post_init__(self) -> None:
        for name in ("subject_id", "key", "at"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{name} must be a non-empty string")
            object.__setattr__(self, name, value.strip())
        for name in ("magnitude", "limit"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, (int, Decimal)):
                raise ValueError(
                    f"{name} must be exact; a float series walking toward a "
                    "limit in small steps is where drift would be fabricated "
                    "or hidden by rounding"
                )
            object.__setattr__(self, name, Decimal(value))
        if self.limit <= 0:
            raise ValueError("a limit must be positive")
        if self.magnitude < 0:
            raise ValueError("a magnitude is a distance and cannot be negative")
        if self.magnitude > self.limit:
            raise ValueError(
                f"{self.key} magnitude {self.magnitude} exceeds its limit "
                f"{self.limit}; that is already an exceedance, which verify() "
                "reports. Drift is about measurements that pass"
            )


class VerificationHistory:
    """Append-only series, one per (subject, key). Nothing is ever replaced."""

    def __init__(self) -> None:
        self._series: dict[tuple[str, str], list[Measurement]] = {}

    def record(
        self,
        subject_id: str,
        key: str,
        magnitude: Decimal,
        limit: Decimal,
        at: str,
    ) -> Measurement:
        measurement = Measurement(
            subject_id=subject_id, key=key, magnitude=magnitude, limit=limit, at=at
        )
        self._series.setdefault(
            (measurement.subject_id, measurement.key), []
        ).append(measurement)
        return measurement

    def series(self, subject_id: str, key: str) -> tuple[Measurement, ...]:
        """The recorded measurements, oldest first. Unknown series are empty."""
        return tuple(self._series.get((subject_id, key), ()))

    def drift(
        self, subject_id: str, key: str, window: int = MIN_WINDOW
    ) -> DriftVerdict:
        """What the most recent `window` measurements show, as a direction."""
        if isinstance(window, bool) or not isinstance(window, int):
            raise ValueError("window must be an int")
        if window < MIN_WINDOW:
            raise ValueError(
                f"a trend needs at least three points; {window} shows a step, "
                "not a direction"
            )
        recent = self.series(subject_id, key)[-window:]
        if len(recent) < window:
            # Not enough to say anything. Deliberately not STABLE: absence of
            # evidence is not evidence of absence.
            return DriftVerdict.INSUFFICIENT

        magnitudes = [m.magnitude for m in recent]
        pairs = list(zip(magnitudes, magnitudes[1:]))
        if all(later >= earlier for earlier, later in pairs):
            # Non-decreasing is not enough; the series has to have moved.
            if magnitudes[-1] > magnitudes[0]:
                return DriftVerdict.APPROACHING
            return DriftVerdict.STABLE
        if all(later <= earlier for earlier, later in pairs):
            if magnitudes[-1] < magnitudes[0]:
                return DriftVerdict.RECEDING
            return DriftVerdict.STABLE
        # A step backward breaks the monotonic claim. Not a trend.
        return DriftVerdict.STABLE

    def summary(self) -> dict[str, str]:
        return {
            f"{subject}:{key}": self.drift(subject, key).name
            for subject, key in sorted(self._series)
        }
