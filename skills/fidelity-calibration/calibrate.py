#!/usr/bin/env python3
"""What a run of clean cases actually licenses you to claim.

Quantum hardware never quotes a gate fidelity from the computation it is
running. It runs a separate protocol -- randomized benchmarking -- on
sequences whose correct answer is *constructed*, not assumed, and quotes the
number from that. Everything downstream depends on it, so it is measured
apart from the thing it is used to judge.

This tool does the same arithmetic for agents, reviewers and checks. Its main
job is to refuse the single most common claim in the field: that zero observed
failures is a zero failure rate.

Intervals are Wilson score intervals, not the normal approximation. At k=0 or
k=n the normal approximation reports a width of zero, which is precisely the
place the answer is needed and precisely the place it is most wrong.
"""
from __future__ import annotations

import argparse
import math
from dataclasses import dataclass

Z95 = 1.959963984540054


@dataclass(frozen=True)
class Interval:
    """A rate with the uncertainty it was measured at. Never a bare number."""

    k: int
    n: int
    lo: float
    hi: float
    confidence: float

    @property
    def point(self) -> float:
        return self.k / self.n

    def __str__(self) -> str:
        return (
            f"{self.k}/{self.n} = {self.point:.2%} "
            f"[{self.lo:.2%}, {self.hi:.2%}] at {self.confidence:.0%}"
        )


def wilson(k: int, n: int, z: float = Z95) -> Interval:
    """Wilson score interval for k failures in n trials."""
    if isinstance(k, bool) or isinstance(n, bool):
        raise ValueError("k and n are counts, not flags")
    if not isinstance(k, int) or not isinstance(n, int):
        raise ValueError("k and n must be integer counts")
    if n <= 0:
        raise ValueError("n must be positive; nothing was measured otherwise")
    if not 0 <= k <= n:
        raise ValueError(f"k={k} is not between 0 and n={n}")
    if z <= 0:
        raise ValueError("z must be positive")
    denominator = n + z * z
    center = (k + z * z / 2) / denominator
    half = (z / denominator) * math.sqrt(k * (n - k) / n + z * z / 4)
    confidence = math.erf(z / math.sqrt(2))
    # The degenerate ends are exact, not clamped. In real arithmetic center
    # and half are equal at k=0, but in binary they differ by ~7e-18, which
    # put the lower bound *above* the observed 0% -- an interval that does
    # not contain its own point estimate. Same at the top end for k=n.
    lo = 0.0 if k == 0 else max(0.0, center - half)
    hi = 1.0 if k == n else min(1.0, center + half)
    return Interval(k=k, n=n, lo=lo, hi=hi, confidence=confidence)


def rule_of_three(n: int) -> float:
    """The 95% upper bound after zero failures in n, to a good approximation.

    Exact form is in `wilson(0, n).hi`; this is the number to carry in your
    head, and it is why "we ran ten and it was fine" licenses nothing.
    """
    if not isinstance(n, int) or isinstance(n, bool) or n <= 0:
        raise ValueError("n must be a positive integer count")
    return 3.0 / n


def clean_runs_for(ceiling: float, z: float = Z95, cap: int = 10_000_000) -> int:
    """Smallest run of failure-free cases that puts the rate under `ceiling`.

    Smallest, not merely sufficient. `wilson(0, n).hi` falls monotonically in
    n, so the bound is bracketed by doubling and then narrowed exactly. A
    doubling search alone overshoots by up to 2x, and an inflated requirement
    gets a correct plan rejected as unaffordable.
    """
    if not 0.0 < ceiling < 1.0:
        raise ValueError("ceiling must be a rate strictly between 0 and 1")
    high = 1
    while high <= cap:
        if wilson(0, high, z).hi < ceiling:
            break
        high *= 2
    else:
        raise ValueError(f"no n under {cap} reaches a {ceiling:.4%} ceiling")
    low = high // 2  # known insufficient (or 0 when high == 1)
    while high - low > 1:
        middle = (low + high) // 2
        if wilson(0, middle, z).hi < ceiling:
            high = middle
        else:
            low = middle
    return high


def sample_size(p_guess: float, halfwidth: float, z: float = Z95) -> int:
    """Labelled cases needed to pin a rate near `p_guess` to +/- halfwidth."""
    if not 0.0 <= p_guess <= 1.0:
        raise ValueError("p_guess must be a probability")
    if not 0.0 < halfwidth < 1.0:
        raise ValueError("halfwidth must be strictly between 0 and 1")
    return math.ceil(z * z * p_guess * (1 - p_guess) / (halfwidth * halfwidth))


def parse_observed(text: str) -> tuple[int, int]:
    """`k/n` -- failures over trials."""
    if "/" not in text:
        raise ValueError(f"{text!r} is not k/n -- use 0/30 or 7/120")
    left, _, right = text.partition("/")
    try:
        return int(left.strip()), int(right.strip())
    except ValueError as exc:
        raise ValueError(f"{text!r} is not k/n with integer counts") from exc


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--observed", help="k/n failures over trials, e.g. 0/30")
    ap.add_argument("--ceiling", type=float, help="rate you want to claim is below")
    ap.add_argument("--halfwidth", type=float, help="precision wanted, e.g. 0.02")
    ap.add_argument("--p", type=float, help="rate you expect, for sizing")
    args = ap.parse_args(argv)

    did_something = False

    if args.observed:
        k, n = parse_observed(args.observed)
        interval = wilson(k, n)
        print(f"observed  : {interval}")
        if k == 0:
            print(f"  zero failures is NOT a zero rate. The 95% upper bound")
            print(f"  is {interval.hi:.2%} (rule of three: {rule_of_three(n):.2%}).")
        if args.ceiling is not None:
            ok = interval.hi < args.ceiling
            print(
                f"  claim 'below {args.ceiling:.2%}': "
                f"{'SUPPORTED' if ok else 'NOT SUPPORTED'} "
                f"(upper bound {interval.hi:.2%})"
            )
            if not ok:
                print(f"  need {clean_runs_for(args.ceiling)} clean cases for that claim")
            if not ok:
                return 1
        did_something = True

    elif args.ceiling is not None:
        n = clean_runs_for(args.ceiling)
        print(
            f"to claim a rate below {args.ceiling:.2%} on a clean run: "
            f"{n} consecutive failure-free cases"
        )
        did_something = True

    if args.halfwidth is not None:
        if args.p is None:
            ap.error("--halfwidth needs --p, the rate you expect")
        n = sample_size(args.p, args.halfwidth)
        print(
            f"to pin {args.p:.2%} to +/-{args.halfwidth:.2%}: "
            f"{n} labelled cases with known answers"
        )
        did_something = True

    if not did_something:
        ap.error("give --observed, --ceiling, or --halfwidth with --p")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
