#!/usr/bin/env python3
"""Verify the finalized non-circular Cycle 86 Safety recovery package."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import stat
import time
from pathlib import Path, PurePosixPath


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()


def canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def snapshot(root: Path, artifacts: list[dict]) -> tuple[list[dict], bool]:
    rows: list[dict] = []
    all_pass = True
    for item in artifacts:
        rel = item["relative_path"]
        pure = PurePosixPath(rel)
        confined = not pure.is_absolute() and ".." not in pure.parts and rel == pure.as_posix()
        path = root / rel
        regular = confined and path.exists() and not path.is_symlink() and stat.S_ISREG(os.lstat(path).st_mode)
        raw = path.read_bytes() if regular else b""
        row = {
            "relative_path": rel,
            "confined_regular_nonsymlink": regular,
            "expected_bytes": item["bytes"],
            "observed_bytes": len(raw),
            "expected_sha256": item["sha256"],
            "observed_sha256": sha256(raw),
            "expected_git_blob": item["git_blob"],
            "observed_git_blob": git_blob(raw),
        }
        row["pass"] = regular and len(raw) == item["bytes"] and sha256(raw) == item["sha256"] and git_blob(raw) == item["git_blob"]
        all_pass = all_pass and row["pass"]
        rows.append(row)
    return rows, all_pass


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", default="manifest.json")
    parser.add_argument("--label", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    manifest_path = root / args.manifest
    manifest_raw = manifest_path.read_bytes()
    manifest = json.loads(manifest_raw)
    artifacts = manifest["artifacts"]
    paths = [x["relative_path"] for x in artifacts]
    unique_paths = len(paths) == len(set(paths))
    first, first_ok = snapshot(root, artifacts)
    time.sleep(0.02)
    second, second_ok = snapshot(root, artifacts)
    first_root = sha256(canonical(first))
    second_root = sha256(canonical(second))
    declared_root = sha256(canonical(artifacts))
    passed = (
        manifest["schema_version"] == "project-om.cycle86.safety-evidence-recovery-manifest.v1"
        and unique_paths and first_ok and second_ok
        and first_root == second_root
        and declared_root == manifest["payload_root_sha256"]
    )
    receipt = {
        "schema_version": "project-om.cycle86.safety-evidence-recovery-verification.v1",
        "label": args.label,
        "checked_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "manifest_bytes": len(manifest_raw),
        "manifest_sha256": sha256(manifest_raw),
        "manifest_git_blob": git_blob(manifest_raw),
        "artifacts_passed": sum(x["pass"] for x in second),
        "artifacts_total": len(second),
        "unique_paths": unique_paths,
        "first_snapshot_root_sha256": first_root,
        "second_snapshot_root_sha256": second_root,
        "snapshots_identical": first_root == second_root,
        "declared_payload_root_sha256": manifest["payload_root_sha256"],
        "observed_payload_root_sha256": declared_root,
        "payload_root_match": declared_root == manifest["payload_root_sha256"],
        "payloads_changed_during_verification": first_root != second_root,
        "pass": passed,
        "checks": second,
    }
    output = canonical(receipt) + b"\n"
    (root / args.output).write_bytes(output)
    print(json.dumps({"label": args.label, "pass": passed, "artifacts": f"{receipt['artifacts_passed']}/{receipt['artifacts_total']}", "manifest_sha256": receipt["manifest_sha256"], "payload_root_sha256": declared_root}, sort_keys=True))
    return 0 if passed else 2


if __name__ == "__main__":
    raise SystemExit(main())
