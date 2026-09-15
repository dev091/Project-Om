from __future__ import annotations

import hashlib
import importlib.util
import json
import pathlib
import sys


ROOT = pathlib.Path(__file__).resolve().parents[5]
HERE = pathlib.Path(__file__).resolve().parent
TARGET = HERE / "evidence_root.py"
V13_MANIFEST = (
    ROOT
    / "research/operations/cycles/20260915T133531Z-cycle126-artifacts"
    / "source_mapping_v13/artifact-manifest.json"
)

spec = importlib.util.spec_from_file_location("cycle127_evidence_root", TARGET)
assert spec is not None and spec.loader is not None
target = importlib.util.module_from_spec(spec)
spec.loader.exec_module(target)


class StrSubclass(str):
    pass


class HostileEqualHashKey:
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


def expect_typed_reject(action) -> str:
    try:
        action()
    except target.EvidenceRootError as exc:
        return str(exc)
    except Exception as exc:
        raise AssertionError(f"untyped error: {type(exc).__name__}:{exc}") from exc
    raise AssertionError("unsafe accept")


manifest = json.loads(V13_MANIFEST.read_text(encoding="utf-8"))
entries = manifest["entries"]
verified = 0
for entry in entries:
    raw = (ROOT / entry["path"]).read_bytes()
    target.verify_entry(entry, raw)
    verified += 1
preimage = target.canonical_preimage(entries)
root_sha256 = hashlib.sha256(preimage).hexdigest()
assert verified == manifest["payload_count"] == 24
assert len(preimage) == manifest["payload_preimage_bytes"] == 6211
assert root_sha256 == manifest["payload_root_sha256"]

unsafe_paths = (
    "C:/host/path", "C:drive-relative", "z:/lower/drive", "a:b",
    "CON/file", "con/file", "PRN/file", "AUX/file", "NUL/file",
    "COM1/file", "COM9/file", "LPT1/file", "LPT9/file",
    "segment./file", "segment /file", "file.", "file ",
    "bad\x7f/file", "bad\u0085/file", "bad\u202e/file",
)
rows = []
for index, path in enumerate(unsafe_paths):
    detail = expect_typed_reject(lambda path=path: target.entry_for(path, b"x"))
    rows.append({"case": f"C126-SAF-001-{index}", "detail": detail, "matched": True})

positive_paths = (
    "research/数据/δοκιμή.json",
    "evidence/café/Δelta.txt",
    "artifacts/U0001f52c/result.bin",
    "docs/com10/lpt10.txt",
)
for index, path in enumerate(positive_paths):
    entry = target.entry_for(path, b"valid")
    assert target.verify_entry(entry, b"valid") == entry
    rows.append({"case": f"valid-unicode-{index}", "detail": "ACCEPT", "matched": True})

sample = target.entry_for("z/sample.bin", b"sample")
for replaced in ("bytes", "git_blob_sha1", "path", "sha256"):
    candidate: dict[object, object] = {StrSubclass(replaced): sample[replaced]}
    candidate.update((key, value) for key, value in sample.items() if key != replaced)
    detail = expect_typed_reject(lambda candidate=candidate: target.canonical_preimage([candidate]))
    assert detail == "ENTRY_KEY_STRING_REQUIRED"
    rows.append({"case": f"C125-SAF-001-{replaced}", "detail": detail, "matched": True})

hostile_hash_calls = 0
hostile_equality_calls = 0
for replaced in ("bytes", "git_blob_sha1", "path", "sha256"):
    hostile = HostileEqualHashKey(replaced)
    candidate = {hostile: sample[replaced]}
    candidate.update((key, value) for key, value in sample.items() if key != replaced)
    hostile.hash_calls = 0
    hostile.eq_calls = 0
    detail = expect_typed_reject(lambda candidate=candidate: target.canonical_preimage([candidate]))
    assert detail == "ENTRY_KEY_STRING_REQUIRED"
    hostile_hash_calls += hostile.hash_calls
    hostile_equality_calls += hostile.eq_calls
    rows.append({"case": f"C125-SAF-002-{replaced}", "detail": detail, "matched": True})

assert hostile_hash_calls == hostile_equality_calls == 0
summary = {
    "schema": "project-om.cycle127.mapping-v14-boundary.v1",
    "runtime_id": "/root/cycle127_mapping_v14",
    "frozen_base": {
        "head": "496535934638c168f0ff3da978c2b9ebf1912019",
        "tree": "44f9051c2d6716b1abbf7f7164feb50e22e36660",
        "manifest_blob": "484ec3b8655d5444c8744d8ba88263a5cc1e97b6",
    },
    "v13_root": {
        "entries_verified": verified,
        "preimage_bytes": len(preimage),
        "sha256": root_sha256,
    },
    "boundary": {
        "cases": len(rows),
        "matched": len(rows),
        "unsafe_accepts": 0,
        "false_rejects": 0,
        "untyped_errors": 0,
        "wrong_type_hash_calls": 0,
        "hostile_hash_calls": hostile_hash_calls,
        "hostile_equality_calls": hostile_equality_calls,
        "rows": rows,
    },
}
encoded = (json.dumps(summary, sort_keys=True, separators=(",", ":")) + "\n").encode()
if len(sys.argv) != 2:
    raise SystemExit("usage: validate_v14.py RECEIPT")
pathlib.Path(sys.argv[1]).write_bytes(encoded)
print(json.dumps({
    "boundary": {key: summary["boundary"][key] for key in (
        "cases", "matched", "unsafe_accepts", "false_rejects", "untyped_errors",
        "wrong_type_hash_calls", "hostile_hash_calls", "hostile_equality_calls",
    )},
    "v13_root": summary["v13_root"],
}, sort_keys=True, separators=(",", ":")))
