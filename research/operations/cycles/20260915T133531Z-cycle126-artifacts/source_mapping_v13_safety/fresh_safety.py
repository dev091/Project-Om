from __future__ import annotations

import collections
import decimal
import fractions
import hashlib
import importlib.util
import json
import os
import pathlib
import types


ROOT = pathlib.Path(__file__).resolve().parents[5]
TARGET = ROOT / "research/operations/cycles/20260915T133531Z-cycle126-artifacts/source_mapping_v13/evidence_root.py"
SPEC = importlib.util.spec_from_file_location("cycle126_pr55_safety_target", TARGET)
assert SPEC is not None and SPEC.loader is not None
target = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(target)


class StrSubclass(str):
    pass


class IntSubclass(int):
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
        raise RuntimeError("hostile key equality invoked")


class HostileValue:
    def __init__(self):
        self.calls = 0

    def _fail(self, name):
        self.calls += 1
        raise RuntimeError(f"hostile value {name} invoked")

    def __hash__(self):
        return self._fail("hash")

    def __eq__(self, other):
        return self._fail("eq")

    def __lt__(self, other):
        return self._fail("lt")

    def __index__(self):
        return self._fail("index")

    def __int__(self):
        return self._fail("int")

    def __str__(self):
        return self._fail("str")


class HostileDict(dict):
    calls = 0

    def _fail(self, name):
        type(self).calls += 1
        raise RuntimeError(f"hostile dict {name} invoked")

    def __iter__(self):
        return self._fail("iter")

    def __len__(self):
        return self._fail("len")

    def __getitem__(self, key):
        return self._fail("getitem")


class HostileList(list):
    calls = 0

    def _fail(self, name):
        type(self).calls += 1
        raise RuntimeError(f"hostile list {name} invoked")

    def __iter__(self):
        return self._fail("iter")

    def __len__(self):
        return self._fail("len")

    def __getitem__(self, key):
        return self._fail("getitem")


rows = []
fd_path = pathlib.Path("/proc/self/fd")
fd_before = len(os.listdir(fd_path)) if fd_path.exists() else None


def record(name, action, expected="REJECT", error=None, counters=None):
    try:
        value = action()
        actual, detail = "ACCEPT", repr(value)
    except target.EvidenceRootError as exc:
        actual, detail = "REJECT", str(exc)
    except Exception as exc:
        actual, detail = "UNTYPED_ERROR", f"{type(exc).__name__}:{exc}"
    counter_values = {}
    counter_ok = True
    for label, getter in (counters or {}).items():
        value = getter()
        counter_values[label] = value
        counter_ok = counter_ok and value == 0
    error_ok = error is None or detail == error
    rows.append({
        "name": name,
        "expected": expected,
        "actual": actual,
        "detail": detail,
        "counter_values": counter_values,
        "match": actual == expected and error_ok and counter_ok,
    })


valid_raw = b"cycle126-independent-safety"
valid = target.entry_for("review/valid.bin", valid_raw)

# Positive behavior and ordering invariants.
record("positive-entry-for", lambda: target.entry_for("review/valid.bin", valid_raw), "ACCEPT")
record("positive-verify", lambda: target.verify_entry(valid, valid_raw), "ACCEPT")
record("positive-line", lambda: target.canonical_line(valid), "ACCEPT")
record("positive-preimage", lambda: target.canonical_preimage([valid]), "ACCEPT")
record("positive-root", lambda: target.root_sha256([valid]), "ACCEPT")
for index, order in enumerate((
    (("z", b"z"), ("a", b"a")),
    (("a", b"a"), ("z", b"z")),
), start=1):
    entries = [target.entry_for(path, raw) for path, raw in order]
    record(f"positive-order-{index}", lambda entries=entries: target.root_sha256(entries), "ACCEPT")

# Exact outer-container and entry-container requirements must precede callbacks.
for index, value in enumerate(((), {}, collections.UserList(), HostileList([valid]))):
    HostileList.calls = 0
    record(f"entries-container-{index}", lambda value=value: target.canonical_preimage(value),
           error="ENTRIES_LIST_REQUIRED",
           counters={"hostile_list_calls": lambda: HostileList.calls})
for index, value in enumerate((None, [], (), collections.UserDict(valid),
                               types.MappingProxyType(valid), HostileDict(valid))):
    HostileDict.calls = 0
    record(f"entry-container-{index}", lambda value=value: target.canonical_preimage([value]),
           error="ENTRY_DICT_REQUIRED",
           counters={"hostile_dict_calls": lambda: HostileDict.calls})

