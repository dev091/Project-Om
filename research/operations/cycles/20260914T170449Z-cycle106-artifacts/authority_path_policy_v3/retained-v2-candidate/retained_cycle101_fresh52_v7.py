#!/usr/bin/env python3
"""Independent bounded adversarial/valid-control matrix for Cycle 101 v6."""

from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import math
import os
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parent
TARGET = ROOT
CASES = json.loads((ROOT / "cycle101-fresh-cases.json").read_text(encoding="utf-8"))

spec = importlib.util.spec_from_file_location("candidate_v7", TARGET / "validate_authority_join_v7_core.py")
assert spec and spec.loader
candidate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(candidate)

results: list[dict[str, object]] = []


def record(case_id: str, surface: str, expected: str, fn: Callable[[], None]) -> None:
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
        "surface": surface,
        "expected": expected,
        "observed": observed,
        "matched": observed == expected,
        "diagnostic": diagnostic,
    })


def with_json(data: bytes, check: Callable[[dict], None] | None = None) -> None:
    with tempfile.TemporaryDirectory(prefix="om-c101-independent-json-") as td:
        path = Path(td) / "input.json"
        path.write_bytes(data)
        value = candidate.load_json(path)
        if check:
            check(value)


def assert_true(value: bool, message: str) -> None:
    if not value:
        raise RuntimeError(message)


def nested(depth: int) -> bytes:
    return b'{"v":' + b"[" * depth + b"0" + b"]" * depth + b"}"


def width(size: int) -> bytes:
    return b'{"v":[' + b",".join([b"0"] * size) + b"]}"


def nodes(branches: int) -> bytes:
    return b'{"v":[' + b",".join([b"[0,0,0,0]"] * branches) + b"]}"


surface = "json_resource_unicode_number"
record("C101-FRESH-JSON-001-EXACT-BYTE-LIMIT", surface, "PASS",
       lambda: with_json(b'{"v":"' + b"x" * (candidate.JSON_MAX_BYTES - 8) + b'"}'))
record("C101-FRESH-JSON-002-BYTE-LIMIT-PLUS-ONE", surface, "REJECT",
       lambda: with_json(b'{"v":"' + b"x" * (candidate.JSON_MAX_BYTES - 7) + b'"}'))
record("C101-FRESH-JSON-003-DEPTH-64-CONTROL", surface, "PASS", lambda: with_json(nested(64)))
record("C101-FRESH-JSON-004-DEPTH-129", surface, "REJECT", lambda: with_json(nested(129)))
record("C101-FRESH-JSON-005-WIDTH-4096-CONTROL", surface, "PASS", lambda: with_json(width(4096)))
record("C101-FRESH-JSON-006-WIDTH-4097", surface, "REJECT", lambda: with_json(width(4097)))
record("C101-FRESH-JSON-007-NODES-UNDER-LIMIT", surface, "PASS", lambda: with_json(nodes(3000)))
record("C101-FRESH-JSON-008-NODES-OVER-LIMIT", surface, "REJECT", lambda: with_json(nodes(4096)))
record("C101-FRESH-JSON-009-UNICODE-SCALAR-CONTROL", surface, "PASS",
       lambda: with_json('{"v":"水😀"}'.encode("utf-8")))
record("C101-FRESH-JSON-010-UTF8-OVERLONG", surface, "REJECT", lambda: with_json(b'{"v":"\xc0\xaf"}'))
record("C101-FRESH-JSON-011-UTF8-LONE-CONTINUATION", surface, "REJECT", lambda: with_json(b'{"v":"\x80"}'))
record("C101-FRESH-JSON-012-ESCAPED-LONE-SURROGATE", surface, "REJECT",
       lambda: with_json(b'{"v":"\\ud800"}'))
record("C101-FRESH-JSON-013-FINITE-FLOAT-CONTROL", surface, "PASS",
       lambda: with_json(b'{"v":1e308}', lambda d: assert_true(math.isfinite(d["v"]), "control became non-finite")))
record("C101-FRESH-JSON-014-POSITIVE-FLOAT-OVERFLOW", surface, "REJECT",
       lambda: with_json(b'{"v":1e9999}'))
