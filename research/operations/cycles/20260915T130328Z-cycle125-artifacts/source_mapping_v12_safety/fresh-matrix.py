from __future__ import annotations

import collections
import decimal
import fractions
import hashlib
import importlib.util
import json
import math
import os
import pathlib
import types

TARGET = pathlib.Path("research/operations/cycles/20260915T130328Z-cycle125-artifacts/source_mapping_v12/evidence_root.py")
SPEC = importlib.util.spec_from_file_location("cycle125_mapping_v12", TARGET)
assert SPEC is not None and SPEC.loader is not None
root = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(root)

class StrSubclass(str):
    pass

class IntSubclass(int):
    pass

class BytesSubclass(bytes):
    pass

class HostileKey:
    def __init__(self, target: str):
        self.target = target
    def __hash__(self):
        return hash(self.target)
    def __eq__(self, other):
        raise RuntimeError("hostile key equality invoked")

rows = []
wrong_hash_calls = 0
fd_before = len(os.listdir("/proc/self/fd")) if pathlib.Path("/proc/self/fd").exists() else None

def record(name, action, expected="REJECT"):
    try:
        value = action()
        actual, detail = "ACCEPT", repr(value)[:160]
    except root.EvidenceRootError as exc:
        actual, detail = "REJECT", str(exc)
    except Exception as exc:
        actual, detail = "UNTYPED_ERROR", f"{type(exc).__name__}:{exc}"
    rows.append({"name": name, "expected": expected, "actual": actual,
                 "detail": detail, "match": actual == expected})

base = root.entry_for("safe/a.txt", b"alpha")

# Positive controls and exact deterministic ordering/framing.
record("positive-entry", lambda: root.entry_for("safe/a.txt", b"alpha"), "ACCEPT")
record("positive-verify", lambda: root.verify_entry(base, b"alpha"), "ACCEPT")
record("positive-line-lf", lambda: root.canonical_line(base), "ACCEPT")
for i, path in enumerate(("safe/z.txt", "safe/A.txt", "safe/é.txt", "safe/Ω.txt",
                          "safe/中.txt", "safe/😀.txt")):
    record(f"positive-unicode-{i}", lambda path=path: root.entry_for(path, b"x"), "ACCEPT")
left = root.entry_for("z/item", b"x")
right = root.entry_for("a/item", b"longer")
record("positive-path-order", lambda: root.canonical_preimage([left, right]), "ACCEPT")
record("positive-order-permutation", lambda: (
    root.canonical_preimage([left, right]) == root.canonical_preimage([right, left])
), "ACCEPT")
record("positive-root", lambda: root.root_sha256([left, right]), "ACCEPT")

# Container/count boundaries.
for i, value in enumerate((None, (), {}, set(), collections.UserList(), types.MappingProxyType({}))):
    record(f"container-type-{i}", lambda value=value: root.canonical_preimage(value))
record("empty-entry-list", lambda: root.canonical_preimage([]))
record("entry-count-over-limit", lambda: root.canonical_preimage([base] * 4097))
many = [root.entry_for(f"p/{i:04d}", b"") for i in range(4096)]
record("entry-count-exact-limit", lambda: root.canonical_preimage(many), "ACCEPT")

# Entry container and schema boundaries.
for i, value in enumerate((None, [], (), "x", b"x", collections.UserDict(base),
                           collections.OrderedDict(base), types.MappingProxyType(base))):
    record(f"entry-type-{i}", lambda value=value: root.canonical_preimage([value]))
for key in tuple(base):
    missing = dict(base); missing.pop(key)
    record(f"missing-key-{key}", lambda missing=missing: root.canonical_preimage([missing]))
for i, key in enumerate(("extra", "", 0, False, None)):
    extra = dict(base); extra[key] = 0
    record(f"extra-key-{i}", lambda extra=extra: root.canonical_preimage([extra]))

# Exact-key adversarial cases: semantically equal subclasses must not cross the boundary.
for key in tuple(base):
    candidate = {(StrSubclass(k) if k == key else k): v for k, v in base.items()}
    record(f"key-str-subclass-{key}", lambda candidate=candidate:
           root.canonical_preimage([candidate]))
for key in tuple(base):
    candidate = {k: v for k, v in base.items() if k != key}
    candidate[HostileKey(key)] = base[key]
    record(f"key-hostile-equality-{key}", lambda candidate=candidate:
           root.canonical_preimage([candidate]))

# Path type, Unicode, lexical and alias boundaries.
path_values = (
    None, b"x", bytearray(b"x"), memoryview(b"x"), 0, 1.0, True,
    StrSubclass("safe/a.txt"), "", "/a", "\\a", "a\\b", "a//b",
    "a/./b", "a/../b", "a/", "a\x00b", "e\u0301.txt", "\ud800", "\udfff",
    "a" * 1025,
)
for i, value in enumerate(path_values):
    candidate = dict(base); candidate["path"] = value
    record(f"path-boundary-{i}", lambda candidate=candidate:
           root.canonical_preimage([candidate]))
