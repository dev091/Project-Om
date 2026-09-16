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
from pathlib import PurePosixPath
from typing import Iterable, Mapping


_PAYLOAD_KEYS = frozenset({"bytes", "git_blob_sha1", "mode", "path", "sha256"})
_CHANGED_KEYS = frozenset({"git_blob_sha1", "mode", "path"})
_HEX = frozenset("0123456789abcdef")


def git_blob_sha1(data: bytes) -> str:
    """Return the Git SHA-1 for exact blob *data* using a raw NUL header."""

    if not isinstance(data, bytes):
        raise TypeError("Git blob input must be bytes")
    header = b"blob " + str(len(data)).encode("ascii") + b"\0"
    return sha1(header + data).hexdigest()


def _object_no_duplicates(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def parse_canonical_json(raw: bytes) -> dict[str, object]:
    """Parse one canonical UTF-8 JSON object terminated by exactly one LF."""

    if not isinstance(raw, bytes):
        raise TypeError("manifest input must be bytes")
    if not raw.endswith(b"\n") or raw.endswith(b"\n\n"):
        raise ValueError("manifest must end with exactly one LF")
    try:
        text = raw.decode("utf-8", errors="strict")
        value = json.loads(text, object_pairs_hook=_object_no_duplicates)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("manifest must be valid UTF-8 JSON") from exc
    if not isinstance(value, dict):
        raise ValueError("manifest root must be an object")
    canonical = (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False)
                 + "\n").encode("utf-8")
    if raw != canonical:
        raise ValueError("manifest bytes are not canonical JSON with real LF framing")
    return value


def _hex(value: object, length: int, name: str) -> str:
    if (not isinstance(value, str) or len(value) != length
            or any(character not in _HEX for character in value)):
        raise ValueError(f"{name} must be {length} lowercase hexadecimal characters")
    return value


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
        path = item["path"]
        if not isinstance(path, str) or not path or "\\" in path:
            raise ValueError(f"{name}[{index}].path is invalid")
        pure = PurePosixPath(path)
        if pure.is_absolute() or any(part in {"", ".", ".."} for part in pure.parts):
            raise ValueError(f"{name}[{index}].path is not repository-relative")
        if item["mode"] != "100644":
            raise ValueError(f"{name}[{index}].mode must be 100644")
        if content:
            if (not isinstance(item["bytes"], int) or isinstance(item["bytes"], bool)
                    or item["bytes"] < 0):
                raise ValueError(f"{name}[{index}].bytes is invalid")
            _hex(item["sha256"], 64, f"{name}[{index}].sha256")
        _hex(item["git_blob_sha1"], 40, f"{name}[{index}].git_blob_sha1")
        paths.append(path)
        normalized.append(dict(item))
    if paths != sorted(paths):
        raise ValueError(f"{name} paths must be strictly sorted")
    if len(paths) != len(set(paths)):
        raise ValueError(f"{name} paths must be unique")
    return tuple(normalized)


def identity_entry(path: str, data: bytes) -> dict[str, object]:
    """Build one exact mode-0644 identity entry."""

    draft = {
        "bytes": len(data),
        "git_blob_sha1": git_blob_sha1(data),
        "mode": "100644",
        "path": path,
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

    payloads = validate_entries(manifest.get("artifact_payloads"), "artifact_payloads")
    changed = validate_entries(manifest.get("changed_paths"), "changed_paths", content=False)
    if manifest.get("artifact_payload_count") != len(payloads):
        raise ValueError("artifact_payload_count mismatch")
    if manifest.get("changed_path_count") != len(changed):
        raise ValueError("changed_path_count mismatch")
    payload_root, payload_bytes = root_sha256(payloads)
    changed_preimage = b"".join(
        (json.dumps(entry, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
        for entry in changed
    )
    changed_root, changed_bytes = sha256(changed_preimage).hexdigest(), len(changed_preimage)
    if manifest.get("artifact_payload_root_sha256") != payload_root:
        raise ValueError("artifact payload root mismatch")
    if manifest.get("root_preimage_bytes") != payload_bytes:
        raise ValueError("artifact payload preimage length mismatch")
    if manifest.get("changed_path_root_sha256") != changed_root:
        raise ValueError("changed path root mismatch")
    if manifest.get("changed_path_root_preimage_bytes") != changed_bytes:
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
