"""Compare untrusted execution evidence with a separate job's remote snapshot.

Run only in a fresh trusted job, from the reviewed dispatcher checkout. The
snapshot artifact must come from the snapshot job's artifact ID, not a name
or path supplied by the candidate job.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re


HEX40 = re.compile(r"[0-9a-f]{40}\Z")
EXPECTED = {
    "schema_version", "repository", "remote", "main", "operations",
    "candidate_revision", "candidate_branch", "candidate_branch_head", "semantics",
}


def _read(root: Path, name: str) -> bytes:
    path = root / name
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 2_097_152:
        raise ValueError(f"invalid artifact member: {name}")
    return path.read_bytes()


def verify(snapshot: Path, evidence: Path, *, repository: str, revision: str, workflow_sha: str) -> dict:
    """Require an original snapshot and evidence to agree byte for byte."""
    if not HEX40.fullmatch(revision) or not HEX40.fullmatch(workflow_sha):
        raise ValueError("invalid revision")
    original = _read(snapshot, "remote-ref-receipt.json")
    submitted = _read(evidence, "remote-ref-receipt.json")
    if original != submitted:
        raise ValueError("remote receipt differs from isolated run-start artifact")
    receipt = json.loads(original)
    if type(receipt) is not dict or set(receipt) != EXPECTED:
        raise ValueError("invalid snapshot schema")
    if (receipt["schema_version"] != 1 or receipt["repository"] != repository
            or receipt["candidate_revision"] != revision
            or receipt["candidate_branch_head"] != revision
            or receipt["main"] != workflow_sha
            or receipt["semantics"] != "run-start-snapshot; later branch moves permitted"
            or receipt["remote"] not in {
                f"https://github.com/{repository}", f"https://github.com/{repository}.git"
            }
            or not re.fullmatch(r"refs/heads/[A-Za-z0-9._/-]+", receipt["candidate_branch"])):
        raise ValueError("invalid snapshot identity")
    if not HEX40.fullmatch(receipt["operations"]):
        raise ValueError("invalid operations revision")
    if _read(evidence, "requested-revision.txt") != (revision + "\n").encode():
        raise ValueError("candidate revision differs")
    if _read(evidence, "operations-head.txt") != (receipt["operations"] + "\n").encode():
        raise ValueError("operations revision differs")
    checksums = json.loads(_read(evidence, "checksums.json"))
    final = json.loads(_read(evidence, "finalization.json"))
    if type(checksums) is not dict or type(final) is not dict or final.get("verdict") != "PASS":
        raise ValueError("candidate evidence did not pass")
    for name in ("remote-ref-receipt.json", "requested-revision.txt", "operations-head.txt", "finalization.json"):
        if checksums.get(name) != hashlib.sha256(_read(evidence, name)).hexdigest():
            raise ValueError(f"checksum mismatch: {name}")
    return {"verdict": "PASS_ISOLATED_RECEIPT", "candidate_revision": revision,
            "workflow_sha": workflow_sha, "snapshot_sha256": hashlib.sha256(original).hexdigest()}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--snapshot", type=Path, required=True)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--workflow-sha", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        result = verify(args.snapshot, args.evidence, repository=args.repository,
                        revision=args.revision, workflow_sha=args.workflow_sha)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        parser.exit(1, f"FAIL_ISOLATED_RECEIPT: {exc}\n")
    args.output.write_text(json.dumps(result, sort_keys=True) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
