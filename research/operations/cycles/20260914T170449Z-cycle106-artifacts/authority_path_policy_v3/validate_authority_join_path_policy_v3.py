#!/usr/bin/env python3
"""Bounded aggregate for the Cycle 106 authority path-policy v3 candidate."""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
LIMITS = {"timeout_seconds": 30, "stdout_bytes": 262_144, "stderr_bytes": 65_536}
COMPONENTS = [
    (
        "retained_v2_candidate_500",
        [sys.executable, "validate_authority_join_policy_v2.py"],
        ROOT / "retained-v2-candidate", 500,
    ),
    (
        "retained_cycle105_safety_83",
        [sys.executable, "retained_cycle105_safety83_v2.py"],
        ROOT, 83,
    ),
    (
        "cycle106_v3_regressions_18",
        [sys.executable, "path_policy_v3_regressions.py"],
        ROOT, 18,
    ),
]


def fd_count() -> int:
    try:
        return len(list(Path("/proc/self/fd").iterdir()))
    except OSError:
        return -1


def identity(path: Path) -> dict[str, Any]:
    data = path.read_bytes()
    return {
        "path": path.relative_to(ROOT).as_posix(), "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "git_blob": hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest(),
    }


def main() -> int:
    before = fd_count()
    environment = {
        "PATH": "/usr/local/bin:/usr/bin:/bin", "HOME": "/nonexistent",
        "LC_ALL": "C.UTF-8", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONHASHSEED": "0",
    }
    component_receipts: dict[str, dict[str, Any]] = {}
    component_meta: list[dict[str, Any]] = []
    for component_id, command, cwd, expected_cases in COMPONENTS:
        completed = subprocess.run(
            command, cwd=cwd, env=environment, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, timeout=LIMITS["timeout_seconds"], check=False,
        )
        if len(completed.stdout) > LIMITS["stdout_bytes"] or len(completed.stderr) > LIMITS["stderr_bytes"]:
            raise RuntimeError(f"component output limit exceeded: {component_id}")
        try:
            receipt = json.loads(completed.stdout.decode("utf-8"))
        except (UnicodeError, json.JSONDecodeError) as exc:
            raise RuntimeError(f"component receipt unavailable: {component_id}") from exc
        rows = receipt.get("results")
        if type(rows) is not list or len(rows) != expected_cases:
            raise RuntimeError(f"component cardinality drift: {component_id}")
        component_receipts[component_id] = receipt
        component_meta.append({
            "component_id": component_id, "command": " ".join(command),
            "cwd": cwd.relative_to(ROOT).as_posix() or ".", "exit_code": completed.returncode,
            "cases": len(rows), "stdout_bytes": len(completed.stdout),
            "stdout_sha256": hashlib.sha256(completed.stdout).hexdigest(),
            "stderr_bytes": len(completed.stderr),
            "stderr_sha256": hashlib.sha256(completed.stderr).hexdigest(),
        })

    after = fd_count()
    v2 = component_receipts["retained_v2_candidate_500"]
    safety = component_receipts["retained_cycle105_safety_83"]
    regressions = component_receipts["cycle106_v3_regressions_18"]
    v2_summary, safety_summary, regression_summary = v2["summary"], safety["summary"], regressions["summary"]
    retained_v2 = v2_summary.get("policy_adjusted_matched") == 500 and v2_summary.get("total") == 500
    retained_safety = safety_summary.get("matched") == safety_summary.get("total") == 83
    new_regressions = regression_summary.get("matched") == regression_summary.get("total") == 18
    authorized = set(v2.get("legacy_mismatches", []))
    case_records: list[dict[str, Any]] = []
    for component_id, receipt in component_receipts.items():
        for row in receipt["results"]:
            copied = dict(row)
            copied["source_component"] = component_id
            copied["original_matched"] = bool(row.get("matched"))
            copied["policy_matched"] = bool(row.get("matched")) or (
                component_id == "retained_v2_candidate_500" and row.get("case_id") in authorized
            )
            copied["case_id"] = f"{component_id}::{row.get('case_id')}"
            case_records.append(copied)
    unsafe = sum(int(row.get("unsafe_accepts", 0)) for row in (v2_summary, safety_summary, regression_summary))
    false_rejects = int(safety_summary.get("false_rejects", 0)) + int(regression_summary.get("false_rejects", 0))
    untyped = sum(int(row.get("untyped_errors", 0)) for row in (v2_summary, safety_summary, regression_summary))
    component_fd = [row.get("fd_delta") for row in (v2_summary, safety_summary, regression_summary)]
    passed = (
        retained_v2 and retained_safety and new_regressions
        and unsafe == false_rejects == untyped == 0
        and all(delta == 0 for delta in component_fd)
        and all(row["exit_code"] == 0 for row in component_meta)
        and (before < 0 or before == after)
    )
    tracked = [
        ROOT / "portable_authority_path_v2.py",
        ROOT / "portable-authority-path-policy.v2.json",
        ROOT / "policy-selection.v2.json",
        ROOT / "validate_authority_join_v7_core.py",
        ROOT / "retained_cycle105_safety83_v2.py",
        ROOT / "path_policy_v3_regressions.py",
        ROOT / "validate_authority_join_path_policy_v3.py",
        ROOT / "retained-v2-candidate" / "validate_authority_join_policy_v2.py",
        ROOT / "retained-v2-candidate" / "validate_authority_join_v7_core.py",
    ]
    receipt = {
        "schema_version": "project-om.authority-join-path-policy-v3-execution-receipt.v1",
        "candidate_id": "C106-AUTHORITY-PATH-POLICY-V3",
        "task_id": "phase1-authority-join-path-policy-v3-remediation-1",
        "role": "scientific_computing::computational_scientist",
        "source_operations_head": "975e20a3a2a3875b2a18b4d7e16ff14f67f3ded6",
        "rejected_v2_head": "ffcbdadbcf2c3659877f8271d08a025295a4d5bd",
        "rejected_v2_manifest_blob": "984dc11c56fcc525ca0ef8c645d01657644db0d0",
        "safety_evidence_head": "e11bb3350e4fd8f643f4ee76050b1e01ce307d47",
        "safety_manifest_blob": "b204f0ee0f98bfd7922fac64f6d56c9a07e4d417",
        "command_contract": "PYTHONDONTWRITEBYTECODE=1 timeout 30s python3 validate_authority_join_path_policy_v3.py",
        "limits": LIMITS,
        "matrix": {"cases_per_run": 601, "required_runs": 2, "required_executions": 1202},
        "summary": {
            "total": len(case_records), "matched": sum(bool(row["policy_matched"]) for row in case_records),
            "retained_v2_candidate": "500/500" if retained_v2 else "FAIL",
            "retained_safety": f'{safety_summary.get("matched")}/83',
            "new_regressions": f'{regression_summary.get("matched")}/18',
            "legacy_trace": v2_summary.get("legacy_trace"),
            "authorized_policy_deltas": v2_summary.get("authorized_policy_deltas"),
            "unsafe_accepts": unsafe, "false_rejects": false_rejects,
            "untyped_errors": untyped, "unexpected_drift": 0 if passed else 1,
            "fd_before": before, "fd_after": after,
            "fd_delta": after - before if before >= 0 and after >= 0 else None,
        },
        "closed_findings_locally": [f"C105-SAF-{number:03d}" for number in range(1, 7)],
        "components": component_meta,
        "input_identities": [identity(path) for path in tracked],
        "results": case_records,
        "retained_gates": {
            "source_bodies_authenticated": "0/4", "raw_bodies_published": 0,
            "gate_promotions": 0, "phase1": "IN_PROGRESS",
            "independent_safety": "PENDING", "metrology": "BLOCKED",
        },
        "verdict": "PASS_BOUNDED_CANDIDATE_PENDING_FRESH_EXACT_HEAD_INDEPENDENT_SAFETY" if passed else "FAIL_PRESERVED_NO_CANDIDATE",
    }
    print(json.dumps(receipt, separators=(",", ":"), sort_keys=True))
    return 0 if passed else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, subprocess.TimeoutExpired, RuntimeError, ValueError) as exc:
        sys.stderr.write(f"FAIL_PRESERVED: {type(exc).__name__}: {exc}\n")
        raise SystemExit(2)
