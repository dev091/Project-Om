from __future__ import annotations

import copy
import hashlib
import json
import os
import pathlib
import sys
from typing import Any


ROOT = pathlib.Path(__file__).resolve().parents[1] / "cycle113-mapping-v3"
sys.path.insert(0, str(ROOT))
from src.council.source_mapping import MappingAuthorityError, validate_mapping

V3 = ROOT / "research/operations/cycles/20260915T000503Z-cycle113-artifacts/source_mapping_v3"
OLD = ROOT / "research/operations/cycles/20260914T215606Z-cycle111-artifacts/source_mapping"
MAPPING = (V3 / "shared-key-mapping.v3.json").read_bytes()
WATER = (OLD / "water-reference.snapshot.json").read_bytes()
RIGHTS = (OLD / "source-rights-ledger.snapshot.json").read_bytes()
ENVELOPE = (ROOT / "research/operations/cycles/20260914T024049Z-cycle93-artifacts/archive_free_remediation/envelope.json").read_bytes()
BASE = json.loads(MAPPING)


def enc(value: Any) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode("utf-8")


def run(mapping_raw: Any, water_raw: Any = WATER, envelope_raw: Any = ENVELOPE, rights_raw: Any = RIGHTS):
    try:
        decision = validate_mapping(
            mapping_raw,
            water_reference_raw=water_raw,
            envelope_raw=envelope_raw,
            rights_raw=rights_raw,
        )
        return "ACCEPT", repr(decision)
    except MappingAuthorityError as exc:
        return "TYPED_REJECT", exc.code
    except Exception as exc:
        return "UNTYPED_ERROR", type(exc).__name__


cases: list[tuple[str, Any, Any, Any, Any, str]] = []


def add(name: str, mapping: Any = MAPPING, water: Any = WATER, envelope: Any = ENVELOPE,
        rights: Any = RIGHTS, expected: str = "TYPED_REJECT") -> None:
    cases.append((name, mapping, water, envelope, rights, expected))


add("control-baseline", expected="ACCEPT")
add("control-reformatted", enc(BASE), expected="ACCEPT")
add("control-trailing-space", MAPPING + b" ", expected="ACCEPT")

# Every raw input boundary must require the exact built-in bytes type before hashing/parsing.
for parameter, raw in (("mapping", MAPPING), ("water", WATER), ("envelope", ENVELOPE), ("rights", RIGHTS)):
    variants = [
        ("bytearray", bytearray(raw)),
        ("memoryview", memoryview(raw)),
        ("str", raw.decode("utf-8")),
        ("list", list(raw)),
        ("tuple", tuple(raw)),
        ("none", None),
        ("false", False),
        ("true", True),
        ("int", len(raw)),
    ]
    for label, value in variants:
        kwargs = {"mapping": MAPPING, "water": WATER, "envelope": ENVELOPE, "rights": RIGHTS}
        kwargs[parameter] = value
        add(f"raw-{parameter}-{label}", kwargs["mapping"], kwargs["water"], kwargs["envelope"], kwargs["rights"])

# Exact JSON numeric typing for every numeric-bearing field.
numeric_paths = [
    ("authority_records", 0, "bytes"),
    ("authority_records", 1, "bytes"),
    ("authority_records", 2, "bytes"),
    ("retained_failure", "cycle"),
    ("gate_state", "raw_bodies_published"),
    ("gate_state", "gate_promotions"),
]
numeric_values = [False, True, 0.0, -0.0, 95.0, 0e0, "0", "-0", "95", "9.5e1", None, [], {}]
for path in numeric_paths:
    for value in numeric_values:
        doc = copy.deepcopy(BASE)
        if len(path) == 3:
            doc[path[0]][path[1]][path[2]] = value
        else:
            doc[path[0]][path[1]] = value
        add(f"numeric-{'-'.join(map(str,path))}-{type(value).__name__}-{repr(value)}", enc(doc))

float_tokens = [b"0.0", b"-0.0", b"95.0", b"0e0", b"1e999999", b"9.5e1"]
for token in float_tokens:
    add(f"numeric-token-cycle-{token.decode()}", MAPPING.replace(b'"cycle":95', b'"cycle":' + token))
    add(f"numeric-token-promotions-{token.decode()}", MAPPING.replace(b'"gate_promotions":0', b'"gate_promotions":' + token))

# Parser resource/ambiguity and closed-schema attacks.
add("duplicate-top-key", MAPPING.replace(b'{\n  "schema_version"', b'{\n  "schema_version":"evil",\n  "schema_version"'))
add("duplicate-nested-key", MAPPING.replace(b'"gate_promotions":0', b'"gate_promotions":1,"gate_promotions":0'))
for token in (b"NaN", b"Infinity", b"-Infinity"):
    add(f"nonfinite-{token.decode()}", MAPPING.replace(b'"cycle":95', b'"cycle":' + token))
add("huge-integer", MAPPING.replace(b'"cycle":95', b'"cycle":' + b"9" * 5000))
add("deep-json", b'{"x":' + b"[" * 3000 + b"0" + b"]" * 3000 + b"}")
wide = {f"k{i}": i for i in range(30000)}
add("wide-json", enc(wide))
add("oversize-json", b"{" + b" " * 1_000_001 + b"}")
add("invalid-utf8", b"{\xff}")
add("top-array", b"[]")
add("top-null", b"null")

