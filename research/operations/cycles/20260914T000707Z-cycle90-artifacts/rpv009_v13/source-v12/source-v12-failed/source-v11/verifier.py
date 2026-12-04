#!/usr/bin/env python3
"""Read-only final manifest and evidence verifier."""

import argparse
import hashlib
import json
import os
import stat
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git_blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def verify():
    manifest_raw = (ROOT / "manifest.json").read_bytes()
    manifest = json.loads(manifest_raw)
    rows = manifest["artifacts"]
    checked = []
    for row in rows:
        rel = row["relative_path"]
        if rel.startswith("/") or ".." in Path(rel).parts:
            raise SystemExit("unsafe manifest path")
        path = ROOT / rel
        st = path.lstat()
        if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
            raise SystemExit("non-regular or multiply linked artifact")
        raw = path.read_bytes()
        if len(raw) != row["bytes"] or sha(raw) != row["sha256"] or git_blob(raw) != row["git_blob"]:
            raise SystemExit("artifact mismatch: " + rel)
        checked.append(rel)
    if manifest["artifact_count"] != len(rows) or manifest["payload_root_sha256"] != sha(canonical(rows)):
        raise SystemExit("manifest root mismatch")
    replay = (ROOT / "replay.json").read_bytes()
    replay2 = (ROOT / "replay-second.json").read_bytes()
    if replay != replay2:
        raise SystemExit("replay mismatch")
    receipt = json.loads(replay)
    c = receipt["counts"]
    if receipt["decision"] != "PASS_BOUNDED_SYNTHETIC_CANDIDATE_PENDING_INDEPENDENT_EXACT_HEAD_SAFETY":
        raise SystemExit("decision mismatch")
    if (c["fresh_total"], c["fresh_passed"], c["unsafe_accepts"], c["false_rejects"]) != (17, 17, 0, 0):
        raise SystemExit("fresh counts mismatch")
    if receipt["retained_v10"]["total_each"] != 120 or receipt["retained_v10"]["passed_each"] != 120:
        raise SystemExit("retained counts mismatch")
    if receipt["retained_gates"]["SYSTEM-SAFETY"] != "REJECT" or receipt["retained_gates"]["metrology"] != "BLOCKED":
        raise SystemExit("gate mismatch")
    return {"schema_version": "project-om.rpv009-v11-manifest-verification.v1",
            "manifest_bytes": len(manifest_raw), "manifest_sha256": sha(manifest_raw),
            "payload_root_sha256": manifest["payload_root_sha256"],
            "artifacts_verified": len(checked), "replay_bytes": len(replay),
            "replay_sha256": sha(replay), "retained_v10": "120/120 x2",
            "fresh_v11": "17/17 x2", "unsafe_accepts": 0, "false_rejects": 0,
            "safety": "REJECT", "metrology": "BLOCKED_ZERO_EXECUTIONS",
            "status": "PASS"}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--output", required=True); args = ap.parse_args()
    raw = json.dumps(verify(), indent=2, sort_keys=True).encode() + b"\n"
    fd = os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_CLOEXEC", 0), 0o644)
    try:
        os.write(fd, raw); os.fsync(fd)
    finally:
        os.close(fd)


if __name__ == "__main__":
    main()

