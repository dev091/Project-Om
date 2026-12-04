#!/usr/bin/env python3
"""Local replay of the independently supplied Cycle99 67-case matrix on v5.

Synthetic Git repositories exercise parser/path/object mechanics only.  They
never authenticate a source body or authorize a mapping, publication, or gate.
"""

from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
import socket
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Callable

TARGET = Path("/workspace/scratch/54c3adaf339c/cycle100_authority_join_v5")
spec = importlib.util.spec_from_file_location("candidate_v5", TARGET / "validate_authority_join_v5.py")
if spec is None or spec.loader is None:
    raise RuntimeError("candidate module unavailable")
candidate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(candidate)

STATE = "AUTHORITY_UNAVAILABLE"


def loaded(name: str) -> dict[str, Any]:
    return json.loads((TARGET / name).read_text("utf-8"))


BASE = {
    "index": loaded("repository-authority-index.v5.json"),
    "authority": loaded("authority-join.v5.json"),
    "rights": loaded("rights-matrix.v5.json"),
}

results: list[dict[str, Any]] = []
platform_limits: list[str] = []


def record(case_id: str, expected: str, fn: Callable[[], None]) -> None:
    observed = "PASS"
    diagnostic = None
    try:
        fn()
    except candidate.ContractError as exc:
        observed = "REJECT"
        diagnostic = str(exc)
    except Exception as exc:  # deliberately distinguish untyped escapes
        observed = "ERROR_UNTYPED"
        diagnostic = f"{type(exc).__name__}: {exc}"
    results.append({
        "case_id": case_id,
        "expected": expected,
        "observed": observed,
        "matched": observed == expected,
        "diagnostic": diagnostic,
    })


def bundle(case_id: str, expected: str, mutate: Callable[[dict[str, Any]], None]) -> None:
    def run() -> None:
        value = copy.deepcopy(BASE)
        mutate(value)
        candidate.validate_bundle(value, STATE)
    record(case_id, expected, run)


def json_case(case_id: str, data: bytes, validate: Callable[[Any], None]) -> None:
    def run() -> None:
        with tempfile.TemporaryDirectory(prefix="om-c99-safe-json-") as td:
            path = Path(td) / "input.json"
            path.write_bytes(data)
            validate(candidate.load_json(path))
    record(case_id, "REJECT", run)


def git_env() -> dict[str, str]:
    env = dict(os.environ)
    env.update({
        "GIT_AUTHOR_NAME": "Project Om Safety",
        "GIT_AUTHOR_EMAIL": "safety@example.invalid",
        "GIT_COMMITTER_NAME": "Project Om Safety",
        "GIT_COMMITTER_EMAIL": "safety@example.invalid",
        "GIT_AUTHOR_DATE": "2000-01-01T00:00:00Z",
        "GIT_COMMITTER_DATE": "2000-01-01T00:00:00Z",
    })
    return env


def make_path_repo(path_text: str) -> tuple[tempfile.TemporaryDirectory[str], Path, dict[str, Any]]:
    td = tempfile.TemporaryDirectory(prefix="om-c99-safe-path-")
    repo = Path(td.name) / "repo"
    subprocess.run(["git", "init", "-q", str(repo)], check=True, capture_output=True)
    path = repo / path_text
    path.parent.mkdir(parents=True, exist_ok=True)
    data = b'{"synthetic":true,"authority":false}\n'
    path.write_bytes(data)
    subprocess.run(["git", "-C", str(repo), "add", "--", path_text], check=True,
                   env=git_env(), capture_output=True)
    subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", "fixture"], check=True,
                   env=git_env(), capture_output=True)
    commit = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], check=True,
                            capture_output=True, text=True).stdout.strip()
    oid = subprocess.run(["git", "-C", str(repo), "rev-parse", f"HEAD:{path_text}"], check=True,
                         capture_output=True, text=True).stdout.strip()
    row = {
        "record_id": "SYNTHETIC", "commit": commit, "path": path_text,
        "mode": "100644", "object_type": "blob", "git_blob": oid,
        "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
        "namespace": "SYNTHETIC_TEST_ONLY",
    }
    return td, repo / ".git", row


def path_case(case_id: str, expected: str, path_text: str) -> None:
    def run() -> None:
        td, git_dir, row = make_path_repo(path_text)
        try:
            state = candidate.git_object_read(git_dir, row, synthetic=True)
            if state["authority_state"] != "SYNTHETIC_NON_AUTHORITY":
                raise candidate.ContractError("synthetic mechanics mislabeled")
        finally:
            td.cleanup()
    record(case_id, expected, run)


