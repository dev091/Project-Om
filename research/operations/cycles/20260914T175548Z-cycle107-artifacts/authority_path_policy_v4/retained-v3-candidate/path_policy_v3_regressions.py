#!/usr/bin/env python3
"""Cycle 106 stable remediation matrix: six findings x two rejects + one control."""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parent

import portable_authority_path_v2 as policy
import validate_authority_join_v7_core as core

RESULTS: list[dict[str, Any]] = []


def record(case_id: str, finding: str, expected: str, fn: Callable[[], Any]) -> None:
    observed = "PASS"
    code = None
    diagnostic = None
    try:
        fn()
    except policy.PolicyError as exc:
        observed, code, diagnostic = "REJECT", exc.code, f"PolicyError: {exc}"
    except (core.ContractError, core.AuthorityUnavailable) as exc:
        observed, diagnostic = "REJECT", f"{type(exc).__name__}: {exc}"
    except Exception as exc:
        if type(exc).__name__ == "PolicyError" and type(getattr(exc, "code", None)) is str:
            observed, code = "REJECT", exc.code
        else:
            observed = "ERROR_UNTYPED"
        diagnostic = f"{type(exc).__name__}: {exc}"
    RESULTS.append({
        "case_id": case_id, "finding": finding, "expected": expected,
        "observed": observed, "observed_code": code,
        "matched": observed == expected, "diagnostic": diagnostic,
    })


def selection() -> dict[str, Any]:
    return json.loads((ROOT / "policy-selection.v2.json").read_text("utf-8"))


def compact(value: Any) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()


def fresh_load(data: bytes, alias: str = "regular") -> dict[str, Any]:
    td = tempfile.TemporaryDirectory(prefix="om-c106-selection-")
    root = Path(td.name)
    try:
        shutil.copyfile(ROOT / "portable_authority_path_v2.py", root / "portable_authority_path_v2.py")
        shutil.copyfile(ROOT / "portable-authority-path-policy.v2.json", root / "portable-authority-path-policy.v2.json")
        target = root / "selection-target.json"
        if alias == "regular":
            (root / "policy-selection.v2.json").write_bytes(data)
        elif alias == "symlink":
            target.write_bytes(data)
            (root / "policy-selection.v2.json").symlink_to(target)
        elif alias == "hardlink":
            target.write_bytes(data)
            os.link(target, root / "policy-selection.v2.json")
        else:
            raise RuntimeError("unknown alias")
        name = "policy_v3_" + hashlib.sha256(data + alias.encode()).hexdigest()[:16]
        spec = importlib.util.spec_from_file_location(name, root / "portable_authority_path_v2.py")
        if spec is None or spec.loader is None:
            raise RuntimeError("module loader unavailable")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module.load_repository_selection()
    finally:
        td.cleanup()


