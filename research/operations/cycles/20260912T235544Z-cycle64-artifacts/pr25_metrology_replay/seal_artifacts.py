"""Seal the bounded Cycle64 PR25 Metrology artifact set."""

from hashlib import sha256
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
fixed = [
    "DECISION.md", "comparison.json", "github-provenance.json",
    "matrix-replays.json", "replay_harness.py", "result.json",
    "seal_artifacts.py", "summarize_replays.py", "terminal.txt",
]
per_run = [
    "affected.txt", "focused.txt", "full.txt", "full-retry.txt",
    "harness-terminal.txt", "harness/harness-result.json", "startup.txt",
    "water-command.txt", "water-tests.txt", "water.json",
]
paths = [ROOT / item for item in fixed]
for number in (1, 2):
    run = ROOT / f"run{number}"
    paths.extend(run / item for item in per_run)
    paths.extend(sorted((run / "harness/control-state/accepted").glob("*")))
    paths.extend(sorted((run / "harness/race-state/accepted").glob("*")))
    paths.extend(sorted((run / "harness/revoked-state/revoked").glob("*")))

for path in paths:
    if not path.is_file():
        raise SystemExit(f"missing artifact: {path.relative_to(ROOT)}")


def file_sha(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


sums = "".join(
    f"{file_sha(path)}  {path.relative_to(ROOT)}\n" for path in paths
)
(ROOT / "SHA256SUMS").write_text(sums)
manifest_paths = paths + [ROOT / "SHA256SUMS"]
manifest = {
    "schema_version": "project-om.artifact-manifest.v1",
    "runtime_id": "20260912T235544Z-pr25-metrology-replay",
    "task_id": "phase1-brahma-water-authenticated-controller-1-review/metrology_verification::reproducibility_reviewer",
    "repository": "dev091/Project-Om",
    "pull_request": 25,
    "candidate_head": "fdaa0f56a02fcbad330c4a1c5e3ac3e80382be24",
    "artifact_count": len(manifest_paths),
    "artifacts": [
        {
            "path": str(path.relative_to(ROOT)),
            "bytes": path.stat().st_size,
            "sha256": file_sha(path),
        }
        for path in manifest_paths
    ],
    "excluded": [
        "run1/_work/**", "run2/_work/**", "**/__pycache__/**",
        "artifact-manifest.json (self-referential)",
    ],
    "private_keys_included": False,
}
(ROOT / "artifact-manifest.json").write_text(
    json.dumps(manifest, indent=2, sort_keys=True) + "\n"
)
print(json.dumps({"artifact_count": len(manifest_paths), "sealed": True}))
