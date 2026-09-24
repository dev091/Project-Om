#!/usr/bin/env python3
"""Redundancy arithmetic. Compute it; do not estimate it.

Every number this prints is exact given its inputs. The point of the tool is
that the sign of the answer flips at p=0.5, and estimating across that line
is how a plan ends up amplifying the error it was meant to remove.
"""
from __future__ import annotations

import argparse
import math
from math import comb


def majority(p: float, n: int) -> float:
    """P(majority of n independent units correct), each correct with p."""
    if n % 2 == 0:
        raise ValueError("use an odd n; an even panel can tie")
    return sum(comb(n, k) * p**k * (1 - p) ** (n - k) for k in range(n // 2 + 1, n + 1))


def effective_n(n: int, rho: float) -> float:
    """Units worth of independence at pairwise error correlation rho."""
    if not 0.0 <= rho < 1.0:
        raise ValueError("rho must be in [0, 1)")
    return n / (1 + (n - 1) * rho)


def required_n(p: float, target_error: float, cap: int = 100001) -> int | None:
    """Smallest odd n whose majority error is below target. None if unreachable."""
    if p <= 0.5:
        return None  # below threshold: more units is worse, without limit
    n = 1
    while n <= cap:
        if 1 - majority(p, n) < target_error:
            return n
        n += 2
    return None


def sample_size(p: float, halfwidth: float, z: float = 1.96) -> int:
    """Labelled cases needed to show a rate p to +/- halfwidth."""
    return math.ceil(z**2 * p * (1 - p) / halfwidth**2)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--p", type=float, help="single-unit accuracy")
    ap.add_argument("--n", type=int, help="number of units (odd)")
    ap.add_argument("--rho", type=float, default=0.0, help="pairwise error correlation")
    ap.add_argument("--target", type=float, help="target error rate, e.g. 0.05")
    ap.add_argument("--q", type=float, help="single-unit false-approve rate, for veto")
    ap.add_argument("--veto", type=int, help="number of veto/AND checkers")
    ap.add_argument("--sample-size", action="store_true")
    ap.add_argument("--halfwidth", type=float, default=0.02)
    args = ap.parse_args(argv)

    if args.sample_size:
        if args.p is None:
            ap.error("--sample-size needs --p")
        print(
            f"to show {args.p:.1%} at +/-{args.halfwidth:.1%}: "
            f"{sample_size(args.p, args.halfwidth)} labelled cases"
        )
        return 0

    if args.q is not None and args.veto:
        print(f"veto/AND, q={args.q:.2f}")
        for k in range(1, args.veto + 1):
            mark = "  <-- " if k == args.veto else ""
            print(f"  k={k}: escape {args.q**k:.1%}{mark}")
        return 0

    if args.p is None:
        ap.error("give --p, or --q with --veto, or --sample-size")

    if args.p <= 0.5:
        print(f"p={args.p:.2f} is AT OR BELOW THRESHOLD.")
        print("  More units makes it worse, without limit:")
        for n in (1, 3, 7, 15, 101):
            print(f"    n={n:<4} -> error {1 - majority(args.p, n):.1%}")
        print("  Raise the single unit. No amount of redundancy fixes this.")
        return 1

    if args.n:
        eff = effective_n(args.n, args.rho)
        odd_eff = max(1, int(eff) | 1)
        print(f"p={args.p:.2f}, n={args.n}, rho={args.rho:.2f}")
        print(f"  independent : error {1 - majority(args.p, args.n):.1%}")
        print(f"  n_eff       : {eff:.2f} units")
        print(f"  correlated  : error ~{1 - majority(args.p, odd_eff):.1%}")

    if args.target:
        need = required_n(args.p, args.target)
        if need is None:
            print(f"  target {args.target:.1%} unreachable by majority vote at this p")
        else:
            print(f"  smallest odd n for error < {args.target:.1%}: {need}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
