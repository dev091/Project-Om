#!/usr/bin/env python3
"""What zone separation is worth, in escape rate.

`below-threshold-scaling` shows that four independent vetoers beat seven
majority voters. The word doing the work is *independent*, and checkers that
run inside the context that produced the candidate are not. This tool prices
that.

Common-cause model: with probability rho every checker fails together --
they were all looking at the same framing, so they all missed the same thing
-- and with probability 1-rho they fail independently.

    escape(k) = rho*q + (1-rho) * q**k

The consequence is the whole argument for zones. As k grows, `q**k` vanishes
and `rho*q` does not. **Correlation sets a floor that no number of checkers
can cross.** Below that floor there is nothing to buy, at any price, and the
only remaining move is to separate the zones.

This tool will not supply rho. rho is measured, like q -- see
`fidelity-calibration`. Assuming a flattering rho here would be the same
error as assuming q, one level up.
"""
from __future__ import annotations

import argparse
import math


def _rate(value: float, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a number")
    value = float(value)
    if not 0.0 <= value <= 1.0:
        raise ValueError(f"{name}={value} is not a probability")
    return value


def escape_rate(q: float, k: int, rho: float) -> float:
    """Chance a defect gets past k vetoers with pairwise correlation rho."""
    q = _rate(q, "q")
    rho = _rate(rho, "rho")
    if isinstance(k, bool) or not isinstance(k, int) or k < 1:
        raise ValueError("k must be a positive integer count of checkers")
    return rho * q + (1.0 - rho) * q**k


def floor_rate(q: float, rho: float) -> float:
    """The escape rate no number of checkers can get below.

    This is the number that decides whether to add a checker or move one.
    """
    return _rate(rho, "rho") * _rate(q, "q")


def marginal_gain(q: float, k: int, rho: float) -> float:
    """Escape rate removed by adding the (k+1)th checker to k existing ones."""
    return escape_rate(q, k, rho) - escape_rate(q, k + 1, rho)


def max_useful_checkers(q: float, rho: float, epsilon: float = 0.005) -> int:
    """Last checker whose addition still moves the escape rate by `epsilon`.

    Past this, checkers cost review latency and buy nothing measurable. The
    answer is finite whenever rho > 0, which is the point.
    """
    if not 0.0 < _rate(epsilon, "epsilon") < 1.0:
        raise ValueError("epsilon must be strictly between 0 and 1")
    k = 1
    while marginal_gain(q, k, rho) >= epsilon:
        k += 1
        if k > 1000:  # q**k has underflowed long before here
            break
    return k


def required_rho(q: float, k: int, target: float) -> float | None:
    """Largest correlation at which k checkers still reach `target`.

    None when k checkers cannot reach it even at perfect independence --
    the answer is then more checkers or a better single checker, not
    better separation.
    """
    q = _rate(q, "q")
    target = _rate(target, "target")
    independent = escape_rate(q, k, 0.0)
    if target <= independent:
        return None
    if q == independent:  # k == 1: separation cannot help a lone checker
        return None
    rho = (target - independent) / (q - independent)
    return min(1.0, max(0.0, rho))


def required_k(q: float, rho: float, target: float) -> int | None:
    """Checkers needed to reach `target`. None when the floor forbids it."""
    q = _rate(q, "q")
    rho = _rate(rho, "rho")
    target = _rate(target, "target")
    if target <= floor_rate(q, rho):
        return None
    if rho >= 1.0:
        return None
    k = 1
    while escape_rate(q, k, rho) >= target:
        k += 1
        if k > 1000:
            # Not `return None`. None means "the floor forbids this", and
            # conflating it with "I stopped looking" made the floor check
            # above deletable: without it the loop reached this cap and
            # returned None anyway, for a different reason, and no test
            # could tell. Above the floor the series converges long before
            # k=1000, so arriving here means the model is not what is
            # written down.
            raise ValueError(
                f"escape rate above the floor ({floor_rate(q, rho):.6g}) but "
                f"still above target {target:.6g} at k=1000; the common-cause "
                "model does not describe this input"
            )
    return k


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--q", type=float, required=True,
                    help="measured false-approve rate of one checker")
    ap.add_argument("--rho", type=float,
                    help="measured error correlation between checkers")
    ap.add_argument("--k", type=int, help="checkers you have or plan")
    ap.add_argument("--target", type=float, help="escape rate wanted")
    ap.add_argument("--epsilon", type=float, default=0.005,
                    help="smallest gain worth another checker")
    args = ap.parse_args(argv)

    if args.rho is None and args.target is None:
        ap.error("give --rho (what you measured) or --target (what you need)")

    if args.rho is not None:
        limit = floor_rate(args.q, args.rho)
        print(f"q={args.q:.4g}  rho={args.rho:.4g}")
        print(f"  floor            : {limit:.4%}  (unreachable by any k)")
        independent = escape_rate(args.q, args.k or 4, 0.0)
        shown = args.k or 4
        actual = escape_rate(args.q, shown, args.rho)
        print(f"  k={shown} independent : {independent:.4%}")
        print(f"  k={shown} at this rho : {actual:.4%}", end="")
        if independent > 0:
            print(f"   ({actual / independent:.1f}x worse)")
        else:
            print()
        useful = max_useful_checkers(args.q, args.rho, args.epsilon)
        print(f"  checkers worth adding at all: {useful} "
              f"(the next moves it under {args.epsilon:.2%})")

        if args.target is not None:
            need = required_k(args.q, args.rho, args.target)
            if need is None:
                print(f"\nverdict: {args.target:.2%} is BELOW THE FLOOR. "
                      "No number of checkers reaches it at this correlation.")
                tolerable = required_rho(args.q, args.k or useful, args.target)
                if tolerable is None:
                    print("  Nor does separating them: even independent "
                          f"checkers at k={args.k or useful} fall short. "
                          "Improve the single checker.")
                else:
                    print(f"  Separation would have to bring rho to "
                          f"{tolerable:.4g} or below.")
                return 1
            print(f"\nverdict: {need} checkers reach {args.target:.2%} "
                  f"at rho={args.rho:.4g}")
        return 0

    if args.k is None:
        ap.error("--target without --rho needs --k, the checkers you have")
    tolerable = required_rho(args.q, args.k, args.target)
    if tolerable is None:
        print(f"k={args.k} cannot reach {args.target:.2%} even independently; "
              "the single checker is the problem, not the zoning")
        return 1
    print(f"k={args.k} reaches {args.target:.2%} only while rho <= {tolerable:.4g}")
    print("  rho is measured, not assumed. See fidelity-calibration.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
