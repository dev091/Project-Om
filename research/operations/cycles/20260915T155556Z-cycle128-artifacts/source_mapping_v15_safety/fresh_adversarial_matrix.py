from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import pathlib
import sys
import unicodedata


if len(sys.argv) != 3:
    raise SystemExit("usage: fresh_adversarial_matrix.py REPOSITORY_ROOT RECEIPT")

REPOSITORY_ROOT = pathlib.Path(sys.argv[1]).resolve()
RECEIPT = pathlib.Path(sys.argv[2])
TARGET = REPOSITORY_ROOT / (
    "research/operations/cycles/20260915T155556Z-cycle128-artifacts/"
    "source_mapping_v15/evidence_root.py"
)
SPEC = importlib.util.spec_from_file_location("cycle128_pr57_safety_target", TARGET)
assert SPEC is not None and SPEC.loader is not None
target = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(target)


class StrSubclass(str):
    pass


class IntSubclass(int):
    pass


class DictSubclass(dict):
    pass


class BytesSubclass(bytes):
    pass


class HostileKey:
    def __init__(self, equal_to: str):
        self.equal_to = equal_to
        self.hash_calls = 0
        self.eq_calls = 0

    def __hash__(self):
        self.hash_calls += 1
        return hash(self.equal_to)

    def __eq__(self, other):
        self.eq_calls += 1
        raise RuntimeError("hostile equality invoked")


rows: list[dict[str, object]] = []
fd_before = len(os.listdir("/proc/self/fd")) if pathlib.Path("/proc/self/fd").exists() else None


def tracked(action):
    events: list[str] = []
    original_normalize = target.unicodedata.normalize
    original_path = target.pathlib.PurePosixPath
    original_sha1 = target.hashlib.sha1
    original_sha256 = target.hashlib.sha256

    def normalize(*args, **kwargs):
        events.append("normalize")
        return original_normalize(*args, **kwargs)

    def pure_path(*args, **kwargs):
        events.append("pathlib")
        return original_path(*args, **kwargs)

    def sha1(*args, **kwargs):
        events.append("sha1")
        return original_sha1(*args, **kwargs)

    def sha256(*args, **kwargs):
        events.append("sha256")
        return original_sha256(*args, **kwargs)

    target.unicodedata.normalize = normalize
    target.pathlib.PurePosixPath = pure_path
    target.hashlib.sha1 = sha1
    target.hashlib.sha256 = sha256
    try:
        try:
            return action(), events
        except BaseException as exc:
            exc._safety_events = list(events)
            raise
    finally:
        target.unicodedata.normalize = original_normalize
        target.pathlib.PurePosixPath = original_path
        target.hashlib.sha1 = original_sha1
        target.hashlib.sha256 = original_sha256


def check(
    name: str,
    expected: str,
    action,
    *,
    expected_error: str | None = None,
    expected_events: list[str] | None = None,
) -> None:
    events: list[str] = []
    try:
        if expected_events is None:
            value = action()
        else:
            value, events = tracked(action)
        actual = "ACCEPT"
        detail = type(value).__name__
    except target.EvidenceRootError as exc:
        events = getattr(exc, "_safety_events", events)
        actual = "REJECT"
        detail = str(exc)
    except Exception as exc:
        events = getattr(exc, "_safety_events", events)
        actual = "UNTYPED_ERROR"
        detail = f"{type(exc).__name__}:{exc}"
    match = actual == expected
    if expected_error is not None:
        match = match and detail == expected_error
    if expected_events is not None:
        match = match and events == expected_events
    rows.append({
        "name": name,
        "expected": expected,
        "actual": actual,
        "detail": detail,
        "expected_error": expected_error,
        "events": events,
        "expected_events": expected_events,
        "match": match,
    })


def reject_path(name: str, value: object, error: str, events: list[str] | None = None) -> None:
    check(
        name,
        "REJECT",
        lambda: target.entry_for(value, b"x"),
        expected_error=error,
        expected_events=events,
    )


# Exhaust the Unicode scalar space and require every category Cf value to fail
# before normalization, pathlib, or hashing. Bidi controls preserve their more
# specific v14 classification; all other Cf characters use the v15 class.
cf_codepoints = [cp for cp in range(sys.maxunicode + 1) if unicodedata.category(chr(cp)) == "Cf"]
cf_error_counts: dict[str, int] = {}
for codepoint in cf_codepoints:
    character = chr(codepoint)
    error = (
        "PATH_BIDI_CONTROL_FORBIDDEN"
        if character in target._BIDI_CONTROLS
        else "PATH_FORMAT_CONTROL_FORBIDDEN"
    )
    cf_error_counts[error] = cf_error_counts.get(error, 0) + 1
    reject_path(f"unicode-cf-U+{codepoint:06X}", f"p{character}/x", error, [])


