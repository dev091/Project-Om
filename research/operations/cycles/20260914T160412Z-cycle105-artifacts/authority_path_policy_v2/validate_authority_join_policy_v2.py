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
MATRIX = json.loads((ROOT / "acceptance-matrix.policy-v2.json").read_text("utf-8"))

COMMANDS = [
    ("v6_candidate_retained", [sys.executable, "validate_authority_join_v7_core.py"], "results", 220),
    ("cycle99_prior_safety_retained", [sys.executable, "retained_prior92_v6.py"], "fresh_review.results", 92),
    ("cycle99_fresh_v4_retained", [sys.executable, "retained_fresh67_v6.py"], "results", 67),
    ("cycle100_fresh_v5_retained", [sys.executable, "retained_fresh31_v6.py", "validate_authority_join_v7_core.py"], "results", 31),
    ("cycle101_fresh_safety_retained", [sys.executable, "retained_cycle101_fresh52_v7.py"], "results", 52),
    ("cycle103_v7_regressions", [sys.executable, "v7_regressions.py"], "results", 24),
    ("path_policy_v2", [sys.executable, "path_policy_v2_cases.py"], "results", 14),
]

AUTHORIZED_MISMATCHES = {
    "cycle99_fresh_v4_retained::FRESH-CTRL-006-NONDRIVE-COLON": "PATH-REJECT-001-NONDRIVE-COLON",
    "cycle99_fresh_v4_retained::FRESH-CTRL-007-DIGIT-COLON": "PATH-REJECT-002-DIGIT-COLON",
    "cycle100_fresh_v5_retained::FRESH-PATH-CTRL-003-C1-NEL": "PATH-REJECT-003-C1-NEL",
    "cycle100_fresh_v5_retained::FRESH-PATH-CTRL-004-BIDI-RLO": "PATH-REJECT-004-BIDI-RLO",
}


def fd_count() -> int:
    try:
        return len(list(Path("/proc/self/fd").iterdir()))
    except OSError:
        return -1


