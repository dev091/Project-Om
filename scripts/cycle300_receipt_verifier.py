"""Independently authenticate the complete exact-revision evidence artifact.

The module is staged from the reviewed dispatcher checkout before the candidate
checkout. The evidence artifact is untrusted input. Passing requires the
separate run-start snapshot, an exact artifact/checksum closure, and the trusted
finalizer's repository-backed semantic reauthentication.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import sys


HEX40 = re.compile(r"[0-9a-f]{40}\Z")
HEX64 = re.compile(r"[0-9a-f]{64}\Z")
SNAPSHOT_KEYS = {
    "schema_version", "repository", "remote", "main", "operations",
    "candidate_revision", "candidate_branch", "candidate_branch_head", "semantics",
}
FINALIZATION_KEYS = {
    "schema_version", "verdict", "prior_status", "dirty", "missing",
    "evidence_graph_sha256",
}
OPERATIONAL_REQUIRED = {
    "dispatcher-authority-proof.json", "candidate-authority-proof.json",
    "requested-revision.txt", "authenticated-tree.txt", "operations-head.txt",
    "remote-ref-receipt.json", "environment.json", "pre-status.txt",
    "dirty-input.txt", "install.log", "install.json", "compile.log",
    "compile.json", "startup.log", "startup.json", "trust-focused.log",
    "trust-focused.json", "workbench-focused.log", "workbench-focused.json",
    "pna-evidence-water.log", "pna-evidence-water.json",
    "parallel-integration.log", "parallel-integration.json", "water-output.log",
    "water-output.json", "water-golden.log", "water-golden.json",
    "full-suite.log", "full-suite.json",
}
EXACT_EVIDENCE_MEMBERS = OPERATIONAL_REQUIRED | {
    ".output-budget.json", "post-status.txt", "finalization.json", "checksums.json",
}
MAX_MEMBER_BYTES = 2_097_152
MAX_ARTIFACT_BYTES = 4_194_304


def _read(root: Path, name: str) -> bytes:
    path = root / name
    if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_MEMBER_BYTES:
        raise ValueError(f"invalid artifact member: {name}")
    return path.read_bytes()


def _artifact_members(root: Path) -> set[str]:
    if root.is_symlink() or not root.is_dir():
        raise ValueError("invalid evidence root")
    members: set[str] = set()
    aggregate = 0
    for path in root.rglob("*"):
        if path.is_symlink() or not path.is_file():
            raise ValueError("invalid evidence tree")
        relative = path.relative_to(root).as_posix()
        members.add(relative)
        aggregate += path.stat().st_size
    if aggregate > MAX_ARTIFACT_BYTES:
        raise ValueError("evidence artifact exceeds byte budget")
    return members


def _trusted_finalizer_verify(evidence: Path) -> bool:
    if Path(__file__).name == "receipt_verifier.py":
        from finalize import verify as finalizer_verify
    else:
        from scripts.cycle293_finalize import verify as finalizer_verify
    return bool(finalizer_verify(evidence))


def _runtime_identity(*, repository: str, revision: str, workflow_sha: str) -> dict:
    workspace = Path(os.environ.get("GITHUB_WORKSPACE", "")).resolve(strict=True)
    runner_temp = Path(os.environ.get("RUNNER_TEMP", "")).resolve(strict=True)
    cwd = Path.cwd().resolve(strict=True)
    if cwd != workspace or not runner_temp.is_dir():
        raise ValueError("verifier cwd invalid")
    if platform.python_implementation() != "CPython" or platform.python_version() != "3.12.14":
        raise ValueError("verifier interpreter invalid")
    if os.environ.get("GITHUB_REPOSITORY") != repository or os.environ.get("GITHUB_WORKFLOW_SHA") != workflow_sha:
        raise ValueError("verifier workflow environment invalid")
    if os.environ.get("RUNNER_OS") != "Linux" or os.environ.get("RUNNER_ARCH") != "X64":
        raise ValueError("verifier runner invalid")
    if not os.environ.get("ImageOS") or not os.environ.get("ImageVersion"):
        raise ValueError("verifier image identity absent")
    git_env = {
        "PATH": "/usr/bin:/bin", "LANG": "C", "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_CONFIG_GLOBAL": "/dev/null",
    }
    head = subprocess.run(
        ["/usr/bin/git", "rev-parse", "--verify", "HEAD"], cwd=cwd, env=git_env,
        check=True, capture_output=True, text=True,
    ).stdout.strip()
    main = subprocess.run(
        ["/usr/bin/git", "rev-parse", "--verify", "refs/remotes/origin/main"],
        cwd=cwd, env=git_env, check=True, capture_output=True, text=True,
    ).stdout.strip()
    if head != revision or main != workflow_sha:
        raise ValueError("verifier repository checkout invalid")
    identities = {}
    for name in ("authority.py", "finalize.py", "receipt_verifier.py", "validator.py"):
        path = Path(__file__).parent / name
        data = path.read_bytes()
        identities[name] = {"sha256": hashlib.sha256(data).hexdigest(), "size_bytes": len(data)}
    executable = Path(sys.executable).resolve(strict=True)
    executable_bytes = executable.read_bytes()
    return {
        "cwd": str(cwd),
        "runner_temp": str(runner_temp),
        "runner": {
            "ImageOS": os.environ["ImageOS"], "ImageVersion": os.environ["ImageVersion"],
            "RUNNER_ARCH": os.environ["RUNNER_ARCH"], "RUNNER_OS": os.environ["RUNNER_OS"],
        },
        "interpreter": {
            "path": str(executable), "sha256": hashlib.sha256(executable_bytes).hexdigest(),
            "size_bytes": len(executable_bytes), "implementation": platform.python_implementation(),
            "version": platform.python_version(),
        },
        "trusted_modules": identities,
    }


def verify(snapshot: Path, evidence: Path, *, repository: str, revision: str, workflow_sha: str) -> dict:
    """Require exact artifact closure and repository-backed semantic validity."""
    if not HEX40.fullmatch(revision) or not HEX40.fullmatch(workflow_sha):
        raise ValueError("invalid revision")
    members = _artifact_members(evidence)
    if members != EXACT_EVIDENCE_MEMBERS:
        missing = sorted(EXACT_EVIDENCE_MEMBERS - members)
        extra = sorted(members - EXACT_EVIDENCE_MEMBERS)
        raise ValueError(f"evidence member set mismatch; missing={missing}; extra={extra}")

    original = _read(snapshot, "remote-ref-receipt.json")
    submitted = _read(evidence, "remote-ref-receipt.json")
    if original != submitted:
        raise ValueError("remote receipt differs from isolated run-start artifact")
    receipt = json.loads(original)
    if type(receipt) is not dict or set(receipt) != SNAPSHOT_KEYS:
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
    if not HEX40.fullmatch(str(receipt["operations"])):
        raise ValueError("invalid operations revision")
    if _read(evidence, "requested-revision.txt") != (revision + "\n").encode():
        raise ValueError("candidate revision differs")
    if _read(evidence, "operations-head.txt") != (receipt["operations"] + "\n").encode():
        raise ValueError("operations revision differs")

    checksums = json.loads(_read(evidence, "checksums.json"))
    final = json.loads(_read(evidence, "finalization.json"))
    expected_checksum_members = EXACT_EVIDENCE_MEMBERS - {"checksums.json"}
    if type(checksums) is not dict or set(checksums) != expected_checksum_members:
        raise ValueError("checksum set mismatch")
    if type(final) is not dict or set(final) != FINALIZATION_KEYS:
        raise ValueError("finalization schema mismatch")
    if (final["schema_version"] != 2 or final["verdict"] != "PASS"
            or final["prior_status"] != "success" or final["dirty"] is not False
            or final["missing"] != [] or not HEX64.fullmatch(str(final["evidence_graph_sha256"]))):
        raise ValueError("candidate finalization did not pass strict contract")
    for name, digest in checksums.items():
        if not HEX64.fullmatch(str(digest)) or digest != hashlib.sha256(_read(evidence, name)).hexdigest():
            raise ValueError(f"checksum mismatch: {name}")
    if not _trusted_finalizer_verify(evidence):
        raise ValueError("trusted full evidence reauthentication failed")
    return {
        "verdict": "PASS_COMPLETE_EVIDENCE", "candidate_revision": revision,
        "workflow_sha": workflow_sha, "operations_revision": receipt["operations"],
        "snapshot_sha256": hashlib.sha256(original).hexdigest(),
        "evidence_graph_sha256": final["evidence_graph_sha256"],
        "artifact_members": len(members),
    }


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
        result["verifier_runtime"] = _runtime_identity(
            repository=args.repository, revision=args.revision, workflow_sha=args.workflow_sha,
        )
    except (OSError, ValueError, json.JSONDecodeError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"FAIL_COMPLETE_EVIDENCE: {exc}\n")
    args.output.write_text(json.dumps(result, sort_keys=True) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
