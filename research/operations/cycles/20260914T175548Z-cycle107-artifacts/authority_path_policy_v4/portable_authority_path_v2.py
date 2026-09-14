#!/usr/bin/env python3
"""Portable repository-authority path policy v2, Cycle 107 activation.

The caller cannot select the active policy.  ``load_repository_selection`` reads
one fixed repository artifact and authenticates its exact byte, Git-blob and
repository identities using a pin committed only after the source and selection
commits exist.  That source -> selection -> activation ordering avoids a
self-referential commit claim.
"""
from __future__ import annotations

import hashlib
import json
import os
import stat
from pathlib import Path
from typing import Any

import repository_selection_pin_v4 as activation

ROOT = Path(__file__).resolve().parent
POLICY_PATH = ROOT / "portable-authority-path-policy.v2.json"
SELECTION_PATH = ROOT / "repository-policy-selection.v4.json"

POLICY_ID = "project-om.portable-authority-path.v2"
POLICY_SCHEMA = "project-om.portable-authority-path-policy.v2"
POLICY_EPOCH = 2
POLICY_BLOB = "8a6d6a84bd77aae63ff899a7e862df23e8f1714d"
POLICY_SHA256 = "807ab6cff622d124853f320a5931472fb37d5b9896ab8fd949c811e84efca557"
DECISION_COMMIT = "cfba07523f4f2efd919858eb71001da12ead9a66"
DECISION_BLOB = POLICY_BLOB
MINIMUM_EPOCH = 2
LOWER_HEX = frozenset("0123456789abcdef")
JSON_MAX_BYTES = 65_536
JSON_MAX_DEPTH = 64
JSON_MAX_NODES = 4_096
JSON_MAX_CONTAINER_WIDTH = 1_024
JSON_MAX_NUMBER_DIGITS = 256

WINDOWS_DEVICE_BASENAMES = frozenset(
    {"CON", "PRN", "AUX", "NUL"}
    | {f"COM{n}" for n in range(1, 10)}
    | {f"LPT{n}" for n in range(1, 10)}
)
WINDOWS_SUPERSCRIPT_DIGITS = str.maketrans({"¹": "1", "²": "2", "³": "3"})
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


def _read_fixed_regular(
    path: Path, *, max_bytes: int, expected_bytes: int | None = None,
    expected_sha256: str | None = None,
) -> bytes:
    """Read one fixed regular file without following a final-component alias."""
    try:
        absolute_parent = Path(os.path.abspath(os.fspath(path.parent)))
        parent_fd = os.open("/", os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC)
        try:
            for component in absolute_parent.parts[1:]:
                next_fd = os.open(
                    component, os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC | os.O_NOFOLLOW,
                    dir_fd=parent_fd,
                )
                os.close(parent_fd)
                parent_fd = next_fd
        except Exception:
            os.close(parent_fd)
            raise
        try:
            fd = os.open(
                path.name, os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW,
                dir_fd=parent_fd,
            )
        finally:
            os.close(parent_fd)
        try:
            before = os.fstat(fd)
            if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1:
                raise PolicyError("AUTH_POLICY_SELECTION", "fixed artifact must be a single-link regular file")
            chunks: list[bytes] = []
            remaining = max_bytes + 1
            while remaining:
                chunk = os.read(fd, min(65_536, remaining))
                if not chunk:
                    break
                chunks.append(chunk)
                remaining -= len(chunk)
            data = b"".join(chunks)
            after = os.fstat(fd)
        finally:
            os.close(fd)
    except PolicyError:
        raise
    except (OSError, ValueError) as exc:
        raise PolicyError("AUTH_POLICY_SELECTION", "fixed artifact unavailable or aliased") from exc
    identity_before = (before.st_dev, before.st_ino, before.st_mode, before.st_nlink, before.st_size)
    identity_after = (after.st_dev, after.st_ino, after.st_mode, after.st_nlink, after.st_size)
    if identity_before != identity_after:
        raise PolicyError("AUTH_POLICY_SELECTION", "fixed artifact identity changed during read")
    if len(data) > max_bytes:
        raise PolicyError("AUTH_POLICY_SELECTION", "fixed artifact exceeds byte limit")
    if expected_bytes is not None and len(data) != expected_bytes:
        raise PolicyError("AUTH_POLICY_SELECTION", "fixed artifact byte count drifted")
    if expected_sha256 is not None and hashlib.sha256(data).hexdigest() != expected_sha256:
        raise PolicyError("AUTH_POLICY_SELECTION", "fixed artifact SHA-256 drifted")
    return data