raw_cases = (
    ("empty", "", "REPOSITORY_RELATIVE_PATH_REQUIRED"),
    ("absolute", "/absolute", "REPOSITORY_RELATIVE_PATH_REQUIRED"),
    ("backslash", "dir\\file", "REPOSITORY_RELATIVE_PATH_REQUIRED"),
    ("backslash-parent", "dir\\..\\file", "REPOSITORY_RELATIVE_PATH_REQUIRED"),
    ("double-separator", "dir//file", "REPOSITORY_RELATIVE_PATH_REQUIRED"),
    ("triple-separator", "dir///file", "REPOSITORY_RELATIVE_PATH_REQUIRED"),
    ("trailing-separator", "dir/", "REPOSITORY_RELATIVE_PATH_REQUIRED"),
    ("dot-leading", "./file", "REPOSITORY_RELATIVE_PATH_REQUIRED"),
    ("dot-middle", "dir/./file", "REPOSITORY_RELATIVE_PATH_REQUIRED"),
    ("parent-leading", "../file", "REPOSITORY_RELATIVE_PATH_REQUIRED"),
    ("parent-middle", "dir/../file", "REPOSITORY_RELATIVE_PATH_REQUIRED"),
    ("parent-deep", "dir/sub/../../file", "REPOSITORY_RELATIVE_PATH_REQUIRED"),
    ("nul", "a\x00b", "PATH_CONTROL_CHARACTER_FORBIDDEN"),
)
for name, value, error in raw_cases:
    reject_path(f"raw-{name}", value, error, [])


for index, value in enumerate((
    "e\u0301.txt",
    "A\u030A/file",
    "o\u0308/file",
    "n\u0303/file",
)):
    reject_path(f"normalization-nonnfc-{index}", value, "PATH_NFC_REQUIRED", ["normalize"])
reject_path("surrogate-high", "bad\ud800/file", "PATH_UTF8_REQUIRED", [])
reject_path("surrogate-low", "bad\udfff/file", "PATH_UTF8_REQUIRED", [])


for index, value in enumerate((
    "C:/host/path",
    "C:relative",
    "z:/lower",
    "z:relative",
    "dir/a:b",
    "scheme://host",
    "file::$DATA",
)):
    reject_path(f"windows-colon-{index}", value, "PATH_COLON_FORBIDDEN", [])

for device in sorted(target._WINDOWS_DEVICE_BASENAMES):
    variants = (
        f"{device}",
        f"dir/{device.lower()}.txt",
        f"dir/{device.swapcase()}.JSON",
    )
    for index, value in enumerate(variants):
        reject_path(
            f"windows-device-{ord(device[0]):04X}-{device}-{index}",
            value,
            "PATH_WINDOWS_DEVICE_NAME_FORBIDDEN",
            [],
        )

for index, value in enumerate((
    "segment./file",
    "segment /file",
    "file.",
    "file ",
    "dir/child./leaf",
    "dir/child /leaf",
)):
    reject_path(f"windows-trailing-{index}", value, "PATH_TRAILING_DOT_OR_SPACE_FORBIDDEN", [])


for codepoint in (0x01, 0x1F, 0x7F, 0x80, 0x85, 0x9F):
    reject_path(
        f"control-U+{codepoint:04X}",
        f"bad{chr(codepoint)}/file",
        "PATH_CONTROL_CHARACTER_FORBIDDEN",
        [],
    )


valid_paths = (
    "a",
    "dir/file",
    "dir.with.dot/file-name_1.json",
    "research/数据/δοκιμή.json",
    "evidence/café/Δelta.txt",
    "artifacts/😀/résultat.bin",
    "हिंदी/फ़ाइल.txt",
    "日本語/資料.json",
    "한국어/증거.txt",
    "docs/com0/lpt0.txt",
    "docs/com10/lpt10.txt",
    "docs/context/auxiliary.txt",
    "clock/value",
    "conifer/data",
    "prnter/output",
    "nulled/value",
    "dir/name..inside/file",
    "dir/space inside/file",
    "UPPER/lower/MiXeD",
    "123/456/789",
)
for index, value in enumerate(valid_paths):
    assert unicodedata.normalize("NFC", value) == value
    check(
        f"valid-nfc-{index}",
        "ACCEPT",
        lambda value=value: target.verify_entry(target.entry_for(value, b"valid"), b"valid"),
    )

check(
    "callback-order-valid-entry",
    "ACCEPT",
    lambda: target.entry_for("café/Δ.txt", b"x"),
    expected_events=["normalize", "pathlib", "sha1", "sha256"],
)


