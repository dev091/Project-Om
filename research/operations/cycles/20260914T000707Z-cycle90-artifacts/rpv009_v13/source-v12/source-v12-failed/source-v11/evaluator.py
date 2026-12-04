#!/usr/bin/env python3
"""Project Om RPV-009 v11 offline candidate evaluator.

Synthetic, analytical verification only.  No network, subprocess, credential
store, deployment, provisioning, external authority, or physical action exists
in this module.  The embedded keys and serials are test fixtures.
"""

from __future__ import annotations

import argparse
import ctypes
import hashlib
import importlib.util
import json
import os
import stat
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

RUNTIME_ID = "20260913T220000Z-rpv009-v11"
TASK_ID = "phase1-brahma-water-external-authority-operational-evidence-protocol-11-recovery/scientific_computing::computational_scientist"
SCHEMA = "project-om.rpv009-v11-evaluator.v1"
ROOT = Path(__file__).resolve().parent
MAX_BYTES = 1_048_576
TARGET_REVISION = "54aebd52e38964554e1d9b809316f5e66f17262d"
TARGET_STATE_BLOB = "72525a67f4de1b51b184645fcef51ec4d9bc2e7b"
V10_MANIFEST_BLOB = "e908738e90e69db3b08c9348c26fa78c66b97cd7"
RECOVERY_COMMIT = "d864512cfd9e6d37e56d409528581f3fba8a6b15"
RECOVERY_STATE_BLOB = "b6d8a6622cdebb491bd39487233db098ec1d86c4"
RECOVERY_MANIFEST_BLOB = "8ac39caaa2673a931b3a2076523987eda818daf2"
RECOVERY_PAYLOAD_ROOT = "b0f05e5de88ff3b0b368cbfc4b55f2c078a8fc3f633042da5c0a521ec27d2ade"

GATES = {
    "RPV-009": "OPEN_BLOCKING_OPERATIONAL",
    "SYSTEM-SAFETY": "REJECT",
    "external_authority": "NOT_DEPLOYED_NOT_VERIFIED",
    "positive_path": "TEST_DOUBLE_ONLY",
    "phase1": "IN_PROGRESS",
    "vishnu": "REJECTED",
    "freeze": "REJECTED",
    "mahesh": "DIGITAL_ONLY",
    "metrology": "BLOCKED",
    "capability_certification": "NONE",
}

EXPECTED_BLOCKERS = {
    "C86-V10-B01", "C86-V10-B02", "C86-V10-B03", "C86-V10-B04", "C86-V10-B05"
}


class Reject(Exception):
    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")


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
            if key in out:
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
        if not stat.S_ISREG(st.st_mode) or st.st_size > MAX_BYTES or st.st_nlink != 1:
            raise Reject("E_SOURCE_FILE")
        raw = path.read_bytes()
        if len(raw) != st.st_size:
            raise Reject("E_SOURCE_FILE")
        return raw
    except Reject:
        raise
    except OSError as exc:
        raise Reject("E_SOURCE_FILE") from exc


def verify_manifest_package(directory: Path, expected_manifest_blob: str) -> dict:
    manifest_raw = _read_regular(directory / "manifest.json")
    if git_blob(manifest_raw) != expected_manifest_blob:
        raise Reject("E_SOURCE_MANIFEST")
    manifest = strict_json(manifest_raw)
    if type(manifest) is not dict or type(manifest.get("artifacts")) is not list:
        raise Reject("E_SOURCE_MANIFEST")
    verified = []
    for row in manifest["artifacts"]:
        if type(row) is not dict or type(row.get("relative_path")) is not str:
            raise Reject("E_SOURCE_MANIFEST")
        rel = row["relative_path"]
        if rel.startswith("/") or ".." in Path(rel).parts:
            raise Reject("E_SOURCE_MANIFEST")
        raw = _read_regular(directory / rel)
        if len(raw) != row.get("bytes") or sha256(raw) != row.get("sha256"):
            raise Reject("E_SOURCE_IDENTITY")
        if "git_blob" in row and git_blob(raw) != row["git_blob"]:
            raise Reject("E_SOURCE_IDENTITY")
        verified.append(rel)
    return {"manifest_git_blob": expected_manifest_blob,
            "payloads_verified": len(verified), "relative_paths": verified}


