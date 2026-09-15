from __future__ import annotations

import hashlib
import json
import pathlib
import re
import unicodedata


class EvidenceRootError(ValueError):
    """Typed failure at the v15 evidence-root boundary."""


_ENTRY_KEYS = frozenset(("bytes", "git_blob_sha1", "path", "sha256"))
_SHA256_RE = re.compile(r"[0-9a-f]{64}\Z")
_GIT_SHA1_RE = re.compile(r"[0-9a-f]{40}\Z")
_MAX_PAYLOAD_BYTES = 16 * 1024 * 1024
_MAX_ENTRIES = 4096
_MAX_PATH_BYTES = 1024
_WINDOWS_DEVICE_BASENAMES = frozenset({
    "CON", "PRN", "AUX", "NUL", "CLOCK$", "CONIN$", "CONOUT$",
    *(f"COM{number}" for number in range(1, 10)),
    *(f"LPT{number}" for number in range(1, 10)),
    "COM¹", "COM²", "COM³", "LPT¹", "LPT²", "LPT³",
})
_BIDI_CONTROLS = frozenset({
    "\u061c", "\u200e", "\u200f", "\u202a", "\u202b", "\u202c", "\u202d",
    "\u202e", "\u2066", "\u2067", "\u2068", "\u2069",
})


def _enforce_raw_repository_path(value: str) -> None:
    """Reject raw path syntax before normalization or a path-library call."""
    if (
        not value
        or value.startswith("/")
        or "\\" in value
        or "\x00" in value
        or "//" in value
        or value.endswith("/")
        or any(part in ("", ".", "..") for part in value.split("/"))
    ):
        raise EvidenceRootError("REPOSITORY_RELATIVE_PATH_REQUIRED")


def _enforce_portable_repository_path(value: str) -> None:
    """Reject cross-platform aliases and invisible controls on the exact string."""
    if ":" in value:
        raise EvidenceRootError("PATH_COLON_FORBIDDEN")
    for character in value:
        codepoint = ord(character)
        if codepoint <= 0x1F or 0x7F <= codepoint <= 0x9F:
            raise EvidenceRootError("PATH_CONTROL_CHARACTER_FORBIDDEN")
        if character in _BIDI_CONTROLS:
            raise EvidenceRootError("PATH_BIDI_CONTROL_FORBIDDEN")
        if unicodedata.category(character) == "Cf":
            raise EvidenceRootError("PATH_FORMAT_CONTROL_FORBIDDEN")
    for segment in value.split("/"):
        if segment not in (".", "..") and segment.endswith((".", " ")):
            raise EvidenceRootError("PATH_TRAILING_DOT_OR_SPACE_FORBIDDEN")
        device_basename = segment.split(".", 1)[0].upper()
        if device_basename in _WINDOWS_DEVICE_BASENAMES:
            raise EvidenceRootError("PATH_WINDOWS_DEVICE_NAME_FORBIDDEN")


def _validated_path(value: object) -> tuple[str, bytes]:
    if type(value) is not str:
        raise EvidenceRootError("PATH_STRING_REQUIRED")
    # Exact-type and raw-syntax policy run first. Invalid separators, relative
    # forms, NULs and dot segments cannot reach Unicode normalization or pathlib.
    _enforce_portable_repository_path(value)
    _enforce_raw_repository_path(value)
    try:
        encoded = value.encode("utf-8", "strict")
    except UnicodeEncodeError as exc:
        raise EvidenceRootError("PATH_UTF8_REQUIRED") from exc
    if len(encoded) > _MAX_PATH_BYTES:
        raise EvidenceRootError("PATH_LENGTH_OUT_OF_RANGE")
    if unicodedata.normalize("NFC", value) != value:
        raise EvidenceRootError("PATH_NFC_REQUIRED")
    # Kept as a defensive post-policy assertion, not as an authority canonicalizer.
    pure = pathlib.PurePosixPath(value)
    if pure.is_absolute():
        raise EvidenceRootError("REPOSITORY_RELATIVE_PATH_REQUIRED")
    return value, encoded