for index, value in enumerate((b"a", StrSubclass("a"), None, False, 7)):
    reject_path(f"path-exact-type-{index}", value, "PATH_STRING_REQUIRED", [])

base_entry = target.entry_for("dir/file", b"payload")
for replaced in ("bytes", "git_blob_sha1", "path", "sha256"):
    candidate = {StrSubclass(replaced): base_entry[replaced]}
    candidate.update({key: value for key, value in base_entry.items() if key != replaced})
    check(
        f"str-subclass-key-{replaced}",
        "REJECT",
        lambda candidate=candidate: target.canonical_preimage([candidate]),
        expected_error="ENTRY_KEY_STRING_REQUIRED",
    )

hostile_hash_calls = 0
hostile_equality_calls = 0
for replaced in ("bytes", "git_blob_sha1", "path", "sha256"):
    hostile = HostileKey(replaced)
    candidate = {hostile: base_entry[replaced]}
    candidate.update({key: value for key, value in base_entry.items() if key != replaced})
    hostile.hash_calls = hostile.eq_calls = 0
    check(
        f"hostile-key-{replaced}",
        "REJECT",
        lambda candidate=candidate: target.canonical_preimage([candidate]),
        expected_error="ENTRY_KEY_STRING_REQUIRED",
    )
    hostile_hash_calls += hostile.hash_calls
    hostile_equality_calls += hostile.eq_calls
    if hostile.hash_calls or hostile.eq_calls:
        rows[-1]["match"] = False

for index, entry in enumerate((None, (), [], DictSubclass(base_entry))):
    check(
        f"entry-container-type-{index}",
        "REJECT",
        lambda entry=entry: target.canonical_line(entry),
        expected_error="ENTRY_DICT_REQUIRED",
    )

for index, keys in enumerate((
    {},
    {"bytes": 1},
    {**base_entry, "extra": 1},
)):
    check(
        f"entry-key-set-{index}",
        "REJECT",
        lambda keys=keys: target.canonical_line(keys),
        expected_error="ENTRY_KEYS_MISMATCH",
    )

for index, value in enumerate((True, 7.0, IntSubclass(7), "7", None, -1, target._MAX_PAYLOAD_BYTES + 1)):
    candidate = dict(base_entry)
    candidate["bytes"] = value
    expected_error = (
        "BYTE_COUNT_OUT_OF_RANGE"
        if type(value) is int and (value < 0 or value > target._MAX_PAYLOAD_BYTES)
        else "BYTE_COUNT_INTEGER_REQUIRED"
    )
    check(
        f"byte-count-invalid-{index}",
        "REJECT",
        lambda candidate=candidate: target.canonical_line(candidate),
        expected_error=expected_error,
    )

for field, width, error in (
    ("sha256", 64, "SHA256_LOWER_HEX_REQUIRED"),
    ("git_blob_sha1", 40, "GIT_SHA1_LOWER_HEX_REQUIRED"),
):
    for index, value in enumerate((
        b"0" * width,
        StrSubclass("0" * width),
        "A" * width,
        "0" * (width - 1),
        "g" * width,
        None,
    )):
        candidate = dict(base_entry)
        candidate[field] = value
        check(
            f"{field}-invalid-{index}",
            "REJECT",
            lambda candidate=candidate: target.canonical_line(candidate),
            expected_error=error,
        )

for index, value in enumerate((bytearray(b"x"), memoryview(b"x"), "x", BytesSubclass(b"x"), None)):
    check(
        f"raw-exact-type-{index}",
        "REJECT",
        lambda value=value: target.git_blob_sha1(value),
        expected_error="PAYLOAD_BYTES_REQUIRED",
        expected_events=[],
    )


check(
    "entries-container-tuple",
    "REJECT",
    lambda: target.canonical_preimage((base_entry,)),
    expected_error="ENTRIES_LIST_REQUIRED",
)
check(
    "entries-container-empty",
    "REJECT",
    lambda: target.canonical_preimage([]),
    expected_error="ENTRY_COUNT_OUT_OF_RANGE",
)
check(
    "entries-count-too-large",
    "REJECT",
    lambda: target.canonical_preimage([base_entry] * (target._MAX_ENTRIES + 1)),
    expected_error="ENTRY_COUNT_OUT_OF_RANGE",
)
check(
    "duplicate-path",
    "REJECT",
    lambda: target.canonical_preimage([base_entry, dict(base_entry)]),
    expected_error="DUPLICATE_PATH",
)


