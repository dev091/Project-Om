"""Strict helpers for repository-backed artifact manifest publication.

The contract deliberately distinguishes three byte-level identities:

* SHA-256 over the file bytes;
* Git's blob SHA-1 over ``b"blob <length>\\0" + data``;
* a manifest root over sorted, LF-terminated identity records.

No caller-supplied authentication flag participates in these calculations.
"""

from __future__ import annotations

from hashlib import sha1, sha256
import json
import re
from typing import Iterable, Mapping
import unicodedata


_PAYLOAD_KEYS = frozenset({"bytes", "git_blob_sha1", "mode", "path", "sha256"})
_CHANGED_KEYS = frozenset({"git_blob_sha1", "mode", "path"})
_HEX = frozenset("0123456789abcdef")
_WINDOWS_RESERVED = frozenset(
    {"CON", "PRN", "AUX", "NUL", "CLOCK$", "CONIN$", "CONOUT$"}
    | {f"COM{number}" for number in range(1, 10)}
    | {f"LPT{number}" for number in range(1, 10)}
)
_WINDOWS_SUPERSCRIPT_RESERVED = frozenset(
    {f"COM{number}" for number in "\u00b9\u00b2\u00b3"}
    | {f"LPT{number}" for number in "\u00b9\u00b2\u00b3"}
)
_CONTROL_RE = re.compile(r"[\x00-\x1f\x7f]")
_PORTABLE_FORBIDDEN = frozenset('<>:"|?*')
_DEFAULT_IGNORABLE_RANGES = (
    (0x00AD, 0x00AD), (0x034F, 0x034F), (0x061C, 0x061C),
    (0x115F, 0x1160), (0x17B4, 0x17B5), (0x180B, 0x180F),
    (0x200B, 0x200F), (0x202A, 0x202E), (0x2060, 0x206F),
    (0x3164, 0x3164), (0xFE00, 0xFE0F), (0xFEFF, 0xFEFF),
    (0xFFA0, 0xFFA0), (0xFFF0, 0xFFF8), (0x1BCA0, 0x1BCA3),
    (0x1D173, 0x1D17A), (0xE0000, 0xE0FFF),
)


def git_blob_sha1(data: bytes) -> str:
    """Return the Git SHA-1 for exact blob *data* using a raw NUL header."""

    if type(data) is not bytes:
        raise TypeError("Git blob input must be exact built-in bytes")
    header = b"blob " + str(len(data)).encode("ascii") + b"\0"
    return sha1(header + data).hexdigest()