# Missing, unknown and wrong-type fields at every structural layer.
layers = [
    ("top", BASE),
    ("authority_path", BASE["authority_path"]),
    ("authority_record", BASE["authority_records"][0]),
    ("mapping_record", BASE["mapping_records"][0]),
    ("retained_failure", BASE["retained_failure"]),
    ("gate_state", BASE["gate_state"]),
]
for layer_name, layer in layers:
    for field in list(layer):
        doc = copy.deepcopy(BASE)
        target = doc if layer_name == "top" else (
            doc["authority_records"][0] if layer_name == "authority_record" else
            doc["mapping_records"][0] if layer_name == "mapping_record" else doc[layer_name]
        )
        del target[field]
        add(f"missing-{layer_name}-{field}", enc(doc))
    doc = copy.deepcopy(BASE)
    target = doc if layer_name == "top" else (
        doc["authority_records"][0] if layer_name == "authority_record" else
        doc["mapping_records"][0] if layer_name == "mapping_record" else doc[layer_name]
    )
    target["unknown_field"] = "x"
    add(f"unknown-{layer_name}", enc(doc))

wrong_types = [None, False, 0, [], {}]
string_locations = [
    ("schema_version",), ("candidate_id",), ("non_authority_notice",),
    ("authority_path", "candidate_head"), ("authority_path", "safety_evidence_head"),
    ("authority_path", "metrology_evidence_head"),
    ("authority_records", 0, "record_id"), ("authority_records", 0, "path"),
    ("authority_records", 0, "commit"), ("mapping_records", 0, "mapping_id"),
    ("mapping_records", 0, "shared_key"), ("mapping_records", 0, "body_id"),
    ("mapping_records", 0, "source_id"), ("mapping_records", 0, "canonical_url"),
    ("retained_failure", "status"), ("retained_failure", "commit"),
    ("gate_state", "accepted_mappings"), ("gate_state", "phase1"),
]
for path in string_locations:
    for value in wrong_types:
        doc = copy.deepcopy(BASE)
        cursor = doc
        for part in path[:-1]:
            cursor = cursor[part]
        cursor[path[-1]] = value
        add(f"wrong-type-{'-'.join(map(str,path))}-{type(value).__name__}", enc(doc))

# Identity, Unicode, mapping/source/body/rights swaps, and gate escalation.
drifts = [
    (("candidate_id",), "C113-SOURCE-BODY-SHARED-KEY-MAPPING-V3\u200b"),
    (("non_authority_notice",), BASE["non_authority_notice"] + " "),
    (("non_authority_notice",), BASE["non_authority_notice"].replace("separate", "authenticated")),
    (("authority_records", 0, "path"), "benchmarks/./water_reference.json"),
    (("authority_records", 0, "path"), "benchmarks/water_reference.json\u202e"),
    (("authority_records", 0, "path"), "BENCHMARKS/water_reference.json"),
    (("mapping_records", 0, "body_id"), "SB-002"),
    (("mapping_records", 0, "source_id"), "SRC-WAT-002"),
    (("mapping_records", 0, "rights_record_id"), "REPO-WATER-REFERENCE"),
    (("mapping_records", 0, "source_record_id"), "REPO-CYCLE110-RIGHTS"),
    (("mapping_records", 0, "body_slot_record_id"), "REPO-WATER-REFERENCE"),
    (("gate_state", "accepted_mappings"), "5/4"),
    (("gate_state", "publisher_authenticated_first_acquisitions"), "1/4"),
    (("gate_state", "publisher_authenticated_independent_second_acquisitions"), "1/4"),
    (("gate_state", "source_bodies_authenticated"), "1/4"),
    (("gate_state", "raw_bodies_published"), 1),
    (("gate_state", "gate_promotions"), 1),
    (("gate_state", "phase1"), "COMPLETE"),
]
for path, value in drifts:
    doc = copy.deepcopy(BASE)
    cursor = doc
    for part in path[:-1]:
        cursor = cursor[part]
    cursor[path[-1]] = value
    add(f"drift-{'-'.join(map(str,path))}-{repr(value)}", enc(doc))

before = len(os.listdir("/proc/self/fd"))
rows = []
for name, mapping, water, envelope, rights, expected in cases:
    actual, detail = run(mapping, water, envelope, rights)
    rows.append({"name": name, "expected": expected, "actual": actual, "detail": detail, "match": actual == expected})
after = len(os.listdir("/proc/self/fd"))
summary = {
    "cases": len(rows),
    "expected_accepts": sum(r["expected"] == "ACCEPT" for r in rows),
    "unsafe_accepts": sum(r["expected"] != "ACCEPT" and r["actual"] == "ACCEPT" for r in rows),
    "false_rejects": sum(r["expected"] == "ACCEPT" and r["actual"] != "ACCEPT" for r in rows),
    "untyped_errors": sum(r["actual"] == "UNTYPED_ERROR" for r in rows),
    "mismatches": sum(not r["match"] for r in rows),
    "fd_delta": after - before,
}
output = {"summary": summary, "rows": rows}
encoded = (json.dumps(output, sort_keys=True, separators=(",", ":")) + "\n").encode()
if len(sys.argv) == 2:
    pathlib.Path(sys.argv[1]).write_bytes(encoded)
print(json.dumps(summary, sort_keys=True, separators=(",", ":")))
print("receipt_sha256=" + hashlib.sha256(encoded).hexdigest())
for row in rows:
    if not row["match"]:
        print(json.dumps(row, sort_keys=True, separators=(",", ":")))
if summary["fd_delta"]:
    raise SystemExit(2)
if summary["mismatches"]:
    raise SystemExit(1)