def _validated_entry(entry: object) -> tuple[dict[str, object], bytes]:
    if type(entry) is not dict:
        raise EvidenceRootError("ENTRY_DICT_REQUIRED")
    # Preserve v13 ordering: inspect every raw key's exact type before any
    # hashing, equality, set construction, or field lookup.
    for key in entry:
        if type(key) is not str:
            raise EvidenceRootError("ENTRY_KEY_STRING_REQUIRED")
    if len(entry) != 4 or frozenset(entry) != _ENTRY_KEYS:
        raise EvidenceRootError("ENTRY_KEYS_MISMATCH")
    path, path_bytes = _validated_path(entry["path"])
    byte_count = entry["bytes"]
    sha256 = entry["sha256"]
    git_sha1 = entry["git_blob_sha1"]
    if type(byte_count) is not int:
        raise EvidenceRootError("BYTE_COUNT_INTEGER_REQUIRED")
    if byte_count < 0 or byte_count > _MAX_PAYLOAD_BYTES:
        raise EvidenceRootError("BYTE_COUNT_OUT_OF_RANGE")
    if type(sha256) is not str or _SHA256_RE.fullmatch(sha256) is None:
        raise EvidenceRootError("SHA256_LOWER_HEX_REQUIRED")
    if type(git_sha1) is not str or _GIT_SHA1_RE.fullmatch(git_sha1) is None:
        raise EvidenceRootError("GIT_SHA1_LOWER_HEX_REQUIRED")
    return {
        "bytes": byte_count,
        "git_blob_sha1": git_sha1,
        "path": path,
        "sha256": sha256,
    }, path_bytes


def git_blob_sha1(raw: bytes) -> str:
    if type(raw) is not bytes:
        raise EvidenceRootError("PAYLOAD_BYTES_REQUIRED")
    if len(raw) > _MAX_PAYLOAD_BYTES:
        raise EvidenceRootError("PAYLOAD_BYTES_OUT_OF_RANGE")
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def entry_for(path: str, raw: bytes) -> dict[str, object]:
    validated_path, _ = _validated_path(path)
    if type(raw) is not bytes:
        raise EvidenceRootError("PAYLOAD_BYTES_REQUIRED")
    if len(raw) > _MAX_PAYLOAD_BYTES:
        raise EvidenceRootError("PAYLOAD_BYTES_OUT_OF_RANGE")
    return {
        "bytes": len(raw),
        "git_blob_sha1": git_blob_sha1(raw),
        "path": validated_path,
        "sha256": hashlib.sha256(raw).hexdigest(),
    }


def verify_entry(entry: object, raw: bytes) -> dict[str, object]:
    validated, _ = _validated_entry(entry)
    if type(raw) is not bytes:
        raise EvidenceRootError("PAYLOAD_BYTES_REQUIRED")
    if len(raw) > _MAX_PAYLOAD_BYTES:
        raise EvidenceRootError("PAYLOAD_BYTES_OUT_OF_RANGE")
    actual = entry_for(validated["path"], raw)
    if actual != validated:
        raise EvidenceRootError("PAYLOAD_IDENTITY_MISMATCH")
    return validated


def canonical_line(entry: object) -> bytes:
    validated, _ = _validated_entry(entry)
    return (
        json.dumps(validated, ensure_ascii=False, sort_keys=True,
                   separators=(",", ":"), allow_nan=False)
        + "\n"
    ).encode("utf-8", "strict")


def canonical_preimage(entries: list[dict[str, object]]) -> bytes:
    if type(entries) is not list:
        raise EvidenceRootError("ENTRIES_LIST_REQUIRED")
    if not entries or len(entries) > _MAX_ENTRIES:
        raise EvidenceRootError("ENTRY_COUNT_OUT_OF_RANGE")
    validated: list[tuple[bytes, dict[str, object]]] = []
    seen: set[bytes] = set()
    for entry in entries:
        item, path_bytes = _validated_entry(entry)
        if path_bytes in seen:
            raise EvidenceRootError("DUPLICATE_PATH")
        seen.add(path_bytes)
        validated.append((path_bytes, item))
    validated.sort(key=lambda pair: pair[0])
    return b"".join(canonical_line(item) for _, item in validated)


def root_sha256(entries: list[dict[str, object]]) -> str:
    return hashlib.sha256(canonical_preimage(entries)).hexdigest()
