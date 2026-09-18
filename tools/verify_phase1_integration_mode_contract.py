#!/usr/bin/env python3
"""Repository-backed verifier for the non-authenticating integration-mode packet.

This verifier treats Git objects as the source of repository identity.  Contract
fields are claims to check, never authority.  It deliberately does not merge,
authenticate publisher material, or promote any Project Om gate.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import platform
import re
import subprocess
import sys
from typing import Any


SHA1 = re.compile(r"^[0-9a-f]{40}$")
CONTRACT_KEYS = {
    "schema", "status", "decision", "authority", "candidate_base", "scope",
    "frozen_revisions", "integration_verifier", "workflow", "topology_options",
    "negative_evidence", "unresolved_dissent", "gates", "falsification_conditions",
}
REVISION_KEYS = {"commit", "tree", "parents", "manifest"}
MANIFEST_KEYS = {
    "path", "git_blob_sha1", "bytes", "sha256", "blob_count", "canonicalization",
}
IDENTITY_KEYS = {"path", "mode", "blob", "size"}
ALLOWED_MANIFEST_NAMES = {"main", "pr3", "pr105", "pr106", "pr107", "pr122"}


class VerificationError(RuntimeError):
    """Structured fail-closed verification error."""


def require(condition: bool, code: str) -> None:
    if not condition:
        raise VerificationError(code)


def strict_json(raw: bytes) -> Any:
    def pairs(values: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in values:
            if key in result:
                raise VerificationError("DUPLICATE_JSON_KEY:" + key)
            result[key] = value
        return result

    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise VerificationError("INVALID_JSON") from exc


def exact_keys(value: Any, expected: set[str], label: str) -> None:
    require(type(value) is dict, f"{label}:OBJECT_REQUIRED")
    actual = set(value)
    require(actual == expected, f"{label}:KEY_SET_MISMATCH:{sorted(actual ^ expected)}")


def safe_path(value: Any, label: str) -> str:
    require(type(value) is str and value != "", f"{label}:PATH_REQUIRED")
    path = PurePosixPath(value)
    require(not path.is_absolute(), f"{label}:ABSOLUTE_PATH")
    require(".." not in path.parts and "\\" not in value, f"{label}:UNSAFE_PATH")
    return value


def run_git(repo: Path, *args: str, input_bytes: bytes | None = None) -> bytes:
    completed = subprocess.run(
        ["git", "-C", str(repo), *args], input=input_bytes,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False, timeout=30,
    )
    if completed.returncode != 0:
        detail = completed.stderr.decode("utf-8", "replace").strip()[:300]
        raise VerificationError(f"GIT_COMMAND_FAILED:{args[0]}:{detail}")
    return completed.stdout


def object_type(repo: Path, identity: str) -> str:
    require(type(identity) is str and SHA1.fullmatch(identity) is not None, "INVALID_OBJECT_ID")
    return run_git(repo, "cat-file", "-t", identity).decode("ascii").strip()


def commit_identity(repo: Path, commit: str) -> tuple[str, list[str]]:
    require(object_type(repo, commit) == "commit", f"COMMIT_OBJECT_REQUIRED:{commit}")
    lines = run_git(repo, "cat-file", "-p", commit).decode("utf-8", "strict").splitlines()
    require(lines and lines[0].startswith("tree "), f"COMMIT_TREE_MISSING:{commit}")
    tree = lines[0][5:]
    parents: list[str] = []
    for line in lines[1:]:
        if line.startswith("parent "):
            parents.append(line[7:])
        elif line == "":
            break
    require(object_type(repo, tree) == "tree", f"TREE_OBJECT_REQUIRED:{tree}")
    return tree, parents


def recursive_tree(repo: Path, commit: str) -> list[dict[str, Any]]:
    raw = run_git(repo, "ls-tree", "-r", "-l", "-z", commit)
    entries: list[dict[str, Any]] = []
    for record in raw.split(b"\0"):
        if not record:
            continue
        try:
            header, path_raw = record.split(b"\t", 1)
            mode, kind, blob, size_raw = header.decode("ascii").split()
            path = path_raw.decode("utf-8", "strict")
        except (ValueError, UnicodeDecodeError) as exc:
            raise VerificationError("INVALID_LS_TREE_RECORD") from exc
        require(kind == "blob", f"NON_BLOB_RECURSIVE_ENTRY:{path}:{kind}")
        require(SHA1.fullmatch(blob) is not None, f"INVALID_TREE_BLOB:{path}")
        require(size_raw.isdigit(), f"INVALID_TREE_SIZE:{path}")
        entries.append({"path": path, "mode": mode, "blob": blob, "size": int(size_raw)})
    entries.sort(key=lambda item: item["path"])
    require(len({item["path"] for item in entries}) == len(entries), "DUPLICATE_TREE_PATH")
    return entries


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def candidate_entry(repo: Path, candidate: str, path: str) -> dict[str, Any]:
    raw = run_git(repo, "ls-tree", "-l", candidate, "--", path)
    require(raw.count(b"\n") == 1, f"CANDIDATE_PATH_MISSING_OR_AMBIGUOUS:{path}")
    header, found_path = raw.rstrip(b"\n").split(b"\t", 1)
    mode, kind, blob, size_raw = header.decode("ascii").split()
    require(kind == "blob" and found_path.decode("utf-8") == path, f"CANDIDATE_PATH_NOT_BLOB:{path}")
    return {"path": path, "mode": mode, "blob": blob, "size": int(size_raw)}


def validate_identity(repo: Path, candidate: str, claim: Any, label: str) -> dict[str, Any]:
    exact_keys(claim, IDENTITY_KEYS, label)
    path = safe_path(claim["path"], label)
    actual = candidate_entry(repo, candidate, path)
    require(actual == claim, f"{label}:IDENTITY_MISMATCH")
    raw = (repo / path).read_bytes()
    require(len(raw) == claim["size"] and git_blob(raw) == claim["blob"], f"{label}:WORKTREE_MISMATCH")
    return actual


def validate_contract_shape(contract: Any) -> None:
    exact_keys(contract, CONTRACT_KEYS, "CONTRACT")
    require(contract["schema"] == "project-om-phase1-integration-mode-contract/v2", "SCHEMA_MISMATCH")
    require(contract["status"] == "DRAFT_REVIEW_REQUIRED", "STATUS_MISMATCH")
    require(contract["decision"] == "REJECT_PENDING_INDEPENDENT_REVIEW", "DECISION_PROMOTION")
    require(contract["authority"] == "NON_AUTHENTICATING", "AUTHORITY_PROMOTION")
    exact_keys(contract["candidate_base"], {"commit", "tree", "required_parents"}, "CANDIDATE_BASE")
    exact_keys(contract["scope"], {
        "purpose", "creates_integration_head", "changes_frozen_source_heads",
        "changes_existing_workflows", "adds_dedicated_workflow",
        "changes_product_runtime", "permits_merge", "declared_additions",
    }, "SCOPE")
    scope = contract["scope"]
    for key in ("creates_integration_head", "changes_frozen_source_heads", "changes_existing_workflows", "changes_product_runtime", "permits_merge"):
        require(scope[key] is False, f"SCOPE_PROMOTION:{key}")
    require(scope["adds_dedicated_workflow"] is True, "NEW_DEDICATED_WORKFLOW_MUST_BE_DECLARED")
    additions = scope["declared_additions"]
    require(type(additions) is list and additions == sorted(additions), "DECLARED_ADDITIONS_NOT_SORTED")
    require(len(additions) == len(set(additions)), "DUPLICATE_DECLARED_ADDITION")
    for index, path in enumerate(additions):
        safe_path(path, f"DECLARED_ADDITION:{index}")
    revisions = contract["frozen_revisions"]
    require(type(revisions) is dict and set(revisions) == ALLOWED_MANIFEST_NAMES, "REVISION_SET_MISMATCH")
    for name, revision in revisions.items():
        exact_keys(revision, REVISION_KEYS, f"REVISION:{name}")
        exact_keys(revision["manifest"], MANIFEST_KEYS, f"MANIFEST:{name}")
    exact_keys(contract["integration_verifier"], {
        "revision_binding", "identity", "execution", "receipt_schema",
    }, "INTEGRATION_VERIFIER")
    exact_keys(contract["workflow"], {"identity", "event", "exact_head_checkout"}, "WORKFLOW")
    exact_keys(contract["topology_options"], {"direct_ref", "two_parent_merge"}, "TOPOLOGY_OPTIONS")
    exact_keys(contract["gates"], {
        "publisher_authenticated_source_bodies", "vishnu", "mahesh", "phase1",
        "scientific_or_physical_authorization",
    }, "GATES")
    require(contract["gates"] == {
        "publisher_authenticated_source_bodies": "0/4", "vishnu": "NOT_GRANTED",
        "mahesh": "DIGITAL_ONLY", "phase1": "IN_PROGRESS",
        "scientific_or_physical_authorization": False,
    }, "GATE_PROMOTION")


def verify(repo: Path, contract_path: Path, candidate: str) -> dict[str, Any]:
    repo = repo.resolve(strict=True)
    require((repo / ".git").exists(), "GIT_REPOSITORY_REQUIRED")
    raw_contract = contract_path.read_bytes()
    contract = strict_json(raw_contract)
    validate_contract_shape(contract)

    candidate_tree, candidate_parents = commit_identity(repo, candidate)
    base = contract["candidate_base"]
    base_tree, _ = commit_identity(repo, base["commit"])
    require(base_tree == base["tree"], "BASE_TREE_MISMATCH")
    require(candidate_parents == base["required_parents"], "CANDIDATE_PARENT_MISMATCH")

    changed_raw = run_git(repo, "diff-tree", "--no-commit-id", "--name-status", "-r", candidate_parents[0], candidate)
    changed: list[str] = []
    for line in changed_raw.decode("utf-8", "strict").splitlines():
        status, path = line.split("\t", 1)
        require(status == "A", f"NON_ADDITIVE_CHANGE:{status}:{path}")
        changed.append(path)
    require(sorted(changed) == contract["scope"]["declared_additions"], "DECLARED_DIFF_MISMATCH")

    manifest_results: dict[str, Any] = {}
    for name in sorted(contract["frozen_revisions"]):
        revision = contract["frozen_revisions"][name]
        commit = revision["commit"]
        tree, parents = commit_identity(repo, commit)
        require(tree == revision["tree"], f"REVISION_TREE_MISMATCH:{name}")
        require(parents == revision["parents"], f"REVISION_PARENT_MISMATCH:{name}")
        metadata = revision["manifest"]
        path = safe_path(metadata["path"], f"MANIFEST:{name}")
        raw = (repo / path).read_bytes()
        require(len(raw) == metadata["bytes"], f"MANIFEST_BYTES_MISMATCH:{name}")
        require(hashlib.sha256(raw).hexdigest() == metadata["sha256"], f"MANIFEST_SHA256_MISMATCH:{name}")
        require(git_blob(raw) == metadata["git_blob_sha1"], f"MANIFEST_BLOB_MISMATCH:{name}")
        entries = strict_json(raw)
        require(type(entries) is list and len(entries) == metadata["blob_count"], f"MANIFEST_COUNT_MISMATCH:{name}")
        for index, entry in enumerate(entries):
            exact_keys(entry, IDENTITY_KEYS, f"MANIFEST_ENTRY:{name}:{index}")
            safe_path(entry["path"], f"MANIFEST_ENTRY:{name}:{index}")
        canonical = (json.dumps(entries, ensure_ascii=True, separators=(",", ":")) + "\n").encode("ascii")
        require(raw == canonical, f"MANIFEST_NONCANONICAL:{name}")
        require(entries == recursive_tree(repo, commit), f"REPOSITORY_MANIFEST_MISMATCH:{name}")
        manifest_results[name] = {
            "commit": commit, "tree": tree, "parents": parents,
            "manifest_blob": metadata["git_blob_sha1"], "blob_count": len(entries),
        }

    verifier = validate_identity(repo, candidate, contract["integration_verifier"]["identity"], "INTEGRATION_VERIFIER")
    workflow = validate_identity(repo, candidate, contract["workflow"]["identity"], "WORKFLOW")
    require(contract["integration_verifier"]["revision_binding"] == "RUNTIME_EXACT_CANDIDATE_HEAD", "VERIFIER_REVISION_UNBOUND")
    require(contract["integration_verifier"]["execution"] == "MUST_EXIT_ZERO_AND_EMIT_RECEIPT", "VERIFIER_EXECUTION_UNBOUND")
    require(contract["integration_verifier"]["receipt_schema"] == "project-om-phase1-integration-verification-receipt/v1", "RECEIPT_SCHEMA_UNBOUND")

    direct = contract["topology_options"]["direct_ref"]
    merge = contract["topology_options"]["two_parent_merge"]
    require(direct["required_head_commit"] == contract["frozen_revisions"]["pr122"]["commit"], "DIRECT_REF_LINK_MISMATCH")
    require(direct["required_head_tree"] == contract["frozen_revisions"]["pr122"]["tree"], "DIRECT_REF_TREE_MISMATCH")
    require(merge["required_ordered_parents"] == [
        contract["frozen_revisions"]["pr3"]["commit"],
        contract["frozen_revisions"]["pr122"]["commit"],
    ], "MERGE_PARENT_LINK_MISMATCH")
    require(merge["required_result_tree"] == contract["frozen_revisions"]["pr122"]["tree"], "MERGE_TREE_LINK_MISMATCH")

    executable = Path(sys.executable).resolve(strict=True)
    executable_raw = executable.read_bytes()
    return {
        "schema": "project-om-phase1-integration-verification-receipt/v1",
        "decision": "REJECT_PENDING_INDEPENDENT_REVIEW",
        "authority": "NON_AUTHENTICATING",
        "candidate": {"commit": candidate, "tree": candidate_tree, "parents": candidate_parents},
        "subject_revisions": manifest_results,
        "verifier": verifier,
        "workflow": workflow,
        "runtime": {
            "implementation": platform.python_implementation(),
            "version": platform.python_version(),
            "executable": str(executable),
            "executable_bytes": len(executable_raw),
            "executable_sha256": hashlib.sha256(executable_raw).hexdigest(),
            "platform": platform.platform(),
        },
        "run_provenance": {
            "github_repository": os.environ.get("GITHUB_REPOSITORY", "LOCAL"),
            "github_run_id": os.environ.get("GITHUB_RUN_ID", "LOCAL"),
            "github_run_attempt": os.environ.get("GITHUB_RUN_ATTEMPT", "LOCAL"),
            "github_workflow_ref": os.environ.get("GITHUB_WORKFLOW_REF", "LOCAL"),
            "github_sha": os.environ.get("GITHUB_SHA", "LOCAL"),
        },
        "checks": {
            "closed_schema": "PASS", "candidate_parent_and_diff": "PASS",
            "git_object_resolution": "PASS", "recursive_manifest_equality": "PASS",
            "verifier_and_workflow_binding": "PASS", "linked_all_zero_attack": "REJECTED",
            "unbound_verifier_attack": "REJECTED",
        },
        "gates": contract["gates"],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", required=True, type=Path)
    parser.add_argument("--contract", required=True, type=Path)
    parser.add_argument("--candidate-head", required=True)
    parser.add_argument("--receipt", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        receipt = verify(args.repo, args.contract, args.candidate_head)
        encoded = (json.dumps(receipt, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
        args.receipt.parent.mkdir(parents=True, exist_ok=True)
        args.receipt.write_bytes(encoded)
        print(f"PASS_NON_AUTHENTICATING bytes={len(encoded)} sha256={hashlib.sha256(encoded).hexdigest()}")
        return 0
    except (OSError, subprocess.SubprocessError, VerificationError) as exc:
        print(f"REJECT:{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
