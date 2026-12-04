#!/usr/bin/env python3
from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
import shutil
import tempfile
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("candidate_v7", ROOT / "validate_authority_join_v7_core.py")
assert spec and spec.loader
candidate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(candidate)

results: list[dict[str, object]] = []


def record(case_id: str, expected: str, fn: Callable[[], None]) -> None:
    observed = "PASS"
    diagnostic = None
    try:
        fn()
    except candidate.ContractError as exc:
        observed = "REJECT"
        diagnostic = f"{type(exc).__name__}: {exc}"
    except Exception as exc:
        observed = "ERROR_UNTYPED"
        diagnostic = f"{type(exc).__name__}: {exc}"
    results.append({
        "case_id": case_id,
        "expected": expected,
        "observed": observed,
        "matched": observed == expected,
        "diagnostic": diagnostic,
    })


def with_json(data: bytes) -> None:
    with tempfile.TemporaryDirectory(prefix="om-c103-v7-json-") as td:
        path = Path(td) / "input.json"
        path.write_bytes(data)
        candidate.load_json(path)


def path_case(path: str) -> None:
    row = {
        "record_id": "SYNTHETIC", "commit": "a" * 40, "path": path,
        "mode": "100644", "object_type": "blob", "git_blob": "b" * 40,
        "bytes": 1, "sha256": "c" * 64, "namespace": "SYNTHETIC_TEST_ONLY",
    }
    candidate.validate_record_spec(row, "v7 regression")


def normal_git() -> None:
    td, git_dir, row, _ = candidate.make_synthetic_git()
    try:
        state = candidate.git_object_read(git_dir, row, synthetic=True)
        if state["authority_state"] != "SYNTHETIC_NON_AUTHORITY":
            raise RuntimeError("synthetic fixture promoted")
    finally:
        td.cleanup()


def config_symlink() -> None:
    td, git_dir, row, _ = candidate.make_synthetic_git()
    external = Path(td.name) / "external-config"
    try:
        (git_dir / "config").rename(external)
        (git_dir / "config").symlink_to(external)
        candidate.git_object_read(git_dir, row, synthetic=True)
    finally:
        td.cleanup()


def git_parent_symlink() -> None:
    td, git_dir, row, _ = candidate.make_synthetic_git()
    alias = Path(td.name) / "alias"
    try:
        alias.symlink_to(Path(td.name), target_is_directory=True)
        candidate.git_object_read(alias / git_dir.relative_to(td.name), row, synthetic=True)
    finally:
        td.cleanup()


def shard_symlink() -> None:
    td, git_dir, row, _ = candidate.make_synthetic_git()
    shard = git_dir / "objects" / row["commit"][:2]
    external = Path(td.name) / "external-shard"
    try:
        shard.rename(external)
        shard.symlink_to(external, target_is_directory=True)
        candidate.git_object_read(git_dir, row, synthetic=True)
    finally:
        td.cleanup()


def loose_hardlink() -> None:
    td, git_dir, row, _ = candidate.make_synthetic_git()
    obj = git_dir / "objects" / row["commit"][:2] / row["commit"][2:]
    external = Path(td.name) / "external-object"
    try:
        os.link(obj, external)
        candidate.git_object_read(git_dir, row, synthetic=True)
    finally:
        td.cleanup()


def objects_swap(symlink: bool) -> None:
    td, git_dir, row, _ = candidate.make_synthetic_git()
    replacement = Path(td.name) / "replacement-objects"
    backup = Path(td.name) / "held-objects"
    shutil.copytree(git_dir / "objects", replacement)
    original = candidate._open_trusted_git
    swapped = False

    def open_then_swap() -> int:
        nonlocal swapped
        fd = original()
        if not swapped:
            (git_dir / "objects").rename(backup)
            if symlink:
                (git_dir / "objects").symlink_to(replacement, target_is_directory=True)
            else:
                replacement.rename(git_dir / "objects")
            swapped = True
        return fd

    candidate._open_trusted_git = open_then_swap
    try:
        candidate.git_object_read(git_dir, row, synthetic=True)
    finally:
        candidate._open_trusted_git = original
        current = git_dir / "objects"
        if current.is_symlink():
            current.unlink()
        elif current.exists() and backup.exists():
            current.rename(replacement)
        if backup.exists():
            backup.rename(current)
        td.cleanup()


