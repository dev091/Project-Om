from __future__ import annotations

import copy
import hashlib
import json
import os
import pathlib
import sys
from typing import Any, Callable

ROOT = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from src.council import source_mapping as target

ART = ROOT / "research/operations/cycles/20260915T055505Z-cycle119-artifacts/source_mapping_v7"
OLD = ROOT / "research/operations/cycles/20260914T215606Z-cycle111-artifacts/source_mapping"
TARGET_HEAD = "85e3e8a394c23c7c1af77609e3a9d97614394731"
TARGET_TREE = "a56e7f61fb740b211b464d5fcb431e3d65183ce9"
PAYLOAD_COMMIT = "3b0246eabad5579c5c7953a545bbbe80d10264ec"
PAYLOAD_TREE = "ba533396517350e82edcccfaaa12030493ebb16b"
TARGET_MANIFEST_BLOB = "f5bbf647f8d88046fa183d273dcb768dba82eb00"
TARGET_SOURCE_BLOB = "3731ee8e85860c922b66107e0f83fbe474ff2e4e"
MAPPING = (ART / "shared-key-mapping.v7.json").read_bytes()
WATER = (OLD / "water-reference.snapshot.json").read_bytes()
RIGHTS = (OLD / "source-rights-ledger.snapshot.json").read_bytes()
ENVELOPE = (ROOT / "research/operations/cycles/20260914T024049Z-cycle93-artifacts/archive_free_remediation/envelope.json").read_bytes()


class BytesSubclass(bytes):
    pass


class IntSubclass(int):
    pass


def encode(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":")) + "\n").encode()


def classify(fn: Callable[[], Any]) -> tuple[str, str]:
    try:
        fn()
        return "ACCEPT", ""
    except target.MappingAuthorityError as exc:
        return "TYPED_REJECT", exc.code
    except Exception as exc:
        return "UNTYPED_ERROR", type(exc).__name__


def validate(mapping: bytes = MAPPING) -> Any:
    return target.validate_mapping(mapping, water_reference_raw=WATER, envelope_raw=ENVELOPE, rights_raw=RIGHTS)


cases: list[tuple[str, str, Callable[[], Any]]] = []
cases.append(("canonical", "ACCEPT", validate))
reordered = json.loads(MAPPING)
reordered["mapping_records"].reverse()
cases.append(("mapping-record-order", "ACCEPT", lambda: validate(encode(reordered))))

for helper_name, helper in [
    ("strict-json", lambda raw: target.strict_json(raw)),
    ("git-blob", lambda raw: target.git_blob_sha1(raw)),
    ("depth-raw", lambda raw: target._enforce_json_depth(raw)),
]:
    for label, wrong in [
        ("bytearray", bytearray(MAPPING)),
        ("memoryview", memoryview(MAPPING)),
        ("bytes-subclass", BytesSubclass(MAPPING)),
        ("str", MAPPING.decode()),
        ("none", None),
    ]:
        cases.append((f"{helper_name}-{label}", "TYPED_REJECT", lambda wrong=wrong, helper=helper: helper(wrong)))

for label, wrong in [
    ("bool", False),
    ("float", 64.0),
    ("int-subclass", IntSubclass(64)),
    ("str", "64"),
    ("huge", 10**200),
]:
    cases.append((f"depth-limit-{label}", "TYPED_REJECT", lambda wrong=wrong: target._enforce_json_depth(MAPPING, max_depth=wrong)))

for changed in ["./benchmarks/water_reference.json", "benchmarks//water_reference.json", "benchmarks\\water_reference.json", "benchmarks/water_reference.json/.."]:
    value = json.loads(MAPPING)
    value["authority_records"][0]["path"] = changed
    cases.append((f"path-{hashlib.sha256(changed.encode()).hexdigest()[:8]}", "TYPED_REJECT", lambda value=value: validate(encode(value))))

rows = []
fd_before = len(os.listdir("/proc/self/fd"))
for name, expected, fn in cases:
    actual, detail = classify(fn)
    rows.append({"name": name, "expected": expected, "actual": actual, "detail": detail, "match": expected == actual})
for _ in range(200):
    validate()
fd_after = len(os.listdir("/proc/self/fd"))

summary = {
    "schema_version": "project-om.cycle120-pr49-metrology-probe.v1",
    "target": {
        "head": TARGET_HEAD,
        "tree": TARGET_TREE,
        "payload_commit": PAYLOAD_COMMIT,
        "payload_tree": PAYLOAD_TREE,
        "manifest_blob": TARGET_MANIFEST_BLOB,
        "source_path": "src/council/source_mapping.py",
        "source_blob": TARGET_SOURCE_BLOB,
    },
    "cases": len(rows),
    "matched": sum(r["match"] for r in rows),
    "unsafe_accepts": sum(r["expected"] != "ACCEPT" and r["actual"] == "ACCEPT" for r in rows),
    "false_rejects": sum(r["expected"] == "ACCEPT" and r["actual"] != "ACCEPT" for r in rows),
    "untyped_errors": sum(r["actual"] == "UNTYPED_ERROR" for r in rows),
    "fd_delta": fd_after - fd_before,
    "repeat_validations": 200,
    "rows": rows,
}
encoded = (json.dumps(summary, ensure_ascii=True, sort_keys=True, separators=(",", ":")) + "\n").encode()
if len(sys.argv) == 2:
    pathlib.Path(sys.argv[1]).write_bytes(encoded)
print(json.dumps({k: summary[k] for k in ("cases", "matched", "unsafe_accepts", "false_rejects", "untyped_errors", "fd_delta", "repeat_validations")}, sort_keys=True, separators=(",", ":")))
print("receipt_sha256=" + hashlib.sha256(encoded).hexdigest())
raise SystemExit(0 if summary["matched"] == summary["cases"] and not summary["fd_delta"] else 1)
