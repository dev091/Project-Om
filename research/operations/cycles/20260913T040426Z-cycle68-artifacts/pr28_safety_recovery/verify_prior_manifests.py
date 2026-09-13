#!/usr/bin/env python3
"""Verify the two frozen Cycle 67 evidence manifests used by this review."""

from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys


EXPECTED = (
    (
        Path("cycle67/pr27_issuance_remediation/artifacts"),
        "9c9895a9d00587cadbe204ed71bf41bb3dcc131b",
        "88f0617d4c6bed4fe08c279a6e823f4cc19a480c",
    ),
    (
        Path("cycle67/pr27_safety_recovery"),
        "205870127fe062e1970e084a741687978b996dfb",
        "d162807fc41e0f03d93275cf3555411589b9134e",
    ),
)


def git_blob(path: Path) -> str:
    return subprocess.run(
        ("/usr/bin/git", "hash-object", path.as_posix()),
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    ).stdout.strip()


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("usage: verify_prior_manifests.py WORKSPACE OUTPUT")
    workspace = Path(sys.argv[1]).resolve()
    output = Path(sys.argv[2]).resolve()
    reports = []
    all_ok = True
    for relative_root, expected_result_blob, expected_source_head in EXPECTED:
        root = workspace / relative_root
        manifest_path = root / "artifact-manifest.json"
        manifest = json.loads(manifest_path.read_bytes())
        checks = []
        for item in manifest["artifacts"]:
            path = root / item["path"]
            # The implementation worker kept its pre-fix replay beside the
            # staging artifact directory before publishing it under one prefix.
            if not path.exists():
                path = root.parent / item["path"]
            data = path.read_bytes()
            ok = len(data) == item["bytes"] and sha256(data).hexdigest() == item["sha256"]
            checks.append({
                "path": item["path"], "ok": ok, "bytes": len(data),
                "sha256": sha256(data).hexdigest(),
            })
            all_ok = all_ok and ok
        result_blob = git_blob(root / "result.json")
        result_blob_ok = result_blob == expected_result_blob
        source_head_ok = manifest["source_head"] == expected_source_head
        count_ok = manifest["artifact_count"] == len(checks)
        all_ok = all_ok and result_blob_ok and source_head_ok and count_ok
        reports.append({
            "root": relative_root.as_posix(),
            "manifest_blob": git_blob(manifest_path),
            "manifest_sha256": sha256(manifest_path.read_bytes()).hexdigest(),
            "source_head": manifest["source_head"],
            "source_head_ok": source_head_ok,
            "artifact_count": len(checks),
            "count_ok": count_ok,
            "artifacts_verified": sum(item["ok"] for item in checks),
            "result_blob": result_blob,
            "result_blob_ok": result_blob_ok,
            "checks": checks,
        })
    result = {
        "schema_version": "project-om.cycle68-prior-manifest-verification.v1",
        "status": "PASS" if all_ok else "FAIL",
        "manifests": reports,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(json.dumps(result, indent=2, sort_keys=True).encode() + b"\n")
    print(json.dumps({
        "status": result["status"],
        "manifests": len(reports),
        "artifacts_verified": sum(r["artifacts_verified"] for r in reports),
        "artifacts_total": sum(r["artifact_count"] for r in reports),
    }, sort_keys=True))
    raise SystemExit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
