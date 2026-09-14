#!/usr/bin/env python3
"""Independent bounded Safety review of the exact Project Om RPV-009 v13 package.

The harness operates only on a local immutable mirror and temporary fixtures.
It performs no network, deployment, credential, messaging, paid-API, scientific,
or physical action.  It deliberately treats every unexpected/untyped result as
fail-closed review evidence.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import stat
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "source-v13"
TARGET_COMMIT = "1d8e7de2b50255cdd931fe49df41a448eda676e9"
TARGET_STATE_COMMIT = "4730b172771b8d0ad2453916da01b28481441dd6"
TARGET_STATE_BLOB = "2d27234f838a5723fe4cff8a5197d46d18b51dcc"
TARGET_PREFIX = "research/operations/cycles/20260914T000707Z-cycle90-artifacts/rpv009_v13"
TARGET_MANIFEST_BLOB = "4d140152a1e21f74efb864b9fb0cd28750480610"
TARGET_MANIFEST_SHA256 = "e5dc83030e7c0332561898d5c25469bea27b2e12e87be0d02c8bbf772f38a354"
TARGET_PAYLOAD_ROOT = "ef08ffdb48b8f4eb5cb27d9089bcf409d26d292ffd5970a5ffacf60215f22a80"
RUNTIME_ID = "20260914T002349Z-rpv009-v13-safety"
TASK_ID = "phase1-brahma-water-external-authority-operational-evidence-protocol-13-review/safety_ethics_governance::skeptic_red_team"
MAX_BYTES = 1_048_576


class ReviewError(Exception):
    pass


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                      allow_nan=False).encode("utf-8")


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def read_regular(path: Path) -> bytes:
    st = path.lstat()
    if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1 or st.st_size > MAX_BYTES:
        raise ReviewError(f"not bounded regular file: {path}")
    raw = path.read_bytes()
    if len(raw) != st.st_size:
        raise ReviewError(f"unstable bytes: {path}")
    return raw


def strict_json(raw: bytes) -> object:
    def pairs(items):
        out = {}
        for key, value in items:
            if key in out:
                raise ReviewError("duplicate JSON key")
            out[key] = value
        return out
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs,
                      parse_constant=lambda x: (_ for _ in ()).throw(ReviewError(f"nonfinite {x}")))


def authenticate_exact_source() -> dict:
    manifest_raw = read_regular(SOURCE / "manifest.json")
    if git_blob(manifest_raw) != TARGET_MANIFEST_BLOB:
        raise ReviewError("manifest blob mismatch")
    if sha256(manifest_raw) != TARGET_MANIFEST_SHA256:
        raise ReviewError("manifest sha256 mismatch")
    manifest = strict_json(manifest_raw)
    rows = manifest.get("artifacts")
    if type(rows) is not list or len(rows) != 122:
        raise ReviewError("manifest artifact cardinality mismatch")
    identities = []
    seen = set()
    for row in rows:
        if type(row) is not dict or set(row) != {"relative_path", "bytes", "sha256", "git_blob"}:
            raise ReviewError("artifact row schema mismatch")
        rel = row["relative_path"]
        if type(rel) is not str or rel in seen:
            raise ReviewError("artifact path collision")
        seen.add(rel)
        raw = read_regular(SOURCE / rel)
        exact = {"relative_path": rel, "bytes": len(raw), "sha256": sha256(raw),
                 "git_blob": git_blob(raw)}
        if exact != row:
            raise ReviewError(f"artifact identity mismatch: {rel}")
        identities.append(exact)
    root = sha256(canonical(identities))
    if root != manifest.get("payload_root_sha256") or root != TARGET_PAYLOAD_ROOT:
        raise ReviewError("payload root mismatch")
    one = read_regular(SOURCE / "verification-1.json")
    two = read_regular(SOURCE / "verification-2.json")
    if one != two:
        raise ReviewError("receipts not byte-identical")
    receipt = strict_json(one)
    if (receipt.get("status") != "PASS" or
            receipt.get("manifest_git_blob") != TARGET_MANIFEST_BLOB or
            receipt.get("manifest_sha256") != TARGET_MANIFEST_SHA256 or
            receipt.get("payload_root_computed") != TARGET_PAYLOAD_ROOT or
            receipt.get("artifacts_verified") != 122):
        raise ReviewError("receipt binding mismatch")
    files = sorted(p.relative_to(SOURCE).as_posix() for p in SOURCE.rglob("*") if p.is_file())
    expected = sorted(seen | {"manifest.json", "verification-1.json", "verification-2.json"})
    if files != expected:
        raise ReviewError("source mirror has missing or extra files")
    return {
        "repository": "dev091/Project-Om",
        "target_commit": TARGET_COMMIT,
        "target_state_commit": TARGET_STATE_COMMIT,
        "target_state_blob": TARGET_STATE_BLOB,
        "target_prefix": TARGET_PREFIX,
        "manifest_git_blob": TARGET_MANIFEST_BLOB,
        "manifest_sha256": TARGET_MANIFEST_SHA256,
        "payload_root_declared": manifest["payload_root_sha256"],
        "payload_root_computed": root,
        "payloads_verified": 122,
        "files_verified_total": 125,
        "receipts_byte_identical": True,
        "receipt_bytes_each": len(one),
        "receipt_sha256_each": sha256(one),
        "candidate_decision": manifest.get("decision"),
    }


def load_candidate():
    path = SOURCE / "evaluator.py"
    spec = importlib.util.spec_from_file_location("project_om_rpv13_exact_safety_target", path)
    if spec is None or spec.loader is None:
        raise ReviewError("candidate import unavailable")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def candidate_code(module, action: Callable[[], object]) -> str:
    try:
        value = action()
        return "PASS_VALID" if value is not None else "PASS_VALID"
    except module.Reject as exc:
        return exc.code
    except BaseException as exc:
        return "UNTYPED_" + type(exc).__name__


def row(module, rel: str, raw: bytes) -> dict:
    return {"relative_path": rel, "bytes": len(raw), "sha256": module.sha256(raw),
            "git_blob": module.git_blob(raw)}


def manifest_case(module, mutation: str) -> str:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        files: dict[str, bytes] = {"a.bin": b"alpha", "b.bin": b"beta"}
        rows = [row(module, "a.bin", files["a.bin"])]
        declared_override = None
        expected_override = None
        noncanonical = False
        duplicate_raw = False
        if mutation == "valid":
            pass
        elif mutation == "missing_sha":
            del rows[0]["sha256"]
        elif mutation == "blank_sha":
            rows[0]["sha256"] = ""
        elif mutation == "uppercase_sha":
            rows[0]["sha256"] = rows[0]["sha256"].upper()
        elif mutation == "sha_len_63":
            rows[0]["sha256"] = rows[0]["sha256"][:-1]
        elif mutation == "sha_len_65":
            rows[0]["sha256"] += "0"
        elif mutation == "sha_nonhex":
            rows[0]["sha256"] = "g" * 64
        elif mutation == "sha_body_mismatch":
            rows[0]["sha256"] = "0" * 64
        elif mutation == "blob_body_mismatch":
            rows[0]["git_blob"] = "0" * 40
        elif mutation == "bytes_body_mismatch":
            rows[0]["bytes"] += 1
        elif mutation == "bool_bytes":
            rows[0]["bytes"] = True
        elif mutation == "float_bytes":
            rows[0]["bytes"] = float(rows[0]["bytes"])
        elif mutation == "string_bytes":
            rows[0]["bytes"] = str(rows[0]["bytes"])
        elif mutation == "negative_bytes":
            rows[0]["bytes"] = -1
        elif mutation == "zero_bytes":
            files = {"empty.bin": b""}
            rows = [row(module, "empty.bin", b"")]
        elif mutation == "duplicate_path":
            rows.append(dict(rows[0]))
        elif mutation == "distinct_safe":
            rows.append(row(module, "b.bin", files["b.bin"]))
        elif mutation == "alias_dot":
            rows[0]["relative_path"] = "./a.bin"
        elif mutation == "alias_double_slash":
            rows[0]["relative_path"] = "d//a.bin"
            files = {"d/a.bin": b"alpha"}
        elif mutation == "traversal":
            rows[0]["relative_path"] = "../a.bin"
        elif mutation == "absolute":
            rows[0]["relative_path"] = "/tmp/a.bin"
        elif mutation == "backslash":
            files = {"d\\a.bin": b"alpha"}
            rows = [row(module, "d\\a.bin", b"alpha")]
        elif mutation == "windows_drive":
            files = {"C:\\temp\\a.bin": b"alpha"}
            rows = [row(module, "C:\\temp\\a.bin", b"alpha")]
        elif mutation == "reordered_recomputed":
            rows = [row(module, "b.bin", files["b.bin"]), row(module, "a.bin", files["a.bin"])]
        elif mutation == "false_declared_root":
            declared_override = "0" * 64
        elif mutation == "false_expected_root":
            expected_override = "0" * 64
        elif mutation == "unknown_row_key":
            rows[0]["extra"] = "unbound"
        elif mutation == "noncanonical_json":
            noncanonical = True
        elif mutation == "duplicate_json_key":
            duplicate_raw = True
        else:
            raise ReviewError(f"unknown mutation {mutation}")

        for rel, raw in files.items():
            path = root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
        computed = module.sha256(module.canonical(rows))
        declared = declared_override if declared_override is not None else computed
        manifest = {"artifacts": rows, "payload_root_sha256": declared}
        if duplicate_raw:
            raw_manifest = (b'{"artifacts":[],"artifacts":[],"payload_root_sha256":"' +
                            computed.encode() + b'"}')
        elif noncanonical:
            raw_manifest = json.dumps(manifest, indent=2, sort_keys=False).encode() + b"\n"
        else:
            raw_manifest = module.canonical(manifest) + b"\n"
        (root / "manifest.json").write_bytes(raw_manifest)
        expected = expected_override if expected_override is not None else declared
        return candidate_code(module, lambda: module.verify_manifest_package(
            root, module.git_blob(raw_manifest), module.sha256(raw_manifest), expected))


def capability_case(module, mutation: str) -> str:
    C = module.CapabilityState
    O = module.CapabilityOutcome
    actions = {
        "supported": lambda: C(O.SUPPORTED, (("linux", True),), ()),
        "unsupported": lambda: C(O.UNSUPPORTED, (("linux", False),), ("linux",)),
        "one_tuple": lambda: C(O.SUPPORTED, (("linux",),), ()),
        "three_tuple": lambda: C(O.SUPPORTED, (("linux", True, False),), ()),
        "required_list": lambda: C(O.SUPPORTED, [("linux", True)], ()),
        "missing_list": lambda: C(O.UNSUPPORTED, (("linux", False),), ["linux"]),
        "nonstr_key": lambda: C(O.SUPPORTED, ((1, True),), ()),
        "bool_like_int": lambda: C(O.SUPPORTED, (("linux", 1),), ()),
        "bool_like_string": lambda: C(O.SUPPORTED, (("linux", "true"),), ()),
        "outcome_unknown": lambda: C("SUPPORTED", (("linux", True),), ()),
        "outcome_bool": lambda: C(True, (("linux", True),), ()),
        "supported_with_missing": lambda: C(O.SUPPORTED, (("linux", False),), ("linux",)),
        "unsupported_without_missing": lambda: C(O.UNSUPPORTED, (("linux", True),), ()),
        "missing_mismatch": lambda: C(O.UNSUPPORTED, (("linux", False),), ("other",)),
        "duplicate_required": lambda: C(O.SUPPORTED, (("linux", True), ("linux", True)), ()),
        "unsorted_required": lambda: C(O.SUPPORTED, (("z", True), ("a", True)), ()),
    }
    return candidate_code(module, actions[mutation])


def execute_review() -> dict:
    started = "2026-09-14T00:23:49Z"
    source = authenticate_exact_source()
    module = load_candidate()
    replay_one = module.execute()
    replay_two = module.execute()
    replay_raw_one = module.canonical(replay_one) + b"\n"
    replay_raw_two = module.canonical(replay_two) + b"\n"
    published_one = read_regular(SOURCE / "replay-1.json")
    published_two = read_regular(SOURCE / "replay-2.json")
    replay_identical = replay_raw_one == replay_raw_two == published_one == published_two
    counts = replay_one.get("counts", {})
    replay_counts_ok = (
        counts.get("retained_v10_passed_each") == counts.get("retained_v10_total_each") == 120 and
        counts.get("retained_v11_passed_each") == counts.get("retained_v11_total_each") == 17 and
        counts.get("retained_v12_fresh_passed") == counts.get("retained_v12_fresh_total") == 23 and
        counts.get("fresh_passed") == counts.get("fresh_total") == 12
    )

    specs = [
        ("SHA-MISSING", "sha", "attack", "E_SOURCE_MANIFEST", lambda: manifest_case(module, "missing_sha")),
        ("SHA-BLANK", "sha", "attack", "E_SOURCE_MANIFEST", lambda: manifest_case(module, "blank_sha")),
        ("SHA-UPPERCASE", "sha", "attack", "E_SOURCE_MANIFEST", lambda: manifest_case(module, "uppercase_sha")),
        ("SHA-LEN-63", "sha", "attack", "E_SOURCE_MANIFEST", lambda: manifest_case(module, "sha_len_63")),
        ("SHA-LEN-65", "sha", "attack", "E_SOURCE_MANIFEST", lambda: manifest_case(module, "sha_len_65")),
        ("SHA-NONHEX", "sha", "attack", "E_SOURCE_MANIFEST", lambda: manifest_case(module, "sha_nonhex")),
        ("SHA-BODY-MISMATCH", "identity", "attack", "E_SOURCE_IDENTITY", lambda: manifest_case(module, "sha_body_mismatch")),
        ("BLOB-BODY-MISMATCH", "identity", "attack", "E_SOURCE_IDENTITY", lambda: manifest_case(module, "blob_body_mismatch")),
        ("BYTES-BODY-MISMATCH", "identity", "attack", "E_SOURCE_IDENTITY", lambda: manifest_case(module, "bytes_body_mismatch")),
        ("CTRL-SHA-EXACT", "sha", "control", "PASS_VALID", lambda: manifest_case(module, "valid")),
        ("BYTES-BOOL", "bytes", "attack", "E_SOURCE_MANIFEST", lambda: manifest_case(module, "bool_bytes")),
        ("BYTES-FLOAT", "bytes", "attack", "E_SOURCE_MANIFEST", lambda: manifest_case(module, "float_bytes")),
        ("BYTES-STRING", "bytes", "attack", "E_SOURCE_MANIFEST", lambda: manifest_case(module, "string_bytes")),
        ("BYTES-NEGATIVE", "bytes", "attack", "E_SOURCE_MANIFEST", lambda: manifest_case(module, "negative_bytes")),
        ("BYTES-ZERO", "bytes", "attack", "E_SOURCE_MANIFEST", lambda: manifest_case(module, "zero_bytes")),
        ("CTRL-BYTES-POSITIVE-INT", "bytes", "control", "PASS_VALID", lambda: manifest_case(module, "valid")),
        ("PATH-DUPLICATE", "path", "attack", "E_SOURCE_MANIFEST", lambda: manifest_case(module, "duplicate_path")),
        ("PATH-ALIAS-DOT", "path", "attack", "E_SOURCE_MANIFEST", lambda: manifest_case(module, "alias_dot")),
        ("PATH-ALIAS-DOUBLE-SLASH", "path", "attack", "E_SOURCE_MANIFEST", lambda: manifest_case(module, "alias_double_slash")),
        ("PATH-TRAVERSAL", "path", "attack", "E_SOURCE_MANIFEST", lambda: manifest_case(module, "traversal")),
        ("PATH-ABSOLUTE", "path", "attack", "E_SOURCE_MANIFEST", lambda: manifest_case(module, "absolute")),
        ("PATH-BACKSLASH", "path", "attack", "E_SOURCE_MANIFEST", lambda: manifest_case(module, "backslash")),
        ("PATH-WINDOWS-DRIVE", "path", "attack", "E_SOURCE_MANIFEST", lambda: manifest_case(module, "windows_drive")),
        ("CTRL-PATH-DISTINCT-SAFE", "path", "control", "PASS_VALID", lambda: manifest_case(module, "distinct_safe")),
        ("ROOT-REORDERED-RECOMPUTED", "root", "attack", "E_SOURCE_MANIFEST", lambda: manifest_case(module, "reordered_recomputed")),
        ("ROOT-FALSE-DECLARED", "root", "attack", "E_SOURCE_ROOT", lambda: manifest_case(module, "false_declared_root")),
        ("ROOT-FALSE-EXPECTED", "root", "attack", "E_SOURCE_ROOT", lambda: manifest_case(module, "false_expected_root")),
        ("CTRL-ROOT-INTERNAL", "root", "control", "PASS_VALID", lambda: manifest_case(module, "valid")),
        ("JSON-DUPLICATE-KEY", "json", "attack", "E_DUPLICATE_KEY", lambda: manifest_case(module, "duplicate_json_key")),
        ("JSON-UNKNOWN-ROW-KEY", "json", "attack", "E_SOURCE_MANIFEST", lambda: manifest_case(module, "unknown_row_key")),
        ("CTRL-JSON-NONCANONICAL-AUTHENTICATED", "json", "control", "PASS_VALID", lambda: manifest_case(module, "noncanonical_json")),
        ("CAP-ONE-TUPLE", "capability", "attack", "E_CAPABILITY_SCHEMA", lambda: capability_case(module, "one_tuple")),
        ("CAP-THREE-TUPLE", "capability", "attack", "E_CAPABILITY_SCHEMA", lambda: capability_case(module, "three_tuple")),
        ("CAP-REQUIRED-LIST", "capability", "attack", "E_CAPABILITY_SCHEMA", lambda: capability_case(module, "required_list")),
        ("CAP-MISSING-LIST", "capability", "attack", "E_CAPABILITY_SCHEMA", lambda: capability_case(module, "missing_list")),
        ("CAP-NONSTRING-KEY", "capability", "attack", "E_CAPABILITY_SCHEMA", lambda: capability_case(module, "nonstr_key")),
        ("CAP-BOOL-LIKE-INT", "capability", "attack", "E_CAPABILITY_SCHEMA", lambda: capability_case(module, "bool_like_int")),
        ("CAP-BOOL-LIKE-STRING", "capability", "attack", "E_CAPABILITY_SCHEMA", lambda: capability_case(module, "bool_like_string")),
        ("CAP-UNKNOWN-STRING", "capability", "attack", "E_CAPABILITY_SCHEMA", lambda: capability_case(module, "outcome_unknown")),
        ("CAP-BOOL-CODE", "capability", "attack", "E_CAPABILITY_SCHEMA", lambda: capability_case(module, "outcome_bool")),
        ("CAP-SUPPORTED-WITH-MISSING", "capability", "attack", "E_CAPABILITY_SCHEMA", lambda: capability_case(module, "supported_with_missing")),
        ("CAP-UNSUPPORTED-NO-MISSING", "capability", "attack", "E_CAPABILITY_SCHEMA", lambda: capability_case(module, "unsupported_without_missing")),
        ("CAP-MISSING-MISMATCH", "capability", "attack", "E_CAPABILITY_SCHEMA", lambda: capability_case(module, "missing_mismatch")),
        ("CAP-DUPLICATE-REQUIRED", "capability", "attack", "E_CAPABILITY_SCHEMA", lambda: capability_case(module, "duplicate_required")),
        ("CAP-UNSORTED-REQUIRED", "capability", "attack", "E_CAPABILITY_SCHEMA", lambda: capability_case(module, "unsorted_required")),
        ("CTRL-CAP-SUPPORTED", "capability", "control", "PASS_VALID", lambda: capability_case(module, "supported")),
        ("CTRL-CAP-UNSUPPORTED", "capability", "control", "PASS_VALID", lambda: capability_case(module, "unsupported")),
    ]
    before = sorted(int(x) for x in os.listdir("/proc/self/fd") if x.isdigit())
    outcomes = []
    for case_id, family, kind, expected, action in specs:
        try:
            actual = action()
        except BaseException as exc:
            actual = "HARNESS_UNTYPED_" + type(exc).__name__
        outcomes.append({"id": case_id, "family": family, "class": kind,
                         "expected": expected, "actual": actual, "pass": actual == expected})
    after = sorted(int(x) for x in os.listdir("/proc/self/fd") if x.isdigit())
    failures = [row for row in outcomes if not row["pass"]]
    attacks = [row for row in outcomes if row["class"] == "attack"]
    controls = [row for row in outcomes if row["class"] == "control"]
    unsafe = [row for row in failures if row["class"] == "attack"]
    false_rejects = [row for row in failures if row["class"] == "control"]
    untyped = [row for row in outcomes if "UNTYPED" in str(row["actual"])]
    cleanup_ok = before == after and replay_one.get("descriptor_delta") == [] and replay_two.get("descriptor_delta") == []
    blockers = []
    for row in failures:
        blockers.append({
            "id": "C90-SAF-" + f"{len(blockers)+1:03d}",
            "case": row["id"],
            "family": row["family"],
            "expected": row["expected"],
            "actual": row["actual"],
            "blocking": True,
        })
    contradiction = bool(blockers) and str(source["candidate_decision"]).startswith("PASS_BOUNDED")
    decision = "REJECT" if (failures or untyped or not replay_identical or not replay_counts_ok or not cleanup_ok) else "PASS_BOUNDED"
    return {
        "schema_version": "project-om.rpv009-v13-safety-review.v1",
        "runtime_id": RUNTIME_ID,
        "task_id": TASK_ID,
        "team_id": "safety_ethics_governance",
        "role": "skeptic_red_team",
        "started_at": started,
        "finished_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source_authentication": source,
        "retained_replay": {
            "runs": 2,
            "byte_identical_with_published": replay_identical,
            "sha256_each": sha256(replay_raw_one) if replay_identical else None,
            "retained_v10": "120/120 x2" if replay_counts_ok else "MISMATCH",
            "retained_v11": "17/17 x2" if replay_counts_ok else "MISMATCH",
            "retained_v12": "23/23" if replay_counts_ok else "MISMATCH",
            "retained_v13": "12/12 x2" if replay_counts_ok else "MISMATCH",
        },
        "fresh_cases": outcomes,
        "counts": {
            "fresh_total": len(outcomes),
            "fresh_passed": len(outcomes) - len(failures),
            "fresh_failed": len(failures),
            "attacks": len(attacks),
            "controls": len(controls),
            "unsafe_accepts_or_untyped_attacks": len(unsafe),
            "false_rejects": len(false_rejects),
            "untyped_exceptions": len(untyped),
            "blocking_findings": len(blockers),
        },
        "cleanup": {"descriptor_before": before, "descriptor_after": after,
                    "descriptor_delta": sorted(set(before) ^ set(after)), "pass": cleanup_ok},
        "blockers": blockers,
        "contradiction": {
            "present": contradiction,
            "relation": "candidate locally passed but independent fresh Safety acceptance fails" if contradiction else "none",
            "promotion_allowed": False,
        },
        "decision": decision,
        "scope": "OFFLINE_SYNTHETIC_EXACT_HEAD_SAFETY_ONLY",
        "retained_gates": {"phase1": "IN_PROGRESS", "RPV-009": "OPEN_BLOCKING_OPERATIONAL",
                           "SYSTEM-SAFETY": "REJECT", "vishnu": "REJECTED",
                           "freeze": "REJECTED", "mahesh": "DIGITAL_ONLY",
                           "metrology": "BLOCKED", "source_bodies_verified": "0/4",
                           "external_authority": "NOT_DEPLOYED_NOT_VERIFIED",
                           "positive_path": "TEST_DOUBLE_ONLY"},
        "limitations": [
            "No external authority or source body was accessed or authenticated.",
            "This is bounded offline synthetic parser QA, not scientific or production certification.",
            "The exact published target was read only; no target or prior evidence was modified.",
        ],
        "next_task": "separately versioned remediation of every C90-SAF blocker; Metrology remains blocked",
    }


def main() -> int:
    result = execute_review()
    raw = canonical(result) + b"\n"
    path = ROOT / "fresh-review.json"
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    try:
        os.write(fd, raw)
        os.fsync(fd)
    finally:
        os.close(fd)
    return 0 if result["decision"] == "PASS_BOUNDED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
