#!/usr/bin/env python3
"""Create the non-circular immutable Safety recovery manifest once."""

import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PAYLOADS = [
    "authentication-local.json",
    "commands.json",
    "failure-first-attempt.json",
    "failure-second-attempt.json",
    "fresh-checks.json",
    "github-authentication.json",
    "independent-replay-1.json",
    "independent-replay-2.json",
    "make_manifest.py",
    "replay-verification.json",
    "result.md",
    "review.md",
    "review_harness.py",
    "summary.json",
    "verifier.py",
]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git_blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


rows = []
for relative_path in PAYLOADS:
    raw = (ROOT / relative_path).read_bytes()
    rows.append(
        {
            "relative_path": relative_path,
            "bytes": len(raw),
            "sha256": sha(raw),
            "git_blob": git_blob(raw),
        }
    )

summary = json.loads((ROOT / "summary.json").read_bytes())
manifest = {
    "schema_version": "project-om.rpv009-v11-safety-recovery-manifest.v1",
    "run_id": "20260913T223000Z-rpv009-v11-safety-recovery",
    "task_id": "phase1-brahma-water-external-authority-operational-evidence-protocol-11-review-recovery-1/safety_ethics_governance::skeptic_red_team",
    "team_id": "safety_ethics_governance",
    "role": "skeptic_red_team",
    "execution_reference": "/root/cycle88_rpv11_safety_recovery",
    "scope": "LOCAL_SYNTHETIC_STATIC_FILE_INTEGRITY_REVIEW_ONLY",
    "started_at": summary["started_at"],
    "finished_at": summary["finished_at"],
    "target": summary["target"],
    "source_authentication": {
        "candidate_commit": "PASS",
        "candidate_state_blob": "PASS",
        "candidate_files": "51/51",
        "manifest_payloads": "48/48",
        "dual_candidate_receipts": "PASS_BYTE_IDENTICAL",
        "prior_failure_record": "PASS_PRESERVED_NOT_ACCEPTED",
    },
    "tests": {
        "retained_v10": "120/120 x2",
        "candidate_v11": "17/17 x2",
        "candidate_replay_bytes": 6292,
        "candidate_replay_sha256": "b51411cb9f7b35d01e9fe8f8a58d05c13a3a1c6acd6adf4b9d51403d6c2d4839",
        "fresh_total": 23,
        "fresh_attacks": 14,
        "fresh_controls": 9,
        "fresh_unsafe_or_untyped": 14,
        "fresh_false_rejects": 0,
        "blocking_path_groups": 5,
    },
    "blocking_findings": {
        "C88-V11-B01": "CALLER_SELECTED_AUTHORITY_TABLE_UNSAFE_ACCEPT_2_OF_2",
        "C88-V11-B02": "FORGED_MUTABLE_PUBLICATION_HANDLE_UNSAFE_ACCEPT_3_OF_3",
        "C88-V11-B03": "CALLER_ASSERTED_CAPABILITY_STATE_UNSAFE_ACCEPT_2_OF_2",
        "C88-V11-B04": "UNBOUND_MUTABLE_VARIANT_UNSAFE_ACCEPT_4_OF_4",
        "C88-V11-B05": "ERROR_PATH_UNTYPED_DESCRIPTOR_LEAK_3_OF_3",
    },
    "decision": "REJECT",
    "controlling_states": summary["controlling_states"],
    "retained_failures": [
        "Cycle87 platform-filtered Safety finalization: failed, no accepted disposition",
        "Cycle88 first harness attempt: import registration error, 0 review cases",
        "Cycle88 second harness attempt: result classification error after 21 cases, 0 finalized artifacts",
    ],
    "actions": {
        "operational_executions": 0,
        "external_authority_calls": 0,
        "deployments": 0,
        "provisioning": 0,
        "credential_accesses": 0,
        "permission_changes": 0,
        "external_messages": 0,
        "paid_api_calls": 0,
        "physical_actions": 0,
        "gate_promotions": 0,
        "github_writes_by_specialist": 0,
    },
    "artifacts": rows,
    "artifact_count": len(rows),
    "payload_root_sha256": sha(canonical(rows)),
    "payloads_finalized_before_manifest": True,
    "payloads_modified_after_manifest": False,
    "manifest_self_binding": {
        "included_in_artifacts": False,
        "reason": "Non-circular manifest hashes every finalized payload; two later receipts bind the manifest.",
    },
    "next_task": "separately versioned v12 remediation for all five blockers; new exact-head Safety before Metrology",
}
raw = json.dumps(manifest, indent=2, sort_keys=True, ensure_ascii=False).encode() + b"\n"
fd = os.open(
    ROOT / "manifest.json",
    os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_CLOEXEC", 0),
    0o644,
)
try:
    sent = 0
    while sent < len(raw):
        sent += os.write(fd, raw[sent:])
    os.fsync(fd)
finally:
    os.close(fd)
