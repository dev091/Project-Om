#!/usr/bin/env python3
"""Fail-closed verifier for the Cycle 228 isolated integration carrier."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "validation/integration-carriers/cycle228-pr122-pr170-recovery.json"
SHA = re.compile(r"[0-9a-f]{40}\Z")
EXPECTED_PARENTS = [
    "75d1caba89e907d8750914535a0ac458503d2269",
    "9144128b7b255c21d91baf1c181221ead9d04f9a",
]
EXPECTED_PAYLOAD_TREE = "98f7844accf70122d79bd3a600bba4dc67074c40"
EXPECTED_CONTROL_COMMIT = "7ed090e40f0c3afd0246f72adfc92556e2c6ba39"
EXPECTED_METADATA = [
    ".github/workflows/phase1-integration-carrier-verification.yml",
    "tests/test_phase1_integration_carrier.py",
    "tools/verify_phase1_integration_carrier.py",
    "validation/integration-carriers/cycle228-pr122-pr170-recovery.json",
]
EXPECTED_GATES = {
    "phase1": "IN_PROGRESS",
    "source_authority": "NONE",
    "authenticated_source_bodies": "0/4",
    "vishnu": "NOT_GRANTED",
    "mahesh": "DIGITAL_ONLY",
    "scientific_capability_certified": False,
    "physical_execution_authorized": False,
    "merge_permitted": False,
}


class VerificationError(RuntimeError):
    pass


def require(condition: bool, code: str) -> None:
    if not condition:
        raise VerificationError(code)


def load_manifest(path: Path = MANIFEST_PATH) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"), parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def _exact_string(value: Any, expected: str, code: str) -> None:
    require(type(value) is str and value == expected, code)


def _exact_bool(value: Any, expected: bool, code: str) -> None:
    require(type(value) is bool and value is expected, code)


def validate_manifest(data: dict[str, Any]) -> None:
    require(type(data) is dict, "MANIFEST_NOT_OBJECT")
    _exact_string(data.get("schema"), "project-om-phase1-integration-carrier/v1", "SCHEMA_MISMATCH")
    _exact_string(data.get("status"), "DRAFT_REVIEW_REQUIRED", "STATUS_MISMATCH")
    _exact_string(data.get("decision"), "REJECT_PENDING_EXACT_HEAD_REVIEW", "DECISION_MISMATCH")
    _exact_string(data.get("authority"), "NON_AUTHENTICATING", "AUTHORITY_MISMATCH")
    _exact_string(data.get("evidence_reuse"), "NONE", "EVIDENCE_REUSE_NOT_NONE")
    require(data.get("ordered_parents") == EXPECTED_PARENTS, "ORDERED_PARENTS_MISMATCH")
    require(len(set(EXPECTED_PARENTS)) == 2, "PARENTS_NOT_DISTINCT")
    sources = data.get("source_heads")
    require(type(sources) is dict and set(sources) == {"pr122", "pr170"}, "SOURCE_HEAD_SET_MISMATCH")
    expected_sources = {
        "pr122": (EXPECTED_PARENTS[0], "89919990b20d6e9b3e9bd0a9bc3e201b67541f52", ["9cb4dea3985ecfee3a735082e347bd5c6c170f06"]),
        "pr170": (EXPECTED_PARENTS[1], "3400ae7036059c25cb4acac47bd807f6e82a7e5e", ["9a6265a503dcaf2e56298927355859e9e8aa6b9c"]),
    }
    all_paths: list[str] = []
    for name, (commit, tree, parents) in expected_sources.items():
        source = sources[name]
        require(type(source) is dict, "SOURCE_RECORD_NOT_OBJECT")
        _exact_string(source.get("commit"), commit, f"{name.upper()}_COMMIT_MISMATCH")
        _exact_string(source.get("tree"), tree, f"{name.upper()}_TREE_MISMATCH")
        require(source.get("parents") == parents, f"{name.upper()}_PARENTS_MISMATCH")
        paths = source.get("changed_paths")
        require(type(paths) is dict and paths, f"{name.upper()}_PATHS_INVALID")
        for path, oid in paths.items():
            require(type(path) is str and path and not path.startswith("/") and ".." not in Path(path).parts, "SOURCE_PATH_INVALID")
            require(type(oid) is str and SHA.fullmatch(oid) is not None, "SOURCE_BLOB_INVALID")
        all_paths.extend(paths)
    pr122_paths = set(sources["pr122"]["changed_paths"])
    pr170_paths = set(sources["pr170"]["changed_paths"])
    require(pr122_paths.isdisjoint(pr170_paths), "SOURCE_PATH_OVERLAP")
    overlap = data.get("overlap_resolution")
    require(type(overlap) is dict, "OVERLAP_RECORD_INVALID")
    require(overlap.get("overlapping_source_paths") == [], "OVERLAP_DECLARATION_MISMATCH")
    _exact_string(overlap.get("rule"), "PR122_PAYLOAD_THEN_EXACT_PR170_OVERLAY_NO_SOURCE_PATH_OVERLAP", "OVERLAP_RULE_MISMATCH")
    _exact_bool(overlap.get("reviewed_pr170_identities_preserved"), True, "PR170_IDENTITIES_NOT_PRESERVED")
    payload = data.get("combined_payload")
    require(type(payload) is dict, "PAYLOAD_RECORD_INVALID")
    _exact_string(payload.get("tree"), EXPECTED_PAYLOAD_TREE, "PAYLOAD_TREE_MISMATCH")
    _exact_string(payload.get("construction"), "PR122_TREE_PLUS_EXACT_PR170_CHANGED_PATH_BLOBS", "PAYLOAD_CONSTRUCTION_MISMATCH")
    require(type(payload.get("source_path_count")) is int and payload["source_path_count"] == len(all_paths) == 14, "SOURCE_PATH_COUNT_MISMATCH")
    _exact_string(payload.get("unexpected_source_path_policy"), "REJECT", "UNEXPECTED_PATH_POLICY_MISMATCH")
    require(data.get("carrier_metadata_paths") == EXPECTED_METADATA, "METADATA_PATHS_MISMATCH")
    require(set(all_paths).isdisjoint(EXPECTED_METADATA), "SOURCE_METADATA_PATH_OVERLAP")
    _exact_string(data.get("carrier_tree_rule"), "EXACT_COMBINED_PAYLOAD_TREE_PLUS_ONLY_DECLARED_CARRIER_METADATA_PATHS", "CARRIER_TREE_RULE_MISMATCH")
    _exact_string(data.get("source_head_movement"), "REJECT", "SOURCE_MOVEMENT_POLICY_MISMATCH")
    _exact_bool(data.get("historical_workflow_failures_cleared"), False, "HISTORICAL_FAILURE_PROMOTION")
    _exact_bool(data.get("fresh_exact_head_ci_required"), True, "FRESH_CI_NOT_REQUIRED")
    _exact_bool(data.get("fresh_independent_safety_review_required"), True, "SAFETY_REVIEW_NOT_REQUIRED")
    _exact_bool(data.get("fresh_independent_metrology_review_required"), True, "METROLOGY_REVIEW_NOT_REQUIRED")
    gates = data.get("gates")
    require(type(gates) is dict and set(gates) == set(EXPECTED_GATES), "GATE_PROMOTION_OR_TYPE_MISMATCH")
    for key, expected in EXPECTED_GATES.items():
        value = gates[key]
        if type(expected) is bool:
            require(type(value) is bool and value is expected, "GATE_PROMOTION_OR_TYPE_MISMATCH")
        else:
            require(type(value) is str and value == expected, "GATE_PROMOTION_OR_TYPE_MISMATCH")


def run_git(*args: str, extra_env: dict[str, str] | None = None) -> bytes:
    env = dict(os.environ)
    env["GIT_NO_REPLACE_OBJECTS"] = "1"
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    env["GIT_CONFIG_GLOBAL"] = os.devnull
    if extra_env:
        env.update(extra_env)
    return subprocess.run(
        ["git", "-c", "core.fsmonitor=false", *args], cwd=ROOT, env=env,
        check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30,
    ).stdout


def verify_control_object(control_commit: str = EXPECTED_CONTROL_COMMIT) -> None:
    """Resolve the exact control name directly; never infer it from FETCH_HEAD."""
    require(control_commit == EXPECTED_CONTROL_COMMIT, "CONTROL_COMMIT_NAME_MISMATCH")
    resolved = run_git("rev-parse", control_commit).decode("ascii", "strict").strip()
    require(resolved == EXPECTED_CONTROL_COMMIT, "CONTROL_COMMIT_OID_MISMATCH")
    kind = run_git("cat-file", "-t", control_commit).decode("ascii", "strict").strip()
    require(kind == "commit", "CONTROL_OBJECT_TYPE_MISMATCH")


def reconstruct_payload_tree(data: dict[str, Any]) -> str:
    """Rebuild the pinned payload tree without relying on a dangling remote tree object."""
    with tempfile.TemporaryDirectory(prefix="project-om-carrier-index-") as temp:
        index = str(Path(temp) / "index")
        index_env = {"GIT_INDEX_FILE": index}
        run_git("read-tree", data["source_heads"]["pr122"]["tree"], extra_env=index_env)
        for path, oid in sorted(data["source_heads"]["pr170"]["changed_paths"].items()):
            run_git("update-index", "--add", "--cacheinfo", f"100644,{oid},{path}", extra_env=index_env)
        tree = run_git("write-tree", extra_env=index_env).decode("ascii").strip()
    require(tree == EXPECTED_PAYLOAD_TREE, "RECONSTRUCTED_PAYLOAD_TREE_MISMATCH")
    return tree


def commit_identity(commit: str) -> tuple[str, list[str]]:
    raw = run_git("cat-file", "-p", commit).decode("ascii", "strict")
    tree = ""
    parents: list[str] = []
    for line in raw.splitlines():
        if line.startswith("tree "):
            tree = line[5:]
        elif line.startswith("parent "):
            parents.append(line[7:])
        elif not line:
            break
    require(SHA.fullmatch(tree) is not None, "COMMIT_TREE_INVALID")
    require(all(SHA.fullmatch(value) is not None for value in parents), "COMMIT_PARENT_INVALID")
    return tree, parents


def flat_tree(tree: str) -> dict[str, tuple[str, str, str]]:
    raw = run_git("ls-tree", "-r", "-z", tree)
    result: dict[str, tuple[str, str, str]] = {}
    for record in raw.split(b"\0"):
        if not record:
            continue
        header, path = record.split(b"\t", 1)
        mode, kind, oid = header.decode("ascii").split(" ")
        decoded = path.decode("utf-8", "strict")
        require(decoded not in result, "DUPLICATE_TREE_PATH")
        result[decoded] = (mode, kind, oid)
    return result


def verify_repository(data: dict[str, Any], candidate: str) -> dict[str, Any]:
    require(SHA.fullmatch(candidate) is not None, "CANDIDATE_SHA_INVALID")
    verify_control_object()
    candidate_tree, parents = commit_identity(candidate)
    require(parents == EXPECTED_PARENTS, "CANDIDATE_ORDERED_PARENTS_MISMATCH")
    require(candidate not in EXPECTED_PARENTS, "CARRIER_NOT_DISTINCT")
    for name, source in data["source_heads"].items():
        tree, source_parents = commit_identity(source["commit"])
        require(tree == source["tree"], f"{name.upper()}_LIVE_TREE_MISMATCH")
        require(source_parents == source["parents"], f"{name.upper()}_LIVE_PARENTS_MISMATCH")
        entries = flat_tree(tree)
        for path, oid in source["changed_paths"].items():
            require(entries.get(path) == ("100644", "blob", oid), f"{name.upper()}_SOURCE_BLOB_MISMATCH")
    payload_entries = flat_tree(reconstruct_payload_tree(data))
    candidate_entries = flat_tree(candidate_tree)
    for path in EXPECTED_METADATA:
        require(candidate_entries.get(path, (None, None, None))[:2] == ("100644", "blob"), "METADATA_IDENTITY_MISMATCH")
    stripped = {path: value for path, value in candidate_entries.items() if path not in EXPECTED_METADATA}
    require(stripped == payload_entries, "CARRIER_PAYLOAD_TREE_MISMATCH")
    for source in data["source_heads"].values():
        for path, oid in source["changed_paths"].items():
            require(candidate_entries.get(path) == ("100644", "blob", oid), "CARRIER_SOURCE_BLOB_MISMATCH")
    receipt = {
        "schema": "project-om-phase1-integration-carrier-receipt/v1",
        "result": "PASS_BOUNDED_NON_AUTHENTICATING",
        "candidate_commit": candidate,
        "candidate_tree": candidate_tree,
        "ordered_parents": parents,
        "combined_payload_tree": EXPECTED_PAYLOAD_TREE,
        "source_path_count": 14,
        "metadata_path_count": len(EXPECTED_METADATA),
        "evidence_reuse": "NONE",
        "authority": "NON_AUTHENTICATING",
        "gates": EXPECTED_GATES,
    }
    receipt["receipt_sha256"] = hashlib.sha256((json.dumps(receipt, sort_keys=True, separators=(",", ":")) + "\n").encode()).hexdigest()
    return receipt


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate", default=os.environ.get("GITHUB_SHA"))
    parser.add_argument("--output")
    args = parser.parse_args()
    data = load_manifest()
    validate_manifest(data)
    candidate = args.candidate or run_git("rev-parse", "HEAD").decode().strip()
    receipt = verify_repository(data, candidate)
    rendered = json.dumps(receipt, sort_keys=True, indent=2) + "\n"
    if args.output:
        Path(args.output).write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (VerificationError, ValueError, subprocess.SubprocessError) as exc:
        print(f"FAIL:{exc}")
        raise SystemExit(1)
