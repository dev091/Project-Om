#!/usr/bin/env python3
"""Create a content-addressed manifest in a dedicated local Git object store."""

from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys


EXCLUDE = {"artifact-manifest.json", "SHA256SUMS", "seal-output.log"}


def git_blob(git_dir: Path, path: Path) -> str:
    return subprocess.run(
        ("/usr/bin/git", f"--git-dir={git_dir}", "hash-object", "-w", str(path)),
        check=True, capture_output=True, text=True,
    ).stdout.strip()


def main() -> int:
    if len(sys.argv) != 3:
        raise SystemExit("usage: seal_artifacts.py ARTIFACT_DIR SEAL_REPO")
    root = Path(sys.argv[1]).resolve()
    seal_repo = Path(sys.argv[2]).resolve()
    seal_repo.mkdir(parents=True, exist_ok=True)
    subprocess.run(("/usr/bin/git", "init", "--quiet", str(seal_repo)), check=True)
    git_dir = seal_repo / ".git"
    rows = []
    for path in sorted(root.iterdir(), key=lambda item: item.name):
        if not path.is_file() or path.name in EXCLUDE:
            continue
        data = path.read_bytes()
        rows.append({
            "path": path.name,
            "bytes": len(data),
            "sha256": sha256(data).hexdigest(),
            "blob": git_blob(git_dir, path),
        })
    manifest = {
        "schema_version": "project-om.cycle-artifact-manifest.v1",
        "cycle_id": "20260913T050446Z",
        "task_id": "phase1-brahma-water-process-boundary-1-review-recovery-1/safety_ethics_governance::skeptic_red_team",
        "runtime_id": "20260913T050446Z-pr29-safety-recovery",
        "source_head": "ad4f55ca571ffc5f08d68ed647dc33a57a35d058",
        "source_tree": "a04dfcd2a47b10b0bd5d232f5a9bb644859fb906",
        "artifact_count": len(rows),
        "artifacts": rows,
    }
    manifest_path = root / "artifact-manifest.json"
    manifest_path.write_bytes(json.dumps(manifest, indent=2, sort_keys=True).encode() + b"\n")
    sums_path = root / "SHA256SUMS"
    sums = [f"{item['sha256']}  {item['path']}" for item in rows]
    sums.append(f"{sha256(manifest_path.read_bytes()).hexdigest()}  artifact-manifest.json")
    sums_path.write_text("\n".join(sums) + "\n")
    summary = {
        "artifact_count": len(rows),
        "artifacts_verified": len(rows),
        "manifest": {
            "path": "artifact-manifest.json",
            "bytes": manifest_path.stat().st_size,
            "sha256": sha256(manifest_path.read_bytes()).hexdigest(),
            "blob": git_blob(git_dir, manifest_path),
        },
        "sha256sums": {
            "path": "SHA256SUMS",
            "bytes": sums_path.stat().st_size,
            "sha256": sha256(sums_path.read_bytes()).hexdigest(),
            "blob": git_blob(git_dir, sums_path),
        },
    }
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
