#!/usr/bin/env python3
"""Fail-closed verifier for the Cycle 229 isolated integration carrier."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import tempfile
import time
import unicodedata
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "validation/integration-carriers/cycle229-pr122-pr170-schema-closure.json"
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
    "validation/integration-carriers/cycle229-pr122-pr170-schema-closure.json",
]
MAX_MANIFEST_BYTES = 32 * 1024
MAX_NESTING_DEPTH = 12
MAX_OBJECTS = 64
MAX_LISTS = 32
MAX_KEYS = 256
MAX_SCALARS = 512
MAX_KEY_BYTES = 256
MAX_SCALAR_BYTES = 16 * 1024
MANIFEST_DEADLINE_NS = 250_000_000
MAX_SUITE_LOG_BYTES = 8 * 1024 * 1024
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


def _before(deadline_ns: int) -> None:
    require(time.monotonic_ns() < deadline_ns, "MANIFEST_DEADLINE_EXCEEDED")


def _valid_key(key: Any) -> bool:
    if type(key) is not str or not key or len(key.encode("utf-8")) > MAX_KEY_BYTES:
        return False
    if key != key.strip() or unicodedata.normalize("NFKC", key) != key:
        return False
    return all(ord(char) < 128 and unicodedata.category(char) not in {"Cc", "Cf"} for char in key)


def _bounded_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        require(_valid_key(key), "MANIFEST_KEY_INVALID")
        require(key not in result, "DUPLICATE_MANIFEST_KEY")
        result[key] = value
    return result


def _resource_walk(value: Any, deadline_ns: int, depth: int = 0, counts: dict[str, int] | None = None) -> None:
    _before(deadline_ns)
    require(depth <= MAX_NESTING_DEPTH, "MANIFEST_NESTING_EXCEEDED")
    if counts is None:
        counts = {"objects": 0, "lists": 0, "keys": 0, "scalars": 0}
    if type(value) is dict:
        counts["objects"] += 1
        counts["keys"] += len(value)
        require(counts["objects"] <= MAX_OBJECTS and counts["keys"] <= MAX_KEYS, "MANIFEST_CONTAINER_BUDGET_EXCEEDED")
        for key, child in value.items():
            require(_valid_key(key), "MANIFEST_KEY_INVALID")
            _resource_walk(child, deadline_ns, depth + 1, counts)
    elif type(value) is list:
        counts["lists"] += 1
        require(counts["lists"] <= MAX_LISTS, "MANIFEST_CONTAINER_BUDGET_EXCEEDED")
        for child in value:
            _resource_walk(child, deadline_ns, depth + 1, counts)
    else:
        counts["scalars"] += 1
        require(counts["scalars"] <= MAX_SCALARS, "MANIFEST_SCALAR_BUDGET_EXCEEDED")
        if type(value) is str:
            require(len(value.encode("utf-8")) <= MAX_SCALAR_BYTES, "MANIFEST_SCALAR_BYTES_EXCEEDED")
        else:
            require(value is None or type(value) in {bool, int, float}, "MANIFEST_SCALAR_TYPE_INVALID")


def load_manifest(path: Path = MANIFEST_PATH) -> dict[str, Any]:
    deadline_ns = time.monotonic_ns() + MANIFEST_DEADLINE_NS
    size = path.stat().st_size
    require(size <= MAX_MANIFEST_BYTES, "MANIFEST_BYTES_EXCEEDED")
    raw = path.read_bytes()
    _before(deadline_ns)
    require(len(raw) == size and len(raw) <= MAX_MANIFEST_BYTES, "MANIFEST_BYTES_CHANGED")
    text = raw.decode("utf-8", "strict")
    require(not text.startswith("\ufeff"), "MANIFEST_BOM_REJECTED")
    data = json.loads(
        text,
        object_pairs_hook=_bounded_pairs,
        parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)),
    )
    _resource_walk(data, deadline_ns)
    _before(deadline_ns)
    require(type(data) is dict, "MANIFEST_NOT_OBJECT")
    return data


def _exact_keys(value: Any, expected: set[str], code: str) -> None:
    require(type(value) is dict and set(value) == expected, code)


def _exact_string(value: Any, expected: str, code: str) -> None:
    require(type(value) is str and value == expected, code)


def _exact_bool(value: Any, expected: bool, code: str) -> None:
    require(type(value) is bool and value is expected, code)


def validate_manifest(data: dict[str, Any]) -> None:
    require(type(data) is dict, "MANIFEST_NOT_OBJECT")
    _exact_keys(data, {
        "schema", "status", "decision", "authority", "evidence_reuse", "ordered_parents",
        "source_heads", "overlap_resolution", "combined_payload", "carrier_metadata_paths",
        "carrier_tree_rule", "source_head_movement", "historical_workflow_failures_cleared",
        "fresh_exact_head_ci_required", "fresh_independent_safety_review_required",
        "fresh_independent_metrology_review_required", "gates",
    }, "TOP_LEVEL_KEY_SET_MISMATCH")
    _exact_string(data.get("schema"), "project-om-phase1-integration-carrier/v1", "SCHEMA_MISMATCH")
    _exact_string(data.get("status"), "DRAFT_REVIEW_REQUIRED", "STATUS_MISMATCH")
    _exact_string(data.get("decision"), "REJECT_PENDING_EXACT_HEAD_REVIEW", "DECISION_MISMATCH")
    _exact_string(data.get("authority"), "NON_AUTHENTICATING", "AUTHORITY_MISMATCH")
    _exact_string(data.get("evidence_reuse"), "NONE", "EVIDENCE_REUSE_NOT_NONE")
    require(data.get("ordered_parents") == EXPECTED_PARENTS, "ORDERED_PARENTS_MISMATCH")
    require(len(set(EXPECTED_PARENTS)) == 2, "PARENTS_NOT_DISTINCT")
    sources = data.get("source_heads")
    _exact_keys(sources, {"pr122", "pr170"}, "SOURCE_HEAD_SET_MISMATCH")
    expected_sources = {
        "pr122": (EXPECTED_PARENTS[0], "89919990b20d6e9b3e9bd0a9bc3e201b67541f52", ["9cb4dea3985ecfee3a735082e347bd5c6c170f06"]),
        "pr170": (EXPECTED_PARENTS[1], "3400ae7036059c25cb4acac47bd807f6e82a7e5e", ["9a6265a503dcaf2e56298927355859e9e8aa6b9c"]),
    }
    all_paths: list[str] = []
    for name, (commit, tree, parents) in expected_sources.items():
        source = sources[name]
        _exact_keys(source, {"commit", "tree", "parents", "changed_paths"}, "SOURCE_RECORD_KEY_SET_MISMATCH")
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
    _exact_keys(overlap, {"overlapping_source_paths", "rule", "reviewed_pr170_identities_preserved"}, "OVERLAP_RECORD_KEY_SET_MISMATCH")
    require(overlap.get("overlapping_source_paths") == [], "OVERLAP_DECLARATION_MISMATCH")
    _exact_string(overlap.get("rule"), "PR122_PAYLOAD_THEN_EXACT_PR170_OVERLAY_NO_SOURCE_PATH_OVERLAP", "OVERLAP_RULE_MISMATCH")
    _exact_bool(overlap.get("reviewed_pr170_identities_preserved"), True, "PR170_IDENTITIES_NOT_PRESERVED")
    payload = data.get("combined_payload")
    _exact_keys(payload, {"tree", "construction", "source_path_count", "unexpected_source_path_policy"}, "PAYLOAD_RECORD_KEY_SET_MISMATCH")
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
    _exact_keys(gates, set(EXPECTED_GATES), "GATE_PROMOTION_OR_TYPE_MISMATCH")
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


def _suite_evidence(paths: list[Path]) -> dict[str, Any]:
    require(len(paths) == 2, "TWO_SUITE_LOGS_REQUIRED")
    records = []
    for path in paths:
        size = path.stat().st_size
        require(0 < size <= MAX_SUITE_LOG_BYTES, "SUITE_LOG_BYTES_INVALID")
        raw = path.read_bytes()
        require(len(raw) == size, "SUITE_LOG_BYTES_CHANGED")
        text = raw.decode("utf-8", "strict")
        matches = re.findall(r"Ran ([0-9]+) tests? in [^\n]+", text)
        require(len(matches) == 1 and re.search(r"\nOK\s*\Z", text) is not None, "SUITE_LOG_NOT_SUCCESS")
        records.append({"tests": int(matches[0]), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()})
    require(records[0]["tests"] == records[1]["tests"] and records[0]["tests"] > 0, "SUITE_COUNT_MISMATCH")
    return {"status": "PASS_BEFORE_RECEIPT", "runs": records, "test_count_each": records[0]["tests"]}


def verify_repository(data: dict[str, Any], candidate: str, suite_logs: list[Path] | None = None) -> dict[str, Any]:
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
    if suite_logs is not None:
        receipt["full_suite"] = _suite_evidence(suite_logs)
    receipt["receipt_sha256"] = hashlib.sha256((json.dumps(receipt, sort_keys=True, separators=(",", ":")) + "\n").encode()).hexdigest()
    return receipt


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate", default=os.environ.get("GITHUB_SHA"))
    parser.add_argument("--output")
    parser.add_argument("--suite-log", action="append", default=[])
    parser.add_argument("--validate-only", action="store_true")
    args = parser.parse_args()
    data = load_manifest()
    validate_manifest(data)
    candidate = args.candidate or run_git("rev-parse", "HEAD").decode().strip()
    require(args.validate_only or len(args.suite_log) == 2, "POST_SUITE_EVIDENCE_REQUIRED")
    receipt = verify_repository(data, candidate, None if args.validate_only else [Path(value) for value in args.suite_log])
    if args.validate_only:
        print("PASS_BOUNDED_PREFLIGHT_NO_RECEIPT")
        return 0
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
