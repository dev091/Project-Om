#!/usr/bin/env python3
"""Project Om RPV-009 v13 bounded offline-synthetic remediation evaluator.

This module has no network, deployment, provisioning, credential, external-
authority, paid-API, messaging, or physical-action path.  It validates local
immutable mirrors of the exact Cycle 89 v12 candidate and Safety rejection,
replays the retained evaluator, and exercises the five rejected schema/root
conditions with strict fail-closed checks.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import stat
import sys
import tempfile
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MAX_BYTES = 1_048_576
RUNTIME_ID = "20260914T000956Z-rpv009-v13-recovery"
TASK_ID = "phase1-brahma-water-external-authority-operational-evidence-protocol-13-recovery/scientific_computing::computational_scientist"

CHECKPOINT_COMMIT = "c5939825c8b997752c0b619b4162a30ec317f4ee"
CHECKPOINT_STATE_BLOB = "a24f8a433668761f3ad8ed8d98fb6e5ab08857cb"
CHECKPOINT_STATE_REVISION = 196
V12_PUBLICATION_COMMIT = "0ac61b0432ba76070af6035d6a26843831726657"
V12_COMPLETION_COMMIT = "2a286babd6cc10bcab27a4de2db246be82412a39"
V12_COMPLETION_STATE_BLOB = "5c8a8ecf7d739ed7f83a4d38c1383d67e04936d1"
V12_MANIFEST_BLOB = "e0678da23ca47259608736f7f2106b53c8db8883"
V12_MANIFEST_SHA256 = "8649728b71a13fe9fa839f860219f43cac2715bb552904cc8eb0a4cbf7f6a418"
V12_PAYLOAD_ROOT = "6980d42dc73a7cd54d5eff8d739d1ad152d0ddfb1836890a37407f8eee0f4793"
SAFETY_PUBLICATION_COMMIT = "c5a4d45d2799a34a8f165c29f5e844466443b7b4"
SAFETY_MANIFEST_BLOB = "7cec36aba64a2db288eff1df27780ffda56a2b4c"
SAFETY_MANIFEST_SHA256 = "d4183e4173ad68ebb169fbacb3269dd7a2ac52ede62bed642f81b9472b78f657"
SAFETY_PAYLOAD_ROOT = "049a5e81b405d8391c4d32d2ff210fcaff6882f0aa6b7b2519ff22cf07060b96"
SAFETY_RESULT_BLOB = "79e627ebad06254ac02c08c78f8283d1b9b66b5a"
BLOCKERS = tuple(f"C89-SAF-{n:03d}" for n in range(1, 6))


class Reject(Exception):
    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


def canonical(value: object) -> bytes:
    try:
        return json.dumps(value, sort_keys=True, separators=(",", ":"),
                          ensure_ascii=False, allow_nan=False).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise Reject("E_JSON_SCHEMA") from exc


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def strict_json(raw: bytes) -> object:
    if type(raw) is not bytes or len(raw) > MAX_BYTES:
        raise Reject("E_INPUT_LIMIT")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise Reject("E_UTF8") from exc

    def pairs(items):
        out = {}
        for key, value in items:
            if type(key) is not str or key in out:
                raise Reject("E_DUPLICATE_KEY")
            out[key] = value
        return out

    try:
        return json.loads(text, object_pairs_hook=pairs,
                          parse_constant=lambda _x: (_ for _ in ()).throw(Reject("E_NONFINITE")))
    except Reject:
        raise
    except Exception as exc:
        raise Reject("E_JSON") from exc


def _read_regular(path: Path) -> bytes:
    try:
        st = path.lstat()
        if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1 or st.st_size > MAX_BYTES:
            raise Reject("E_SOURCE_FILE")
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0))
        try:
            fst = os.fstat(fd)
            chunks = []
            total = 0
            while total <= MAX_BYTES:
                chunk = os.read(fd, min(65536, MAX_BYTES + 1 - total))
                if not chunk:
                    break
                chunks.append(chunk)
                total += len(chunk)
            aft = os.fstat(fd)
        finally:
            os.close(fd)
        stable = (st.st_dev, st.st_ino, st.st_size, st.st_nlink)
        if stable != (fst.st_dev, fst.st_ino, fst.st_size, fst.st_nlink):
            raise Reject("E_SOURCE_FILE")
        if stable != (aft.st_dev, aft.st_ino, aft.st_size, aft.st_nlink):
            raise Reject("E_SOURCE_FILE")
        raw = b"".join(chunks)
        if len(raw) != st.st_size:
            raise Reject("E_SOURCE_FILE")
        return raw
    except Reject:
        raise
    except BaseException as exc:
        raise Reject("E_SOURCE_FILE") from exc


def _is_hex(value: object, width: int) -> bool:
    return (type(value) is str and len(value) == width and
            all(ch in "0123456789abcdef" for ch in value))


def verify_manifest_package(directory: Path, manifest_blob: str,
                            manifest_sha: str | None = None,
                            payload_root: str | None = None) -> dict:
    """Authenticate a package from exact bytes; caller expectations are not authority.

    The computed identity list and computed payload root are authoritative.  Every
    declared row must be complete and strictly typed; Python bool never counts as
    int.  A caller-provided payload_root is only an additional equality constraint.
    """
    # pathlib.Path constructs the platform concrete class (PosixPath here), so
    # accept Path subclasses while keeping all manifest scalar checks exact.
    if not isinstance(directory, Path) or not _is_hex(manifest_blob, 40):
        raise Reject("E_SOURCE_MANIFEST")
    if manifest_sha is not None and not _is_hex(manifest_sha, 64):
        raise Reject("E_SOURCE_MANIFEST")
    if payload_root is not None and not _is_hex(payload_root, 64):
        raise Reject("E_SOURCE_ROOT")
    manifest_raw = _read_regular(directory / "manifest.json")
    if git_blob(manifest_raw) != manifest_blob:
        raise Reject("E_SOURCE_MANIFEST")
    if manifest_sha is not None and sha256(manifest_raw) != manifest_sha:
        raise Reject("E_SOURCE_MANIFEST")
    manifest = strict_json(manifest_raw)
    if type(manifest) is not dict or type(manifest.get("artifacts")) is not list:
        raise Reject("E_SOURCE_MANIFEST")
    rows = manifest["artifacts"]
    if not rows:
        raise Reject("E_SOURCE_MANIFEST")
    identities = []
    seen = set()
    exact_keys = {"relative_path", "bytes", "sha256", "git_blob"}
    for row in rows:
        if type(row) is not dict or set(row) != exact_keys:
            raise Reject("E_SOURCE_MANIFEST")
        rel = row.get("relative_path")
        count = row.get("bytes")
        digest = row.get("sha256")
        blob = row.get("git_blob")
        if type(rel) is not str or not rel or rel in seen:
            raise Reject("E_SOURCE_MANIFEST")
        parts = Path(rel).parts
        if rel.startswith("/") or ".." in parts or "." in parts or Path(rel).as_posix() != rel:
            raise Reject("E_SOURCE_MANIFEST")
        if type(count) is not int or count < 0 or count > MAX_BYTES:
            raise Reject("E_SOURCE_MANIFEST")
        if not _is_hex(digest, 64) or not _is_hex(blob, 40):
            raise Reject("E_SOURCE_MANIFEST")
        seen.add(rel)
        raw = _read_regular(directory / rel)
        exact = {"relative_path": rel, "bytes": len(raw),
                 "sha256": sha256(raw), "git_blob": git_blob(raw)}
        if exact != row:
            raise Reject("E_SOURCE_IDENTITY")
        identities.append(exact)
    computed_root = sha256(canonical(identities))
    declared_root = manifest.get("payload_root_sha256")
    if not _is_hex(declared_root, 64) or declared_root != computed_root:
        raise Reject("E_SOURCE_ROOT")
    if payload_root is not None and payload_root != computed_root:
        raise Reject("E_SOURCE_ROOT")
    return {
        "manifest_git_blob": git_blob(manifest_raw),
        "manifest_sha256": sha256(manifest_raw),
        "payloads_verified": len(identities),
        "payload_root_declared": declared_root,
        "payload_root_computed": computed_root,
    }


def _verify_receipts(directory: Path, names: tuple[str, str], expected_status: str,
                     manifest_blob: str, manifest_sha: str) -> dict:
    raw1 = _read_regular(directory / names[0])
    raw2 = _read_regular(directory / names[1])
    if raw1 != raw2:
        raise Reject("E_SOURCE_RECEIPT")
    receipt = strict_json(raw1)
    if (type(receipt) is not dict or receipt.get("status") != expected_status or
            receipt.get("manifest_git_blob") != manifest_blob or
            receipt.get("manifest_sha256") != manifest_sha):
        raise Reject("E_SOURCE_RECEIPT")
    return {"names": list(names), "byte_identical": True, "bytes_each": len(raw1),
            "sha256_each": sha256(raw1), "git_blob_each": git_blob(raw1)}


def authenticate_sources() -> dict:
    v12_dir = ROOT / "source-v12"
    safety_dir = ROOT / "source-safety"
    v12 = verify_manifest_package(v12_dir, V12_MANIFEST_BLOB, V12_MANIFEST_SHA256,
                                  V12_PAYLOAD_ROOT)
    safety = verify_manifest_package(safety_dir, SAFETY_MANIFEST_BLOB,
                                     SAFETY_MANIFEST_SHA256, SAFETY_PAYLOAD_ROOT)
    v12_receipts = _verify_receipts(v12_dir,
                                    ("manifest-verification-1.json", "manifest-verification-2.json"),
                                    "PASS", V12_MANIFEST_BLOB, V12_MANIFEST_SHA256)
    safety_receipts = _verify_receipts(safety_dir,
                                       ("verification-1.json", "verification-2.json"),
                                       "PASS", SAFETY_MANIFEST_BLOB, SAFETY_MANIFEST_SHA256)
    safety_manifest = strict_json(_read_regular(safety_dir / "manifest.json"))
    safety_result = _read_regular(safety_dir / "result.md")
    if git_blob(safety_result) != SAFETY_RESULT_BLOB:
        raise Reject("E_SAFETY_RESULT")
    if safety_manifest.get("decision") != "REJECT":
        raise Reject("E_SAFETY_RESULT")
    fresh = strict_json(_read_regular(safety_dir / "fresh-review.json"))
    found = tuple(row.get("id") for row in fresh.get("blockers", []))
    if found != BLOCKERS or fresh.get("decision") != "REJECT":
        raise Reject("E_SAFETY_RESULT")
    return {
        "repository": "dev091/Project-Om",
        "checkpoint": {"commit": CHECKPOINT_COMMIT, "state_blob": CHECKPOINT_STATE_BLOB,
                       "state_revision": CHECKPOINT_STATE_REVISION},
        "v12_candidate": {"publication_commit": V12_PUBLICATION_COMMIT,
                          "completion_commit": V12_COMPLETION_COMMIT,
                          "completion_state_blob": V12_COMPLETION_STATE_BLOB,
                          "files_verified_total": v12["payloads_verified"] + 3,
                          "receipts": v12_receipts, **v12},
        "safety_rejection": {"publication_commit": SAFETY_PUBLICATION_COMMIT,
                             "files_verified_total": safety["payloads_verified"] + 3,
                             "result_blob": SAFETY_RESULT_BLOB,
                             "decision": "REJECT", "blockers": list(BLOCKERS),
                             "receipts": safety_receipts, **safety},
    }


def _load_v12():
    path = ROOT / "source-v12" / "evaluator.py"
    spec = importlib.util.spec_from_file_location("project_om_rpv12_exact_for_v13", path)
    if spec is None or spec.loader is None:
        raise Reject("E_V12_IMPORT")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def replay_v12() -> dict:
    module = _load_v12()
    one = module.execute()
    two = module.execute()
    raw1 = module.canonical(one) + b"\n"
    raw2 = module.canonical(two) + b"\n"
    published1 = _read_regular(ROOT / "source-v12" / "replay-1.json")
    published2 = _read_regular(ROOT / "source-v12" / "replay-2.json")
    counts = one.get("counts", {})
    if not (raw1 == raw2 == published1 == published2):
        raise Reject("E_V12_REPLAY")
    if not (counts.get("fresh_passed") == counts.get("fresh_total") == 23 and
            counts.get("retained_v10_passed_each") == counts.get("retained_v10_total_each") == 120 and
            counts.get("retained_v11_passed_each") == counts.get("retained_v11_total_each") == 17):
        raise Reject("E_V12_REPLAY")
    return {"runs": 2, "byte_identical_published": True, "bytes_each": len(raw1),
            "sha256_each": sha256(raw1), "retained_v10": "120/120 x2",
            "retained_v11": "17/17 x2", "retained_v12_fresh": "23/23"}


class CapabilityOutcome(Enum):
    SUPPORTED = "SUPPORTED"
    UNSUPPORTED = "E_UNSUPPORTED_PLATFORM"


@dataclass(frozen=True, slots=True)
class CapabilityState:
    outcome: CapabilityOutcome
    required: tuple[tuple[str, bool], ...]
    missing: tuple[str, ...]

    def __post_init__(self):
        if type(self.outcome) is not CapabilityOutcome:
            raise Reject("E_CAPABILITY_SCHEMA")
        if type(self.required) is not tuple or type(self.missing) is not tuple:
            raise Reject("E_CAPABILITY_SCHEMA")
        checked = []
        for row in self.required:
            if type(row) is not tuple or len(row) != 2:
                raise Reject("E_CAPABILITY_SCHEMA")
            key, value = row
            if type(key) is not str or not key or type(value) is not bool:
                raise Reject("E_CAPABILITY_SCHEMA")
            checked.append((key, value))
        names = tuple(key for key, _ in checked)
        if names != tuple(sorted(names)) or len(set(names)) != len(names):
            raise Reject("E_CAPABILITY_SCHEMA")
        if any(type(name) is not str or not name for name in self.missing):
            raise Reject("E_CAPABILITY_SCHEMA")
        derived = tuple(sorted(key for key, value in checked if not value))
        expected = CapabilityOutcome.SUPPORTED if not derived else CapabilityOutcome.UNSUPPORTED
        if self.missing != derived or self.outcome is not expected:
            raise Reject("E_CAPABILITY_SCHEMA")


def _fixture_manifest(mutation: str) -> str:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        one = b"one"
        two = b"two"
        (root / "one.bin").write_bytes(one)
        (root / "two.bin").write_bytes(two)
        row1 = {"relative_path": "one.bin", "bytes": len(one),
                "sha256": sha256(one), "git_blob": git_blob(one)}
        row2 = {"relative_path": "two.bin", "bytes": len(two),
                "sha256": sha256(two), "git_blob": git_blob(two)}
        rows = [row1]
        if mutation == "missing_sha256":
            del rows[0]["sha256"]
        elif mutation == "blank_sha256":
            rows[0]["sha256"] = ""
        elif mutation == "bool_bytes":
            rows[0]["bytes"] = True
        elif mutation == "duplicate_path":
            rows.append(dict(row1))
        elif mutation == "unique_paths":
            rows.append(row2)
        elif mutation not in {"valid", "false_payload_root"}:
            raise Reject("E_CASE_ID")
        declared = sha256(canonical(rows))
        if mutation == "false_payload_root":
            declared = "0" * 64
        manifest = {"artifacts": rows, "payload_root_sha256": declared}
        raw = canonical(manifest) + b"\n"
        (root / "manifest.json").write_bytes(raw)
        try:
            out = verify_manifest_package(root, git_blob(raw), sha256(raw), declared)
            expected_count = 2 if mutation == "unique_paths" else 1
            return "PASS_VALID" if out["payloads_verified"] == expected_count else "FALSE_REJECT"
        except Reject as exc:
            return exc.code
        except BaseException as exc:
            return "UNTYPED_" + type(exc).__name__


def _cap_fixture(value: object) -> str:
    try:
        value()
        return "PASS_VALID"
    except Reject as exc:
        return exc.code
    except BaseException as exc:
        return "UNTYPED_" + type(exc).__name__


def build_matrix() -> dict:
    return {"schema_version": "project-om.rpv009-v13-matrix.v1", "cases": [
        {"id": "C89-SAF-001-MISSING-SHA", "blocker": "C89-SAF-001", "class": "attack", "expected": "E_SOURCE_MANIFEST"},
        {"id": "C90-SHA-BLANK", "blocker": "C89-SAF-001", "class": "attack", "expected": "E_SOURCE_MANIFEST"},
        {"id": "CTRL-SHA-EXACT", "blocker": "C89-SAF-001", "class": "control", "expected": "PASS_VALID"},
        {"id": "C89-SAF-002-BOOL-BYTES", "blocker": "C89-SAF-002", "class": "attack", "expected": "E_SOURCE_MANIFEST"},
        {"id": "CTRL-BYTES-EXACT-INT", "blocker": "C89-SAF-002", "class": "control", "expected": "PASS_VALID"},
        {"id": "C89-SAF-003-DUPLICATE-PATH", "blocker": "C89-SAF-003", "class": "attack", "expected": "E_SOURCE_MANIFEST"},
        {"id": "CTRL-UNIQUE-PATHS", "blocker": "C89-SAF-003", "class": "control", "expected": "PASS_VALID"},
        {"id": "C89-SAF-004-FALSE-ROOT", "blocker": "C89-SAF-004", "class": "attack", "expected": "E_SOURCE_ROOT"},
        {"id": "CTRL-INTERNAL-ROOT", "blocker": "C89-SAF-004", "class": "control", "expected": "PASS_VALID"},
        {"id": "C89-SAF-005-THREE-TUPLE", "blocker": "C89-SAF-005", "class": "attack", "expected": "E_CAPABILITY_SCHEMA"},
        {"id": "C90-CAP-ONE-TUPLE", "blocker": "C89-SAF-005", "class": "attack", "expected": "E_CAPABILITY_SCHEMA"},
        {"id": "CTRL-CAPABILITY-PAIR", "blocker": "C89-SAF-005", "class": "control", "expected": "PASS_VALID"},
    ]}


def run_case(case_id: str) -> str:
    fixtures = {
        "C89-SAF-001-MISSING-SHA": lambda: _fixture_manifest("missing_sha256"),
        "C90-SHA-BLANK": lambda: _fixture_manifest("blank_sha256"),
        "CTRL-SHA-EXACT": lambda: _fixture_manifest("valid"),
        "C89-SAF-002-BOOL-BYTES": lambda: _fixture_manifest("bool_bytes"),
        "CTRL-BYTES-EXACT-INT": lambda: _fixture_manifest("valid"),
        "C89-SAF-003-DUPLICATE-PATH": lambda: _fixture_manifest("duplicate_path"),
        "CTRL-UNIQUE-PATHS": lambda: _fixture_manifest("unique_paths"),
        "C89-SAF-004-FALSE-ROOT": lambda: _fixture_manifest("false_payload_root"),
        "CTRL-INTERNAL-ROOT": lambda: _fixture_manifest("valid"),
        "C89-SAF-005-THREE-TUPLE": lambda: _cap_fixture(lambda: CapabilityState(CapabilityOutcome.SUPPORTED, (("linux", True, False),), ())),
        "C90-CAP-ONE-TUPLE": lambda: _cap_fixture(lambda: CapabilityState(CapabilityOutcome.SUPPORTED, (("linux",),), ())),
        "CTRL-CAPABILITY-PAIR": lambda: _cap_fixture(lambda: CapabilityState(CapabilityOutcome.SUPPORTED, (("linux", True),), ())),
    }
    if case_id not in fixtures:
        raise Reject("E_CASE_ID")
    return fixtures[case_id]()


def _fd_snapshot() -> set[int]:
    return {int(x) for x in os.listdir("/proc/self/fd") if x.isdigit()}


def execute() -> dict:
    before = _fd_snapshot()
    source = authenticate_sources()
    retained = replay_v12()
    matrix = build_matrix()
    outcomes = []
    for row in matrix["cases"]:
        try:
            actual = run_case(row["id"])
        except Reject as exc:
            actual = exc.code
        except BaseException as exc:
            actual = "UNTYPED_" + type(exc).__name__
        outcomes.append({**row, "actual": actual, "pass": actual == row["expected"]})
    after = _fd_snapshot()
    failed = [row for row in outcomes if not row["pass"]]
    attacks = [row for row in outcomes if row["class"] == "attack"]
    controls = [row for row in outcomes if row["class"] == "control"]
    unsafe = [row for row in failed if row["class"] == "attack"]
    false_rejects = [row for row in failed if row["class"] == "control"]
    untyped = [row for row in outcomes if str(row["actual"]).startswith("UNTYPED")]
    blocker_closed = {blocker: all(row["pass"] for row in outcomes if row["blocker"] == blocker)
                      for blocker in BLOCKERS}
    clean = before == after
    decision = ("PASS_BOUNDED_SYNTHETIC_CANDIDATE_PENDING_INDEPENDENT_EXACT_HEAD_SAFETY"
                if not failed and not untyped and clean and all(blocker_closed.values())
                else "NO_CANDIDATE")
    return {
        "schema_version": "project-om.rpv009-v13-evaluation.v1",
        "runtime_id": RUNTIME_ID,
        "task_id": TASK_ID,
        "source_authentication": source,
        "retained_replay": retained,
        "counts": {"fresh_total": len(outcomes), "fresh_passed": len(outcomes)-len(failed),
                   "fresh_failed": len(failed), "attacks": len(attacks),
                   "controls": len(controls), "unsafe_accepts": len(unsafe),
                   "false_rejects": len(false_rejects), "untyped_exceptions": len(untyped),
                   "blockers_mapped": len(BLOCKERS),
                   "blockers_locally_closed": sum(blocker_closed.values()),
                   "retained_v10_passed_each": 120, "retained_v10_total_each": 120,
                   "retained_v11_passed_each": 17, "retained_v11_total_each": 17,
                   "retained_v12_fresh_passed": 23, "retained_v12_fresh_total": 23},
        "blocker_closed": blocker_closed,
        "outcomes": outcomes,
        "descriptor_before": sorted(before), "descriptor_after": sorted(after),
        "descriptor_delta": sorted(before ^ after),
        "decision": decision,
        "scope": "LOCAL_OFFLINE_SYNTHETIC_CANDIDATE_ONLY",
        "retained_gates": {"phase1": "IN_PROGRESS", "RPV-009": "OPEN_BLOCKING_OPERATIONAL",
                           "SYSTEM-SAFETY": "REJECT", "vishnu": "REJECTED",
                           "freeze": "REJECTED", "mahesh": "DIGITAL_ONLY",
                           "metrology": "BLOCKED", "source_bodies_verified": "0/4",
                           "external_authority": "NOT_DEPLOYED_NOT_VERIFIED",
                           "positive_path": "TEST_DOUBLE_ONLY"},
        "uncertainty": ["Offline synthetic QA does not authenticate any external source body or authority.",
                        "A local pass does not certify production races, portability, scientific quality, or physical capability."],
        "falsification_conditions": ["Any source identity, payload, receipt, or retained replay mismatch.",
                                     "Any malformed record accepted, valid control rejected, untyped exception, or descriptor leak."],
        "next_task": "independent exact-head v13 Safety red-team after immutable publication; Metrology remains blocked",
    }


def write_exclusive(path: Path, raw: bytes) -> None:
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    try:
        os.write(fd, raw)
        os.fsync(fd)
    finally:
        os.close(fd)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    result = execute()
    write_exclusive(ROOT / args.output, canonical(result) + b"\n")
    return 0 if result["decision"].startswith("PASS_BOUNDED") else 1


if __name__ == "__main__":
    raise SystemExit(main())
