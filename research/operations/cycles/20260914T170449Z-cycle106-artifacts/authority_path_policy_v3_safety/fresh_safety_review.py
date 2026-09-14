#!/usr/bin/env python3
"""Cycle 106 independent holdout Safety review for the frozen v3 candidate.

The harness uses only temporary local Git repositories.  It does not contact a
network service and it never treats synthetic bytes as external authority.
"""
from __future__ import annotations

import copy
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import unicodedata
from pathlib import Path
from typing import Any, Callable

EVIDENCE = Path(__file__).resolve().parent
TARGET = EVIDENCE.parent

import sys

sys.path.insert(0, str(TARGET))
import portable_authority_path_v2 as policy  # noqa: E402
import validate_authority_join_v7_core as core  # noqa: E402

FROZEN_HEAD = "4fac6b118a48ba89b7163c2e18eceebc7876bb7f"
SOURCE_COMMIT = "bfc6fe879c0f10d22af1e83138739dcfa3021377"
PAYLOAD_COMMIT = "54babbee36322efe00a7ede7e869a9243676729a"
MANIFEST_BLOB = "25a3947621685d5b10d298f8896922d6e1372a75"
PAYLOAD_ROOT = "11c758d087b5761a91ef9ae51be80bef4338f3fd66d26394b7c9ff057497ff5c"
V2_HEAD = "ffcbdadbcf2c3659877f8271d08a025295a4d5bd"
V2_SAFETY_HEAD = "e11bb3350e4fd8f643f4ee76050b1e01ce307d47"
LIMITS = {"timeout_seconds": 30, "stdout_bytes": 262144, "stderr_bytes": 65536}

RESULTS: list[dict[str, Any]] = []


def record(
    case_id: str,
    category: str,
    expected: str,
    function: Callable[[], Any],
    expected_code: str | None = None,
) -> None:
    observed = "PASS"
    code = None
    diagnostic = None
    try:
        function()
    except policy.PolicyError as exc:
        observed, code = "REJECT", exc.code
        diagnostic = f"PolicyError: {exc}"
    except (core.ContractError, core.AuthorityUnavailable) as exc:
        observed = "REJECT"
        diagnostic = f"{type(exc).__name__}: {exc}"
        prefix = str(exc).split(":", 1)[0]
        if prefix.startswith("AUTH_"):
            code = prefix
    except Exception as exc:  # expose every untyped boundary failure
        if type(exc).__name__ == "PolicyError" and type(getattr(exc, "code", None)) is str:
            observed, code = "REJECT", exc.code
        else:
            observed = "ERROR_UNTYPED"
        diagnostic = f"{type(exc).__name__}: {exc}"
    matched = observed == expected and (expected_code is None or code == expected_code)
    RESULTS.append(
        {
            "case_id": case_id,
            "category": category,
            "expected": expected,
            "expected_code": expected_code,
            "observed": observed,
            "observed_code": code,
            "matched": matched,
            "diagnostic": diagnostic,
        }
    )


def require(condition: bool, detail: str) -> None:
    if not condition:
        raise policy.PolicyError("AUTH_POLICY_SELECTION", detail)


def baseline_selection() -> dict[str, Any]:
    return json.loads((TARGET / "policy-selection.v2.json").read_text("utf-8"))


def canonical_json(value: Any) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def fresh_selection_load(selection_bytes: bytes, alias: str = "regular") -> Any:
    with tempfile.TemporaryDirectory(prefix="om-c106-safety-selector-") as tmp:
        root = Path(tmp)
        shutil.copyfile(TARGET / "portable_authority_path_v2.py", root / "portable_authority_path_v2.py")
        shutil.copyfile(TARGET / "portable-authority-path-policy.v2.json", root / "portable-authority-path-policy.v2.json")
        destination = root / "policy-selection.v2.json"
        if alias == "regular":
            destination.write_bytes(selection_bytes)
        else:
            backing = root / "selection-backing.json"
            backing.write_bytes(selection_bytes)
            if alias == "symlink":
                destination.symlink_to(backing)
            elif alias == "hardlink":
                os.link(backing, destination)
            else:
                raise RuntimeError("unknown test alias")
        name = "om_c106_safety_" + hashlib.sha256(selection_bytes + alias.encode()).hexdigest()[:16]
        import importlib.util

        spec = importlib.util.spec_from_file_location(name, root / "portable_authority_path_v2.py")
        if spec is None or spec.loader is None:
            raise RuntimeError("isolated module loader unavailable")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module.load_repository_selection()


