"""Strict helpers for repository-backed artifact manifest publication.

The contract deliberately distinguishes three byte-level identities:

* SHA-256 over the file bytes;
* Git's blob SHA-1 over ``b"blob <length>\\0" + data``;
* a manifest root over sorted, LF-terminated identity records.

No caller-supplied authentication flag participates in these calculations.
"""

from __future__ import annotations

from hashlib import sha1, sha256
from functools import lru_cache
import json
from pathlib import Path
import re
import sys
from types import MappingProxyType
from typing import Mapping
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
_MANIFEST_KEYS = frozenset({
    "artifact_payload_count",
    "artifact_payload_root_sha256",
    "artifact_payloads",
    "authority_identity",
    "authority_issued",
    "base_branch",
    "base_head",
    "base_manifest_blob",
    "base_pull_request",
    "base_tree",
    "branch",
    "changed_path_count",
    "changed_path_root_preimage_bytes",
    "changed_path_root_sha256",
    "changed_paths",
    "cycle_id",
    "evidence_commit",
    "evidence_id",
    "evidence_tree",
    "external_bodies",
    "mahesh",
    "merged",
    "payload_commit",
    "payload_tree",
    "phase1",
    "promotions",
    "repository",
    "root_preimage_bytes",
    "run_id",
    "runtime_id",
    "schema_version",
    "source_branch",
    "source_head",
    "source_tree",
    "task_id",
    "vishnu",
})
_BOUND_MANIFEST_VALUES_V15 = {
    "authority_identity": "NOT_ISSUED",
    "authority_issued": False,
    "base_branch": "feature/phase1-brahma-water-contract-v14-cycle147",
    "base_head": "64da07be765cad7a6cf6bb6325e5cfe14d5c734d",
    "base_manifest_blob": "f849d642ff0c76c9f188baaa2fbeab1666320c69",
    "base_pull_request": 76,
    "base_tree": "9102f53e23f9e49e4a2b83d3dfd10ae3e1a1f17c",
    "branch": "feature/phase1-brahma-water-contract-v15-cycle148",
    "cycle_id": "20260916T150109Z",
    "evidence_id": "cycle148-brahma-contract-v15-candidate",
    "external_bodies": "0/4",
    "mahesh": "DIGITAL_ONLY",
    "merged": False,
    "phase1": "IN_PROGRESS",
    "promotions": 0,
    "repository": "dev091/Project-Om",
    "run_id": "20260916T150109Z-brahma-contract-v15-recovery",
    "runtime_id": "/root/cycle148_brahma_contract_v15",
    "schema_version": "project-om.cycle148.brahma-contract-v15-manifest.v1",
    "source_branch": "feature/phase1-brahma-water-contract-v14-cycle147",
    "source_head": "64da07be765cad7a6cf6bb6325e5cfe14d5c734d",
    "source_tree": "9102f53e23f9e49e4a2b83d3dfd10ae3e1a1f17c",
    "task_id": "phase1-brahma-water-contract-15-recovery-cycle148-1",
    "vishnu": "REJECTED",
}
_BOUND_MANIFEST_VALUES_V16 = {
    "authority_identity": "NOT_ISSUED",
    "authority_issued": False,
    "base_branch": "feature/phase1-brahma-water-contract-v15-cycle148",
    "base_head": "38e29a53fe24d8324b678c60b36a8fc6f5a75233",
    "base_manifest_blob": "267edb56610b9ca073520624e16e85ccb447ae84",
    "base_pull_request": 77,
    "base_tree": "b16ee7f757501ae2623311548e9c2fcd7c07d11c",
    "branch": "feature/phase1-brahma-water-contract-v16-cycle149",
    "cycle_id": "20260916T160016Z",
    "evidence_id": "cycle149-brahma-contract-v16-candidate",
    "external_bodies": "0/4",
    "mahesh": "DIGITAL_ONLY",
    "merged": False,
    "phase1": "IN_PROGRESS",
    "promotions": 0,
    "repository": "dev091/Project-Om",
    "run_id": "20260916T160016Z-brahma-contract-v16-recovery",
    "runtime_id": "/root/cycle149_brahma_contract_v16",
    "schema_version": "project-om.cycle149.brahma-contract-v16-manifest.v1",
    "source_branch": "feature/phase1-brahma-water-contract-v15-cycle148",
    "source_head": "38e29a53fe24d8324b678c60b36a8fc6f5a75233",
    "source_tree": "b16ee7f757501ae2623311548e9c2fcd7c07d11c",
    "task_id": "phase1-brahma-water-contract-16-recovery-cycle149-1",
    "vishnu": "REJECTED",
}
_IDENTITY_HEX_FIELDS = frozenset({
    "artifact_payload_root_sha256",
    "base_head",
    "base_manifest_blob",
    "base_tree",
    "changed_path_root_sha256",
    "evidence_commit",
    "evidence_tree",
    "payload_commit",
    "payload_tree",
    "source_head",
    "source_tree",
})
_IDENTITY_STRING_FIELDS = frozenset({
    "authority_identity",
    "base_branch",
    "branch",
    "cycle_id",
    "evidence_id",
    "external_bodies",
    "mahesh",
    "phase1",
    "repository",
    "run_id",
    "runtime_id",
    "schema_version",
    "source_branch",
    "task_id",
    "vishnu",
})
_CONFUSABLE_PROFILE_PATH = (
    Path(__file__).with_name("data") / "confusables-18.0.0-ascii.txt"
)
_CONFUSABLE_PROFILE_SHA256 = (
    "8f1c6b3c3ee5616cd0293fa067e851673ce1521e1e452a5d70a96cf7b058ac61"
)
_CONFUSABLE_PROFILE_ENTRIES = 2269
_CONFUSABLE_PROFILE_VERSION = "18.0.0"
_SUPPORTED_PYTHON = (3, 12)
_SUPPORTED_UNIDATA_VERSION = "15.0.0"
# Versioned compatibility deviation retained from the accepted Cycle155 input
# domain.  UTS #39 v18 has no ASCII prototype for Cherokee small/capital SE;
# Project OM previously treated them as C only in Windows device-name stems.
_PROJECT_CONFUSABLE_DEVIATIONS_V1 = MappingProxyType({
    0xAB9E: "C", 0x13CE: "C",  # Cherokee small/capital SE
    0xABAE: "C", 0x13DE: "C",  # retained small/capital TLE policy
})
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