def replacement_case() -> None:
    td, git_dir, row, meta = candidate.make_synthetic_git()
    try:
        tree = meta["tree"]
        replacement = subprocess.run(
            ["git", f"--git-dir={git_dir}", "commit-tree", tree],
            input=b"replacement commit with identical tree\n", env=git_env(), check=True,
            capture_output=True).stdout.decode().strip()
        subprocess.run(
            ["git", f"--git-dir={git_dir}", "replace", row["commit"], replacement],
            check=True, capture_output=True)
        candidate.git_object_read(git_dir, row, synthetic=True)
    finally:
        td.cleanup()


def parent_symlink_gitdir() -> None:
    td, git_dir, row, _ = candidate.make_synthetic_git()
    try:
        alias_root = Path(td.name) / "alias-root"
        alias_root.symlink_to(Path(td.name), target_is_directory=True)
        candidate.git_object_read(alias_root / git_dir.relative_to(td.name), row, synthetic=True)
    finally:
        td.cleanup()


# Independent positive controls.
bundle("FRESH-CTRL-001-BASELINE", "PASS", lambda value: None)
bundle("FRESH-CTRL-002-ORDER-INDEPENDENT", "PASS", lambda value: (
    value["index"]["repository_objects"].reverse(),
    value["authority"]["canonical_sources"].reverse(),
    value["authority"]["opaque_body_slots"].reverse(),
    value["authority"]["actual_mappings"].reverse(),
    value["rights"]["official_evidence"].reverse(),
    value["rights"]["source_rights"].reverse(),
))
record("FRESH-CTRL-003-LOWER-HEX", "PASS", lambda: candidate.exact_lower_hex("a1" * 20, 40, "commit"))
path_case("FRESH-CTRL-004-NESTED-PATH", "PASS", "nested/fixture.json")
path_case("FRESH-CTRL-005-UNICODE-PATH", "PASS", "unicode/évidence.json")
path_case("FRESH-CTRL-006-NONDRIVE-COLON", "PASS", "dir:part/fixture.json")
path_case("FRESH-CTRL-007-DIGIT-COLON", "PASS", "1:/fixture.json")

# Closed schema and gate contradiction checks.
gate_mutations = [
    ("ACCEPTED-MAPPING-COUNT", lambda x: x["authority"]["gate_state"].update(accepted_mappings="1/4")),
    ("BODY-AUTH-COUNT", lambda x: x["authority"]["gate_state"].update(source_bodies_authenticated="1/4")),
    ("RAW-PUBLISHED", lambda x: x["authority"]["gate_state"].update(raw_bodies_published=1)),
    ("PROMOTION", lambda x: x["authority"]["gate_state"].update(gate_promotions=1)),
    ("PHASE-COMPLETE", lambda x: x["authority"]["gate_state"].update(phase1="COMPLETE")),
    ("PUBLISHABLE", lambda x: x["rights"]["gate_state"].update(publishable_full_bodies="1/4")),
    ("RIGHTS-RAW", lambda x: x["rights"]["gate_state"].update(raw_bodies_published=1)),
    ("LEGAL-CLAIM", lambda x: x["rights"]["gate_state"].update(legal_advice_claimed=True)),
    ("BODY-PRESENT", lambda x: x["authority"]["opaque_body_slots"][0].update(body_evidence_present=True)),
    ("MAPPING-SOURCE", lambda x: x["authority"]["actual_mappings"][0].update(source_id="SRC-WAT-001")),
    ("INDEX-SHARED", lambda x: x["index"]["approved_shared_key_records"].append({"body_id": "SB-001"})),
    ("INDEX-SECOND-PATH", lambda x: x["index"]["publisher_authenticated_second_paths"].append({"source_id": "SRC-WAT-001"})),
    ("INDEX-RIGHTS", lambda x: x["index"]["rights_permissions"].append({"source_id": "SRC-WAT-001"})),
    ("UNKNOWN-NESTED", lambda x: x["authority"]["actual_mappings"][0].update(caller_authenticated=True)),
    ("BOOL-AS-INT", lambda x: x["authority"]["gate_state"].update(raw_bodies_published=False)),
    ("FLOAT-AS-INT", lambda x: x["rights"]["gate_state"].update(raw_bodies_published=0.0)),
]
for number, (label, mutation) in enumerate(gate_mutations, 1):
    bundle(f"FRESH-GATE-{number:03d}-{label}", "REJECT", mutation)

# Parser behavior: duplicate names at several depths, malformed inputs, and
# resource-shape pressure.  Every failure must emerge as a typed rejection.
index_text = (TARGET / "repository-authority-index.v5.json").read_text("utf-8")
authority_text = (TARGET / "authority-join.v5.json").read_text("utf-8")
rights_text = (TARGET / "rights-matrix.v5.json").read_text("utf-8")
json_case("FRESH-PARSER-001-DUPLICATE-ESCAPED-KEY",
          index_text.replace('"owner": "PROJECT_OM_VERIFIER"',
                             '"\\u006fwner": "CALLER", "owner": "PROJECT_OM_VERIFIER"', 1).encode(),
          lambda value: candidate.validate_index(value, STATE))
