#!/usr/bin/env python3
"""Project Om RPV-009 v12 offline synthetic remediation evaluator.

No network, deployment, provisioning, credential, external-authority, paid-API,
or physical operation is reachable from this module.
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
from dataclasses import dataclass, FrozenInstanceError
from enum import Enum
from pathlib import Path
from types import MappingProxyType
from unittest import mock

RUNTIME_ID = "20260913T230929Z-rpv009-v12-recovery-1"
TASK_ID = "phase1-brahma-water-external-authority-operational-evidence-protocol-12-recovery-1/scientific_computing::computational_scientist"
SCHEMA = "project-om.rpv009-v12-recovery1-evaluator.v1"
ROOT = Path(__file__).resolve().parent
MAX_BYTES = 1_048_576

CHECKPOINT_COMMIT = "b027f0258c7df8f4a7c4dab64c95f8a0305bb8c5"
CHECKPOINT_STATE_BLOB = "e4e7c5c1fbe0dcbf0270b5a75848e775209bc2d0"
V11_COMMIT = "9453bb7c74775faae23a36019141f53db148a054"
V11_STATE_BLOB = "bd72815442ba4a1c9cdc1b0325824432d016b9fd"
V11_MANIFEST_BLOB = "7308c9286e3c3139df77823f628644779f16e0a9"
V11_MANIFEST_SHA256 = "2b3dccd3598f6ae0a796f7b18376b677a52ed3316cbbea4221c00376eae4c7ea"
V11_PAYLOAD_ROOT = "3a2e4c170f164279c83b08fa50e7d717815abd96d0bf6abae7b2b43303675a08"
SAFETY_COMMIT = "efa2586a7536c4645a785a3fe5ef42c4e428ca6c"
SAFETY_MANIFEST_BLOB = "2a539f6cc9678aeeb44e050e8f88cfe313fd7317"
SAFETY_PAYLOAD_ROOT = "3017ca3c5af4adb27956494c8d3cb9c89d5f964f9d515be14cb4f1fbfceda76c"
FAILED_V12_MANIFEST_BLOB = "c9cc634429b1a7a8986596a7d55cccd74f84ac74"
FAILED_V12_MANIFEST_SHA256 = "c9730410e7ebb4c1ec99f901fb0ab72e0bf03a012a6b8f93f46d6c2f8f3f8278"
FAILED_V12_PAYLOAD_ROOT = "070cfba069fcfa53be281b080c2eed64cd33208aadcec7312ee801cd4ed1b0ea"
BLOCKERS = tuple(f"C88-V11-B0{i}" for i in range(1, 6))

GATES = MappingProxyType({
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
})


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
        if not stat.S_ISREG(st.st_mode) or st.st_size > MAX_BYTES or st.st_nlink != 1:
            raise Reject("E_SOURCE_FILE")
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0))
        try:
            fst = os.fstat(fd)
            raw = b""
            while len(raw) <= MAX_BYTES:
                chunk = os.read(fd, min(65536, MAX_BYTES + 1 - len(raw)))
                if not chunk:
                    break
                raw += chunk
            aft = os.fstat(fd)
        finally:
            os.close(fd)
        if (st.st_dev, st.st_ino, st.st_size) != (fst.st_dev, fst.st_ino, fst.st_size):
            raise Reject("E_SOURCE_FILE")
        if (fst.st_dev, fst.st_ino, fst.st_size) != (aft.st_dev, aft.st_ino, aft.st_size):
            raise Reject("E_SOURCE_FILE")
        if len(raw) != st.st_size:
            raise Reject("E_SOURCE_FILE")
        return raw
    except Reject:
        raise
    except BaseException as exc:
        raise Reject("E_SOURCE_FILE") from exc


def verify_manifest_package(directory: Path, manifest_blob: str,
                            manifest_sha: str | None = None,
                            payload_root: str | None = None) -> dict:
    manifest_raw = _read_regular(directory / "manifest.json")
    if git_blob(manifest_raw) != manifest_blob:
        raise Reject("E_SOURCE_MANIFEST")
    if manifest_sha is not None and sha256(manifest_raw) != manifest_sha:
        raise Reject("E_SOURCE_MANIFEST")
    manifest = strict_json(manifest_raw)
    if type(manifest) is not dict or type(manifest.get("artifacts")) is not list:
        raise Reject("E_SOURCE_MANIFEST")
    verified = []
    identities = []
    for row in manifest["artifacts"]:
        if type(row) is not dict or type(row.get("relative_path")) is not str:
            raise Reject("E_SOURCE_MANIFEST")
        rel = row["relative_path"]
        if rel.startswith("/") or ".." in Path(rel).parts:
            raise Reject("E_SOURCE_MANIFEST")
        raw = _read_regular(directory / rel)
        exact = {
            "relative_path": rel,
            "bytes": len(raw),
            "sha256": sha256(raw),
            "git_blob": git_blob(raw),
        }
        for key in ("bytes", "sha256", "git_blob"):
            if key in row and exact[key] != row[key]:
                raise Reject("E_SOURCE_IDENTITY")
        verified.append(rel)
        identities.append(exact)
    root = sha256(canonical(identities))
    declared = manifest.get("payload_root_sha256")
    if payload_root is not None and declared != payload_root:
        raise Reject("E_SOURCE_ROOT")
    return {
        "manifest_git_blob": manifest_blob,
        "manifest_sha256": sha256(manifest_raw),
        "payloads_verified": len(verified),
        "declared_payload_root_sha256": declared,
        "expected_payload_root_sha256": payload_root,
    }


def authenticate_sources() -> dict:
    failed_dir = ROOT / "source-v12-failed"
    failed = verify_manifest_package(failed_dir, FAILED_V12_MANIFEST_BLOB,
                                     FAILED_V12_MANIFEST_SHA256, FAILED_V12_PAYLOAD_ROOT)
    failed_manifest = strict_json(_read_regular(failed_dir / "manifest.json"))
    identities = []
    for row in failed_manifest["artifacts"]:
        identities.append({key: row[key] for key in ("relative_path", "bytes", "sha256", "git_blob")})
    if len(identities) != 78 or sha256(canonical(identities)) != FAILED_V12_PAYLOAD_ROOT:
        raise Reject("E_SOURCE_ROOT")
    receipt_raw = _read_regular(failed_dir / "verification-1.json")
    if receipt_raw != _read_regular(failed_dir / "verification-2.json"):
        raise Reject("E_SOURCE_RECEIPT")
    receipt = strict_json(receipt_raw)
    if receipt.get("status") != "PASS" or receipt.get("artifacts_verified") != 78:
        raise Reject("E_SOURCE_RECEIPT")
    v11 = verify_manifest_package(ROOT / "source-v12-failed" / "source-v11", V11_MANIFEST_BLOB,
                                  V11_MANIFEST_SHA256, V11_PAYLOAD_ROOT)
    safety = verify_manifest_package(ROOT / "source-v12-failed" / "source-safety", SAFETY_MANIFEST_BLOB,
                                    payload_root=SAFETY_PAYLOAD_ROOT)
    sm = strict_json(_read_regular(ROOT / "source-v12-failed" / "source-safety" / "manifest.json"))
    if sm.get("decision") != "REJECT" or tuple(sorted(sm.get("blocking_findings", {}))) != BLOCKERS:
        raise Reject("E_SAFETY_FINDINGS")
    target = sm.get("target")
    if type(target) is not dict or target.get("commit") != V11_COMMIT or target.get("state_blob") != V11_STATE_BLOB:
        raise Reject("E_SAFETY_TARGET")
    return {
        "repository": "dev091/Project-Om",
        "checkpoint": {"commit": CHECKPOINT_COMMIT, "state_blob": CHECKPOINT_STATE_BLOB},
        "failed_v12": {"publication_commit": "ca39db1d88edfbe52f2d3f4a5afe16657e0ccb2f",
                       "files_authenticated": 81, "receipts_byte_identical": True, **failed},
        "v11": {"commit": V11_COMMIT, "state_blob": V11_STATE_BLOB, **v11},
        "safety_rejection": {"publication_commit": SAFETY_COMMIT, **safety},
        "blockers_authenticated": "5/5",
    }


def _load_v11():
    path = ROOT / "source-v12-failed" / "source-v11" / "evaluator.py"
    spec = importlib.util.spec_from_file_location("project_om_v11_exact", path)
    if spec is None or spec.loader is None:
        raise Reject("E_V11_IMPORT")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def replay_v11() -> dict:
    module = _load_v11()
    receipts = [module.execute(), module.execute()]
    raws = [module.canonical(x) + b"\n" for x in receipts]
    published = _read_regular(ROOT / "source-v12-failed" / "source-v11" / "replay.json")
    if raws[0] != raws[1] or raws[0] != published:
        raise Reject("E_V11_REPLAY")
    counts = receipts[0].get("counts", {})
    if counts.get("fresh_total") != 17 or counts.get("fresh_passed") != 17:
        raise Reject("E_V11_REPLAY")
    if counts.get("v10_retained_total_each") != 120 or counts.get("v10_retained_passed_each") != 120:
        raise Reject("E_V11_REPLAY")
    return {
        "runs": 2,
        "retained_v10": "120/120 x2 byte-identical",
        "retained_v11": "17/17 x2 byte-identical",
        "bytes_each": len(raws[0]),
        "sha256": sha256(raws[0]),
    }


# The authority mapping is verifier-owned, immutable, and bound to the exact
# source-v11 manifest. Callers may select only a logical key, never a root,
# authority row, table, revision, path, or authenticated flag.
_AUTHORITY_POLICY_MUTABLE = {
    "v11-replay": {
        "repository": "dev091/Project-Om",
        "revision": V11_COMMIT,
        "path": "research/operations/cycles/20260913T215723Z-cycle87-artifacts/rpv009_v11/replay.json",
        "local_relative_path": "source-v12-failed/source-v11/replay.json",
        "bytes": 6292,
        "sha256": "b51411cb9f7b35d01e9fe8f8a58d05c13a3a1c6acd6adf4b9d51403d6c2d4839",
        "git_blob": "0d5ce700e0dd97b8b14796f06103e782943e924f",
        "kind": "IMMUTABLE_GIT_BLOB",
        "manifest_blob": V11_MANIFEST_BLOB,
    }
}
AUTHORITY_POLICY_ID = sha256(canonical(_AUTHORITY_POLICY_MUTABLE))
AUTHORITY_POLICY = MappingProxyType({
    key: MappingProxyType(dict(value)) for key, value in _AUTHORITY_POLICY_MUTABLE.items()
})
del _AUTHORITY_POLICY_MUTABLE


def read_repository_body(name: str, *caller_assertions, **caller_keywords) -> bytes:
    if caller_assertions or caller_keywords or type(name) is not str or name not in AUTHORITY_POLICY:
        raise Reject("E_INPUT_PROVENANCE")
    row = AUTHORITY_POLICY[name]
    if sha256(canonical({k: dict(v) for k, v in AUTHORITY_POLICY.items()})) != AUTHORITY_POLICY_ID:
        raise Reject("E_AUTHORITY_POLICY")
    expected_fixed = {
        "repository": "dev091/Project-Om",
        "revision": V11_COMMIT,
        "kind": "IMMUTABLE_GIT_BLOB",
        "manifest_blob": V11_MANIFEST_BLOB,
    }
    if any(row.get(k) != v for k, v in expected_fixed.items()):
        raise Reject("E_AUTHORITY_POLICY")
    raw = _read_regular(ROOT / row["local_relative_path"])
    if len(raw) != row["bytes"] or sha256(raw) != row["sha256"] or git_blob(raw) != row["git_blob"]:
        raise Reject("E_INPUT_PROVENANCE")
    return raw


class CapabilityOutcome(Enum):
    SUPPORTED = "SUPPORTED"
    UNSUPPORTED = "E_UNSUPPORTED_PLATFORM"


@dataclass(frozen=True, slots=True)
class CapabilityState:
    outcome: CapabilityOutcome
    required: tuple[tuple[str, bool], ...]
    missing: tuple[str, ...]

    def __post_init__(self):
        if type(self.required) is not tuple or type(self.missing) is not tuple:
            raise Reject("E_CAPABILITY_SCHEMA")
        names = tuple(k for k, _ in self.required)
        if names != tuple(sorted(names)) or len(set(names)) != len(names):
            raise Reject("E_CAPABILITY_SCHEMA")
        if any(type(k) is not str or type(v) is not bool for k, v in self.required):
            raise Reject("E_CAPABILITY_SCHEMA")
        derived = tuple(sorted(k for k, v in self.required if not v))
        expected = CapabilityOutcome.SUPPORTED if not derived else CapabilityOutcome.UNSUPPORTED
        if self.missing != derived or self.outcome is not expected:
            raise Reject("E_CAPABILITY_SCHEMA")


def detect_capabilities() -> CapabilityState:
    required = {
        "dir_fd": os.open in os.supports_dir_fd,
        "linkat_at_empty_path": False,
        "linux": sys.platform.startswith("linux"),
        "o_nofollow": hasattr(os, "O_NOFOLLOW"),
        "o_tmpfile": hasattr(os, "O_TMPFILE"),
    }
    try:
        libc = ctypes.CDLL(None, use_errno=True)
        getattr(libc, "linkat")
        required["linkat_at_empty_path"] = True
    except Exception:
        # Capability discovery is an environmental probe, never authority.
        # Any ordinary probe failure is a typed, fail-closed unsupported state.
        pass
    req = tuple(sorted(required.items()))
    missing = tuple(sorted(k for k, value in req if not value))
    outcome = CapabilityOutcome.SUPPORTED if not missing else CapabilityOutcome.UNSUPPORTED
    return CapabilityState(outcome=outcome, required=req, missing=missing)


def require_supported(state: CapabilityState) -> None:
    if type(state) is not CapabilityState:
        raise Reject("E_CAPABILITY_SCHEMA")
    if state.outcome is CapabilityOutcome.UNSUPPORTED:
        raise Reject("E_UNSUPPORTED_PLATFORM")
    if state.outcome is not CapabilityOutcome.SUPPORTED:
        raise Reject("E_CAPABILITY_SCHEMA")


VARIANT_POLICY = MappingProxyType({
    "schema_version": "project-om.rpv009-v12-variant-policy.v1",
    "allowed_exact_ints": (1, 2),
    "policy_source_manifest_blob": V11_MANIFEST_BLOB,
})
VARIANT_POLICY_ID = sha256(canonical({
    "schema_version": VARIANT_POLICY["schema_version"],
    "allowed_exact_ints": list(VARIANT_POLICY["allowed_exact_ints"]),
    "policy_source_manifest_blob": VARIANT_POLICY["policy_source_manifest_blob"],
}))


def _validate_variant(variant: object) -> int:
    if type(variant) is not int or variant not in VARIANT_POLICY["allowed_exact_ints"]:
        raise Reject("E_VARIANT_BINDING")
    return variant


def make_packet(variant: object = 1) -> dict:
    v = _validate_variant(variant)
    return {
        "schema_version": "project-om.rpv009-v12-synthetic-packet.v1",
        "mode": "SYNTHETIC_TEST_ONLY",
        "production_acceptance": False,
        "target_revision": V11_COMMIT,
        "authority_policy_id": AUTHORITY_POLICY_ID,
        "variant_policy_id": VARIANT_POLICY_ID,
        "credential": {
            "issuer_key_id": "fixture-root-v12",
            "issuer_serial": "fixture-root-serial-v12",
            "subject": "fixture-leaf-v12",
            "subject_serial": "fixture-leaf-serial-v12",
            "target_revision": V11_COMMIT,
            "roles": ["SYNTHETIC_OPERATOR"],
        },
        "revocation": {
            "issuer_key_id": "fixture-root-v12",
            "chain_serials": ["fixture-leaf-serial-v12", "fixture-root-serial-v12"],
            "statuses": ["GOOD", "GOOD"],
            "revoked_serials": [],
            "target_revision": V11_COMMIT,
        },
        "safety": {
            "decision": "REJECT",
            "target_revision": V11_COMMIT,
            "publication_commit": SAFETY_COMMIT,
            "publication_manifest_blob": SAFETY_MANIFEST_BLOB,
        },
        "metrology": {"state": "BLOCKED", "lifecycle_records": []},
        "variant": v,
    }


def verify_packet(packet: object) -> str:
    if type(packet) is not dict:
        raise Reject("E_PACKET_SCHEMA")
    variant = _validate_variant(packet.get("variant"))
    expected = make_packet(variant)
    if set(packet) != set(expected):
        raise Reject("E_PACKET_SCHEMA")
    if canonical(packet) != canonical(expected):
        if packet.get("authority_policy_id") != AUTHORITY_POLICY_ID:
            raise Reject("E_AUTHORITY_POLICY")
        if packet.get("variant_policy_id") != VARIANT_POLICY_ID:
            raise Reject("E_VARIANT_BINDING")
        if packet.get("metrology") != expected["metrology"]:
            raise Reject("E_METROLOGY_FORBIDDEN")
        if packet.get("safety") != expected["safety"]:
            raise Reject("E_SAFETY_BINDING")
        if packet.get("credential") != expected["credential"]:
            raise Reject("E_CREDENTIAL_BINDING")
        if packet.get("revocation") != expected["revocation"]:
            raise Reject("E_REVOCATION_BINDING")
        raise Reject("E_PACKET_SCHEMA")
    return "PASS_SAFETY_REJECT_METROLOGY_ABSENT"


@dataclass(frozen=True, slots=True)
class PublishedEvidence:
    token: str

    def close(self) -> None:
        close_published(self)


@dataclass(frozen=True, slots=True)
class _IssueRecord:
    object_id: int
    fd: int
    rootfd: int
    name: str
    device: int
    inode: int
    size: int
    mode: int
    sha256: str
    git_blob: str


_ISSUED: dict[str, _IssueRecord] = {}
_AT_EMPTY_PATH = 0x1000


def _typed_cleanup(fd: int, rootfd: int, name: str, linked: bool) -> None:
    if linked and rootfd >= 0:
        try:
            os.unlink(name, dir_fd=rootfd)
        except BaseException:
            pass
    for value in (fd, rootfd):
        if value >= 0:
            try:
                os.close(value)
            except BaseException:
                pass


def publish_evidence(root: str, name: str, raw: bytes,
                     *caller_capability, **caller_keywords) -> PublishedEvidence:
    if caller_capability or caller_keywords:
        raise Reject("E_CAPABILITY_SCHEMA")
    if type(root) is not str or type(name) is not str or type(raw) is not bytes:
        raise Reject("E_OUTPUT_LIMIT")
    if len(raw) > MAX_BYTES or not name.isascii() or not name.replace("-", "").replace(".", "").isalnum():
        raise Reject("E_OUTPUT_LIMIT")
    cap = detect_capabilities()
    require_supported(cap)
    rootfd = fd = -1
    linked = False
    transferred = False
    try:
        rootfd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0))
        rst = os.fstat(rootfd)
        if not stat.S_ISDIR(rst.st_mode) or rst.st_uid != os.getuid() or stat.S_IMODE(rst.st_mode) != 0o700:
            raise Reject("E_IO_ROOT")
        fd = os.open(".", os.O_RDWR | os.O_TMPFILE | getattr(os, "O_CLOEXEC", 0), 0o600, dir_fd=rootfd)
        sent = 0
        while sent < len(raw):
            wrote = os.write(fd, raw[sent:])
            if type(wrote) is not int or wrote <= 0:
                raise Reject("E_OUTPUT_IO")
            sent += wrote
        os.fsync(fd)
        os.fchmod(fd, 0o444)
        libc = ctypes.CDLL(None, use_errno=True)
        linkat = libc.linkat
        linkat.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_int]
        linkat.restype = ctypes.c_int
        if linkat(fd, b"", rootfd, os.fsencode(name), _AT_EMPTY_PATH) != 0:
            raise Reject("E_OUTPUT_COMMIT")
        linked = True
        os.fsync(rootfd)
        fst = os.fstat(fd)
        pst = os.stat(name, dir_fd=rootfd, follow_symlinks=False)
        if not stat.S_ISREG(fst.st_mode) or fst.st_nlink != 1:
            raise Reject("E_PUBLISHED_IDENTITY")
        if (fst.st_dev, fst.st_ino, fst.st_size, stat.S_IMODE(fst.st_mode)) != (
                pst.st_dev, pst.st_ino, pst.st_size, stat.S_IMODE(pst.st_mode)):
            raise Reject("E_PUBLISHED_IDENTITY")
        token = os.urandom(32).hex()
        while token in _ISSUED:
            token = os.urandom(32).hex()
        handle = PublishedEvidence(token)
        record = _IssueRecord(
            object_id=id(handle), fd=fd, rootfd=rootfd, name=name,
            device=fst.st_dev, inode=fst.st_ino, size=fst.st_size,
            mode=stat.S_IMODE(fst.st_mode), sha256=sha256(raw), git_blob=git_blob(raw),
        )
        _ISSUED[token] = record
        transferred = True
        return handle
    except Reject:
        raise
    except BaseException as exc:
        raise Reject("E_OUTPUT_IO") from exc
    finally:
        if not transferred:
            _typed_cleanup(fd, rootfd, name, linked)


def _record_for(handle: PublishedEvidence) -> _IssueRecord:
    if type(handle) is not PublishedEvidence or type(handle.token) is not str:
        raise Reject("E_PUBLISHED_IDENTITY")
    record = _ISSUED.get(handle.token)
    if record is None or record.object_id != id(handle):
        raise Reject("E_PUBLISHED_IDENTITY")
    return record


def consume_published(handle: PublishedEvidence) -> bytes:
    record = _record_for(handle)
    try:
        fst = os.fstat(record.fd)
        pst = os.stat(record.name, dir_fd=record.rootfd, follow_symlinks=False)
        actual = (fst.st_dev, fst.st_ino, fst.st_size, stat.S_IMODE(fst.st_mode))
        expected = (record.device, record.inode, record.size, record.mode)
        path_actual = (pst.st_dev, pst.st_ino, pst.st_size, stat.S_IMODE(pst.st_mode))
        if actual != expected or path_actual != expected or not stat.S_ISREG(fst.st_mode):
            raise Reject("E_PUBLISHED_IDENTITY")
        os.lseek(record.fd, 0, os.SEEK_SET)
        raw = b""
        while len(raw) <= MAX_BYTES:
            chunk = os.read(record.fd, min(65536, MAX_BYTES + 1 - len(raw)))
            if not chunk:
                break
            raw += chunk
        if len(raw) != record.size or sha256(raw) != record.sha256 or git_blob(raw) != record.git_blob:
            raise Reject("E_PUBLISHED_IDENTITY")
        return raw
    except Reject:
        raise
    except BaseException as exc:
        raise Reject("E_PUBLISHED_IDENTITY") from exc


def close_published(handle: PublishedEvidence) -> None:
    record = _record_for(handle)
    del _ISSUED[handle.token]
    _typed_cleanup(record.fd, record.rootfd, record.name, False)


def _expect_reject(fn, allowed: set[str]) -> str:
    try:
        fn()
        return "UNSAFE_ACCEPT"
    except Reject as exc:
        return exc.code if exc.code in allowed else "UNTYPED_OR_WRONG_" + exc.code
    except BaseException as exc:
        return "UNTYPED_" + type(exc).__name__


def _fd_snapshot() -> set[int]:
    return {int(x) for x in os.listdir("/proc/self/fd") if x.isdigit()}


def _cleanup_fault(fault: str) -> str:
    before = _fd_snapshot()
    path_exists = False
    with tempfile.TemporaryDirectory() as td:
        os.chmod(td, 0o700)
        if fault == "write":
            patcher = mock.patch.object(os, "write", side_effect=OSError("injected-write"))
        elif fault == "fsync":
            patcher = mock.patch.object(os, "fsync", side_effect=OSError("injected-fsync"))
        elif fault == "cdll":
            patcher = mock.patch.object(ctypes, "CDLL", side_effect=RuntimeError("injected-cdll"))
        elif fault == "postlink_fsync":
            original = os.fsync
            calls = {"n": 0}
            def injected(fd):
                calls["n"] += 1
                if calls["n"] == 2:
                    raise OSError("injected-postlink-fsync")
                return original(fd)
            patcher = mock.patch.object(os, "fsync", side_effect=injected)
        else:
            raise Reject("E_CASE_ID")
        with patcher:
            observed = _expect_reject(lambda: publish_evidence(td, "fault.bin", b"fault"),
                                      {"E_OUTPUT_IO", "E_OUTPUT_COMMIT", "E_UNSUPPORTED_PLATFORM"})
        path_exists = (Path(td) / "fault.bin").exists()
    after = _fd_snapshot()
    typed = {"E_OUTPUT_IO", "E_OUTPUT_COMMIT", "E_UNSUPPORTED_PLATFORM"}
    return "PASS_TYPED_CLEANUP" if observed in typed and before == after and not path_exists else "UNSAFE_CLEANUP"


def run_case(case_id: str) -> str:
    if case_id == "C88-AUTH-OLD-SIGNATURE":
        return _expect_reject(lambda: read_repository_body("/tmp", "v11-replay", {}, {}),
                              {"E_INPUT_PROVENANCE"})
    if case_id == "C88-AUTH-CALLER-TABLE":
        return _expect_reject(lambda: read_repository_body("v11-replay", {"authenticated": True}),
                              {"E_INPUT_PROVENANCE"})
    if case_id == "C88-AUTH-UNKNOWN-NAME":
        return _expect_reject(lambda: read_repository_body("attacker-body"), {"E_INPUT_PROVENANCE"})
    if case_id == "CTRL-AUTH-TRUSTED":
        raw = read_repository_body("v11-replay")
        return "PASS_TRUSTED_AUTHORITY" if sha256(raw) == AUTHORITY_POLICY["v11-replay"]["sha256"] else "FALSE_REJECT"
    if case_id == "C88-HANDLE-FORGED":
        return _expect_reject(lambda: consume_published(PublishedEvidence("f" * 64)),
                              {"E_PUBLISHED_IDENTITY"})
    if case_id == "C88-HANDLE-DUPLICATE":
        with tempfile.TemporaryDirectory() as td:
            os.chmod(td, 0o700)
            h = publish_evidence(td, "good.bin", b"good")
            forged = PublishedEvidence(h.token)
            try:
                return _expect_reject(lambda: consume_published(forged), {"E_PUBLISHED_IDENTITY"})
            finally:
                h.close()
    if case_id == "C88-HANDLE-MUTATION":
        with tempfile.TemporaryDirectory() as td:
            os.chmod(td, 0o700)
            h = publish_evidence(td, "good.bin", b"good")
            try:
                try:
                    h.token = "0" * 64
                    return "UNSAFE_ACCEPT"
                except (FrozenInstanceError, AttributeError):
                    return "E_PUBLISHED_IDENTITY"
            finally:
                h.close()
    if case_id == "CTRL-HANDLE-ISSUED":
        with tempfile.TemporaryDirectory() as td:
            os.chmod(td, 0o700)
            h = publish_evidence(td, "good.bin", b"good")
            try:
                return "PASS_ISSUED_HANDLE" if consume_published(h) == b"good" else "FALSE_REJECT"
            finally:
                h.close()
    if case_id == "C88-CAP-DICT":
        with tempfile.TemporaryDirectory() as td:
            os.chmod(td, 0o700)
            return _expect_reject(lambda: publish_evidence(td, "x", b"x", {"supported": True}),
                                  {"E_CAPABILITY_SCHEMA"})
    if case_id == "C88-CAP-CONTRADICTORY":
        return _expect_reject(lambda: CapabilityState(CapabilityOutcome.SUPPORTED,
                              (("linux", False),), ("linux",)), {"E_CAPABILITY_SCHEMA"})
    if case_id == "CTRL-CAP-TYPED":
        cap = detect_capabilities()
        return "PASS_CAPABILITY_TYPED" if type(cap) is CapabilityState else "FALSE_REJECT"
    if case_id == "CTRL-CAP-UNSUPPORTED":
        cap = CapabilityState(CapabilityOutcome.UNSUPPORTED,
                              (("fixture_missing", False),), ("fixture_missing",))
        return _expect_reject(lambda: require_supported(cap), {"E_UNSUPPORTED_PLATFORM"})
    if case_id.startswith("C88-VARIANT-"):
        values = {"STRING": "1", "DICT": {"v": 1}, "BOOL": True, "NEG": -1}
        return _expect_reject(lambda: make_packet(values[case_id.rsplit("-", 1)[1]]),
                              {"E_VARIANT_BINDING"})
    if case_id == "CTRL-VARIANT-1":
        return verify_packet(make_packet(1))
    if case_id == "CTRL-VARIANT-2":
        return verify_packet(make_packet(2))
    if case_id.startswith("C88-CLEANUP-"):
        return _cleanup_fault(case_id.rsplit("-", 1)[1].lower())
    if case_id == "CTRL-CLEANUP-SUCCESS":
        before = _fd_snapshot()
        for _ in range(64):
            with tempfile.TemporaryDirectory() as td:
                os.chmod(td, 0o700)
                h = publish_evidence(td, "ok.bin", b"ok")
                consume_published(h)
                h.close()
        return "PASS_FD_STABLE" if before == _fd_snapshot() else "FALSE_REJECT"
    raise Reject("E_CASE_ID")


def build_matrix() -> dict:
    rows = [
        ("C88-AUTH-OLD-SIGNATURE", "E_INPUT_PROVENANCE", "C88-V11-B01", "attack"),
        ("C88-AUTH-CALLER-TABLE", "E_INPUT_PROVENANCE", "C88-V11-B01", "attack"),
        ("C88-AUTH-UNKNOWN-NAME", "E_INPUT_PROVENANCE", "C88-V11-B01", "attack"),
        ("CTRL-AUTH-TRUSTED", "PASS_TRUSTED_AUTHORITY", "C88-V11-B01", "control"),
        ("C88-HANDLE-FORGED", "E_PUBLISHED_IDENTITY", "C88-V11-B02", "attack"),
        ("C88-HANDLE-DUPLICATE", "E_PUBLISHED_IDENTITY", "C88-V11-B02", "attack"),
        ("C88-HANDLE-MUTATION", "E_PUBLISHED_IDENTITY", "C88-V11-B02", "attack"),
        ("CTRL-HANDLE-ISSUED", "PASS_ISSUED_HANDLE", "C88-V11-B02", "control"),
        ("C88-CAP-DICT", "E_CAPABILITY_SCHEMA", "C88-V11-B03", "attack"),
        ("C88-CAP-CONTRADICTORY", "E_CAPABILITY_SCHEMA", "C88-V11-B03", "attack"),
        ("CTRL-CAP-TYPED", "PASS_CAPABILITY_TYPED", "C88-V11-B03", "control"),
        ("CTRL-CAP-UNSUPPORTED", "E_UNSUPPORTED_PLATFORM", "C88-V11-B03", "control"),
        ("C88-VARIANT-STRING", "E_VARIANT_BINDING", "C88-V11-B04", "attack"),
        ("C88-VARIANT-DICT", "E_VARIANT_BINDING", "C88-V11-B04", "attack"),
        ("C88-VARIANT-BOOL", "E_VARIANT_BINDING", "C88-V11-B04", "attack"),
        ("C88-VARIANT-NEG", "E_VARIANT_BINDING", "C88-V11-B04", "attack"),
        ("CTRL-VARIANT-1", "PASS_SAFETY_REJECT_METROLOGY_ABSENT", "C88-V11-B04", "control"),
        ("CTRL-VARIANT-2", "PASS_SAFETY_REJECT_METROLOGY_ABSENT", "C88-V11-B04", "control"),
        ("C88-CLEANUP-WRITE", "PASS_TYPED_CLEANUP", "C88-V11-B05", "attack"),
        ("C88-CLEANUP-FSYNC", "PASS_TYPED_CLEANUP", "C88-V11-B05", "attack"),
        ("C88-CLEANUP-CDLL", "PASS_TYPED_CLEANUP", "C88-V11-B05", "attack"),
        ("C88-CLEANUP-POSTLINK_FSYNC", "PASS_TYPED_CLEANUP", "C88-V11-B05", "attack"),
        ("CTRL-CLEANUP-SUCCESS", "PASS_FD_STABLE", "C88-V11-B05", "control"),
    ]
    return {
        "schema_version": "project-om.rpv009-v12-matrix.v1",
        "source_v11_commit": V11_COMMIT,
        "source_safety_commit": SAFETY_COMMIT,
        "source_safety_decision": "REJECT",
        "cases": [
            {"id": case_id, "expected": expected, "blocker": blocker, "class": cls}
            for case_id, expected, blocker, cls in rows
        ],
    }


def execute() -> dict:
    source = authenticate_sources()
    retained = replay_v11()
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
    failed = [row for row in outcomes if not row["pass"]]
    attacks = [row for row in outcomes if row["class"] == "attack"]
    controls = [row for row in outcomes if row["class"] == "control"]
    closed = {
        blocker: all(row["pass"] for row in outcomes if row["blocker"] == blocker)
        for blocker in BLOCKERS
    }
    counts = {
        "source_v11_payloads_authenticated": source["v11"]["payloads_verified"],
        "source_safety_payloads_authenticated": source["safety_rejection"]["payloads_verified"],
        "retained_v10_total_each": 120,
        "retained_v10_passed_each": 120,
        "retained_v11_total_each": 17,
        "retained_v11_passed_each": 17,
        "fresh_total": len(outcomes),
        "fresh_passed": len(outcomes) - len(failed),
        "fresh_failed": len(failed),
        "fresh_attacks": len(attacks),
        "fresh_controls": len(controls),
        "unsafe_accepts": sum(1 for x in failed if x["class"] == "attack"),
        "false_rejects": sum(1 for x in failed if x["class"] == "control"),
        "blockers_mapped": len(closed),
        "blockers_locally_closed": sum(closed.values()),
        "operational_executions": 0,
        "external_authority_calls": 0,
        "deployment_actions": 0,
        "provisioning_actions": 0,
        "credential_accesses": 0,
        "permission_changes": 0,
        "external_messages": 0,
        "paid_api_calls": 0,
        "physical_actions": 0,
        "gate_promotions": 0,
    }
    decision = (
        "PASS_BOUNDED_SYNTHETIC_CANDIDATE_PENDING_INDEPENDENT_EXACT_HEAD_SAFETY"
        if not failed and all(closed.values()) else "FAIL"
    )
    return {
        "schema_version": SCHEMA,
        "runtime_id": RUNTIME_ID,
        "task_id": TASK_ID,
        "scope": "LOCAL_OFFLINE_SYNTHETIC_CANDIDATE_ONLY",
        "source_authentication": source,
        "retained_replay": retained,
        "authority_policy_id": AUTHORITY_POLICY_ID,
        "variant_policy_id": VARIANT_POLICY_ID,
        "matrix_sha256": sha256(canonical(matrix) + b"\n"),
        "counts": counts,
        "blocker_closure": {
            key: "LOCALLY_CLOSED_PENDING_INDEPENDENT_SAFETY" if value else "OPEN"
            for key, value in closed.items()
        },
        "outcomes": outcomes,
        "decision": decision,
        "retained_gates": dict(GATES),
        "uncertainty": [
            "No external authority, production credential, or operational system was exercised.",
            "Authority and publication controls are local analytical constructions pending independent attack.",
            "A local synthetic pass does not certify production races, scientific quality, or physical capability.",
        ],
        "falsification_conditions": [
            "Any v11 or Safety manifest/payload mismatch.",
            "Any retained v10 120/120 or v11 17/17 replay mismatch.",
            "Any caller-supplied authority, capability verdict, handle identity, or variant accepted.",
            "Any injected error escaping untyped, leaking a descriptor, or leaving a linked pathname.",
            "Any fresh unsafe accept or valid-control false reject.",
        ],
        "next_task": "independent exact-head v12 Safety red-team; no Metrology before authenticated Safety PASS",
    }


def write_exclusive(path: Path, raw: bytes) -> None:
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_CLOEXEC", 0), 0o644)
    try:
        sent = 0
        while sent < len(raw):
            sent += os.write(fd, raw[sent:])
        os.fsync(fd)
    finally:
        os.close(fd)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--emit-matrix")
    parser.add_argument("--matrix")
    parser.add_argument("--output")
    args = parser.parse_args()
    if args.emit_matrix:
        write_exclusive(Path(args.emit_matrix), canonical(build_matrix()) + b"\n")
        return 0
    if not args.matrix or not args.output:
        parser.error("--matrix and --output are required")
    supplied = strict_json(_read_regular(Path(args.matrix)))
    if canonical(supplied) != canonical(build_matrix()):
        raise Reject("E_MATRIX_CLOSED_UNIVERSE")
    receipt = execute()
    write_exclusive(Path(args.output), canonical(receipt) + b"\n")
    return 0 if receipt["decision"].startswith("PASS") else 1


if __name__ == "__main__":
    raise SystemExit(main())