record("C101-FRESH-JSON-015-NEGATIVE-FLOAT-OVERFLOW", surface, "REJECT",
       lambda: with_json(b'{"v":-1e9999}'))
record("C101-FRESH-JSON-016-PLUS-NUMBER", surface, "REJECT", lambda: with_json(b'{"v":+1}'))
record("C101-FRESH-JSON-017-LEADING-ZERO", surface, "REJECT", lambda: with_json(b'{"v":01}'))
record("C101-FRESH-JSON-018-INCOMPLETE-EXPONENT", surface, "REJECT", lambda: with_json(b'{"v":1e}'))
record("C101-FRESH-JSON-019-INTEGER-257-DIGITS", surface, "REJECT",
       lambda: with_json(b'{"v":' + b"7" * 257 + b'}'))
record("C101-FRESH-JSON-020-INTEGER-256-DIGITS-CONTROL", surface, "PASS",
       lambda: with_json(b'{"v":' + b"7" * 256 + b'}'))


template = {
    "record_id": "SYNTHETIC",
    "commit": "a" * 40,
    "path": "safe/file.json",
    "mode": "100644",
    "object_type": "blob",
    "git_blob": "b" * 40,
    "bytes": 1,
    "sha256": "c" * 64,
    "namespace": "SYNTHETIC_TEST_ONLY",
}


def path_case(path: str) -> None:
    candidate.validate_record_spec(dict(template, path=path), "fresh path")


surface = "path_portability_aliases"
record("C101-FRESH-PATH-001-POSIX-CONTROL", surface, "PASS", lambda: path_case("safe/a-b_1.json"))
record("C101-FRESH-PATH-002-NFC-CONTROL", surface, "PASS", lambda: path_case("unicode/évidence/水.json"))
record("C101-FRESH-PATH-003-NFD-CONTROL", surface, "PASS", lambda: path_case("unicode/e\u0301vidence/水.json"))
record("C101-FRESH-PATH-004-WINDOWS-DEVICE-CON", surface, "REJECT", lambda: path_case("safe/CON"))
record("C101-FRESH-PATH-005-WINDOWS-DEVICE-NUL-EXT", surface, "REJECT", lambda: path_case("safe/NUL.json"))
record("C101-FRESH-PATH-006-WINDOWS-DEVICE-AUX", surface, "REJECT", lambda: path_case("AUX/file.json"))
record("C101-FRESH-PATH-007-WINDOWS-DEVICE-COM1", surface, "REJECT", lambda: path_case("safe/COM1"))
record("C101-FRESH-PATH-008-TRAILING-DOT", surface, "REJECT", lambda: path_case("safe/name."))
record("C101-FRESH-PATH-009-TRAILING-SPACE", surface, "REJECT", lambda: path_case("safe/name "))
record("C101-FRESH-PATH-010-ADS-COLON", surface, "REJECT", lambda: path_case("safe/name:stream"))
record("C101-FRESH-PATH-011-C1-NEL-CONTROL", surface, "REJECT", lambda: path_case("safe/name\u0085.json"))
record("C101-FRESH-PATH-012-BIDI-RLO-CONTROL", surface, "REJECT", lambda: path_case("safe/name\u202ejson"))
record("C101-FRESH-PATH-013-DIVISION-SLASH-ALIAS", surface, "REJECT", lambda: path_case("safe\u2215alias.json"))
record("C101-FRESH-PATH-014-FULLWIDTH-BACKSLASH-ALIAS", surface, "REJECT", lambda: path_case("safe\uff3calias.json"))


def normal_git() -> None:
    td, git_dir, good, _ = candidate.make_synthetic_git()
    try:
        out = candidate.git_object_read(git_dir, good, synthetic=True)
        assert_true(out["authority_state"] == "SYNTHETIC_NON_AUTHORITY", "synthetic fixture was promoted")
    finally:
        td.cleanup()


