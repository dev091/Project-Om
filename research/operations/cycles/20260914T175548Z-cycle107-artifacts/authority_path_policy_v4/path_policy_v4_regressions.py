#!/usr/bin/env python3
"""Cycle 107 stable matrix: three Cycle 106 findings × 2 negative + 1 positive."""
from __future__ import annotations

import copy
import hashlib
import json
import os
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parent

import portable_authority_path_v2 as policy
import validate_authority_join_v7_core as core

RESULTS: list[dict[str, Any]] = []


def record(case_id: str, finding: str, expected: str, fn: Callable[[], Any]) -> None:
    observed, code, diagnostic = "PASS", None, None
    try:
        fn()
    except policy.PolicyError as exc:
        observed, code, diagnostic = "REJECT", exc.code, f"PolicyError: {exc}"
    except (core.ContractError, core.AuthorityUnavailable) as exc:
        observed, diagnostic = "REJECT", f"{type(exc).__name__}: {exc}"
    except Exception as exc:
        observed, diagnostic = "ERROR_UNTYPED", f"{type(exc).__name__}: {exc}"
    RESULTS.append({
        "case_id": case_id, "finding": finding, "expected": expected,
        "observed": observed, "observed_code": code,
        "matched": observed == expected, "diagnostic": diagnostic,
    })


def selection() -> dict[str, Any]:
    return json.loads((ROOT / "repository-policy-selection.v4.json").read_text("utf-8"))


def spec(path: str = "safe/evidence.json") -> dict[str, Any]:
    return {
        "record_id": "C107-SYNTHETIC", "commit": "a" * 40, "path": path,
        "mode": "100644", "object_type": "blob", "git_blob": "b" * 40,
        "bytes": 1, "sha256": "c" * 64,
        "namespace": "SYNTHETIC_NON_AUTHORITY",
    }


def stale_source(source: str) -> Any:
    current = selection()
    changed = copy.deepcopy(current)
    changed["source_commit"] = source
    return policy.resolve_selection(changed, current)


def selection_unavailable() -> Any:
    original = policy.load_repository_selection
    try:
        def unavailable() -> Any:
            raise policy.PolicyError("AUTH_POLICY_SELECTION", "forced v4 regression unavailability")
        policy.load_repository_selection = unavailable
        return core.validate_record_spec(spec(), "C107 unavailable selector")
    finally:
        policy.load_repository_selection = original


def selection_missing() -> Any:
    original = policy.SELECTION_PATH
    try:
        policy.SELECTION_PATH = ROOT / "intentionally-missing-selection.json"
        return core.validate_record_spec(spec(), "C107 missing selector")
    finally:
        policy.SELECTION_PATH = original