for i, path in enumerate(("a\nname", "a\rname", "a\tname", ".git/config",
                          "C:/name", "CON", "a.", "a ", "a\u202ename")):
    candidate = dict(base); candidate["path"] = path
    record(f"path-valid-per-declared-contract-{i}", lambda candidate=candidate:
           root.canonical_preimage([candidate]), "ACCEPT")

# Byte count type and scalar bounds.
byte_values = (None, True, False, 1.0, -0.0, float("nan"), float("inf"),
               IntSubclass(5), decimal.Decimal(5), fractions.Fraction(5),
               "5", b"5", bytearray(b"5"), memoryview(b"5"), [], {}, -1,
               16 * 1024 * 1024 + 1, 1 << 4096)
for i, value in enumerate(byte_values):
    candidate = dict(base); candidate["bytes"] = value
    record(f"byte-count-{i}", lambda candidate=candidate:
           root.canonical_preimage([candidate]))
candidate = dict(base); candidate["bytes"] = 16 * 1024 * 1024
record("byte-count-exact-limit", lambda: root.canonical_preimage([candidate]), "ACCEPT")

# Hash identity exact types and forms.
for field, width in (("sha256", 64), ("git_blob_sha1", 40)):
    values = (None, b"0" * width, bytearray(b"0" * width),
              memoryview(b"0" * width), StrSubclass("0" * width),
              "A" * width, "0" * (width - 1), "0" * (width + 1),
              "g" * width, "０" * width, 0, True)
    for i, value in enumerate(values):
        candidate = dict(base); candidate[field] = value
        record(f"{field}-boundary-{i}", lambda candidate=candidate:
               root.canonical_preimage([candidate]))

# Duplicate and exact-body identity attacks.
record("duplicate-path", lambda: root.canonical_preimage([base, dict(base)]))
record("duplicate-path-permuted", lambda: root.canonical_preimage([dict(base), base]))
for i, field in enumerate(("bytes", "sha256", "git_blob_sha1")):
    candidate = dict(base)
    candidate[field] = (candidate[field] + 1 if field == "bytes"
                        else ("0" * len(candidate[field])))
    record(f"identity-mismatch-{i}", lambda candidate=candidate:
           root.verify_entry(candidate, b"alpha"))

# Raw byte exact type checks must precede any hashing.
original_sha1 = root.hashlib.sha1
original_sha256 = root.hashlib.sha256
def counted_sha1(*args, **kwargs):
    global wrong_hash_calls
    wrong_hash_calls += 1
    return original_sha1(*args, **kwargs)
def counted_sha256(*args, **kwargs):
    global wrong_hash_calls
    wrong_hash_calls += 1
    return original_sha256(*args, **kwargs)
root.hashlib.sha1 = counted_sha1
root.hashlib.sha256 = counted_sha256
for i, value in enumerate((None, "x", bytearray(b"x"), memoryview(b"x"),
                           BytesSubclass(b"x"), [], {}, 1, True)):
    record(f"raw-type-entry-{i}", lambda value=value: root.entry_for("safe/x", value))
    record(f"raw-type-verify-{i}", lambda value=value: root.verify_entry(base, value))
root.hashlib.sha1 = original_sha1
root.hashlib.sha256 = original_sha256
record("raw-exact-limit", lambda: root.entry_for("safe/max", b"x" * (16 * 1024 * 1024)),
       "ACCEPT")
record("raw-over-limit", lambda: root.entry_for("safe/over", b"x" * (16 * 1024 * 1024 + 1)))

# Whole-line sorting must not be mistaken for path sorting.
path_preimage = root.canonical_preimage([left, right])
line_preimage = b"".join(sorted((root.canonical_line(left), root.canonical_line(right))))
record("path-vs-whole-line-distinct", lambda: (
    path_preimage != line_preimage and
    hashlib.sha256(path_preimage).digest() != hashlib.sha256(line_preimage).digest()
), "ACCEPT")
record("lexical-json-keys", lambda: list(json.loads(root.canonical_line(base)).keys())
       == ["bytes", "git_blob_sha1", "path", "sha256"], "ACCEPT")
record("single-lf-framing", lambda: root.canonical_line(base).endswith(b"\n")
       and not root.canonical_line(base).endswith(b"\n\n"), "ACCEPT")

summary = {
    "schema": "project-om.cycle125.mapping-v12.fresh-safety.v1",
    "runtime_id": "/root/cycle125_pr54_safety",
    "target_head": "39a7ac30dac1d4c0873a1290ed71d7f7de7c0ae9",
    "target_tree": "171392e8a997770fefb62835c6720b6868e09297",
    "cases": len(rows),
    "matched": sum(r["match"] for r in rows),
    "unsafe_accepts": sum(r["expected"] == "REJECT" and r["actual"] == "ACCEPT" for r in rows),
    "false_rejects": sum(r["expected"] == "ACCEPT" and r["actual"] != "ACCEPT" for r in rows),
    "untyped_errors": sum(r["actual"] == "UNTYPED_ERROR" for r in rows),
    "wrong_type_hash_calls": wrong_hash_calls,
    "fd_delta": None if fd_before is None else len(os.listdir("/proc/self/fd")) - fd_before,
    "rows": rows,
}
print(json.dumps(summary, sort_keys=True, separators=(",", ":")))
raise SystemExit(0 if summary["matched"] == summary["cases"] else 1)
