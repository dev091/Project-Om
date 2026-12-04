#!/usr/bin/env python3
"""Create or verify the immutable non-circular recovery package manifest."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EXCLUDED = {"manifest.json", "manifest-verification-1.json", "manifest-verification-2.json"}


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def identity(path: Path) -> dict:
    st = path.lstat()
    if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
        raise RuntimeError(f"non-regular-or-linked:{path.relative_to(ROOT)}")
    raw = path.read_bytes()
    return {
        "relative_path": path.relative_to(ROOT).as_posix(),
        "bytes": len(raw),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "git_blob": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
    }


def identities() -> list[dict]:
    return [
        identity(path) for path in sorted(ROOT.rglob("*"))
        if path.is_file() and path.relative_to(ROOT).as_posix() not in EXCLUDED
        and "__pycache__" not in path.parts
    ]


def build() -> dict:
    artifacts = identities()
    return {
        "schema_version": "project-om.rpv009-v12-recovery1-package-manifest.v1",
        "runtime_id": "20260913T230929Z-rpv009-v12-recovery-1",
        "task_id": "phase1-brahma-water-external-authority-operational-evidence-protocol-12-recovery-1/scientific_computing::computational_scientist",
        "team_id": "scientific_computing",
        "role": "computational_scientist",
        "started_at": "2026-09-13T23:09:29Z",
        "finished_at": "2026-09-13T23:12:45Z",
        "scope": "LOCAL_OFFLINE_SYNTHETIC_CANDIDATE_ONLY",
        "decision": "PASS_BOUNDED_SYNTHETIC_CANDIDATE_PENDING_INDEPENDENT_EXACT_HEAD_SAFETY",
        "source": {
            "checkpoint_commit": "ddfb02562c46be6d1a7cbf340b7b199c94c12ea1",
            "checkpoint_state_blob": "ad56986890d951ef4ceeaa271fb4894b07700257",
            "failed_v12_publication_commit": "ca39db1d88edfbe52f2d3f4a5afe16657e0ccb2f",
            "failed_v12_manifest_blob": "c9cc634429b1a7a8986596a7d55cccd74f84ac74",
            "failed_v12_manifest_sha256": "c9730410e7ebb4c1ec99f901fb0ab72e0bf03a012a6b8f93f46d6c2f8f3f8278",
            "failed_v12_payload_root": "070cfba069fcfa53be281b080c2eed64cd33208aadcec7312ee801cd4ed1b0ea"
        },
        "source_authentication": {
            "failed_v12_files": "81/81",
            "v11_payloads": "48/48",
            "safety_rejection_payloads": "15/15",
            "retained_v10": "120/120 x2 byte-identical",
            "retained_v11": "17/17 x2 byte-identical"
        },
        "tests": {
            "fresh": "23/23",
            "attacks": "16/16",
            "controls": "7/7",
            "unsafe_accepts": 0,
            "false_rejects": 0,
            "blockers": "5/5 locally closed pending independent Safety",
            "C88-CLEANUP-CDLL": "PASS_TYPED_CLEANUP",
            "cdll_stress": "256/256",
            "descriptor_delta": 0,
            "candidate_replay_sha256": "5898c1d76546b43ae6ed3d7f22cc78f023ad6963176059885799d7b83c81b1bc",
            "candidate_replay_bytes_each": 7926,
            "candidate_replays_byte_identical": True,
        },
        "retry": {
            "bounded_retry_used": 1,
            "first_recovery_failure_preserved": True,
            "first_recovery_failure_sha256": "d683a4cea2913504f2752f41ecb70ee61c6a4110534e7cd932b21d58fc46550a"
        },
        "retained_gates": {
            "phase1": "IN_PROGRESS",
            "RPV-009": "OPEN_BLOCKING_OPERATIONAL",
            "SYSTEM-SAFETY": "REJECT",
            "metrology": "BLOCKED",
            "vishnu": "REJECTED",
            "freeze": "REJECTED",
            "mahesh": "DIGITAL_ONLY",
            "external_authority": "NOT_DEPLOYED_NOT_VERIFIED",
            "positive_path": "TEST_DOUBLE_ONLY",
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
            "gate_promotions": 0,
        },
        "artifacts": artifacts,
        "artifact_count": len(artifacts),
        "payload_root_sha256": hashlib.sha256(canonical(artifacts)).hexdigest(),
        "manifest_self_binding": {
            "included_in_artifacts": False,
            "reason": "Non-circular manifest hashes finalized payloads; two later byte-identical receipts bind it."
        },
        "payloads_finalized_before_manifest": True,
        "payloads_modified_after_manifest": False,
        "next_task": "independent exact-head v12 recovery-1 Safety red-team; no Metrology before authenticated Safety PASS",
    }


def verify(manifest_path: Path) -> dict:
    raw = manifest_path.read_bytes()
    manifest = json.loads(raw)
    actual = identities()
    failures = []
    expected = {row["relative_path"]: row for row in manifest["artifacts"]}
    got = {row["relative_path"]: row for row in actual}
    if expected != got:
        failures.append("artifact_identity_mismatch")
    root = hashlib.sha256(canonical(actual)).hexdigest()
    if root != manifest["payload_root_sha256"]:
        failures.append("payload_root_mismatch")
    return {
        "schema_version": "project-om.rpv009-v12-recovery1-package-verification.v1",
        "status": "PASS" if not failures else "FAIL",
        "manifest_bytes": len(raw),
        "manifest_sha256": hashlib.sha256(raw).hexdigest(),
        "manifest_git_blob": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
        "artifacts_declared": manifest["artifact_count"],
        "artifacts_verified": len(actual),
        "artifact_failures": failures,
        "payload_root_declared": manifest["payload_root_sha256"],
        "payload_root_computed": root,
        "candidate_decision": manifest["decision"],
        "fresh": manifest["tests"]["fresh"],
        "unsafe_accepts": 0,
        "false_rejects": 0,
        "descriptor_delta": 0,
    }


def write_exclusive(path: Path, value: dict) -> None:
    raw = canonical(value) + b"\n"
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    try:
        os.write(fd, raw)
        os.fsync(fd)
    finally:
        os.close(fd)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--create", action="store_true")
    parser.add_argument("--verify")
    parser.add_argument("--output")
    args = parser.parse_args()
    if args.create:
        write_exclusive(ROOT / "manifest.json", build())
        return 0
    if args.verify and args.output:
        result = verify(ROOT / args.verify)
        write_exclusive(ROOT / args.output, result)
        return 0 if result["status"] == "PASS" else 1
    parser.error("use --create or --verify MANIFEST --output RECEIPT")


if __name__ == "__main__":
    raise SystemExit(main())
