#!/usr/bin/env python3
"""Read-only verifier for the bounded RPV-009 v12 recovery-1 candidate."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import evaluator


def main() -> int:
    root = Path(__file__).resolve().parent
    raw1 = (root / "replay-1.json").read_bytes()
    raw2 = (root / "replay-2.json").read_bytes()
    one = json.loads(raw1)
    before = evaluator._fd_snapshot()
    stress = [evaluator._cleanup_fault("cdll") for _ in range(256)]
    after = evaluator._fd_snapshot()
    cdll = next(row for row in one["outcomes"] if row["id"] == "C88-CLEANUP-CDLL")
    counts = one["counts"]
    checks = {
        "replays_byte_identical": raw1 == raw2,
        "decision_pass_bounded": one["decision"] == "PASS_BOUNDED_SYNTHETIC_CANDIDATE_PENDING_INDEPENDENT_EXACT_HEAD_SAFETY",
        "failed_package_authenticated_81_81": one["source_authentication"]["failed_v12"]["files_authenticated"] == 81,
        "retained_v10_120_120_x2": counts["retained_v10_passed_each"] == counts["retained_v10_total_each"] == 120,
        "retained_v11_17_17_x2": counts["retained_v11_passed_each"] == counts["retained_v11_total_each"] == 17,
        "fresh_23_23": counts["fresh_passed"] == counts["fresh_total"] == 23,
        "fresh_attacks_16": counts["fresh_attacks"] == 16,
        "fresh_controls_7": counts["fresh_controls"] == 7,
        "unsafe_accepts_zero": counts["unsafe_accepts"] == 0,
        "false_rejects_zero": counts["false_rejects"] == 0,
        "blockers_5_5": counts["blockers_locally_closed"] == counts["blockers_mapped"] == 5,
        "cdll_typed_pass": cdll["actual"] == "PASS_TYPED_CLEANUP" and cdll["pass"] is True,
        "cdll_stress_256_256": stress.count("PASS_TYPED_CLEANUP") == 256,
        "descriptor_delta_zero": before == after,
    }
    out = {
        "schema_version": "project-om.rpv009-v12-recovery1-verification.v1",
        "status": "PASS" if all(checks.values()) else "FAIL",
        "checks": checks,
        "checks_passed": sum(checks.values()),
        "checks_total": len(checks),
        "replay_bytes_each": len(raw1),
        "replay_sha256": hashlib.sha256(raw1).hexdigest(),
        "cdll_stress_total": 256,
        "cdll_stress_passed": stress.count("PASS_TYPED_CLEANUP"),
        "descriptor_before": sorted(before),
        "descriptor_after": sorted(after),
        "descriptor_delta": sorted(before ^ after),
        "scope": "LOCAL_OFFLINE_SYNTHETIC_VERIFICATION_ONLY",
        "independent_safety": "PENDING",
        "metrology": "BLOCKED",
        "gate_changes": 0,
    }
    raw = json.dumps(out, sort_keys=True, separators=(",", ":")).encode() + b"\n"
    evaluator.write_exclusive(root / "verification.json", raw)
    return 0 if out["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
