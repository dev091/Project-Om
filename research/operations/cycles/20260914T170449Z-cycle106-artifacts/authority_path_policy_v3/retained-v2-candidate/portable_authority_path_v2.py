#!/usr/bin/env python3
"""Portable repository-authority path policy v2.

The caller cannot select the active policy.  ``load_repository_selection`` reads
one fixed repository artifact, checks its exact schema and binds it to the
reviewed Cycle 104 decision/policy identities.  The eventual candidate manifest
binds the selection artifact and the implementation-source commit.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
POLICY_PATH = ROOT / "portable-authority-path-policy.v2.json"
SELECTION_PATH = ROOT / "policy-selection.v2.json"

POLICY_ID = "project-om.portable-authority-path.v2"
POLICY_SCHEMA = "project-om.portable-authority-path-policy.v2"
POLICY_EPOCH = 2
POLICY_BLOB = "8a6d6a84bd77aae63ff899a7e862df23e8f1714d"
POLICY_SHA256 = "807ab6cff622d124853f320a5931472fb37d5b9896ab8fd949c811e84efca557"
DECISION_COMMIT = "cfba07523f4f2efd919858eb71001da12ead9a66"
DECISION_BLOB = POLICY_BLOB
MINIMUM_EPOCH = 2
LOWER_HEX = frozenset("0123456789abcdef")

WINDOWS_DEVICE_BASENAMES = frozenset(
    {"CON", "PRN", "AUX", "NUL"}
    | {f"COM{n}" for n in range(1, 10)}
    | {f"LPT{n}" for n in range(1, 10)}
)
BIDI_CONTROLS = frozenset({
    0x061C, 0x200E, 0x200F,
    *range(0x202A, 0x202F),
    *range(0x2066, 0x206A),
})
SEPARATOR_CONFUSABLES = frozenset({0x2044, 0x2215, 0x29F5, 0x29F8, 0xFF0F, 0xFF3C})
WINDOWS_RESERVED_CHARS = frozenset('<>:"|?*')


class PolicyError(Exception):
    """Stable typed fail-closed error."""

    def __init__(self, code: str, detail: str) -> None:
        self.code = code
        super().__init__(f"{code}: {detail}")


def _exact_dict(value: Any, expected: set[str], label: str) -> dict[str, Any]:
    if type(value) is not dict:
        raise PolicyError("AUTH_PATH_TYPE", f"{label} must be an object")
    if any(type(key) is not str for key in value):
        raise PolicyError("AUTH_PATH_TYPE", f"{label} keys must be strings")
    actual = set(value)
    if actual != expected:
        raise PolicyError("AUTH_POLICY_SELECTION", f"{label} schema mismatch")
    return value


def _strict_json(path: Path) -> dict[str, Any]:
    data = path.read_bytes()

    def unique(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        out: dict[str, Any] = {}
        for key, value in pairs:
            if key in out:
                raise PolicyError("AUTH_POLICY_SELECTION", "duplicate JSON member")
            out[key] = value
        return out

    def reject_constant(token: str) -> None:
        raise PolicyError("AUTH_POLICY_SELECTION", f"non-finite JSON token {token}")

    try:
        value = json.loads(data.decode("utf-8"), object_pairs_hook=unique, parse_constant=reject_constant)
    except PolicyError:
        raise
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise PolicyError("AUTH_POLICY_SELECTION", "invalid UTF-8 JSON") from exc
    return _exact_dict(value, set(value) if type(value) is dict else set(), path.name)


def _hex(value: Any, length: int, label: str) -> str:
    if type(value) is not str or len(value) != length or any(ch not in LOWER_HEX for ch in value):
        raise PolicyError("AUTH_POLICY_SELECTION", f"{label} is not immutable lowercase hex")
    return value


def load_reviewed_policy() -> dict[str, Any]:
    data = POLICY_PATH.read_bytes()
    if hashlib.sha256(data).hexdigest() != POLICY_SHA256:
        raise PolicyError("AUTH_POLICY_SELECTION", "reviewed policy bytes drifted")
    policy = _strict_json(POLICY_PATH)
    if policy.get("schema_version") != POLICY_SCHEMA or policy.get("policy_id") != POLICY_ID:
        raise PolicyError("AUTH_POLICY_SELECTION", "reviewed policy identity mismatch")
    if type(policy.get("epoch")) is not int or policy["epoch"] != POLICY_EPOCH:
        raise PolicyError("AUTH_POLICY_SELECTION", "reviewed policy epoch mismatch")
    return policy


SELECTION_KEYS = {
    "schema_version", "candidate_commit", "declared_policy_id",
    "declared_policy_epoch", "policy_blob", "decision_commit",
    "decision_blob", "minimum_epoch", "authority_source",
}


def resolve_selection(selection: Any, trusted_baseline: dict[str, Any]) -> dict[str, Any]:
    selection = _exact_dict(selection, SELECTION_KEYS, "selection")
    baseline = _exact_dict(trusted_baseline, SELECTION_KEYS, "trusted selection")
    # Exact repository-backed identity prevents caller-selected alternatives,
    # ambiguity and mutable/downgrade fallbacks.
    if selection != baseline:
        raise PolicyError("AUTH_POLICY_SELECTION", "selection is not the pinned repository decision")
    if selection["schema_version"] != "project-om.portable-authority-path-selection.v2":
        raise PolicyError("AUTH_POLICY_SELECTION", "unknown selection schema")
    _hex(selection["candidate_commit"], 40, "candidate_commit")
    if selection["declared_policy_id"] != POLICY_ID:
        raise PolicyError("AUTH_POLICY_SELECTION", "unknown policy id")
    if type(selection["declared_policy_epoch"]) is not int:
        raise PolicyError("AUTH_POLICY_SELECTION", "epoch must be an integer")
    if type(selection["minimum_epoch"]) is not int:
        raise PolicyError("AUTH_POLICY_SELECTION", "minimum epoch must be an integer")
    if selection["minimum_epoch"] != MINIMUM_EPOCH or selection["declared_policy_epoch"] != POLICY_EPOCH:
        raise PolicyError("AUTH_POLICY_SELECTION", "downgraded or unknown policy epoch")
    if selection["policy_blob"] != POLICY_BLOB:
        raise PolicyError("AUTH_POLICY_SELECTION", "unpinned policy blob")
    if selection["decision_commit"] != DECISION_COMMIT or selection["decision_blob"] != DECISION_BLOB:
        raise PolicyError("AUTH_POLICY_SELECTION", "broken reviewed-decision chain")
    if selection["authority_source"] != "FIXED_REPOSITORY_ARTIFACT_ONLY":
        raise PolicyError("AUTH_POLICY_SELECTION", "caller-selected authority source")
    load_reviewed_policy()
    return selection


def load_repository_selection() -> dict[str, Any]:
    baseline = _strict_json(SELECTION_PATH)
    return resolve_selection(baseline, baseline)


def validate_authority_path(value: Any, *, enforce_review_pending_length_bounds: bool = False) -> str:
    if type(value) is not str:
        raise PolicyError("AUTH_PATH_TYPE", "path must be a JSON string")
    if not value or value.startswith("/") or value.endswith("/") or "\\" in value:
        raise PolicyError("AUTH_PATH_NOT_RELATIVE", "path must be non-empty and repository-relative")
    try:
        encoded = value.encode("utf-8", "strict")
    except UnicodeEncodeError as exc:
        raise PolicyError("AUTH_PATH_INVALID_SCALAR", "path contains a non-scalar code point") from exc
    parts = value.split("/")
    if any(part in ("", ".", "..") for part in parts):
        raise PolicyError("AUTH_PATH_COMPONENT", "empty, dot or dot-dot component")
    for part in parts:
        part_bytes = part.encode("utf-8", "strict")
        if enforce_review_pending_length_bounds and len(part_bytes) > 128:
            raise PolicyError("AUTH_PATH_LENGTH", "component exceeds activated byte bound")
        if part.endswith((".", " ")):
            raise PolicyError("AUTH_PATH_TRAILING_DOT_SPACE", "component has trailing dot or space")
        if ":" in part:
            raise PolicyError("AUTH_PATH_COLON_RESERVED", "colon is reserved in every component")
        if any(ch in WINDOWS_RESERVED_CHARS for ch in part):
            raise PolicyError("AUTH_PATH_WINDOWS_RESERVED_CHAR", "Windows-reserved character")
        if part.split(".", 1)[0].upper() in WINDOWS_DEVICE_BASENAMES:
            raise PolicyError("AUTH_PATH_WINDOWS_DEVICE", "Windows device basename")
        for ch in part:
            point = ord(ch)
            if point < 0x20 or point == 0x7F or 0x80 <= point <= 0x9F or point in (0x2028, 0x2029):
                raise PolicyError("AUTH_PATH_CONTROL", "control character")
            if point in BIDI_CONTROLS:
                raise PolicyError("AUTH_PATH_BIDI_CONTROL", "pinned Bidi_Control character")
            if point in SEPARATOR_CONFUSABLES:
                raise PolicyError("AUTH_PATH_SEPARATOR_CONFUSABLE", "separator-confusable character")
    if enforce_review_pending_length_bounds and len(encoded) > 240:
        raise PolicyError("AUTH_PATH_LENGTH", "path exceeds activated byte bound")
    return value
