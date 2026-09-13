"""Authenticate one exact GitHub PR observation at the controller boundary.

Local repository inspection can establish consistency, but cannot authenticate a
remote GitHub identity.  This module therefore accepts only a canonical, sealed
observation accompanied by an Ed25519 connector attestation.  The public key and
the stable repository/PR identity are controller policy, not caller input.

Replay and revocation records are filesystem-backed so constructing a new Python
set or restarting the process does not make an observation fresh again.  The
state directory is part of the trusted controller deployment boundary; callers
must not have permission to replace or erase it.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha256
import base64
import binascii
import json
import os
from pathlib import Path
import re
from typing import Any

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey


OBSERVATION_SCHEMA = "project-om.trusted-pr-observation.v1"
ATTESTATION_SCHEMA = "project-om.connector-attestation.v1"
AUTHENTICATED_STATE = "REMOTE_AUTHENTICATED"
LOCAL_STATE = "LOCAL_CONSISTENCY_PENDING_REMOTE_AUTH"
REPOSITORY = "dev091/Project-Om"
REPOSITORY_ID = 1362058380
PULL_REQUEST = 25
BASE_REVISION = "8f2c330c8562014c105982ab501bd9bac5f38e20"
CONTROLLER = "ChatGPT lead assistant via authenticated GitHub connector"
CYCLE_ID = "20260912T235544Z"
KEY_ID = "project-om-cycle64-controller-ed25519-1"
PINNED_CONTROLLER_PUBLIC_KEY_B64 = "MZfZ5AUsTehplqhAA31rjQ7yn65K/C41c6QNbTMIlu0="
MAX_AGE_SECONDS = 300
CHANGED_PATHS = (
    "requirements.txt",
    "src/brahma/evidence_adapter.py",
    "src/brahma/evidence_package_manifest.v2.json",
    "src/council/trusted_pr_observation.py",
    "tests/remote_binding_controller.py",
    "tests/test_brahma_remote_binding_controller.py",
    "tests/test_brahma_safe_water_contract.py",
)

_SHA40 = re.compile(r"[0-9a-f]{40}")
_SHA256 = re.compile(r"[0-9a-f]{64}")
_TOP_KEYS = {
    "controller", "cycle_id", "evidence_boundary", "freshness_policy",
    "limitations", "observed_at", "revocation_policy", "schema_version",
    "source_urls", "status", "tuple", "tuple_sha256",
}
_TUPLE_KEYS = {
    "base", "changed_files", "changed_paths", "commits", "draft", "head",
    "merged", "parents", "pull_request", "repository", "repository_id",
    "state", "tree", "trusted_paths",
}
_ATTESTATION_KEYS = {
    "content_sha256", "key_id", "schema_version", "signature_base64",
}
_LOCAL_KEYS = {
    "authentication_state", "parent", "repository", "revision", "tree",
    "trusted_paths",
}


def _canonical(value: object) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8") + b"\n"


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _strict_json(raw: bytes, label: str) -> dict[str, Any]:
    if not isinstance(raw, bytes) or not raw or len(raw) > 256 * 1024:
        raise ValueError(f"{label} bytes are missing or exceed the bound")
    try:
        value = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"{label} is not strict UTF-8 JSON") from exc
    if not isinstance(value, dict):
        raise ValueError(f"{label} must be a JSON object")
    if raw != _canonical(value):
        raise ValueError(f"{label} must use canonical JSON encoding")
    return value


def _utc_time(value: object) -> datetime:
    if not isinstance(value, str) or not re.fullmatch(
        r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?Z", value
    ):
        raise ValueError("observed_at must be canonical UTC")
    parsed = datetime.fromisoformat(value[:-1] + "+00:00")
    if parsed.tzinfo != timezone.utc:
        raise ValueError("observed_at must be UTC")
    return parsed


def _exact_keys(value: dict[str, Any], keys: set[str], label: str) -> None:
    if set(value) != keys:
        raise ValueError(f"{label} schema mismatch")


def _valid_binding_map(value: object) -> bool:
    if not isinstance(value, dict) or not value:
        return False
    for path, binding in value.items():
        if (
            not isinstance(path, str)
            or path.startswith(("/", "."))
            or ".." in Path(path).parts
            or not isinstance(binding, dict)
            or set(binding) != {"blob", "mode"}
            or binding.get("mode") not in {"100644", "100755"}
            or not isinstance(binding.get("blob"), str)
            or not _SHA40.fullmatch(binding["blob"])
        ):
            return False
    return True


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
    tuple_sha256: str
    replay_record: str
    authentication_state: str = AUTHENTICATED_STATE


class TrustedPrObservationVerifier:
    """Production verifier with pinned authority and durable replay state."""

    def __init__(self, *, state_root: Path, public_key: bytes) -> None:
        # Constructor arguments are supplied by the controller composition root,
        # never from an observation. Production callers should use ``production``.
        if len(public_key) != 32:
            raise ValueError("controller Ed25519 public key must be 32 bytes")
        self._public_key = Ed25519PublicKey.from_public_bytes(public_key)
        self._state_root = Path(state_root)

    @classmethod
    def production(cls) -> "TrustedPrObservationVerifier":
        public_key = base64.b64decode(PINNED_CONTROLLER_PUBLIC_KEY_B64, validate=True)
        state = Path(os.environ.get(
            "PROJECT_OM_CONTROLLER_STATE_ROOT",
            "/var/lib/project-om/controller-observations",
        ))
        return cls(state_root=state, public_key=public_key)

    def _replay_path(self, digest: str) -> Path:
        return self._state_root / "accepted" / digest

    def _revocation_path(self, digest: str) -> Path:
        return self._state_root / "revoked" / digest

    def verify(
        self,
        observation_bytes: bytes,
        attestation_bytes: bytes,
        *,
        local: dict[str, object],
        now: datetime,
    ) -> AuthenticatedObservationReceipt:
        """Verify and durably consume exactly one connector observation."""

        observation = _strict_json(observation_bytes, "observation")
        attestation = _strict_json(attestation_bytes, "attestation")
        _exact_keys(observation, _TOP_KEYS, "observation")
        _exact_keys(attestation, _ATTESTATION_KEYS, "attestation")
        if observation["schema_version"] != OBSERVATION_SCHEMA:
            raise ValueError("observation schema version mismatch")
        if attestation["schema_version"] != ATTESTATION_SCHEMA:
            raise ValueError("attestation schema version mismatch")
        if attestation["key_id"] != KEY_ID:
            raise ValueError("controller attestation key ID mismatch")

        content_digest = sha256(observation_bytes).hexdigest()
        if attestation["content_sha256"] != content_digest:
            raise ValueError("attestation content digest mismatch")
        try:
            signature = base64.b64decode(
                attestation["signature_base64"], validate=True
            )
        except (TypeError, binascii.Error) as exc:
            raise ValueError("controller signature encoding is invalid") from exc
        try:
            self._public_key.verify(signature, observation_bytes)
        except InvalidSignature as exc:
            raise ValueError("connector observation attestation is invalid") from exc

        if set(local) != _LOCAL_KEYS or local.get("authentication_state") != LOCAL_STATE:
            raise ValueError("local loader must remain pending remote authentication")
        if (
            observation["cycle_id"] != CYCLE_ID
            or observation["controller"] != CONTROLLER
            or observation["status"] != AUTHENTICATED_STATE
        ):
            raise ValueError("observation controller identity mismatch")
        if not isinstance(observation["source_urls"], list) or not observation["source_urls"]:
            raise ValueError("observation source URLs are missing")
        if not isinstance(observation["limitations"], list) or not observation["limitations"]:
            raise ValueError("observation limitations are missing")
        if not all(isinstance(item, str) and item for item in observation["limitations"]):
            raise ValueError("observation limitations are invalid")
        if observation["revocation_policy"] != "REVOKED_ON_DRIFT_OR_CONNECTOR_MISMATCH":
            raise ValueError("observation revocation policy mismatch")
        if observation["freshness_policy"] != "MAX_AGE_300_SECONDS_NO_FUTURE_TIMESTAMP":
            raise ValueError("observation freshness policy mismatch")

        observed = _utc_time(observation["observed_at"])
        if now.tzinfo != timezone.utc:
            raise ValueError("controller time must be timezone-aware UTC")
        age = (now - observed).total_seconds()
        if age < 0 or age > MAX_AGE_SECONDS:
            raise ValueError("observation is future-dated or stale")

        remote = observation["tuple"]
        if not isinstance(remote, dict):
            raise ValueError("observation tuple must be an object")
        _exact_keys(remote, _TUPLE_KEYS, "observation tuple")
        tuple_digest = sha256(_canonical(remote)).hexdigest()
        if observation["tuple_sha256"] != tuple_digest:
            raise ValueError("observation tuple digest mismatch")
        if (
            remote["repository"] != REPOSITORY
            or remote["repository_id"] != REPOSITORY_ID
            or isinstance(remote["repository_id"], bool)
            or remote["pull_request"] != PULL_REQUEST
            or isinstance(remote["pull_request"], bool)
            or remote["base"] != BASE_REVISION
            or remote["parents"] != [BASE_REVISION]
            or remote["commits"] != 1
            or isinstance(remote["commits"], bool)
            or remote["changed_files"] != len(CHANGED_PATHS)
            or isinstance(remote["changed_files"], bool)
            or remote["changed_paths"] != list(CHANGED_PATHS)
        ):
            raise ValueError("observation immutable repository/PR identity mismatch")
        if remote["state"] != "open" or remote["draft"] is not True or remote["merged"] is not False:
            raise ValueError("candidate must remain open, draft, and unmerged")
        if not isinstance(remote["head"], str) or not _SHA40.fullmatch(remote["head"]):
            raise ValueError("observation head is invalid")
        if not isinstance(remote["tree"], str) or not _SHA40.fullmatch(remote["tree"]):
            raise ValueError("observation tree is invalid")
        if not _valid_binding_map(remote["trusted_paths"]):
            raise ValueError("observation trusted path binding is invalid")
        expected_urls = [
            f"https://api.github.com/repos/{REPOSITORY}/pulls/{PULL_REQUEST}",
            f"https://api.github.com/repos/{REPOSITORY}/commits/{remote['head']}",
            f"https://api.github.com/repos/{REPOSITORY}/pulls/{PULL_REQUEST}/files",
        ]
        if observation["source_urls"] != expected_urls:
            raise ValueError("observation connector source URLs mismatch")
        for remote_key, local_key in (
            ("repository", "repository"),
            ("head", "revision"),
            ("tree", "tree"),
            ("base", "parent"),
            ("trusted_paths", "trusted_paths"),
        ):
            if remote[remote_key] != local[local_key]:
                raise ValueError(f"remote/local {remote_key} mismatch")

        if self._revocation_path(content_digest).exists():
            raise ValueError("connector observation has been revoked")
        replay = self._replay_path(content_digest)
        replay.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        try:
            descriptor = os.open(
                replay, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600
            )
        except FileExistsError as exc:
            raise ValueError("connector observation replay detected") from exc
        record = _canonical({
            "content_sha256": content_digest,
            "observed_at": observation["observed_at"],
            "tuple_sha256": tuple_digest,
        })
        try:
            os.write(descriptor, record)
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
        return AuthenticatedObservationReceipt(
            repository=REPOSITORY,
            repository_id=REPOSITORY_ID,
            pull_request=PULL_REQUEST,
            head=remote["head"],
            tree=remote["tree"],
            base=BASE_REVISION,
            observed_at=observation["observed_at"],
            content_sha256=content_digest,
            tuple_sha256=tuple_digest,
            replay_record=str(replay),
        )
