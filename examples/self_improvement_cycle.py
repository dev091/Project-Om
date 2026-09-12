"""Executable DEVELOPMENT example, not a blinded scientific benchmark.

Run from the repository root: python -m examples.self_improvement_cycle --output /tmp/om-cycle
Uses prewritten Euler and Heun solvers for y'=-k*y, y(0)=1. No LLM calls,
training, agent spawning, background work or physical experimentation occurs.
"""
from __future__ import annotations
from decimal import Decimal, localcontext
from functools import partial
from pathlib import Path
import argparse
import json
import math
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.council.self_improvement import Candidate, ImprovementPolicy, NumericalCase, run_cycle
from src.council.improvement_ledger import record_cycle, used_validation_digests
from src.council.repository_trust import RepositoryAuthority, load_repository_authority


RUNTIME_DEPENDENCIES = {"python": ">=3.12", "stdlib": "decimal,functools,hashlib,math"}


def euler(k: float, t: float, *, steps: int) -> float:
    y, dt = 1.0, t / steps
    for _ in range(steps):
        y += -k * y * dt
    return y


def heun(k: float, t: float, *, steps: int) -> float:
    y, dt = 1.0, t / steps
    for _ in range(steps):
        slope = -k * y
        predicted = y + dt * slope
        y += dt * (slope - k * predicted) / 2
    return y


def make_candidate(authority: RepositoryAuthority, candidate_id: str,
                   function, steps: int) -> Candidate:
    return authority.bind_candidate(
        candidate_id, partial(function, steps=steps), config={"steps": steps},
        dependencies=RUNTIME_DEPENDENCIES, candidate_type=Candidate,
    )


def cases(prefix: str, start: int, count: int) -> list[NumericalCase]:
    result = []
    for i in range(start, start + count):
        k, t = 0.2 + 0.013 * i, 0.25 + 0.007 * i
        expected = math.exp(-k * t)
        # A separately implemented high-precision arithmetic path checks references.
        with localcontext() as ctx:
            ctx.prec = 50
            reference = float((-Decimal.from_float(k) * Decimal.from_float(t)).exp())
        if not math.isclose(expected, reference, rel_tol=1e-14, abs_tol=1e-15):
            raise ValueError("reference disagreement")
        result.append(NumericalCase(f"{prefix}-{i}", (k, t), expected))
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--source-revision", default="uncommitted-local-run")
    parser.add_argument("--ledger", type=Path, required=True,
                        help="durable append-only learning ledger, separate from output")
    parser.add_argument("--expected-ledger-head", required=True,
                        help="head authenticated by the external operations record")
    args = parser.parse_args()
    root = ROOT
    authority = load_repository_authority(root, revision=args.source_revision)
    args.output.mkdir(parents=True, exist_ok=True)
    ledger = args.ledger.resolve()
    report = run_cycle(make_candidate(authority, "euler-8", euler, 8),
                       [make_candidate(authority, "euler-16", euler, 16),
                        make_candidate(authority, "heun-8", heun, 8)],
                       cases("dev", 0, 8), cases("validation", 20, 30),
                       source_revision=authority.source_revision,
                       policy=ImprovementPolicy.from_mapping(dict(authority.policy)),
                       previously_used_validation_digests=used_validation_digests(
                           ledger, expected_head=args.expected_ledger_head))
    head = record_cycle(ledger, report, [
        "A higher-order integrator reduced error on this finite development workload.",
        "This fixture is public and not a blinded capability evaluation.",
        "Preserve baseline until independent review; do not reuse these validation cases for selection."
    ], expected_head=args.expected_ledger_head)
    (args.output / "evaluation.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print(json.dumps({"decision": report["decision"], "recommended_version": report["recommended_version"],
                      "relative_error_reduction": report["relative_error_reduction"],
                      "prediction_calls": report["prediction_calls"], "ledger_head": head,
                      "scientific_capability_certified": False}, indent=2))


if __name__ == "__main__":
    main()
