"""Controller-native PR verification with an external monotonic replay authority.

Production paths are fixed policy. Candidate code never provisions authority,
selects state roots, supplies a clock, or repairs state. The local journal is an
audit mirror; a fixed Unix peer performs the authoritative compare-and-advance.
Missing/mismatched external state fails closed. This is a software contract, not
a deployment or protection from a process already holding controller privileges.
"""

from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha256
import fcntl
import json
import os
from pathlib import Path
import re
import socket
import stat
import struct
from typing import Any, Mapping
import weakref

AUTHENTICATED_STATE = "REMOTE_AUTHENTICATED"
LOCAL_STATE = "LOCAL_CONSISTENCY_PENDING_REMOTE_AUTH"
OBSERVATION_SCHEMA = "project-om.native-github-pr-observation.v1"
REPOSITORY = "dev091/Project-Om"
REPOSITORY_ID = 1362058380
PULL_REQUEST = 28
HEAD_REVISION = "88f0617d4c6bed4fe08c279a6e823f4cc19a480c"
TREE_REVISION = "481c2dff74f42bda8e4f5a45eff5e9aa46ba8f29"
BASE_REVISION = "d162807fc41e0f03d93275cf3555411589b9134e"
OPERATIONS_COMMIT = "1e5fa1b368ceae86b429629b0ab4ef9017067efe"
OPERATIONS_STATE_BLOB = "adf66fc109f8411c4b6aa47db85675f908eba84c"
ANCHOR_PATH = (
    "research/operations/cycles/20260913T040426Z-cycle68-artifacts/"
    "pr28_safety_recovery/source-provenance.json"
)
ANCHOR_BLOB = "564fffbd5e7fef72dd793972ef901e9abd49321b"
ANCHOR_SHA256 = "0de495fff421a752850f12c685c95a6307109acf386b0c4b08e0a88233de4887"
ANCHOR_BYTES = 3978
MAX_AGE_SECONDS = 300

CONTROLLER_ROOT = Path("/run/project-om-controller/cycle68-pr28")
CONTROLLER_ANCHOR_FILE = CONTROLLER_ROOT / "source-provenance.json"
CONTROLLER_OBSERVATION_FILE = CONTROLLER_ROOT / "native-pr-observation.json"
MONOTONIC_SOCKET = CONTROLLER_ROOT / "monotonic-authority.sock"
PRODUCTION_STATE_ROOT = Path(
    "/var/lib/project-om/controller-observations/cycle68-pr28"
)
CONTROLLER_UID = 0
STATE_ID = "project-om:dev091/Project-Om:pr28:cycle68"

CHANGED_PATH_BINDINGS = (
    ("src/brahma/evidence_adapter.py", "100644", "0e20c7bb3e86b66129f698f1fc56570d9132f544", 32470),
    ("src/brahma/evidence_package_manifest.v2.json", "100644", "97d72daeb4d9936ecd8f19d007a5f11278b711fa", 1423),
    ("src/council/trusted_pr_observation.py", "100644", "3efa11f5fd88fad5e20e94db085ced1ff5ac5422", 23573),
    ("tests/fixtures/controller/cycle67-pr27-safety-provenance.json", "100644", "8e7355dc0a579ef5de96cec7ee066225e22b092e", 3135),
    ("tests/test_brahma_remote_binding_controller.py", "100644", "9491d285b507b392f183b27bda2a824cb868861f", 15089),
    ("tests/test_brahma_safe_water_contract.py", "100644", "89b723846b458347bd793eaa75bcd45bd21c64e8", 35646),
)

_SHA40 = re.compile(r"[0-9a-f]{40}")
_EMPTY_HEAD = sha256(b"project-om-controller-journal-v2\n").hexdigest()
_PROCESS_EPOCH = object()
_ANCHOR_ISSUED: weakref.WeakKeyDictionary[object, tuple[object, ...]] = (
    weakref.WeakKeyDictionary()
)
_OBSERVATION_ISSUED: weakref.WeakKeyDictionary[object, tuple[object, ...]] = (
    weakref.WeakKeyDictionary()
)


