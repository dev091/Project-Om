"""Whether a review panel is big enough -- answered, or honestly refused.

`QuorumPolicy.min_agents = 3` is a number with nothing behind it. Three
reviewers reduce the escape rate by an unknown factor in an unknown
direction, because nothing here has ever measured a reviewer. That is not a
small gap: below a single-unit accuracy of 0.5, adding reviewers makes the
panel *worse*, so the sign of `min_agents=3` is unknown, not merely its size.

Two measured numbers decide it:

  q    one checker's false-approve rate
  rho  the correlation between checkers' errors

and with them the escape rate through `k` checkers follows a common-cause
model -- with probability `rho` they all miss the same thing, having looked
at the same framing, and otherwise they miss independently:

    escape(k) = rho*q + (1 - rho) * q**k

The second term vanishes as `k` grows and the first does not, so **`rho*q` is
a floor no panel size can cross**. A target below the floor is not reached by
adding reviewers at any cost; it is reached by separating them or by
improving the single reviewer. Which of those is arithmetic, not taste.

Neither q nor rho may be assumed here. Both arrive as `MeasuredRate`, which
carries the run it came from, and every verdict is computed against the
**upper bound** of the interval rather than the point estimate: a claim that
survives only the flattering end of its own uncertainty is not a claim.

Nothing in this module runs a reviewer or invents a rate. With no
measurement it returns UNMEASURED, which is the current true state of this
project's Council.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from enum import Enum, unique

__all__ = [
    "MeasuredRate",
    "PanelAssessment",
    "Sufficiency",
    "Zone",
    "assess_panel",
    "wilson_bounds",
]

#: 95% two-sided. Stated once so the interval and its label cannot drift.
Z95 = 1.959963984540054


def wilson_bounds(failures: int, trials: int, z: float = Z95) -> tuple[float, float]:
    """Wilson score interval for `failures` in `trials`.

    Wilson, not the normal approximation: at zero observed failures the
    normal approximation reports a width of zero, which is exactly where the
    answer is needed and exactly where it is most wrong. Zero failures in ten
    is compatible with a true rate of 27.75%.

    Kept in step with `skills/fidelity-calibration/calibrate.py` by a test
    that asserts the two agree; the skill ships a standalone CLI and the
    engine cannot import from it.
    """
    if isinstance(failures, bool) or isinstance(trials, bool):
        raise ValueError("failures and trials are counts, not flags")
    if not isinstance(failures, int) or not isinstance(trials, int):
        raise ValueError("failures and trials must be integer counts")
    if trials <= 0:
        raise ValueError("trials must be positive; nothing was measured otherwise")
    if not 0 <= failures <= trials:
        raise ValueError(
            f"failures={failures} is not between 0 and trials={trials}"
        )
    denominator = trials + z * z
    center = (failures + z * z / 2) / denominator
    half = (z / denominator) * math.sqrt(
        failures * (trials - failures) / trials + z * z / 4
    )
    # Exact at the ends rather than clamped: in real arithmetic center and
    # half are equal at zero failures, but in binary they differ by ~7e-18,
    # which puts the lower bound above the observed 0%.
    low = 0.0 if failures == 0 else max(0.0, center - half)
    high = 1.0 if failures == trials else min(1.0, center + half)
    return low, high


@unique
class Zone(Enum):
    """Where a checker ran relative to the work it judged.

    Recorded, never converted into a correlation. A zone label is a fact
    about the wiring; `rho` is a measurement. Reading one off the other
    would be assuming the number this module exists to demand.
    """

    SHARED = "shared"
    SEPARATE_CONTEXT = "separate_context"
    SEPARATE_EVIDENCE = "separate_evidence"

    @property
    def is_separate(self) -> bool:
        return self is not Zone.SHARED


@unique
class Sufficiency(Enum):
    """Whether this panel reaches the target. UNMEASURED is not a pass."""

    UNMEASURED = "unmeasured"
    BELOW_FLOOR = "below_floor"
    INSUFFICIENT = "insufficient"
    SUFFICIENT = "sufficient"

    @property
    def permits_claim(self) -> bool:
        return self is Sufficiency.SUFFICIENT


@dataclass(frozen=True)
class MeasuredRate:
    """A rate with the run behind it. A bare float cannot be one."""

    failures: int
    trials: int
    subject: str

    def __post_init__(self) -> None:
        if not isinstance(self.subject, str) or not self.subject.strip():
            raise ValueError(
                "a measured rate names what was measured; an anonymous rate "
                "cannot be attributed, re-measured or disputed"
            )
        object.__setattr__(self, "subject", self.subject.strip())
        wilson_bounds(self.failures, self.trials)  # validates the counts

    @property
    def point(self) -> float:
        return self.failures / self.trials

    @property
    def lower(self) -> float:
        return wilson_bounds(self.failures, self.trials)[0]

    @property
    def upper(self) -> float:
        """The end a claim has to survive."""
        return wilson_bounds(self.failures, self.trials)[1]

    def __str__(self) -> str:
        return (
            f"{self.subject}: {self.failures}/{self.trials} = "
            f"{self.point:.2%} [{self.lower:.2%}, {self.upper:.2%}] at 95%"
        )


@dataclass(frozen=True)
class PanelAssessment:
    """What this panel achieves, or why that cannot be said."""

    checkers: int
    target: float
    sufficiency: Sufficiency
    detail: str
    zones: tuple[Zone, ...] = ()
    escape_rate: float | None = None
    floor: float | None = None
    required_checkers: int | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "zones", tuple(self.zones))
        if not isinstance(self.sufficiency, Sufficiency):
            raise ValueError("sufficiency must be a Sufficiency member")
        if self.sufficiency is Sufficiency.UNMEASURED and self.escape_rate is not None:
            raise ValueError(
                "an UNMEASURED panel cannot carry an escape rate; a number "
                "here would be read as a measurement two pages later"
            )
        if self.sufficiency.permits_claim and self.escape_rate is None:
            raise ValueError(
                "SUFFICIENT asserts a measured escape rate and must carry it"
            )
        if not self.detail.strip():
            raise ValueError("an assessment states why it reached its verdict")

    @property
    def all_shared(self) -> bool:
        """Every checker ran inside the context that produced the work."""
        return bool(self.zones) and not any(zone.is_separate for zone in self.zones)


def escape_rate(q: float, checkers: int, rho: float) -> float:
    """Common-cause escape rate through `checkers` vetoers."""
    for name, value in (("q", q), ("rho", rho)):
        if not 0.0 <= float(value) <= 1.0:
            raise ValueError(f"{name}={value} is not a probability")
    if isinstance(checkers, bool) or not isinstance(checkers, int) or checkers < 1:
        raise ValueError("checkers must be a positive integer count")
    return rho * q + (1.0 - rho) * q**checkers


def assess_panel(
    checkers: int,
    target: float,
    false_approve: MeasuredRate | None = None,
    correlation: MeasuredRate | None = None,
    zones: tuple[Zone, ...] = (),
) -> PanelAssessment:
    """Size a review panel against a target escape rate.

    Returns UNMEASURED unless *both* rates were measured. That is the
    current state of this project's Council and the honest report of it.
    """
    if isinstance(checkers, bool) or not isinstance(checkers, int) or checkers < 1:
        raise ValueError("checkers must be a positive integer count")
    if not 0.0 < float(target) < 1.0:
        raise ValueError("target must be an escape rate strictly between 0 and 1")
    zones = tuple(zones)
    if zones and len(zones) != checkers:
        raise ValueError(
            f"{len(zones)} zones recorded for {checkers} checkers; a panel "
            "whose wiring is half-known cannot be audited"
        )
    for zone in zones:
        if not isinstance(zone, Zone):
            raise ValueError("every recorded zone must be a Zone member")

    missing = [
        name
        for name, rate in (("false-approve rate", false_approve),
                           ("error correlation", correlation))
        if rate is None
    ]
    if missing:
        return PanelAssessment(
            checkers=checkers,
            target=float(target),
            sufficiency=Sufficiency.UNMEASURED,
            zones=zones,
            detail=(
                f"{' and '.join(missing)} never measured, so the escape rate "
                f"of {checkers} checkers is unknown -- including its sign. "
                "See skills/fidelity-calibration for the protocol and its "
                "cost."
            ),
        )

    # The upper bound, not the point estimate. A panel that only clears its
    # target at the flattering end of its own interval has not cleared it.
    q = false_approve.upper
    rho = correlation.upper
    limit = rho * q
    achieved = escape_rate(q, checkers, rho)

    if float(target) <= limit:
        return PanelAssessment(
            checkers=checkers,
            target=float(target),
            sufficiency=Sufficiency.BELOW_FLOOR,
            zones=zones,
            escape_rate=achieved,
            floor=limit,
            detail=(
                f"target {target:.4%} is at or below the floor {limit:.4%} "
                f"imposed by correlation {rho:.4g}; no number of checkers "
                "reaches it. Separate the zones or improve the single checker."
            ),
        )

    needed = checkers
    while escape_rate(q, needed, rho) >= float(target) and needed < 1000:
        needed += 1
    reached = escape_rate(q, needed, rho) < float(target)

    if achieved < float(target):
        return PanelAssessment(
            checkers=checkers,
            target=float(target),
            sufficiency=Sufficiency.SUFFICIENT,
            zones=zones,
            escape_rate=achieved,
            floor=limit,
            required_checkers=checkers,
            detail=(
                f"{checkers} checkers escape {achieved:.4%}, under the "
                f"{target:.4%} target, using the upper bound of both "
                "measured rates."
            ),
        )
    return PanelAssessment(
        checkers=checkers,
        target=float(target),
        sufficiency=Sufficiency.INSUFFICIENT,
        zones=zones,
        escape_rate=achieved,
        floor=limit,
        required_checkers=needed if reached else None,
        detail=(
            f"{checkers} checkers escape {achieved:.4%}, above the "
            f"{target:.4%} target; "
            + (f"{needed} would reach it." if reached else
               "no panel under 1000 reaches it.")
        ),
    )
