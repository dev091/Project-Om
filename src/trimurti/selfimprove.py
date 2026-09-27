"""A measured self-improvement cycle: propose, measure, confirm once, decide.

The strength of a self-improving system is not its generator. A strong
generator scored by a weak evaluator produces confident garbage -- it learns
to please the score. A weak generator scored by a strong evaluator still
climbs. So this module builds the part that is strong regardless of what
proposes candidates:

    recorded baseline
      -> candidates scored on a DEV set
      -> one chosen by a rule declared before any data exists
      -> baseline and chosen scored ONCE on a SEALED holdout
      -> RETAIN only if the gain survives the holdout's own uncertainty
      -> otherwise REJECT, or NO_CHANGE -- both are correct outcomes

The candidate source is replaceable. Today it is a fixed search over
detector configurations. Tomorrow it can be a local model proposing
configurations through the proposer seam. Nothing about the evaluator, the
holdout or the acceptance rule changes when it is swapped, and the candidate
source never sees the holdout: it is generated only after selection is
finished, and scored exactly once.

A retained result is a **proposal with evidence**, not a self-applied edit.
Rewriting the production rule is a reviewed step, because a loop that can
rewrite what it is scored against has stopped being scored.

First target: Vishnu's drift detector. Its rule -- flag APPROACHING when the
last three magnitudes strictly rise -- fires on pure noise with probability
1/6, and a single noisy step backward hides a real drift. Both are measured
here rather than asserted.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import re
from dataclasses import asdict, dataclass, field
from enum import Enum, unique
from pathlib import Path
from typing import Callable, Iterable, Protocol, Sequence

from src.council.panel import wilson_bounds

__all__ = [
    "AcceptanceRule",
    "CycleRecord",
    "Decision",
    "DriftBenchmark",
    "MannKendallDetector",
    "MonotonicDetector",
    "RefiningProposer",
    "Score",
    "SlopeTDetector",
    "advance",
    "champion",
    "default_candidates",
    "detector_from_spec",
    "next_cycle",
    "run_cycle",
    "score_detector",
    "seeds_for",
    "verify_ledger",
]


# ---------------------------------------------------------------------------
# Detectors: the thing being improved
# ---------------------------------------------------------------------------


class Detector(Protocol):
    name: str
    spec: dict

    def flags(self, series: Sequence[float]) -> bool: ...


@dataclass(frozen=True)
class MonotonicDetector:
    """Vishnu's current rule, reproduced exactly.

    Flags when the last `window` values never decrease and the last exceeds
    the first. With window=3 this is `VerificationHistory.drift`'s APPROACHING
    branch, and a test holds the two equal on random series -- the baseline
    here must be the production rule, not a paraphrase of it.
    """

    window: int = 3

    def __post_init__(self) -> None:
        if isinstance(self.window, bool) or not isinstance(self.window, int):
            raise ValueError("window must be an int")
        if self.window < 3:
            raise ValueError("a trend needs at least three points")

    @property
    def name(self) -> str:
        return f"monotonic(w={self.window})"

    @property
    def spec(self) -> dict:
        return {"family": "monotonic", "window": self.window}

    def flags(self, series: Sequence[float]) -> bool:
        recent = list(series)[-self.window:]
        if len(recent) < self.window:
            return False
        for earlier, later in zip(recent, recent[1:]):
            if later < earlier:
                return False
        return recent[-1] > recent[0]


@dataclass(frozen=True)
class SlopeTDetector:
    """Least-squares slope over the last `window` points, one-sided t-test.

    Flags when the fitted slope is positive and its t-statistic exceeds
    `threshold`. Uses every point in the window rather than requiring each
    step to agree, which is why one noisy step does not hide a trend.

    Sums are accumulated in explicit loops. CPython 3.12's `sum()` uses
    compensated summation and 3.11's does not, so a threshold comparison
    built on `sum()` could flip between the local interpreter and CI.
    """

    window: int
    threshold: float

    def __post_init__(self) -> None:
        if isinstance(self.window, bool) or not isinstance(self.window, int):
            raise ValueError("window must be an int")
        if self.window < 4:
            raise ValueError(
                "a slope test needs at least four points: two are consumed by "
                "the fit, and fewer than two left leaves no residual to judge by"
            )
        if not (isinstance(self.threshold, (int, float))
                and not isinstance(self.threshold, bool)
                and self.threshold > 0):
            raise ValueError("threshold must be a positive number")

    @property
    def name(self) -> str:
        return f"slope_t(w={self.window},t>{self.threshold:g})"

    @property
    def spec(self) -> dict:
        return {"family": "slope_t", "window": self.window,
                "threshold": self.threshold}

    def flags(self, series: Sequence[float]) -> bool:
        y = list(series)[-self.window:]
        n = len(y)
        if n < self.window:
            return False
        mean_t = (n - 1) / 2.0
        mean_y = 0.0
        for value in y:
            mean_y += value
        mean_y /= n
        sxx = sxy = 0.0
        for i, value in enumerate(y):
            dt = i - mean_t
            sxx += dt * dt
            sxy += dt * (value - mean_y)
        slope = sxy / sxx
        if slope <= 0:
            return False
        rss = 0.0
        for i, value in enumerate(y):
            fitted = mean_y + slope * (i - mean_t)
            rss += (value - fitted) ** 2
        if rss == 0.0:
            return True  # a perfect rising line
        standard_error = math.sqrt(rss / (n - 2) / sxx)
        return slope / standard_error > self.threshold


@dataclass(frozen=True)
class MannKendallDetector:
    """Rank-based trend test over the last `window` points.

    S counts rising pairs minus falling pairs; the continuity-corrected
    z = (S - 1) / sqrt(n(n-1)(2n+5)/18) must exceed `threshold`. It uses only
    the order of values, never their size, so one wild reading moves S by at
    most n-1 -- the family to reach for when noise is heavy-tailed rather
    than Gaussian. Ties get no variance correction, which overstates the
    variance and so errs toward not flagging.

    S is an integer, so no floating sum is involved and the result cannot
    differ between CPython 3.11 and 3.12.
    """

    window: int
    threshold: float

    def __post_init__(self) -> None:
        if isinstance(self.window, bool) or not isinstance(self.window, int):
            raise ValueError("window must be an int")
        if self.window < 4:
            raise ValueError("a rank trend test needs at least four points")
        if not (isinstance(self.threshold, (int, float))
                and not isinstance(self.threshold, bool)
                and self.threshold > 0):
            raise ValueError("threshold must be a positive number")

    @property
    def name(self) -> str:
        return f"mann_kendall(w={self.window},z>{self.threshold:g})"

    @property
    def spec(self) -> dict:
        return {"family": "mann_kendall", "window": self.window,
                "threshold": self.threshold}

    def flags(self, series: Sequence[float]) -> bool:
        y = list(series)[-self.window:]
        n = len(y)
        if n < self.window:
            return False
        s = 0
        for i in range(n - 1):
            for j in range(i + 1, n):
                if y[j] > y[i]:
                    s += 1
                elif y[j] < y[i]:
                    s -= 1
        # No `s <= 0` guard: then z = (s - 1) / sd is negative and the
        # threshold is positive, so it cannot flag. A guard there was an
        # equivalent mutant -- deleting it changed nothing.
        variance = n * (n - 1) * (2 * n + 5) / 18.0
        return (s - 1) / math.sqrt(variance) > self.threshold


_FAMILIES = {
    "monotonic": MonotonicDetector,
    "slope_t": SlopeTDetector,
    "mann_kendall": MannKendallDetector,
}


def detector_from_spec(spec: dict) -> Detector:
    """Rebuild a detector from its recorded spec. Unknown families refuse."""
    if not isinstance(spec, dict) or spec.get("family") not in _FAMILIES:
        raise ValueError(f"unknown detector spec: {spec!r}")
    params = {k: v for k, v in spec.items() if k != "family"}
    return _FAMILIES[spec["family"]](**params)


def default_candidates() -> tuple[Detector, ...]:
    """The search space. The replaceable part of the loop."""
    out: list[Detector] = [MonotonicDetector(w) for w in (3, 4, 5, 6)]
    for window in (4, 5, 6, 8, 10):
        for threshold in (1.5, 2.0, 2.5, 3.0, 3.5):
            out.append(SlopeTDetector(window, threshold))
    return tuple(out)


# ---------------------------------------------------------------------------
# The benchmark: constructed ground truth
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class DriftBenchmark:
    """Labelled series whose truth is constructed, not inferred.

    The same principle as randomized benchmarking: the right answer is known
    before anything is scored, because it was built in. Stable series are
    `base + noise`; drifting series add a slope drawn from
    `[slope_lo, slope_hi]` per step.

    **What this is not.** Gaussian, independent, stationary noise is a
    declared model. Real instrument noise may be autocorrelated or
    heavy-tailed, and a detector that wins here has won *here*.
    """

    length: int = 10
    sigma: float = 0.3
    slope_lo: float = 0.05
    slope_hi: float = 0.25
    base: float = 10.0
    n_each: int = 2000

    def __post_init__(self) -> None:
        if self.length < 4:
            raise ValueError("series must be long enough for the widest window")
        if not self.sigma > 0:
            raise ValueError("noise must be positive or nothing is being tested")
        if not 0 < self.slope_lo <= self.slope_hi:
            raise ValueError("drift slopes must be positive and ordered")
        if self.n_each < 1:
            raise ValueError("a benchmark needs cases")

    def generate(self, seed: int) -> list[tuple[list[float], bool]]:
        rng = random.Random(seed)

        def normal() -> float:
            # Box-Muller over rng.random(). Only random() is guaranteed stable
            # across CPython versions; gauss() is not, and the benchmark must
            # be the same on the local interpreter and on CI.
            u1 = rng.random()
            while u1 <= 0.0:
                u1 = rng.random()
            u2 = rng.random()
            return math.sqrt(-2.0 * math.log(u1)) * math.cos(2.0 * math.pi * u2)

        cases: list[tuple[list[float], bool]] = []
        for _ in range(self.n_each):
            cases.append(
                ([self.base + self.sigma * normal() for _ in range(self.length)], False)
            )
        for _ in range(self.n_each):
            slope = self.slope_lo + (self.slope_hi - self.slope_lo) * rng.random()
            cases.append(
                ([self.base + slope * t + self.sigma * normal()
                  for t in range(self.length)], True)
            )
        return cases


# ---------------------------------------------------------------------------
# Scoring and the acceptance rule
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Score:
    """Counts, with the uncertainty they carry. Never a bare rate."""

    detected: int
    drifting: int
    false_alarms: int
    stable: int

    @property
    def tpr(self) -> float:
        return self.detected / self.drifting

    @property
    def fpr(self) -> float:
        return self.false_alarms / self.stable

    @property
    def tpr_bounds(self) -> tuple[float, float]:
        return wilson_bounds(self.detected, self.drifting)

    @property
    def fpr_bounds(self) -> tuple[float, float]:
        return wilson_bounds(self.false_alarms, self.stable)


def score_detector(detector: Detector,
                   cases: Sequence[tuple[Sequence[float], bool]]) -> Score:
    detected = drifting = false_alarms = stable = 0
    for series, is_drift in cases:
        flagged = detector.flags(series)
        if is_drift:
            drifting += 1
            detected += flagged
        else:
            stable += 1
            false_alarms += flagged
    if drifting == 0 or stable == 0:
        raise ValueError("scoring needs both drifting and stable cases")
    return Score(detected, drifting, false_alarms, stable)


@dataclass(frozen=True)
class AcceptanceRule:
    """Declared before any data is generated, and never tuned after.

    `alpha` caps the false-alarm rate: a candidate is eligible only if the
    **upper** bound of its false-alarm rate is at or below it. Among eligible
    candidates the one with the highest detection rate is chosen on dev.

    On the holdout it is retained only if the **lower** bound of its
    detection rate clears the **upper** bound of the baseline's -- a gain
    that survives both intervals, not one that fits inside them. That is
    deliberately conservative: a self-modifying system should be slow to
    believe it has improved.
    """

    alpha: float = 0.05

    def __post_init__(self) -> None:
        if not 0 < self.alpha < 1:
            raise ValueError("alpha must be strictly between 0 and 1")

    def eligible(self, score: Score) -> bool:
        return score.fpr_bounds[1] <= self.alpha

    def confirms(self, candidate: Score, baseline: Score) -> bool:
        return (self.eligible(candidate)
                and candidate.tpr_bounds[0] > baseline.tpr_bounds[1])


# ---------------------------------------------------------------------------
# The cycle
# ---------------------------------------------------------------------------


@unique
class Decision(Enum):
    RETAIN = "retain"
    REJECT = "reject"
    NO_CHANGE = "no_change"


@dataclass(frozen=True)
class CycleRecord:
    """Everything needed to audit the decision, or to repeat it.

    The plan -- baseline, candidate specs, dev margin -- is recorded whole,
    so `verify_ledger` can re-run the evaluator from the record alone,
    without trusting the proposer that produced it.
    """

    cycle_id: str
    date: str
    improvement_kind: str
    decision: Decision
    reason: str
    baseline: str
    baseline_spec: dict
    chosen: str | None
    chosen_spec: dict | None
    candidate_specs: tuple[dict, ...]
    candidates_evaluated: int
    dev_margin: float
    plan_rationale: tuple[str, ...]
    holdout_passes: int
    dev_seed: int
    holdout_seed: int
    benchmark: dict
    alpha: float
    baseline_dev: Score
    chosen_dev: Score | None
    baseline_holdout: Score | None
    chosen_holdout: Score | None
    dev_table: tuple[tuple[str, int, int], ...]
    limitations: tuple[str, ...] = field(default_factory=tuple)

    def to_json(self) -> str:
        data = asdict(self)
        data["decision"] = self.decision.value
        return json.dumps(data, sort_keys=True)


LIMITATIONS = (
    "Measured on a declared synthetic benchmark (independent Gaussian noise). "
    "Not validated on instrument data, which may be autocorrelated or heavy-tailed.",
    "A RETAIN is a proposal with evidence. It becomes the loop's champion -- "
    "the baseline the next cycle must beat -- but the production rule in "
    "src/vishnu/memory.py is unchanged until a reviewed commit adopts it.",
    "Candidates come from a rule-based proposer that reads the ledger. "
    "No model proposed anything.",
    "One agent designed the benchmark, the proposer and the rule. That is "
    "not independent corroboration.",
    "Seeds are derived publicly from the cycle number so every entry can be "
    "replayed. The holdout is sealed procedurally -- the proposer is never "
    "given it -- not cryptographically: anyone, the designer included, can "
    "compute a future holdout.",
)


def run_cycle(
    baseline: Detector,
    candidates: Iterable[Detector],
    dev_cases: Sequence[tuple[Sequence[float], bool]],
    holdout: Callable[[], Sequence[tuple[Sequence[float], bool]]],
    rule: AcceptanceRule,
    *,
    cycle_id: str,
    improvement_kind: str,
    dev_seed: int,
    holdout_seed: int,
    benchmark: dict,
    date: str = "",
    dev_margin: float = 0.0,
    plan_rationale: Sequence[str] = (),
) -> CycleRecord:
    """One improvement cycle. The holdout is built only after selection.

    `holdout` is a zero-argument callable on purpose: it is invoked exactly
    once, after every candidate has been scored on dev, so nothing selected
    on dev could have been shaped by it. Touching a holdout more than once
    turns it into a second dev set.

    `dev_margin` tightens *selection* on dev only: a candidate is chosen only
    if its dev false-alarm upper bound is at or below `alpha - dev_margin`.
    It belongs to the generator -- how cautiously it picks what to submit --
    and never touches the holdout test, which stays `rule.confirms`.
    """
    if not isinstance(rule, AcceptanceRule):
        raise ValueError("rule must be an AcceptanceRule declared in advance")
    if isinstance(dev_margin, bool) or not isinstance(dev_margin, (int, float)):
        raise ValueError("dev_margin must be a number")
    if not 0 <= dev_margin < rule.alpha:
        raise ValueError("dev_margin must be in [0, alpha)")
    base_dev = score_detector(baseline, dev_cases)

    pool: list[Detector] = []
    seen = {baseline.name}
    for c in candidates:
        if c.name not in seen:
            seen.add(c.name)
            pool.append(c)
    scored = [(c, score_detector(c, dev_cases)) for c in pool]
    ceiling = rule.alpha - dev_margin

    common = dict(
        cycle_id=cycle_id, date=date, improvement_kind=improvement_kind,
        baseline=baseline.name, baseline_spec=baseline.spec,
        candidate_specs=tuple(c.spec for c in pool),
        candidates_evaluated=len(scored), dev_margin=dev_margin,
        plan_rationale=tuple(plan_rationale),
        dev_seed=dev_seed, holdout_seed=holdout_seed, benchmark=benchmark,
        alpha=rule.alpha, baseline_dev=base_dev, limitations=LIMITATIONS,
        dev_table=tuple((c.name, sc.detected, sc.false_alarms)
                        for c, sc in scored),
    )

    eligible = [(c, sc) for c, sc in scored if sc.fpr_bounds[1] <= ceiling]
    if not eligible:
        return CycleRecord(
            decision=Decision.NO_CHANGE, chosen=None, chosen_spec=None,
            holdout_passes=0, chosen_dev=None, baseline_holdout=None,
            chosen_holdout=None,
            reason=f"no candidate kept its false-alarm upper bound at or "
                   f"below {ceiling:g} on dev",
            **common,
        )
    # Highest detection; ties go to the earlier, simpler entry in the space.
    best, best_dev = eligible[0]
    for candidate, sc in eligible[1:]:
        if sc.detected > best_dev.detected:
            best, best_dev = candidate, sc

    if rule.eligible(base_dev) and best_dev.detected <= base_dev.detected:
        return CycleRecord(
            decision=Decision.NO_CHANGE, chosen=best.name, chosen_spec=best.spec,
            holdout_passes=0, chosen_dev=best_dev, baseline_holdout=None,
            chosen_holdout=None,
            reason="the baseline already meets the rule and no eligible "
                   "candidate detects more on dev",
            **common,
        )

    held = holdout()
    base_hold = score_detector(baseline, held)
    best_hold = score_detector(best, held)
    if rule.confirms(best_hold, base_hold):
        decision = Decision.RETAIN
        reason = (
            f"on the sealed holdout, detection lower bound "
            f"{best_hold.tpr_bounds[0]:.4f} clears the baseline's upper bound "
            f"{base_hold.tpr_bounds[1]:.4f}, with false-alarm upper bound "
            f"{best_hold.fpr_bounds[1]:.4f} <= {rule.alpha:g}"
        )
    elif not rule.eligible(best_hold):
        decision = Decision.REJECT
        reason = (
            f"on the sealed holdout the chosen detector's false-alarm upper "
            f"bound {best_hold.fpr_bounds[1]:.4f} exceeds alpha {rule.alpha:g}"
        )
    else:
        decision = Decision.REJECT
        reason = (
            f"on the sealed holdout the detection lower bound "
            f"{best_hold.tpr_bounds[0]:.4f} does not clear the baseline's "
            f"upper bound {base_hold.tpr_bounds[1]:.4f}"
        )
    return CycleRecord(
        decision=decision, chosen=best.name, chosen_spec=best.spec,
        holdout_passes=1, chosen_dev=best_dev, baseline_holdout=base_hold,
        chosen_holdout=best_hold, reason=reason, **common,
    )


# ---------------------------------------------------------------------------
# Self-direction: the next cycle is planned from the ledger of past ones
# ---------------------------------------------------------------------------

PRODUCTION_BASELINE = {"family": "monotonic", "window": 3}
IMPROVEMENT_KIND = "detection policy: Vishnu drift rule (software policy)"
RULE = AcceptanceRule(alpha=0.05)

# Cycle 1 ran before seeds were derived from the cycle number. Its seeds are
# kept so the ledger's first entry is the run that was actually reported.
DEV_SEED = 20260927
HOLDOUT_SEED = 72906202


def seeds_for(n: int) -> tuple[int, int]:
    """Fresh dev and holdout seeds for cycle `n`, fixed by `n` alone.

    Every cycle gets a holdout no earlier cycle has seen, so what the
    proposer learns from past holdouts is learned from *spent* ones. The
    current holdout is never passed to the proposer.
    """
    if isinstance(n, bool) or not isinstance(n, int) or n < 1:
        raise ValueError("cycle numbers start at 1")
    if n == 1:
        return DEV_SEED, HOLDOUT_SEED

    def derive(tag: str) -> int:
        digest = hashlib.sha256(f"OM-SELFIMPROVE|{tag}|{n}".encode()).digest()
        return int.from_bytes(digest[:8], "big")

    return derive("dev"), derive("holdout")


def champion(history: Sequence[dict]) -> dict:
    """The spec the next cycle must beat: the last RETAIN, else production.

    The proposer does not choose its own baseline. A loop allowed to pick
    what it is compared against would pick something easy to beat.
    """
    for record in reversed(history):
        if record["decision"] == Decision.RETAIN.value:
            return record["chosen_spec"]
    return dict(PRODUCTION_BASELINE)


@dataclass(frozen=True)
class Plan:
    candidates: tuple[Detector, ...]
    dev_margin: float
    rationale: tuple[str, ...]


def _neighbours(spec: dict, length: int) -> list[Detector]:
    family, window = spec["family"], spec["window"]
    out: list[Detector] = []
    if family == "monotonic":
        for w in (window - 1, window, window + 1):
            if 3 <= w <= length:
                out.append(MonotonicDetector(w))
        return out
    cls = _FAMILIES[family]
    for w in (window - 1, window, window + 1):
        if not 4 <= w <= length:
            continue
        for step in (-0.25, 0.0, 0.25, 0.5):
            t = round(spec["threshold"] + step, 4)
            if t > 0:
                out.append(cls(w, t))
    return out


class RefiningProposer:
    """Plans the next cycle from the ledger. Never sees the current holdout.

    Three things it learns, each from spent evidence only:

    1. **Selection caution.** On every past cycle that reached a holdout it
       measures how much the chosen detector's false-alarm upper bound grew
       from dev to holdout -- the winner's-curse optimism of picking the
       best of many on one sample. The largest such gap becomes the dev
       margin. It only ratchets up, in keeping with
       `src/trimurti/improvement.py`: the loop may make itself stricter on
       evidence, never looser.
    2. **Where to look.** It adds neighbours of the top dev entries from the
       last cycle that would have passed the new margin.
    3. **When to widen.** Two consecutive cycles without a RETAIN unlock the
       next detector family. A stall is a signal that the space, not the
       tuning, is the limit.

    It is deliberately simple and fully deterministic, so every decision it
    makes can be replayed. A local model can replace it through the same
    `plan(history, rule, bench)` shape; the evaluator does not change.
    """

    name = "refining-proposer-v1"
    FAMILY_STAGES: tuple[tuple[str, ...], ...] = (
        ("monotonic", "slope_t"),
        ("mann_kendall",),
    )

    def plan(self, history: Sequence[dict], rule: AcceptanceRule,
             bench: DriftBenchmark) -> Plan:
        rationale: list[str] = []
        margin = 0.0
        for record in history:
            dev, held = record.get("chosen_dev"), record.get("chosen_holdout")
            if dev and held:
                gap = (wilson_bounds(held["false_alarms"], held["stable"])[1]
                       - wilson_bounds(dev["false_alarms"], dev["stable"])[1])
                if gap > margin:
                    margin = gap
        margin = round(min(margin, rule.alpha / 2), 6)
        if margin > 0:
            rationale.append(
                f"dev selection tightened to false-alarm upper bound <= "
                f"{rule.alpha - margin:.4f}: the largest dev-to-holdout "
                f"false-alarm optimism observed so far is {margin:.4f}")

        streak = longest = 0
        for record in history:
            streak = 0 if record["decision"] == Decision.RETAIN.value else streak + 1
            longest = max(longest, streak)
        stage = min(len(self.FAMILY_STAGES) - 1, longest // 2)

        out: list[Detector] = list(default_candidates())
        for families in self.FAMILY_STAGES[1:stage + 1]:
            for family in families:
                out += _family_grid(family)
            rationale.append(
                f"unlocked {', '.join(families)}: {longest} consecutive cycles "
                f"without a RETAIN")

        if history:
            last = history[-1]
            ceiling = rule.alpha - margin
            specs = {detector_from_spec(sp).name: sp
                     for sp in last["candidate_specs"]}
            passing = []
            for name, detected, false_alarms in last["dev_table"]:
                stable = last["baseline_dev"]["stable"]
                if wilson_bounds(false_alarms, stable)[1] <= ceiling:
                    passing.append((detected, name))
            passing.sort(key=lambda item: (-item[0], item[1]))
            top = [name for _, name in passing[:3] if name in specs]
            for name in top:
                out += _neighbours(specs[name], bench.length)
            if top:
                rationale.append(
                    f"refining around last cycle's top dev entries within the "
                    f"new margin: {', '.join(top)}")
        if not rationale:
            rationale.append("first cycle: the declared default search space")
        return Plan(tuple(out), margin, tuple(rationale))


def _family_grid(family: str) -> list[Detector]:
    if family == "mann_kendall":
        return [MannKendallDetector(w, t)
                for w in (5, 6, 8, 10) for t in (1.5, 2.0, 2.5, 3.0)]
    raise ValueError(f"no grid declared for family {family!r}")


# ---------------------------------------------------------------------------
# The ledger: append-only, replayable
# ---------------------------------------------------------------------------


def read_ledger(path: Path) -> list[dict]:
    if not path.exists():
        return []
    lines = path.read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def next_cycle(history: Sequence[dict], date: str,
               proposer: RefiningProposer | None = None,
               bench: DriftBenchmark | None = None) -> CycleRecord:
    """Plan and run the next cycle. The proposer sees history, never seeds."""
    proposer = proposer or RefiningProposer()
    bench = bench or DriftBenchmark()
    n = len(history) + 1
    plan = proposer.plan(history, RULE, bench)
    dev_seed, holdout_seed = seeds_for(n)
    return run_cycle(
        detector_from_spec(champion(history)),
        plan.candidates,
        bench.generate(dev_seed),
        lambda: bench.generate(holdout_seed),
        RULE,
        cycle_id=f"SELFIMPROVE-{n:04d}",
        improvement_kind=IMPROVEMENT_KIND,
        dev_seed=dev_seed,
        holdout_seed=holdout_seed,
        benchmark=asdict(bench),
        date=date,
        dev_margin=plan.dev_margin,
        plan_rationale=plan.rationale,
    )


def replay(record: dict, history: Sequence[dict]) -> CycleRecord:
    """Re-run the evaluator from a recorded plan alone.

    Checks what a proposer cannot vouch for: the seeds are the ones fixed by
    the cycle number, the baseline is the champion the ledger implies, and
    the scores and decision follow from those.
    """
    n = len(history) + 1
    if record["cycle_id"] != f"SELFIMPROVE-{n:04d}":
        raise ValueError(f"ledger entry {n} is {record['cycle_id']}")
    if (record["dev_seed"], record["holdout_seed"]) != seeds_for(n):
        raise ValueError(f"{record['cycle_id']} does not use its own seeds")
    if record["baseline_spec"] != champion(history):
        raise ValueError(
            f"{record['cycle_id']} was scored against {record['baseline_spec']} "
            f"but the ledger's champion was {champion(history)}")
    if record["alpha"] != RULE.alpha:
        raise ValueError(f"{record['cycle_id']} used a different alpha")
    bench = DriftBenchmark(**record["benchmark"])
    return run_cycle(
        detector_from_spec(record["baseline_spec"]),
        [detector_from_spec(sp) for sp in record["candidate_specs"]],
        bench.generate(record["dev_seed"]),
        lambda: bench.generate(record["holdout_seed"]),
        RULE,
        cycle_id=record["cycle_id"],
        improvement_kind=record["improvement_kind"],
        dev_seed=record["dev_seed"],
        holdout_seed=record["holdout_seed"],
        benchmark=record["benchmark"],
        date=record["date"],
        dev_margin=record["dev_margin"],
        plan_rationale=record["plan_rationale"],
    )


def verify_ledger(path: Path) -> int:
    """Replay every entry; raise on the first that does not reproduce."""
    lines = [line for line in path.read_text(encoding="utf-8").splitlines()
             if line.strip()] if path.exists() else []
    history: list[dict] = []
    for line in lines:
        record = json.loads(line)
        again = replay(record, history).to_json()
        if again != line:
            raise ValueError(
                f"{record['cycle_id']} does not reproduce from its own record")
        history.append(record)
    return len(history)


def advance(ledger: Path, out_dir: Path, date: str) -> CycleRecord | None:
    """Run one cycle for `date` and append it. None if `date` already ran."""
    if not DATE_RE.fullmatch(date):
        raise ValueError(f"date must be YYYY-MM-DD, got {date!r}")
    history = read_ledger(ledger)
    if any(record["date"] == date for record in history):
        return None
    record = next_cycle(history, date)
    ledger.parent.mkdir(parents=True, exist_ok=True)
    with ledger.open("a", encoding="utf-8") as handle:
        handle.write(record.to_json() + "\n")
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{record.cycle_id}.md").write_text(render(record), encoding="utf-8")
    (out_dir / "STATUS.md").write_text(
        render_status(read_ledger(ledger)), encoding="utf-8")
    return record


DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
SATURATION = 3


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------


def _fmt(s: dict | Score | None) -> tuple[str, str]:
    if s is None:
        return "—", "—"
    if isinstance(s, dict):
        s = Score(**s)
    tl, th = s.tpr_bounds
    fl, fh = s.fpr_bounds
    return (f"{s.detected}/{s.drifting} = {s.tpr:.2%} [{tl:.2%}, {th:.2%}]",
            f"{s.false_alarms}/{s.stable} = {s.fpr:.2%} [{fl:.2%}, {fh:.2%}]")


def render(record: CycleRecord) -> str:
    def row(label: str, s: Score | None) -> str:
        det, fa = _fmt(s)
        return f"| {label} | {det} | {fa} |"

    lines = [
        f"# {record.cycle_id}",
        "",
        f"**Decision: {record.decision.value.upper()}**",
        "",
        f"Date: {record.date or '—'}",
        f"Kind: {record.improvement_kind}",
        f"Reason: {record.reason}",
        "",
        f"Baseline `{record.baseline}` · chosen `{record.chosen}` · "
        f"{record.candidates_evaluated} candidates on dev · "
        f"dev margin {record.dev_margin:g} · "
        f"holdout passes: {record.holdout_passes} · alpha {record.alpha:g}",
        "",
        "## Plan",
        "",
    ]
    lines += [f"- {item}" for item in record.plan_rationale]
    lines += [
        "",
        "| | detection (drift caught) | false alarm (noise flagged) |",
        "|---|---|---|",
        row("baseline, dev", record.baseline_dev),
        row("chosen, dev", record.chosen_dev),
        row("baseline, **holdout**", record.baseline_holdout),
        row("chosen, **holdout**", record.chosen_holdout),
        "",
        "Intervals are Wilson, 95%. Evidence grade: Demonstrated on the "
        "declared synthetic benchmark only.",
        "",
        "## Limitations",
        "",
    ]
    lines += [f"- {item}" for item in record.limitations]
    return "\n".join(lines).rstrip("\n") + "\n"


def render_status(history: Sequence[dict]) -> str:
    lines = [
        "# Self-improvement ledger status",
        "",
        "Generated from `ledger.jsonl` by `python -m src.trimurti.selfimprove`. "
        "Do not edit by hand; `verify` replays every entry.",
        "",
        f"Champion (the spec the next cycle must beat): "
        f"`{detector_from_spec(champion(history)).name}`",
        "",
        "Production rule in `src/vishnu/memory.py`: `monotonic(w=3)`, "
        "unchanged. Adopting a champion is a reviewed commit, never a step "
        "this loop takes.",
        "",
    ]
    streak = 0
    for record in reversed(history):
        if record["decision"] != Decision.NO_CHANGE.value:
            break
        streak += 1
    if streak >= SATURATION:
        lines += [
            f"**Saturated:** the last {streak} cycles found nothing that beats "
            "the champion on this benchmark. Further gain needs a harder "
            "declared benchmark (autocorrelated or heavy-tailed noise, or "
            "instrument data). Choosing the exam is an evaluator decision, so "
            "the loop reports this rather than changing its own benchmark.",
            "",
        ]
    lines += [
        "| cycle | date | decision | baseline | dev pick | dev pick holdout detection "
        "| dev pick holdout false alarm |",
        "|---|---|---|---|---|---|---|",
    ]
    for record in history:
        det, fa = _fmt(record.get("chosen_holdout"))
        lines.append(
            f"| {record['cycle_id']} | {record['date'] or '—'} | "
            f"{record['decision'].upper()} | `{record['baseline']}` | "
            f"`{record['chosen']}` | {det} | {fa} |")
    return "\n".join(lines).rstrip("\n") + "\n"


def cycle_0001() -> CycleRecord:
    """The first cycle, exactly as it was run and reported."""
    return next_cycle([], "2026-09-27")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m src.trimurti.selfimprove")
    parser.add_argument("--ledger", type=Path,
                        default=Path("research/improvement/ledger.jsonl"))
    parser.add_argument("--out", type=Path, default=Path("research/improvement"))
    sub = parser.add_subparsers(dest="command", required=True)
    step = sub.add_parser("advance", help="run one cycle for DATE and append it")
    step.add_argument("date")
    sub.add_parser("verify", help="replay every ledger entry")
    sub.add_parser("status", help="print the ledger status")
    args = parser.parse_args(argv)

    if args.command == "verify":
        count = verify_ledger(args.ledger)
        print(f"{count} ledger entries reproduce from their own records")
        return 0
    if args.command == "status":
        print(render_status(read_ledger(args.ledger)), end="")
        return 0
    record = advance(args.ledger, args.out, args.date)
    if record is None:
        print(f"a cycle for {args.date} is already in the ledger; append-only")
        return 0
    print(render(record), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