def _object_no_duplicates(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _reject_nonfinite_json(token: str) -> object:
    """Reject Python's non-standard NaN and infinity JSON extensions."""

    raise ValueError(f"non-finite JSON constant is forbidden: {token}")


def parse_canonical_json(raw: bytes) -> dict[str, object]:
    """Parse one canonical UTF-8 JSON object terminated by exactly one LF."""

    if type(raw) is not bytes:
        raise TypeError("manifest input must be exact built-in bytes")
    if not raw.endswith(b"\n") or raw.endswith(b"\n\n"):
        raise ValueError("manifest must end with exactly one LF")
    try:
        text = raw.decode("utf-8", errors="strict")
        value = json.loads(
            text,
            object_pairs_hook=_object_no_duplicates,
            parse_constant=_reject_nonfinite_json,
        )
    except (UnicodeDecodeError, UnicodeEncodeError, json.JSONDecodeError) as exc:
        raise ValueError("manifest must be valid UTF-8 JSON") from exc
    if not isinstance(value, dict):
        raise ValueError("manifest root must be an object")
    try:
        canonical = (json.dumps(
            value,
            indent=2,
            sort_keys=True,
            ensure_ascii=False,
            allow_nan=False,
        ) + "\n").encode("utf-8", errors="strict")
    except (UnicodeEncodeError, ValueError) as exc:
        raise ValueError("manifest contains a non-canonical JSON value") from exc
    if raw != canonical:
        raise ValueError("manifest bytes are not canonical JSON with real LF framing")
    return value


def _hex(value: object, length: int, name: str) -> str:
    if (type(value) is not str or len(value) != length
            or any(character not in _HEX for character in value)):
        raise ValueError(f"{name} must be {length} lowercase hexadecimal characters")
    return value


def _exact_nonnegative_int(value: object, name: str) -> int:
    """Reject booleans, floats and ``int`` subclasses before other work."""

    if type(value) is not int or value < 0:
        raise TypeError(f"{name} must be an exact non-negative integer")
    return value


def _is_default_ignorable(character: str) -> bool:
    codepoint = ord(character)
    return any(start <= codepoint <= end for start, end in _DEFAULT_IGNORABLE_RANGES)


def _is_surrogate_or_noncharacter(character: str) -> bool:
    """Return whether *character* cannot belong to a portable identity path."""

    codepoint = ord(character)
    return (
        0xD800 <= codepoint <= 0xDFFF
        or 0xFDD0 <= codepoint <= 0xFDEF
        or (codepoint & 0xFFFF) in {0xFFFE, 0xFFFF}
    )


def _validate_path(path: object, name: str) -> str:
    """Validate original repository-relative path text without normalizing it."""

    if type(path) is not str:
        raise TypeError(f"{name} must be exact built-in str")
    if not path or "\\" in path:
        raise ValueError(f"{name} is invalid")
    if any(_is_surrogate_or_noncharacter(character) for character in path):
        raise ValueError(f"{name} contains a surrogate or Unicode noncharacter")
    if unicodedata.normalize("NFC", path) != path:
        raise ValueError(f"{name} must use NFC Unicode normalization")
    if path.startswith("/") or _CONTROL_RE.search(path):
        raise ValueError(f"{name} is not a portable repository-relative path")
    if any(character in _PORTABLE_FORBIDDEN for character in path):
        raise ValueError(f"{name} contains a portable-host forbidden character")
    if any(_is_default_ignorable(character) for character in path):
        raise ValueError(f"{name} contains a default-ignorable Unicode character")
    components = path.split("/")
    if any(component in {"", ".", ".."} for component in components):
        raise ValueError(f"{name} contains an empty, dot or parent component")
    for component in components:
        if component.endswith((".", " ")):
            raise ValueError(f"{name} has a trailing dot or space")
        folded = component.casefold()
        if folded == ".git":
            raise ValueError(f"{name} contains repository metadata")
        stem = component.split(".", 1)[0].upper()
        if stem in _WINDOWS_RESERVED or stem in _WINDOWS_SUPERSCRIPT_RESERVED:
            raise ValueError(f"{name} contains a portable reserved name")
    return path


def _portable_path_key(path: str) -> str:
    """Return the cross-platform collision key for an already valid path."""

    return unicodedata.normalize("NFC", path).casefold()


def validate_entries(entries: object, name: str, *, content: bool = True) -> tuple[dict[str, object], ...]:
    """Validate a complete sorted identity sequence without duplicates."""

    if not isinstance(entries, list) or not entries:
        raise ValueError(f"{name} must be a non-empty list")
    normalized: list[dict[str, object]] = []
    paths: list[str] = []
    for index, item in enumerate(entries):
        expected = _PAYLOAD_KEYS if content else _CHANGED_KEYS
        if not isinstance(item, dict) or set(item) != expected:
            raise ValueError(f"{name}[{index}] has an invalid schema")
        path = _validate_path(item["path"], f"{name}[{index}].path")
        if item["mode"] != "100644":
            raise ValueError(f"{name}[{index}].mode must be 100644")
        if content:
            _exact_nonnegative_int(item["bytes"], f"{name}[{index}].bytes")
            _hex(item["sha256"], 64, f"{name}[{index}].sha256")
        _hex(item["git_blob_sha1"], 40, f"{name}[{index}].git_blob_sha1")
        paths.append(path)
        normalized.append(dict(item))
    if paths != sorted(paths):
        raise ValueError(f"{name} paths must be strictly sorted")
    if len(paths) != len(set(paths)):
        raise ValueError(f"{name} paths must be unique")
    portable_keys = [_portable_path_key(path) for path in paths]
    if len(portable_keys) != len(set(portable_keys)):
        raise ValueError(f"{name} paths collide under portable Unicode case-folding")
    return tuple(normalized)


def identity_entry(path: str, data: bytes) -> dict[str, object]:
    """Build one exact mode-0644 identity entry."""

    if type(path) is not str:
        raise TypeError("identity.path must be exact built-in str")
    if type(data) is not bytes:
        raise TypeError("identity data must be exact built-in bytes")
    checked_path = _validate_path(path, "identity.path")
    draft = {
        "bytes": len(data),
        "git_blob_sha1": git_blob_sha1(data),
        "mode": "100644",
        "path": checked_path,
        "sha256": sha256(data).hexdigest(),
    }
    return validate_entries([draft], "identity")[0]


def root_preimage(entries: Iterable[Mapping[str, object]]) -> bytes:
    """Return canonical JSON records framed by real LF bytes."""

    material = [dict(entry) for entry in entries]
    content = bool(material) and set(material[0]) == _PAYLOAD_KEYS
    checked = validate_entries(material, "entries", content=content)
    return b"".join(
        (json.dumps(entry, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
        for entry in checked
    )


def root_sha256(entries: Iterable[Mapping[str, object]]) -> tuple[str, int]:
    """Return SHA-256 and byte length of the real-LF root preimage."""

    preimage = root_preimage(entries)
    return sha256(preimage).hexdigest(), len(preimage)


def verify_manifest_contract(manifest: Mapping[str, object]) -> dict[str, object]:
    """Verify counts, exact roots, changed paths and payload identities."""

    if not isinstance(manifest, Mapping):
        raise TypeError("manifest must be a mapping")
    expected_payload_count = _exact_nonnegative_int(
        manifest.get("artifact_payload_count"), "artifact_payload_count"
    )
    expected_changed_count = _exact_nonnegative_int(
        manifest.get("changed_path_count"), "changed_path_count"
    )
    expected_payload_bytes = _exact_nonnegative_int(
        manifest.get("root_preimage_bytes"), "root_preimage_bytes"
    )
    expected_changed_bytes = _exact_nonnegative_int(
        manifest.get("changed_path_root_preimage_bytes"),
        "changed_path_root_preimage_bytes",
    )
    payloads = validate_entries(manifest.get("artifact_payloads"), "artifact_payloads")
    changed = validate_entries(manifest.get("changed_paths"), "changed_paths", content=False)
    if expected_payload_count != len(payloads):
        raise ValueError("artifact_payload_count mismatch")
    if expected_changed_count != len(changed):
        raise ValueError("changed_path_count mismatch")
    payload_root, payload_bytes = root_sha256(payloads)
    changed_preimage = b"".join(
        (json.dumps(entry, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
        for entry in changed
    )
    changed_root, changed_bytes = sha256(changed_preimage).hexdigest(), len(changed_preimage)
    if manifest.get("artifact_payload_root_sha256") != payload_root:
        raise ValueError("artifact payload root mismatch")
    if expected_payload_bytes != payload_bytes:
        raise ValueError("artifact payload preimage length mismatch")
    if manifest.get("changed_path_root_sha256") != changed_root:
        raise ValueError("changed path root mismatch")
    if expected_changed_bytes != changed_bytes:
        raise ValueError("changed path preimage length mismatch")
    payload_by_path = {entry["path"]: entry for entry in payloads}
    changed_by_path = {entry["path"]: entry for entry in changed}
    if not set(payload_by_path).issubset(changed_by_path):
        raise ValueError("artifact payload path omitted from changed paths")
    for path, entry in payload_by_path.items():
        if changed_by_path[path] != {key: entry[key] for key in _CHANGED_KEYS}:
            raise ValueError("artifact payload identity differs from changed path identity")
    return {
        "artifact_payload_count": len(payloads),
        "artifact_payload_root_sha256": payload_root,
        "root_preimage_bytes": payload_bytes,
        "changed_path_count": len(changed),
        "changed_path_root_sha256": changed_root,
        "changed_path_root_preimage_bytes": changed_bytes,
    }