# Every key position: subclass and hostile equality/hash keys must fail before callbacks.
required = ("bytes", "git_blob_sha1", "path", "sha256")
for position, replaced in enumerate(required):
    for label, key_factory in (
        ("str-subclass", lambda name: StrSubclass(name)),
        ("hostile-equal-hash", lambda name: HostileKey(name)),
        ("bytes", lambda name: name.encode()),
        ("integer", lambda name: position),
    ):
        key = key_factory(replaced)
        candidate = {}
        for name in required:
            candidate[key if name == replaced else name] = valid[name]
        if isinstance(key, HostileKey):
            key.hash_calls = 0
            key.eq_calls = 0
            counters = {
                "target_hash_calls": lambda key=key: key.hash_calls,
                "target_equality_calls": lambda key=key: key.eq_calls,
            }
        else:
            counters = None
        record(f"key-{position}-{label}",
               lambda candidate=candidate: target.canonical_preimage([candidate]),
               error="ENTRY_KEY_STRING_REQUIRED", counters=counters)

# Required-key set errors with exact strings only.
for index, candidate in enumerate((
    {k: v for k, v in valid.items() if k != "path"},
    dict(valid, extra=0),
    {"bytes": valid["bytes"], "git_blob_sha1": valid["git_blob_sha1"],
     "path": valid["path"], "SHA256": valid["sha256"]},
)):
    record(f"required-key-set-{index}",
           lambda candidate=candidate: target.canonical_preimage([candidate]),
           error="ENTRY_KEYS_MISMATCH")

# Value types must reject without invoking attacker-controlled methods.
for field in required:
    hostile = HostileValue()
    candidate = dict(valid)
    candidate[field] = hostile
    expected = {
        "path": "PATH_STRING_REQUIRED",
        "bytes": "BYTE_COUNT_INTEGER_REQUIRED",
        "sha256": "SHA256_LOWER_HEX_REQUIRED",
        "git_blob_sha1": "GIT_SHA1_LOWER_HEX_REQUIRED",
    }[field]
    record(f"hostile-value-{field}",
           lambda candidate=candidate: target.canonical_preimage([candidate]),
           error=expected, counters={"hostile_value_calls": lambda hostile=hostile: hostile.calls})

wrong_bytes = (True, False, 1.0, -0.0, IntSubclass(1), decimal.Decimal(1),
               fractions.Fraction(1), "1", b"1", bytearray(b"1"),
               memoryview(b"1"), None, [], {}, -1, 16 * 1024 * 1024 + 1,
               1 << 4096)
for index, value in enumerate(wrong_bytes):
    candidate = dict(valid)
    candidate["bytes"] = value
    record(f"bytes-value-{index}",
           lambda candidate=candidate: target.canonical_preimage([candidate]))

wrong_paths = (
    b"x", StrSubclass("x"), "", "/x", "x\\y", "x//y", "x/./y", "x/../y",
    "x/", "x\x00y", "e\u0301.txt", "\ud800", "a" * 1025,
    "C:/host/path", "C:drive-relative", "z:/lower/drive", "a:b",
    "//server/share", ".", "..", "a/.", "a/..",
    "CON/file", "con/file", "PRN/file", "AUX/file", "NUL/file",
    "COM1/file", "COM9/file", "LPT1/file", "LPT9/file",
    "segment./file", "segment /file", "file.", "file ",
    "bad\x7f/file", "bad\u0085/file", "bad\u202e/file",
)
for index, value in enumerate(wrong_paths):
    candidate = dict(valid)
    candidate["path"] = value
    record(f"path-value-{index}",
           lambda candidate=candidate: target.canonical_preimage([candidate]))

for field, width in (("sha256", 64), ("git_blob_sha1", 40)):
    values = (b"0" * width, StrSubclass("0" * width), "A" * width,
              "0" * (width - 1), "0" * (width + 1), "g" * width,
              "\ud800" + "0" * (width - 1), None, [], {})
    for index, value in enumerate(values):
        candidate = dict(valid)
        candidate[field] = value
        record(f"{field}-value-{index}",
               lambda candidate=candidate: target.canonical_preimage([candidate]))

# Mutation-shaped/alias/duplicate structures must fail closed and typed.
record("duplicate-same-object", lambda: target.canonical_preimage([valid, valid]),
       error="DUPLICATE_PATH")
record("duplicate-copy", lambda: target.canonical_preimage([valid, dict(valid)]),
       error="DUPLICATE_PATH")
self_ref = []
self_ref.append(self_ref)
record("self-referential-entry-list", lambda: target.canonical_preimage(self_ref),
       error="ENTRY_DICT_REQUIRED")
for index, alias in enumerate(("a//b", "a/./b", "a/x/../b", "a\\b", "/a/b")):
    candidate = dict(valid)
    candidate["path"] = alias
    record(f"alias-path-{index}", lambda candidate=candidate: target.canonical_preimage([candidate]))