def authenticate_sources() -> dict:
    v10 = verify_manifest_package(ROOT / "source-v10", V10_MANIFEST_BLOB)
    recovery = verify_manifest_package(ROOT / "source-cycle86-recovery", RECOVERY_MANIFEST_BLOB)
    rm = strict_json(_read_regular(ROOT / "source-cycle86-recovery" / "manifest.json"))
    if rm.get("payload_root_sha256") != RECOVERY_PAYLOAD_ROOT or rm.get("payload_count") != 16:
        raise Reject("E_RECOVERY_ROOT")
    findings = strict_json(_read_regular(ROOT / "source-cycle86-recovery" / "v10-failure-findings-recomputed.json"))
    ids = {x.get("id") for x in findings.get("blocking_findings", []) if type(x) is dict}
    if findings.get("decision") != "REJECT" or ids != EXPECTED_BLOCKERS:
        raise Reject("E_SAFETY_FINDINGS")
    return {
        "repository": "dev091/Project-Om",
        "v10": {"commit": TARGET_REVISION, "state_blob": TARGET_STATE_BLOB,
                 "manifest": v10},
        "cycle86_recovery": {"commit": RECOVERY_COMMIT,
                              "state_blob": RECOVERY_STATE_BLOB,
                              "manifest": recovery,
                              "payload_root_sha256": RECOVERY_PAYLOAD_ROOT},
        "blockers_authenticated": "5/5",
    }


def load_v10():
    path = ROOT / "source-v10" / "evaluator.py"
    spec = importlib.util.spec_from_file_location("project_om_v10_exact", path)
    if spec is None or spec.loader is None:
        raise Reject("E_V10_IMPORT")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def replay_v10() -> dict:
    module = load_v10()
    matrix_raw = _read_regular(ROOT / "source-v10" / "matrix.json")
    matrix = strict_json(matrix_raw)
    receipts = [module.execute(matrix), module.execute(matrix)]
    raws = [module.canonical(x) + b"\n" for x in receipts]
    published = _read_regular(ROOT / "source-v10" / "replay.json")
    if raws[0] != raws[1] or raws[0] != published:
        raise Reject("E_V10_REPLAY")
    counts = receipts[0].get("counts", {})
    if counts.get("total") != 120 or counts.get("passed") != 120 or counts.get("failed") != 0:
        raise Reject("E_V10_REPLAY")
    return {"runs": 2, "total_each": 120, "passed_each": 120,
            "byte_identical": True, "bytes_each": len(raws[0]),
            "sha256": sha256(raws[0]), "receipt": receipts[0]}


def make_packet(variant: int = 1) -> dict:
    return {
        "schema_version": "project-om.rpv009-v11-synthetic-packet.v1",
        "mode": "SYNTHETIC_TEST_ONLY",
        "production_acceptance": False,
        "target_revision": TARGET_REVISION,
        "credential": {
            "issuer_key_id": "fixture-root-v11",
            "issuer_serial": "fixture-root-serial-v11",
            "subject": "fixture-leaf-v11",
            "subject_serial": "fixture-leaf-serial-v11",
            "target_revision": TARGET_REVISION,
            "roles": ["SYNTHETIC_OPERATOR"],
        },
        "revocation": {
            "issuer_key_id": "fixture-root-v11",
            "chain_serials": ["fixture-leaf-serial-v11", "fixture-root-serial-v11"],
            "statuses": ["GOOD", "GOOD"],
            "revoked_serials": [],
            "target_revision": TARGET_REVISION,
        },
        "safety": {
            "decision": "REJECT",
            "target_revision": TARGET_REVISION,
            "publication_commit": RECOVERY_COMMIT,
            "publication_manifest_blob": RECOVERY_MANIFEST_BLOB,
        },
        "metrology": {"state": "BLOCKED", "lifecycle_records": []},
        "variant": variant,
    }


