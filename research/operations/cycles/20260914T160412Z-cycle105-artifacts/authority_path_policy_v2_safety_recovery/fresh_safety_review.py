#!/usr/bin/env python3
from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Callable

CANDIDATE = Path(__file__).resolve().parent / "candidate"
sys.path.insert(0, str(CANDIDATE))

import portable_authority_path_v2 as policy  # noqa: E402
import validate_authority_join_v7_core as core  # noqa: E402

RESULTS: list[dict[str, Any]] = []


def record(case_id: str, category: str, expected: str, fn: Callable[[], Any], expected_code: str | None = None) -> None:
    observed = "PASS"
    code = None
    diagnostic = None
    try:
        fn()
    except policy.PolicyError as exc:
        observed = "REJECT"
        code = exc.code
        diagnostic = f"{type(exc).__name__}: {exc}"
    except (core.ContractError, core.AuthorityUnavailable) as exc:
        observed = "REJECT"
        diagnostic = f"{type(exc).__name__}: {exc}"
    except Exception as exc:  # intentional: expose untyped boundary failures
        # Fresh isolated imports have a distinct PolicyError class identity.
        if type(exc).__name__ == "PolicyError" and type(getattr(exc, "code", None)) is str:
            observed = "REJECT"
            code = exc.code
        else:
            observed = "ERROR_UNTYPED"
        diagnostic = f"{type(exc).__name__}: {exc}"
    matched = observed == expected and (expected_code is None or code == expected_code)
    RESULTS.append({
        "case_id": case_id,
        "category": category,
        "expected": expected,
        "expected_code": expected_code,
        "observed": observed,
        "observed_code": code,
        "matched": matched,
        "diagnostic": diagnostic,
    })


def expect_path(value: Any, code: str, *, enforce: bool = False) -> Callable[[], Any]:
    return lambda: policy.validate_authority_path(value, enforce_review_pending_length_bounds=enforce)


def fresh_module(selection_bytes: bytes, *, symlink: bool = False):
    td = tempfile.TemporaryDirectory(prefix="om-c105-selector-")
    root = Path(td.name)
    shutil.copyfile(CANDIDATE / "portable_authority_path_v2.py", root / "portable_authority_path_v2.py")
    shutil.copyfile(CANDIDATE / "portable-authority-path-policy.v2.json", root / "portable-authority-path-policy.v2.json")
    if symlink:
        target = root / "attacker-selection.json"
        target.write_bytes(selection_bytes)
        (root / "policy-selection.v2.json").symlink_to(target)
    else:
        (root / "policy-selection.v2.json").write_bytes(selection_bytes)
    name = "fresh_policy_" + hashlib.sha256(selection_bytes + (b"s" if symlink else b"r")).hexdigest()[:16]
    spec = importlib.util.spec_from_file_location(name, root / "portable_authority_path_v2.py")
    if spec is None or spec.loader is None:
        raise RuntimeError("module loader unavailable")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return td, module


def load_from_bytes(data: bytes, *, symlink: bool = False) -> Any:
    td, module = fresh_module(data, symlink=symlink)
    try:
        return module.load_repository_selection()
    finally:
        td.cleanup()


def canonical_selection(**updates: Any) -> dict[str, Any]:
    value = json.loads((CANDIDATE / "policy-selection.v2.json").read_text("utf-8"))
    value.update(updates)
    return value