def _clear_inherited_issuance() -> None:
    """Invalidate every receipt registry in a POSIX fork child.

    The callback is private and only removes authority. It cannot provision,
    recreate, or insert an issuance record. The PID check below remains the
    fail-closed backstop on hosts where at-fork callbacks are unavailable.
    """

    global _PROCESS_EPOCH
    _PROCESS_EPOCH = object()
    _ANCHOR_ISSUED.clear()
    _OBSERVATION_ISSUED.clear()


if hasattr(os, "register_at_fork"):
    os.register_at_fork(after_in_child=_clear_inherited_issuance)
_TOP_KEYS = {
    "accessed_at", "changed_files", "changed_path_blobs", "ci_claim", "commits",
    "connector", "connector_sources", "draft", "head", "merged", "parent",
    "pull_request", "pull_request_url", "repository", "repository_id",
    "schema_version", "source_body_limit", "state", "tree", "workflow_runs",
}


def _canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":")).encode() + b"\n"


def _unique(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _json(raw: bytes, label: str, *, canonical: bool) -> dict[str, Any]:
    if type(raw) is not bytes or not raw or len(raw) > 262144:
        raise ValueError(f"{label} bytes are missing or exceed the bound")
    try:
        value = json.loads(raw.decode(), object_pairs_hook=_unique)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"{label} is not strict UTF-8 JSON") from exc
    if type(value) is not dict or (canonical and raw != _canonical(value)):
        raise ValueError(f"{label} must be a canonical JSON object")
    return value


def _utc(value: object) -> datetime:
    if not isinstance(value, str) or not re.fullmatch(
        r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?Z", value
    ):
        raise ValueError("accessed_at must be canonical UTC")
    return datetime.fromisoformat(value[:-1] + "+00:00")


def _expected(*, fresh: bool) -> dict[str, object]:
    return {
        "schema_version": (
            OBSERVATION_SCHEMA if fresh else "project-om.cycle68-safety-provenance.v1"
        ),
        "connector": "authenticated GitHub connector", "repository": REPOSITORY,
        "repository_id": REPOSITORY_ID, "pull_request": PULL_REQUEST,
        "pull_request_url": f"https://github.com/{REPOSITORY}/pull/{PULL_REQUEST}",
        "head": HEAD_REVISION, "tree": TREE_REVISION, "parent": BASE_REVISION,
        "state": "open", "draft": True, "merged": False, "commits": 1,
        "changed_files": len(CHANGED_PATH_BINDINGS),
        "changed_path_blobs": [list(row) for row in CHANGED_PATH_BINDINGS],
        "connector_sources": [
            f"https://api.github.com/repos/{REPOSITORY}",
            f"https://api.github.com/repos/{REPOSITORY}/pulls/{PULL_REQUEST}",
            f"https://api.github.com/repos/{REPOSITORY}/git/commits/{HEAD_REVISION}",
            f"https://api.github.com/repos/{REPOSITORY}/pulls/{PULL_REQUEST}/files",
        ],
        "workflow_runs": [], "ci_claim": "NO_RUN_OBSERVED",
        "source_body_limit": {"count": 4, "state": "UNAVAILABLE_UNVERIFIED"},
    }


def _validate_observation(value: Mapping[str, object], now: datetime) -> None:
    if type(value) is not dict or set(value) != _TOP_KEYS:
        raise ValueError("native connector observation schema mismatch")
    expected = _expected(fresh=True)
    for key, wanted in expected.items():
        actual = value.get(key)
        if key in {"repository_id", "pull_request", "commits", "changed_files"}:
            if type(actual) is not int:
                raise ValueError(f"{key} must be an exact integer")
        if actual != wanted:
            raise ValueError(f"native connector {key} differs from pinned authority")
    if type(value["source_body_limit"]) is not dict or type(
        value["source_body_limit"].get("count")
    ) is not int:
        raise ValueError("source body count must be an exact integer")
    age = (now - _utc(value["accessed_at"])).total_seconds()
    if now.tzinfo != timezone.utc or age < 0 or age > MAX_AGE_SECONDS:
        raise ValueError("native connector observation is future-dated or stale")