def _strict_json_bytes(data: bytes, label: str) -> dict[str, Any]:

    def unique(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        out: dict[str, Any] = {}
        for key, value in pairs:
            if key in out:
                raise PolicyError("AUTH_POLICY_SELECTION", "duplicate JSON member")
            out[key] = value
        return out

    def reject_constant(token: str) -> None:
        raise PolicyError("AUTH_POLICY_SELECTION", f"non-finite JSON token {token}")

    def bounded_integer(token: str) -> int:
        if len(token.lstrip("-")) > JSON_MAX_NUMBER_DIGITS:
            raise PolicyError("AUTH_POLICY_SELECTION", "JSON integer exceeds digit limit")
        try:
            return int(token)
        except ValueError as exc:
            raise PolicyError("AUTH_POLICY_SELECTION", "invalid JSON integer") from exc

    depth = 0
    nodes = 1
    width: list[int] = []
    in_string = False
    escaped = False
    for byte in data:
        if in_string:
            if escaped:
                escaped = False
            elif byte == 0x5C:
                escaped = True
            elif byte == 0x22:
                in_string = False
            continue
        if byte == 0x22:
            in_string = True
        elif byte in (0x7B, 0x5B):
            depth += 1
            nodes += 1
            width.append(1)
            if depth > JSON_MAX_DEPTH:
                raise PolicyError("AUTH_POLICY_SELECTION", "JSON depth exceeds limit")
        elif byte in (0x7D, 0x5D):
            depth -= 1
            if width:
                width.pop()
        elif byte == 0x2C:
            nodes += 1
            if width:
                width[-1] += 1
                if width[-1] > JSON_MAX_CONTAINER_WIDTH:
                    raise PolicyError("AUTH_POLICY_SELECTION", "JSON container width exceeds limit")
        elif byte == 0x3A:
            nodes += 1
        if nodes > JSON_MAX_NODES:
            raise PolicyError("AUTH_POLICY_SELECTION", "JSON node count exceeds limit")

    try:
        value = json.loads(
            data.decode("utf-8"), object_pairs_hook=unique,
            parse_constant=reject_constant, parse_int=bounded_integer,
        )
    except PolicyError:
        raise
    except (UnicodeError, json.JSONDecodeError, RecursionError, MemoryError, ValueError) as exc:
        raise PolicyError("AUTH_POLICY_SELECTION", "invalid UTF-8 JSON") from exc
    return _exact_dict(value, set(value) if type(value) is dict else set(), label)


def _strict_json(path: Path) -> dict[str, Any]:
    data = _read_fixed_regular(path, max_bytes=JSON_MAX_BYTES)
    return _strict_json_bytes(data, path.name)


def _hex(value: Any, length: int, label: str) -> str:
    if type(value) is not str or len(value) != length or any(ch not in LOWER_HEX for ch in value):
        raise PolicyError("AUTH_POLICY_SELECTION", f"{label} is not immutable lowercase hex")
    return value


def load_reviewed_policy() -> dict[str, Any]:
    data = _read_fixed_regular(
        POLICY_PATH, max_bytes=JSON_MAX_BYTES, expected_sha256=POLICY_SHA256,
    )
    policy = _strict_json_bytes(data, POLICY_PATH.name)
    if policy.get("schema_version") != POLICY_SCHEMA or policy.get("policy_id") != POLICY_ID:
        raise PolicyError("AUTH_POLICY_SELECTION", "reviewed policy identity mismatch")
    if type(policy.get("epoch")) is not int or policy["epoch"] != POLICY_EPOCH:
        raise PolicyError("AUTH_POLICY_SELECTION", "reviewed policy epoch mismatch")
    return policy


SELECTION_KEYS = {
    "schema_version", "repository_full_name", "source_commit", "declared_policy_id",
    "declared_policy_epoch", "policy_blob", "decision_commit",
    "decision_blob", "minimum_epoch", "source_objects", "authority_source",
}


def resolve_selection(selection: Any, trusted_baseline: dict[str, Any]) -> dict[str, Any]:
    selection = _exact_dict(selection, SELECTION_KEYS, "selection")
    baseline = _exact_dict(trusted_baseline, SELECTION_KEYS, "trusted selection")
    # Exact repository-backed identity prevents caller-selected alternatives,
    # ambiguity and mutable/downgrade fallbacks.
    if selection != baseline:
        raise PolicyError("AUTH_POLICY_SELECTION", "selection is not the pinned repository decision")
    if selection["schema_version"] != "project-om.repository-authority-path-selection.v4":
        raise PolicyError("AUTH_POLICY_SELECTION", "unknown selection schema")
    if selection["repository_full_name"] != "dev091/Project-Om":
        raise PolicyError("AUTH_POLICY_SELECTION", "repository identity mismatch")
    _hex(selection["source_commit"], 40, "source_commit")
    if selection["source_commit"] != activation.SOURCE_COMMIT:
        raise PolicyError("AUTH_POLICY_SELECTION", "source commit is not the pinned immutable revision")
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
    objects = selection["source_objects"]
    if type(objects) is not list or not objects:
        raise PolicyError("AUTH_POLICY_SELECTION", "source object bindings are absent")
    expected_object_keys = {"path", "git_blob", "bytes", "sha256"}
    seen: set[str] = set()
    for position, row in enumerate(objects):
        row = _exact_dict(row, expected_object_keys, f"source_objects[{position}]")
        path = validate_authority_path(row["path"])
        if path in seen:
            raise PolicyError("AUTH_POLICY_SELECTION", "duplicate source object path")
        seen.add(path)
        _hex(row["git_blob"], 40, "source object git_blob")
        _hex(row["sha256"], 64, "source object sha256")
        if type(row["bytes"]) is not int or row["bytes"] < 1:
            raise PolicyError("AUTH_POLICY_SELECTION", "invalid source object byte count")
    load_reviewed_policy()
    return selection


def load_repository_selection() -> dict[str, Any]:
    data = _read_fixed_regular(
        SELECTION_PATH, max_bytes=JSON_MAX_BYTES,
        expected_bytes=activation.SELECTION_BYTES,
        expected_sha256=activation.SELECTION_SHA256,
    )
    observed_blob = hashlib.sha1(
        b"blob " + str(len(data)).encode("ascii") + b"\0" + data
    ).hexdigest()
    if observed_blob != activation.SELECTION_BLOB:
        raise PolicyError("AUTH_POLICY_SELECTION", "selection Git blob identity drifted")
    _hex(activation.SELECTION_COMMIT, 40, "selection activation commit")
    _hex(activation.SELECTION_BLOB, 40, "selection activation blob")
    baseline = _strict_json_bytes(data, SELECTION_PATH.name)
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
        device_stem = part.split(".", 1)[0].upper().translate(WINDOWS_SUPERSCRIPT_DIGITS)
        if device_stem in WINDOWS_DEVICE_BASENAMES:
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