class UnicodeProfileError(RuntimeError):
    """The pinned repository-owned Unicode comparison profile is unusable."""


def _parse_ascii_confusable_profile(raw: bytes) -> Mapping[int, str]:
    """Parse the exact repository-owned UTS #39 ASCII-target subset.

    The profile is generated from the pinned Unicode 18.0.0 confusables file
    identified in its header.  Runtime network retrieval is deliberately absent:
    both the repository blob and this independently pinned SHA-256 must match.
    """

    if type(raw) is not bytes:
        raise TypeError("confusable profile must be exact built-in bytes")
    if sha256(raw).hexdigest() != _CONFUSABLE_PROFILE_SHA256:
        raise UnicodeProfileError("confusable profile SHA-256 mismatch")
    try:
        lines = raw.decode("ascii", errors="strict").splitlines()
    except UnicodeDecodeError as exc:
        raise UnicodeProfileError("confusable profile must be strict ASCII") from exc
    required_header = {
        "# project-om-unicode-confusable-profile/v1",
        "# version=18.0.0",
        "# upstream_bytes=763128",
        "# upstream_sha256=6ed3ee967c9dfdf6677d563c9985182fbc50a2efb7d6059cd57b2e2ce18f5b92",
        "# entries=2269",
        "# runtime_network=forbidden",
    }
    if not required_header.issubset(lines):
        raise UnicodeProfileError("confusable profile metadata is incomplete")
    result: dict[int, str] = {}
    row_re = re.compile(r"([0-9A-F]{6});([0-9A-F]{4}(?: [0-9A-F]{4})*)")
    for line in lines:
        if line.startswith("#"):
            continue
        match = row_re.fullmatch(line)
        if match is None:
            raise UnicodeProfileError("confusable profile contains a malformed row")
        source = int(match.group(1), 16)
        target = "".join(chr(int(piece, 16)) for piece in match.group(2).split())
        if source in result or not target or not target.isascii():
            raise UnicodeProfileError("confusable profile contains an invalid mapping")
        result[source] = target
    if len(result) != _CONFUSABLE_PROFILE_ENTRIES:
        raise UnicodeProfileError("confusable profile entry count mismatch")
    return MappingProxyType(result)


def _load_ascii_confusable_profile(path: Path) -> Mapping[int, str]:
    """Fail explicitly on an unsupported runtime or unavailable profile."""

    if sys.version_info[:2] != _SUPPORTED_PYTHON:
        raise UnicodeProfileError(
            f"unsupported Python runtime: expected 3.12.x, got {sys.version_info.major}."
            f"{sys.version_info.minor}"
        )
    if unicodedata.unidata_version != _SUPPORTED_UNIDATA_VERSION:
        raise UnicodeProfileError(
            "unsupported Unicode database: expected "
            f"{_SUPPORTED_UNIDATA_VERSION}, got {unicodedata.unidata_version}"
        )
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise UnicodeProfileError("confusable profile is missing or unreadable") from exc
    return _parse_ascii_confusable_profile(raw)


_ASCII_CONFUSABLE_PROFILE = _load_ascii_confusable_profile(_CONFUSABLE_PROFILE_PATH)


