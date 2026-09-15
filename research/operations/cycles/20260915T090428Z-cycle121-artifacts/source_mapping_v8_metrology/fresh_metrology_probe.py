from __future__ import annotations

import hashlib
import json
import os
import pathlib
import sys
from typing import Any, Callable


ROOT = pathlib.Path(sys.argv[1]).resolve()
OUT = pathlib.Path(sys.argv[2]).resolve()
sys.path.insert(0, str(ROOT))
from src.council import source_mapping as target

ART = ROOT / "research/operations/cycles/20260915T071335Z-cycle120-artifacts/source_mapping_v8"
OLD = ROOT / "research/operations/cycles/20260914T215606Z-cycle111-artifacts/source_mapping"
MAPPING = (ART / "shared-key-mapping.v8.json").read_bytes()
WATER = (OLD / "water-reference.snapshot.json").read_bytes()
RIGHTS = (OLD / "source-rights-ledger.snapshot.json").read_bytes()
ENVELOPE = (ROOT / "research/operations/cycles/20260914T024049Z-cycle93-artifacts/archive_free_remediation/envelope.json").read_bytes()


class BytesSubclass(bytes):
    pass


class IntSubclass(int):
    pass


class StrSubclass(str):
    pass


class DictSubclass(dict):
    pass


class ListSubclass(list):
    pass


def canonical(value: Any) -> bytes:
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
    return target.validate_mapping(
        mapping,
        water_reference_raw=WATER,
        envelope_raw=ENVELOPE,
        rights_raw=RIGHTS,
    )


cases: list[tuple[str, str, Callable[[], Any]]] = [
    ("canonical", "ACCEPT", validate),
    ("strict-valid-raw-scalar", "ACCEPT", lambda: target.strict_json('{"v":"😀"}'.encode())),
    ("strict-valid-escaped-pair", "ACCEPT", lambda: target.strict_json(b'{"v":"\\ud83d\\ude00"}')),
    ("strict-valid-scalar-key", "ACCEPT", lambda: target.strict_json('{"😀":1}'.encode())),
]

reordered = json.loads(MAPPING)
reordered["mapping_records"].reverse()
cases.append(("mapping-record-order", "ACCEPT", lambda: validate(canonical(reordered))))

for name, raw in [
    ("escaped-lone-high", b'{"v":"\\ud800"}'),
    ("escaped-lone-low", b'{"v":"\\udfff"}'),
    ("escaped-reversed", b'{"v":"\\udfff\\ud800"}'),
    ("nested-list-lone", b'{"v":[{"x":"\\ud800"}]}'),
    ("surrogate-key", b'{"\\ud800":1}'),
]:
    cases.append((name, "TYPED_REJECT", lambda raw=raw: target.strict_json(raw)))

for name, value in [
    ("direct-str-subclass", StrSubclass("ok")),
    ("direct-dict-subclass", DictSubclass()),
    ("direct-list-subclass", ListSubclass()),
    ("direct-tuple", ()),
    ("direct-float", 1.0),
    ("direct-bytes", b"x"),
]:
    cases.append((name, "TYPED_REJECT", lambda value=value: target._reject_unicode_surrogates(value)))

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
    cases.append((f"size-limit-{label}", "TYPED_REJECT", lambda wrong=wrong: target.strict_json(MAPPING, max_bytes=wrong)))

rows = []
fd_before = len(os.listdir("/proc/self/fd"))
for name, expected, fn in cases:
    actual, detail = classify(fn)
    rows.append({"name": name, "expected": expected, "actual": actual, "detail": detail, "match": expected == actual})
for _ in range(250):
    validate()
fd_after = len(os.listdir("/proc/self/fd"))

summary = {
    "schema_version": "project-om.cycle121-pr50-metrology-probe.v1",
    "target": {
        "head": "32bbc0e28ea7977024e43f6324a7e59f74da9ae1",
        "tree": "65b96e2bb4095557a7de2ba283d265ec56324b0b",
        "execution_commit": "a43eafd7123816e5dd9349097c48d302f6d581c6",
        "payload_commit": "2c1af53da74a1eb53be6aaf79e447660e889b601",
        "manifest_blob": "369d1c17a2fe19ff09dfc39c2e683277d99eea98",
    },
    "cases": len(rows),
    "matched": sum(r["match"] for r in rows),
    "unsafe_accepts": sum(r["expected"] != "ACCEPT" and r["actual"] == "ACCEPT" for r in rows),
    "false_rejects": sum(r["expected"] == "ACCEPT" and r["actual"] != "ACCEPT" for r in rows),
    "untyped_errors": sum(r["actual"] == "UNTYPED_ERROR" for r in rows),
    "fd_delta": fd_after - fd_before,
    "repeat_validations": 250,
    "rows": rows,
}
encoded = (json.dumps(summary, ensure_ascii=True, sort_keys=True, separators=(",", ":")) + "\n").encode()
OUT.write_bytes(encoded)
print(json.dumps({k: summary[k] for k in ("cases", "matched", "unsafe_accepts", "false_rejects", "untyped_errors", "fd_delta", "repeat_validations")}, sort_keys=True, separators=(",", ":")))
print("receipt_sha256=" + hashlib.sha256(encoded).hexdigest())
raise SystemExit(0 if summary["matched"] == summary["cases"] and not summary["fd_delta"] else 1)