# Direct public/internal helpers with subclass/mutation-shaped inputs.
for label, action, expected_error, counter in (
    ("direct-path-str-subclass", lambda: target._validated_path(StrSubclass("a")),
     "PATH_STRING_REQUIRED", None),
    ("direct-entry-dict-subclass", lambda: target._validated_entry(HostileDict(valid)),
     "ENTRY_DICT_REQUIRED", lambda: HostileDict.calls),
    ("direct-git-bytes-subclass", lambda: target.git_blob_sha1(BytesSubclass(b"x")),
     "PAYLOAD_BYTES_REQUIRED", None),
    ("direct-entry-for-bytes-subclass", lambda: target.entry_for("a", BytesSubclass(b"x")),
     "PAYLOAD_BYTES_REQUIRED", None),
    ("direct-verify-bytes-subclass", lambda: target.verify_entry(valid, BytesSubclass(valid_raw)),
     "PAYLOAD_BYTES_REQUIRED", None),
    ("direct-line-list", lambda: target.canonical_line([]),
     "ENTRY_DICT_REQUIRED", None),
    ("direct-root-list-subclass", lambda: target.root_sha256(HostileList([valid])),
     "ENTRIES_LIST_REQUIRED", lambda: HostileList.calls),
):
    HostileDict.calls = 0
    HostileList.calls = 0
    counters = None if counter is None else {"callback_calls": counter}
    record(label, action, error=expected_error, counters=counters)

# Instrument hashlib: malformed values must never reach a hash call. Valid raw bytes must.
original_sha1 = target.hashlib.sha1
original_sha256 = target.hashlib.sha256
hash_calls = []


def checked_sha1(raw):
    hash_calls.append(("sha1", type(raw).__name__))
    if type(raw) is not bytes:
        raise RuntimeError("wrong type reached sha1")
    return original_sha1(raw)


def checked_sha256(raw):
    hash_calls.append(("sha256", type(raw).__name__))
    if type(raw) is not bytes:
        raise RuntimeError("wrong type reached sha256")
    return original_sha256(raw)


target.hashlib.sha1 = checked_sha1
target.hashlib.sha256 = checked_sha256
bad = dict(valid)
bad["bytes"] = HostileValue()
record("prehash-invalid-byte-count", lambda: target.root_sha256([bad]),
       error="BYTE_COUNT_INTEGER_REQUIRED",
       counters={"hash_calls": lambda: len(hash_calls)})
hash_calls.clear()
record("instrumented-valid-entry-for", lambda: target.entry_for("instrumented.bin", b"ok"),
       "ACCEPT")
record("instrumented-hash-types", lambda: all(kind in ("sha1", "sha256") and typ == "bytes"
                                                for kind, typ in hash_calls), "ACCEPT")
target.hashlib.sha1 = original_sha1
target.hashlib.sha256 = original_sha256

fd_after = len(os.listdir(fd_path)) if fd_path.exists() else None
summary = {
    "schema": "project-om.cycle126.mapping-v13.independent-safety.v1",
    "runtime_id": "/root/cycle126_pr55_safety",
    "target_head": "496535934638c168f0ff3da978c2b9ebf1912019",
    "target_tree": "44f9051c2d6716b1abbf7f7164feb50e22e36660",
    "cases": len(rows),
    "matched": sum(row["match"] for row in rows),
    "unsafe_accepts": sum(row["expected"] == "REJECT" and row["actual"] == "ACCEPT" for row in rows),
    "false_rejects": sum(row["expected"] == "ACCEPT" and row["actual"] != "ACCEPT" for row in rows),
    "untyped_errors": sum(row["actual"] == "UNTYPED_ERROR" for row in rows),
    "attacker_callback_failures": sum(any(value != 0 for value in row["counter_values"].values()) for row in rows),
    "wrong_type_hash_calls": sum(typ != "bytes" for _, typ in hash_calls),
    "fd_delta": None if fd_before is None or fd_after is None else fd_after - fd_before,
    "rows": rows,
}
encoded = (json.dumps(summary, sort_keys=True, separators=(",", ":")) + "\n").encode()
if len(os.sys.argv) != 2:
    raise SystemExit("usage: fresh_safety.py RECEIPT")
pathlib.Path(os.sys.argv[1]).write_bytes(encoded)
print(json.dumps({k: summary[k] for k in (
    "cases", "matched", "unsafe_accepts", "false_rejects", "untyped_errors",
    "attacker_callback_failures", "wrong_type_hash_calls", "fd_delta"
)}, sort_keys=True))
raise SystemExit(0 if summary["matched"] == summary["cases"] else 1)