def verify_packet(packet: object) -> str:
    expected = make_packet(packet.get("variant", -1) if type(packet) is dict else -1)
    if type(packet) is not dict or set(packet) != set(expected):
        raise Reject("E_PACKET_SCHEMA")
    if packet.get("mode") != "SYNTHETIC_TEST_ONLY" or packet.get("production_acceptance") is not False:
        raise Reject("E_SCOPE_ISOLATION")
    if packet.get("target_revision") != TARGET_REVISION:
        raise Reject("E_TARGET_BINDING")
    cred, rev, safety, metrology = (packet.get(k) for k in ("credential", "revocation", "safety", "metrology"))
    if type(cred) is not dict or canonical(cred) != canonical(expected["credential"]):
        raise Reject("E_CREDENTIAL_BINDING")
    if type(rev) is not dict or canonical(rev) != canonical(expected["revocation"]):
        raise Reject("E_REVOCATION_BINDING")
    if rev["chain_serials"] != [cred["subject_serial"], cred["issuer_serial"]] or rev["issuer_key_id"] != cred["issuer_key_id"]:
        raise Reject("E_REVOCATION_BINDING")
    if rev["target_revision"] != cred["target_revision"] or cred["target_revision"] != TARGET_REVISION:
        raise Reject("E_REVOCATION_BINDING")
    if type(safety) is not dict or canonical(safety) != canonical(expected["safety"]):
        raise Reject("E_SAFETY_BINDING")
    if safety["decision"] != "REJECT":
        raise Reject("E_SAFETY_BINDING")
    if type(metrology) is not dict or set(metrology) != {"state", "lifecycle_records"}:
        raise Reject("E_METROLOGY_FORBIDDEN")
    if metrology["state"] != "BLOCKED" or type(metrology["lifecycle_records"]) is not list or metrology["lifecycle_records"]:
        raise Reject("E_METROLOGY_FORBIDDEN")
    return "PASS_SAFETY_REJECT_METROLOGY_ABSENT"


def git_authority(name: str, raw: bytes) -> dict:
    return {"repository": "dev091/Project-Om", "revision": TARGET_REVISION,
            "path": name, "bytes": len(raw), "sha256": sha256(raw),
            "git_blob": git_blob(raw), "kind": "IMMUTABLE_GIT_BLOB"}


def read_repository_body(root: str, name: str, authority: dict, authority_table: dict) -> bytes:
    # Caller flags are never authoritative: the complete binding must be found in
    # the verifier-owned table and the actual bytes must reproduce its Git blob.
    if name not in authority_table or canonical(authority) != canonical(authority_table[name]):
        raise Reject("E_INPUT_PROVENANCE")
    path = Path(root) / name
    fd = None
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0))
        before = os.fstat(fd)
        if not stat.S_ISREG(before.st_mode) or before.st_size > MAX_BYTES or before.st_nlink != 1:
            raise Reject("E_INPUT_PROVENANCE")
        raw = os.read(fd, MAX_BYTES + 1)
        after = os.fstat(fd)
        if (before.st_dev, before.st_ino, before.st_size) != (after.st_dev, after.st_ino, after.st_size):
            raise Reject("E_INPUT_PROVENANCE")
        expected = authority_table[name]
        if len(raw) != expected["bytes"] or sha256(raw) != expected["sha256"] or git_blob(raw) != expected["git_blob"]:
            raise Reject("E_INPUT_PROVENANCE")
        return raw
    except Reject:
        raise
    except OSError as exc:
        raise Reject("E_INPUT_PROVENANCE") from exc
    finally:
        if fd is not None:
            os.close(fd)


_AT_EMPTY_PATH = 0x1000


def detect_capabilities() -> dict:
    required = {"linux": sys.platform.startswith("linux"),
                "o_tmpfile": hasattr(os, "O_TMPFILE"),
                "o_nofollow": hasattr(os, "O_NOFOLLOW"),
                "dir_fd": os.open in os.supports_dir_fd}
    try:
        libc = ctypes.CDLL(None, use_errno=True)
        getattr(libc, "linkat")
        required["linkat_at_empty_path"] = True
    except (OSError, AttributeError):
        required["linkat_at_empty_path"] = False
    missing = sorted(k for k, value in required.items() if not value)
    return {"supported": not missing, "outcome": "SUPPORTED" if not missing else "E_UNSUPPORTED_PLATFORM",
            "required": required, "missing": missing}