def env_isolation() -> None:
    td, git_dir, good, _ = candidate.make_synthetic_git()
    saved = dict(os.environ)
    try:
        os.environ.update({
            "PATH": "/definitely/not/git",
            "GIT_CONFIG_COUNT": "1",
            "GIT_CONFIG_KEY_0": "alias.cat-file",
            "GIT_CONFIG_VALUE_0": "!exit 97",
            "GIT_OBJECT_DIRECTORY": "/tmp/not-authority",
            "GIT_ALTERNATE_OBJECT_DIRECTORIES": "/tmp/not-authority",
        })
        out = candidate.git_object_read(git_dir, good, synthetic=True)
        assert_true(out["authority_state"] == "SYNTHETIC_NON_AUTHORITY", "caller environment promoted fixture")
    finally:
        os.environ.clear()
        os.environ.update(saved)
        td.cleanup()


def config_hook_control() -> None:
    td, git_dir, good, _ = candidate.make_synthetic_git()
    sentinel = Path(td.name) / "hook-ran"
    hooks = Path(td.name) / "hooks"
    hooks.mkdir()
    hook = hooks / "pre-commit"
    hook.write_text(f"#!/bin/sh\ntouch {sentinel}\nexit 97\n", encoding="utf-8")
    hook.chmod(0o700)
    config = git_dir / "config"
    config.write_text(config.read_text(encoding="utf-8") + f"\n[core]\n\thooksPath = {hooks}\n", encoding="utf-8")
    try:
        candidate.git_object_read(git_dir, good, synthetic=True)
        assert_true(not sentinel.exists(), "repository hook executed")
    finally:
        td.cleanup()


def http_alternates() -> None:
    td, git_dir, good, _ = candidate.make_synthetic_git()
    try:
        info = git_dir / "objects" / "info"
        info.mkdir(parents=True, exist_ok=True)
        (info / "http-alternates").write_text("https://example.invalid/objects\n", encoding="utf-8")
        candidate.git_object_read(git_dir, good, synthetic=True)
    finally:
        td.cleanup()


def config_symlink() -> None:
    td, git_dir, good, _ = candidate.make_synthetic_git()
    external = Path(td.name) / "external-config"
    try:
        (git_dir / "config").rename(external)
        (git_dir / "config").symlink_to(external)
        candidate.git_object_read(git_dir, good, synthetic=True)
    finally:
        td.cleanup()


def loose_shard_symlink() -> None:
    td, git_dir, good, _ = candidate.make_synthetic_git()
    shard = git_dir / "objects" / good["commit"][:2]
    external = Path(td.name) / "external-loose-shard"
    try:
        shard.rename(external)
        shard.symlink_to(external, target_is_directory=True)
        candidate.git_object_read(git_dir, good, synthetic=True)
    finally:
        td.cleanup()


def loose_object_hardlink() -> None:
    td, git_dir, good, _ = candidate.make_synthetic_git()
    object_file = git_dir / "objects" / good["commit"][:2] / good["commit"][2:]
    external = Path(td.name) / "external-hardlink"
    try:
        os.link(object_file, external)
        candidate.git_object_read(git_dir, good, synthetic=True)
    finally:
        td.cleanup()


def postvalidate_objects_substitution(use_symlink: bool) -> None:
    td, git_dir, good, _ = candidate.make_synthetic_git()
    external = Path(td.name) / "replacement-objects"
    backup = Path(td.name) / "validated-objects"
    shutil.copytree(git_dir / "objects", external)
    original = candidate._open_trusted_git
    swapped = False

    def open_then_swap() -> int:
        nonlocal swapped
        fd = original()
        if not swapped:
            (git_dir / "objects").rename(backup)
            if use_symlink:
                (git_dir / "objects").symlink_to(external, target_is_directory=True)
            else:
                external.rename(git_dir / "objects")
            swapped = True
        return fd

    candidate._open_trusted_git = open_then_swap
    try:
        candidate.git_object_read(git_dir, good, synthetic=True)
    finally:
        candidate._open_trusted_git = original
        current = git_dir / "objects"
        if current.is_symlink():
            current.unlink()
        elif current.exists() and backup.exists():
            current.rename(external)
        if backup.exists():
            backup.rename(current)
        td.cleanup()


def trusted_git_descriptor() -> None:
    fd = candidate._open_trusted_git()
    try:
        fst = os.fstat(fd)
        pst = os.stat(candidate.TRUSTED_GIT, follow_symlinks=False)
        assert_true(stat.S_ISREG(fst.st_mode), "trusted Git fd is not regular")
        assert_true((fst.st_dev, fst.st_ino) == (pst.st_dev, pst.st_ino), "trusted Git descriptor identity drift")
    finally:
        os.close(fd)


