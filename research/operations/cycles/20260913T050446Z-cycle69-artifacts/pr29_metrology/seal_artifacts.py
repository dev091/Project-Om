#!/usr/bin/env python3
"""Seal the local Cycle69 PR29 Metrology artifact set."""

from hashlib import sha256
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parent
EXCLUDE = {"artifact-manifest.json", "SHA256SUMS"}


def git_blob(path: Path) -> str:
    return subprocess.run(
        ["/usr/bin/git", "hash-object", str(path)],
        check=True, capture_output=True, text=True,
    ).stdout.strip()


paths = sorted(
    path for path in ROOT.rglob("*")
    if path.is_file()
    and path.name not in EXCLUDE
    and "__pycache__" not in path.parts
)
entries = []
sums = []
for path in paths:
    raw = path.read_bytes()
    relative = path.relative_to(ROOT).as_posix()
    digest = sha256(raw).hexdigest()
    entries.append({
        "path": relative,
        "blob": git_blob(path),
        "sha256": digest,
        "bytes": len(raw),
    })
    sums.append(f"{digest}  {relative}")

manifest = {
    "schema_version": "project-om.artifact-manifest.v1",
    "cycle_id": "20260913T050446Z",
    "task_id": "phase1-brahma-water-process-boundary-1-review-1/metrology_verification::reproducibility_reviewer",
    "runtime_id": "20260913T052925Z-pr29-metrology",
    "decision": "REJECT",
    "artifact_count": len(entries),
    "artifacts": entries,
}
(ROOT / "artifact-manifest.json").write_text(
    json.dumps(manifest, indent=2, sort_keys=True) + "\n"
)
(ROOT / "SHA256SUMS").write_text("\n".join(sums) + "\n")
print(json.dumps({
    "artifact_count": len(entries),
    "manifest_blob": git_blob(ROOT / "artifact-manifest.json"),
    "manifest_sha256": sha256((ROOT / "artifact-manifest.json").read_bytes()).hexdigest(),
    "manifest_bytes": (ROOT / "artifact-manifest.json").stat().st_size,
}, sort_keys=True))