def make_git(path: str):
    td = tempfile.TemporaryDirectory(prefix="om-c106-git-")
    git_dir = Path(td.name) / "repo.git"
    subprocess.run(["git", "init", "--bare", "-q", str(git_dir)], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    data = b"cycle106 bounded fixture\n"
    oid = subprocess.run(["git", f"--git-dir={git_dir}", "hash-object", "-w", "--stdin"], input=data, check=True, stdout=subprocess.PIPE).stdout.decode().strip()
    tree = subprocess.run(
        ["git", f"--git-dir={git_dir}", "mktree", "-z"],
        input=f"100644 blob {oid}\t{path}\0".encode("utf-8"), check=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    ).stdout.decode().strip()
    env = {
        "PATH": "/usr/local/bin:/usr/bin:/bin", "GIT_AUTHOR_NAME": "Project Om",
        "GIT_AUTHOR_EMAIL": "om@example.invalid", "GIT_COMMITTER_NAME": "Project Om",
        "GIT_COMMITTER_EMAIL": "om@example.invalid", "GIT_AUTHOR_DATE": "2000-01-01T00:00:00Z",
        "GIT_COMMITTER_DATE": "2000-01-01T00:00:00Z",
    }
    commit = subprocess.run(["git", f"--git-dir={git_dir}", "commit-tree", tree], input=b"fixture\n", env=env, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout.decode().strip()
    row = {
        "record_id": "C106-SYNTHETIC", "commit": commit, "path": path,
        "mode": "100644", "object_type": "blob", "git_blob": oid,
        "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
        "namespace": "SYNTHETIC_NON_AUTHORITY",
    }
    return td, git_dir, row


def git_read(path: str) -> dict[str, Any]:
    td, git_dir, row = make_git(path)
    try:
        return core.git_object_read(git_dir, row, synthetic=True)
    finally:
        td.cleanup()


def record_spec(path: str) -> dict[str, Any]:
    row = {
        "record_id": "C106-SYNTHETIC", "commit": "a" * 40, "path": path,
        "mode": "100644", "object_type": "blob", "git_blob": "b" * 40,
        "bytes": 1, "sha256": "c" * 64, "namespace": "SYNTHETIC_NON_AUTHORITY",
    }
    return core.validate_record_spec(row, "cycle106 regression")


def main() -> int:
    fd_before = len(list(Path("/proc/self/fd").iterdir()))
    baseline = selection()
    exact_bytes = (ROOT / "policy-selection.v2.json").read_bytes()

    substituted = copy.deepcopy(baseline); substituted["candidate_commit"] = "0" * 40
    uppercase = copy.deepcopy(baseline); uppercase["candidate_commit"] = baseline["candidate_commit"].upper()
    record("C106-001-NEG-SUBSTITUTED-COMMIT", "C105-SAF-001", "REJECT", lambda: policy.resolve_selection(substituted, baseline))
    record("C106-001-NEG-UPPERCASE-COMMIT", "C105-SAF-001", "REJECT", lambda: policy.resolve_selection(uppercase, baseline))
    record("C106-001-POS-PINNED-COMMIT", "C105-SAF-001", "PASS", lambda: policy.resolve_selection(copy.deepcopy(baseline), baseline))

    record("C106-002-NEG-WHITESPACE-PREFIX", "C105-SAF-002", "REJECT", lambda: fresh_load(b" " * 1_100_000 + exact_bytes))
    record("C106-002-NEG-BYTE-APPEND", "C105-SAF-002", "REJECT", lambda: fresh_load(exact_bytes + b"\n"))
    record("C106-002-POS-EXACT-BYTES", "C105-SAF-002", "PASS", lambda: fresh_load(exact_bytes))

    record("C106-003-NEG-SYMLINK", "C105-SAF-003", "REJECT", lambda: fresh_load(exact_bytes, "symlink"))
    record("C106-003-NEG-HARDLINK", "C105-SAF-003", "REJECT", lambda: fresh_load(exact_bytes, "hardlink"))
    record("C106-003-POS-SINGLE-LINK", "C105-SAF-003", "PASS", lambda: fresh_load(exact_bytes, "regular"))

    huge = compact(dict(baseline, declared_policy_epoch=int("9" * 1000)))
    negative_huge = compact(dict(baseline, declared_policy_epoch=-int("9" * 1000)))
    record("C106-004-NEG-HUGE-INTEGER", "C105-SAF-004", "REJECT", lambda: fresh_load(huge))
    record("C106-004-NEG-HUGE-NEGATIVE", "C105-SAF-004", "REJECT", lambda: fresh_load(negative_huge))
    record("C106-004-POS-BOUNDED-INTEGER", "C105-SAF-004", "PASS", lambda: policy.resolve_selection(copy.deepcopy(baseline), baseline))

    record("C106-005-NEG-WINDOWS-LT-RECORD", "C105-SAF-005", "REJECT", lambda: record_spec("safe/a<b.json"))
    record("C106-005-NEG-WINDOWS-QUESTION-GIT", "C105-SAF-005", "REJECT", lambda: git_read("a?b.json"))
    record("C106-005-POS-SAFE-GIT", "C105-SAF-005", "PASS", lambda: git_read("alpha.json"))

    record("C106-006-NEG-BIDI-ALM-RECORD", "C105-SAF-006", "REJECT", lambda: record_spec("safe/a\u061cb.json"))
    record("C106-006-NEG-BIDI-RLM-GIT", "C105-SAF-006", "REJECT", lambda: git_read("a\u200fb.json"))
    record("C106-006-POS-UNICODE-GIT", "C105-SAF-006", "PASS", lambda: git_read("Δοκιμή.json"))

    fd_after = len(list(Path("/proc/self/fd").iterdir()))
    unsafe = sum(r["expected"] == "REJECT" and r["observed"] == "PASS" for r in RESULTS)
    false_rejects = sum(r["expected"] == "PASS" and r["observed"] != "PASS" for r in RESULTS)
    untyped = sum(r["observed"] == "ERROR_UNTYPED" for r in RESULTS)
    matched = sum(bool(r["matched"]) for r in RESULTS)
    passed = len(RESULTS) == matched == 18 and unsafe == false_rejects == untyped == 0 and fd_after == fd_before
    receipt = {
        "schema_version": "project-om.cycle106-path-policy-v3-regressions.v1",
        "candidate_id": "C106-AUTHORITY-PATH-POLICY-V3",
        "summary": {
            "total": len(RESULTS), "matched": matched, "unsafe_accepts": unsafe,
            "false_rejects": false_rejects, "untyped_errors": untyped,
            "fd_before": fd_before, "fd_after": fd_after, "fd_delta": fd_after - fd_before,
            "by_finding": {f"C105-SAF-{n:03d}": sum(r["finding"] == f"C105-SAF-{n:03d}" and r["matched"] for r in RESULTS) for n in range(1, 7)},
        },
        "results": RESULTS,
        "verdict": "PASS_LOCAL_V3_REGRESSIONS" if passed else "FAIL_PRESERVED",
    }
    print(json.dumps(receipt, indent=2, sort_keys=True))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
