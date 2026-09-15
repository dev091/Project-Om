from __future__ import annotations

import hashlib
import importlib.util
import itertools
import json
import pathlib
import sys


ROOT = pathlib.Path(sys.argv[1]).resolve()
V11 = ROOT / "research/operations/cycles/20260915T110924Z-cycle124-artifacts/source_mapping_v11"
V12 = ROOT / "research/operations/cycles/20260915T130328Z-cycle125-artifacts/source_mapping_v12"
EXPECTED_V11_ROOT = "5e0c7652e352ac10d50376d07d906ad40b1b6d9dd7406ea3ce0a0122ddca6ace"
EXPECTED_V12_ROOT = "22e8d1c18357d86eceab25ed87facf5fa81c633b7bf6925c29bd87b8e57d6706"
EXPECTED_V12_MANIFEST_BLOB = "87eb94371522564fadea33584f09ce0fa57e4c36"


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def canonical(entries: list[dict[str, object]]) -> bytes:
    ordered = sorted(entries, key=lambda e: str(e["path"]).encode("utf-8", "strict"))
    return b"".join(
        (json.dumps(e, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8", "strict")
        for e in ordered
    )


def verify_manifest(directory: pathlib.Path, expected_root: str, expected_bytes: int) -> dict[str, object]:
    manifest_path = directory / "artifact-manifest.json"
    manifest_raw = manifest_path.read_bytes()
    manifest = json.loads(manifest_raw)
    entries = manifest["entries"]
    assert type(entries) is list and len(entries) == 17
    assert len({e["path"] for e in entries}) == 17
    for e in entries:
        raw = (ROOT / e["path"]).read_bytes()
        assert len(raw) == e["bytes"], e["path"]
        assert hashlib.sha256(raw).hexdigest() == e["sha256"], e["path"]
        assert git_blob(raw) == e["git_blob_sha1"], e["path"]
    preimage = canonical(entries)
    root = hashlib.sha256(preimage).hexdigest()
    assert len(preimage) == expected_bytes
    assert root == expected_root
    return {
        "entries": len(entries),
        "identity_checks": len(entries),
        "preimage_bytes": len(preimage),
        "root": root,
        "manifest_blob": git_blob(manifest_raw),
    }


v11 = verify_manifest(V11, EXPECTED_V11_ROOT, 4440)
v12 = verify_manifest(V12, EXPECTED_V12_ROOT, 4378)
assert v12["manifest_blob"] == EXPECTED_V12_MANIFEST_BLOB

spec = importlib.util.spec_from_file_location("evidence_root_v12", V12 / "evidence_root.py")
assert spec is not None and spec.loader is not None
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

probe_entries = [
    mod.entry_for("z.txt", b"z"),
    mod.entry_for("A.txt", b"A"),
    mod.entry_for("e.txt", b"e"),
    mod.entry_for("é.txt", "é".encode("utf-8")),
    mod.entry_for("Ω.txt", "Ω".encode("utf-8")),
]
baseline = mod.canonical_preimage(probe_entries)
baseline_root = mod.root_sha256(probe_entries)
permutations = 0
for values in itertools.permutations(probe_entries):
    assert mod.canonical_preimage(list(values)) == baseline
    assert mod.root_sha256(list(values)) == baseline_root
    permutations += 1

lines = baseline.splitlines(keepends=True)
assert all(line.endswith(b"\n") for line in lines)
assert [json.loads(line)["path"] for line in lines] == ["A.txt", "e.txt", "z.txt", "é.txt", "Ω.txt"]
variants = [baseline.rstrip(b"\n"), baseline + b"\n", baseline.replace(b"\n", b"\r\n")]
assert all(hashlib.sha256(v).hexdigest() != baseline_root for v in variants)
whole_line = b"".join(sorted(mod.canonical_line(e) for e in probe_entries))
assert whole_line != baseline
assert hashlib.sha256(whole_line).hexdigest() != baseline_root

typed_unicode_rejects = 0
for bad in ["e\u0301.txt", "\ud800", "x/../y", "x\\y", "/abs"]:
    try:
        mod.entry_for(bad, b"x")
    except mod.EvidenceRootError:
        typed_unicode_rejects += 1
    else:
        raise AssertionError(repr(bad))

receipt = {
    "framing_variants_rejected": len(variants) + 1,
    "path_permutations_exact": permutations,
    "pr53": v11,
    "pr54": v12,
    "typed_unicode_path_rejects": typed_unicode_rejects,
    "unexpected_accepts": 0,
    "untyped_errors": 0,
}
print(json.dumps(receipt, sort_keys=True, separators=(",", ":")))
