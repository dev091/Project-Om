#!/usr/bin/env python3
"""Seal the distinct local Cycle 69 PR29 Metrology recovery artifacts."""

from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parent
EXCLUDE = {"artifact-manifest.json", "SHA256SUMS"}


def main() -> None:
    entries = []
    for path in sorted(p for p in ROOT.rglob("*") if p.is_file()):
        relative = path.relative_to(ROOT).as_posix()
        if relative in EXCLUDE or "__pycache__" in path.parts:
            continue
        raw = path.read_bytes()
        blob = subprocess.run(
            ["/usr/bin/git", "hash-object", str(path)],
            check=True, capture_output=True, text=True,
        ).stdout.strip()
        entries.append({
            "path": relative, "blob": blob, "bytes": len(raw),
            "sha256": sha256(raw).hexdigest(),
        })
    manifest = {
        "schema_version": "project-om.artifact-manifest.v1",
        "cycle_id": "20260913T050446Z",
        "task_id": "phase1-brahma-water-process-boundary-1-review-1-recovery-1/metrology_verification::reproducibility_reviewer",
        "runtime_id": "20260913T053906Z-pr29-metrology-recovery",
        "decision": "PASS_BOUNDED",
        "artifact_count": len(entries),
        "artifacts": entries,
    }
    manifest_path = ROOT / "artifact-manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8",
    )
    sums = [f"{entry['sha256']}  {entry['path']}" for entry in entries]
    manifest_raw = manifest_path.read_bytes()
    sums.append(f"{sha256(manifest_raw).hexdigest()}  artifact-manifest.json")
    (ROOT / "SHA256SUMS").write_text("\n".join(sums) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
