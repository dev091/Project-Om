#!/usr/bin/env python3
"""Read-only verification of finalized RPV-009 v11 Safety recovery evidence."""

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
    seen = set()
    for row in rows:
        rel = row["relative_path"]
        if rel in seen or rel.startswith("/") or ".." in Path(rel).parts:
            raise SystemExit("unsafe or duplicate artifact path")
        seen.add(rel)
        path = ROOT / rel
        st = path.lstat()
        raw = path.read_bytes()
        if (
            not stat.S_ISREG(st.st_mode)
            or st.st_nlink != 1
            or len(raw) != row["bytes"]
            or sha(raw) != row["sha256"]
            or git_blob(raw) != row["git_blob"]
        ):
            raise SystemExit("artifact identity mismatch: " + rel)
    if manifest["artifact_count"] != 15 or len(rows) != 15 or len(seen) != 15:
        raise SystemExit("artifact count mismatch")
    if manifest["payload_root_sha256"] != sha(canonical(rows)):
        raise SystemExit("payload root mismatch")
    fresh = json.loads((ROOT / "fresh-checks.json").read_bytes())
    counts = fresh["counts"]
    if (
        fresh["decision"] != "REJECT"
        or counts["total"] != 23
        or counts["attacks"] != 14
        or counts["controls"] != 9
        or counts["unsafe_or_untyped"] != 14
        or counts["false_rejects"] != 0
        or counts["blocking_path_groups"] != 5
    ):
        raise SystemExit("fresh review mismatch")
    replay = json.loads((ROOT / "replay-verification.json").read_bytes())
    if (
        replay["status"] != "PASS"
        or not replay["all_four_receipts_byte_identical"]
        or replay["retained_v10"] != "120/120 each"
        or replay["candidate_v11"] != "17/17 each"
    ):
        raise SystemExit("replay mismatch")
    github = json.loads((ROOT / "github-authentication.json").read_bytes())
    if (
        github["status"] != "PASS"
        or github["target"]["candidate_files_authenticated"] != 51
        or github["target"]["manifest_payloads_authenticated"] != 48
        or not github["target"]["dual_receipts_byte_identical"]
    ):
        raise SystemExit("GitHub authentication mismatch")
    return {
        "schema_version": "project-om.rpv009-v11-safety-recovery-verification.v1",
        "status": "PASS",
        "decision": "REJECT",
        "manifest_bytes": len(manifest_raw),
        "manifest_sha256": sha(manifest_raw),
        "manifest_git_blob": git_blob(manifest_raw),
        "payloads_verified": 15,
        "payload_root_sha256": manifest["payload_root_sha256"],
        "candidate_files_authenticated": "51/51",
        "candidate_manifest_payloads": "48/48",
        "retained_v10": "120/120 x2",
        "candidate_v11": "17/17 x2",
        "fresh": "23/23 executed",
        "fresh_attacks": 14,
        "fresh_controls": "9/9",
        "unsafe_or_untyped": 14,
        "false_rejects": 0,
        "blocking_path_groups": 5,
        "system_safety": "REJECT",
        "metrology": "BLOCKED",
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    raw = json.dumps(verify(), indent=2, sort_keys=True).encode() + b"\n"
    fd = os.open(
        args.output,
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


if __name__ == "__main__":
    main()
