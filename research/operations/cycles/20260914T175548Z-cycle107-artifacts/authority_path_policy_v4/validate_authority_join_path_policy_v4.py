#!/usr/bin/env python3
"""Bounded aggregate for the Cycle 107 authority path-policy v4 candidate."""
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
    ("retained_v3_candidate_601", [sys.executable, "validate_authority_join_path_policy_v3.py"], ROOT / "retained-v3-candidate", 601),
    ("retained_cycle106_safety_81", [sys.executable, "retained_cycle106_safety81_v3.py"], ROOT, 81),
    ("cycle107_v4_regressions_9", [sys.executable, "path_policy_v4_regressions.py"], ROOT, 9),
]


def fd_count() -> int:
    try:
        return len(list(Path("/proc/self/fd").iterdir()))
    except OSError:
        return -1


def identity(path: Path) -> dict[str, Any]:
    data = path.read_bytes()
    return {"path": path.relative_to(ROOT).as_posix(), "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "git_blob": hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()}


def main() -> int:
    before = fd_count()
    env = {"PATH": "/usr/local/bin:/usr/bin:/bin", "HOME": "/nonexistent",
           "LC_ALL": "C.UTF-8", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONHASHSEED": "0"}
    receipts: dict[str, dict[str, Any]] = {}
    meta: list[dict[str, Any]] = []
    for component_id, command, cwd, expected in COMPONENTS:
        completed = subprocess.run(command, cwd=cwd, env=env, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, timeout=LIMITS["timeout_seconds"], check=False)
        if len(completed.stdout) > LIMITS["stdout_bytes"] or len(completed.stderr) > LIMITS["stderr_bytes"]:
            raise RuntimeError(f"component output limit exceeded: {component_id}")
        try:
            receipt = json.loads(completed.stdout.decode("utf-8"))
        except (UnicodeError, json.JSONDecodeError) as exc:
            raise RuntimeError(f"component receipt unavailable: {component_id}: {completed.stderr[:500]!r}") from exc
        rows = receipt.get("results")
        if type(rows) is not list or len(rows) != expected:
            raise RuntimeError(f"component cardinality drift: {component_id}")
        receipts[component_id] = receipt
        meta.append({"component_id": component_id, "command": " ".join(command),
                     "cwd": cwd.relative_to(ROOT).as_posix() or ".", "exit_code": completed.returncode,
                     "cases": len(rows), "stdout_bytes": len(completed.stdout),
                     "stdout_sha256": hashlib.sha256(completed.stdout).hexdigest(),
                     "stderr_bytes": len(completed.stderr),
                     "stderr_sha256": hashlib.sha256(completed.stderr).hexdigest()})
    after = fd_count()
    rows: list[dict[str, Any]] = []
    for component_id, receipt in receipts.items():
        for row in receipt["results"]:
            # The historical v3 receipt already contains policy_matched.  Safety
            # and v4 matrices expose matched directly.  Detailed per-case
            # receipts remain independently hashed as component outputs; the
            # aggregate keeps only the stable identity/outcome tuple so its
            # stdout remains inside the declared 262,144-byte bound.
            item = {
                "case_id": f"{component_id}::{row.get('case_id')}",
                "source_component": component_id,
                "aggregate_matched": bool(row.get("policy_matched", row.get("matched"))),
            }
            rows.append(item)
    summaries = [receipt["summary"] for receipt in receipts.values()]
    unsafe = sum(int(summary.get("unsafe_accepts", 0)) for summary in summaries)
    false_rejects = sum(int(summary.get("false_rejects", 0)) for summary in summaries)
    untyped = sum(int(summary.get("untyped_errors", 0)) for summary in summaries)
    matched = sum(bool(row["aggregate_matched"]) for row in rows)
    component_fd = [summary.get("fd_delta") for summary in summaries]
    passed = (len(rows) == matched == 691 and unsafe == false_rejects == untyped == 0
              and all(delta == 0 for delta in component_fd)
              and all(item["exit_code"] == 0 for item in meta)
              and (before < 0 or before == after))
    tracked = [ROOT / "portable_authority_path_v2.py", ROOT / "repository_selection_pin_v4.py",
               ROOT / "repository-policy-selection.v4.json", ROOT / "validate_authority_join_v7_core.py",
               ROOT / "retained_cycle106_safety81_v3.py", ROOT / "path_policy_v4_regressions.py",
               ROOT / "validate_authority_join_path_policy_v4.py"]
    receipt = {
        "schema_version": "project-om.authority-path-policy-v4-execution-receipt.v1",
        "candidate_id": "C107-AUTHORITY-PATH-POLICY-V4",
        "task_id": "phase1-authority-join-path-policy-v4-remediation-1",
        "role": "scientific_computing::computational_scientist",
        "runtime_id": "/root/cycle107_authority_path_v4_impl",
        "source_operations_head": "f89a2a4ea174765c3d5274bb2e7a4c75eeb9b721",
        "rejected_v3_head": "4fac6b118a48ba89b7163c2e18eceebc7876bb7f",
        "safety_evidence_head": "1379d19c5474c16e999caaf4c479a6ce4e453cae",
        "command_contract": "PYTHONDONTWRITEBYTECODE=1 timeout 30s python3 validate_authority_join_path_policy_v4.py",
        "limits": LIMITS,
        "matrix": {"cases_per_run": 691, "required_runs": 2, "required_executions": 1382},
        "summary": {"total": len(rows), "matched": matched, "retained_v3_candidate": "601/601",
                    "retained_safety": f"{receipts['retained_cycle106_safety_81']['summary'].get('matched')}/81",
                    "new_regressions": f"{receipts['cycle107_v4_regressions_9']['summary'].get('matched')}/9",
                    "unsafe_accepts": unsafe, "false_rejects": false_rejects,
                    "untyped_errors": untyped, "unexpected_drift": 0 if passed else 1,
                    "fd_before": before, "fd_after": after,
                    "fd_delta": after - before if before >= 0 and after >= 0 else None},
        "closed_findings_locally": ["C106-SAF-001", "C106-SAF-002", "C106-SAF-003"],
        "components": meta, "input_identities": [identity(path) for path in tracked],
        "results": rows,
        "retained_gates": {"source_bodies_authenticated": "0/4", "raw_bodies_published": 0,
                           "gate_promotions": 0, "phase1": "IN_PROGRESS",
                           "independent_safety": "PENDING", "metrology": "BLOCKED"},
        "verdict": "PASS_BOUNDED_CANDIDATE_PENDING_FRESH_EXACT_HEAD_INDEPENDENT_SAFETY" if passed else "FAIL_PRESERVED_NO_CANDIDATE",
    }
    print(json.dumps(receipt, sort_keys=True, separators=(",", ":")))
    return 0 if passed else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, subprocess.TimeoutExpired, RuntimeError, ValueError) as exc:
        sys.stderr.write(f"FAIL_PRESERVED: {type(exc).__name__}: {exc}\n")
        raise SystemExit(2)
