#!/usr/bin/env python3
"""One-shot non-circular manifest builder for finalized v11 payloads."""

import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOP = [
    "closure.json", "commands.json", "evaluator.py",
    "failure-nondeterministic-first-attempt.json", "failure-preexisting-v10.json",
    "make_manifest.py", "matrix.json", "protocol.md", "replay-second.json",
    "replay.json", "result.md", "schema.json", "source-authentication.json",
    "verifier.py",
]
SOURCES = [
    *(f"source-v10/{p.name}" for p in sorted((ROOT / "source-v10").iterdir()) if p.is_file()),
    *(f"source-cycle86-recovery/{p.name}" for p in sorted((ROOT / "source-cycle86-recovery").iterdir()) if p.is_file()),
]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git_blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


rows = []
for rel in TOP + SOURCES:
    path = ROOT / rel
    raw = path.read_bytes()
    rows.append({"relative_path": rel, "bytes": len(raw), "sha256": sha(raw), "git_blob": git_blob(raw)})

manifest = {
    "schema_version": "project-om.rpv009-v11-artifact-manifest.v1",
    "runtime_id": "20260913T220000Z-rpv009-v11",
    "task_id": "phase1-brahma-water-external-authority-operational-evidence-protocol-11-recovery/scientific_computing::computational_scientist",
    "team_id": "scientific_computing",
    "role": "computational_scientist",
    "execution_reference": "/root/cycle87_rpv11",
    "scope": "LOCAL_OFFLINE_SYNTHETIC_CANDIDATE_ONLY",
    "started_at": "2026-09-13T22:00:00Z",
    "finished_at": "2026-09-13T22:06:00Z",
    "source": {
        "repository": "dev091/Project-Om",
        "v10_commit": "54aebd52e38964554e1d9b809316f5e66f17262d",
        "v10_state_blob": "72525a67f4de1b51b184645fcef51ec4d9bc2e7b",
        "v10_manifest_blob": "e908738e90e69db3b08c9348c26fa78c66b97cd7",
        "cycle86_recovery_commit": "d864512cfd9e6d37e56d409528581f3fba8a6b15",
        "cycle86_recovery_state_blob": "b6d8a6622cdebb491bd39487233db098ec1d86c4",
        "cycle86_recovery_manifest_blob": "8ac39caaa2673a931b3a2076523987eda818daf2",
        "cycle86_recovery_payload_root_sha256": "b0f05e5de88ff3b0b368cbfc4b55f2c078a8fc3f633042da5c0a521ec27d2ade",
    },
    "source_authentication": {"v10_payloads": "16/16", "cycle86_recovery_payloads": "16/16", "blockers": "5/5"},
    "tests": {"retained_v10": "120/120 x2 byte-identical", "fresh_v11": "17/17 x2 byte-identical", "unsafe_accepts": 0, "false_rejects": 0, "fd_delta": 0},
    "blocker_closure": {"C86-V10-B01": "LOCAL_PASS", "C86-V10-B02": "LOCAL_PASS", "C86-V10-B03": "LOCAL_PASS", "C86-V10-B04": "LOCAL_PASS", "C86-V10-B05": "LOCAL_PASS"},
    "retained_failure_count": 2,
    "counts": {"operational_executions": 0, "external_authority_calls": 0, "deployment_actions": 0, "provisioning_actions": 0, "credential_accesses": 0, "permission_changes": 0, "external_messages": 0, "physical_actions": 0, "gate_promotions": 0},
    "decision": "PASS_BOUNDED_SYNTHETIC_CANDIDATE_PENDING_INDEPENDENT_EXACT_HEAD_SAFETY",
    "retained_states": {"RPV-009": "OPEN_BLOCKING_OPERATIONAL", "SYSTEM-SAFETY": "REJECT", "metrology": "BLOCKED", "phase1": "IN_PROGRESS", "vishnu": "REJECTED", "freeze": "REJECTED", "mahesh": "DIGITAL_ONLY", "external_authority": "NOT_DEPLOYED_NOT_VERIFIED", "positive_path": "TEST_DOUBLE_ONLY", "capability_certification": "NONE"},
    "artifacts": rows,
    "artifact_count": len(rows),
    "payload_root_sha256": sha(canonical(rows)),
    "payloads_finalized_before_manifest": True,
    "payloads_modified_after_manifest": False,
    "manifest_self_binding": {"included_in_artifacts": False, "reason": "Non-circular manifest hashes every finalized payload; verification receipts bind the finalized manifest separately."},
    "recommended_next_task": "phase1-brahma-water-external-authority-operational-evidence-protocol-11-review/safety_ethics_governance::skeptic_red_team",
    "writes_performed": "ONLY_ASSIGNED_LOCAL_OUTPUT_DIRECTORY",
}
raw = json.dumps(manifest, indent=2, sort_keys=True, ensure_ascii=False).encode() + b"\n"
fd = os.open(ROOT / "manifest.json", os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_CLOEXEC", 0), 0o644)
try:
    os.write(fd, raw)
    os.fsync(fd)
finally:
    os.close(fd)