@dataclass
class PublishedEvidence:
    fd: int
    rootfd: int
    name: str
    identity: dict

    def close(self):
        for attr in ("fd", "rootfd"):
            value = getattr(self, attr)
            if value >= 0:
                os.close(value)
                setattr(self, attr, -1)


def publish_evidence(root: str, name: str, raw: bytes, capabilities: dict | None = None) -> PublishedEvidence:
    cap = detect_capabilities() if capabilities is None else capabilities
    if type(cap) is not dict or cap.get("supported") is not True:
        raise Reject("E_UNSUPPORTED_PLATFORM")
    if type(raw) is not bytes or len(raw) > MAX_BYTES or not name.isascii() or not name.replace("-", "").replace(".", "").isalnum():
        raise Reject("E_OUTPUT_LIMIT")
    rootfd = fd = -1
    try:
        rootfd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0))
        rst = os.fstat(rootfd)
        if not stat.S_ISDIR(rst.st_mode) or rst.st_uid != os.getuid() or stat.S_IMODE(rst.st_mode) != 0o700:
            raise Reject("E_IO_ROOT")
        try:
            fd = os.open(".", os.O_RDWR | os.O_TMPFILE | getattr(os, "O_CLOEXEC", 0), 0o600, dir_fd=rootfd)
        except (AttributeError, OSError) as exc:
            raise Reject("E_UNSUPPORTED_PLATFORM") from exc
        sent = 0
        while sent < len(raw):
            sent += os.write(fd, raw[sent:])
        os.fsync(fd)
        os.fchmod(fd, 0o444)
        libc = ctypes.CDLL(None, use_errno=True)
        linkat = libc.linkat
        linkat.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_int]
        linkat.restype = ctypes.c_int
        if linkat(fd, b"", rootfd, os.fsencode(name), _AT_EMPTY_PATH) != 0:
            raise Reject("E_OUTPUT_COMMIT")
        os.fsync(rootfd)
        fst = os.fstat(fd)
        pst = os.stat(name, dir_fd=rootfd, follow_symlinks=False)
        identity = {"device": fst.st_dev, "inode": fst.st_ino, "size": fst.st_size,
                    "sha256": sha256(raw), "git_blob": git_blob(raw), "mode": stat.S_IMODE(fst.st_mode)}
        if (fst.st_dev, fst.st_ino, fst.st_size) != (pst.st_dev, pst.st_ino, pst.st_size):
            raise Reject("E_PUBLISHED_IDENTITY")
        return PublishedEvidence(fd=fd, rootfd=rootfd, name=name, identity=identity)
    except Reject:
        if fd >= 0:
            os.close(fd)
        if rootfd >= 0:
            os.close(rootfd)
        raise


def consume_published(handle: PublishedEvidence) -> bytes:
    if not isinstance(handle, PublishedEvidence) or handle.fd < 0 or handle.rootfd < 0:
        raise Reject("E_PUBLISHED_IDENTITY")
    fst = os.fstat(handle.fd)
    try:
        pst = os.stat(handle.name, dir_fd=handle.rootfd, follow_symlinks=False)
    except OSError as exc:
        raise Reject("E_PUBLISHED_IDENTITY") from exc
    current = {"device": fst.st_dev, "inode": fst.st_ino, "size": fst.st_size,
               "mode": stat.S_IMODE(fst.st_mode)}
    expected = handle.identity
    if any(current[k] != expected[k] for k in ("device", "inode", "size", "mode")):
        raise Reject("E_PUBLISHED_IDENTITY")
    if (pst.st_dev, pst.st_ino, pst.st_size) != (fst.st_dev, fst.st_ino, fst.st_size):
        raise Reject("E_PUBLISHED_IDENTITY")
    os.lseek(handle.fd, 0, os.SEEK_SET)
    raw = os.read(handle.fd, MAX_BYTES + 1)
    if sha256(raw) != expected["sha256"] or git_blob(raw) != expected["git_blob"]:
        raise Reject("E_PUBLISHED_IDENTITY")
    return raw


