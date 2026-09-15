from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import pathlib
import sys
import unicodedata


ROOT = pathlib.Path(__file__).resolve().parent
TARGET = ROOT / "research/operations/cycles/20260915T141011Z-cycle127-artifacts/source_mapping_v14/evidence_root.py"
SPEC = importlib.util.spec_from_file_location("cycle127_pr56_v14", TARGET)
assert SPEC is not None and SPEC.loader is not None
target = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(target)


class StrSubclass(str):
    pass


class IntSubclass(int):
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
callback_total = 0
wrong_type_hash_calls = 0


def record(name: str, action, expected: str, expected_error: str | None = None,
           callback_count: int = 0) -> None:
    global callback_total
    callback_total += callback_count
    try:
        value = action()
        actual = "ACCEPT"
        detail = repr(value)
    except target.EvidenceRootError as exc:
        actual = "REJECT"
        detail = str(exc)
    except Exception as exc:
        actual = "UNTYPED_ERROR"
        detail = f"{type(exc).__name__}:{exc}"
    match = actual == expected
    if expected_error is not None:
        match = match and detail == expected_error
    if callback_count:
        match = False
    rows.append({
        "name": name,
        "expected": expected,
        "actual": actual,
        "detail": detail,
        "expected_error": expected_error,
        "prevalidation_callbacks": callback_count,
        "match": match,
    })


def reject_path(name: str, path: object, error: str | None = None) -> None:
    record(name, lambda: target.entry_for(path, b"x"), "REJECT", error)


for index, value in enumerate((
    "C:/host/path", "C:relative", "z:/lower", "z:relative",
    "a:b", "dir/a:b", "scheme://host", "one:two:three",
)):
    reject_path(f"colon-{index}", value, "PATH_COLON_FORBIDDEN")

devices = sorted(target._WINDOWS_DEVICE_BASENAMES)
for device in devices:
    reject_path(f"device-base-{device}", f"dir/{device}/file", "PATH_WINDOWS_DEVICE_NAME_FORBIDDEN")
    reject_path(f"device-extension-{device}", f"dir/{device.lower()}.txt", "PATH_WINDOWS_DEVICE_NAME_FORBIDDEN")

for index, value in enumerate((
    "segment./file", "segment /file", "file.", "file ",
    "dir/child./leaf", "dir/child /leaf", "a./b./c", "a /b /c",
)):
    reject_path(f"segment-suffix-{index}", value, "PATH_TRAILING_DOT_OR_SPACE_FORBIDDEN")

for codepoint in (0x00, 0x01, 0x1F, 0x7F, 0x80, 0x85, 0x9F):
    reject_path(f"control-U+{codepoint:04X}", f"bad{chr(codepoint)}/file", "PATH_CONTROL_CHARACTER_FORBIDDEN")

for character in sorted(target._BIDI_CONTROLS):
    reject_path(f"bidi-U+{ord(character):04X}", f"bad{character}/file", "PATH_BIDI_CONTROL_FORBIDDEN")

# Invisible Unicode format controls outside the v14 bidi allowlist are unsafe
# in repository authority identifiers because visually identical paths remain
# distinct while surviving NFC.
format_controls = (
    0x00AD, 0x0600, 0x0601, 0x0602, 0x0603, 0x0604, 0x0605, 0x06DD,
    0x070F, 0x180E, 0x200B, 0x200C, 0x200D, 0x2060, 0x2061, 0x2062,
    0x2063, 0x2064, 0x206A, 0x206B, 0x206C, 0x206D, 0x206E, 0x206F,
    0xFEFF, 0xFFF9, 0xFFFA, 0xFFFB,
)
for codepoint in format_controls:
    character = chr(codepoint)
    assert unicodedata.category(character) == "Cf"
    reject_path(f"format-U+{codepoint:04X}", f"bad{character}/file")

for index, value in enumerate((
    "cafe\u0301/file", "A\u030A/file", "o\u0308/file", "n\u0303/file",
    "e\u0301.txt",
)):
    reject_path(f"non-nfc-{index}", value, "PATH_NFC_REQUIRED")

# The stated contract requires raw separator/relative-form classification to
# precede PurePosixPath. A tracker exposes any premature canonicalizer call.
separator_cases = (
    "", "/absolute", "dir\\file", "dir\\..\\file", "dir//file",
    "dir/./file", "dir/../file", "dir/", "./file", "../file",
    "dir///file", "dir/sub/../../file",
)
original_pure_path = target.pathlib.PurePosixPath
for index, value in enumerate(separator_cases):
    calls: list[str] = []

    def tracked(raw, _calls=calls):
        _calls.append(raw)
        return original_pure_path(raw)

    target.pathlib.PurePosixPath = tracked
    try:
        before = len(calls)
        try:
            target.entry_for(value, b"x")
            actual, detail = "ACCEPT", "accepted"
        except target.EvidenceRootError as exc:
            actual, detail = "REJECT", str(exc)
        except Exception as exc:
            actual, detail = "UNTYPED_ERROR", f"{type(exc).__name__}:{exc}"
        callback_count = len(calls) - before
        callback_total += callback_count
        rows.append({
            "name": f"separator-precanonical-{index}",
            "expected": "REJECT",
            "actual": actual,
            "detail": detail,
            "expected_error": None,
            "prevalidation_callbacks": callback_count,
            "match": actual == "REJECT" and callback_count == 0,
        })
    finally:
        target.pathlib.PurePosixPath = original_pure_path