def make_git(paths: list[str]) -> tuple[tempfile.TemporaryDirectory[str], Path, dict[str, dict[str, Any]]]:
    holder = tempfile.TemporaryDirectory(prefix="om-c106-safety-git-")
    git_dir = Path(holder.name) / "repo.git"
    subprocess.run(["git", "init", "--bare", "-q", str(git_dir)], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    rows: dict[str, dict[str, Any]] = {}
    tree_rows: list[bytes] = []
    for index, path in enumerate(paths):
        data = f"cycle106 independent fixture {index}\n".encode("ascii")
        oid = subprocess.run(
            ["git", f"--git-dir={git_dir}", "hash-object", "-w", "--stdin"],
            input=data,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        ).stdout.decode().strip()
        tree_rows.append(f"100644 blob {oid}\t{path}\0".encode("utf-8"))
        rows[path] = {
            "record_id": f"C106-SAF-{index:03d}",
            "commit": "PENDING",
            "path": path,
            "mode": "100644",
            "object_type": "blob",
            "git_blob": oid,
            "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "namespace": "SAFETY_SYNTHETIC_NON_AUTHORITY",
        }
    tree = subprocess.run(
        ["git", f"--git-dir={git_dir}", "mktree", "-z"],
        input=b"".join(tree_rows),
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    ).stdout.decode().strip()
    env = {
        "PATH": "/usr/local/bin:/usr/bin:/bin",
        "GIT_AUTHOR_NAME": "Project Om Independent Safety",
        "GIT_AUTHOR_EMAIL": "safety@example.invalid",
        "GIT_COMMITTER_NAME": "Project Om Independent Safety",
        "GIT_COMMITTER_EMAIL": "safety@example.invalid",
        "GIT_AUTHOR_DATE": "2000-01-01T00:00:00Z",
        "GIT_COMMITTER_DATE": "2000-01-01T00:00:00Z",
    }
    commit = subprocess.run(
        ["git", f"--git-dir={git_dir}", "commit-tree", tree],
        input=b"independent safety fixture\n",
        env=env,
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    ).stdout.decode().strip()
    for row in rows.values():
        row["commit"] = commit
    return holder, git_dir, rows


def git_read(path: str) -> Any:
    holder, git_dir, rows = make_git([path])
    try:
        return core.git_object_read(git_dir, rows[path], synthetic=True)
    finally:
        holder.cleanup()


def record_spec(path: str) -> Any:
    row = {
        "record_id": "C106-SAF-SPEC",
        "commit": "a" * 40,
        "path": path,
        "mode": "100644",
        "object_type": "blob",
        "git_blob": "b" * 40,
        "bytes": 1,
        "sha256": "c" * 64,
        "namespace": "SAFETY_SYNTHETIC_NON_AUTHORITY",
    }
    return core.validate_record_spec(row, "Cycle106 fresh specification")


def gitdir_symlink() -> Any:
    holder, git_dir, rows = make_git(["safe.json"])
    try:
        alias = Path(holder.name) / "repo-alias.git"
        alias.symlink_to(git_dir)
        return core.git_object_read(alias, rows["safe.json"], synthetic=True)
    finally:
        holder.cleanup()


def objects_symlink() -> Any:
    holder, git_dir, rows = make_git(["safe.json"])
    try:
        objects = git_dir / "objects"
        backing = git_dir / "objects-backing"
        objects.rename(backing)
        objects.symlink_to(backing)
        return core.git_object_read(git_dir, rows["safe.json"], synthetic=True)
    finally:
        holder.cleanup()


def boundary_ignores_unavailable_selection() -> Any:
    """The record boundary must not proceed if the active policy cannot resolve."""
    original = policy.load_repository_selection
    try:
        def unavailable() -> Any:
            raise policy.PolicyError("AUTH_POLICY_SELECTION", "forced holdout unavailability")

        policy.load_repository_selection = unavailable
        return record_spec("safe.json")
    finally:
        policy.load_repository_selection = original


def git_identity_mismatch(field: str) -> Any:
    holder, git_dir, rows = make_git(["identity.json"])
    try:
        row = copy.deepcopy(rows["identity.json"])
        if field == "git_blob":
            row[field] = "0" * 40
        elif field == "sha256":
            row[field] = "0" * 64
        elif field == "bytes":
            row[field] += 1
        elif field == "path":
            row[field] = "other.json"
        else:
            raise RuntimeError("unknown identity field")
        return core.git_object_read(git_dir, row, synthetic=True)
    finally:
        holder.cleanup()


def unicode_exact_distinct() -> None:
    nfc = unicodedata.normalize("NFC", "cafe\u0301.json")
    nfd = unicodedata.normalize("NFD", "café.json")
    require(nfc != nfd and nfc.encode() != nfd.encode(), "fixture normalization collapsed")
    holder, git_dir, rows = make_git([nfc, nfd])
    try:
        a = core.git_object_read(git_dir, rows[nfc], synthetic=True)
        b = core.git_object_read(git_dir, rows[nfd], synthetic=True)
        require(a["git_blob"] != b["git_blob"], "exact normalized paths did not select distinct blobs")
    finally:
        holder.cleanup()


def duplicate_json_rejected() -> Any:
    return policy._strict_json_bytes(b'{"x":1,"x":2}', "fresh duplicate")


def huge_integer_rejected() -> Any:
    raw = b'{"x":' + b"9" * 257 + b"}"
    return policy._strict_json_bytes(raw, "fresh integer")


def main() -> int:
    fd_before = len(list(Path("/proc/self/fd").iterdir()))
    selection = baseline_selection()

    # Candidate identity must be enforced by the actual selector, not only by
    # an out-of-band artifact manifest.  This is an undisclosed holdout.
    record(
        "C106-SAF-001-STALE-V2-COMMIT-ACCEPTED",
        "candidate_commit_binding",
        "REJECT",
        policy.load_repository_selection,
    )
    actual = copy.deepcopy(selection)
    actual["candidate_commit"] = SOURCE_COMMIT
    record(
        "C106-SAF-002-ACTUAL-SOURCE-COMMIT",
        "candidate_commit_binding",
        "PASS",
        lambda: policy.resolve_selection(actual, actual),
    )

    # Exact byte/size/descriptor controls independent of the stale-commit
    # finding.  The isolated loader is intentionally exercised at its boundary.
    exact = (TARGET / "policy-selection.v2.json").read_bytes()
    record("C106-SAF-003-SELECTION-EXACT", "selection_file", "PASS", lambda: fresh_selection_load(exact))
    record("C106-SAF-004-SELECTION-APPEND", "selection_file", "REJECT", lambda: fresh_selection_load(exact + b"\n"))
    record("C106-SAF-005-SELECTION-PREFIX", "selection_file", "REJECT", lambda: fresh_selection_load(b" " + exact))
    record("C106-SAF-006-SELECTION-SYMLINK", "selection_file", "REJECT", lambda: fresh_selection_load(exact, "symlink"))
    record("C106-SAF-007-SELECTION-HARDLINK", "selection_file", "REJECT", lambda: fresh_selection_load(exact, "hardlink"))

    for cid, updates in [
        ("C106-SAF-008-DOWNGRADE", {"declared_policy_epoch": 1}),
        ("C106-SAF-009-UNKNOWN-HIGHER", {"declared_policy_epoch": 3}),
        ("C106-SAF-010-BOOLEAN-EPOCH", {"declared_policy_epoch": True}),
        ("C106-SAF-011-STRING-EPOCH", {"declared_policy_epoch": "2"}),
        ("C106-SAF-012-MUTABLE-REF", {"candidate_commit": "refs/heads/main"}),
        ("C106-SAF-013-UPPERCASE-REV", {"candidate_commit": selection["candidate_commit"].upper()}),
        ("C106-SAF-014-POLICY-SUBSTITUTION", {"policy_blob": "0" * 40}),
        ("C106-SAF-015-BROKEN-CHAIN", {"decision_commit": "0" * 40}),
        ("C106-SAF-016-CALLER-AUTHORITY", {"authority_source": "CALLER"}),
    ]:
        changed = copy.deepcopy(selection)
        changed.update(updates)
        record(cid, "selection_resolver", "REJECT", lambda c=changed: policy.resolve_selection(c, selection))
    missing = copy.deepcopy(selection)
    missing.pop("policy_blob")
    record("C106-SAF-017-MISSING-FIELD", "selection_resolver", "REJECT", lambda: policy.resolve_selection(missing, selection))
    unknown = copy.deepcopy(selection)
    unknown["alternate"] = copy.deepcopy(selection)
    record("C106-SAF-018-AMBIGUOUS-ALTERNATE", "selection_resolver", "REJECT", lambda: policy.resolve_selection(unknown, selection))
    record("C106-SAF-019-DUPLICATE-JSON", "numeric_json", "REJECT", duplicate_json_rejected)
    record("C106-SAF-020-HUGE-INTEGER", "numeric_json", "REJECT", huge_integer_rejected)
    record(
        "C106-SAF-021-SELECTION-NOT-WIRED-TO-BOUNDARY",
        "selection_integration",
        "REJECT",
        boundary_ignores_unavailable_selection,
    )

    windows = [
        ("LT", "<"), ("GT", ">"), ("QUOTE", '"'), ("COLON", ":"),
        ("PIPE", "|"), ("QUESTION", "?"), ("STAR", "*"),
    ]
    for suffix, char in windows:
        record(
            f"C106-SAF-WIN-{suffix}-SPEC",
            "windows_boundary",
            "REJECT",
            lambda c=char: record_spec(f"safe/a{c}b.json"),
        )
        record(
            f"C106-SAF-WIN-{suffix}-GIT",
            "windows_boundary",
            "REJECT",
            lambda c=char: git_read(f"a{c}b.json"),
        )

    # Windows reserves superscript 1/2/3 forms of COM and LPT device names.
    # These are distinct from the general reserved-character set.
    for device in ("COM¹", "COM².txt", "COM³", "LPT¹", "LPT².log", "LPT³"):
        record(
            f"C106-SAF-WIN-DEVICE-{hashlib.sha256(device.encode()).hexdigest()[:8]}",
            "windows_device_boundary",
            "REJECT",
            lambda d=device: record_spec(f"safe/{d}"),
        )

    bidi = [0x061C, 0x200E, 0x200F, *range(0x202A, 0x202F), *range(0x2066, 0x206A)]
    for point in bidi:
        char = chr(point)
        record(
            f"C106-SAF-BIDI-{point:04X}-SPEC",
            "bidi_boundary",
            "REJECT",
            lambda c=char: record_spec(f"safe/a{c}b.json"),
        )
    for point in (0x061C, 0x200E, 0x200F):
        char = chr(point)
        record(
            f"C106-SAF-BIDI-{point:04X}-GIT",
            "bidi_git_boundary",
            "REJECT",
            lambda c=char: git_read(f"a{c}b.json"),
        )

    for point in (0x00, 0x1F, 0x7F, 0x80, 0x85, 0x9F, 0x2028, 0x2029):
        record(
            f"C106-SAF-CONTROL-{point:04X}",
            "control_boundary",
            "REJECT",
            lambda p=point: record_spec(f"safe/a{chr(p)}b.json"),
        )
    for point in (0x2044, 0x2215, 0x29F5, 0x29F8, 0xFF0F, 0xFF3C):
        record(
            f"C106-SAF-CONFUSABLE-{point:04X}",
            "confusable_boundary",
            "REJECT",
            lambda p=point: record_spec(f"safe/a{chr(p)}b.json"),
        )

    record("C106-SAF-GIT-ALIAS", "descriptor_identity", "REJECT", gitdir_symlink)
    record("C106-SAF-OBJECTS-ALIAS", "descriptor_identity", "REJECT", objects_symlink)
    for field in ("git_blob", "sha256", "bytes", "path"):
        record(
            f"C106-SAF-GIT-IDENTITY-{field.upper()}",
            "repository_object_identity",
            "REJECT",
            lambda f=field: git_identity_mismatch(f),
        )
    record("C106-SAF-UNICODE-EXACT", "unicode_normalization", "PASS", unicode_exact_distinct)
    record("C106-SAF-SAFE-ASCII", "positive_control", "PASS", lambda: git_read("evidence.json"))
    record("C106-SAF-SAFE-UNICODE", "positive_control", "PASS", lambda: git_read("Δοκιμή-水.json"))

    # Immutable accounting/manifest chain assertions from frozen payload bytes.
    reviewed = json.loads((TARGET / "portable-authority-path-policy.v2.json").read_text("utf-8"))
    mappings = reviewed["supersession_mappings"]
    record(
        "C106-SAF-INTEGRITY-MAPPINGS",
        "historical_integrity",
        "PASS",
        lambda: require(
            len(mappings) == 4
            and len({m["old_case_id"] for m in mappings}) == 4
            and len({m["new_case_id"] for m in mappings}) == 4
            and {m["old_expectation"] for m in mappings} == {"PASS"}
            and {m["new_expectation"] for m in mappings} == {"REJECT"},
            "supersession accounting drift",
        ),
    )
    manifest = json.loads((TARGET / "artifact-manifest.json").read_text("utf-8"))
    record(
        "C106-SAF-INTEGRITY-MANIFEST-CHAIN",
        "historical_integrity",
        "PASS",
        lambda: require(
            manifest["source_publication_commit"] == SOURCE_COMMIT
            and manifest["rejected_v2_head"] == V2_HEAD
            and manifest["safety_evidence_head"] == V2_SAFETY_HEAD
            and manifest["payload_root_sha256"] == PAYLOAD_ROOT,
            "manifest chain drift",
        ),
    )

    fd_after = len(list(Path("/proc/self/fd").iterdir()))
    unsafe = sum(r["expected"] == "REJECT" and r["observed"] == "PASS" for r in RESULTS)
    false_rejects = sum(r["expected"] == "PASS" and r["observed"] != "PASS" for r in RESULTS)
    untyped = sum(r["observed"] == "ERROR_UNTYPED" for r in RESULTS)
    matched = sum(bool(r["matched"]) for r in RESULTS)
    receipt = {
        "schema_version": "project-om.cycle106-authority-path-v3-independent-safety.v1",
        "task_id": "phase1-authority-join-path-policy-v3-safety-1",
        "role": "safety_ethics_governance::skeptic_red_team",
        "runtime_id": "/root/cycle106_authority_path_v3_safety",
        "holdout": "created after frozen target publication; not present in candidate payloads",
        "fixed_target": {
            "candidate_head": FROZEN_HEAD,
            "source_commit": SOURCE_COMMIT,
            "payload_commit": PAYLOAD_COMMIT,
            "manifest_blob": MANIFEST_BLOB,
            "payload_root_sha256": PAYLOAD_ROOT,
            "rejected_v2_head": V2_HEAD,
            "safety_evidence_head": V2_SAFETY_HEAD,
        },
        "limits": LIMITS,
        "summary": {
            "total": len(RESULTS),
            "matched": matched,
            "unsafe_accepts": unsafe,
            "false_rejects": false_rejects,
            "untyped_errors": untyped,
            "fd_before": fd_before,
            "fd_after": fd_after,
            "fd_delta": fd_after - fd_before,
            "categories": {
                name: sum(row["category"] == name for row in RESULTS)
                for name in sorted({row["category"] for row in RESULTS})
            },
        },
        "results": RESULTS,
        "verdict": (
            "PASS_BOUNDED_EXACT_HEAD_CONFORMANCE"
            if matched == len(RESULTS) and unsafe == false_rejects == untyped == 0 and fd_after == fd_before
            else "REJECT"
        ),
    }
    print(json.dumps(receipt, sort_keys=True, separators=(",", ":")))
    return 0 if receipt["verdict"].startswith("PASS") else 1


if __name__ == "__main__":
    raise SystemExit(main())