def identity(name: str) -> dict[str, Any]:
    data = (ROOT / name).read_bytes()
    return {
        "path": name, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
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
        "PATH": "/usr/local/bin:/usr/bin:/bin", "HOME": "/nonexistent",
        "LC_ALL": "C.UTF-8", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONHASHSEED": "0",
    }
    for component_id, command, result_path, expected_count in COMMANDS:
        completed = subprocess.run(
            command, cwd=ROOT, env=environment, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, timeout=10, check=False,
        )
        if len(completed.stdout) > 262_144 or len(completed.stderr) > 65_536:
            raise RuntimeError(f"component output limit exceeded: {component_id}")
        try:
            receipt = json.loads(completed.stdout.decode("utf-8"))
        except (UnicodeError, json.JSONDecodeError) as exc:
            raise RuntimeError(f"component receipt unavailable: {component_id}") from exc
        rows = nested(receipt, result_path)
        if len(rows) != expected_count:
            raise RuntimeError(f"component cardinality drift: {component_id}")
        for row in rows:
            copied = dict(row)
            copied["case_id"] = f"{component_id}::{row['case_id']}"
            copied["component"] = component_id
            results.append(copied)
        components.append({
            "id": component_id, "command": " ".join(command),
            "exit_code": completed.returncode, "cases": len(rows),
            "matched": sum(bool(row.get("matched")) for row in rows),
            "stdout_bytes": len(completed.stdout),
            "stdout_sha256": hashlib.sha256(completed.stdout).hexdigest(),
            "stderr_bytes": len(completed.stderr),
            "stderr_sha256": hashlib.sha256(completed.stderr).hexdigest(),
        })

    after = fd_count()
    legacy = results[:486]
    policy_rows = results[486:]
    legacy_mismatches = {row["case_id"] for row in legacy if not row.get("matched")}
    replacement_rows = policy_rows[:4]
    resolver_rows = policy_rows[4:]
    replacement_ids = {row["case_id"].split("::", 1)[1] for row in replacement_rows}
    expected_replacement_ids = set(AUTHORIZED_MISMATCHES.values())
    unsafe = sum(row["expected"] == "REJECT" and row["observed"] == "PASS" for row in results)
    untyped = sum(row["observed"] == "ERROR_UNTYPED" for row in results)
    new_legacy_drift = len(legacy_mismatches.symmetric_difference(AUTHORIZED_MISMATCHES))
    authorized_deltas = len(legacy_mismatches & set(AUTHORIZED_MISMATCHES))
    replacement_matched = sum(bool(row.get("matched")) for row in replacement_rows)
    resolver_matched = sum(bool(row.get("matched")) for row in resolver_rows)
    policy_adjusted_matched = sum(bool(row.get("matched")) for row in results) + authorized_deltas
    passed = (
        len(results) == 500 and sum(bool(row.get("matched")) for row in legacy) == 482
        and legacy_mismatches == set(AUTHORIZED_MISMATCHES)
        and replacement_ids == expected_replacement_ids
        and authorized_deltas == 4 and replacement_matched == 4 and resolver_matched == 10
        and new_legacy_drift == unsafe == untyped == 0 and policy_adjusted_matched == 500
        and (before < 0 or after == before)
    )
    tracked = [
        "validate_authority_join_policy_v2.py", "portable_authority_path_v2.py",
        "path_policy_v2_cases.py", "policy-selection.v2.json",
        "portable-authority-path-policy.v2.json", "acceptance-matrix.policy-v2.json",
        "acceptance-matrix.v7.json", "validate_authority_join_v7_core.py",
        "retained_prior92_v6.py", "retained_fresh67_v6.py",
        "retained_fresh31_v6.py", "retained_cycle101_fresh52_v7.py",
        "v7_regressions.py", "cycle101-fresh-cases.json",
        "repository-authority-index.v7.json", "authority-join.v7.json",
        "rights-matrix.v7.json", "cases.v7.json",
        "predecessor-retained-fresh67-v6.py", "predecessor-retained-fresh31-v6.py",
    ]
    receipt = {
        "schema_version": "project-om.authority-join-path-policy-v2-execution-receipt.v1",
        "candidate_id": "C105-AUTHORITY-PATH-POLICY-V2",
        "candidate_source_commit": "b43a1a07e20558de613d6e0bbea15983bd7f7f68",
        "source_operations_head": "548ae94458e7b8c61beeef6e792fa2af567aceb8",
        "reviewed_policy_head": "cfba07523f4f2efd919858eb71001da12ead9a66",
        "reviewed_policy_blob": "8a6d6a84bd77aae63ff899a7e862df23e8f1714d",
        "command_contract": "PYTHONDONTWRITEBYTECODE=1 timeout 30s python3 validate_authority_join_policy_v2.py",
        "limits": MATRIX["limits"],
        "matrix": {"cases_per_run": 500, "required_runs": 2, "required_executions": 1000},
        "summary": {
            "raw_matched": sum(bool(row.get("matched")) for row in results),
            "policy_adjusted_matched": policy_adjusted_matched, "total": len(results),
            "legacy_trace": f'{sum(bool(row.get("matched")) for row in legacy)}/486',
            "authorized_policy_deltas": f"{authorized_deltas}/4",
            "replacement_regressions": f"{replacement_matched}/4",
            "resolver_tests": f"{resolver_matched}/10",
            "new_legacy_drift": new_legacy_drift, "unsafe_accepts": unsafe,
            "untyped_errors": untyped, "fd_before": before, "fd_after": after,
            "fd_delta": after - before if before >= 0 and after >= 0 else None,
        },
        "authorized_supersession": AUTHORIZED_MISMATCHES,
        "legacy_mismatches": sorted(legacy_mismatches),
        "components": components,
        "input_identities": [identity(name) for name in tracked],
        "uncertainty": {
            "native_windows_macos_execution": "NOT_PERFORMED",
            "length_bounds": "REVIEW_PENDING_NOT_ACTIVATED",
            "unicode_property_basis": "PINNED_EXPLICIT_CODEPOINT_SET_NO_RUNTIME_DATABASE",
        },
        "retained_gates": {
            "accepted_mappings": "0/4", "source_bodies_authenticated": "0/4",
            "publishable_full_bodies": "0/4", "raw_bodies_published": 0,
            "gate_promotions": 0, "phase1": "IN_PROGRESS",
        },
        "results": results,
        "verdict": "PASS_BOUNDED_CANDIDATE_PENDING_FRESH_EXACT_HEAD_INDEPENDENT_SAFETY" if passed else "FAIL_PRESERVED_NO_CANDIDATE",
    }
    sys.stdout.write(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    return 0 if passed else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, subprocess.TimeoutExpired, RuntimeError, ValueError) as exc:
        sys.stderr.write(f"FAIL_PRESERVED: {type(exc).__name__}: {exc}\n")
        raise SystemExit(2)