path_at_limit = "x" * target._MAX_PATH_BYTES
path_over_limit = "x" * (target._MAX_PATH_BYTES + 1)
deep_at_limit = "/".join(["a"] * 512)
deep_over_limit = "/".join(["a"] * 513)
check("path-limit-accept", "ACCEPT", lambda: target.entry_for(path_at_limit, b"x"))
reject_path("path-limit-reject", path_over_limit, "PATH_LENGTH_OUT_OF_RANGE", [])
check("path-deep-limit-accept", "ACCEPT", lambda: target.entry_for(deep_at_limit, b"x"))
reject_path("path-deep-limit-reject", deep_over_limit, "PATH_LENGTH_OUT_OF_RANGE", [])
reject_path("path-one-megabyte-reject", "x" * (1024 * 1024), "PATH_LENGTH_OUT_OF_RANGE", [])

payload_at_limit = b"x" * target._MAX_PAYLOAD_BYTES
payload_over_limit = payload_at_limit + b"x"
check("payload-limit-accept", "ACCEPT", lambda: target.entry_for("large.bin", payload_at_limit))
check(
    "payload-limit-reject-entry-for",
    "REJECT",
    lambda: target.entry_for("large.bin", payload_over_limit),
    expected_error="PAYLOAD_BYTES_OUT_OF_RANGE",
    expected_events=["normalize", "pathlib"],
)
check(
    "payload-limit-reject-direct-hash",
    "REJECT",
    lambda: target.git_blob_sha1(payload_over_limit),
    expected_error="PAYLOAD_BYTES_OUT_OF_RANGE",
    expected_events=[],
)

max_entries = [target.entry_for(f"bulk/{index:04d}", b"x") for index in range(target._MAX_ENTRIES)]
check(
    "entry-count-limit-accept",
    "ACCEPT",
    lambda: len(target.canonical_preimage(max_entries)),
)


stable_entries = [
    target.entry_for("z/é.txt", b"z"),
    target.entry_for("a/数据.json", b"a"),
    target.entry_for("m/😀.bin", b"m"),
]
stable_preimage = target.canonical_preimage(stable_entries)
stable_root = target.root_sha256(stable_entries)
stable_digest = hashlib.sha256(stable_preimage).hexdigest()
if stable_root != stable_digest:
    rows.append({
        "name": "stable-output-self-check",
        "expected": "ACCEPT",
        "actual": "REJECT",
        "detail": "root mismatch",
        "expected_error": None,
        "events": [],
        "expected_events": None,
        "match": False,
    })

fd_after = len(os.listdir("/proc/self/fd")) if fd_before is not None else None
unexpected_event_rows = sum(
    row["expected_events"] is not None and row["events"] != row["expected_events"]
    for row in rows
)
summary = {
    "schema": "project-om.cycle128.mapping-v15.fresh-safety.v1",
    "runtime_id": "/root/cycle128_pr57_safety",
    "target": {
        "head": "32f9acc6dcaff0cb848fc7e28f4b3b1bcc7cd4ac",
        "tree": "45d87346493ef80c62ebe0fb33aafc67415e0748",
        "manifest_blob": "d5b2c22136bc5adee009edec2d3323675b5c189e",
    },
    "unicode": {
        "version": unicodedata.unidata_version,
        "cf_total": len(cf_codepoints),
        "cf_error_counts": cf_error_counts,
    },
    "cases": len(rows),
    "matched": sum(bool(row["match"]) for row in rows),
    "unsafe_accepts": sum(
        row["expected"] == "REJECT" and row["actual"] == "ACCEPT" for row in rows
    ),
    "false_rejects": sum(
        row["expected"] == "ACCEPT" and row["actual"] != "ACCEPT" for row in rows
    ),
    "untyped_errors": sum(row["actual"] == "UNTYPED_ERROR" for row in rows),
    "unexpected_event_rows": unexpected_event_rows,
    "hostile_hash_calls": hostile_hash_calls,
    "hostile_equality_calls": hostile_equality_calls,
    "fd_delta": None if fd_before is None else fd_after - fd_before,
    "stable_preimage_bytes": len(stable_preimage),
    "stable_preimage_sha256": stable_digest,
    "stable_root_sha256": stable_root,
    "rows": rows,
}
encoded = (json.dumps(summary, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
RECEIPT.write_bytes(encoded)
print(json.dumps({
    key: summary[key]
    for key in (
        "cases",
        "matched",
        "unsafe_accepts",
        "false_rejects",
        "untyped_errors",
        "unexpected_event_rows",
        "hostile_hash_calls",
        "hostile_equality_calls",
        "fd_delta",
    )
}, sort_keys=True))
raise SystemExit(0 if summary["matched"] == summary["cases"] else 1)
