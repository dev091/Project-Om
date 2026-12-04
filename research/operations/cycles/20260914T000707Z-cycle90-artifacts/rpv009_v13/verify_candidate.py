#!/usr/bin/env python3
"""Read-only verification of finalized v13 execution payloads."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def main() -> int:
    one_raw = (ROOT / "replay-1.json").read_bytes()
    two_raw = (ROOT / "replay-2.json").read_bytes()
    one = json.loads(one_raw)
    counts = one["counts"]
    checks = {
        "replays_byte_identical": one_raw == two_raw,
        "decision_candidate": one["decision"] == "PASS_BOUNDED_SYNTHETIC_CANDIDATE_PENDING_INDEPENDENT_EXACT_HEAD_SAFETY",
        "source_v12_98_98": one["source_authentication"]["v12_candidate"]["files_verified_total"] == 98,
        "source_safety_11_11": one["source_authentication"]["safety_rejection"]["files_verified_total"] == 11,
        "safety_decision_retained_reject": one["source_authentication"]["safety_rejection"]["decision"] == "REJECT",
        "retained_v10_120_120": counts["retained_v10_passed_each"] == counts["retained_v10_total_each"] == 120,
        "retained_v11_17_17": counts["retained_v11_passed_each"] == counts["retained_v11_total_each"] == 17,
        "retained_v12_23_23": counts["retained_v12_fresh_passed"] == counts["retained_v12_fresh_total"] == 23,
        "fresh_12_12": counts["fresh_passed"] == counts["fresh_total"] == 12,
        "blockers_5_5": counts["blockers_locally_closed"] == counts["blockers_mapped"] == 5,
        "unsafe_zero": counts["unsafe_accepts"] == 0,
        "false_rejects_zero": counts["false_rejects"] == 0,
        "untyped_zero": counts["untyped_exceptions"] == 0,
        "descriptor_delta_zero": one["descriptor_delta"] == [],
    }
    result = {"schema_version":"project-om.rpv009-v13-candidate-verification.v1",
              "status":"PASS" if all(checks.values()) else "FAIL",
              "checks":checks,"checks_passed":sum(checks.values()),"checks_total":len(checks),
              "replay_bytes_each":len(one_raw),"replay_sha256_each":hashlib.sha256(one_raw).hexdigest(),
              "gate_changes":0,"independent_safety":"PENDING","metrology":"BLOCKED"}
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))
    return 0 if result["status"] == "PASS" else 1

if __name__ == "__main__":
    raise SystemExit(main())