json_case("FRESH-PARSER-002-DUPLICATE-DEEP-SOURCE",
          authority_text.replace('"source_id": "SRC-WAT-001"',
                                 '"source_id": "SRC-WAT-999", "source_id": "SRC-WAT-001"', 1).encode(),
          lambda value: candidate.validate_authority(value, STATE))
json_case("FRESH-PARSER-003-DUPLICATE-DEEP-EVIDENCE",
          rights_text.replace('"evidence_id": "NIST-EV-C96-001"',
                              '"evidence_id": "CALLER", "evidence_id": "NIST-EV-C96-001"', 1).encode(),
          lambda value: candidate.validate_rights(value, STATE))
json_case("FRESH-PARSER-004-TRAILING-DATA", index_text.encode() + b"x",
          lambda value: candidate.validate_index(value, STATE))
json_case("FRESH-PARSER-005-BOM", b"\xef\xbb\xbf" + index_text.encode(),
          lambda value: candidate.validate_index(value, STATE))
json_case("FRESH-PARSER-006-INVALID-UTF8", b"\xff{}",
          lambda value: candidate.validate_index(value, STATE))
json_case("FRESH-PARSER-007-TOP-LIST", b"[]",
          lambda value: candidate.validate_index(value, STATE))
json_case("FRESH-PARSER-008-TOP-NULL", b"null",
          lambda value: candidate.validate_index(value, STATE))
json_case("FRESH-PARSER-009-DEEP-NESTING", ("[" * 20000 + "0" + "]" * 20000).encode(),
          lambda value: None)
bundle("FRESH-SCHEMA-001-MIXED-UNKNOWN-KEYS", "REJECT",
       lambda value: value["authority"].update({1: "x", "unknown": "y"}))

# Hex identity variants.
hex_cases = [
    ("UPPER", "A" * 40, 40), ("NONHEX", "g" * 40, 40),
    ("FULLWIDTH", "ａ" * 40, 40), ("GREEK", "α" * 40, 40),
    ("ZERO-WIDTH", "a" * 20 + "\u200b" + "a" * 19, 40),
    ("LEADING-SPACE", " " + "a" * 39, 40),
    ("TRAILING-NEWLINE", "a" * 39 + "\n", 40),
    ("SHA-UPPER", "A" * 64, 64), ("SHA-NONHEX", "z" * 64, 64),
]
for number, (label, value, length) in enumerate(hex_cases, 1):
    record(f"FRESH-HEX-{number:03d}-{label}", "REJECT",
           lambda value=value, length=length: candidate.exact_lower_hex(value, length, "identity"))
record("FRESH-HEX-010-BOOL", "REJECT", lambda: candidate.exact_lower_hex(False, 40, "identity"))
record("FRESH-HEX-011-BYTES", "REJECT", lambda: candidate.exact_lower_hex(b"a" * 40, 40, "identity"))

# Repository-relative path and control-character variants.
for number, (label, path_text) in enumerate([
    ("NEWLINE", "control/new\nline.json"),
    ("TAB", "control/tab\tname.json"),
    ("CARRIAGE-RETURN", "control/cr\rname.json"),
    ("DEL", "control/del\x7fname.json"),
], 1):
    path_case(f"FRESH-PATH-{number:03d}-{label}", "REJECT", path_text)

record("FRESH-PATH-005-NUL", "REJECT", lambda: candidate.validate_record_spec({
    "record_id": "S", "commit": "a" * 40, "path": "a\x00b", "mode": "100644",
    "object_type": "blob", "git_blob": "b" * 40, "bytes": 1,
    "sha256": "c" * 64, "namespace": "S"}, "spec"))
for number, path_text in enumerate(["/a", "./a", "../a", "a//b", "a/./b", "a/../b", "C:/a", "c:/a", "C:\\a"], 6):
    record(f"FRESH-PATH-{number:03d}-NONCANONICAL", "REJECT",
           lambda path_text=path_text: candidate.validate_record_spec({
               "record_id": "S", "commit": "a" * 40, "path": path_text, "mode": "100644",
               "object_type": "blob", "git_blob": "b" * 40, "bytes": 1,
               "sha256": "c" * 64, "namespace": "S"}, "spec"))

# Exact-revision ambiguity and link boundary checks.
record("FRESH-GIT-001-REPLACE-REF-IDENTICAL-TREE", "REJECT", replacement_case)
record("FRESH-GIT-002-PARENT-SYMLINK-GITDIR", "REJECT", parent_symlink_gitdir)

