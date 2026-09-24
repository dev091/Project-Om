#!/usr/bin/env python3
"""End-to-end error budget across a chain of stages.

Every quantum architecture publishes a per-layer number and none publishes
the product. A 99.9% two-qubit gate is not a 99.9% hundred-gate circuit --
it is a 90.5% one. The same arithmetic governs a pipeline of prompts, a
chain of agents, or a multi-stage review.

Two rules this tool exists to enforce:

  1. A chain is never better than its worst link.
  2. One unmeasured link makes the whole budget unmeasured -- not optimistic.
     An absent number is not 1.0, exactly as an absent estimate is not zero.
"""
from __future__ import annotations

import argparse
from dataclasses import dataclass


@dataclass(frozen=True)
class Stage:
    """One link. `p` is its success rate, or None when it was never measured."""

    name: str
    p: float | None

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("a stage needs a name; an anonymous link cannot be fixed")
        object.__setattr__(self, "name", self.name.strip())
        if self.p is None:
            return
        if isinstance(self.p, bool) or not isinstance(self.p, (int, float)):
            raise ValueError(f"stage {self.name!r}: p must be a number or None")
        if not 0.0 <= float(self.p) <= 1.0:
            raise ValueError(f"stage {self.name!r}: p={self.p} is not a probability")
        object.__setattr__(self, "p", float(self.p))

    @property
    def measured(self) -> bool:
        return self.p is not None


@dataclass(frozen=True)
class Budget:
    """What the chain achieves, and what it is honestly allowed to claim."""

    stages: tuple[Stage, ...]
    measured_product: float
    unmeasured: tuple[str, ...]

    @property
    def is_measured(self) -> bool:
        return not self.unmeasured

    @property
    def point_error(self) -> float | None:
        """End-to-end error rate, or None when any stage is unmeasured.

        None rather than a best guess. A guess here reads as a measurement
        two pages later.
        """
        if not self.is_measured:
            return None
        return 1.0 - self.measured_product

    @property
    def lower_bound_error(self) -> float:
        """The least the chain can be failing at, treating unknowns as perfect.

        This is a floor on the error, never the error itself. The true value
        is at least this and has no upper bound short of 1.
        """
        return 1.0 - self.measured_product

    @property
    def worst(self) -> Stage | None:
        """The weakest measured link -- the only one worth improving first."""
        measured = [s for s in self.stages if s.measured]
        if not measured:
            return None
        return min(measured, key=lambda s: s.p)

    @property
    def floor_error(self) -> float | None:
        """Best end-to-end error reachable while the worst link stands.

        Perfecting every other stage cannot get past this. If it is already
        above target, no amount of work anywhere else will do.
        """
        worst = self.worst
        return None if worst is None else 1.0 - worst.p


def compose(stages) -> Budget:
    """Series composition: every stage must succeed."""
    stages = tuple(stages)
    if not stages:
        raise ValueError("an empty chain has no budget; name the stages")
    seen: set[str] = set()
    for stage in stages:
        if not isinstance(stage, Stage):
            raise ValueError("every element must be a Stage")
        if stage.name in seen:
            raise ValueError(
                f"stage {stage.name!r} appears twice; two links with one name "
                "cannot be told apart in the headroom table"
            )
        seen.add(stage.name)
    product = 1.0
    for stage in stages:
        if stage.measured:
            product *= stage.p
    return Budget(
        stages=stages,
        measured_product=product,
        unmeasured=tuple(s.name for s in stages if not s.measured),
    )


def headroom(stages) -> list[tuple[str, float]]:
    """Error removed by perfecting each measured stage, best first.

    Amdahl's law for error budgets. Improving a stage that is not dominant
    buys almost nothing, however cheap that stage is to improve.
    """
    budget = compose(stages)
    base = budget.lower_bound_error
    gains: list[tuple[str, float]] = []
    for index, stage in enumerate(budget.stages):
        if not stage.measured:
            continue
        # Recomputed, not divided out. `product / stage.p` looks equivalent
        # and is not: a stage at 0.0 has no reciprocal, and the special case
        # that avoided the division set the rest of the chain to perfect --
        # reporting a dead stage as worth the entire budget regardless of
        # what else was failing. It also loses precision on long chains.
        without = 1.0
        for other_index, other in enumerate(budget.stages):
            if other_index != index and other.measured:
                without *= other.p
        gains.append((stage.name, base - (1.0 - without)))
    gains.sort(key=lambda item: item[1], reverse=True)
    return gains


def parse_stage(text: str) -> Stage:
    """`name:0.99` or `name:?` for a link nobody has measured."""
    if ":" not in text:
        raise ValueError(f"{text!r} is not name:p -- use review:0.95 or review:?")
    name, _, value = text.rpartition(":")
    value = value.strip()
    if value in ("?", "unknown", "UNKNOWN"):
        return Stage(name=name, p=None)
    try:
        return Stage(name=name, p=float(value))
    except ValueError as exc:
        raise ValueError(
            f"{value!r} is neither a probability nor '?' for stage {name!r}"
        ) from exc


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("stages", nargs="+", help="name:p or name:? per stage")
    ap.add_argument("--target", type=float, help="end-to-end error rate wanted")
    args = ap.parse_args(argv)

    stages = [parse_stage(text) for text in args.stages]
    budget = compose(stages)

    print(f"chain of {len(stages)} stages")
    for stage in stages:
        shown = "UNMEASURED" if not stage.measured else f"{stage.p:.6g}"
        print(f"  {stage.name:<24} {shown}")

    if budget.is_measured:
        print(f"\nend-to-end error : {budget.point_error:.4%}")
    else:
        print(f"\nend-to-end error : UNMEASURED ({', '.join(budget.unmeasured)})")
        print(f"  at least       : {budget.lower_bound_error:.4%}")
        print("  no upper bound. An absent number is not 1.0.")

    worst = budget.worst
    if worst is not None:
        print(f"worst link       : {worst.name} at {worst.p:.6g}")
        print(f"floor while it stands: {budget.floor_error:.4%}")

    gains = headroom(stages)
    if gains:
        print("\nerror removed by perfecting one stage:")
        for name, gain in gains:
            print(f"  {name:<24} {gain:.4%}")
        if len(gains) > 1 and gains[1][1] > 0:
            print(f"  -> {gains[0][0]} is worth {gains[0][1] / gains[1][1]:.1f}x the next")

    if args.target is not None:
        if not budget.is_measured:
            print(f"\nverdict: cannot be compared to {args.target:.2%} while unmeasured")
            return 1
        if budget.floor_error is not None and budget.floor_error >= args.target:
            print(
                f"\nverdict: UNREACHABLE. {worst.name} alone exceeds the "
                f"{args.target:.2%} target; perfecting everything else cannot help."
            )
            return 1
        ok = budget.point_error < args.target
        print(f"\nverdict: {'MEETS' if ok else 'MISSES'} the {args.target:.2%} target")
        return 0 if ok else 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