def _uts39_ascii_skeleton(text: str) -> str:
    """Return the bounded UTS #39 internal skeleton plus project case closure.

    Ordering follows UTS #39 v18 Section 4: NFD, removal of default-ignorable
    code points, one prototype-mapping pass, then NFD.  Casefolding happens only
    after that skeleton and is the documented Windows-name policy deviation.
    """

    decomposed = unicodedata.normalize("NFD", text)
    mapped = "".join(
        _PROJECT_CONFUSABLE_DEVIATIONS_V1.get(
            ord(character),
            _ASCII_CONFUSABLE_PROFILE.get(ord(character), character),
        )
        for character in decomposed
        if not _is_default_ignorable(character)
    )
    return unicodedata.normalize("NFD", mapped).casefold()


@lru_cache(maxsize=1)
def _reserved_device_skeletons() -> frozenset[str]:
    """Build the reference set with the same transform used for candidates."""

    return frozenset(
        skeleton
        for name in (_WINDOWS_RESERVED | _WINDOWS_SUPERSCRIPT_RESERVED)
        for skeleton in _reserved_device_confusable_skeleton(name)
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
        if type(key) is not str:
            raise TypeError("JSON object key must be exact built-in str")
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
    if type(value) is not str:
        raise TypeError(f"{name} must be exact built-in str")
    if (len(value) != length
            or any(character not in _HEX for character in value)):
        raise ValueError(f"{name} must be {length} lowercase hexadecimal characters")
    return value


def _exact_nonnegative_int(value: object, name: str) -> int:
    """Reject booleans, floats and ``int`` subclasses before other work."""

    if type(value) is not int or value < 0:
        raise TypeError(f"{name} must be an exact non-negative integer")
    return value


def _exact_str(value: object, name: str) -> str:
    if type(value) is not str:
        raise TypeError(f"{name} must be exact built-in str")
    return value


def _exact_bool(value: object, name: str) -> bool:
    if type(value) is not bool:
        raise TypeError(f"{name} must be exact built-in bool")
    return value


def _require_exact_str_keys(value: dict[object, object], name: str) -> None:
    """Reject caller-owned key subclasses before mapping operations.

    Iteration over an exact built-in ``dict`` yields its stored key objects
    without invoking their ``__hash__`` or ``__eq__`` methods.  The type check
    therefore happens before schema sets, equality, lookup, copying, hashing,
    or JSON serialization can dispatch caller-controlled key callbacks.
    """

    for key in value:
        if type(key) is not str:
            raise TypeError(f"{name} keys must be exact built-in str")


def _preflight_entry_key_boundaries(entries: object, name: str) -> None:
    """Check a complete entry sequence before inspecting any entry schema."""

    if type(entries) is not list:
        raise TypeError(f"{name} must be an exact built-in list")
    if not entries:
        raise ValueError(f"{name} must be a non-empty list")
    for index, item in enumerate(entries):
        if type(item) is not dict:
            raise TypeError(f"{name}[{index}] must be an exact built-in dict")
        _require_exact_str_keys(item, f"{name}[{index}]")


def _reserved_device_stem(component: str) -> tuple[str, ...]:
    """Return the identically transformed visual-policy comparison key."""

    return _reserved_device_confusable_skeleton(component)


def _reserved_device_confusable_skeleton(component: str) -> tuple[str, ...]:
    """Return the symmetric case-closed skeleton key for a path component.

    UTS #39 mappings are case-sensitive.  Windows reserved device names are not.
    Therefore both candidate and reference stems use the same closed set of
    Unicode case variants before the pinned skeleton transform.  Original path
    text is never replaced by any member of this comparison-only tuple.
    """

    stem = component.split(".", 1)[0]
    variants = {stem, stem.upper(), stem.lower(), stem.casefold()}
    comparison_inputs = variants | {
        unicodedata.normalize("NFKC", variant) for variant in variants
    }
    return tuple(sorted({
        _uts39_ascii_skeleton(variant) for variant in comparison_inputs
    }))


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
        confusable_stem = _reserved_device_confusable_skeleton(component)
        if any(stem in _reserved_device_skeletons() for stem in confusable_stem):
            raise ValueError(f"{name} contains a portable reserved name")
    return path


def _portable_path_key(path: str) -> str:
    """Return the cross-platform collision key for an already valid path."""

    return unicodedata.normalize("NFC", path).casefold()


def validate_entries(entries: object, name: str, *, content: bool = True) -> tuple[dict[str, object], ...]:
    """Validate a complete sorted identity sequence without duplicates."""

    # Exact built-ins are required before truth testing, iteration or copying;
    # list/dict subclasses may execute caller code from special methods.
    _preflight_entry_key_boundaries(entries, name)
    normalized: list[dict[str, object]] = []
    paths: list[str] = []
    for index, item in enumerate(entries):
        expected = _PAYLOAD_KEYS if content else _CHANGED_KEYS
        if set(item) != expected:
            raise ValueError(f"{name}[{index}] has an invalid schema")
        path = _validate_path(item["path"], f"{name}[{index}].path")
        mode = _exact_str(item["mode"], f"{name}[{index}].mode")
        if mode != "100644":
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


def root_preimage(entries: list[dict[str, object]]) -> bytes:
    """Return canonical JSON records framed by real LF bytes."""

    if type(entries) is not list:
        raise ValueError("entries must be an exact built-in list")
    # Check every nested container and key before dict(), set(), equality,
    # lookup, hashing, or serialization can dispatch caller-controlled code.
    _preflight_entry_key_boundaries(entries, "entries")
    content = set(entries[0]) == _PAYLOAD_KEYS
    checked = validate_entries(entries, "entries", content=content)
    return b"".join(
        (json.dumps(entry, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
        for entry in checked
    )


def root_sha256(entries: list[dict[str, object]]) -> tuple[str, int]:
    """Return SHA-256 and byte length of the real-LF root preimage."""

    preimage = root_preimage(entries)
    return sha256(preimage).hexdigest(), len(preimage)


def contract_v15_identity_fields(
    payload_commit: str,
    payload_tree: str,
) -> dict[str, object]:
    """Return the immutable contract-v15 identity envelope.

    The payload commit/tree are repository-derived publication identities.  They
    are accepted only as exact 40-lowercase-hex strings; no authentication flag
    supplied by a caller can alter the fixed authority or gate values.
    """

    checked_commit = _hex(payload_commit, 40, "payload_commit")
    checked_tree = _hex(payload_tree, 40, "payload_tree")
    return {
        **_BOUND_MANIFEST_VALUES_V15,
        "evidence_commit": checked_commit,
        "evidence_tree": checked_tree,
        "payload_commit": checked_commit,
        "payload_tree": checked_tree,
    }


def contract_v16_identity_fields(
    payload_commit: str,
    payload_tree: str,
) -> dict[str, object]:
    """Return the immutable contract-v16 identity envelope."""

    checked_commit = _hex(payload_commit, 40, "payload_commit")
    checked_tree = _hex(payload_tree, 40, "payload_tree")
    return {
        **_BOUND_MANIFEST_VALUES_V16,
        "evidence_commit": checked_commit,
        "evidence_tree": checked_tree,
        "payload_commit": checked_commit,
        "payload_tree": checked_tree,
    }


def verify_manifest_contract(manifest: Mapping[str, object]) -> dict[str, object]:
    """Verify counts, exact roots, changed paths and payload identities."""

    if type(manifest) is not dict:
        raise TypeError("manifest must be an exact built-in dict")
    _require_exact_str_keys(manifest, "manifest")
    if set(manifest) != _MANIFEST_KEYS:
        raise ValueError("manifest has missing or extra fields")

    # The top-level schema is now known complete, so nested containers can be
    # preflighted without risking a missing-key lookup.  Do this before scalar
    # equality checks or root computation so every schema key is fail-closed.
    _preflight_entry_key_boundaries(
        manifest["artifact_payloads"], "artifact_payloads"
    )
    _preflight_entry_key_boundaries(manifest["changed_paths"], "changed_paths")

    # Validate every scalar's exact built-in type before equality, hashing,
    # length or any other caller-dispatchable operation.
    for name in _IDENTITY_STRING_FIELDS:
        _exact_str(manifest[name], name)
    for name in _IDENTITY_HEX_FIELDS:
        _hex(manifest[name], 64 if name.endswith("sha256") else 40, name)
    _exact_bool(manifest["authority_issued"], "authority_issued")
    _exact_bool(manifest["merged"], "merged")
    _exact_nonnegative_int(manifest["base_pull_request"], "base_pull_request")
    _exact_nonnegative_int(manifest["promotions"], "promotions")
    schema_version = manifest["schema_version"]
    if schema_version == _BOUND_MANIFEST_VALUES_V15["schema_version"]:
        bound_values = _BOUND_MANIFEST_VALUES_V15
    elif schema_version == _BOUND_MANIFEST_VALUES_V16["schema_version"]:
        bound_values = _BOUND_MANIFEST_VALUES_V16
    else:
        raise ValueError("schema_version is not a supported immutable contract")
    for name, expected in bound_values.items():
        if manifest[name] != expected:
            raise ValueError(f"{name} does not match immutable contract identity")
    if manifest["evidence_commit"] != manifest["payload_commit"]:
        raise ValueError("evidence_commit must equal payload_commit")
    if manifest["evidence_tree"] != manifest["payload_tree"]:
        raise ValueError("evidence_tree must equal payload_tree")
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
    payload_root, payload_bytes = root_sha256(list(payloads))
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
