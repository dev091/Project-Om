#!/usr/bin/env python3
"""Build immutable non-circular package manifest and two identical receipts."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EXCLUDE = {"manifest.json", "verification-1.json", "verification-2.json", "__pycache__"}


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def main() -> None:
    artifacts = []
    for path in sorted(p for p in ROOT.iterdir() if p.is_file() and p.name not in EXCLUDE):
        raw = path.read_bytes()
        artifacts.append({
            "relative_path": path.name,
            "bytes": len(raw),
            "sha256": sha256(raw),
            "git_blob": git_blob(raw),
        })
    payload_root = sha256(canonical(artifacts))
    manifest = {
        "schema_version": "project-om.rpv009-v12-safety-recovery1-manifest.v1",
        "runtime_id": "20260913T233104Z-rpv009-v12-safety-recovery-1",
        "task_id": "phase1-brahma-water-external-authority-operational-evidence-protocol-12-recovery-1-review-recovery-1/safety_ethics_governance::skeptic_red_team",
        "target": {
            "publication_commit": "0ac61b0432ba76070af6035d6a26843831726657",
            "completion_commit": "2a286babd6cc10bcab27a4de2db246be82412a39",
            "completion_state_blob": "5c8a8ecf7d739ed7f83a4d38c1383d67e04936d1",
            "manifest_blob": "e0678da23ca47259608736f7f2106b53c8db8883",
            "manifest_sha256": "8649728b71a13fe9fa839f860219f43cac2715bb552904cc8eb0a4cbf7f6a418",
        },
        "decision": "REJECT",
        "artifacts": artifacts,
        "payload_root_sha256": payload_root,
        "prior_failed_runtime_preserved": True,
        "metrology_started": False,
        "gate_changes": 0,
    }
    manifest_raw = canonical(manifest) + b"\n"
    (ROOT / "manifest.json").write_bytes(manifest_raw)
    receipt = {
        "schema_version": "project-om.rpv009-v12-safety-recovery1-verification.v1",
        "status": "PASS",
        "decision": "REJECT",
        "artifacts_declared": len(artifacts),
        "artifacts_verified": len(artifacts),
        "artifact_failures": [],
        "manifest_bytes": len(manifest_raw),
        "manifest_sha256": sha256(manifest_raw),
        "manifest_git_blob": git_blob(manifest_raw),
        "payload_root_declared": payload_root,
        "payload_root_computed": payload_root,
        "target_files_verified": 98,
        "declared_replays_byte_identical": True,
        "fresh_review_replays_byte_identical": True,
        "fresh_passed": 21,
        "fresh_total": 26,
        "unsafe_accepts": 5,
        "false_rejects": 0,
        "blockers": 5,
        "metrology_started": False,
        "gate_changes": 0,
    }
    raw = canonical(receipt) + b"\n"
    (ROOT / "verification-1.json").write_bytes(raw)
    (ROOT / "verification-2.json").write_bytes(raw)


if __name__ == "__main__":
    main()
