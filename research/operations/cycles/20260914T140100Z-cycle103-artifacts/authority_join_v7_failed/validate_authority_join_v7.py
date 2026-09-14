#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
MATRIX = json.loads((ROOT / "acceptance-matrix.v7.json").read_text("utf-8"))

COMMANDS = [
    ("v6_candidate_retained", [sys.executable, "validate_authority_join_v7_core.py"], "results"),
    ("cycle99_prior_safety_retained", [sys.executable, "retained_prior92_v6.py"], "fresh_review.results"),
    ("cycle99_fresh_v4_retained", [sys.executable, "retained_fresh67_v6.py"], "results"),
    ("cycle100_fresh_v5_retained", [sys.executable, "retained_fresh31_v6.py", "validate_authority_join_v7_core.py"], "results"),
    ("cycle101_fresh_safety_retained", [sys.executable, "retained_cycle101_fresh52_v7.py"], "results"),
    ("cycle103_v7_regressions", [sys.executable, "v7_regressions.py"], "results"),
]


def fd_count() -> int:
    try:
        return len(list(Path("/proc/self/fd").iterdir()))
    except OSError:
        return -1


def identity(path: Path) -> dict[str, Any]:
    data = path.read_bytes()
    return {
        "path": path.name,
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "git_blob": hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest(),
    }


def nested(value: dict[str, Any], dotted: str) -> list[dict[str, Any]]:
    current: Any = value
    for part in dotted.split("."):
        current = current[part]
    if type(current) is not list:
        raise RuntimeError(f"component result {dotted} is not a list")
    return current


def main() -> int:
    before = fd_count()
    results: list[dict[str, Any]] = []
    components: list[dict[str, Any]] = []
    environment = {
        "PATH": "/usr/local/bin:/usr/bin:/bin",
        "HOME": "/nonexistent",
        "LC_ALL": "C.UTF-8",
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONHASHSEED": "0",
    }
    expected_counts = {row["id"]: row["cases"] for row in MATRIX["components"]}
    for component_id, command, result_path in COMMANDS:
        completed = subprocess.run(
            command,
            cwd=ROOT,
            env=environment,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=10,
            check=False,
        )
        if len(completed.stdout) > 262_144 or len(completed.stderr) > 65_536:
            raise RuntimeError(f"component output limit exceeded: {component_id}")
        try:
            receipt = json.loads(completed.stdout.decode("utf-8"))
        except (UnicodeError, json.JSONDecodeError) as exc:
            raise RuntimeError(f"component receipt unavailable: {component_id}") from exc
        rows = nested(receipt, result_path)
        if len(rows) != expected_counts[component_id]:
            raise RuntimeError(f"component cardinality drift: {component_id}")
        for row in rows:
            copied = dict(row)
            copied["case_id"] = f"{component_id}::{row['case_id']}"
            copied["component"] = component_id
            results.append(copied)
        components.append({
            "id": component_id,
            "command": " ".join(command),
            "exit_code": completed.returncode,
            "stdout_bytes": len(completed.stdout),
            "stdout_sha256": hashlib.sha256(completed.stdout).hexdigest(),
            "stderr_bytes": len(completed.stderr),
            "stderr_sha256": hashlib.sha256(completed.stderr).hexdigest(),
            "cases": len(rows),
            "matched": sum(bool(row.get("matched")) for row in rows),
        })

    after = fd_count()
    if len(results) != MATRIX["expected_total_per_run"]:
        raise RuntimeError(f"aggregate cardinality drift: {len(results)}")
    unsafe = sum(row["expected"] == "REJECT" and row["observed"] == "PASS" for row in results)
    false_rejects = sum(row["expected"] == "PASS" and row["observed"] != "PASS" for row in results)
    untyped = sum(row["observed"] == "ERROR_UNTYPED" for row in results)
    conflicts = [row["case_id"] for row in results if not row.get("matched")]
    passed = (
        sum(bool(row.get("matched")) for row in results) == len(results)
        and unsafe == false_rejects == untyped == 0
        and (before < 0 or after == before)
    )
    tracked = [
        "validate_authority_join_v7.py", "validate_authority_join_v7_core.py",
        "acceptance-matrix.v7.json", "v7_regressions.py",
        "retained_prior92_v6.py", "retained_fresh67_v6.py",
        "retained_fresh31_v6.py", "retained_cycle101_fresh52_v7.py",
        "cycle101-fresh-cases.json", "repository-authority-index.v7.json",
        "authority-join.v7.json", "rights-matrix.v7.json", "cases.v7.json",
    ]
    receipt = {
        "schema_version": "project-om.authority-join-v7-execution-receipt.v1",
        "candidate_id": "C103-AUTHORITY-JOIN-V7",
        "source_operations_head": "608b829720a7a1a611c83f909871f959a2016ee4",
        "source_v6_candidate": "a05ac6dc769885ff91b111b51978efa2e7f43377",
        "source_v6_payload_parent": "6b8be87ea0cba87755c246367044b7d87063d4ae",
        "source_failed_safety": "2506793724829f108104db2bb40151debb25562e",
        "command_contract": "PYTHONDONTWRITEBYTECODE=1 timeout 30s python3 validate_authority_join_v7.py",
        "limits": MATRIX["limits"],
        "matrix": {"cases_per_run": len(results), "required_runs": 2, "required_executions": 972},
        "summary": {
            "matched": sum(bool(row.get("matched")) for row in results),
            "total": len(results),
            "unsafe_accepts": unsafe,
            "false_rejects": false_rejects,
            "untyped_errors": untyped,
            "fd_before": before,
            "fd_after": after,
            "fd_delta": after - before if before >= 0 and after >= 0 else None,
        },
        "components": components,
        "input_identities": [identity(ROOT / name) for name in tracked],
        "policy_conflict": {
            "present": bool(conflicts),
            "unchanged_expectation_mismatches": conflicts,
            "explanation": "The newer Cycle102 no-colon/C1/bidi portability requirements contradict four retained positive-control expectations; expectations were not rewritten or weakened.",
        },
        "results": results,
        "gates": {
            "accepted_mappings": "0/4", "source_bodies_authenticated": "0/4",
            "publishable_full_bodies": "0/4", "raw_bodies_published": 0,
            "gate_promotions": 0, "phase1": "IN_PROGRESS",
        },
        "verdict": "PASS_BOUNDED_CANDIDATE_PENDING_FRESH_EXACT_HEAD_INDEPENDENT_SAFETY" if passed else "FAIL_PRESERVED_POLICY_CONTRADICTION_NO_CANDIDATE",
    }
    sys.stdout.write(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    return 0 if passed else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, subprocess.TimeoutExpired, RuntimeError, ValueError) as exc:
        sys.stderr.write(f"FAIL_PRESERVED: {type(exc).__name__}: {exc}\n")
        raise SystemExit(2)
