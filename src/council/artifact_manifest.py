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
from pathlib import Path
import re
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
_DEVICE_PROFILE_PATH = (
    Path(__file__).with_name("data") / "confusables-18.0.0-ascii.txt"
)
_DEVICE_PROFILE_BYTES = 30_724
_DEVICE_PROFILE_SHA256 = (
    "722d2d268509b77425a95da411696b0a276821a77810bcd8f7a34fc8ff7781ab"
)
_DEVICE_PROFILE_HEADERS = (
    "# project-om-unicode-confusable-profile/v1",
    "# upstream_url=https://www.unicode.org/Public/security/latest/confusables.txt",
    "# upstream=Unicode UTS #39 confusables.txt",
    "# version=18.0.0",
    "# date=2026-08-06, 01:05:35 GMT",
    "# access_date_utc=2026-09-17",
    "# upstream_bytes=763128",
    "# upstream_sha256=6ed3ee967c9dfdf6677d563c9985182fbc50a2efb7d6059cd57b2e2ce18f5b92",
    "# selection=single-code-point source rows with entirely ASCII target sequences",
    "# entries=2269",
    "# runtime_network=forbidden",
)
_DEVICE_PROFILE_ROW_RE = re.compile(
    r"^(?P<source>[0-9A-F]{6});(?P<target>[0-9A-F]{4}(?: [0-9A-F]{4})*)$"
)


def _load_device_confusable_translation() -> dict[int, str]:
    """Load the immutable repository-owned Unicode device-name profile.

    The committed profile is generated from the pinned UTS #39 v18.0.0 source
    identified in its exact headers.  Its bytes and generated identity are
    verified before parsing.  There is no runtime network lookup or caller-
    supplied mapping, and any profile drift fails import closed.
    """

    raw = _DEVICE_PROFILE_PATH.read_bytes()
    if len(raw) != _DEVICE_PROFILE_BYTES:
        raise RuntimeError("Unicode device profile byte length mismatch")
    if sha256(raw).hexdigest() != _DEVICE_PROFILE_SHA256:
        raise RuntimeError("Unicode device profile SHA-256 mismatch")
    try:
        text = raw.decode("ascii", errors="strict")
    except UnicodeDecodeError as exc:
        raise RuntimeError("Unicode device profile must be exact ASCII") from exc
    if not text.endswith("\n"):
        raise RuntimeError("Unicode device profile must end with LF")
    lines = text.splitlines()
    if tuple(lines[:len(_DEVICE_PROFILE_HEADERS)]) != _DEVICE_PROFILE_HEADERS:
        raise RuntimeError("Unicode device profile provenance headers mismatch")
    rows = lines[len(_DEVICE_PROFILE_HEADERS):]
    if len(rows) != 2_269:
        raise RuntimeError("Unicode device profile entry count mismatch")
    translation: dict[int, str] = {}
    for row in rows:
        match = _DEVICE_PROFILE_ROW_RE.fullmatch(row)
        if match is None:
            raise RuntimeError("Unicode device profile contains a malformed row")
        source = int(match.group("source"), 16)
        target = "".join(
            chr(int(piece, 16)) for piece in match.group("target").split()
        )
        if source > 0x10FFFF or 0xD800 <= source <= 0xDFFF:
            raise RuntimeError("Unicode device profile source is not a scalar")
        if not target.isascii():
            raise RuntimeError("Unicode device profile target must be ASCII")
        if source in translation:
            raise RuntimeError("Unicode device profile contains a duplicate source")
        translation[source] = target
    return translation


_DEVICE_PROFILE_TRANSLATION = _load_device_confusable_translation()

# Retain the reviewed Cycle149/Cycle155 case-closed comparison exactly.  The
# v20 profile is an additional boundary, not a semantic replacement for these
# previously accepted regressions.
_DEVICE_CONFUSABLE_TRANSLATION = str.maketrans({
    "\u039f": "O", "\u03bf": "o",  # Greek omicron
    "\u041c": "M", "\u043c": "m",  # Cyrillic em
    "\u041e": "O", "\u0421": "C",  # Cyrillic O / Es
    "\u039c": "M", "\u03f9": "C", "\u03a3": "C",  # Greek Mu / lunate sigma
    "\u0555": "O",                    # Armenian Oh
    "\u0420": "P", "\u0422": "T",  # Cyrillic Er / Te
    "\u03a1": "P",                    # Greek Rho
    "\u13de": "C",                    # Cherokee Tle
    "\u13ce": "C",                    # Cherokee Se
})


def _device_confusable_skeleton(value: str) -> str:
    """Return the pinned project profile's UTS #39-style ASCII skeleton."""

    decomposed = unicodedata.normalize("NFD", value)
    mapped = decomposed.translate(_DEVICE_PROFILE_TRANSLATION)
    return unicodedata.normalize("NFD", mapped).casefold()


_WINDOWS_RESERVED_SKELETONS = frozenset(
    _device_confusable_skeleton(variant)
    for value in _WINDOWS_RESERVED | _WINDOWS_SUPERSCRIPT_RESERVED
    for variant in {value, value.lower(), value.upper(), value.casefold()}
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


def _reserved_device_stem(component: str) -> str:
    """Return the repository-owned device comparison key.

    This retains the established case-closed comparison. The additional v18.0.0
    skeleton boundary is applied separately by ``_validate_path`` so callers
    and existing root identities observe no path rewriting.
    """

    stem = component.split(".", 1)[0]
    return unicodedata.normalize("NFKC", stem).upper().translate(
        _DEVICE_CONFUSABLE_TRANSLATION
    ).upper()


def _device_profile_keys(component: str) -> frozenset[str]:
    """Return case-closed profile keys without accepting caller transforms."""

    stem = component.split(".", 1)[0]
    if stem.isascii():
        return frozenset()
    variants = {stem, stem.lower(), stem.upper(), stem.casefold()}
    return frozenset(_device_confusable_skeleton(value) for value in variants)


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
        stem = _reserved_device_stem(component)
        if (stem in _WINDOWS_RESERVED
                or stem in _WINDOWS_SUPERSCRIPT_RESERVED
                or not _device_profile_keys(component).isdisjoint(
                    _WINDOWS_RESERVED_SKELETONS
                )):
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