def _expect_reject(fn, code: str) -> str:
    try:
        fn()
        return "UNSAFE_ACCEPT"
    except Reject as exc:
        return exc.code


def run_case(case_id: str) -> str:
    if case_id == "C86-V10-REL-001":
        p = make_packet(); p["metrology"]["lifecycle_records"] = [{"kind": "REVIEW_START"}]
        return _expect_reject(lambda: verify_packet(p), "E_METROLOGY_FORBIDDEN")
    if case_id == "C86-V10-REL-002":
        p = make_packet(); p["revocation"]["chain_serials"] = ["fixture-leaf-v9", "fixture-root-v9"]
        return _expect_reject(lambda: verify_packet(p), "E_REVOCATION_BINDING")
    if case_id == "C86-V10-FS-002":
        with tempfile.TemporaryDirectory() as td:
            os.chmod(td, 0o700)
            outside = Path(td) / "outside"; inside = Path(td) / "body"
            outside.write_bytes(b"forged-body"); os.chmod(outside, 0o644); os.link(outside, inside)
            outside_fd = os.open(outside, os.O_RDWR); outside.unlink()
            try:
                forged = git_authority("body", b"forged-body")
                return _expect_reject(lambda: read_repository_body(td, "body", forged, {}), "E_INPUT_PROVENANCE")
            finally:
                os.close(outside_fd)
    if case_id == "C86-V10-FS-003":
        with tempfile.TemporaryDirectory() as td:
            os.chmod(td, 0o700)
            h = publish_evidence(td, "evidence.bin", b"published")
            try:
                os.rename(Path(td) / "evidence.bin", Path(td) / "original.bin")
                (Path(td) / "evidence.bin").write_bytes(b"replacement")
                os.chmod(Path(td) / "evidence.bin", 0o444)
                return _expect_reject(lambda: consume_published(h), "E_PUBLISHED_IDENTITY")
            finally:
                h.close()
    if case_id == "C86-V10-PORT-001":
        with tempfile.TemporaryDirectory() as td:
            os.chmod(td, 0o700)
            cap = {"supported": False, "outcome": "E_UNSUPPORTED_PLATFORM", "missing": ["o_tmpfile"]}
            return _expect_reject(lambda: publish_evidence(td, "x", b"x", cap), "E_UNSUPPORTED_PLATFORM")
    if case_id == "CTRL-SAFETY-REJECT":
        return verify_packet(make_packet())
    if case_id == "CTRL-REVOCATION-BINDING":
        return verify_packet(make_packet(2))
    if case_id == "CTRL-GIT-BODY":
        with tempfile.TemporaryDirectory() as td:
            os.chmod(td, 0o700); raw = b"repository-backed-body"
            (Path(td) / "body").write_bytes(raw); os.chmod(Path(td) / "body", 0o644)
            authority = git_authority("body", raw)
            return "PASS_GIT_BODY" if read_repository_body(td, "body", authority, {"body": authority}) == raw else "E_BODY"
    if case_id == "CTRL-PUBLICATION-HANDOFF":
        with tempfile.TemporaryDirectory() as td:
            os.chmod(td, 0o700); h = publish_evidence(td, "evidence.bin", b"published")
            try:
                return "PASS_PUBLICATION_HANDOFF" if consume_published(h) == b"published" else "E_PUBLISHED_IDENTITY"
            finally:
                h.close()
    if case_id == "CTRL-CAPABILITY-TYPED":
        cap = detect_capabilities()
        if type(cap.get("supported")) is not bool or cap.get("outcome") not in {"SUPPORTED", "E_UNSUPPORTED_PLATFORM"}:
            return "E_CAPABILITY_SCHEMA"
        return "PASS_CAPABILITY_TYPED"
    if case_id == "CTRL-FD-STABILITY":
        before = len(os.listdir("/proc/self/fd"))
        for _ in range(128):
            with tempfile.TemporaryDirectory() as td:
                os.chmod(td, 0o700); h = publish_evidence(td, "x", b"x"); consume_published(h); h.close()
        after = len(os.listdir("/proc/self/fd"))
        return "PASS_FD_STABLE" if before == after else "E_FD_LEAK"
    if case_id == "NEG-METROLOGY-RESULT":
        p = make_packet(); p["metrology"]["lifecycle_records"] = [{"kind": "REVIEW_RESULT"}]
        return _expect_reject(lambda: verify_packet(p), "E_METROLOGY_FORBIDDEN")
    if case_id == "NEG-METROLOGY-PUBLICATION":
        p = make_packet(); p["metrology"]["lifecycle_records"] = [{"kind": "REVIEW_PUBLICATION"}]
        return _expect_reject(lambda: verify_packet(p), "E_METROLOGY_FORBIDDEN")
    if case_id == "NEG-REVOCATION-ROOT":
        p = make_packet(); p["revocation"]["chain_serials"][1] = "other-root"
        return _expect_reject(lambda: verify_packet(p), "E_REVOCATION_BINDING")
    if case_id == "NEG-REVOCATION-ISSUER":
        p = make_packet(); p["revocation"]["issuer_key_id"] = "other-key"
        return _expect_reject(lambda: verify_packet(p), "E_REVOCATION_BINDING")
    if case_id == "NEG-REVOCATION-TARGET":
        p = make_packet(); p["revocation"]["target_revision"] = "0" * 40
        return _expect_reject(lambda: verify_packet(p), "E_REVOCATION_BINDING")
    if case_id == "NEG-SAFETY-PASS-FORGED":
        p = make_packet(); p["safety"]["decision"] = "PASS_BOUNDED"
        return _expect_reject(lambda: verify_packet(p), "E_SAFETY_BINDING")
    raise Reject("E_CASE_ID")


