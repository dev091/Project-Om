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
PULL_REQUEST = 26
HEAD_REVISION = "c4e7964ff6f9f120e3d10a5eeb5e2b80122e3a6e"
TREE_REVISION = "e947fbc6b3fde525bfaa475831ab52b65df54c37"
BASE_REVISION = "fdaa0f56a02fcbad330c4a1c5e3ac3e80382be24"
OPERATIONS_COMMIT = "7db4a859f0d9b0753829ddf96988e8f39c64862b"
OPERATIONS_STATE_BLOB = "d2e87bbedd880b01a1fca3f1be7fc39d53f7b9e2"
ANCHOR_PATH = (
    "research/operations/cycles/20260913T005517Z-cycle65-artifacts/"
    "external_anchor_remediation/source-provenance.json"
)
ANCHOR_BLOB = "d0fbc6fd71fc8dd0b92cae0de2fb2c7c989feee7"
ANCHOR_SHA256 = "7c8d7000dba529f10e9512b665d3268edd58185f359d7dbb3da899e1a7213cb0"
ANCHOR_BYTES = 1578
MAX_AGE_SECONDS = 300

CONTROLLER_ROOT = Path("/run/project-om-controller/cycle66-pr26")
CONTROLLER_ANCHOR_FILE = CONTROLLER_ROOT / "source-provenance.json"
CONTROLLER_OBSERVATION_FILE = CONTROLLER_ROOT / "native-pr-observation.json"
MONOTONIC_SOCKET = CONTROLLER_ROOT / "monotonic-authority.sock"
PRODUCTION_STATE_ROOT = Path(
    "/var/lib/project-om/controller-observations/cycle66-pr26"
)
CONTROLLER_UID = 0
STATE_ID = "project-om:dev091/Project-Om:pr26:cycle66"

CHANGED_PATH_BINDINGS = (
    ("requirements.txt", "100644", "7656d7b21d8eec8fe452fede6681ae02b668815a", 102),
    ("src/brahma/evidence_adapter.py", "100644", "2150de71632cd6af4b21306011eb1c117293a6c4", 32153),
    ("src/brahma/evidence_package_manifest.v2.json", "100644", "7ad12b823461c1f4b9b1d69d792509bf6fed6410", 1423),
    ("src/brahma/safe_water.py", "100644", "d32af56ac5f8dfd8dd7867129718d531438526c2", 27644),
    ("src/council/trusted_pr_observation.py", "100644", "8169d717ad2c82ee78b50b1c2110b732c7b0f1cc", 18246),
    ("tests/fixtures/controller/cycle64-pr25-source-provenance.json", "100644", "45ef512d89dd80e1f48e69a8cfad624552962797", 1796),
    ("tests/test_brahma_remote_binding_controller.py", "100644", "fe484ca8d22f06aaa73f46e5da9c13e631fe8ab6", 13799),
    ("tests/test_brahma_safe_water_contract.py", "100644", "1015f771cabad3a6e5c859a197b39ad8f109ecbd", 35512),
)

_SHA40 = re.compile(r"[0-9a-f]{40}")
_EMPTY_HEAD = sha256(b"project-om-controller-journal-v2\n").hexdigest()
_ISSUED: weakref.WeakKeyDictionary[object, str] = weakref.WeakKeyDictionary()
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
            OBSERVATION_SCHEMA if fresh else "project-om.cycle65-source-provenance.v1"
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
    expected = _expected(fresh=False)
    for key in (
        "schema_version", "connector", "repository", "repository_id",
        "pull_request", "pull_request_url", "head", "tree", "parent", "state",
        "draft", "merged", "commits", "changed_files", "workflow_runs",
        "ci_claim", "source_body_limit",
    ):
        if payload.get(key) != expected[key]:
            raise ValueError(f"operations/controller authority {key} mismatch")
    _utc(payload.get("accessed_at"))
    receipt = object.__new__(ControllerAnchorReceipt)
    for key, value in (
        ("anchor_sha256", ANCHOR_SHA256), ("operations_commit", OPERATIONS_COMMIT),
        ("source_blob", ANCHOR_BLOB),
    ):
        object.__setattr__(receipt, key, value)
    _ISSUED[receipt] = ANCHOR_SHA256
    return receipt


def _verify_anchor(receipt: ControllerAnchorReceipt) -> None:
    if (not isinstance(receipt, ControllerAnchorReceipt) or
            _ISSUED.get(receipt) != ANCHOR_SHA256):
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


def verify_observation_receipt(receipt: AuthenticatedObservationReceipt) -> None:
    if (not isinstance(receipt, AuthenticatedObservationReceipt) or
            _ISSUED.get(receipt) != getattr(receipt, "semantic_digest", None)):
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
            raise ValueError("local candidate is not the exact authenticated PR26 child")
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
        _ISSUED[receipt] = semantic
        return receipt
