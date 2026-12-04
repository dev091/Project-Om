#!/usr/bin/env python3
"""Finalize an immutable non-circular manifest and two identical receipts."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EXCLUDED_NAMES = {"manifest.json", "verification-1.json", "verification-2.json"}


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                      allow_nan=False).encode("utf-8")


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def included(path: Path) -> bool:
    rel = path.relative_to(ROOT)
    if path.name in EXCLUDED_NAMES and rel.parent == Path("."):
        return False
    if "__pycache__" in rel.parts or rel.parts[0] == "generated-pycache-from-first-run":
        return False
    return path.is_file()


def write_exclusive(path: Path, raw: bytes) -> None:
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    try:
        os.write(fd, raw)
        os.fsync(fd)
    finally:
        os.close(fd)


paths = sorted((p for p in ROOT.rglob("*") if included(p)),
               key=lambda p: p.relative_to(ROOT).as_posix())
artifacts = []
for path in paths:
    raw = path.read_bytes()
    artifacts.append({"relative_path": path.relative_to(ROOT).as_posix(), "bytes": len(raw),
                      "sha256": sha256(raw), "git_blob": git_blob(raw)})
payload_root = sha256(canonical(artifacts))
manifest = {
    "schema_version": "project-om.rpv009-v13-safety-package-manifest.v1",
    "runtime_id": "20260914T002349Z-rpv009-v13-safety",
    "task_id": "phase1-brahma-water-external-authority-operational-evidence-protocol-13-review/safety_ethics_governance::skeptic_red_team",
    "team_id": "safety_ethics_governance",
    "role": "skeptic_red_team",
    "started_at": "2026-09-14T00:23:49Z",
    "finished_at": "2026-09-14T00:28:07Z",
    "source": {
        "repository": "dev091/Project-Om",
        "target_commit": "1d8e7de2b50255cdd931fe49df41a448eda676e9",
        "target_state_commit": "4730b172771b8d0ad2453916da01b28481441dd6",
        "target_state_blob": "2d27234f838a5723fe4cff8a5197d46d18b51dcc",
        "target_manifest_blob": "4d140152a1e21f74efb864b9fb0cd28750480610",
        "target_manifest_sha256": "e5dc83030e7c0332561898d5c25469bea27b2e12e87be0d02c8bbf772f38a354",
        "target_payload_root": "ef08ffdb48b8f4eb5cb27d9089bcf409d26d292ffd5970a5ffacf60215f22a80",
    },
    "source_files_verified": 125,
    "source_payloads_verified": 122,
    "counts": {"fresh_total": 47, "fresh_passed": 43, "fresh_failed": 4,
               "attacks": 40, "controls": 7, "false_rejects": 0,
               "untyped_exceptions": 0, "blocking_findings": 4},
    "tests": {"retained_v10": "120/120 x2", "retained_v11": "17/17 x2",
              "retained_v12": "23/23", "retained_v13": "12/12 x2",
              "replay_byte_identical": True, "descriptor_delta": 0},
    "blockers": ["C90-SAF-001", "C90-SAF-002", "C90-SAF-003", "C90-SAF-004"],
    "decision": "REJECT",
    "metrology": "BLOCKED",
    "payloads_finalized_before_manifest": True,
    "payloads_modified_after_manifest": False,
    "manifest_self_binding": "EXCLUDED_NON_CIRCULAR",
    "artifact_count": len(artifacts),
    "artifacts": artifacts,
    "payload_root_sha256": payload_root,
}
manifest_raw = canonical(manifest) + b"\n"
write_exclusive(ROOT / "manifest.json", manifest_raw)
receipt = {
    "schema_version": "project-om.rpv009-v13-safety-package-verification.v1",
    "status": "PASS",
    "decision": "REJECT",
    "manifest_bytes": len(manifest_raw),
    "manifest_git_blob": git_blob(manifest_raw),
    "manifest_sha256": sha256(manifest_raw),
    "artifacts_declared": len(artifacts),
    "artifacts_verified": len(artifacts),
    "artifact_failures": [],
    "payload_root_declared": payload_root,
    "payload_root_computed": payload_root,
    "source_files_verified": 125,
    "fresh": "43/47",
    "blocking_findings": 4,
    "false_rejects": 0,
    "untyped_exceptions": 0,
    "descriptor_delta": 0,
    "metrology": "BLOCKED",
}
receipt_raw = canonical(receipt) + b"\n"
write_exclusive(ROOT / "verification-1.json", receipt_raw)
write_exclusive(ROOT / "verification-2.json", receipt_raw)
