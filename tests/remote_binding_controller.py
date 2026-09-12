"""Test-only model of the trusted controller's remote/local aggregation boundary.

The production loader does not import this module. ``remote`` must be the fresh
result of the controller's authenticated GitHub connector call in the same task;
persisted JSON and caller-provided dictionaries are audit inputs, not authority.
"""

from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha256
import json


REMOTE_KEYS = {
    "authentication_state", "draft", "expires_at", "issuer", "merged",
    "observation_id", "observed_at", "parent", "pull_request", "repository",
    "repository_id", "revision", "state", "tree", "trusted_paths",
}
LOCAL_KEYS = {
    "authentication_state", "parent", "repository", "revision", "tree",
    "trusted_paths",
}


def _canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode() + b"\n"


def _time(value: object) -> datetime:
    if not isinstance(value, str) or not value.endswith("Z"):
        raise ValueError("remote observation time must be canonical UTC")
    try:
        parsed = datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError as exc:
        raise ValueError("remote observation time is invalid") from exc
    if parsed.tzinfo != timezone.utc:
        raise ValueError("remote observation time must be UTC")
    return parsed


def aggregate_authenticated_remote(
    local: dict[str, object],
    remote: dict[str, object],
    *,
    now: datetime,
    seen_observation_digests: set[str],
) -> dict[str, str]:
    """Fail-closed comparison for a controller-authenticated remote observation."""

    if set(local) != LOCAL_KEYS or set(remote) != REMOTE_KEYS:
        raise ValueError("remote/local comparison schema mismatch")
    if local["authentication_state"] != "LOCAL_CONSISTENCY_PENDING_REMOTE_AUTH":
        raise ValueError("local loader state is not pending remote authentication")
    if remote["authentication_state"] != "REMOTE_AUTHENTICATED":
        raise ValueError("controller did not authenticate the remote observation")
    if remote["issuer"] != "github-app-connector":
        raise ValueError("remote observation issuer mismatch")
    if remote["repository"] != "dev091/Project-Om":
        raise ValueError("remote repository identity mismatch")
    if not isinstance(remote["repository_id"], int) or isinstance(remote["repository_id"], bool):
        raise ValueError("remote repository ID is invalid")
    if not isinstance(remote["pull_request"], int) or isinstance(remote["pull_request"], bool):
        raise ValueError("remote pull request identity is invalid")
    if remote["state"] != "open" or remote["draft"] is not True or remote["merged"] is not False:
        raise ValueError("remote candidate must remain open, draft, and unmerged")
    observed = _time(remote["observed_at"])
    expires = _time(remote["expires_at"])
    if now.tzinfo != timezone.utc or observed > now or expires <= now:
        raise ValueError("remote observation is stale, future-dated, or expired")
    if (now - observed).total_seconds() > 300 or (expires - observed).total_seconds() > 300:
        raise ValueError("remote observation freshness window is invalid")
    digest = sha256(_canonical(remote)).hexdigest()
    if digest in seen_observation_digests:
        raise ValueError("remote observation replay detected")
    for remote_key, local_key in (
        ("repository", "repository"),
        ("revision", "revision"),
        ("tree", "tree"),
        ("parent", "parent"),
        ("trusted_paths", "trusted_paths"),
    ):
        if remote[remote_key] != local[local_key]:
            raise ValueError(f"remote/local {remote_key} mismatch")
    seen_observation_digests.add(digest)
    return {
        "aggregation_state": "REMOTE_AND_LOCAL_MATCH",
        "observation_digest": digest,
        "pull_request": str(remote["pull_request"]),
    }
