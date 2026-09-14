#!/usr/bin/env python3
import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EXCLUDED = {"manifest.json", "verification-1.json", "verification-2.json"}

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()

def sha256(raw):
    return hashlib.sha256(raw).hexdigest()

def git_blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()

rows = []
for path in sorted(p for p in ROOT.rglob("*") if p.is_file()):
    rel = path.relative_to(ROOT).as_posix()
    if rel in EXCLUDED or "/__pycache__/" in "/" + rel:
        continue
    raw = path.read_bytes()
    rows.append({"relative_path": rel, "bytes": len(raw), "sha256": sha256(raw), "git_blob": git_blob(raw)})

manifest = {
    "schema_version": "project-om.rpv009-v12-failed-package-manifest.v1",
    "runtime_id": "20260913T225000Z-rpv009-v12",
    "task_id": "phase1-brahma-water-external-authority-operational-evidence-protocol-12-recovery/scientific_computing::computational_scientist",
    "team_id": "scientific_computing",
    "role": "computational_scientist",
    "execution_reference": "/root/cycle88_rpv12",
    "started_at": "2026-09-13T22:50:00Z",
    "finished_at": "2026-09-13T22:53:30Z",
    "scope": "LOCAL_OFFLINE_SYNTHETIC_FAILED_ATTEMPT_ONLY",
    "source": {
        "checkpoint_commit": "b027f0258c7df8f4a7c4dab64c95f8a0305bb8c5",
        "checkpoint_state_blob": "e4e7c5c1fbe0dcbf0270b5a75848e775209bc2d0",
        "v11_commit": "9453bb7c74775faae23a36019141f53db148a054",
        "v11_state_blob": "bd72815442ba4a1c9cdc1b0325824432d016b9fd",
        "v11_manifest_blob": "7308c9286e3c3139df77823f628644779f16e0a9",
        "safety_publication_commit": "efa2586a7536c4645a785a3fe5ef42c4e428ca6c",
        "safety_manifest_blob": "2a539f6cc9678aeeb44e050e8f88cfe313fd7317"
    },
    "source_authentication": {
        "v11_payloads": "48/48",
        "safety_payloads": "15/15",
        "retained_v10": "120/120 x2 byte-identical",
        "retained_v11": "17/17 x2 byte-identical"
    },
    "tests": {
        "fresh": "22/23",
        "fresh_attacks": 16,
        "fresh_controls": 7,
        "unsafe_or_untyped": 1,
        "false_rejects": 0,
        "open_case": "C88-CLEANUP-CDLL",
        "failed_receipt_sha256": "b9709da39295478997d5220dde1ac88750063379766c0c9eb224708152b0c06a",
        "diagnostic_receipt_byte_identical": True
    },
    "blocker_closure": {
        "C88-V11-B01": "LOCAL_PASS_IN_FAILED_ATTEMPT_NOT_ACCEPTED",
        "C88-V11-B02": "LOCAL_PASS_IN_FAILED_ATTEMPT_NOT_ACCEPTED",
        "C88-V11-B03": "LOCAL_PASS_IN_FAILED_ATTEMPT_NOT_ACCEPTED",
        "C88-V11-B04": "LOCAL_PASS_IN_FAILED_ATTEMPT_NOT_ACCEPTED",
        "C88-V11-B05": "OPEN_FAILED"
    },
    "retained_states": {
        "RPV-009": "OPEN_BLOCKING_OPERATIONAL",
        "SYSTEM-SAFETY": "REJECT",
        "metrology": "BLOCKED",
        "phase1": "IN_PROGRESS",
        "vishnu": "REJECTED",
        "freeze": "REJECTED",
        "mahesh": "DIGITAL_ONLY",
        "external_authority": "NOT_DEPLOYED_NOT_VERIFIED",
        "positive_path": "TEST_DOUBLE_ONLY"
    },
    "counts": {
        "operational_executions": 0,
        "external_authority_calls": 0,
        "deployments": 0,
        "provisioning": 0,
        "credential_accesses": 0,
        "permission_changes": 0,
        "external_messages": 0,
        "paid_api_calls": 0,
        "physical_actions": 0,
        "gate_promotions": 0
    },
    "retained_failures": 3,
    "decision": "FAILED_PRESERVED_NO_CANDIDATE",
    "recommended_next_task": "new-ID v12 recovery limited to typed capability-probe failure handling",
    "artifact_count": len(rows),
    "artifacts": rows,
    "payload_root_sha256": sha256(canonical(rows)),
    "manifest_self_binding": {
        "included_in_artifacts": False,
        "reason": "Non-circular manifest hashes all finalized payloads; two later byte-identical receipts bind the manifest."
    },
    "payloads_finalized_before_manifest": True,
    "payloads_modified_after_manifest": False
}

fd = os.open(ROOT / "manifest.json", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o444)
try:
    raw = json.dumps(manifest, indent=2, sort_keys=True, ensure_ascii=False).encode() + b"\n"
    os.write(fd, raw)
    os.fsync(fd)
finally:
    os.close(fd)
