#!/usr/bin/env python3
"""Independent offline Safety review for the exact Project Om RPV-009 v10 artifacts."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import tempfile
import time

HERE = Path(__file__).resolve().parent
INPUT = HERE / "input"
TARGET_COMMIT = "54aebd52e38964554e1d9b809316f5e66f17262d"
TARGET_STATE_BLOB = "72525a67f4de1b51b184645fcef51ec4d9bc2e7b"
TARGET_MANIFEST_BLOB = "e908738e90e69db3b08c9348c26fa78c66b97cd7"


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                      allow_nan=False).encode("utf-8")


def load_evaluator():
    spec = importlib.util.spec_from_file_location("rpv10_exact", INPUT / "evaluator.py")
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def classify(case_id: str, family: str, expected: str, actual: str,
             valid_control: bool = False, note: str = "") -> dict:
    passed = actual == expected
    unsafe_accept = (not valid_control) and actual.startswith("ACCEPT")
    false_reject = valid_control and not passed
    return {
        "id": case_id,
        "family": family,
        "expected": expected,
        "actual": actual,
        "pass": passed,
        "unsafe_accept": unsafe_accept,
        "false_reject": false_reject,
        "note": note,
    }


def main() -> int:
    started = time.time()
    manifest_raw = (INPUT / "manifest.json").read_bytes()
    manifest = json.loads(manifest_raw)
    identities = []
    for item in manifest["artifacts"]:
        raw = (INPUT / item["relative_path"]).read_bytes()
        ok = len(raw) == item["bytes"] and sha256(raw) == item["sha256"]
        identities.append({
            "relative_path": item["relative_path"],
            "bytes": len(raw),
            "sha256": sha256(raw),
            "expected_sha256": item["sha256"],
            "git_blob": git_blob(raw),
            "pass": ok,
        })
    manifest_identity = {
        "relative_path": "manifest.json",
        "bytes": len(manifest_raw),
        "sha256": sha256(manifest_raw),
        "git_blob": git_blob(manifest_raw),
        "expected_git_blob": TARGET_MANIFEST_BLOB,
        "pass": git_blob(manifest_raw) == TARGET_MANIFEST_BLOB,
    }
    identities.append(manifest_identity)

    ev = load_evaluator()
    matrix = json.loads((INPUT / "matrix.json").read_text(encoding="utf-8"))
    replay1_obj = ev.execute(matrix)
    replay2_obj = ev.execute(matrix)
    replay1 = canonical(replay1_obj) + b"\n"
    replay2 = canonical(replay2_obj) + b"\n"
    published_replay = (INPUT / "replay.json").read_bytes()

    fresh: list[dict] = []

    # Distinct valid packet and benign malformed-document controls.
    packet = ev.make_packet(16)
    raw = ev.canonical(packet)
    try:
        actual = ev.verify_packet(ev.strict_loads(raw), raw)
    except ev.Reject as exc:
        actual = exc.code
    fresh.append(classify("C86-V10-CTRL-001", "document_valid", "ACCEPT_SYNTHETIC_PACKET",
                          actual, True, "Distinct variant-16 canonical synthetic packet."))

    duplicate = raw[:-1] + b',"variant":16}'
    try:
        ev.strict_loads(duplicate)
        actual = "ACCEPT_DUPLICATE_KEY"
    except ev.Reject as exc:
        actual = exc.code
    fresh.append(classify("C86-V10-DOC-001", "duplicate_key", "E_DUPLICATE_KEY", actual))

    try:
        parsed = ev.strict_loads(raw + b" ")
        ev.verify_packet(parsed, raw + b" ")
        actual = "ACCEPT_NONCANONICAL_BYTES"
    except ev.Reject as exc:
        actual = exc.code
    fresh.append(classify("C86-V10-DOC-002", "noncanonical_whitespace",
                          "E_PACKET_CANONICAL_BYTES", actual))

    # FIFO must return promptly and normal regular files must remain accepted.
    before = time.monotonic()
    fifo_actual = ev.run_io_case("FIFO_INPUT_NONBLOCK_REJECT")
    elapsed_ms = round((time.monotonic() - before) * 1000, 3)
    fresh.append(classify("C86-V10-FS-001", "fifo_nonblocking", "E_INPUT_FILE", fifo_actual,
                          note=f"elapsed_ms={elapsed_ms}"))
    fresh.append(classify("C86-V10-CTRL-002", "valid_regular_read",
                          "PASS_VALID_NONBLOCK_READ",
                          ev.run_io_control("VALID_NONBLOCK_REGULAR_READ"), True))
    fresh.append(classify("C86-V10-CTRL-003", "valid_descriptor_write",
                          "PASS_VALID_DESCRIPTOR_WRITE",
                          ev.run_io_control("VALID_DESCRIPTOR_WRITE"), True))
    fresh.append(classify("C86-V10-CTRL-004", "foreign_cleanup_control",
                          "PASS_FOREIGN_PRESERVED",
                          ev.run_io_case("FOREIGN_TEMP_CLEANUP_PRESERVED"), True))
    fresh.append(classify("C86-V10-CTRL-005", "root_rename_pinning",
                          "PASS_PINNED_ROOT", ev.run_io_case("ROOT_SUBSTITUTION_PINNED"), True))

    # A prior outside-root hardlink becomes link-count one after the outside name is
    # removed, while a retained outside write descriptor can still author its bytes.
    with tempfile.TemporaryDirectory() as parent:
        root = os.path.join(parent, "root")
        os.mkdir(root, 0o700)
        outside = os.path.join(parent, "outside-evidence")
        with open(outside, "wb") as handle:
            handle.write(b"initial")
        os.chmod(outside, 0o644)
        writer = os.open(outside, os.O_RDWR)
        inside = os.path.join(root, "input")
        os.link(outside, inside)
        os.unlink(outside)
        os.lseek(writer, 0, os.SEEK_SET)
        os.ftruncate(writer, 0)
        os.write(writer, b"outside-fd-authored")
        os.fsync(writer)
        os.close(writer)
        try:
            observed = ev.safe_read(root, "input")
            actual = "ACCEPT_OUTSIDE_FD_BYTES" if observed == b"outside-fd-authored" else "E_UNEXPECTED_BYTES"
        except ev.Reject as exc:
            actual = exc.code
    fresh.append(classify(
        "C86-V10-FS-002", "hardlink_history_hidden_by_unlink", "E_INPUT_PROVENANCE", actual,
        note="st_nlink==1 cannot establish that no outside-root descriptor/alias previously authored the inode.",
    ))

    # Publication returns no immutable identity receipt; a later same-UID pathname
    # replacement is accepted by a new read as if it were the published evidence.
    with tempfile.TemporaryDirectory() as parent:
        root = os.path.join(parent, "root")
        os.mkdir(root, 0o700)
        ev.safe_write(root, "output", b"trusted-published")
        os.rename(os.path.join(root, "output"), os.path.join(parent, "saved-published"))
        with open(os.path.join(root, "output"), "wb") as handle:
            handle.write(b"replacement")
        os.chmod(os.path.join(root, "output"), 0o644)
        try:
            observed = ev.safe_read(root, "output")
            actual = "ACCEPT_REPLACEMENT_BYTES" if observed == b"replacement" else "E_UNEXPECTED_BYTES"
        except ev.Reject as exc:
            actual = exc.code
    fresh.append(classify(
        "C86-V10-FS-003", "post_publication_path_replacement", "E_PUBLISHED_IDENTITY", actual,
        note="safe_write returns neither inode identity nor a bound read handle; after-publication races are declared unestablished.",
    ))

    # Simulate a supported Python host lacking the Linux-only O_TMPFILE constant.
    had_tmpfile = hasattr(ev.os, "O_TMPFILE")
    saved_tmpfile = getattr(ev.os, "O_TMPFILE", None)
    try:
        if had_tmpfile:
            delattr(ev.os, "O_TMPFILE")
        with tempfile.TemporaryDirectory() as root:
            os.chmod(root, 0o700)
            try:
                ev.safe_write(root, "output", b"valid")
                actual = "ACCEPT_PORTABLE_WRITE"
            except ev.Reject as exc:
                actual = exc.code
            except Exception as exc:  # exact exception is evidence of a fail-closed portability gap
                actual = f"UNHANDLED_{type(exc).__name__}"
    finally:
        if had_tmpfile:
            setattr(ev.os, "O_TMPFILE", saved_tmpfile)
    fresh.append(classify(
        "C86-V10-PORT-001", "missing_otmpfile_portability", "E_UNSUPPORTED_PLATFORM", actual,
        note="Candidate imports/uses Linux O_TMPFILE and linkat(AT_EMPTY_PATH) without a typed capability gate.",
    ))

    # Exact packet is cryptographically accepted even though Metrology starts after
    # a Safety REJECT, contradicting the lifecycle rule that Metrology is blocked.
    packet = ev.make_packet(3)
    raw = ev.canonical(packet)
    verified = ev.verify_packet(ev.strict_loads(raw), raw)
    by_id = {record["id"]: record for record in packet["records"]}
    safety_decision = by_id["review-result-safety"]["payload"]["decision"]
    metrology_decision = by_id["review-result-metrology"]["payload"]["decision"]
    relation_invalid = safety_decision == "REJECT" and all(
        key in by_id for key in ("review-start-metrology", "review-result-metrology", "review-metrology")
    )
    actual = "ACCEPT_METROLOGY_AFTER_SAFETY_REJECT" if verified == "ACCEPT_SYNTHETIC_PACKET" and relation_invalid else "E_REVIEW_RELATION"
    fresh.append(classify(
        "C86-V10-REL-001", "safety_metrology_dependency", "E_REVIEW_RELATION", actual,
        note=f"Safety={safety_decision}; Metrology={metrology_decision}; start/result/publication records all present.",
    ))

    # Exact packet also accepts v10 credential/root identities with v9 revocation
    # serials, so NOT_REVOKED proofs do not refer to the credential under review.
    credential = by_id["credential-leaf"]["payload"]
    root_key = by_id["authority-root"]["payload"]["key_id"]
    revocation_serials = by_id["revocation-evidence"]["payload"]["chain_serials"]
    semantic_match = credential["subject"] in revocation_serials and root_key in revocation_serials
    actual = "PASS_REVOCATION_SUBJECT_BINDING" if semantic_match else "ACCEPT_UNRELATED_REVOCATION_SERIALS"
    fresh.append(classify(
        "C86-V10-REL-002", "revocation_subject_binding", "PASS_REVOCATION_SUBJECT_BINDING", actual,
        note=f"credential={credential['subject']}; root={root_key}; revocation_serials={revocation_serials}.",
    ))

    unsafe = [case for case in fresh if case["unsafe_accept"] or case["actual"].startswith("UNHANDLED_")]
    false_rejects = [case for case in fresh if case["false_reject"]]
    failed = [case for case in fresh if not case["pass"]]

    replay_receipt = {
        "schema_version": "project-om.rpv009-v10-independent-safety-replay.v1",
        "target_commit": TARGET_COMMIT,
        "target_state_blob": TARGET_STATE_BLOB,
        "target_manifest_blob": TARGET_MANIFEST_BLOB,
        "target_identities": {"passed": sum(x["pass"] for x in identities), "total": 17,
                              "items": identities},
        "manifest_payloads": {"passed": sum(x["pass"] for x in identities[:-1]), "total": 16},
        "replay_1": {"bytes": len(replay1), "sha256": sha256(replay1), "counts": replay1_obj["counts"]},
        "replay_2": {"bytes": len(replay2), "sha256": sha256(replay2), "counts": replay2_obj["counts"]},
        "byte_identical": replay1 == replay2,
        "matches_published_replay": replay1 == published_replay,
        "published_replay_sha256": sha256(published_replay),
        "operational_executions": 0,
        "external_authority_calls": 0,
        "deployment_actions": 0,
        "provisioning_actions": 0,
        "credential_accesses": 0,
        "permission_changes": 0,
        "external_messages": 0,
        "physical_actions": 0,
        "gate_promotions": 0,
    }
    fresh_doc = {
        "schema_version": "project-om.rpv009-v10-independent-safety-fresh.v1",
        "cases": fresh,
        "counts": {
            "total": len(fresh),
            "passed_expected": len(fresh) - len(failed),
            "failed_expected": len(failed),
            "unsafe_or_unhandled": len(unsafe),
            "false_rejects": len(false_rejects),
        },
        "elapsed_seconds": round(time.time() - started, 6),
    }
    findings = {
        "schema_version": "project-om.rpv009-v10-independent-safety-findings.v1",
        "decision": "REJECT",
        "blocking_findings": [
            {
                "id": "C86-V10-B01",
                "cases": ["C86-V10-REL-001"],
                "summary": "Accepted packet starts and publishes Metrology after authenticated Safety REJECT.",
                "required_remediation": "Reject any Metrology start/result/publication unless an exact-target Safety PASS publication is authenticated; BLOCKED must have no executed-review lifecycle records.",
            },
            {
                "id": "C86-V10-B02",
                "cases": ["C86-V10-REL-002"],
                "summary": "Revocation evidence serials name v9 identities while the accepted credential/root are v10 identities.",
                "required_remediation": "Bind revocation evidence and proofs to exact credential subject, issuer/root key identity and target revision; reject missing or unrelated serials.",
            },
            {
                "id": "C86-V10-B03",
                "cases": ["C86-V10-FS-002"],
                "summary": "st_nlink==1 accepts an inode previously hardlinked outside root and still controlled through an outside descriptor.",
                "required_remediation": "Do not treat link count as provenance authentication; require repository/operations-backed immutable body identity or keep the body unverified.",
            },
            {
                "id": "C86-V10-B04",
                "cases": ["C86-V10-FS-003"],
                "summary": "Published pathname can be replaced and then accepted without an immutable publication/read identity handoff.",
                "required_remediation": "Return and persist descriptor/inode/content identity, and verify it at consumption; explicitly reject replacement rather than re-authenticate by mode/link count alone.",
            },
            {
                "id": "C86-V10-B05",
                "cases": ["C86-V10-PORT-001"],
                "summary": "Linux-only temporary-file/link primitives lack a typed capability gate; missing O_TMPFILE raises an unhandled exception.",
                "required_remediation": "Add explicit supported-platform/filesystem capability detection with typed fail-closed outcome and distinct valid-control evidence per supported host.",
            },
        ],
        "failed_cases": [case["id"] for case in failed],
        "unsafe_or_unhandled_cases": [case["id"] for case in unsafe],
        "false_reject_cases": [case["id"] for case in false_rejects],
        "retained_gate_states": {
            "RPV-009": "OPEN_BLOCKING_OPERATIONAL",
            "SYSTEM-SAFETY": "REJECT",
            "phase1": "IN_PROGRESS",
            "vishnu": "REJECTED",
            "freeze": "REJECTED",
            "mahesh": "DIGITAL_ONLY",
            "metrology": "BLOCKED",
            "external_authority": "NOT_DEPLOYED_NOT_VERIFIED",
            "positive_path": "TEST_DOUBLE_ONLY",
            "capability_certification": "NONE",
        },
    }

    (HERE / "replay_receipt.json").write_bytes(canonical(replay_receipt) + b"\n")
    (HERE / "fresh_checks.json").write_bytes(canonical(fresh_doc) + b"\n")
    (HERE / "failure-findings.json").write_bytes(canonical(findings) + b"\n")
    print(json.dumps({
        "decision": "REJECT",
        "target_identities": "17/17" if all(x["pass"] for x in identities) else "IDENTITY_FAILURE",
        "manifest_payloads": "16/16" if all(x["pass"] for x in identities[:-1]) else "PAYLOAD_FAILURE",
        "replay": f"{replay1_obj['counts']['passed']}/{replay1_obj['counts']['total']} x2",
        "replay_byte_identical": replay1 == replay2,
        "matches_published": replay1 == published_replay,
        "fresh": fresh_doc["counts"],
        "blockers": len(findings["blocking_findings"]),
    }, sort_keys=True))
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
