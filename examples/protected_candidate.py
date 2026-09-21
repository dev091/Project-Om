"""Fixed analytical predictor entry point; stdin contains inputs, never references."""
from __future__ import annotations
import argparse
import json
import sys


def euler(k: float, t: float, steps: int) -> float:
    y, dt = 1.0, t / steps
    for _ in range(steps):
        y += -k * y * dt
    return y


def heun(k: float, t: float, steps: int) -> float:
    y, dt = 1.0, t / steps
    for _ in range(steps):
        slope = -k * y
        predicted = y + dt * slope
        y += dt * (slope - k * predicted) / 2
    return y


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate-id", choices=("euler-8", "euler-16", "heun-8"), required=True)
    parser.add_argument("--steps", type=int, required=True)
    args = parser.parse_args()
    if args.steps < 1 or args.steps > 10000:
        raise ValueError("steps outside bounded protocol")
    rows = json.load(sys.stdin)
    if not isinstance(rows, list) or any(set(row) != {"case_id", "inputs"} for row in rows):
        raise ValueError("candidate payload must contain only case_id and inputs")
    function = heun if args.candidate_id == "heun-8" else euler
    result = [{"case_id": row["case_id"], "prediction": function(*row["inputs"], args.steps)} for row in rows]
    json.dump(result, sys.stdout, sort_keys=True, separators=(",", ":"), allow_nan=False)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