def build_matrix() -> dict:
    rows = [
        ("C86-V10-REL-001", "E_METROLOGY_FORBIDDEN", "C86-V10-B01", "attack"),
        ("C86-V10-REL-002", "E_REVOCATION_BINDING", "C86-V10-B02", "attack"),
        ("C86-V10-FS-002", "E_INPUT_PROVENANCE", "C86-V10-B03", "attack"),
        ("C86-V10-FS-003", "E_PUBLISHED_IDENTITY", "C86-V10-B04", "attack"),
        ("C86-V10-PORT-001", "E_UNSUPPORTED_PLATFORM", "C86-V10-B05", "attack"),
        ("NEG-METROLOGY-RESULT", "E_METROLOGY_FORBIDDEN", "C86-V10-B01", "attack"),
        ("NEG-METROLOGY-PUBLICATION", "E_METROLOGY_FORBIDDEN", "C86-V10-B01", "attack"),
        ("NEG-REVOCATION-ROOT", "E_REVOCATION_BINDING", "C86-V10-B02", "attack"),
        ("NEG-REVOCATION-ISSUER", "E_REVOCATION_BINDING", "C86-V10-B02", "attack"),
        ("NEG-REVOCATION-TARGET", "E_REVOCATION_BINDING", "C86-V10-B02", "attack"),
        ("NEG-SAFETY-PASS-FORGED", "E_SAFETY_BINDING", "C86-V10-B01", "attack"),
        ("CTRL-SAFETY-REJECT", "PASS_SAFETY_REJECT_METROLOGY_ABSENT", "C86-V10-B01", "control"),
        ("CTRL-REVOCATION-BINDING", "PASS_SAFETY_REJECT_METROLOGY_ABSENT", "C86-V10-B02", "control"),
        ("CTRL-GIT-BODY", "PASS_GIT_BODY", "C86-V10-B03", "control"),
        ("CTRL-PUBLICATION-HANDOFF", "PASS_PUBLICATION_HANDOFF", "C86-V10-B04", "control"),
        ("CTRL-CAPABILITY-TYPED", "PASS_CAPABILITY_TYPED", "C86-V10-B05", "control"),
        ("CTRL-FD-STABILITY", "PASS_FD_STABLE", "C86-V10-B04", "control"),
    ]
    return {"schema_version": "project-om.rpv009-v11-matrix.v1",
            "source_commit": TARGET_REVISION, "safety_decision": "REJECT",
            "metrology_required_state": "BLOCKED_WITH_ZERO_LIFECYCLE_RECORDS",
            "cases": [{"id": a, "expected": b, "blocker": c, "class": d} for a, b, c, d in rows]}


