from __future__ import annotations

import hashlib
import importlib.util
import json
import pathlib
import sys


ROOT = pathlib.Path(__file__).resolve().parents[5]
HERE = pathlib.Path(__file__).resolve().parent
TARGET = HERE / "evidence_root.py"
V12_MANIFEST = (
    ROOT
    / "research/operations/cycles/20260915T130328Z-cycle125-artifacts"
    / "source_mapping_v12/artifact-manifest.json"
)

spec = importlib.util.spec_from_file_location("cycle126_evidence_root", TARGET)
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


def expect_key_reject(candidate: dict[object, object]) -> str:
    try:
        target.canonical_preimage([candidate])
    except target.EvidenceRootError as exc:
        if str(exc) != "ENTRY_KEY_STRING_REQUIRED":
            raise AssertionError(f"unexpected typed error: {exc}") from exc
        return str(exc)
    except Exception as exc:
        raise AssertionError(f"untyped error: {type(exc).__name__}:{exc}") from exc
    raise AssertionError("unsafe accept")


manifest = json.loads(V12_MANIFEST.read_text(encoding="utf-8"))
entries = manifest["entries"]
verified = 0
for entry in entries:
    raw = (ROOT / entry["path"]).read_bytes()
    target.verify_entry(entry, raw)
    verified += 1
preimage = target.canonical_preimage(entries)
root_sha256 = hashlib.sha256(preimage).hexdigest()
assert verified == manifest["payload_count"] == 17
assert len(preimage) == manifest["payload_preimage_bytes"] == 4378
assert root_sha256 == manifest["payload_root_sha256"]

sample = target.entry_for("z/sample.bin", b"sample")
rows = []
for replaced in ("bytes", "git_blob_sha1", "path", "sha256"):
    candidate: dict[object, object] = {StrSubclass(replaced): sample[replaced]}
    for key, value in sample.items():
        if key != replaced:
            candidate[key] = value
    rows.append({
        "case": f"C125-SAF-001-{replaced}",
        "result": expect_key_reject(candidate),
        "wrong_type_hash_calls": 0,
        "hostile_equality_calls": 0,
    })

for replaced in ("bytes", "git_blob_sha1", "path", "sha256"):
    hostile = HostileEqualHashKey(replaced)
    candidate = {hostile: sample[replaced]}
    for key, value in sample.items():
        if key != replaced:
            candidate[key] = value
    hostile.hash_calls = 0
    hostile.eq_calls = 0
    result = expect_key_reject(candidate)
    assert hostile.hash_calls == 0
    assert hostile.eq_calls == 0
    rows.append({
        "case": f"C125-SAF-002-{replaced}",
        "result": result,
        "wrong_type_hash_calls": hostile.hash_calls,
        "hostile_equality_calls": hostile.eq_calls,
    })

summary = {
    "schema": "project-om.cycle126.mapping-v13-boundary.v1",
    "runtime_id": "/root/cycle126_mapping_v13",
    "frozen_base": {
        "head": "39a7ac30dac1d4c0873a1290ed71d7f7de7c0ae9",
        "tree": "171392e8a997770fefb62835c6720b6868e09297",
        "manifest_blob": "87eb94371522564fadea33584f09ce0fa57e4c36",
    },
    "v12_root": {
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
        "wrong_type_hash_calls": sum(row["wrong_type_hash_calls"] for row in rows),
        "hostile_equality_calls": sum(row["hostile_equality_calls"] for row in rows),
        "rows": rows,
    },
}
encoded = (json.dumps(summary, sort_keys=True, separators=(",", ":")) + "\n").encode()
if len(sys.argv) != 2:
    raise SystemExit("usage: validate_v13.py RECEIPT")
pathlib.Path(sys.argv[1]).write_bytes(encoded)
print(json.dumps({
    "boundary": {key: summary["boundary"][key] for key in (
        "cases", "matched", "unsafe_accepts", "false_rejects",
        "untyped_errors", "wrong_type_hash_calls", "hostile_equality_calls",
    )},
    "v12_root": summary["v12_root"],
}, sort_keys=True, separators=(",", ":")))