def _secure_ancestors(path: Path) -> None:
    if not path.is_absolute():
        raise ValueError("controller path must be absolute")
    current = Path(path.anchor)
    for part in path.parts[1:-1]:
        current /= part
        info = os.lstat(current)
        if stat.S_ISLNK(info.st_mode) or not stat.S_ISDIR(info.st_mode):
            raise ValueError("controller path contains a symlink or non-directory")


def _read_fixed(path: Path, label: str) -> bytes:
    _secure_ancestors(path)
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
    try:
        info = os.fstat(fd)
        if (not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or
                info.st_uid != CONTROLLER_UID or stat.S_IMODE(info.st_mode) & 0o077):
            raise ValueError(f"{label} lacks fixed controller ownership/mode")
        parts = []
        while True:
            chunk = os.read(fd, 65536)
            if not chunk:
                break
            parts.append(chunk)
        return b"".join(parts)
    finally:
        os.close(fd)


class ControllerAnchorReceipt:
    __slots__ = ("anchor_sha256", "operations_commit", "source_blob", "__weakref__")

    def __new__(cls, *_: object, **__: object) -> "ControllerAnchorReceipt":
        raise TypeError("ControllerAnchorReceipt is fixed-loader issued")

    def __setattr__(self, _name: str, _value: object) -> None:
        raise AttributeError("ControllerAnchorReceipt is immutable")


def load_controller_anchor() -> ControllerAnchorReceipt:
    raw = _read_fixed(CONTROLLER_ANCHOR_FILE, "operations/controller authority")
    if len(raw) != ANCHOR_BYTES or sha256(raw).hexdigest() != ANCHOR_SHA256:
        raise ValueError("operations/controller authority is not the pinned blob")
    payload = _json(raw, "operations/controller authority", canonical=False)
    if payload.get("schema_version") != "project-om.cycle68-safety-provenance.v1":
        raise ValueError("operations/controller authority schema mismatch")
    target = payload.get("frozen_target")
    if type(target) is not dict:
        raise ValueError("operations/controller authority target is missing")
    expected_target = {
        "repository": REPOSITORY, "pull_request": PULL_REQUEST,
        "state": "open", "draft": True, "merged": False,
        "head": HEAD_REVISION, "tree": TREE_REVISION, "parent": BASE_REVISION,
        "commits": 1, "changed_paths": len(CHANGED_PATH_BINDINGS),
        "workflow_runs": 0,
        "url": f"https://github.com/{REPOSITORY}/pull/{PULL_REQUEST}",
    }
    if target != expected_target:
        raise ValueError("operations/controller authority target mismatch")
    raw_bindings = payload.get("path_bindings")
    if type(raw_bindings) is not list or any(
        type(item) is not dict or set(item) != {
            "path", "mode", "blob", "bytes", "sha256"
        }
        for item in raw_bindings
    ):
        raise ValueError("operations/controller authority path bindings malformed")
    actual_bindings = tuple(
        (item["path"], item["mode"], item["blob"], item["bytes"])
        for item in raw_bindings
    )
    if actual_bindings != CHANGED_PATH_BINDINGS:
        raise ValueError("operations/controller authority path bindings mismatch")
    if payload.get("source_body_limit") != {
        "count": 4, "state": "UNAVAILABLE_UNVERIFIED"
    }:
        raise ValueError("operations/controller authority source limit mismatch")
    _utc(payload.get("accessed_at"))
    receipt = object.__new__(ControllerAnchorReceipt)
    for key, value in (
        ("anchor_sha256", ANCHOR_SHA256), ("operations_commit", OPERATIONS_COMMIT),
        ("source_blob", ANCHOR_BLOB),
    ):
        object.__setattr__(receipt, key, value)
    _ANCHOR_ISSUED[receipt] = (
        os.getpid(), _PROCESS_EPOCH, ANCHOR_SHA256, OPERATIONS_COMMIT, ANCHOR_BLOB
    )
    return receipt


