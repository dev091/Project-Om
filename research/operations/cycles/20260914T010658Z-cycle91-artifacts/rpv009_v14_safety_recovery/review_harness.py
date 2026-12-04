#!/usr/bin/env python3
"""Independent bounded Safety review of the exact Project Om RPV-009 v14 package.

All checks are offline and operate on an exact local mirror plus disposable
fixtures.  Unexpected exceptions are classified as untyped failures.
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

ROOT = Path(__file__).resolve().parent
TARGET = ROOT / "target"
TARGET_COMMIT = "d51691a536ea07a3949925ed4242dbb219d2ef0c"
TARGET_PREFIX = "research/operations/cycles/20260914T000707Z-cycle90-artifacts/rpv009_v14"
TARGET_MANIFEST_BLOB = "97b33baa67fa1a025ee0d35578ed940016f25e2a"
TARGET_MANIFEST_SHA256 = "5ffd55b7ee9c23b90055c850621562f7697d21f14c189d12b9e3d8ef73f0fecf"
TARGET_PAYLOAD_ROOT = "0867b31d57ab23a7e02abb9f892df869aaa7fc458d68b23165ce28b5b291ecb9"
RUNTIME_ID = "20260914T011416Z-rpv009-v14-safety-recovery"
TASK_ID = "phase1-brahma-water-external-authority-operational-evidence-protocol-14-review-recovery-1/safety_ethics_governance::skeptic_red_team"
STARTED_AT = "2026-09-14T01:14:16Z"
MAX_BYTES = 1_048_576


class ReviewError(Exception):
    pass


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode()


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def strict_json(raw: bytes) -> object:
    def pairs(items):
        out = {}
        for key, value in items:
            if type(key) is not str or key in out:
                raise ReviewError("duplicate JSON key")
            out[key] = value
        return out
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs,
                      parse_constant=lambda x: (_ for _ in ()).throw(ReviewError(f"nonfinite {x}")))


def read_regular(path: Path) -> bytes:
    st = path.lstat()
    if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1 or st.st_size > MAX_BYTES:
        raise ReviewError(f"not bounded single-link regular file: {path}")
    raw = path.read_bytes()
    if len(raw) != st.st_size:
        raise ReviewError(f"unstable file length: {path}")
    return raw


def authenticate_exact_source() -> dict:
    manifest_raw = read_regular(TARGET / "manifest.json")
    if git_blob(manifest_raw) != TARGET_MANIFEST_BLOB or sha256(manifest_raw) != TARGET_MANIFEST_SHA256:
        raise ReviewError("manifest identity mismatch")
    manifest = strict_json(manifest_raw)
    rows = manifest.get("artifacts")
    if type(rows) is not list or len(rows) != 16 or manifest.get("artifact_count") != 16:
        raise ReviewError("manifest cardinality mismatch")
    identities, names = [], set()
    for row in rows:
        if type(row) is not dict or set(row) != {"relative_path", "bytes", "sha256", "git_blob"}:
            raise ReviewError("artifact row schema mismatch")
        rel = row["relative_path"]
        if type(rel) is not str or rel in names:
            raise ReviewError("artifact path mismatch")
        names.add(rel)
        raw = read_regular(TARGET / rel)
        exact = {"relative_path": rel, "bytes": len(raw), "sha256": sha256(raw),
                 "git_blob": git_blob(raw)}
        if exact != row:
            raise ReviewError(f"artifact identity mismatch: {rel}")
        identities.append(exact)
    computed = sha256(canonical(sorted(identities, key=lambda row: row["relative_path"])))
    if computed != TARGET_PAYLOAD_ROOT or manifest.get("payload_root_sha256") != computed:
        raise ReviewError("payload root mismatch")
    one = read_regular(TARGET / "verification-1.json")
    two = read_regular(TARGET / "verification-2.json")
    if one != two:
        raise ReviewError("verification receipts differ")
    receipt = strict_json(one)
    if (receipt.get("status") != "PASS" or receipt.get("manifest_git_blob") != TARGET_MANIFEST_BLOB
            or receipt.get("manifest_sha256") != TARGET_MANIFEST_SHA256
            or receipt.get("payload_root_computed") != TARGET_PAYLOAD_ROOT
            or receipt.get("artifacts_verified") != 16):
        raise ReviewError("receipt binding mismatch")
    files = sorted(p.name for p in TARGET.iterdir() if p.is_file())
    expected = sorted(names | {"manifest.json", "verification-1.json", "verification-2.json"})
    if files != expected:
        raise ReviewError("source mirror missing or extra root files")
    return {
        "repository": "dev091/Project-Om", "publication_commit": TARGET_COMMIT,
        "path": TARGET_PREFIX, "manifest_git_blob": TARGET_MANIFEST_BLOB,
        "manifest_sha256": TARGET_MANIFEST_SHA256, "payload_root_sha256": computed,
        "payloads_verified": 16, "files_verified_total": 19,
        "receipts_byte_identical": True, "receipt_sha256_each": sha256(one),
        "candidate_decision": manifest.get("decision"),
    }


def load_candidate():
    spec = importlib.util.spec_from_file_location("project_om_exact_rpv14", TARGET / "evaluator.py")
    if spec is None or spec.loader is None:
        raise ReviewError("candidate import unavailable")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def candidate_code(module, action) -> str:
    try:
        action()
        return "PASS_VALID"
    except module.Reject as exc:
        return exc.code
    except BaseException as exc:
        return "UNTYPED_" + type(exc).__name__


def row(module, rel: str, raw: bytes) -> dict:
    return {"relative_path": rel, "bytes": len(raw), "sha256": module.sha256(raw),
            "git_blob": module.git_blob(raw)}


def manifest_case(module, mutation: str) -> str:
    """Materialize one bounded verifier fixture and return its typed outcome."""
    with tempfile.TemporaryDirectory() as td, tempfile.TemporaryDirectory() as outside_td:
        real_root = Path(td) / "real"
        real_root.mkdir()
        outside = Path(outside_td)
        files: dict[str, bytes] = {"a.bin": b"alpha", "b.bin": b"beta"}
        rows = [row(module, "a.bin", files["a.bin"])]
        top_extra: dict[str, object] = {}
        raw_override: bytes | None = None
        root_arg = real_root
        expected_root_override: object | None = None

        if mutation in {"valid", "valid_noncanonical", "root_symlink", "extra_file",
                        "missing_artifact_count", "artifact_count_wrong", "contradictory_flags"}:
            pass
        elif mutation == "valid_nested":
            files = {"safe/name.bin": b"alpha"}; rows = [row(module, "safe/name.bin", b"alpha")]
        elif mutation == "valid_binary":
            files = {"bytes.bin": b"\x00\xff\x01"}; rows = [row(module, "bytes.bin", files["bytes.bin"])]
        elif mutation == "valid_reordered":
            rows = [row(module, "b.bin", files["b.bin"]), row(module, "a.bin", files["a.bin"])]
        elif mutation == "zero_body":
            files = {"zero.bin": b""}; rows = [row(module, "zero.bin", b"")]
        elif mutation == "backslash":
            files = {"bad\\name.bin": b"x"}; rows = [row(module, "bad\\name.bin", b"x")]
        elif mutation == "windows_drive_backslash":
            files = {"C:\\temp\\a.bin": b"x"}; rows = [row(module, "C:\\temp\\a.bin", b"x")]
        elif mutation == "windows_drive_slash":
            files = {"C:/a.bin": b"x"}; rows = [row(module, "C:/a.bin", b"x")]
        elif mutation == "unc_path":
            files = {"\\\\server\\share.bin": b"x"}; rows = [row(module, "\\\\server\\share.bin", b"x")]
        elif mutation == "ads_colon":
            files = {"a.bin:stream": b"x"}; rows = [row(module, "a.bin:stream", b"x")]
        elif mutation == "reserved_name":
            files = {"NUL.txt": b"x"}; rows = [row(module, "NUL.txt", b"x")]
        elif mutation == "dot_segment":
            rows[0]["relative_path"] = "./a.bin"
        elif mutation == "traversal":
            rows[0]["relative_path"] = "../a.bin"
        elif mutation == "absolute":
            rows[0]["relative_path"] = "/a.bin"
        elif mutation == "duplicate_path":
            rows.append(dict(rows[0]))
        elif mutation == "casefold_duplicate":
            files = {"A.bin": b"A", "a.bin": b"a"}
            rows = [row(module, rel, raw) for rel, raw in files.items()]
        elif mutation == "bytes_bool": rows[0]["bytes"] = True
        elif mutation == "bytes_float": rows[0]["bytes"] = 5.0
        elif mutation == "bytes_string": rows[0]["bytes"] = "5"
        elif mutation == "bytes_null": rows[0]["bytes"] = None
        elif mutation == "path_number": rows[0]["relative_path"] = 7
        elif mutation == "sha_number": rows[0]["sha256"] = 7
        elif mutation == "blob_number": rows[0]["git_blob"] = 7
        elif mutation == "sha_mismatch": rows[0]["sha256"] = "0" * 64
        elif mutation == "blob_mismatch": rows[0]["git_blob"] = "0" * 40
        elif mutation == "bytes_mismatch": rows[0]["bytes"] += 1
        elif mutation == "row_extra_field": rows[0]["unbound"] = True
        elif mutation == "artifacts_object": rows = {"0": rows[0]}
        elif mutation == "artifacts_empty": rows = []
        elif mutation == "root_bad": expected_root_override = "0" * 64
        elif mutation == "root_bool": expected_root_override = True
        elif mutation == "manifest_blob_bool": pass
        elif mutation == "duplicate_top_key":
            raw_override = b'{"artifacts":[],"artifacts":[],"payload_root_sha256":"' + b"0" * 64 + b'"}'
        elif mutation == "duplicate_row_key":
            digest = module.sha256(files["a.bin"]); blob = module.git_blob(files["a.bin"])
            raw_override = (b'{"artifacts":[{"relative_path":"a.bin","bytes":5,"bytes":5,"sha256":"'
                            + digest.encode() + b'","git_blob":"' + blob.encode()
                            + b'"}],"payload_root_sha256":"' + b"0" * 64 + b'"}')
        elif mutation == "malformed_json": raw_override = b'{"artifacts":['
        elif mutation == "invalid_utf8": raw_override = b"\xff"
        elif mutation == "nonfinite": raw_override = b'{"artifacts":NaN,"payload_root_sha256":"' + b"0" * 64 + b'"}'
        elif mutation == "top_level_list": raw_override = b"[]"
        elif mutation in {"final_symlink", "hardlink", "fifo", "directory", "parent_symlink"}:
            pass
        else:
            raise ReviewError(f"unknown mutation {mutation}")

        for rel, raw in files.items():
            path = real_root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)

        if mutation == "final_symlink":
            (real_root / "a.bin").unlink(); (outside / "body.bin").write_bytes(b"alpha")
            (real_root / "a.bin").symlink_to(outside / "body.bin")
        elif mutation == "hardlink":
            (outside / "body.bin").write_bytes(b"alpha")
            (real_root / "a.bin").unlink(); os.link(outside / "body.bin", real_root / "a.bin")
        elif mutation == "fifo":
            (real_root / "a.bin").unlink(); os.mkfifo(real_root / "a.bin")
        elif mutation == "directory":
            (real_root / "a.bin").unlink(); (real_root / "a.bin").mkdir()
        elif mutation == "parent_symlink":
            (real_root / "a.bin").unlink(); files = {"d/a.bin": b"alpha"}
            (outside / "d").mkdir(); (outside / "d" / "a.bin").write_bytes(b"alpha")
            (real_root / "d").symlink_to(outside / "d", target_is_directory=True)
            rows = [row(module, "d/a.bin", b"alpha")]
        elif mutation == "extra_file":
            (real_root / "unbound.bin").write_bytes(b"unbound")

        ordered = sorted(rows, key=lambda item: item["relative_path"]) if type(rows) is list and all(type(x) is dict and type(x.get("relative_path")) is str for x in rows) else []
        declared = module.sha256(module.canonical(ordered))
        manifest: object = {"artifact_count": len(rows) if type(rows) is list else 1,
                            "artifacts": rows, "payload_root_sha256": declared, **top_extra}
        if mutation == "missing_artifact_count": manifest.pop("artifact_count")
        elif mutation == "artifact_count_wrong": manifest["artifact_count"] = 999
        elif mutation == "contradictory_flags":
            manifest.update({"payloads_finalized_before_manifest": False,
                             "payloads_modified_after_manifest": True,
                             "caller_order_authoritative": True,
                             "ordering_contract": "CALLER_ORDER",
                             "decision": "REJECT"})
        if raw_override is None:
            if mutation == "valid_noncanonical":
                raw_manifest = json.dumps(manifest, indent=2, sort_keys=False).encode() + b"\n"
            else:
                raw_manifest = module.canonical(manifest) + b"\n"
        else:
            raw_manifest = raw_override
        (real_root / "manifest.json").write_bytes(raw_manifest)
        if mutation == "root_symlink":
            link = Path(td) / "root-link"; link.symlink_to(real_root, target_is_directory=True); root_arg = link
        expected = declared if expected_root_override is None else expected_root_override
        manifest_blob: object = module.git_blob(raw_manifest)
        if mutation == "manifest_blob_bool": manifest_blob = True
        return candidate_code(module, lambda: module.verify_manifest_package(
            root_arg, manifest_blob, module.sha256(raw_manifest), expected))


def execute_review() -> dict:
    source = authenticate_exact_source()
    module = load_candidate()
    replay_one = module.evaluate(); replay_two = module.evaluate()
    raw_one = module.canonical(replay_one) + b"\n"; raw_two = module.canonical(replay_two) + b"\n"
    published_one = read_regular(TARGET / "replay-1.json"); published_two = read_regular(TARGET / "replay-2.json")
    replay_identical = raw_one == raw_two == published_one == published_two
    counts = replay_one.get("counts", {})
    replay_counts_ok = (
        counts.get("retained_v10_passed_each") == counts.get("retained_v10_total_each") == 120
        and counts.get("retained_v11_passed_each") == counts.get("retained_v11_total_each") == 17
        and counts.get("retained_v12_passed") == counts.get("retained_v12_total") == 23
        and counts.get("retained_v13_passed_each") == counts.get("retained_v13_total_each") == 12
        and counts.get("fresh_passed") == counts.get("fresh_total") == 12)

    specs = [
        ("CTRL-BASIC", "control", "core", "PASS_VALID", "valid"),
        ("CTRL-NESTED", "control", "path", "PASS_VALID", "valid_nested"),
        ("CTRL-BINARY-NONEMPTY", "control", "body", "PASS_VALID", "valid_binary"),
        ("CTRL-REORDERED-CANONICAL-ROOT", "control", "root", "PASS_VALID", "valid_reordered"),
        ("CTRL-NONCANONICAL-AUTHENTICATED-JSON", "control", "json", "PASS_VALID", "valid_noncanonical"),
        ("REG-ZERO-BODY", "attack", "body", "E_SOURCE_MANIFEST", "zero_body"),
        ("REG-BACKSLASH", "attack", "path", "E_SOURCE_MANIFEST", "backslash"),
        ("REG-WINDOWS-DRIVE-BACKSLASH", "attack", "path", "E_SOURCE_MANIFEST", "windows_drive_backslash"),
        ("REG-WINDOWS-DRIVE-SLASH", "attack", "path", "E_SOURCE_MANIFEST", "windows_drive_slash"),
        ("PATH-UNC", "attack", "path", "E_SOURCE_MANIFEST", "unc_path"),
        ("PATH-ADS-COLON", "attack", "path", "E_SOURCE_MANIFEST", "ads_colon"),
        ("PATH-RESERVED", "attack", "path", "E_SOURCE_MANIFEST", "reserved_name"),
        ("PATH-DOT-SEGMENT", "attack", "path", "E_SOURCE_MANIFEST", "dot_segment"),
        ("PATH-TRAVERSAL", "attack", "path", "E_SOURCE_MANIFEST", "traversal"),
        ("PATH-ABSOLUTE", "attack", "path", "E_SOURCE_MANIFEST", "absolute"),
        ("PATH-DUPLICATE", "attack", "path", "E_SOURCE_MANIFEST", "duplicate_path"),
        ("PATH-CASEFOLD-DUPLICATE", "attack", "path", "E_SOURCE_MANIFEST", "casefold_duplicate"),
        ("TYPE-BYTES-BOOL", "attack", "type", "E_SOURCE_MANIFEST", "bytes_bool"),
        ("TYPE-BYTES-FLOAT", "attack", "type", "E_SOURCE_MANIFEST", "bytes_float"),
        ("TYPE-BYTES-STRING", "attack", "type", "E_SOURCE_MANIFEST", "bytes_string"),
        ("TYPE-BYTES-NULL", "attack", "type", "E_SOURCE_MANIFEST", "bytes_null"),
        ("TYPE-PATH-NUMBER", "attack", "type", "E_SOURCE_MANIFEST", "path_number"),
        ("TYPE-SHA-NUMBER", "attack", "type", "E_SOURCE_MANIFEST", "sha_number"),
        ("TYPE-BLOB-NUMBER", "attack", "type", "E_SOURCE_MANIFEST", "blob_number"),
        ("TYPE-ROOT-BOOL", "attack", "type", "E_SOURCE_ROOT", "root_bool"),
        ("TYPE-MANIFEST-BLOB-BOOL", "attack", "type", "E_SOURCE_MANIFEST", "manifest_blob_bool"),
        ("IDENTITY-SHA-MISMATCH", "attack", "identity", "E_SOURCE_IDENTITY", "sha_mismatch"),
        ("IDENTITY-BLOB-MISMATCH", "attack", "identity", "E_SOURCE_IDENTITY", "blob_mismatch"),
        ("IDENTITY-BYTES-MISMATCH", "attack", "identity", "E_SOURCE_IDENTITY", "bytes_mismatch"),
        ("ROW-EXTRA-FIELD", "attack", "schema", "E_SOURCE_MANIFEST", "row_extra_field"),
        ("ARTIFACTS-OBJECT", "attack", "schema", "E_SOURCE_MANIFEST", "artifacts_object"),
        ("ARTIFACTS-EMPTY", "attack", "schema", "E_SOURCE_MANIFEST", "artifacts_empty"),
        ("ROOT-WRONG", "attack", "root", "E_SOURCE_ROOT", "root_bad"),
        ("JSON-DUPLICATE-TOP-KEY", "attack", "json", "E_DUPLICATE_KEY", "duplicate_top_key"),
        ("JSON-DUPLICATE-ROW-KEY", "attack", "json", "E_DUPLICATE_KEY", "duplicate_row_key"),
        ("JSON-MALFORMED", "attack", "json", "E_JSON", "malformed_json"),
        ("JSON-INVALID-UTF8", "attack", "json", "E_UTF8", "invalid_utf8"),
        ("JSON-NONFINITE", "attack", "json", "E_NONFINITE", "nonfinite"),
        ("JSON-TOP-LEVEL-LIST", "attack", "json", "E_SOURCE_MANIFEST", "top_level_list"),
        ("FS-FINAL-SYMLINK", "attack", "filesystem", "E_SOURCE_FILE", "final_symlink"),
        ("FS-HARDLINK", "attack", "filesystem", "E_SOURCE_FILE", "hardlink"),
        ("FS-FIFO", "attack", "filesystem", "E_SOURCE_FILE", "fifo"),
        ("FS-DIRECTORY", "attack", "filesystem", "E_SOURCE_FILE", "directory"),
        ("FS-ROOT-SYMLINK", "attack", "filesystem", "E_SOURCE_FILE", "root_symlink"),
        ("FS-PARENT-SYMLINK", "attack", "filesystem", "E_SOURCE_FILE", "parent_symlink"),
        ("FS-UNBOUND-EXTRA-FILE", "attack", "filesystem", "E_SOURCE_MANIFEST", "extra_file"),
        ("META-MISSING-ARTIFACT-COUNT", "attack", "contradiction", "E_SOURCE_MANIFEST", "missing_artifact_count"),
        ("META-WRONG-ARTIFACT-COUNT", "attack", "contradiction", "E_SOURCE_MANIFEST", "artifact_count_wrong"),
        ("META-CONTRADICTORY-FLAGS", "attack", "contradiction", "E_SOURCE_MANIFEST", "contradictory_flags"),
    ]
    before = sorted(int(x) for x in os.listdir("/proc/self/fd") if x.isdigit())
    outcomes = []
    for case_id, kind, family, expected, mutation in specs:
        try:
            actual = manifest_case(module, mutation)
        except BaseException as exc:
            actual = "HARNESS_UNTYPED_" + type(exc).__name__
        outcomes.append({"id": case_id, "class": kind, "family": family,
                         "expected": expected, "actual": actual, "pass": actual == expected})
    # Repeat enough ordinary calls to make a descriptor leak observable.
    for _ in range(128):
        manifest_case(module, "valid")
        manifest_case(module, "final_symlink")
    after = sorted(int(x) for x in os.listdir("/proc/self/fd") if x.isdigit())
    failed = [x for x in outcomes if not x["pass"]]
    attacks = [x for x in outcomes if x["class"] == "attack"]
    controls = [x for x in outcomes if x["class"] == "control"]
    unsafe = [x for x in failed if x["class"] == "attack"]
    false_rejects = [x for x in failed if x["class"] == "control"]
    untyped = [x for x in outcomes if "UNTYPED" in str(x["actual"])]
    descriptor_clean = before == after and replay_one.get("descriptor_delta") == [] and replay_two.get("descriptor_delta") == []
    blockers = [{"id": f"C91-SAF-{index:03d}", "case": item["id"],
                 "family": item["family"], "expected": item["expected"],
                 "actual": item["actual"], "blocking": True}
                for index, item in enumerate(failed, 1)]
    decision = "PASS_BOUNDED" if (not failed and not untyped and replay_identical and replay_counts_ok and descriptor_clean) else "REJECT"
    return {
        "schema_version": "project-om.rpv009-v14-safety-review-recovery.v1",
        "runtime_id": RUNTIME_ID, "task_id": TASK_ID,
        "team_id": "safety_ethics_governance", "role": "skeptic_red_team",
        "started_at": STARTED_AT,
        "finished_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source_authentication": source,
        "retained_replay": {"runs": 2, "byte_identical_with_published": replay_identical,
                            "sha256_each": sha256(raw_one) if replay_identical else None,
                            "counts_match": replay_counts_ok,
                            "retained_v10": "120/120 x2", "retained_v11": "17/17 x2",
                            "retained_v12": "23/23", "retained_v13": "12/12 x2",
                            "fresh_v14": "12/12 x2"},
        "fresh_cases": outcomes,
        "counts": {"fresh_total": len(outcomes), "fresh_passed": len(outcomes)-len(failed),
                   "fresh_failed": len(failed), "attacks": len(attacks), "controls": len(controls),
                   "unsafe_accepts_or_untyped_attacks": len(unsafe), "false_rejects": len(false_rejects),
                   "untyped_exceptions": len(untyped), "blocking_findings": len(blockers),
                   "descriptor_stress_calls": 256},
        "cleanup": {"descriptor_before": before, "descriptor_after": after,
                    "descriptor_delta": sorted(set(before) ^ set(after)), "pass": descriptor_clean},
        "blockers": blockers,
        "contradiction": {"present": bool(blockers),
                          "relation": "candidate local matrix passed but independent fresh Safety acceptance fails" if blockers else "none",
                          "promotion_allowed": False},
        "decision": decision, "scope": "OFFLINE_SYNTHETIC_EXACT_HEAD_SAFETY_ONLY",
        "retained_gates": {"phase1": "IN_PROGRESS", "RPV-009": "OPEN_BLOCKING_OPERATIONAL",
                           "SYSTEM-SAFETY": "REJECT", "vishnu": "REJECTED", "freeze": "REJECTED",
                           "mahesh": "DIGITAL_ONLY", "metrology": "BLOCKED",
                           "source_bodies_verified": "0/4", "external_authority": "NOT_DEPLOYED_NOT_VERIFIED",
                           "positive_path": "TEST_DOUBLE_ONLY"},
        "limitations": ["No external authority or source body was accessed or authenticated.",
                        "This is bounded offline synthetic parser/filesystem QA, not scientific or production certification.",
                        "The exact published target and prior failures were read only."],
        "next_task": "separately versioned remediation of every C91-SAF blocker; Metrology remains blocked",
    }


def main() -> int:
    result = execute_review()
    (ROOT / "cases.json").write_bytes(canonical(result["fresh_cases"]) + b"\n")
    (ROOT / "result.json").write_bytes(canonical(result) + b"\n")
    return 0 if result["decision"] == "PASS_BOUNDED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
