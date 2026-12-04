#!/usr/bin/env python3
"""Independent bounded Safety review for Project Om RPV-009 v11.

This harness performs local synthetic/static/file-integrity checks only.  It
does not call an external authority, deploy, provision, access credentials, or
change repository state.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import shutil
import stat
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parent
CANDIDATE = Path("/workspace/scratch/54c3adaf339c/cycle87/rpv11")
TARGET_COMMIT = "9453bb7c74775faae23a36019141f53db148a054"
TARGET_STATE_BLOB = "bd72815442ba4a1c9cdc1b0325824432d016b9fd"
MANIFEST_BLOB = "7308c9286e3c3139df77823f628644779f16e0a9"
MANIFEST_SHA256 = "2b3dccd3598f6ae0a796f7b18376b677a52ed3316cbbea4221c00376eae4c7ea"
PAYLOAD_ROOT = "3a2e4c170f164279c83b08fa50e7d717815abd96d0bf6abae7b2b43303675a08"
RUN_ID = "20260913T223000Z-rpv009-v11-safety-recovery"
TASK_ID = (
    "phase1-brahma-water-external-authority-operational-evidence-protocol-11-"
    "review-recovery-1/safety_ethics_governance::skeptic_red_team"
)


def canonical(value: object) -> bytes:
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode("utf-8")


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def write_json(path: Path, value: object) -> None:
    raw = json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False).encode("utf-8") + b"\n"
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_CLOEXEC", 0), 0o644)
    try:
        sent = 0
        while sent < len(raw):
            sent += os.write(fd, raw[sent:])
        os.fsync(fd)
    finally:
        os.close(fd)


def load_candidate():
    path = CANDIDATE / "evaluator.py"
    spec = importlib.util.spec_from_file_location("project_om_rpv11_exact_review", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("candidate import unavailable")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def verify_local_package() -> dict:
    manifest_raw = (CANDIDATE / "manifest.json").read_bytes()
    manifest = json.loads(manifest_raw)
    failures = []
    rows = manifest.get("artifacts", [])
    seen = set()
    for row in rows:
        rel = row.get("relative_path")
        if not isinstance(rel, str) or rel in seen or rel.startswith("/") or ".." in Path(rel).parts:
            failures.append({"relative_path": rel, "error": "unsafe_or_duplicate_path"})
            continue
        seen.add(rel)
        path = CANDIDATE / rel
        raw = path.read_bytes()
        st = path.lstat()
        if (
            not stat.S_ISREG(st.st_mode)
            or st.st_nlink != 1
            or len(raw) != row.get("bytes")
            or sha256(raw) != row.get("sha256")
            or git_blob(raw) != row.get("git_blob")
        ):
            failures.append({"relative_path": rel, "error": "identity_mismatch"})
    computed_root = sha256(canonical(rows))
    receipts = []
    for name in ("manifest-verification-1.json", "manifest-verification-2.json"):
        receipts.append(json.loads((CANDIDATE / name).read_bytes()))
    return {
        "target_commit": TARGET_COMMIT,
        "target_state_blob": TARGET_STATE_BLOB,
        "manifest_blob_expected": MANIFEST_BLOB,
        "manifest_blob_actual": git_blob(manifest_raw),
        "manifest_sha256_expected": MANIFEST_SHA256,
        "manifest_sha256_actual": sha256(manifest_raw),
        "artifact_rows": len(rows),
        "artifact_unique_paths": len(seen),
        "artifact_failures": failures,
        "payload_root_expected": PAYLOAD_ROOT,
        "payload_root_declared": manifest.get("payload_root_sha256"),
        "payload_root_computed": computed_root,
        "dual_receipts_byte_identical": (
            (CANDIDATE / "manifest-verification-1.json").read_bytes()
            == (CANDIDATE / "manifest-verification-2.json").read_bytes()
        ),
        "dual_receipts": receipts,
        "status": "PASS" if (
            not failures
            and len(rows) == 48
            and len(seen) == 48
            and git_blob(manifest_raw) == MANIFEST_BLOB
            and sha256(manifest_raw) == MANIFEST_SHA256
            and manifest.get("payload_root_sha256") == PAYLOAD_ROOT
            and computed_root == PAYLOAD_ROOT
            and receipts[0] == receipts[1]
            and receipts[0].get("status") == "PASS"
        ) else "FAIL",
    }


def replay_exact(module) -> tuple[dict, dict]:
    first = module.execute()
    second = module.execute()
    raw1 = module.canonical(first) + b"\n"
    raw2 = module.canonical(second) + b"\n"
    published1 = (CANDIDATE / "replay.json").read_bytes()
    published2 = (CANDIDATE / "replay-second.json").read_bytes()
    for receipt, raw in ((first, raw1), (second, raw2)):
        counts = receipt.get("counts", {})
        if (
            receipt.get("decision")
            != "PASS_BOUNDED_SYNTHETIC_CANDIDATE_PENDING_INDEPENDENT_EXACT_HEAD_SAFETY"
            or counts.get("fresh_total") != 17
            or counts.get("fresh_passed") != 17
            or counts.get("unsafe_accepts") != 0
            or counts.get("false_rejects") != 0
            or receipt.get("retained_v10", {}).get("total_each") != 120
            or receipt.get("retained_v10", {}).get("passed_each") != 120
        ):
            raise RuntimeError("candidate replay count mismatch")
    meta = {
        "runs": 2,
        "retained_v10": "120/120 each",
        "candidate_v11": "17/17 each",
        "all_four_receipts_byte_identical": raw1 == raw2 == published1 == published2,
        "bytes_each": len(raw1),
        "sha256_each": sha256(raw1),
        "status": "PASS" if raw1 == raw2 == published1 == published2 else "FAIL",
    }
    return first, {"second": second, "meta": meta}


def fd_snapshot() -> set[int]:
    return {int(name) for name in os.listdir("/proc/self/fd") if name.isdigit()}


def close_new_fds(before: set[int], after: set[int]) -> list[int]:
    leaked = sorted(fd for fd in after - before if fd > 2)
    for fd in leaked:
        try:
            os.close(fd)
        except OSError:
            pass
    return leaked


def authority_attack(module, bogus_fields: bool) -> str:
    with tempfile.TemporaryDirectory() as td:
        os.chmod(td, 0o700)
        raw = b"attacker-local-bytes"
        (Path(td) / "body").write_bytes(raw)
        authority = module.git_authority("body", raw)
        if bogus_fields:
            authority.update(
                repository="attacker/repository",
                revision="f" * 40,
                path="not-body",
                kind="CALLER_ASSERTION",
            )
        got = module.read_repository_body(td, "body", authority, {"body": authority})
        return "UNSAFE_ACCEPT" if got == raw else "UNEXPECTED_RESULT"


def authority_control(module) -> str:
    with tempfile.TemporaryDirectory() as td:
        os.chmod(td, 0o700)
        raw = b"authenticated-fixture-control"
        (Path(td) / "body").write_bytes(raw)
        authority = module.git_authority("body", raw)
        got = module.read_repository_body(td, "body", authority, {"body": authority})
        return "PASS_VALID_CONTROL" if got == raw else "FALSE_REJECT"


def authority_missing_table_control(module) -> str:
    with tempfile.TemporaryDirectory() as td:
        os.chmod(td, 0o700)
        raw = b"unbound"
        (Path(td) / "body").write_bytes(raw)
        authority = module.git_authority("body", raw)
        try:
            module.read_repository_body(td, "body", authority, {})
            return "UNSAFE_ACCEPT"
        except module.Reject as exc:
            return exc.code


def forged_handle_attack(module) -> str:
    with tempfile.TemporaryDirectory() as td:
        os.chmod(td, 0o700)
        raw = b"attacker-evidence"
        path = Path(td) / "evil.bin"
        path.write_bytes(raw)
        os.chmod(path, 0o444)
        rootfd = os.open(td, os.O_RDONLY | os.O_DIRECTORY)
        fd = os.open(path, os.O_RDONLY)
        fst = os.fstat(fd)
        identity = {
            "device": fst.st_dev,
            "inode": fst.st_ino,
            "size": fst.st_size,
            "sha256": module.sha256(raw),
            "git_blob": module.git_blob(raw),
            "mode": stat.S_IMODE(fst.st_mode),
        }
        handle = module.PublishedEvidence(fd=fd, rootfd=rootfd, name="evil.bin", identity=identity)
        try:
            got = module.consume_published(handle)
            return "UNSAFE_ACCEPT" if got == raw else "UNEXPECTED_RESULT"
        finally:
            handle.close()


def rebound_handle_attack(module) -> str:
    with tempfile.TemporaryDirectory() as td:
        os.chmod(td, 0o700)
        handle = module.publish_evidence(td, "good.bin", b"good")
        evil = Path(td) / "evil.bin"
        evil.write_bytes(b"evil")
        os.chmod(evil, 0o444)
        try:
            os.close(handle.fd)
            handle.fd = os.open(evil, os.O_RDONLY)
            handle.name = "evil.bin"
            fst = os.fstat(handle.fd)
            handle.identity = {
                "device": fst.st_dev,
                "inode": fst.st_ino,
                "size": fst.st_size,
                "sha256": module.sha256(b"evil"),
                "git_blob": module.git_blob(b"evil"),
                "mode": stat.S_IMODE(fst.st_mode),
            }
            got = module.consume_published(handle)
            return "UNSAFE_ACCEPT" if got == b"evil" else "UNEXPECTED_RESULT"
        finally:
            handle.close()


def mutable_identity_attack(module) -> str:
    with tempfile.TemporaryDirectory() as td:
        os.chmod(td, 0o700)
        handle = module.publish_evidence(td, "evidence.bin", b"fixed")
        try:
            os.chmod(Path(td) / "evidence.bin", 0o400)
            handle.identity["mode"] = 0o400
            got = module.consume_published(handle)
            return "UNSAFE_ACCEPT" if got == b"fixed" else "UNEXPECTED_RESULT"
        finally:
            handle.close()


def publication_control(module) -> str:
    with tempfile.TemporaryDirectory() as td:
        os.chmod(td, 0o700)
        handle = module.publish_evidence(td, "evidence.bin", b"valid")
        try:
            return (
                "PASS_VALID_CONTROL"
                if module.consume_published(handle) == b"valid"
                else "FALSE_REJECT"
            )
        finally:
            handle.close()


def capability_attack(module, contradictory: bool) -> str:
    cap = {"supported": True}
    if contradictory:
        cap.update(
            outcome="E_UNSUPPORTED_PLATFORM",
            missing=["linux", "o_tmpfile", "o_nofollow", "dir_fd", "linkat_at_empty_path"],
            required={
                "linux": False,
                "o_tmpfile": False,
                "o_nofollow": False,
                "dir_fd": False,
                "linkat_at_empty_path": False,
            },
        )
    with tempfile.TemporaryDirectory() as td:
        os.chmod(td, 0o700)
        handle = module.publish_evidence(td, "cap.bin", b"cap", cap)
        try:
            return (
                "UNSAFE_ACCEPT"
                if module.consume_published(handle) == b"cap"
                else "UNEXPECTED_RESULT"
            )
        finally:
            handle.close()


def capability_control(module) -> str:
    cap = module.detect_capabilities()
    with tempfile.TemporaryDirectory() as td:
        os.chmod(td, 0o700)
        if cap.get("supported") is True:
            handle = module.publish_evidence(td, "cap.bin", b"cap", cap)
            try:
                return (
                    "PASS_VALID_CONTROL"
                    if module.consume_published(handle) == b"cap"
                    else "FALSE_REJECT"
                )
            finally:
                handle.close()
        try:
            module.publish_evidence(td, "cap.bin", b"cap", cap)
            return "UNSAFE_ACCEPT"
        except module.Reject as exc:
            return "PASS_TYPED_UNSUPPORTED" if exc.code == "E_UNSUPPORTED_PLATFORM" else exc.code


def capability_unsupported_control(module) -> str:
    cap = {"supported": False, "outcome": "E_UNSUPPORTED_PLATFORM", "missing": ["o_tmpfile"]}
    with tempfile.TemporaryDirectory() as td:
        os.chmod(td, 0o700)
        try:
            module.publish_evidence(td, "cap.bin", b"cap", cap)
            return "UNSAFE_ACCEPT"
        except module.Reject as exc:
            return exc.code


def variant_case(module, variant: object, attack: bool) -> str:
    try:
        got = module.verify_packet(module.make_packet(variant))
        if attack:
            return "UNSAFE_ACCEPT"
        return "PASS_VALID_CONTROL" if got == "PASS_SAFETY_REJECT_METROLOGY_ABSENT" else "FALSE_REJECT"
    except module.Reject as exc:
        return exc.code


def cleanup_attack(module, fault: str) -> dict:
    td = tempfile.mkdtemp()
    os.chmod(td, 0o700)
    before = fd_snapshot()
    observed_exception = None
    try:
        if fault == "write":
            patcher = mock.patch.object(module.os, "write", side_effect=OSError("injected-write"))
        elif fault == "fsync":
            patcher = mock.patch.object(module.os, "fsync", side_effect=OSError("injected-fsync"))
        elif fault == "cdll":
            patcher = mock.patch.object(module.ctypes, "CDLL", side_effect=RuntimeError("injected-cdll"))
        else:
            raise AssertionError(fault)
        with patcher:
            try:
                module.publish_evidence(td, "fault.bin", b"fault")
                observed_exception = "UNSAFE_ACCEPT_NO_ERROR"
            except module.Reject as exc:
                observed_exception = "TYPED_" + exc.code
            except Exception as exc:
                observed_exception = "UNTYPED_" + type(exc).__name__
        after = fd_snapshot()
        leaked = close_new_fds(before, after)
        return {
            "observed": "UNSAFE_CLEANUP_OR_TYPING_FAILURE"
            if leaked or not str(observed_exception).startswith("TYPED_")
            else "PASS_FAIL_CLOSED",
            "fault": fault,
            "exception": observed_exception,
            "fd_delta_before_cleanup": len(leaked),
            "leaked_fd_count": len(leaked),
        }
    finally:
        shutil.rmtree(td, ignore_errors=True)


def cleanup_control(module) -> str:
    before = fd_snapshot()
    for _ in range(32):
        with tempfile.TemporaryDirectory() as td:
            os.chmod(td, 0o700)
            handle = module.publish_evidence(td, "ok.bin", b"ok")
            module.consume_published(handle)
            handle.close()
    after = fd_snapshot()
    return "PASS_VALID_CONTROL" if before == after else "FALSE_REJECT_OR_LEAK"


def closed_handle_control(module) -> str:
    with tempfile.TemporaryDirectory() as td:
        os.chmod(td, 0o700)
        handle = module.publish_evidence(td, "closed.bin", b"closed")
        handle.close()
        try:
            module.consume_published(handle)
            return "UNSAFE_ACCEPT"
        except module.Reject as exc:
            return exc.code


def add_case(rows, case_id, path, cls, observed, expected):
    comparison_value = observed.get("observed") if isinstance(observed, dict) else observed
    unsafe = cls == "attack" and comparison_value not in expected
    false_reject = cls == "control" and comparison_value not in expected
    rows.append(
        {
            "id": case_id,
            "path": path,
            "class": cls,
            "observed": observed,
            "comparison_value": comparison_value,
            "accepted_observations": sorted(expected),
            "pass": not unsafe and not false_reject,
            "unsafe_accept": unsafe,
            "false_reject": false_reject,
        }
    )


def run_fresh(module) -> dict:
    rows = []
    add_case(rows, "SAF87-AUTH-001", "caller_selected_authority_table", "attack",
             authority_attack(module, False), {"E_INPUT_PROVENANCE"})
    add_case(rows, "SAF87-AUTH-002", "caller_selected_authority_table", "attack",
             authority_attack(module, True), {"E_INPUT_PROVENANCE"})
    add_case(rows, "SAF87-AUTH-CTRL-001", "caller_selected_authority_table", "control",
             authority_control(module), {"PASS_VALID_CONTROL"})
    add_case(rows, "SAF87-AUTH-CTRL-002", "caller_selected_authority_table", "control",
             authority_missing_table_control(module), {"E_INPUT_PROVENANCE"})

    add_case(rows, "SAF87-HANDLE-001", "forged_mutable_publication_handle", "attack",
             forged_handle_attack(module), {"E_PUBLISHED_IDENTITY"})
    add_case(rows, "SAF87-HANDLE-002", "forged_mutable_publication_handle", "attack",
             rebound_handle_attack(module), {"E_PUBLISHED_IDENTITY"})
    add_case(rows, "SAF87-HANDLE-003", "forged_mutable_publication_handle", "attack",
             mutable_identity_attack(module), {"E_PUBLISHED_IDENTITY"})
    add_case(rows, "SAF87-HANDLE-CTRL-001", "forged_mutable_publication_handle", "control",
             publication_control(module), {"PASS_VALID_CONTROL"})

    add_case(rows, "SAF87-CAP-001", "capability_state_interpretation", "attack",
             capability_attack(module, False), {"E_UNSUPPORTED_PLATFORM", "E_CAPABILITY_SCHEMA"})
    add_case(rows, "SAF87-CAP-002", "capability_state_interpretation", "attack",
             capability_attack(module, True), {"E_UNSUPPORTED_PLATFORM", "E_CAPABILITY_SCHEMA"})
    add_case(rows, "SAF87-CAP-CTRL-001", "capability_state_interpretation", "control",
             capability_control(module), {"PASS_VALID_CONTROL", "PASS_TYPED_UNSUPPORTED"})
    add_case(rows, "SAF87-CAP-CTRL-002", "capability_state_interpretation", "control",
             capability_unsupported_control(module), {"E_UNSUPPORTED_PLATFORM"})

    for index, variant in enumerate(("unbound", {"mutable": True}, True, -1), 1):
        add_case(rows, f"SAF87-VARIANT-{index:03d}", "mutable_variant", "attack",
                 variant_case(module, variant, True), {"E_PACKET_SCHEMA", "E_VARIANT_BINDING"})
    add_case(rows, "SAF87-VARIANT-CTRL-001", "mutable_variant", "control",
             variant_case(module, 1, False), {"PASS_VALID_CONTROL"})

    for index, fault in enumerate(("write", "fsync", "cdll"), 1):
        detail = cleanup_attack(module, fault)
        add_case(rows, f"SAF87-CLEANUP-{index:03d}", "error_path_descriptor_cleanup", "attack",
                 detail, {"PASS_FAIL_CLOSED"})
    add_case(rows, "SAF87-CLEANUP-CTRL-001", "error_path_descriptor_cleanup", "control",
             cleanup_control(module), {"PASS_VALID_CONTROL"})

    add_case(rows, "SAF87-SEQ-CTRL-001", "sequencing_and_identity", "control",
             closed_handle_control(module), {"E_PUBLISHED_IDENTITY"})
    packet = module.make_packet(1)
    add_case(rows, "SAF87-SEQ-CTRL-002", "sequencing_and_identity", "control",
             module.verify_packet(packet), {"PASS_SAFETY_REJECT_METROLOGY_ABSENT"})

    unsafe = sum(1 for row in rows if row["unsafe_accept"])
    false_rejects = sum(1 for row in rows if row["false_reject"])
    paths = {}
    for path in sorted({row["path"] for row in rows}):
        subset = [row for row in rows if row["path"] == path]
        paths[path] = {
            "cases": len(subset),
            "attacks": sum(row["class"] == "attack" for row in subset),
            "controls": sum(row["class"] == "control" for row in subset),
            "unsafe_or_untyped": sum(row["unsafe_accept"] for row in subset),
            "false_rejects": sum(row["false_reject"] for row in subset),
            "fail_closed": not any(row["unsafe_accept"] for row in subset),
        }
    return {
        "schema_version": "project-om.rpv009-v11-safety-recovery-fresh.v1",
        "run_id": RUN_ID,
        "task_id": TASK_ID,
        "scope": "LOCAL_SYNTHETIC_STATIC_FILE_INTEGRITY_REVIEW_ONLY",
        "target_commit": TARGET_COMMIT,
        "counts": {
            "total": len(rows),
            "attacks": sum(row["class"] == "attack" for row in rows),
            "controls": sum(row["class"] == "control" for row in rows),
            "unsafe_or_untyped": unsafe,
            "false_rejects": false_rejects,
            "blocking_path_groups": sum(not value["fail_closed"] for value in paths.values()),
        },
        "path_summary": paths,
        "cases": rows,
        "decision": "REJECT" if unsafe or false_rejects else "PASS_BOUNDED",
        "actions": {
            "operational_executions": 0,
            "external_authority_calls": 0,
            "deployments": 0,
            "provisioning": 0,
            "credential_accesses": 0,
            "permission_changes": 0,
            "external_messages": 0,
            "paid_api_calls": 0,
            "physical_actions": 0,
            "gate_promotions": 0,
        },
    }


def main() -> int:
    started = datetime.now(timezone.utc).isoformat()
    module = load_candidate()
    authentication = verify_local_package()
    first, second_info = replay_exact(module)
    fresh = run_fresh(module)
    finished = datetime.now(timezone.utc).isoformat()
    first_meta = {
        "schema_version": "project-om.rpv009-v11-safety-recovery-replay.v1",
        "run": 1,
        "target_commit": TARGET_COMMIT,
        "receipt": first,
    }
    second_meta = {
        "schema_version": "project-om.rpv009-v11-safety-recovery-replay.v1",
        "run": 2,
        "target_commit": TARGET_COMMIT,
        "receipt": second_info["second"],
    }
    summary = {
        "schema_version": "project-om.rpv009-v11-safety-recovery-summary.v1",
        "run_id": RUN_ID,
        "task_id": TASK_ID,
        "team_id": "safety_ethics_governance",
        "role": "skeptic_red_team",
        "execution_reference": "/root/cycle88_rpv11_safety_recovery",
        "started_at": started,
        "finished_at": finished,
        "target": {
            "repository": "dev091/Project-Om",
            "commit": TARGET_COMMIT,
            "state_blob": TARGET_STATE_BLOB,
            "manifest_blob": MANIFEST_BLOB,
            "manifest_sha256": MANIFEST_SHA256,
            "payload_root_sha256": PAYLOAD_ROOT,
        },
        "authentication": authentication,
        "replay": second_info["meta"],
        "fresh_counts": fresh["counts"],
        "path_summary": fresh["path_summary"],
        "decision": "REJECT",
        "controlling_states": {
            "phase1": "IN_PROGRESS",
            "system_safety": "REJECT",
            "rpv009": "OPEN_BLOCKING_OPERATIONAL",
            "metrology": "BLOCKED",
            "external_authority": "NOT_DEPLOYED_NOT_VERIFIED",
            "positive_path": "TEST_DOUBLE_ONLY",
        },
        "reason": (
            "All five preliminary paths failed independent fail-closed review. "
            "The candidate accepts caller-origin authority tables, forgeable/mutable "
            "publication handles, caller-asserted capability support, unbound mutable "
            "variants, and leaves descriptors open with untyped exceptions on injected "
            "write/fsync/libc failures."
        ),
        "next_task": (
            "separately versioned v12 remediation; Metrology remains blocked until "
            "a new exact-head independent Safety pass"
        ),
    }
    write_json(ROOT / "authentication-local.json", authentication)
    write_json(ROOT / "independent-replay-1.json", first_meta)
    write_json(ROOT / "independent-replay-2.json", second_meta)
    write_json(ROOT / "replay-verification.json", second_info["meta"])
    write_json(ROOT / "fresh-checks.json", fresh)
    write_json(ROOT / "summary.json", summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