def _verify_anchor(receipt: ControllerAnchorReceipt) -> None:
    if (not isinstance(receipt, ControllerAnchorReceipt) or
            _ANCHOR_ISSUED.get(receipt) != (
                os.getpid(), _PROCESS_EPOCH,
                getattr(receipt, "anchor_sha256", None),
                getattr(receipt, "operations_commit", None),
                getattr(receipt, "source_blob", None),
            ) or _ANCHOR_ISSUED.get(receipt) != (
                os.getpid(), _PROCESS_EPOCH,
                ANCHOR_SHA256, OPERATIONS_COMMIT, ANCHOR_BLOB
            )):
        raise ValueError("controller anchor receipt was not fixed-loader issued")


def _secure_state_root() -> None:
    _secure_ancestors(PRODUCTION_STATE_ROOT / "entry")
    info = os.lstat(PRODUCTION_STATE_ROOT)
    if (not stat.S_ISDIR(info.st_mode) or stat.S_ISLNK(info.st_mode) or
            info.st_uid != CONTROLLER_UID or stat.S_IMODE(info.st_mode) & 0o077):
        raise ValueError("controller state root lacks fixed ownership/mode")


def _read_record(path: Path, label: str) -> dict[str, Any]:
    return _json(_read_fixed(path, label), label, canonical=True)


def _entry(previous: str, kind: str, digest: str, generation: int) -> dict[str, object]:
    body = {"digest": digest, "generation": generation, "kind": kind,
            "previous": previous}
    return {**body, "entry_sha256": sha256(_canonical(body)).hexdigest()}


def _validate_journal(journal: dict[str, Any]) -> None:
    if set(journal) != {
        "entries", "generation", "head_sha256", "schema_version", "state_id"
    } or journal["schema_version"] != "project-om.controller-journal.v2" or (
        journal["state_id"] != STATE_ID
    ):
        raise ValueError("controller journal authority mismatch")
    if type(journal["generation"]) is not int or type(journal["entries"]) is not list:
        raise ValueError("controller journal types are invalid")
    previous = _EMPTY_HEAD
    for generation, item in enumerate(journal["entries"], 1):
        if type(item) is not dict or set(item) != {
            "digest", "entry_sha256", "generation", "kind", "previous"
        } or item["generation"] != generation or item["previous"] != previous or (
            item["kind"] not in {"accepted", "revoked"}
        ):
            raise ValueError("controller journal chain mismatch")
        body = {key: item[key] for key in ("digest", "generation", "kind", "previous")}
        previous = sha256(_canonical(body)).hexdigest()
        if item["entry_sha256"] != previous:
            raise ValueError("controller journal entry digest mismatch")
    if journal["generation"] != len(journal["entries"]) or journal["head_sha256"] != previous:
        raise ValueError("controller journal generation/head mismatch")


def _semantic_digest(observation: Mapping[str, object]) -> str:
    stable = dict(observation)
    stable.pop("accessed_at", None)
    return sha256(_canonical(stable)).hexdigest()


def _external_cas(previous_generation: int, previous_head: str,
                  next_generation: int, next_head: str, digest: str,
                  kind: str) -> None:
    try:
        _secure_ancestors(MONOTONIC_SOCKET)
        info = os.lstat(MONOTONIC_SOCKET)
    except OSError as exc:
        raise ValueError("external monotonic authority is unavailable") from exc
    if (not stat.S_ISSOCK(info.st_mode) or info.st_uid != CONTROLLER_UID or
            stat.S_IMODE(info.st_mode) & 0o077):
        raise ValueError("external monotonic authority socket identity mismatch")
    request = {
        "action": "compare-and-advance", "kind": kind,
        "next_generation": next_generation, "next_head_sha256": next_head,
        "previous_generation": previous_generation,
        "previous_head_sha256": previous_head, "semantic_digest": digest,
        "state_id": STATE_ID,
    }
    try:
        client_context = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    except OSError as exc:
        raise ValueError("external monotonic authority transport is unavailable") from exc
    with client_context as client:
        client.settimeout(2)
        try:
            client.connect(os.fspath(MONOTONIC_SOCKET))
        except OSError as exc:
            raise ValueError("external monotonic authority is unavailable") from exc
        if not hasattr(socket, "SO_PEERCRED"):
            raise ValueError("peer credential authentication is unavailable")
        _pid, uid, _gid = struct.unpack(
            "3i", client.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12)
        )
        if uid != CONTROLLER_UID:
            raise ValueError("external monotonic authority peer mismatch")
        client.sendall(_canonical(request)); client.shutdown(socket.SHUT_WR)
        response = bytearray()
        while len(response) <= 65536:
            chunk = client.recv(65536 - len(response))
            if not chunk:
                break
            response.extend(chunk)
    expected = {
        "next_generation": next_generation, "next_head_sha256": next_head,
        "previous_generation": previous_generation,
        "previous_head_sha256": previous_head, "semantic_digest": digest,
        "state_id": STATE_ID, "status": "ADVANCED",
    }
    if _json(bytes(response), "external monotonic response", canonical=True) != expected:
        raise ValueError("external authority did not atomically advance exact state")


