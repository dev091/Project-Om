"""Central exact-workflow authority fixtures shared by repository trust tests."""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from typing import Any
import subprocess


FIXTURE_WORKFLOW_PATH = ".github/workflows/exact-repository-authority-fixture.yml"
FIXTURE_WORKFLOW_BYTES = (
    b"name: Exact repository authority fixture\n"
    b"on: workflow_dispatch\n"
    b"permissions:\n"
    b"  contents: read\n"
)


def write_exact_execution_workflow(root: Path) -> str:
    """Create a deterministic committed workflow body before fixture source commit."""
    target = root / FIXTURE_WORKFLOW_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(FIXTURE_WORKFLOW_BYTES)
    return FIXTURE_WORKFLOW_PATH


def committed_file_identity(root: Path, path: str, revision: str = "HEAD") -> dict[str, Any]:
    """Return an exact path/blob/bytes identity from one committed revision."""
    data = subprocess.check_output(["git", "show", f"{revision}:{path}"], cwd=root)
    blob = subprocess.check_output(
        ["git", "rev-parse", f"{revision}:{path}"], cwd=root, text=True
    ).strip()
    if (root / path).read_bytes() != data:
        raise ValueError("fixture worktree bytes differ from committed bytes")
    return {
        "path": path,
        "git_blob_sha": blob,
        "sha256": sha256(data).hexdigest(),
        "size_bytes": len(data),
    }


def complete_authority_manifest(
    root: Path,
    *,
    authority_id: str,
    files: list[dict[str, Any]],
    policy_path: str,
    policy_sha256: str,
    candidate_specs: dict[str, Any],
    required_artifacts: list[str],
) -> dict[str, Any]:
    """Build the one valid fixture schema with a repository-derived workflow identity."""
    workflow = committed_file_identity(root, FIXTURE_WORKFLOW_PATH)
    identities = {item["path"]: dict(item) for item in files}
    identities[workflow["path"]] = workflow
    return {
        "schema_version": "1.0",
        "authority_id": authority_id,
        "files": [identities[path] for path in sorted(identities)],
        "policy_path": policy_path,
        "policy_sha256": policy_sha256,
        "candidate_specs": candidate_specs,
        "required_artifacts": required_artifacts,
        "execution_workflow": workflow,
        "public_fixture_development_only": True,
    }
