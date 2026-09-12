#!/usr/bin/env python3
"""Compare two independent replay outputs while isolating expected volatility."""

from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent
RUNS = [HERE / "run1", HERE / "run2"]
FILES = [
    "fresh-after.json",
    "fresh-conformance.json",
    "fresh-cycle60.json",
    "implementation-18-results.json",
    "prior34-results.json",
    "water-result.json",
    "water-runtime.bin",
    "logs/prior34.log",
    "logs/implementation18.log",
    "logs/cycle56_8.log",
    "logs/cycle58_19.log",
    "logs/cycle60_14.log",
    "logs/focused.log",
    "logs/affected.log",
    "logs/full.log",
]


def digest(payload: bytes) -> str:
    return sha256(payload).hexdigest()


def normalized(relative: str, payload: bytes) -> bytes:
    if relative == "water-runtime.bin":
        return payload
    text = payload.decode("utf-8")
    text = text.replace("/run1", "/runN").replace("/run2", "/runN")
    text = re.sub(r"duration_seconds=\s*[0-9.]+", "duration_seconds=<elapsed>", text)
    text = re.sub(r'"duration_seconds":\s*[0-9.]+', '"duration_seconds": "<elapsed>"', text)
    text = re.sub(r"Ran (\d+) tests in [0-9.]+s", r"Ran \1 tests in <elapsed>s", text)
    text = re.sub(r"reported_authority_revision=[0-9a-f]{40}", "reported_authority_revision=<fixture-commit>", text)
    return text.encode("utf-8")


rows = []
for relative in FILES:
    first = (RUNS[0] / relative).read_bytes()
    second = (RUNS[1] / relative).read_bytes()
    first_semantic = normalized(relative, first)
    second_semantic = normalized(relative, second)
    rows.append(
        {
            "path": relative,
            "run1_sha256": digest(first),
            "run2_sha256": digest(second),
            "raw_byte_identical": first == second,
            "run1_normalized_sha256": digest(first_semantic),
            "run2_normalized_sha256": digest(second_semantic),
            "normalized_identical": first_semantic == second_semantic,
        }
    )

result = {
    "schema_version": "project-om-cycle60-pr16-metrology-comparison-v1",
    "target_remote_revision": "b18d6092d51df80c2e108cd56ee5d414c3dce924",
    "target_remote_tree": "62c9d24910572f83124bf88afef8a90ff6fba9f5",
    "rows": rows,
    "summary": {
        "files": len(rows),
        "raw_byte_identical": sum(row["raw_byte_identical"] for row in rows),
        "normalized_identical": sum(row["normalized_identical"] for row in rows),
        "semantic_mismatches": sum(not row["normalized_identical"] for row in rows),
    },
    "expected_nondeterminism": [
        "wall-clock durations and unittest elapsed-time text",
        "temporary authority-fixture commit IDs generated at different wall-clock times",
    ],
    "scientific_output": {
        "water_raw_byte_identical_between_runs": (RUNS[0] / "water-runtime.bin").read_bytes() == (RUNS[1] / "water-runtime.bin").read_bytes(),
        "water_sha256": digest((RUNS[0] / "water-runtime.bin").read_bytes()),
    },
}
(HERE / "replay-hash-comparison.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print(json.dumps(result["summary"], sort_keys=True))
raise SystemExit(result["summary"]["semantic_mismatches"] != 0 or not result["scientific_output"]["water_raw_byte_identical_between_runs"])
