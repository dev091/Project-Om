#!/usr/bin/env python3
"""Fail-closed verifier for the Cycle 231 isolated integration carrier."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import subprocess
import tempfile
import time
import unicodedata
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "validation/integration-carriers/cycle231-pr122-pr170-suite-containment-recovery.json"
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
    "validation/integration-carriers/cycle231-pr122-pr170-suite-containment-recovery.json",
]
EXPECTED_SUITE_ARGV = [
    "python", "-W", "error::ResourceWarning", "-m", "unittest", "discover",
    "-s", "tests", "-p", "test_*.py", "-v",
]
EXPECTED_SUITE_SEEDS = [17, 8675309]
EXPECTED_MINIMUM_SUITE_TESTS = 888
MAX_MANIFEST_BYTES = 32 * 1024
MAX_SUITE_LOG_BYTES = 8 * 1024 * 1024
MAX_SUITE_RECORD_BYTES = 32 * 1024
MAX_STATUS_BYTES = 64 * 1024
MAX_CONTAINMENT_BYTES = 64 * 1024
MAX_NESTING_DEPTH = 12
MAX_OBJECTS = 96
MAX_LISTS = 64
MAX_KEYS = 768
MAX_SCALARS = 1536
MAX_KEY_BYTES = 256
MAX_SCALAR_BYTES = 16 * 1024
MANIFEST_DEADLINE_NS = 250_000_000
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


def _identity(info: os.stat_result) -> tuple[int, int, int, int, int, int, int]:
    return (info.st_dev, info.st_ino, info.st_mode, info.st_nlink, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


class ManifestSnapshot:
    def __init__(self, path: Path, fd: int, identity: tuple[int, int, int, int, int, int, int], data: dict[str, Any]):
        self.path = path
        self.fd = fd
        self.identity = identity
        self.data = data

    def recheck(self) -> None:
        current = os.fstat(self.fd)
        require(_identity(current) == self.identity, "MANIFEST_DESCRIPTOR_IDENTITY_CHANGED")
        named = os.lstat(self.path)
        require(_identity(named) == self.identity, "MANIFEST_PATH_IDENTITY_CHANGED")

    def close(self) -> None:
        if self.fd >= 0:
            os.close(self.fd)
            self.fd = -1

    def __enter__(self) -> "ManifestSnapshot":
        return self

    def __exit__(self, *_: object) -> None:
        self.close()


def load_manifest_snapshot(path: Path = MANIFEST_PATH) -> ManifestSnapshot:
    deadline_ns = time.monotonic_ns() + MANIFEST_DEADLINE_NS
    flags = os.O_RDONLY | os.O_CLOEXEC
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    try:
        fd = os.open(path, flags)
    except OSError as exc:
        raise VerificationError("MANIFEST_OPEN_FAILED") from exc
    try:
        before = os.fstat(fd)
        require(stat.S_ISREG(before.st_mode), "MANIFEST_NOT_REGULAR")
        require(stat.S_IMODE(before.st_mode) == 0o644, "MANIFEST_FILESYSTEM_MODE_MISMATCH")
        require(before.st_nlink == 1, "MANIFEST_LINK_COUNT_MISMATCH")
        require(0 < before.st_size <= MAX_MANIFEST_BYTES, "MANIFEST_BYTES_EXCEEDED")
        chunks: list[bytes] = []
        remaining = before.st_size
        while remaining:
            _before(deadline_ns)
            part = os.read(fd, min(remaining, 65536))
            require(bool(part), "MANIFEST_SHORT_READ")
            chunks.append(part)
            remaining -= len(part)
        require(os.read(fd, 1) == b"", "MANIFEST_GREW_DURING_READ")
        raw = b"".join(chunks)
        after = os.fstat(fd)
        require(_identity(after) == _identity(before), "MANIFEST_DESCRIPTOR_IDENTITY_CHANGED")
        named = os.lstat(path)
        require(_identity(named) == _identity(before), "MANIFEST_PATH_IDENTITY_CHANGED")
        text = raw.decode("utf-8", "strict")
        require(not text.startswith("\ufeff"), "MANIFEST_BOM_REJECTED")
        data = json.loads(text, object_pairs_hook=_bounded_pairs,
                          parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))
        _resource_walk(data, deadline_ns)
        require(type(data) is dict, "MANIFEST_NOT_OBJECT")
        snapshot = ManifestSnapshot(path, fd, _identity(before), data)
        snapshot.recheck()
        return snapshot
    except Exception:
        os.close(fd)
        raise


def load_manifest(path: Path = MANIFEST_PATH) -> dict[str, Any]:
    with load_manifest_snapshot(path) as snapshot:
        return snapshot.data


def _exact_keys(value: Any, expected: set[str], code: str) -> None:
    require(type(value) is dict and set(value) == expected, code)


def _exact_string(value: Any, expected: str, code: str) -> None:
    require(type(value) is str and value == expected, code)


def _exact_bool(value: Any, expected: bool, code: str) -> None:
    require(type(value) is bool and value is expected, code)


def _expected_diff_records() -> dict[str, list[dict[str, Any]]]:
    add = lambda path, oid: {"path": path, "status": "add", "old_mode": None, "old_oid": None,
                             "new_mode": "100644", "new_oid": oid}
    return {
        "pr122": [
            add(".github/workflows/pr107-sidecar-ci.yml", "ceed965608b47a0b7b731bbb363d57a70ef12861"),
            add("tests/test_pr107_sidecar_ci.py", "305f939724a32b9c2d96eec650e6c5faf33990ea"),
            add("tools/verify_pr107_sidecar_ci.py", "4b618d211ffbd8f68754d3e5b740890725ba9837"),
        ],
        "pr170": [
            add(".github/workflows/phase1-integration-mode-verification.yml", "166b3c870f5d0dc4a294a0f82804252c6a1ba770"),
            add("tests/test_phase1_integration_repository_verifier.py", "0dfb2c28da4c8383de03f251f445d76e40ec6f55"),
            add("tools/verify_phase1_integration_mode_contract.py", "b9b1ded3458b377633fd9a828ab636664cad8ff9"),
            add("validation/integration-manifests/main-9a6265a503dcaf2e56298927355859e9e8aa6b9c.json", "313c082e32e02303723a046d4b96dfaa5f59cc58"),
            add("validation/integration-manifests/pr105-80a97fc9df54c73e1ddf837803049f6d9bcaab04.json", "be35deb8913a6d8000a7bb885f1ff5ffdd5c2d2f"),
            add("validation/integration-manifests/pr106-3d75d48c28bdc7c41591ee0b993be0350b13d279.json", "7a95accf0bd751aea45b949af051096cc5d50c8a"),
            add("validation/integration-manifests/pr107-9cb4dea3985ecfee3a735082e347bd5c6c170f06.json", "f8ff9b97a792576e46ebde5a9bd1f3cefe0f459e"),
            add("validation/integration-manifests/pr122-75d1caba89e907d8750914535a0ac458503d2269.json", "bfc825d769ed58c6bf098e85d72d375ec04601b7"),
            add("validation/integration-manifests/pr3-d2800e79b6cea92058e587e860553d44f3442fcf.json", "fc16e9c1f2ef6f76a25165aede9e1ffa8dedecb5"),
            add("validation/phase1-integration-mode-contract.json", "c5a222a4d6f4434a1d74ddde2d396b2cde253b33"),
            add("validation/phase1-integration-mode-contract.md", "2d612354f27aa4048dd9dde083f0e655168d824e"),
        ],
    }


def validate_manifest(data: dict[str, Any]) -> None:
    _exact_keys(data, {"schema", "status", "decision", "authority", "evidence_reuse", "ordered_parents",
        "source_heads", "overlap_resolution", "combined_payload", "carrier_metadata_paths", "carrier_tree_rule",
        "source_head_movement", "historical_workflow_failures_cleared", "fresh_exact_head_ci_required",
        "fresh_independent_safety_review_required", "fresh_independent_metrology_review_required", "suite_policy", "gates"},
        "TOP_LEVEL_KEY_SET_MISMATCH")
    _exact_string(data["schema"], "project-om-phase1-integration-carrier/v2", "SCHEMA_MISMATCH")
    _exact_string(data["status"], "DRAFT_REVIEW_REQUIRED", "STATUS_MISMATCH")
    _exact_string(data["decision"], "REJECT_PENDING_EXACT_HEAD_REVIEW", "DECISION_MISMATCH")
    _exact_string(data["authority"], "NON_AUTHENTICATING", "AUTHORITY_MISMATCH")
    _exact_string(data["evidence_reuse"], "NONE", "EVIDENCE_REUSE_NOT_NONE")
    require(data["ordered_parents"] == EXPECTED_PARENTS, "ORDERED_PARENTS_MISMATCH")
    sources = data["source_heads"]
    _exact_keys(sources, {"pr122", "pr170"}, "SOURCE_HEAD_SET_MISMATCH")
    expected = {
        "pr122": (EXPECTED_PARENTS[0], "89919990b20d6e9b3e9bd0a9bc3e201b67541f52", ["9cb4dea3985ecfee3a735082e347bd5c6c170f06"]),
        "pr170": (EXPECTED_PARENTS[1], "3400ae7036059c25cb4acac47bd807f6e82a7e5e", ["9a6265a503dcaf2e56298927355859e9e8aa6b9c"]),
    }
    all_paths: list[str] = []
    for name, (commit, tree, parents) in expected.items():
        source = sources[name]
        _exact_keys(source, {"commit", "tree", "parents", "parent_diff_count", "parent_diff"}, "SOURCE_RECORD_KEY_SET_MISMATCH")
        _exact_string(source["commit"], commit, f"{name.upper()}_COMMIT_MISMATCH")
        _exact_string(source["tree"], tree, f"{name.upper()}_TREE_MISMATCH")
        require(source["parents"] == parents, f"{name.upper()}_PARENTS_MISMATCH")
        require(type(source["parent_diff_count"]) is int and source["parent_diff_count"] == len(_expected_diff_records()[name]), f"{name.upper()}_PARENT_DIFF_COUNT_MISMATCH")
        require(source["parent_diff"] == _expected_diff_records()[name], f"{name.upper()}_PARENT_DIFF_MISMATCH")
        all_paths.extend(record["path"] for record in source["parent_diff"])
    require(len(all_paths) == 14 and len(set(all_paths)) == 14, "SOURCE_PATH_COUNT_MISMATCH")
    overlap = data["overlap_resolution"]
    _exact_keys(overlap, {"overlapping_source_paths", "rule", "reviewed_pr170_identities_preserved"}, "OVERLAP_RECORD_KEY_SET_MISMATCH")
    require(overlap["overlapping_source_paths"] == [], "OVERLAP_DECLARATION_MISMATCH")
    _exact_string(overlap["rule"], "PR122_PAYLOAD_THEN_EXACT_PR170_OVERLAY_NO_SOURCE_PATH_OVERLAP", "OVERLAP_RULE_MISMATCH")
    _exact_bool(overlap["reviewed_pr170_identities_preserved"], True, "PR170_IDENTITIES_NOT_PRESERVED")
    payload = data["combined_payload"]
    _exact_keys(payload, {"tree", "construction", "source_path_count", "unexpected_source_path_policy"}, "PAYLOAD_RECORD_KEY_SET_MISMATCH")
    _exact_string(payload["tree"], EXPECTED_PAYLOAD_TREE, "PAYLOAD_TREE_MISMATCH")
    _exact_string(payload["construction"], "PR122_TREE_PLUS_EXACT_PR170_PARENT_DIFF_NEW_BLOBS", "PAYLOAD_CONSTRUCTION_MISMATCH")
    require(type(payload["source_path_count"]) is int and payload["source_path_count"] == 14, "SOURCE_PATH_COUNT_MISMATCH")
    _exact_string(payload["unexpected_source_path_policy"], "REJECT", "UNEXPECTED_PATH_POLICY_MISMATCH")
    require(data["carrier_metadata_paths"] == EXPECTED_METADATA, "METADATA_PATHS_MISMATCH")
    require(set(all_paths).isdisjoint(EXPECTED_METADATA), "SOURCE_METADATA_PATH_OVERLAP")
    _exact_string(data["carrier_tree_rule"], "EXACT_COMBINED_PAYLOAD_TREE_PLUS_ONLY_DECLARED_CARRIER_METADATA_PATHS", "CARRIER_TREE_RULE_MISMATCH")
    _exact_string(data["source_head_movement"], "REJECT", "SOURCE_MOVEMENT_POLICY_MISMATCH")
    _exact_bool(data["historical_workflow_failures_cleared"], False, "HISTORICAL_FAILURE_PROMOTION")
    _exact_bool(data["fresh_exact_head_ci_required"], True, "FRESH_CI_NOT_REQUIRED")
    _exact_bool(data["fresh_independent_safety_review_required"], True, "SAFETY_REVIEW_NOT_REQUIRED")
    _exact_bool(data["fresh_independent_metrology_review_required"], True, "METROLOGY_REVIEW_NOT_REQUIRED")
    policy = data["suite_policy"]
    _exact_keys(policy, {"argv", "seeds", "expected_count_policy", "minimum_test_count", "distinct_logs",
        "raw_logs_required", "raw_status_logs_required", "containment"}, "SUITE_POLICY_KEY_SET_MISMATCH")
    require(policy["argv"] == EXPECTED_SUITE_ARGV and policy["seeds"] == EXPECTED_SUITE_SEEDS, "SUITE_POLICY_MISMATCH")
    _exact_string(policy["expected_count_policy"], "EQUAL_COUNTS_AT_LEAST_PINNED_MINIMUM", "SUITE_COUNT_POLICY_MISMATCH")
    require(type(policy["minimum_test_count"]) is int and policy["minimum_test_count"] == EXPECTED_MINIMUM_SUITE_TESTS, "SUITE_COUNT_POLICY_MISMATCH")
    _exact_bool(policy["distinct_logs"], True, "SUITE_DISTINCT_LOGS_NOT_REQUIRED")
    _exact_bool(policy["raw_logs_required"], True, "SUITE_RAW_LOGS_NOT_REQUIRED")
    _exact_bool(policy["raw_status_logs_required"], True, "SUITE_RAW_STATUS_LOGS_NOT_REQUIRED")
    _exact_string(policy["containment"], "EXACT_DIAGNOSED_PYCACHE_PARENT_DIRECTORIES_READ_ONLY_DURING_SUITE",
                  "SUITE_CONTAINMENT_POLICY_MISMATCH")
    _exact_keys(data["gates"], set(EXPECTED_GATES), "GATE_PROMOTION_OR_TYPE_MISMATCH")
    for key, expected_value in EXPECTED_GATES.items():
        actual = data["gates"][key]
        if type(expected_value) is bool:
            require(type(actual) is bool and actual is expected_value, "GATE_PROMOTION_OR_TYPE_MISMATCH")
        else:
            require(type(actual) is str and actual == expected_value, "GATE_PROMOTION_OR_TYPE_MISMATCH")


def run_git(*args: str, extra_env: dict[str, str] | None = None) -> bytes:
    env = dict(os.environ, GIT_NO_REPLACE_OBJECTS="1", GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
    if extra_env:
        env.update(extra_env)
    return subprocess.run(["git", "-c", "core.fsmonitor=false", *args], cwd=ROOT, env=env,
                          check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30).stdout


def verify_control_object(control_commit: str = EXPECTED_CONTROL_COMMIT) -> None:
    require(control_commit == EXPECTED_CONTROL_COMMIT, "CONTROL_COMMIT_NAME_MISMATCH")
    require(run_git("rev-parse", control_commit).decode().strip() == EXPECTED_CONTROL_COMMIT, "CONTROL_COMMIT_OID_MISMATCH")
    require(run_git("cat-file", "-t", control_commit).decode().strip() == "commit", "CONTROL_OBJECT_TYPE_MISMATCH")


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
    return tree, parents


def flat_tree(treeish: str) -> dict[str, tuple[str, str, str]]:
    result: dict[str, tuple[str, str, str]] = {}
    for record in run_git("ls-tree", "-r", "-z", treeish).split(b"\0"):
        if record:
            header, raw_path = record.split(b"\t", 1)
            mode, kind, oid = header.decode("ascii").split(" ")
            path = raw_path.decode("utf-8", "strict")
            require(path not in result, "DUPLICATE_TREE_PATH")
            result[path] = (mode, kind, oid)
    return result


def derive_parent_diff(parent: str, source: str) -> list[dict[str, Any]]:
    before, after = flat_tree(parent), flat_tree(source)
    records: list[dict[str, Any]] = []
    for path in sorted(set(before) | set(after)):
        old, new = before.get(path), after.get(path)
        if old == new:
            continue
        status_name = "add" if old is None else "delete" if new is None else "modify"
        records.append({"path": path, "status": status_name,
                        "old_mode": None if old is None else old[0], "old_oid": None if old is None else old[2],
                        "new_mode": None if new is None else new[0], "new_oid": None if new is None else new[2]})
    return records


def reconstruct_payload_tree(data: dict[str, Any]) -> str:
    with tempfile.TemporaryDirectory(prefix="project-om-carrier-index-") as temp:
        env = {"GIT_INDEX_FILE": str(Path(temp) / "index")}
        run_git("read-tree", data["source_heads"]["pr122"]["tree"], extra_env=env)
        for record in data["source_heads"]["pr170"]["parent_diff"]:
            path = record["path"]
            if record["status"] == "delete":
                run_git("update-index", "--force-remove", "--", path, extra_env=env)
            else:
                run_git("update-index", "--add", "--cacheinfo", f"{record['new_mode']},{record['new_oid']},{path}", extra_env=env)
        tree = run_git("write-tree", extra_env=env).decode().strip()
    require(tree == EXPECTED_PAYLOAD_TREE, "RECONSTRUCTED_PAYLOAD_TREE_MISMATCH")
    return tree


def _parse_json_file(path: Path, max_bytes: int) -> dict[str, Any]:
    info = path.stat()
    require(stat.S_ISREG(info.st_mode) and 0 < info.st_size <= max_bytes, "SUITE_RECORD_FILE_INVALID")
    raw = path.read_bytes()
    require(len(raw) == info.st_size, "SUITE_RECORD_BYTES_CHANGED")
    data = json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=_bounded_pairs)
    require(type(data) is dict, "SUITE_RECORD_NOT_OBJECT")
    return data


def _parse_suite_log(path: Path, expected_count: int) -> dict[str, Any]:
    info = os.lstat(path)
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and 0 < info.st_size <= MAX_SUITE_LOG_BYTES, "SUITE_LOG_FILE_INVALID")
    raw = path.read_bytes()
    require(len(raw) == info.st_size, "SUITE_LOG_BYTES_CHANGED")
    text = raw.decode("utf-8", "strict")
    summaries = re.findall(r"(?m)^Ran ([0-9]+) tests? in ([0-9.]+)s$", text)
    require(len(summaries) == 1 and int(summaries[0][0]) == expected_count, "SUITE_LOG_SUMMARY_MISMATCH")
    require(re.search(r"(?m)^OK$", text) is not None and re.search(r"\nOK\n?\Z", text) is not None, "SUITE_LOG_NOT_TERMINAL_OK")
    require(len(re.findall(r"(?m)^OK$", text)) == 1, "SUITE_LOG_MULTIPLE_OK")
    forbidden = [r"(?m)^FAILED(?: |$)", r"(?m)^ERROR(?: |$)", r"(?m)^Traceback \(most recent call last\):", r"skipped=", r"(?m)\.\.\. skipped "]
    require(not any(re.search(pattern, text) for pattern in forbidden), "SUITE_LOG_CONTRADICTORY_OUTCOME")
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
            "device": info.st_dev, "inode": info.st_ino, "mode": stat.S_IMODE(info.st_mode), "nlink": info.st_nlink}


def suite_evidence(record_paths: list[Path], candidate: str, tree: str) -> dict[str, Any]:
    require(len(record_paths) == 2, "TWO_SUITE_RECORDS_REQUIRED")
    records: list[dict[str, Any]] = []
    for index, record_path in enumerate(record_paths):
        record = _parse_json_file(record_path, MAX_SUITE_RECORD_BYTES)
        _exact_keys(record, {"schema", "argv", "seed", "expected_count_policy", "test_count", "head", "tree",
            "worktree", "run_id", "run_attempt", "job_id", "started_at", "ended_at", "exit_code",
            "clean_before", "clean_after", "clean_before_removal", "log_path", "log_bytes", "log_sha256",
            "log_device", "log_inode", "log_mode", "log_nlink", "status_path", "status_bytes", "status_sha256",
            "status_device", "status_inode", "status_mode", "status_nlink", "containment_path", "containment_bytes",
            "containment_sha256", "containment_device", "containment_inode", "containment_mode", "containment_nlink"},
            "SUITE_RECORD_KEY_SET_MISMATCH")
        _exact_string(record["schema"], "project-om-full-suite-run/v1", "SUITE_RECORD_SCHEMA_MISMATCH")
        require(record["argv"] == EXPECTED_SUITE_ARGV and record["seed"] == EXPECTED_SUITE_SEEDS[index], "SUITE_COMMAND_OR_SEED_MISMATCH")
        _exact_string(record["expected_count_policy"], "EQUAL_COUNTS_AT_LEAST_PINNED_MINIMUM", "SUITE_COUNT_POLICY_MISMATCH")
        require(type(record["test_count"]) is int and record["test_count"] >= EXPECTED_MINIMUM_SUITE_TESTS, "SUITE_TEST_COUNT_INVALID")
        require(record["head"] == candidate and record["tree"] == tree, "SUITE_HEAD_TREE_MISMATCH")
        require(type(record["worktree"]) is dict and set(record["worktree"]) == {"path", "device", "inode"}, "SUITE_WORKTREE_IDENTITY_INVALID")
        require(type(record["worktree"]["path"]) is str and type(record["worktree"]["device"]) is int and type(record["worktree"]["inode"]) is int, "SUITE_WORKTREE_IDENTITY_INVALID")
        require(all(type(record[key]) is str and record[key] for key in ("run_id", "run_attempt", "job_id", "started_at", "ended_at")), "SUITE_RUN_IDENTITY_INVALID")
        require(type(record["exit_code"]) is int and record["exit_code"] == 0, "SUITE_EXIT_NONZERO")
        require(record["clean_before"] is True and record["clean_after"] is True and record["clean_before_removal"] is True, "SUITE_WORKTREE_DIRTY")
        log_path = Path(record["log_path"])
        require(log_path.name == f"full-suite-{record['seed']}.log", "SUITE_LOG_NAME_MISMATCH")
        actual_log = _parse_suite_log(log_path, record["test_count"])
        for key in ("bytes", "sha256", "device", "inode", "mode", "nlink"):
            require(record[f"log_{key}"] == actual_log[key], "SUITE_LOG_IDENTITY_MISMATCH")
        status_path = Path(record["status_path"])
        require(status_path.name == f"worktree-status-{record['seed']}.nul", "SUITE_STATUS_NAME_MISMATCH")
        status_info = status_path.lstat()
        status_raw = status_path.read_bytes()
        require(len(status_raw) <= MAX_STATUS_BYTES and status_raw == b"", "SUITE_STATUS_NOT_CLEAN")
        status_actual = {"bytes": len(status_raw), "sha256": hashlib.sha256(status_raw).hexdigest(),
            "device": status_info.st_dev, "inode": status_info.st_ino, "mode": stat.S_IMODE(status_info.st_mode),
            "nlink": status_info.st_nlink}
        for key in ("bytes", "sha256", "device", "inode", "mode", "nlink"):
            require(record[f"status_{key}"] == status_actual[key], "SUITE_STATUS_IDENTITY_MISMATCH")
        containment_path = Path(record["containment_path"])
        require(containment_path.name == f"containment-{record['seed']}.json", "CONTAINMENT_NAME_MISMATCH")
        containment_info = containment_path.lstat()
        containment_raw = containment_path.read_bytes()
        require(0 < len(containment_raw) <= MAX_CONTAINMENT_BYTES, "CONTAINMENT_BYTES_INVALID")
        containment_actual = {"bytes": len(containment_raw), "sha256": hashlib.sha256(containment_raw).hexdigest(),
            "device": containment_info.st_dev, "inode": containment_info.st_ino,
            "mode": stat.S_IMODE(containment_info.st_mode), "nlink": containment_info.st_nlink}
        for key in ("bytes", "sha256", "device", "inode", "mode", "nlink"):
            require(record[f"containment_{key}"] == containment_actual[key], "CONTAINMENT_IDENTITY_MISMATCH")
        containment = _parse_json_file(containment_path, MAX_CONTAINMENT_BYTES)
        _exact_keys(containment, {"schema", "seed", "head", "tree", "diagnosed_status_sha256",
            "diagnosed_entry_count", "roots", "entries"}, "CONTAINMENT_KEY_SET_MISMATCH")
        require(containment["schema"] == "project-om-suite-containment/v1" and
                containment["seed"] == record["seed"] and containment["head"] == candidate and
                containment["tree"] == tree, "CONTAINMENT_PROVENANCE_MISMATCH")
        require(containment["diagnosed_status_sha256"] == "fd5165b19037e0b2022ac8bab29a0d89ec356916a90496742e1e1d6aa98d09ad" and
                containment["diagnosed_entry_count"] == 48 and containment["roots"] == ["examples", "src"],
                "CONTAINMENT_DIAGNOSIS_MISMATCH")
        require(type(containment["entries"]) is list and containment["entries"], "CONTAINMENT_ENTRIES_INVALID")
        for entry in containment["entries"]:
            _exact_keys(entry, {"path", "device", "inode", "original_mode", "protected_mode"},
                        "CONTAINMENT_ENTRY_KEY_SET_MISMATCH")
            require(type(entry["path"]) is str and entry["path"].split("/", 1)[0] in {"examples", "src"} and
                    all(type(entry[key]) is int for key in ("device", "inode", "original_mode", "protected_mode")) and
                    entry["protected_mode"] == entry["original_mode"] & ~0o222,
                    "CONTAINMENT_ENTRY_INVALID")
        records.append(record)
    require(records[0]["test_count"] == records[1]["test_count"], "SUITE_COUNT_MISMATCH")
    require(records[0]["log_sha256"] != records[1]["log_sha256"], "SUITE_LOGS_NOT_DISTINCT")
    require((records[0]["log_device"], records[0]["log_inode"]) != (records[1]["log_device"], records[1]["log_inode"]), "SUITE_LOG_FILES_NOT_DISTINCT")
    require((records[0]["status_device"], records[0]["status_inode"]) != (records[1]["status_device"], records[1]["status_inode"]), "SUITE_STATUS_FILES_NOT_DISTINCT")
    require((records[0]["containment_device"], records[0]["containment_inode"]) != (records[1]["containment_device"], records[1]["containment_inode"]), "CONTAINMENT_FILES_NOT_DISTINCT")
    require(records[0]["worktree"] != records[1]["worktree"], "SUITE_WORKTREES_NOT_DISTINCT")
    return {"status": "PASS_BEFORE_RECEIPT", "expected_count_policy": "EQUAL_COUNTS_AT_LEAST_PINNED_MINIMUM",
            "test_count_each": records[0]["test_count"], "runs": records}


def verify_repository(data: dict[str, Any], candidate: str, suite_records: list[Path] | None = None,
                      manifest_snapshot: ManifestSnapshot | None = None) -> dict[str, Any]:
    require(SHA.fullmatch(candidate) is not None, "CANDIDATE_SHA_INVALID")
    verify_control_object()
    candidate_tree, parents = commit_identity(candidate)
    require(parents == EXPECTED_PARENTS, "CANDIDATE_ORDERED_PARENTS_MISMATCH")
    source_diffs: dict[str, list[dict[str, Any]]] = {}
    for name, source in data["source_heads"].items():
        tree, source_parents = commit_identity(source["commit"])
        require(tree == source["tree"] and source_parents == source["parents"], f"{name.upper()}_LIVE_IDENTITY_MISMATCH")
        derived = derive_parent_diff(source_parents[0], source["commit"])
        require(derived == source["parent_diff"], f"{name.upper()}_LIVE_PARENT_DIFF_MISMATCH")
        source_diffs[name] = derived
    payload_entries = flat_tree(reconstruct_payload_tree(data))
    candidate_entries = flat_tree(candidate_tree)
    for path in EXPECTED_METADATA:
        require(candidate_entries.get(path, (None, None, None))[:2] == ("100644", "blob"), "METADATA_IDENTITY_MISMATCH")
    require({p: v for p, v in candidate_entries.items() if p not in EXPECTED_METADATA} == payload_entries, "CARRIER_PAYLOAD_TREE_MISMATCH")
    manifest_entry = candidate_entries.get(str(MANIFEST_PATH.relative_to(ROOT)))
    require(manifest_entry is not None and manifest_entry[:2] == ("100644", "blob"), "MANIFEST_GIT_MODE_MISMATCH")
    if manifest_snapshot:
        manifest_snapshot.recheck()
    receipt: dict[str, Any] = {"schema": "project-om-phase1-integration-carrier-receipt/v2",
        "result": "PASS_BOUNDED_NON_AUTHENTICATING", "candidate_commit": candidate, "candidate_tree": candidate_tree,
        "ordered_parents": parents, "combined_payload_tree": EXPECTED_PAYLOAD_TREE, "source_parent_diffs": source_diffs,
        "source_parent_diff_counts": {name: len(records) for name, records in source_diffs.items()},
        "source_path_count": 14, "metadata_path_count": 4, "evidence_reuse": "NONE",
        "authority": "NON_AUTHENTICATING", "gates": EXPECTED_GATES}
    if suite_records is not None:
        receipt["full_suite"] = suite_evidence(suite_records, candidate, candidate_tree)
    if manifest_snapshot:
        manifest_snapshot.recheck()
        keys = ("device", "inode", "mode", "nlink", "size", "mtime_ns", "ctime_ns")
        receipt["manifest_descriptor"] = dict(zip(keys, manifest_snapshot.identity))
    receipt["receipt_sha256"] = hashlib.sha256((json.dumps(receipt, sort_keys=True, separators=(",", ":")) + "\n").encode()).hexdigest()
    return receipt


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate", default=os.environ.get("GITHUB_SHA"))
    parser.add_argument("--output")
    parser.add_argument("--suite-record", action="append", default=[])
    parser.add_argument("--validate-only", action="store_true")
    args = parser.parse_args()
    with load_manifest_snapshot() as snapshot:
        validate_manifest(snapshot.data)
        snapshot.recheck()
        candidate = args.candidate or run_git("rev-parse", "HEAD").decode().strip()
        require(args.validate_only or len(args.suite_record) == 2, "POST_SUITE_EVIDENCE_REQUIRED")
        receipt = verify_repository(snapshot.data, candidate, None if args.validate_only else [Path(v) for v in args.suite_record], snapshot)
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
    except (VerificationError, ValueError, OSError, subprocess.SubprocessError) as exc:
        print(f"FAIL:{exc}")
        raise SystemExit(1)