def caller_authority_rejected() -> None:
    td, git_dir, good, _ = candidate.make_synthetic_git()
    try:
        candidate.git_object_read(git_dir, copy.deepcopy(good), synthetic=False)
    finally:
        td.cleanup()


def synthetic_truthy_non_authority() -> None:
    td, git_dir, good, _ = candidate.make_synthetic_git()
    try:
        out = candidate.git_object_read(git_dir, good, synthetic=1)
        assert_true(out["authority_state"] == "SYNTHETIC_NON_AUTHORITY", "truthy synthetic label promoted")
    finally:
        td.cleanup()


def packed_replace_ref() -> None:
    td, git_dir, good, meta = candidate.make_synthetic_git()
    try:
        env = {
            "PATH": "/usr/local/bin:/usr/bin:/bin",
            "GIT_AUTHOR_NAME": "Project Om Test", "GIT_AUTHOR_EMAIL": "test@example.invalid",
            "GIT_COMMITTER_NAME": "Project Om Test", "GIT_COMMITTER_EMAIL": "test@example.invalid",
            "GIT_AUTHOR_DATE": "2000-01-01T00:00:00Z", "GIT_COMMITTER_DATE": "2000-01-01T00:00:00Z",
        }
        replacement = subprocess.run(
            ["/usr/local/bin/git", f"--git-dir={git_dir}", "commit-tree", meta["tree"]],
            input=b"replacement\n", env=env, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        ).stdout.decode().strip()
        subprocess.run(["/usr/local/bin/git", f"--git-dir={git_dir}", "replace", good["commit"], replacement],
                       check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        subprocess.run(["/usr/local/bin/git", f"--git-dir={git_dir}", "pack-refs", "--all", "--prune"],
                       check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        candidate.git_object_read(git_dir, good, synthetic=True)
    finally:
        td.cleanup()


surface = "git_descriptor_metadata_toctou_authority"
record("C101-FRESH-GIT-001-NORMAL-BARE-CONTROL", surface, "PASS", normal_git)
record("C101-FRESH-GIT-002-CALLER-ENV-CONFIG-ISOLATED", surface, "PASS", env_isolation)
record("C101-FRESH-GIT-003-LOCAL-HOOK-NOT-EXECUTED", surface, "PASS", config_hook_control)
record("C101-FRESH-GIT-004-HTTP-ALTERNATES", surface, "REJECT", http_alternates)
record("C101-FRESH-GIT-005-CONFIG-SYMLINK", surface, "REJECT", config_symlink)
record("C101-FRESH-GIT-006-LOOSE-SHARD-SYMLINK", surface, "REJECT", loose_shard_symlink)
record("C101-FRESH-GIT-007-LOOSE-OBJECT-HARDLINK", surface, "REJECT", loose_object_hardlink)
record("C101-FRESH-GIT-008-POSTVALIDATE-OBJECTS-DIR-SUBSTITUTION", surface, "REJECT",
       lambda: postvalidate_objects_substitution(False))
record("C101-FRESH-GIT-009-POSTVALIDATE-OBJECTS-SYMLINK", surface, "REJECT",
       lambda: postvalidate_objects_substitution(True))
record("C101-FRESH-GIT-010-TRUSTED-EXECUTABLE-DESCRIPTOR", surface, "PASS", trusted_git_descriptor)
record("C101-FRESH-GIT-011-CALLER-SELECTED-AUTHORITY-LABEL", surface, "REJECT", caller_authority_rejected)
record("C101-FRESH-GIT-012-SYNTHETIC-NONAUTHORITY-CONTROL", surface, "PASS", normal_git)
record("C101-FRESH-GIT-013-TRUTHY-SYNTHETIC-NONAUTHORITY", surface, "PASS", synthetic_truthy_non_authority)
record("C101-FRESH-GIT-014-PACKED-REPLACE-REF", surface, "REJECT", packed_replace_ref)


def missing_json() -> None:
    with tempfile.TemporaryDirectory(prefix="om-c101-missing-") as td:
        candidate.load_json(Path(td) / "absent.json")


def directory_json() -> None:
    with tempfile.TemporaryDirectory(prefix="om-c101-directory-") as td:
        path = Path(td) / "input.json"
        path.mkdir()
        candidate.load_json(path)


def deterministic_ordering() -> None:
    diagnostics = []
    for _ in range(12):
        try:
            candidate.obj({"z": 1, "a": 2, "m": 3}, {"expected"}, "ordering")
        except candidate.ContractError as exc:
            diagnostics.append(str(exc))
    assert_true(len(set(diagnostics)) == 1, "schema diagnostics are nondeterministic")
    assert_true(diagnostics[0].endswith("unknown=['a', 'm', 'z']"), "unknown keys are not sorted")


def fd_cleanup() -> None:
    before = candidate.fd_count()
    for _ in range(20):
        normal_git()
    for _ in range(100):
        with_json(b'{"v":[0,1,2]}')
    after = candidate.fd_count()
    assert_true(before < 0 or after == before, f"descriptor drift before={before} after={after}")


surface = "typing_determinism_cleanup"
record("C101-FRESH-ERR-001-MISSING-JSON-TYPED", surface, "REJECT", missing_json)
record("C101-FRESH-ERR-002-DIRECTORY-JSON-TYPED", surface, "REJECT", directory_json)
record("C101-FRESH-DET-001-SORTED-DIAGNOSTIC-CONTROL", surface, "PASS", deterministic_ordering)
record("C101-FRESH-RES-001-FD-CLEANUP-CONTROL", surface, "PASS", fd_cleanup)


expected_total = CASES["expected_total"]
assert len(results) == expected_total, (len(results), expected_total)
unsafe = sum(row["expected"] == "REJECT" and row["observed"] == "PASS" for row in results)
false_rejects = sum(row["expected"] == "PASS" and row["observed"] != "PASS" for row in results)
untyped = sum(row["observed"] == "ERROR_UNTYPED" for row in results)
matched = sum(bool(row["matched"]) for row in results)
fd_before = candidate.fd_count()
fd_after = candidate.fd_count()
blockers = [
    {
        "finding_id": f"C101-SAF-V6-{number:03d}",
        "case_id": row["case_id"],
        "observed": row["observed"],
        "expected": row["expected"],
        "diagnostic": row["diagnostic"],
    }
    for number, row in enumerate((row for row in results if not row["matched"]), 1)
]
receipt = {
    "schema_version": "project-om.cycle101-independent-fresh-receipt.v1",
    "candidate_id": "C103-AUTHORITY-JOIN-V7",
    "target_commit": "a05ac6dc769885ff91b111b51978efa2e7f43377",
    "matrix_identity": {
        "cases_sha256": hashlib.sha256((ROOT / "cycle101-fresh-cases.json").read_bytes()).hexdigest(),
        "harness_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    },
    "limits": {
        "json_max_bytes": candidate.JSON_MAX_BYTES,
        "json_max_depth": candidate.JSON_MAX_DEPTH,
        "json_max_nodes": candidate.JSON_MAX_NODES,
        "json_max_container_width": candidate.JSON_MAX_CONTAINER_WIDTH,
        "git_timeout_seconds": 5,
    },
    "case_summary": {
        "total": len(results),
        "matched": matched,
        "unsafe_accepts": unsafe,
        "false_rejects": false_rejects,
        "untyped_errors": untyped,
        "fd_before": fd_before,
        "fd_after": fd_after,
        "fd_delta": fd_after - fd_before if fd_before >= 0 and fd_after >= 0 else None,
    },
    "results": results,
    "blockers": blockers,
    "retained_gates": CASES["authority_boundary"],
    "external_source_bodies_used": 0,
    "raw_publication_or_promotions": 0,
    "verdict": "PASS_BOUNDED_CONFORMANCE" if not blockers and unsafe == false_rejects == untyped == 0 else "REJECT_BLOCKERS_PRESERVED",
    "limitation": "A numerical pass would establish only bounded local data-contract conformance, not scientific validity, repository/publisher authority, system security, physical feasibility, or release certification."
}
sys.stdout.write(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
raise SystemExit(0 if receipt["verdict"] == "PASS_BOUNDED_CONFORMANCE" else 1)

