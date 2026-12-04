#!/usr/bin/env python3
"""Deterministically validate Cycle 33 Safety/Governance reproduction artifacts."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def strict_json(path: Path):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError(f"duplicate key {key} in {path}")
            result[key] = value
        return result
    return json.loads(path.read_text(), object_pairs_hook=pairs)


def verify_sum_file(directory: Path):
    rows = []
    for line in (directory / "SHA256SUMS").read_text().splitlines():
        expected, name = line.split(maxsplit=1)
        name = name.lstrip("* ")
        target = directory / name
        actual = hashlib.sha256(target.read_bytes()).hexdigest() if target.is_file() else None
        rows.append({"path": str(target.relative_to(ROOT)), "expected": expected, "actual": actual, "match": actual == expected})
    return rows


def main() -> int:
    predecessor_dirs = [
        ROOT / "cycle31/safety_theory_c31",
        ROOT / "cycle31/safety_compute_c31",
        ROOT / "cycle32/safety_experimental_c32",
        ROOT / "cycle32/safety_literature_c32",
        ROOT / "cycle32/safety_skeptic_c32",
    ]
    checksum_rows = [row for directory in predecessor_dirs for row in verify_sum_file(directory)]
    replay = strict_json(HERE / "reproduction_results.json")
    literature = strict_json(HERE / "literature_reproduction_results.json")
    manifest = strict_json(HERE / "reproduction_manifest.json")

    checks = [
        {"id": "CHK-C33-001", "passed": len(checksum_rows) == 44 and all(row["match"] for row in checksum_rows), "detail": f"{sum(row['match'] for row in checksum_rows)}/{len(checksum_rows)} predecessor checksum entries match"},
        {"id": "CHK-C33-002", "passed": replay["replays"]["experimental"]["run1_run2_byte_identical"], "detail": "experimental replay run bytes stable"},
        {"id": "CHK-C33-003", "passed": replay["replays"]["experimental"]["predecessor_replay_byte_identical"], "detail": "experimental predecessor and replay bytes identical"},
        {"id": "CHK-C33-004", "passed": replay["replays"]["experimental"]["semantic_identical"], "detail": "experimental semantic digest identical"},
        {"id": "CHK-C33-005", "passed": replay["replays"]["skeptic"]["run1_run2_byte_identical"], "detail": "skeptic replay run bytes stable"},
        {"id": "CHK-C33-006", "passed": replay["replays"]["skeptic"]["semantic_identical"], "detail": "skeptic semantic digest identical"},
        {"id": "CHK-C33-007", "passed": not replay["replays"]["skeptic"]["predecessor_replay_byte_identical"], "detail": "expected byte difference preserved: predecessor has one extra trailing LF; parsed values and semantic digest are identical"},
        {"id": "CHK-C33-008", "passed": literature["ledger_byte_identical"] and literature["validation_byte_identical"], "detail": "literature ledger and validation receipt bytes identical"},
        {"id": "CHK-C33-009", "passed": literature["semantic_checks"] == {"passed": 24, "total": 24} and literature["negative_tests"] == {"rejected": 8, "total": 8}, "detail": "literature checks and mutation oracle reproduced"},
        {"id": "CHK-C33-010", "passed": replay["denominators"]["pooled"] is False, "detail": "different manifests remain separately denominated"},
        {"id": "CHK-C33-011", "passed": all(run["exit_code"] == 0 for suite in replay["replays"].values() for run in suite["runs"]), "detail": "four replay commands exited zero"},
        {"id": "CHK-C33-012", "passed": manifest["identity"]["run_id"] == "20260911T170223Z-safety-reproducibility", "detail": "exact task identity retained"},
        {"id": "CHK-C33-013", "passed": replay["boundaries"]["physical_actions"] == 0 and replay["boundaries"]["hil_actions"] == 0 and replay["boundaries"]["external_mutations"] == 0, "detail": "zero action boundary retained"},
        {"id": "CHK-C33-014", "passed": replay["boundaries"]["full_repository_gate_rerun"] is False, "detail": "duplicate full gate correctly omitted"},
    ]
    result = {
        "schema_version": "1.0.0",
        "identity": manifest["identity"],
        "predecessor_checksum_entries": checksum_rows,
        "checks": checks,
        "counts": {"checks_passed": sum(c["passed"] for c in checks), "checks_total": len(checks), "predecessor_checksums_passed": sum(r["match"] for r in checksum_rows), "predecessor_checksums_total": len(checksum_rows)},
        "overall_pass": all(c["passed"] for c in checks),
    }
    (HERE / "validation_results.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result["counts"], sort_keys=True))
    return 0 if result["overall_pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