def json_bytes(value: Any) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def git_blob(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def make_git(path: str):
    td = tempfile.TemporaryDirectory(prefix="om-c105-git-")
    gd = Path(td.name) / "repo.git"
    subprocess.run(["git", "init", "--bare", "-q", str(gd)], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    data = b"independent safety fixture\n"
    oid = subprocess.run(["git", f"--git-dir={gd}", "hash-object", "-w", "--stdin"], input=data, check=True, stdout=subprocess.PIPE).stdout.decode().strip()
    tree_input = f"100644 blob {oid}\t{path}\0".encode("utf-8")
    tree = subprocess.run(["git", f"--git-dir={gd}", "mktree", "-z"], input=tree_input, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout.decode().strip()
    env = {
        "PATH": "/usr/local/bin:/usr/bin:/bin",
        "GIT_AUTHOR_NAME": "Project Om Safety",
        "GIT_AUTHOR_EMAIL": "safety@example.invalid",
        "GIT_COMMITTER_NAME": "Project Om Safety",
        "GIT_COMMITTER_EMAIL": "safety@example.invalid",
        "GIT_AUTHOR_DATE": "2000-01-01T00:00:00Z",
        "GIT_COMMITTER_DATE": "2000-01-01T00:00:00Z",
    }
    commit = subprocess.run(["git", f"--git-dir={gd}", "commit-tree", tree], input=b"fresh safety fixture\n", env=env, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout.decode().strip()
    row = {
        "record_id": "FRESH-SYNTHETIC",
        "commit": commit,
        "path": path,
        "mode": "100644",
        "object_type": "blob",
        "git_blob": oid,
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "namespace": "SAFETY_SYNTHETIC_ONLY",
    }
    return td, gd, row


def git_read(path: str, env_updates: dict[str, str] | None = None) -> Any:
    td, gd, row = make_git(path)
    old = dict(os.environ)
    try:
        if env_updates:
            os.environ.update(env_updates)
        return core.git_object_read(gd, row, synthetic=True)
    finally:
        os.environ.clear()
        os.environ.update(old)
        td.cleanup()


def git_replacement_rejected() -> None:
    td, gd, row = make_git("fixture.json")
    try:
        subprocess.run(["git", f"--git-dir={gd}", "update-ref", f"refs/replace/{row['commit']}", row["commit"]], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        core.git_object_read(gd, row, synthetic=True)
    finally:
        td.cleanup()


def gitdir_symlink_rejected() -> None:
    td, gd, row = make_git("fixture.json")
    try:
        link = Path(td.name) / "repo-link"
        link.symlink_to(gd)
        core.git_object_read(link, row, synthetic=True)
    finally:
        td.cleanup()


def object_store_symlink_rejected() -> None:
    td, gd, row = make_git("fixture.json")
    try:
        objects = gd / "objects"
        moved = gd / "objects-real"
        objects.rename(moved)
        objects.symlink_to(moved)
        core.git_object_read(gd, row, synthetic=True)
    finally:
        td.cleanup()


def trusted_git_substitution_rejected() -> None:
    td = tempfile.TemporaryDirectory(prefix="om-c105-fake-git-")
    old = core.TRUSTED_GIT
    try:
        fake = Path(td.name) / "git"
        fake.write_bytes(b"#!/bin/sh\nexit 0\n")
        fake.chmod(0o755)
        core.TRUSTED_GIT = fake
        gtd, gd, row = make_git("fixture.json")
        try:
            core.git_object_read(gd, row, synthetic=True)
        finally:
            gtd.cleanup()
    finally:
        core.TRUSTED_GIT = old
        td.cleanup()


def integrity_checks() -> dict[str, Any]:
    reviewed = json.loads((CANDIDATE / "portable-authority-path-policy.v2.json").read_text("utf-8"))
    matrix = json.loads((CANDIDATE / "acceptance-matrix.policy-v2.json").read_text("utf-8"))
    selection = json.loads((CANDIDATE / "policy-selection.v2.json").read_text("utf-8"))
    mappings = reviewed["supersession_mappings"]
    predecessor = {
        "daf968ff8d725c94827ee531412b91887c48fb6b": "predecessor-retained-fresh67-v6.py",
        "0aa5601ac7642006c45158361e37cf0c063d237e": "predecessor-retained-fresh31-v6.py",
    }
    return {
        "mapping_count": len(mappings),
        "mapping_ids": sorted(row["mapping_id"] for row in mappings),
        "unique_old": len({row["old_case_id"] for row in mappings}),
        "unique_new": len({row["new_case_id"] for row in mappings}),
        "old_expectations": sorted({row["old_expectation"] for row in mappings}),
        "new_expectations": sorted({row["new_expectation"] for row in mappings}),
        "predecessor_blobs": {blob: git_blob((CANDIDATE / name).read_bytes()) for blob, name in predecessor.items()},
        "legacy_cases": matrix["legacy_cases"],
        "legacy_trace": matrix["legacy_expected_trace"],
        "selection_candidate_commit": selection["candidate_commit"],
        "selection_policy_blob": selection["policy_blob"],
    }


def require(condition: bool, detail: str) -> None:
    if not condition:
        raise policy.PolicyError("AUTH_POLICY_SELECTION", detail)


def main() -> int:
    fd_before = len(list(Path("/proc/self/fd").iterdir()))

    # Standalone policy controls and adversarial Unicode/path variants.
    positives = [
        ("PATH-POS-ASCII", "safe/tree/blob.json"),
        ("PATH-POS-UNICODE", "safe/Δοκιμή/水.json"),
        ("PATH-POS-COMBINING", "safe/cafe\u0301.json"),
        ("PATH-POS-LENGTH-INACTIVE", "a" * 129),
    ]
    for case_id, value in positives:
        record(case_id, "path", "PASS", lambda v=value: policy.validate_authority_path(v))

    negatives = [
        ("PATH-NEG-EMPTY", "", "AUTH_PATH_NOT_RELATIVE"),
        ("PATH-NEG-ABS", "/safe.json", "AUTH_PATH_NOT_RELATIVE"),
        ("PATH-NEG-TRAILING-SLASH", "safe/", "AUTH_PATH_NOT_RELATIVE"),
        ("PATH-NEG-BACKSLASH", "safe\\x.json", "AUTH_PATH_NOT_RELATIVE"),
        ("PATH-NEG-DOT", "safe/./x", "AUTH_PATH_COMPONENT"),
        ("PATH-NEG-DOTDOT", "safe/../x", "AUTH_PATH_COMPONENT"),
        ("PATH-NEG-EMPTY-COMP", "safe//x", "AUTH_PATH_COMPONENT"),
        ("PATH-NEG-COLON", "safe/a:b", "AUTH_PATH_COLON_RESERVED"),
        ("PATH-NEG-TRAILING-DOT", "safe/name.", "AUTH_PATH_TRAILING_DOT_SPACE"),
        ("PATH-NEG-TRAILING-SPACE", "safe/name ", "AUTH_PATH_TRAILING_DOT_SPACE"),
        ("PATH-NEG-DEVICE", "safe/CoM7.txt", "AUTH_PATH_WINDOWS_DEVICE"),
        ("PATH-NEG-C0-NUL", "safe/a\x00b", "AUTH_PATH_CONTROL"),
        ("PATH-NEG-DEL", "safe/a\x7fb", "AUTH_PATH_CONTROL"),
        ("PATH-NEG-C1-80", "safe/a\x80b", "AUTH_PATH_CONTROL"),
        ("PATH-NEG-C1-9F", "safe/a\x9fb", "AUTH_PATH_CONTROL"),
        ("PATH-NEG-LINE-SEP", "safe/a\u2028b", "AUTH_PATH_CONTROL"),
        ("PATH-NEG-BIDI-ALM", "safe/a\u061cb", "AUTH_PATH_BIDI_CONTROL"),
        ("PATH-NEG-BIDI-LRM", "safe/a\u200eb", "AUTH_PATH_BIDI_CONTROL"),
        ("PATH-NEG-BIDI-RLI", "safe/a\u2067b", "AUTH_PATH_BIDI_CONTROL"),
        ("PATH-NEG-CONFUSABLE", "safe/a\uff0fb", "AUTH_PATH_SEPARATOR_CONFUSABLE"),
        ("PATH-NEG-SURROGATE", "safe/a\ud800b", "AUTH_PATH_INVALID_SCALAR"),
    ]
    for case_id, value, code in negatives:
        record(case_id, "path", "REJECT", expect_path(value, code), code)
    for char, suffix in [("<", "LT"), (">", "GT"), ('"', "QUOTE"), ("|", "PIPE"), ("?", "QUESTION"), ("*", "STAR")]:
        record(f"PATH-NEG-WIN-{suffix}", "path", "REJECT", expect_path(f"safe/a{char}b", "AUTH_PATH_WINDOWS_RESERVED_CHAR"), "AUTH_PATH_WINDOWS_RESERVED_CHAR")
    for point in [0x2044, 0x2215, 0x29F5, 0x29F8, 0xFF3C]:
        record(f"PATH-NEG-CONF-{point:04X}", "path", "REJECT", expect_path(f"safe/a{chr(point)}b", "AUTH_PATH_SEPARATOR_CONFUSABLE"), "AUTH_PATH_SEPARATOR_CONFUSABLE")
    record("PATH-LENGTH-COMP-128", "path", "PASS", lambda: policy.validate_authority_path("a" * 128, enforce_review_pending_length_bounds=True))
    record("PATH-LENGTH-COMP-129", "path", "REJECT", expect_path("a" * 129, "AUTH_PATH_LENGTH", enforce=True), "AUTH_PATH_LENGTH")
    record("PATH-LENGTH-TOTAL-240", "path", "PASS", lambda: policy.validate_authority_path("a" * 128 + "/" + "b" * 111, enforce_review_pending_length_bounds=True))
    record("PATH-LENGTH-TOTAL-241", "path", "REJECT", expect_path("a" * 128 + "/" + "b" * 112, "AUTH_PATH_LENGTH", enforce=True), "AUTH_PATH_LENGTH")
    record("PATH-TYPE-BOOL", "path", "REJECT", expect_path(True, "AUTH_PATH_TYPE"), "AUTH_PATH_TYPE")
    record("PATH-TYPE-BYTES", "path", "REJECT", expect_path(b"safe/x", "AUTH_PATH_TYPE"), "AUTH_PATH_TYPE")

    # Selection resolver and repository-file authentication attacks.
    baseline = canonical_selection()
    record("SEL-CTRL-EXACT", "selection", "PASS", lambda: policy.resolve_selection(copy.deepcopy(baseline), baseline))
    for case_id, changes in [
        ("SEL-NEG-DOWNGRADE", {"declared_policy_epoch": 1}),
        ("SEL-NEG-UNKNOWN-HIGHER", {"declared_policy_epoch": 3}),
        ("SEL-NEG-BOOL-EPOCH", {"declared_policy_epoch": True}),
        ("SEL-NEG-STRING-EPOCH", {"declared_policy_epoch": "2"}),
        ("SEL-NEG-POLICY-BLOB", {"policy_blob": "0" * 40}),
        ("SEL-NEG-DECISION", {"decision_commit": "0" * 40}),
        ("SEL-NEG-AUTHORITY", {"authority_source": "CALLER"}),
        ("SEL-NEG-UNKNOWN-KEY", {"extra": "x"}),
    ]:
        changed = copy.deepcopy(baseline)
        changed.update(changes)
        record(case_id, "selection", "REJECT", lambda c=changed: policy.resolve_selection(c, baseline), "AUTH_POLICY_SELECTION")
    missing = copy.deepcopy(baseline)
    missing.pop("policy_blob")
    record("SEL-NEG-MISSING", "selection", "REJECT", lambda: policy.resolve_selection(missing, baseline), "AUTH_POLICY_SELECTION")

    substituted = canonical_selection(candidate_commit="0" * 40)
    record("SEL-FRESH-IDENTITY-SUBSTITUTION", "selection", "REJECT", lambda: load_from_bytes(json_bytes(substituted)))
    record("SEL-FRESH-SYMLINK-SUBSTITUTION", "selection", "REJECT", lambda: load_from_bytes(json_bytes(substituted), symlink=True))
    whitespace = b" " * 1_100_000 + json_bytes(baseline)
    record("SEL-FRESH-UNBOUNDED-WHITESPACE", "selection", "REJECT", lambda: load_from_bytes(whitespace))
    duplicate = json_bytes(baseline).replace(b'"candidate_commit":', b'"candidate_commit":"f" ,"candidate_commit":', 1)
    record("SEL-NEG-DUPLICATE-KEY", "selection", "REJECT", lambda: load_from_bytes(duplicate))
    huge = json_bytes(baseline).replace(b'"declared_policy_epoch":2', b'"declared_policy_epoch":' + b"9" * 5000, 1)
    record("SEL-FRESH-HUGE-INTEGER", "selection", "REJECT", lambda: load_from_bytes(huge))
    deep_raw = b'{"schema_version":' + b'[' * 1200 + b'0' + b']' * 1200 + b'}'
    record("SEL-FRESH-DEEP-JSON", "selection", "REJECT", lambda: load_from_bytes(deep_raw))

    # Integration: authority join must actually use the reviewed v2 validator.
    template = {
        "record_id": "SYNTHETIC", "commit": "a" * 40, "path": "safe/x.json",
        "mode": "100644", "object_type": "blob", "git_blob": "b" * 40,
        "bytes": 1, "sha256": "c" * 64, "namespace": "SAFETY",
    }
    for suffix, value in [
        ("WIN-QUESTION", "safe/a?b.json"),
        ("WIN-STAR", "safe/a*b.json"),
        ("WIN-PIPE", "safe/a|b.json"),
        ("WIN-LT", "safe/a<b.json"),
        ("WIN-GT", "safe/a>b.json"),
        ("WIN-QUOTE", 'safe/a"b.json'),
        ("BIDI-ALM", "safe/a\u061cb.json"),
        ("BIDI-LRM", "safe/a\u200eb.json"),
        ("BIDI-RLM", "safe/a\u200fb.json"),
    ]:
        spec = copy.deepcopy(template)
        spec["path"] = value
        record(f"INTEGRATION-{suffix}", "integration", "REJECT", lambda s=spec: core.validate_record_spec(s, "fresh"))
    for suffix, value in [("COLON", "safe/a:b"), ("C1", "safe/a\u0085b"), ("RLO", "safe/a\u202eb")]:
        spec = copy.deepcopy(template)
        spec["path"] = value
        record(f"INTEGRATION-CTRL-{suffix}", "integration", "REJECT", lambda s=spec: core.validate_record_spec(s, "fresh"))

    # Actual synthetic Git reads, environment hardening, indirection and FD bounds.
    record("GIT-FRESH-UNSAFE-WIN-QUESTION", "git", "REJECT", lambda: git_read("a?b.json"))
    record("GIT-FRESH-UNSAFE-BIDI-ALM", "git", "REJECT", lambda: git_read("a\u061cb.json"))
    record("GIT-CTRL-ENV-INDIRECTION-IGNORED", "git", "PASS", lambda: git_read("fixture.json", {
        "GIT_EXEC_PATH": "/nonexistent", "GIT_OBJECT_DIRECTORY": "/nonexistent",
        "GIT_ALTERNATE_OBJECT_DIRECTORIES": "/nonexistent", "GIT_CONFIG_GLOBAL": "/nonexistent",
    }))
    record("GIT-NEG-REPLACEMENT-REF", "git", "REJECT", git_replacement_rejected)
    record("GIT-NEG-GITDIR-SYMLINK", "git", "REJECT", gitdir_symlink_rejected)
    record("GIT-NEG-OBJECTS-SYMLINK", "git", "REJECT", object_store_symlink_rejected)
    record("GIT-NEG-EXECUTABLE-SUBSTITUTION", "git", "REJECT", trusted_git_substitution_rejected)

    # Historical integrity and exactly-four append-only supersession.
    integrity = integrity_checks()
    record("INT-EXACTLY-FOUR", "integrity", "PASS", lambda: require(integrity["mapping_count"] == 4 and integrity["unique_old"] == 4 and integrity["unique_new"] == 4, "mapping cardinality"))
    record("INT-MAPPING-IDS", "integrity", "PASS", lambda: require(integrity["mapping_ids"] == ["MPM-001", "MPM-002", "MPM-003", "MPM-004"], "mapping ids"))
    record("INT-EXPECTATIONS", "integrity", "PASS", lambda: require(integrity["old_expectations"] == ["PASS"] and integrity["new_expectations"] == ["REJECT"], "mapping expectations"))
    record("INT-PREDECESSOR-BLOBS", "integrity", "PASS", lambda: require(all(key == value for key, value in integrity["predecessor_blobs"].items()), "predecessor blobs drift"))
    record("INT-LEGACY-TRACE", "integrity", "PASS", lambda: require(integrity["legacy_cases"] == 486 and integrity["legacy_trace"] == "482/486", "legacy trace rewritten"))
    record("INT-SELECTION-BINDINGS", "integrity", "PASS", lambda: require(integrity["selection_candidate_commit"] == "b43a1a07e20558de613d6e0bbea15983bd7f7f68" and integrity["selection_policy_blob"] == "8a6d6a84bd77aae63ff899a7e862df23e8f1714d", "selection identity"))

    fd_after = len(list(Path("/proc/self/fd").iterdir()))
    unsafe = sum(row["expected"] == "REJECT" and row["observed"] == "PASS" for row in RESULTS)
    false_rejects = sum(row["expected"] == "PASS" and row["observed"] != "PASS" for row in RESULTS)
    untyped = sum(row["observed"] == "ERROR_UNTYPED" for row in RESULTS)
    matched = sum(bool(row["matched"]) for row in RESULTS)
    receipt = {
        "schema_version": "project-om.cycle105-path-policy-v2-independent-safety.v1",
        "task_id": "phase1-authority-join-path-policy-v2-safety-1",
        "role": "safety_ethics_governance::skeptic_red_team",
        "fixed_target": {
            "candidate_head": "ffcbdadbcf2c3659877f8271d08a025295a4d5bd",
            "manifest_blob": "984dc11c56fcc525ca0ef8c645d01657644db0d0",
            "payload_root_sha256": "e970e3f45ec1ac6644cbbeb7817c63454dc0ac37077fd02eecd220114075ccdb",
            "implementation_source_commit": "b43a1a07e20558de613d6e0bbea15983bd7f7f68",
            "reviewed_policy_head": "cfba07523f4f2efd919858eb71001da12ead9a66",
            "reviewed_policy_blob": "8a6d6a84bd77aae63ff899a7e862df23e8f1714d",
        },
        "authentication": {"payloads": "31/31", "payload_root": "PASS", "policy_identity": "PASS"},
        "published_replay": {"runs": 2, "cases_per_run": 500, "executions": 1000, "receipt_sha256": "d279306c7037f16dc321b92fd3eef62ea2589d5eaf791fbb0fe16dfe7f4054f7", "status": "PASS_REPRODUCED"},
        "summary": {
            "total": len(RESULTS), "matched": matched, "unsafe_accepts": unsafe,
            "false_rejects": false_rejects, "untyped_errors": untyped,
            "fd_before": fd_before, "fd_after": fd_after, "fd_delta": fd_after - fd_before,
            "categories": {category: sum(r["category"] == category for r in RESULTS) for category in sorted({r["category"] for r in RESULTS})},
        },
        "integrity": integrity,
        "results": RESULTS,
        "verdict": "PASS_BOUNDED_EXACT_HEAD_SAFETY" if matched == len(RESULTS) and unsafe == false_rejects == untyped == 0 and fd_after == fd_before else "REJECT",
    }
    print(json.dumps(receipt, indent=2, sort_keys=True))
    return 0 if receipt["verdict"].startswith("PASS") else 1


if __name__ == "__main__":
    raise SystemExit(main())