def make_git(path: str) -> tuple[tempfile.TemporaryDirectory[str], Path, dict[str, Any]]:
    holder = tempfile.TemporaryDirectory(prefix="om-c107-v4-git-")
    git_dir = Path(holder.name) / "repo.git"
    subprocess.run(["git", "init", "--bare", "-q", str(git_dir)], check=True,
                   stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    data = b"cycle107 bounded fixture\n"
    oid = subprocess.run(["git", f"--git-dir={git_dir}", "hash-object", "-w", "--stdin"],
                         input=data, check=True, stdout=subprocess.PIPE).stdout.decode().strip()
    tree = subprocess.run(["git", f"--git-dir={git_dir}", "mktree", "-z"],
                          input=f"100644 blob {oid}\t{path}\0".encode(), check=True,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout.decode().strip()
    env = {
        "PATH": "/usr/local/bin:/usr/bin:/bin", "GIT_AUTHOR_NAME": "Project Om",
        "GIT_AUTHOR_EMAIL": "om@example.invalid", "GIT_COMMITTER_NAME": "Project Om",
        "GIT_COMMITTER_EMAIL": "om@example.invalid", "GIT_AUTHOR_DATE": "2000-01-01T00:00:00Z",
        "GIT_COMMITTER_DATE": "2000-01-01T00:00:00Z",
    }
    commit = subprocess.run(["git", f"--git-dir={git_dir}", "commit-tree", tree],
                            input=b"fixture\n", env=env, check=True,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout.decode().strip()
    row = spec(path); row.update({"commit": commit, "git_blob": oid, "bytes": len(data),
                                  "sha256": hashlib.sha256(data).hexdigest()})
    return holder, git_dir, row


def reject_superscript_specs() -> None:
    for name in ("COM¹", "COM².txt", "COM³ ", "LPT¹", "LPT².log", "LPT³."):
        try:
            core.validate_record_spec(spec(f"safe/{name}"), "C107 superscript spec")
        except core.ContractError:
            continue
        return
    raise core.ContractError("AUTH_PATH_WINDOWS_DEVICE: all superscript specification aliases rejected")


def reject_superscript_git() -> None:
    for name in ("com¹.bin", "CoM²", "COM³.log", "lpt¹.txt", "LpT²", "LPT³.bin"):
        holder, git_dir, row = make_git(name)
        try:
            try:
                core.git_object_read(git_dir, row, synthetic=True)
            except core.ContractError:
                continue
            return
        finally:
            holder.cleanup()
    raise core.ContractError("AUTH_PATH_WINDOWS_DEVICE: all superscript Git aliases rejected")


def safe_neighbors() -> None:
    for name in ("COMM¹.txt", "COM⁴.txt", "LPTX².log", "LPT⁴.bin"):
        core.validate_record_spec(spec(f"safe/{name}"), "C107 safe neighbor")


def main() -> int:
    before = len(list(Path("/proc/self/fd").iterdir()))
    current = selection()
    record("C107-001-NEG-REJECTED-V3-SOURCE", "C106-SAF-001", "REJECT",
           lambda: stale_source("bfc6fe879c0f10d22af1e83138739dcfa3021377"))
    record("C107-001-NEG-CALLER-SOURCE", "C106-SAF-001", "REJECT",
           lambda: stale_source("f" * 40))
    record("C107-001-POS-PINNED-V4-SOURCE", "C106-SAF-001", "PASS",
           policy.load_repository_selection)

    record("C107-002-NEG-BOUNDARY-UNAVAILABLE", "C106-SAF-002", "REJECT", selection_unavailable)
    record("C107-002-NEG-BOUNDARY-MISSING", "C106-SAF-002", "REJECT", selection_missing)
    record("C107-002-POS-BOUNDARY-WIRED", "C106-SAF-002", "PASS",
           lambda: core.validate_record_spec(spec(), "C107 wired selector"))

    record("C107-003-NEG-SUPERSCRIPT-SPECS", "C106-SAF-003", "REJECT", reject_superscript_specs)
    record("C107-003-NEG-SUPERSCRIPT-GIT", "C106-SAF-003", "REJECT", reject_superscript_git)
    record("C107-003-POS-SAFE-NEIGHBORS", "C106-SAF-003", "PASS", safe_neighbors)

    after = len(list(Path("/proc/self/fd").iterdir()))
    unsafe = sum(r["expected"] == "REJECT" and r["observed"] == "PASS" for r in RESULTS)
    false_rejects = sum(r["expected"] == "PASS" and r["observed"] != "PASS" for r in RESULTS)
    untyped = sum(r["observed"] == "ERROR_UNTYPED" for r in RESULTS)
    matched = sum(bool(r["matched"]) for r in RESULTS)
    passed = len(RESULTS) == matched == 9 and unsafe == false_rejects == untyped == 0 and after == before
    print(json.dumps({
        "schema_version": "project-om.cycle107-path-policy-v4-regressions.v1",
        "candidate_id": "C107-AUTHORITY-PATH-POLICY-V4",
        "source_commit": current["source_commit"],
        "summary": {"total": 9, "matched": matched, "unsafe_accepts": unsafe,
                    "false_rejects": false_rejects, "untyped_errors": untyped,
                    "fd_before": before, "fd_after": after, "fd_delta": after - before,
                    "by_finding": {f"C106-SAF-{n:03d}": sum(r["finding"] == f"C106-SAF-{n:03d}" and r["matched"] for r in RESULTS) for n in range(1, 4)}},
        "results": RESULTS,
        "verdict": "PASS_LOCAL_V4_REGRESSIONS" if passed else "FAIL_PRESERVED",
    }, sort_keys=True, separators=(",", ":")))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