valid_paths = (
    "a", "a.txt", "dir/file", "dir.with.dot/file-name_1.json",
    "research/数据/δοκιμή.json", "evidence/café/Δelta.txt",
    "artifacts/😀/result.bin", "docs/com10/lpt10.txt",
    "docs/context/auxiliary.txt", "clock/value", "conifer/data",
    "prnter/output", "nulled/value", "dir/name..inside/file",
    "dir/space inside/file", "UPPER/lower/MiXeD", "123/456/789",
    "docs/COM0/LPT0", "docs/COM10/LPT10", "x" * 1024,
)
for index, value in enumerate(valid_paths):
    record(f"valid-{index}", lambda value=value: target.verify_entry(
        target.entry_for(value, b"valid"), b"valid"), "ACCEPT")

for index, value in enumerate((b"x", bytearray(b"x"), memoryview(b"x"), 1,
                               None, StrSubclass("a"))):
    reject_path(f"path-type-{index}", value, "PATH_STRING_REQUIRED")

base = target.entry_for("dir/file", b"payload")
for replaced in ("bytes", "git_blob_sha1", "path", "sha256"):
    candidate = {StrSubclass(replaced): base[replaced]}
    candidate.update({k: v for k, v in base.items() if k != replaced})
    record(f"str-subclass-key-{replaced}",
           lambda candidate=candidate: target.canonical_preimage([candidate]),
           "REJECT", "ENTRY_KEY_STRING_REQUIRED")

for replaced in ("bytes", "git_blob_sha1", "path", "sha256"):
    hostile = HostileKey(replaced)
    candidate = {hostile: base[replaced]}
    candidate.update({k: v for k, v in base.items() if k != replaced})
    hostile.hash_calls = hostile.eq_calls = 0
    record(f"hostile-key-{replaced}",
           lambda candidate=candidate: target.canonical_preimage([candidate]),
           "REJECT", "ENTRY_KEY_STRING_REQUIRED")
    callback_total += hostile.hash_calls + hostile.eq_calls
    rows[-1]["hostile_hash_calls"] = hostile.hash_calls
    rows[-1]["hostile_equality_calls"] = hostile.eq_calls
    if hostile.hash_calls or hostile.eq_calls:
        rows[-1]["match"] = False

for index, value in enumerate((True, 7.0, IntSubclass(7), -1, 1 << 4096)):
    candidate = dict(base)
    candidate["bytes"] = value
    record(f"byte-type-{index}",
           lambda candidate=candidate: target.canonical_preimage([candidate]),
           "REJECT")

for name, values in (
    ("sha256", (b"0" * 64, StrSubclass("0" * 64), "A" * 64, "0" * 63)),
    ("git_blob_sha1", (b"0" * 40, StrSubclass("0" * 40), "A" * 40, "0" * 39)),
):
    for index, value in enumerate(values):
        candidate = dict(base)
        candidate[name] = value
        record(f"hash-type-{name}-{index}",
               lambda candidate=candidate: target.canonical_preimage([candidate]),
               "REJECT")

for index, value in enumerate((bytearray(b"x"), memoryview(b"x"), "x")):
    before = wrong_type_hash_calls
    try:
        target.git_blob_sha1(value)
    except target.EvidenceRootError:
        pass
    except Exception:
        wrong_type_hash_calls += 1
    record(f"raw-hash-type-{index}", lambda value=value: target.git_blob_sha1(value),
           "REJECT", "PAYLOAD_BYTES_REQUIRED")

fd_after = len(os.listdir("/proc/self/fd")) if fd_before is not None else None
summary = {
    "schema": "project-om.cycle127.mapping-v14.safety-recovery.v1",
    "runtime_id": "/root/cycle127_pr56_safety_recovery",
    "target": {
        "head": "f768a39c4a12ffb1e8f7f05a6d77c0158ab20cfd",
        "tree": "d98cd424b925f3830664f17e48ed4db6600ec32a",
        "manifest_blob": "edda906ffe56fe83fcb8473e61a78c67e720da2b",
        "payload_root_sha256": "80423a0868f4e394eb5d7348c18c1edec31eaa04ce18b70b491321921735796e",
    },
    "cases": len(rows),
    "matched": sum(bool(row["match"]) for row in rows),
    "unsafe_accepts": sum(row["expected"] == "REJECT" and row["actual"] == "ACCEPT" for row in rows),
    "false_rejects": sum(row["expected"] == "ACCEPT" and row["actual"] != "ACCEPT" for row in rows),
    "untyped_errors": sum(row["actual"] == "UNTYPED_ERROR" for row in rows),
    "prevalidation_callbacks": callback_total,
    "wrong_type_hash_calls": wrong_type_hash_calls,
    "fd_delta": None if fd_before is None else fd_after - fd_before,
    "rows": rows,
}
encoded = (json.dumps(summary, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":")) + "\n").encode("utf-8")
if len(sys.argv) != 2:
    raise SystemExit("usage: fresh_safety_recovery.py RECEIPT")
pathlib.Path(sys.argv[1]).write_bytes(encoded)
print(json.dumps({key: summary[key] for key in (
    "cases", "matched", "unsafe_accepts", "false_rejects", "untyped_errors",
    "prevalidation_callbacks", "wrong_type_hash_calls", "fd_delta",
)}, sort_keys=True))
raise SystemExit(0 if summary["matched"] == summary["cases"] else 1)