class AuthenticatedObservationReceipt:
    __slots__ = (
        "repository", "repository_id", "pull_request", "head", "tree", "base",
        "observed_at", "content_sha256", "semantic_digest", "anchor_sha256",
        "operations_commit", "replay_generation", "authentication_state",
        "__weakref__",
    )

    def __new__(cls, *_: object, **__: object) -> "AuthenticatedObservationReceipt":
        raise TypeError("AuthenticatedObservationReceipt is verifier issued")

    def __setattr__(self, _name: str, _value: object) -> None:
        raise AttributeError("AuthenticatedObservationReceipt is immutable")


def _observation_receipt_payload(
    receipt: AuthenticatedObservationReceipt,
) -> dict[str, object]:
    """Return every authority-bearing field covered by controller issuance."""

    return {
        "anchor_sha256": receipt.anchor_sha256,
        "authentication_state": receipt.authentication_state,
        "base": receipt.base,
        "content_sha256": receipt.content_sha256,
        "head": receipt.head,
        "observed_at": receipt.observed_at,
        "operations_commit": receipt.operations_commit,
        "pull_request": receipt.pull_request,
        "replay_generation": receipt.replay_generation,
        "repository": receipt.repository,
        "repository_id": receipt.repository_id,
        "semantic_digest": receipt.semantic_digest,
        "tree": receipt.tree,
    }


def _observation_issuance_digest(receipt: AuthenticatedObservationReceipt) -> str:
    return sha256(_canonical(_observation_receipt_payload(receipt))).hexdigest()


def verify_observation_receipt(receipt: AuthenticatedObservationReceipt) -> None:
    if not isinstance(receipt, AuthenticatedObservationReceipt):
        raise ValueError("observation receipt was not issued by this controller process")
    try:
        current = _observation_issuance_digest(receipt)
    except (AttributeError, TypeError, ValueError):
        raise ValueError(
            "observation receipt was not issued by this controller process"
        ) from None
    if _OBSERVATION_ISSUED.get(receipt) != (
        os.getpid(), _PROCESS_EPOCH, current
    ):
        raise ValueError("observation receipt was not issued by this controller process")


