"""Consume native GitHub-connector observations under a pre-existing anchor.

Authority is the exact Cycle 64 controller provenance blob recorded on the
operations branch before this candidate started. Candidate code, tests and
observation fields cannot replace that byte identity. No caller-supplied
authentication flag or candidate-generated signature is accepted.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
import fcntl
import json
import os
from pathlib import Path
import re
import stat
from typing import Any, Mapping


AUTHENTICATED_STATE = "REMOTE_AUTHENTICATED"
LOCAL_STATE = "LOCAL_CONSISTENCY_PENDING_REMOTE_AUTH"
OBSERVATION_SCHEMA = "project-om.native-github-pr-observation.v1"
REPOSITORY = "dev091/Project-Om"
REPOSITORY_ID = 1362058380
PULL_REQUEST = 25
HEAD_REVISION = "fdaa0f56a02fcbad330c4a1c5e3ac3e80382be24"
TREE_REVISION = "f7538e28c75c83c851d039a1624db0d54f72863c"
BASE_REVISION = "8f2c330c8562014c105982ab501bd9bac5f38e20"
OPERATIONS_COMMIT = "f7a48761f2fd0e6167dcfbfc66c0bd5268371eb8"
OPERATIONS_STATE_COMMIT = "b1014eb0199847b1de8006fccd4a89dc225e8145"
OPERATIONS_STATE_BLOB = "759975b1aae3a310610820cfe97979b4133bc91a"
ANCHOR_PATH = (
    "research/operations/cycles/20260912T235544Z-cycle64-artifacts/"
    "authenticated_controller_remediation/source-provenance.json"
)
ANCHOR_BLOB = "45ef512d89dd80e1f48e69a8cfad624552962797"
ANCHOR_SHA256 = "ce1f7516508fe726e31287df8cd6b27d0091468b4c16e0ab087b566e443d3963"
ANCHOR_BYTES = 1796
MAX_AGE_SECONDS = 300
PRODUCTION_STATE_ROOT = Path("/var/lib/project-om/controller-observations/cycle64-pr25")
CHANGED_PATH_BINDINGS = (
    ("requirements.txt", "100644", "2ab21a2ce4e1b941b5afcc4172929eccde79ce09", 127),
    ("src/brahma/evidence_adapter.py", "100644", "1d0e656a3edfd954826f10c228364e3784bdd1b0", 28319),
    ("src/brahma/evidence_package_manifest.v2.json", "100644", "61c8b9472713d56e55c7eae95747dea8cbdb83a5", 1423),
    ("src/council/trusted_pr_observation.py", "100644", "774cc4b2a5a204f0d163206e39784aeaacfd6f86", 13416),
    ("tests/remote_binding_controller.py", "100644", "e2a69eedd32a47cf14c776f48936a87e9e541791", 369),
    ("tests/test_brahma_remote_binding_controller.py", "100644", "c420a99b8a8deb80e24d870280f1c4699fc99537", 10937),
    ("tests/test_brahma_safe_water_contract.py", "100644", "6dfca7984cd24891ec7476e58f7775b944769373", 35512),
)

_SHA40 = re.compile(r"[0-9a-f]{40}")
_TOP_KEYS = {
    "accessed_at", "changed_files", "changed_path_blobs", "ci_claim",
    "commits", "connector", "connector_sources", "draft", "head", "merged",
    "parent", "pull_request", "pull_request_url", "repository", "repository_id",
    "schema_version", "source_body_limit", "state", "tree", "workflow_runs",
}
_LOCAL_KEYS = {
    "authentication_state", "parent", "repository", "revision", "tree",
    "trusted_paths",
}
_STATE_ANCHOR = {
    "anchor_blob": ANCHOR_BLOB,
    "anchor_sha256": ANCHOR_SHA256,
    "operations_commit": OPERATIONS_COMMIT,
    "schema_version": "project-om.controller-state-anchor.v1",
}
_EMPTY_HEAD = sha256(b"project-om-controller-journal-v1\n").hexdigest()


def _canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":")).encode("utf-8") + b"\n"


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    value: dict[str, Any] = {}
    for key, item in pairs:
        if key in value:
            raise ValueError(f"duplicate JSON key: {key}")
        value[key] = item
    return value


def _json(raw: bytes, label: str, *, canonical: bool) -> dict[str, Any]:
    if type(raw) is not bytes or not raw or len(raw) > 256 * 1024:
        raise ValueError(f"{label} bytes are missing or exceed the bound")
    try:
        value = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"{label} is not strict UTF-8 JSON") from exc
    if type(value) is not dict:
        raise ValueError(f"{label} must be a JSON object")
    if canonical and raw != _canonical(value):
        raise ValueError(f"{label} must use canonical JSON encoding")
    return value


def _exact_int(value: object, expected: int, label: str) -> None:
    if type(value) is not int or value != expected:
        raise ValueError(f"{label} must be the exact pinned integer")


def _utc(value: object) -> datetime:
    if not isinstance(value, str) or not re.fullmatch(
        r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?Z", value
    ):
        raise ValueError("accessed_at must be canonical UTC")
    parsed = datetime.fromisoformat(value[:-1] + "+00:00")
    if parsed.tzinfo != timezone.utc:
        raise ValueError("accessed_at must be UTC")
    return parsed


def _validate_payload(value: Mapping[str, object], *, fresh: bool,
                      now: datetime | None = None) -> None:
    if type(value) is not dict or set(value) != _TOP_KEYS:
        raise ValueError("native connector observation schema mismatch")
    _exact_int(value["repository_id"], REPOSITORY_ID, "repository_id")
    _exact_int(value["pull_request"], PULL_REQUEST, "pull_request")
    _exact_int(value["commits"], 1, "commits")
    _exact_int(value["changed_files"], len(CHANGED_PATH_BINDINGS), "changed_files")
    expected = {
        "schema_version": "project-om.source-provenance.v1" if not fresh else OBSERVATION_SCHEMA,
        "connector": "authenticated GitHub connector",
        "repository": REPOSITORY,
        "pull_request_url": f"https://github.com/{REPOSITORY}/pull/{PULL_REQUEST}",
        "head": HEAD_REVISION, "tree": TREE_REVISION, "parent": BASE_REVISION,
        "state": "open", "draft": True, "merged": False,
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
    for key, expected_value in expected.items():
        if value.get(key) != expected_value:
            raise ValueError(f"native connector {key} differs from pinned authority")
    rows = value["changed_path_blobs"]
    if type(rows) is not list or len(rows) != len(CHANGED_PATH_BINDINGS):
        raise ValueError("changed path binding count differs from pinned authority")
    for row, pinned in zip(rows, CHANGED_PATH_BINDINGS):
        if type(row) is not list or len(row) != 4 or type(row[3]) is not int:
            raise ValueError("changed path binding types are invalid")
        if tuple(row) != pinned:
            raise ValueError("changed path binding differs from pinned authority")
    limit = value["source_body_limit"]
    if type(limit) is not dict or type(limit.get("count")) is not int:
        raise ValueError("source body count must be an exact integer")
    observed = _utc(value["accessed_at"])
    if fresh:
        if now is None or now.tzinfo != timezone.utc:
            raise ValueError("controller now must be timezone-aware UTC")
        age = (now - observed).total_seconds()
        if age < 0 or age > MAX_AGE_SECONDS:
            raise ValueError("native connector observation is future-dated or stale")


class ControllerAnchorReceipt:
    __slots__ = ("anchor_sha256", "operations_commit", "source_blob", "payload")

    def __new__(cls, *_: object, **__: object) -> "ControllerAnchorReceipt":
        raise TypeError("ControllerAnchorReceipt is exact-anchor-loader issued")

    def __setattr__(self, _name: str, _value: object) -> None:
        raise AttributeError("ControllerAnchorReceipt is immutable")


def load_controller_anchor(
    anchor_bytes: bytes,
    _expected_bytes: int = ANCHOR_BYTES,
    _expected_sha256: str = ANCHOR_SHA256,
) -> ControllerAnchorReceipt:
    if len(anchor_bytes) != _expected_bytes or sha256(anchor_bytes).hexdigest() != _expected_sha256:
        raise ValueError("operations/controller authority is not the pinned pre-existing blob")
    payload = _json(anchor_bytes, "operations/controller authority", canonical=False)
    _validate_payload(payload, fresh=False)
    receipt = object.__new__(ControllerAnchorReceipt)
    object.__setattr__(receipt, "anchor_sha256", ANCHOR_SHA256)
    object.__setattr__(receipt, "operations_commit", OPERATIONS_COMMIT)
    object.__setattr__(receipt, "source_blob", ANCHOR_BLOB)
    object.__setattr__(receipt, "payload", payload)
    return receipt


def _verify_anchor(receipt: ControllerAnchorReceipt) -> None:
    if not isinstance(receipt, ControllerAnchorReceipt):
        raise TypeError("pre-existing controller anchor receipt required")
    if (receipt.anchor_sha256, receipt.operations_commit, receipt.source_blob) != (
        ANCHOR_SHA256, OPERATIONS_COMMIT, ANCHOR_BLOB
    ):
        raise ValueError("controller anchor receipt was substituted")
    _validate_payload(receipt.payload, fresh=False)


def _secure_directory(path: Path) -> None:
    if not path.is_absolute():
        raise ValueError("controller state root must be absolute")
    current = Path(path.anchor)
    for part in path.parts[1:]:
        current = current / part
        info = os.lstat(current)
        if stat.S_ISLNK(info.st_mode) or not stat.S_ISDIR(info.st_mode):
            raise ValueError("controller state path contains a symlink or non-directory")
    if stat.S_IMODE(os.stat(path, follow_symlinks=False).st_mode) & 0o077:
        raise ValueError("controller state root must not be group/world accessible")


def _read_exact(path: Path, label: str) -> dict[str, Any]:
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        info = os.fstat(descriptor)
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise ValueError(f"{label} is not a unique regular file")
        chunks: list[bytes] = []
        while True:
            chunk = os.read(descriptor, 65536)
            if not chunk:
                break
            chunks.append(chunk)
    finally:
        os.close(descriptor)
    return _json(b"".join(chunks), label, canonical=True)


def _journal_entry(previous: str, kind: str, digest: str, generation: int) -> dict[str, object]:
    body = {"digest": digest, "generation": generation, "kind": kind,
            "previous": previous}
    return {**body, "entry_sha256": sha256(_canonical(body)).hexdigest()}


def _validate_journal(journal: dict[str, Any]) -> None:
    if set(journal) != {"entries", "generation", "head_sha256", "schema_version"}:
        raise ValueError("controller journal schema mismatch")
    if journal["schema_version"] != "project-om.controller-journal.v1":
        raise ValueError("controller journal version mismatch")
    if type(journal["generation"]) is not int or type(journal["entries"]) is not list:
        raise ValueError("controller journal types are invalid")
    if journal["generation"] != len(journal["entries"]):
        raise ValueError("controller journal generation mismatch")
    previous = _EMPTY_HEAD
    for generation, entry in enumerate(journal["entries"], 1):
        if type(entry) is not dict or set(entry) != {
            "digest", "entry_sha256", "generation", "kind", "previous"
        }:
            raise ValueError("controller journal entry schema mismatch")
        if type(entry["generation"]) is not int or entry["generation"] != generation:
            raise ValueError("controller journal entry generation mismatch")
        if entry["previous"] != previous or entry["kind"] not in {"accepted", "revoked"}:
            raise ValueError("controller journal chain mismatch")
        body = {key: entry[key] for key in ("digest", "generation", "kind", "previous")}
        previous = sha256(_canonical(body)).hexdigest()
        if entry["entry_sha256"] != previous:
            raise ValueError("controller journal entry digest mismatch")
    if journal["head_sha256"] != previous:
        raise ValueError("controller journal head mismatch")


@dataclass(frozen=True)
class AuthenticatedObservationReceipt:
    repository: str
    repository_id: int
    pull_request: int
    head: str
    tree: str
    base: str
    observed_at: str
    content_sha256: str
    anchor_sha256: str
    operations_commit: str
    replay_generation: int
    authentication_state: str = AUTHENTICATED_STATE


class TrustedPrObservationVerifier:
    __slots__ = ("_anchor", "_state_root")

    def __init__(self, *, anchor: ControllerAnchorReceipt, state_root: Path) -> None:
        _verify_anchor(anchor)
        self._anchor = anchor
        self._state_root = Path(state_root)

    @classmethod
    def production(
        cls,
        *,
        anchor: ControllerAnchorReceipt,
        _state_root: Path = PRODUCTION_STATE_ROOT,
    ) -> "TrustedPrObservationVerifier":
        return cls(anchor=anchor, state_root=_state_root)

    def verify(self, observation_bytes: bytes, *, local: dict[str, object],
               now: datetime) -> AuthenticatedObservationReceipt:
        _verify_anchor(self._anchor)
        observation = _json(observation_bytes, "native connector observation", canonical=True)
        _validate_payload(observation, fresh=True, now=now)
        if type(local) is not dict or set(local) != _LOCAL_KEYS:
            raise ValueError("local comparison schema mismatch")
        if local["authentication_state"] != LOCAL_STATE:
            raise ValueError("local evidence must remain pending controller authentication")
        if local["repository"] != REPOSITORY or local["parent"] != HEAD_REVISION:
            raise ValueError("local candidate is not a direct child of anchored PR #25")
        if not isinstance(local["revision"], str) or not _SHA40.fullmatch(local["revision"]):
            raise ValueError("local candidate revision is invalid")
        if not isinstance(local["tree"], str) or not _SHA40.fullmatch(local["tree"]):
            raise ValueError("local candidate tree is invalid")
        trusted = local["trusted_paths"]
        if type(trusted) is not dict or not trusted:
            raise ValueError("local candidate path/blob/mode bindings are missing")
        for path, binding in trusted.items():
            if (not isinstance(path, str) or path.startswith(("/", ".")) or
                    ".." in Path(path).parts or type(binding) is not dict or
                    set(binding) != {"blob", "mode"} or binding["mode"] != "100644" or
                    not isinstance(binding["blob"], str) or not _SHA40.fullmatch(binding["blob"])):
                raise ValueError("local candidate path/blob/mode binding is invalid")

        digest = sha256(observation_bytes).hexdigest()
        _secure_directory(self._state_root)
        if _read_exact(self._state_root / "anchor.json", "state anchor") != _STATE_ANCHOR:
            raise ValueError("controller state anchor is missing, rolled back, or substituted")
        lock_fd = os.open(self._state_root / "journal.lock", os.O_RDWR | os.O_NOFOLLOW)
        try:
            fcntl.flock(lock_fd, fcntl.LOCK_EX)
            journal = _read_exact(self._state_root / "journal.json", "controller journal")
            _validate_journal(journal)
            seal = _read_exact(self._state_root / "seal.json", "controller journal seal")
            if seal != {"generation": journal["generation"],
                        "head_sha256": journal["head_sha256"]}:
                raise ValueError("controller journal seal detects deletion or rollback")
            prior = {entry["digest"]: entry["kind"] for entry in journal["entries"]}
            if digest in prior:
                raise ValueError(f"connector observation already {prior[digest]}")
            revoked_path = self._state_root / "revoked" / digest
            kind = "revoked" if revoked_path.exists() else "accepted"
            generation = journal["generation"] + 1
            entry = _journal_entry(journal["head_sha256"], kind, digest, generation)
            updated = {"entries": journal["entries"] + [entry],
                       "generation": generation,
                       "head_sha256": entry["entry_sha256"],
                       "schema_version": "project-om.controller-journal.v1"}
            journal_tmp = self._state_root / f"journal.json.tmp-{os.getpid()}"
            seal_tmp = self._state_root / f"seal.json.tmp-{os.getpid()}"
            for path, payload in ((journal_tmp, updated),
                                  (seal_tmp, {"generation": generation,
                                              "head_sha256": entry["entry_sha256"]})):
                fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
                try:
                    os.write(fd, _canonical(payload))
                    os.fsync(fd)
                finally:
                    os.close(fd)
            os.replace(journal_tmp, self._state_root / "journal.json")
            os.replace(seal_tmp, self._state_root / "seal.json")
            if kind == "revoked":
                raise ValueError("connector observation has been revoked")
        finally:
            fcntl.flock(lock_fd, fcntl.LOCK_UN)
            os.close(lock_fd)
        return AuthenticatedObservationReceipt(
            REPOSITORY, REPOSITORY_ID, PULL_REQUEST, HEAD_REVISION, TREE_REVISION,
            BASE_REVISION, observation["accessed_at"], digest, ANCHOR_SHA256,
            OPERATIONS_COMMIT, generation,
        )


def controller_state_bootstrap_payloads() -> tuple[bytes, bytes, bytes]:
    """Return deterministic deployment provisioning bytes; never writes state."""
    journal = {"entries": [], "generation": 0, "head_sha256": _EMPTY_HEAD,
               "schema_version": "project-om.controller-journal.v1"}
    return (_canonical(_STATE_ANCHOR), _canonical(journal),
            _canonical({"generation": 0, "head_sha256": _EMPTY_HEAD}))