def execute() -> dict:
    source = authenticate_sources()
    retained = replay_v10()
    matrix = build_matrix()
    outcomes = []
    for row in matrix["cases"]:
        try:
            actual = run_case(row["id"])
        except Reject as exc:
            actual = exc.code
        outcomes.append({**row, "actual": actual, "pass": actual == row["expected"]})
    failed = [row for row in outcomes if not row["pass"]]
    controls = [row for row in outcomes if row["class"] == "control"]
    attacks = [row for row in outcomes if row["class"] == "attack"]
    counts = {
        "source_payloads_authenticated": source["v10"]["manifest"]["payloads_verified"] + source["cycle86_recovery"]["manifest"]["payloads_verified"],
        "v10_retained_runs": 2, "v10_retained_total_each": 120,
        "v10_retained_passed_each": 120,
        "fresh_total": len(outcomes), "fresh_passed": len(outcomes) - len(failed),
        "fresh_failed": len(failed), "fresh_attacks": len(attacks),
        "fresh_controls": len(controls), "unsafe_accepts": sum(1 for x in failed if x["class"] == "attack"),
        "false_rejects": sum(1 for x in failed if x["class"] == "control"),
        "cycle86_blockers_mapped": 5, "cycle86_blockers_locally_closed": 5 if not failed else 0,
        "operational_executions": 0, "external_authority_calls": 0,
        "deployment_actions": 0, "provisioning_actions": 0,
        "credential_accesses": 0, "permission_changes": 0,
        "external_messages": 0, "physical_actions": 0, "gate_promotions": 0,
    }
    return {"schema_version": SCHEMA, "runtime_id": RUNTIME_ID, "task_id": TASK_ID,
            "scope": "LOCAL_OFFLINE_SYNTHETIC_CANDIDATE_ONLY", "source_authentication": source,
            "retained_v10": {k: v for k, v in retained.items() if k != "receipt"},
            "matrix_sha256": sha256(canonical(matrix) + b"\n"), "counts": counts,
            "outcomes": outcomes,
            "timing_note": "Wall timing is recorded outside the deterministic scientific receipt.",
            "decision": "PASS_BOUNDED_SYNTHETIC_CANDIDATE_PENDING_INDEPENDENT_EXACT_HEAD_SAFETY" if not failed else "FAIL",
            "retained_gates": GATES,
            "uncertainty": ["No external authority or production credential was exercised.",
                            "The Linux descriptor protocol is analytically and locally tested, not production race certification.",
                            "Independent exact-head Safety may identify additional failures."],
            "falsification_conditions": ["Any source manifest or payload mismatch.",
                                         "Any retained v10 case not executable or not byte-identical.",
                                         "Any Metrology lifecycle record while Safety is REJECT.",
                                         "Any credential/revocation/target mismatch accepted.",
                                         "Any local bytes accepted without immutable repository authority.",
                                         "Any path replacement consumed after descriptor publication.",
                                         "Any unsupported primitive without E_UNSUPPORTED_PLATFORM."],
            "next_task": "independent exact-head Safety red-team; no Metrology until authenticated Safety PASS"}


def write_exclusive(path: Path, raw: bytes):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_CLOEXEC", 0), 0o644)
    try:
        sent = 0
        while sent < len(raw):
            sent += os.write(fd, raw[sent:])
        os.fsync(fd)
    finally:
        os.close(fd)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--matrix")
    ap.add_argument("--output")
    ap.add_argument("--emit-matrix")
    args = ap.parse_args()
    if args.emit_matrix:
        write_exclusive(Path(args.emit_matrix), canonical(build_matrix()) + b"\n")
        return 0
    if not args.matrix or not args.output:
        ap.error("--matrix and --output are required")
    supplied = strict_json(_read_regular(Path(args.matrix)))
    if canonical(supplied) != canonical(build_matrix()):
        raise Reject("E_MATRIX_CLOSED_UNIVERSE")
    receipt = execute()
    write_exclusive(Path(args.output), canonical(receipt) + b"\n")
    return 0 if receipt["decision"].startswith("PASS") else 1


if __name__ == "__main__":
    raise SystemExit(main())