class TrustedPrObservationVerifier:
    __slots__ = ("_anchor",)

    def __new__(cls, *_: object, **__: object) -> "TrustedPrObservationVerifier":
        raise TypeError("use TrustedPrObservationVerifier.production()")

    @classmethod
    def production(cls) -> "TrustedPrObservationVerifier":
        instance = object.__new__(cls)
        instance._anchor = load_controller_anchor()
        return instance

    def verify_evidence(self, evidence: object) -> AuthenticatedObservationReceipt:
        from src.brahma.evidence_adapter import (
            EvidencePackageReceipt, local_comparison_tuple, verify_evidence_receipt,
        )

        if not isinstance(evidence, EvidencePackageReceipt):
            raise TypeError("repository-loader-issued evidence receipt required")
        verify_evidence_receipt(evidence)
        local = local_comparison_tuple(evidence)
        if (local["authentication_state"] != LOCAL_STATE or
                local["repository"] != REPOSITORY or local["parent"] != HEAD_REVISION or
                evidence.authorized_basis_revision != HEAD_REVISION or
                not _SHA40.fullmatch(str(local["revision"])) or
                not _SHA40.fullmatch(str(local["tree"]))):
            raise ValueError("local candidate is not the exact authenticated PR28 child")
        expected_paths = {
            path: {"mode": mode, "blob": blob}
            for path, mode, blob in evidence.trusted_path_bindings
        }
        if local["trusted_paths"] != expected_paths:
            raise ValueError("local candidate path/blob/mode set is not exact")

        _verify_anchor(self._anchor)
        observation_bytes = _read_fixed(
            CONTROLLER_OBSERVATION_FILE, "native connector observation"
        )
        observation = _json(
            observation_bytes, "native connector observation", canonical=True
        )
        _validate_observation(observation, datetime.now(timezone.utc))
        content_digest = sha256(observation_bytes).hexdigest()
        semantic = _semantic_digest(observation)

        _secure_state_root()
        lock_fd = os.open(
            PRODUCTION_STATE_ROOT / "journal.lock",
            os.O_RDWR | os.O_NOFOLLOW | os.O_CLOEXEC,
        )
        try:
            fcntl.flock(lock_fd, fcntl.LOCK_EX)
            journal = _read_record(
                PRODUCTION_STATE_ROOT / "journal.json", "controller journal"
            )
            _validate_journal(journal)
            seal = _read_record(
                PRODUCTION_STATE_ROOT / "seal.json", "controller journal seal"
            )
            if seal != {
                "generation": journal["generation"],
                "head_sha256": journal["head_sha256"], "state_id": STATE_ID,
            }:
                raise ValueError("controller audit mirror seal mismatch")
            prior = {item["digest"]: item["kind"] for item in journal["entries"]}
            if semantic in prior:
                raise ValueError(f"connector observation already {prior[semantic]}")
            kind = (
                "revoked" if (PRODUCTION_STATE_ROOT / "revoked" / semantic).exists()
                else "accepted"
            )
            generation = journal["generation"] + 1
            item = _entry(journal["head_sha256"], kind, semantic, generation)
            _external_cas(
                journal["generation"], journal["head_sha256"], generation,
                item["entry_sha256"], semantic, kind,
            )
            updated = {
                "entries": journal["entries"] + [item], "generation": generation,
                "head_sha256": item["entry_sha256"],
                "schema_version": "project-om.controller-journal.v2",
                "state_id": STATE_ID,
            }
            for name, payload in (
                ("journal.json", updated),
                ("seal.json", {
                    "generation": generation, "head_sha256": item["entry_sha256"],
                    "state_id": STATE_ID,
                }),
            ):
                temporary = PRODUCTION_STATE_ROOT / f"{name}.tmp-{os.getpid()}"
                fd = os.open(
                    temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL |
                    os.O_NOFOLLOW | os.O_CLOEXEC, 0o600,
                )
                try:
                    os.write(fd, _canonical(payload)); os.fsync(fd)
                finally:
                    os.close(fd)
                os.replace(temporary, PRODUCTION_STATE_ROOT / name)
            if kind == "revoked":
                raise ValueError("connector observation has been revoked")
        finally:
            fcntl.flock(lock_fd, fcntl.LOCK_UN); os.close(lock_fd)

        receipt = object.__new__(AuthenticatedObservationReceipt)
        values = {
            "repository": REPOSITORY, "repository_id": REPOSITORY_ID,
            "pull_request": PULL_REQUEST, "head": HEAD_REVISION,
            "tree": TREE_REVISION, "base": BASE_REVISION,
            "observed_at": observation["accessed_at"],
            "content_sha256": content_digest, "semantic_digest": semantic,
            "anchor_sha256": ANCHOR_SHA256, "operations_commit": OPERATIONS_COMMIT,
            "replay_generation": generation, "authentication_state": AUTHENTICATED_STATE,
        }
        for key, value in values.items():
            object.__setattr__(receipt, key, value)
        _OBSERVATION_ISSUED[receipt] = (
            os.getpid(), _PROCESS_EPOCH, _observation_issuance_digest(receipt)
        )
        return receipt
