#!/usr/bin/env python3
"""Read-only verification of finalized v14 execution payloads."""
from __future__ import annotations
import hashlib, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def main() -> int:
    raw1, raw2 = (ROOT / "replay-1.json").read_bytes(), (ROOT / "replay-2.json").read_bytes()
    one = json.loads(raw1)
    c = one["counts"]
    checks = {
        "replays_byte_identical": raw1 == raw2,
        "candidate_decision": one["decision"] == "PASS_BOUNDED_SYNTHETIC_CANDIDATE_PENDING_INDEPENDENT_EXACT_HEAD_SAFETY",
        "v13_125_125": one["source_authentication"]["v13_candidate"]["files_verified_total"] == 125,
        "safety_144_144": one["source_authentication"]["safety_rejection"]["files_verified_total"] == 144,
        "safety_reject_retained": one["source_authentication"]["safety_rejection"]["decision"] == "REJECT",
        "metadata_failures_preserved_8_8": len(one["source_authentication"]["safety_rejection"]["metadata_regeneration_failures_preserved"]) == 8,
        "retained_v10": c["retained_v10_passed_each"] == c["retained_v10_total_each"] == 120,
        "retained_v11": c["retained_v11_passed_each"] == c["retained_v11_total_each"] == 17,
        "retained_v12": c["retained_v12_passed"] == c["retained_v12_total"] == 23,
        "retained_v13": c["retained_v13_passed_each"] == c["retained_v13_total_each"] == 12,
        "fresh_12_12": c["fresh_passed"] == c["fresh_total"] == 12,
        "blockers_4_4": c["blockers_locally_closed"] == c["blockers_mapped"] == 4,
        "unsafe_zero": c["unsafe_accepts"] == 0,
        "false_rejects_zero": c["false_rejects"] == 0,
        "untyped_zero": c["untyped_exceptions"] == 0,
        "descriptor_delta_zero": one["descriptor_delta"] == [],
    }
    result = {"schema_version":"project-om.rpv009-v14-candidate-verification.v1",
              "status":"PASS" if all(checks.values()) else "FAIL","checks":checks,
              "checks_passed":sum(checks.values()),"checks_total":len(checks),
              "replay_bytes_each":len(raw1),"replay_sha256_each":hashlib.sha256(raw1).hexdigest(),
              "gate_changes":0,"independent_safety":"QUEUED_LATER_CYCLE","metrology":"BLOCKED"}
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))
    return 0 if result["status"] == "PASS" else 1

if __name__ == "__main__": raise SystemExit(main())