with tempfile.TemporaryDirectory(prefix="om-c99-safe-kinds-") as td:
    root = Path(td)
    regular = root / "regular"; regular.write_bytes(b"non-authority")
    single = root / "single"; single.write_bytes(b"non-authority")
    symlink = root / "symlink"; symlink.symlink_to(regular)
    hardlink = root / "hardlink"; os.link(regular, hardlink)
    fifo = root / "fifo"; os.mkfifo(fifo)
    directory = root / "directory"; directory.mkdir()
    paths = [("SYMLINK", symlink), ("HARDLINK", hardlink), ("FIFO", fifo),
             ("DEVICE", Path("/dev/null")), ("REGULAR", single),
             ("DIRECTORY", directory), ("ABSENT", root / "absent")]
    sock = None
    try:
        sock_path = root / "socket"
        sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        sock.bind(str(sock_path))
        paths.append(("SOCKET", sock_path))
    except PermissionError:
        platform_limits.append("Unix-domain socket creation denied; socket-kind case omitted.")
    for number, (label, path) in enumerate(paths, 1):
        record(f"FRESH-KIND-{number:03d}-{label}", "REJECT",
               lambda path=path: candidate.reject_local_authority_candidate(path))
    if sock is not None:
        sock.close()

before = candidate.fd_count()
for _ in range(128):
    candidate.validate_bundle(copy.deepcopy(BASE), STATE)
after = candidate.fd_count()

unsafe = sum(x["expected"] == "REJECT" and x["observed"] == "PASS" for x in results)
false_rejects = sum(x["expected"] == "PASS" and x["observed"] != "PASS" for x in results)
untyped = sum(x["observed"] == "ERROR_UNTYPED" for x in results)
findings: list[dict[str, Any]] = []

control_path_failures = [x["case_id"] for x in results if x["case_id"].startswith("FRESH-PATH-00") and not x["matched"]]
if control_path_failures:
    findings.append({
        "finding_id": "C99-SAF-V4-001", "severity": "BLOCKER",
        "summary": "Control characters remain accepted in purported canonical repository-relative paths.",
        "affected_cases": control_path_failures,
    })
for finding_id, case_id, summary in [
    ("C99-SAF-V4-002", "FRESH-GIT-001-REPLACE-REF-IDENTICAL-TREE",
     "Git replacement refs can redirect the fixed commit while preserving the expected tree/blob, so exact commit-object identity is not established."),
    ("C99-SAF-V4-003", "FRESH-GIT-002-PARENT-SYMLINK-GITDIR",
     "A symlink in a Git-directory parent is accepted although the boundary is described as fixed and non-symlink."),
    ("C99-SAF-V4-004", "FRESH-PARSER-009-DEEP-NESTING",
     "Excessive JSON nesting escapes as an untyped RecursionError instead of a typed contract rejection."),
    ("C99-SAF-V4-005", "FRESH-SCHEMA-001-MIXED-UNKNOWN-KEYS",
     "Mixed-type unknown mapping keys escape closed-schema validation as an untyped TypeError."),
]:
    row = next(x for x in results if x["case_id"] == case_id)
    if not row["matched"]:
        findings.append({"finding_id": finding_id, "severity": "BLOCKER", "summary": summary,
                         "affected_cases": [case_id]})

receipt = {
    "schema_version": "project-om.retained-cycle99-fresh67-replay.v1",
    "candidate_id": "C100-AUTHORITY-JOIN-V5",
    "review_independence": "NOT_INDEPENDENT_LOCAL_REMEDIATION_REPLAY_ONLY",
    "source_safety_head": "710574101b8d285452fa31ebdcdf68d918468868",
    "source_safety_manifest_blob": "cff6b29e88764d36329c3cd4d561232f9e2be106",
    "total": len(results), "matched": sum(x["matched"] for x in results),
    "unsafe_accepts": unsafe, "false_rejects": false_rejects,
    "untyped_errors": untyped, "fd_before": before, "fd_after": after,
    "fd_delta": after - before if before >= 0 and after >= 0 else None,
    "results": results, "findings": findings, "platform_limits": platform_limits,
    "retained_gates": {
        "accepted_mappings": "0/4", "source_bodies_authenticated": "0/4",
        "publishable_full_bodies": "0/4", "raw_bodies_published": 0,
        "gate_promotions": 0, "phase1": "IN_PROGRESS",
        "v1_v2_v3_rejections_changed": 0,
    },
    "verdict": "PASS_RETAINED_MATRIX_LOCAL_ONLY" if not findings and unsafe == false_rejects == untyped == 0 else "FAIL_PRESERVED",
}
print(json.dumps(receipt, indent=2, sort_keys=True))
raise SystemExit(0 if receipt["verdict"] == "PASS_RETAINED_MATRIX_LOCAL_ONLY" else 1)

