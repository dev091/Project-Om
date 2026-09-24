#!/usr/bin/env python3
"""How many modules, and whether to split at all.

Two forces pull against each other and the answer is where they cross.

**Dilution.** A unit holding s responsibilities makes more mistakes *per
responsibility* than one holding a few. Modelled as `e(s) = e0 * s**gamma`.
`gamma` is the dilution exponent and it is the number that decides
everything.

**Handoffs.** Every boundary between modules is a place to drop something.
Modelled as a success rate `h` per boundary, `k-1` boundaries for `k`
modules in a chain.

    P_ok(k) = (1 - e0*(n/k)**gamma)**n  *  h**(k-1)

The first term rises with k, the second falls, and for gamma > 0 they cross
at an interior optimum. **At gamma = 0 they do not cross**: with no dilution,
every split is pure handoff cost and the monolith wins at any h. So the first
question is never "how many modules" -- it is whether gamma is greater than
zero, and that is measured, not assumed.

This is `error-budget-composition` applied to a design decision: the module
chain is the chain, and the handoffs are stages in it.
"""
from __future__ import annotations

import argparse
import math


def _positive(value, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a number")
    value = float(value)
    if value <= 0:
        raise ValueError(f"{name}={value} must be positive")
    return value


def item_error(size: float, e0: float, gamma: float) -> float:
    """Per-responsibility error inside a unit holding `size` of them."""
    size = _positive(size, "size")
    e0 = _positive(e0, "e0")
    if isinstance(gamma, bool) or not isinstance(gamma, (int, float)):
        raise ValueError("gamma must be a number")
    if gamma < 0:
        raise ValueError(
            "gamma below zero says a bigger unit is more careful per item; "
            "if that is what was measured, the measurement is the finding"
        )
    error = e0 * size**float(gamma)
    if error >= 1.0:
        raise ValueError(
            f"a unit of {size:g} items at gamma={gamma:g} has per-item error "
            f"{error:.4g}, which is not a rate; the model does not reach here"
        )
    return error


def success(n: int, k: int, e0: float, gamma: float, h: float) -> float:
    """End-to-end success with `n` responsibilities split across `k` modules."""
    if isinstance(n, bool) or not isinstance(n, int) or n < 1:
        raise ValueError("n must be a positive integer count of responsibilities")
    if isinstance(k, bool) or not isinstance(k, int) or k < 1:
        raise ValueError("k must be a positive integer count of modules")
    if k > n:
        raise ValueError(
            f"k={k} modules cannot each hold part of n={n} responsibilities; "
            "a module with nothing in it is a boundary, not a module"
        )
    if not 0.0 < float(h) <= 1.0:
        raise ValueError("h must be a handoff success rate in (0, 1]")
    error = item_error(n / k, e0, gamma)
    return (1.0 - error) ** n * float(h) ** (k - 1)


def optimal_split(n: int, e0: float, gamma: float, h: float) -> tuple[int, float]:
    """The k with the best end-to-end success, and that success."""
    best_k, best_p = 1, success(n, 1, e0, gamma, h)
    for k in range(2, n + 1):
        try:
            candidate = success(n, k, e0, gamma, h)
        except ValueError:
            continue
        if candidate > best_p:
            best_k, best_p = k, candidate
    return best_k, best_p


def dilution_exponent(size_a: float, error_a: float,
                      size_b: float, error_b: float) -> float:
    """Measure gamma from observed per-item error at two unit sizes.

    This is how the model stops being an assumption. Two measured points,
    both obtained under `fidelity-calibration`, give the exponent directly.
    """
    size_a = _positive(size_a, "size_a")
    size_b = _positive(size_b, "size_b")
    error_a = _positive(error_a, "error_a")
    error_b = _positive(error_b, "error_b")
    if size_a == size_b:
        raise ValueError(
            "two measurements at the same unit size say nothing about how "
            "error scales with size; measure a different size"
        )
    return math.log(error_a / error_b) / math.log(size_a / size_b)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--n", type=int, help="responsibilities in the unit today")
    ap.add_argument("--e0", type=float, help="per-item error at unit size 1")
    ap.add_argument("--gamma", type=float, help="measured dilution exponent")
    ap.add_argument("--handoff", type=float, default=0.995,
                    help="success rate per module boundary")
    ap.add_argument("--measure", nargs=4, type=float,
                    metavar=("SIZE_A", "ERR_A", "SIZE_B", "ERR_B"),
                    help="derive gamma from two measured points")
    args = ap.parse_args(argv)

    gamma = args.gamma
    if args.measure:
        gamma = dilution_exponent(*args.measure)
        print(f"measured dilution exponent gamma = {gamma:.4g}")
        if gamma <= 0:
            print("  gamma <= 0: no dilution was observed. Splitting this "
                  "unit buys nothing and costs a handoff per boundary.")
        if args.n is None:
            return 0

    if args.n is None or args.e0 is None or gamma is None:
        ap.error("give --n, --e0 and --gamma (or --measure)")

    best_k, best_p = optimal_split(args.n, args.e0, gamma, args.handoff)
    monolith = success(args.n, 1, args.e0, gamma, args.handoff)

    print(f"n={args.n}  e0={args.e0:.4g}  gamma={gamma:.4g}  h={args.handoff:.4g}")
    print(f"  monolith (k=1)  : {1 - monolith:.4%} error")
    print(f"  best k          : {best_k}"
          f"  ({args.n / best_k:.3g} responsibilities each)")
    print(f"  at best k       : {1 - best_p:.4%} error")

    if best_k == 1:
        print("\nverdict: DO NOT SPLIT. Every boundary costs more than the "
              "dilution it removes at this gamma.")
        return 1
    removed = (1 - monolith) - (1 - best_p)
    print(f"\nverdict: split into {best_k}. Removes {removed:.4%} error.")
    for k in (best_k // 2 or 1, best_k, min(args.n, best_k * 2)):
        print(f"    k={k:<4} error {1 - success(args.n, k, args.e0, gamma, args.handoff):.4%}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
