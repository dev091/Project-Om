"""Inspected numerical candidate worker; receives inputs, never reference answers."""
from __future__ import annotations
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from examples.self_improvement_cycle import euler, heun


def main() -> None:
    request = json.loads(sys.stdin.buffer.read())
    if set(request) != {"candidate_id", "requests"}:
        raise ValueError("invalid request")
    candidate_id = request["candidate_id"]
    functions = {
        "euler-8": lambda k, t: euler(k, t, steps=8),
        "euler-16": lambda k, t: euler(k, t, steps=16),
        "heun-8": lambda k, t: heun(k, t, steps=8),
    }
    if candidate_id not in functions:
        raise ValueError("unknown candidate")
    predictions = []
    for item in request["requests"]:
        if set(item) != {"case_id", "inputs", "repetition"}:
            raise ValueError("invalid prediction request")
        predictions.append(functions[candidate_id](*item["inputs"]))
    sys.stdout.write(json.dumps({"candidate_id": candidate_id, "predictions": predictions},
                                sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