# Exactly two negative regressions and one positive control for each Cycle101 blocker.
record("V7-001-SURROGATE-HIGH", "REJECT", lambda: with_json(b'{"v":"\\ud800"}'))
record("V7-002-SURROGATE-LOW", "REJECT", lambda: with_json(b'{"v":"\\udfff"}'))
record("V7-003-UNICODE-SCALAR", "PASS", lambda: with_json('{"v":"😀"}'.encode("utf-8")))

record("V7-004-FLOAT-POSITIVE-OVERFLOW", "REJECT", lambda: with_json(b'{"v":1e309}'))
record("V7-005-FLOAT-NEGATIVE-OVERFLOW", "REJECT", lambda: with_json(b'{"v":-1e4000}'))
record("V7-006-FLOAT-FINITE", "PASS", lambda: with_json(b'{"v":1.25e3}'))

record("V7-007-DEVICE-CON-EXT", "REJECT", lambda: path_case("safe/CON.json"))
record("V7-008-DEVICE-AUX-MIXED", "REJECT", lambda: path_case("dir/AuX"))
record("V7-009-DEVICE-NONALIAS", "PASS", lambda: path_case("dir/contributor.json"))

record("V7-010-TRAILING-DOT", "REJECT", lambda: path_case("safe/record.json."))
record("V7-011-ADS", "REJECT", lambda: path_case("safe/record.json:stream"))
record("V7-012-PORTABLE-DOTTED", "PASS", lambda: path_case("data/record.v1.json"))

record("V7-013-C1-NEL", "REJECT", lambda: path_case("safe/name\u0085.json"))
record("V7-014-DIVISION-SLASH", "REJECT", lambda: path_case("safe\u2215alias.json"))
record("V7-015-ASCII-PATH", "PASS", lambda: path_case("dir/source.json"))

record("V7-016-CONFIG-SYMLINK", "REJECT", config_symlink)
record("V7-017-GIT-PARENT-SYMLINK", "REJECT", git_parent_symlink)
record("V7-018-CONFIG-REGULAR", "PASS", normal_git)

record("V7-019-LOOSE-SHARD-SYMLINK", "REJECT", shard_symlink)
record("V7-020-LOOSE-OBJECT-HARDLINK", "REJECT", loose_hardlink)
record("V7-021-LOOSE-OBJECT-NORMAL", "PASS", normal_git)

record("V7-022-OBJECTS-DIR-REPLACEMENT", "REJECT", lambda: objects_swap(False))
record("V7-023-OBJECTS-DIR-SYMLINK", "REJECT", lambda: objects_swap(True))
record("V7-024-OBJECTS-DIR-UNCHANGED", "PASS", normal_git)

unsafe = sum(r["expected"] == "REJECT" and r["observed"] == "PASS" for r in results)
false_rejects = sum(r["expected"] == "PASS" and r["observed"] != "PASS" for r in results)
untyped = sum(r["observed"] == "ERROR_UNTYPED" for r in results)
receipt = {
    "schema_version": "project-om.authority-join-v7-regressions.v1",
    "candidate_id": "C103-AUTHORITY-JOIN-V7",
    "source_operations_head": "608b829720a7a1a611c83f909871f959a2016ee4",
    "case_summary": {
        "total": len(results), "matched": sum(bool(r["matched"]) for r in results),
        "unsafe_accepts": unsafe, "false_rejects": false_rejects,
        "untyped_errors": untyped,
    },
    "results": results,
    "retained_gates": {
        "accepted_mappings": "0/4", "source_bodies_authenticated": "0/4",
        "publishable_full_bodies": "0/4", "raw_bodies_published": 0,
        "gate_promotions": 0, "phase1": "IN_PROGRESS",
    },
    "verdict": "PASS_LOCAL_REGRESSIONS_ONLY" if len(results) == 24 and not (unsafe or false_rejects or untyped) else "FAIL_PRESERVED",
}
print(json.dumps(receipt, indent=2, sort_keys=True))
raise SystemExit(0 if receipt["verdict"] == "PASS_LOCAL_REGRESSIONS_ONLY" else 1)
