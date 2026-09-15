from __future__ import annotations

import copy
import hashlib
import json
import os
import pathlib
import sys
from typing import Any, Callable


ROOT = pathlib.Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
import src.council.source_mapping as target
from src.council.source_mapping import MappingAuthorityError


CANDIDATE = ROOT / "research/operations/cycles/20260915T055505Z-cycle119-artifacts/source_mapping_v7"
FROZEN_V4 = ROOT / "research/operations/cycles/20260915T015545Z-cycle115-artifacts/source_mapping_v5"
FROZEN_MANIFEST_DIR = ROOT / "research/operations/cycles/20260915T010331Z-cycle114-artifacts/source_mapping_v4"
OLD = ROOT / "research/operations/cycles/20260914T215606Z-cycle111-artifacts/source_mapping"
MAPPING = (CANDIDATE / "shared-key-mapping.v7.json").read_bytes()
WATER = (OLD / "water-reference.snapshot.json").read_bytes()
RIGHTS = (OLD / "source-rights-ledger.snapshot.json").read_bytes()
ENVELOPE = (
    ROOT
    / "research/operations/cycles/20260914T024049Z-cycle93-artifacts/archive_free_remediation/envelope.json"
).read_bytes()
MANIFEST_PATH = FROZEN_MANIFEST_DIR / "artifact-manifest.json"
MANIFEST_RAW = MANIFEST_PATH.read_bytes()
BASE = json.loads(MAPPING)
MANIFEST = json.loads(MANIFEST_RAW)
EXPECTED_MANIFEST_BLOB = "a80695fca572c3b5c1970b88f01ead39b3ecda66"
EXPECTED_PAYLOAD_ROOT = "6ebb0e72b41c436a1f535702bb1fb44a22627f3218658538f8a90fd8c0402bca"


class ReviewError(ValueError):
    pass


class BytesSubclass(bytes):
    pass


def enc(value: Any) -> bytes:
    return (
        json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n"
    ).encode("utf-8", errors="strict")


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(f"blob {len(raw)}\0".encode("ascii") + raw).hexdigest()


def reject_duplicates(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ReviewError("DUPLICATE_JSON_KEY")
        result[key] = value
    return result


def verify_manifest(raw: bytes) -> dict[str, Any]:
    if type(raw) is not bytes:
        raise ReviewError("RAW_BYTES_REQUIRED")
    if not raw or len(raw) > 1_000_000:
        raise ReviewError("SIZE_OUT_OF_RANGE")
    try:
        value = json.loads(raw.decode("utf-8", errors="strict"), object_pairs_hook=reject_duplicates)
    except ReviewError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError, RecursionError) as exc:
        raise ReviewError("MALFORMED_JSON") from exc
    if type(value) is not dict:
        raise ReviewError("OBJECT_REQUIRED")
    if git_blob(raw) != EXPECTED_MANIFEST_BLOB:
        raise ReviewError("MANIFEST_BLOB_DRIFT")
    if value != MANIFEST:
        raise ReviewError("MANIFEST_CONTENT_DRIFT")
    payloads = value.get("payloads")
    if type(payloads) is not list or len(payloads) != 23:
        raise ReviewError("PAYLOAD_SET_DRIFT")
    paths: set[str] = set()
    rows: list[str] = []
    for item in payloads:
        if type(item) is not dict or set(item) != {"path", "git_blob", "bytes", "sha256"}:
            raise ReviewError("PAYLOAD_SCHEMA")
        if any(type(item[k]) is not str for k in ("path", "git_blob", "sha256")):
            raise ReviewError("PAYLOAD_STRING_TYPE")
        if type(item["bytes"]) is not int:
            raise ReviewError("PAYLOAD_INTEGER_TYPE")
        path = item["path"]
        if path == str(MANIFEST_PATH.relative_to(ROOT)) or path in paths:
            raise ReviewError("SELF_OR_DUPLICATE_PAYLOAD")
        paths.add(path)
        frozen_override = {
            "src/council/source_mapping.py": FROZEN_V4 / "frozen-v4-source_mapping.py",
            "tests/test_source_body_shared_key_mapping.py": FROZEN_V4 / "frozen-v4-test_source_body_shared_key_mapping.py",
        }.get(path)
        body = (frozen_override or (ROOT / path)).read_bytes()
        if len(body) != item["bytes"]:
            raise ReviewError("PAYLOAD_SIZE_DRIFT")
        if git_blob(body) != item["git_blob"]:
            raise ReviewError("PAYLOAD_BLOB_DRIFT")
        if hashlib.sha256(body).hexdigest() != item["sha256"]:
            raise ReviewError("PAYLOAD_SHA256_DRIFT")
        rows.append(
            f'{path}\0{item["git_blob"]}\0{item["bytes"]}\0{item["sha256"]}\n'
        )
    preimage = "".join(sorted(rows)).encode("utf-8")
    if len(preimage) != 4745:
        raise ReviewError("PREIMAGE_SIZE_DRIFT")
    if hashlib.sha256(preimage).hexdigest() != EXPECTED_PAYLOAD_ROOT:
        raise ReviewError("PAYLOAD_ROOT_DRIFT")
    if value.get("payload_root_sha256") != EXPECTED_PAYLOAD_ROOT:
        raise ReviewError("DECLARED_ROOT_DRIFT")
    return {"payloads": 23, "preimage_bytes": len(preimage), "root": EXPECTED_PAYLOAD_ROOT}


def validate(
    mapping: Any = MAPPING,
    water: Any = WATER,
    envelope: Any = ENVELOPE,
    rights: Any = RIGHTS,
) -> Any:
    return target.validate_mapping(
        mapping,
        water_reference_raw=water,
        envelope_raw=envelope,
        rights_raw=rights,
    )


cases: list[tuple[str, Callable[[], Any], str]] = []


def add(name: str, fn: Callable[[], Any], expected: str = "TYPED_REJECT") -> None:
    cases.append((name, fn, expected))


add("control-mapping", lambda: validate(), "ACCEPT")
add("control-mapping-reformatted", lambda: validate(enc(BASE)), "ACCEPT")
add("control-mapping-trailing-space", lambda: validate(MAPPING + b" "), "ACCEPT")
add("control-strict-json", lambda: target.strict_json(MAPPING), "ACCEPT")
add("control-git-blob", lambda: target.git_blob_sha1(MAPPING), "ACCEPT")
add("control-manifest", lambda: verify_manifest(MANIFEST_RAW), "ACCEPT")

wrong_variants: list[tuple[str, Any]] = [
    ("bytearray", bytearray(MAPPING)),
    ("memoryview", memoryview(MAPPING)),
    ("bytes-subclass", BytesSubclass(MAPPING)),
    ("str", MAPPING.decode("utf-8")),
    ("list", list(MAPPING)),
    ("tuple", tuple(MAPPING)),
    ("none", None),
    ("false", False),
    ("true", True),
    ("int", len(MAPPING)),
]

# Every public raw entry point: validate_mapping's four bodies, strict_json,
# git_blob_sha1, and this review's exact-manifest verifier.
for parameter, raw in (
    ("mapping", MAPPING),
    ("water", WATER),
    ("envelope", ENVELOPE),
    ("rights", RIGHTS),
):
    for label, template in wrong_variants:
        if isinstance(template, (bytearray, memoryview, BytesSubclass, str, list, tuple)):
            if label == "bytearray":
                value = bytearray(raw)
            elif label == "memoryview":
                value = memoryview(raw)
            elif label == "bytes-subclass":
                value = BytesSubclass(raw)
            elif label == "str":
                value = raw.decode("utf-8")
            elif label == "list":
                value = list(raw)
            else:
                value = tuple(raw)
        else:
            value = template
        kwargs = {"mapping": MAPPING, "water": WATER, "envelope": ENVELOPE, "rights": RIGHTS}
        kwargs[parameter] = value
        add(
            f"raw-validate-{parameter}-{label}",
            lambda kwargs=kwargs: validate(
                kwargs["mapping"], kwargs["water"], kwargs["envelope"], kwargs["rights"]
            ),
        )

for label, value in wrong_variants:
    add(f"raw-strict-json-{label}", lambda value=value: target.strict_json(value))
    add(f"raw-git-blob-sha1-{label}", lambda value=value: target.git_blob_sha1(value))
    manifest_value = (
        bytearray(MANIFEST_RAW) if label == "bytearray" else
        memoryview(MANIFEST_RAW) if label == "memoryview" else
        BytesSubclass(MANIFEST_RAW) if label == "bytes-subclass" else
        MANIFEST_RAW.decode("utf-8") if label == "str" else
        list(MANIFEST_RAW) if label == "list" else
        tuple(MANIFEST_RAW) if label == "tuple" else value
    )
    add(f"raw-manifest-{label}", lambda manifest_value=manifest_value: verify_manifest(manifest_value))

# Numeric exactness and non-finite/large-token handling.
numeric_paths = [
    ("authority_records", 0, "bytes"),
    ("authority_records", 1, "bytes"),
    ("authority_records", 2, "bytes"),
    ("retained_failure", "cycle"),
    ("gate_state", "raw_bodies_published"),
    ("gate_state", "gate_promotions"),
]
for path in numeric_paths:
    for replacement in (False, True, 0.0, -0.0, 95.0, "0", "-0", "95", "9.5e1", None, [], {}):
        doc = copy.deepcopy(BASE)
        if len(path) == 3:
            doc[path[0]][path[1]][path[2]] = replacement
        else:
            doc[path[0]][path[1]] = replacement
        add(
            f"numeric-{'-'.join(map(str, path))}-{type(replacement).__name__}-{repr(replacement)}",
            lambda doc=doc: validate(enc(doc)),
        )
for token in (b"0.0", b"-0.0", b"95.0", b"0e0", b"1e999999", b"9.5e1"):
    add(
        f"numeric-token-cycle-{token.decode()}",
        lambda token=token: validate(MAPPING.replace(b'"cycle":95', b'"cycle":' + token)),
    )
    add(
        f"numeric-token-promotions-{token.decode()}",
        lambda token=token: validate(
            MAPPING.replace(b'"gate_promotions":0', b'"gate_promotions":' + token)
        ),
    )

# JSON ambiguity, resource bounds, malformed Unicode, and top-level shapes.
parser_attacks = [
    ("duplicate-top", MAPPING.replace(b'{\n  "schema_version"', b'{\n  "schema_version":"evil",\n  "schema_version"')),
    ("duplicate-nested", MAPPING.replace(b'"gate_promotions":0', b'"gate_promotions":1,"gate_promotions":0')),
    ("nonfinite-nan", MAPPING.replace(b'"cycle":95', b'"cycle":NaN')),
    ("nonfinite-infinity", MAPPING.replace(b'"cycle":95', b'"cycle":Infinity')),
    ("huge-integer", MAPPING.replace(b'"cycle":95', b'"cycle":' + b"9" * 5000)),
    ("deep-json", b'{"x":' + b"[" * 3000 + b"0" + b"]" * 3000 + b"}"),
    ("wide-json", enc({f"k{i}": i for i in range(30000)})),
    ("oversize-json", b"{" + b" " * 1_000_001 + b"}"),
    ("invalid-utf8", b"{\xff}"),
    ("top-array", b"[]"),
    ("top-null", b"null"),
    ("lone-surrogate", b'{"candidate_id":"\\ud800"}'),
]
for name, attack in parser_attacks:
    add(f"parser-{name}", lambda attack=attack: validate(attack))

# Closed schemas, document identities, bijection/swap, source binding, and gates.
layers = [
    ("top", None),
    ("authority_path", ("authority_path",)),
    ("authority_record", ("authority_records", 0)),
    ("mapping_record", ("mapping_records", 0)),
    ("retained_failure", ("retained_failure",)),
    ("gate_state", ("gate_state",)),
]
for layer_name, path in layers:
    original = BASE
    if path is not None:
        for part in path:
            original = original[part]
    for field in list(original):
        doc = copy.deepcopy(BASE)
        target_doc = doc
        if path is not None:
            for part in path:
                target_doc = target_doc[part]
        del target_doc[field]
        add(f"missing-{layer_name}-{field}", lambda doc=doc: validate(enc(doc)))
    doc = copy.deepcopy(BASE)
    target_doc = doc
    if path is not None:
        for part in path:
            target_doc = target_doc[part]
    target_doc["unknown_field"] = "x"
    add(f"unknown-{layer_name}", lambda doc=doc: validate(enc(doc)))

drifts = [
    (("candidate_id",), "C115-SOURCE-BODY-SHARED-KEY-MAPPING-V5\u200b"),
    (("non_authority_notice",), BASE["non_authority_notice"] + " "),
    (("authority_path", "candidate_head"), "f" * 40),
    (("authority_records", 0, "commit"), "main"),
    (("authority_records", 0, "path"), "../water_reference.json"),
    (("authority_records", 0, "path"), "benchmarks/water_reference.json\u202e"),
    (("authority_records", 0, "mode"), "120000"),
    (("authority_records", 0, "git_blob"), "0" * 40),
    (("authority_records", 0, "sha256"), "0" * 64),
    (("mapping_records", 0, "body_id"), "SB-002"),
    (("mapping_records", 0, "source_id"), "SRC-WAT-002"),
    (("mapping_records", 0, "canonical_url"), BASE["mapping_records"][1]["canonical_url"]),
    (("mapping_records", 0, "rights_record_id"), "REPO-WATER-REFERENCE"),
    (("mapping_records", 0, "mapping_scope"), "BODY_AUTHENTICATED"),
    (("gate_state", "accepted_mappings"), "5/4"),
    (("gate_state", "publisher_authenticated_first_acquisitions"), "1/4"),
    (("gate_state", "publisher_authenticated_independent_second_acquisitions"), "1/4"),
    (("gate_state", "source_bodies_authenticated"), "1/4"),
    (("gate_state", "raw_bodies_published"), 1),
    (("gate_state", "gate_promotions"), 1),
    (("gate_state", "phase1"), "COMPLETE"),
    (("retained_failure", "status"), "ACCEPTED"),
]
for path, replacement in drifts:
    doc = copy.deepcopy(BASE)
    cursor = doc
    for part in path[:-1]:
        cursor = cursor[part]
    cursor[path[-1]] = replacement
    add(f"drift-{'-'.join(map(str, path))}", lambda doc=doc: validate(enc(doc)))

# Manifest eligible-set, identity, ordering, and root attacks. Since the
# published manifest blob is the authority, every modified byte sequence must
# fail even if an attacker recomputes internally consistent local fields.
manifest_mutations: list[tuple[str, dict[str, Any]]] = []
for name, mutate in [
    ("missing", lambda d: d["payloads"].pop()),
    ("duplicate", lambda d: d["payloads"].append(copy.deepcopy(d["payloads"][0]))),
    ("order", lambda d: d["payloads"].reverse()),
    ("size", lambda d: d["payloads"][0].__setitem__("bytes", d["payloads"][0]["bytes"] + 1)),
    ("blob", lambda d: d["payloads"][0].__setitem__("git_blob", "0" * 40)),
    ("sha", lambda d: d["payloads"][0].__setitem__("sha256", "0" * 64)),
    ("root", lambda d: d.__setitem__("payload_root_sha256", "0" * 64)),
    ("preimage-size", lambda d: d.__setitem__("payload_root_preimage_bytes", 0)),
    ("self", lambda d: d["payloads"][0].__setitem__("path", str(MANIFEST_PATH.relative_to(ROOT)))),
    ("path", lambda d: d["payloads"][0].__setitem__("path", "../outside")),
]:
    doc = copy.deepcopy(MANIFEST)
    mutate(doc)
    manifest_mutations.append((name, doc))
extra = copy.deepcopy(MANIFEST)
extra["payloads"].append({
    "path": "attacker.txt", "git_blob": "0" * 40, "bytes": 0, "sha256": "0" * 64
})
manifest_mutations.append(("extra", extra))
for name, doc in manifest_mutations:
    add(f"manifest-{name}", lambda doc=doc: verify_manifest(enc(doc)))
add(
    "manifest-duplicate-json-key",
    lambda: verify_manifest(MANIFEST_RAW[:-2] + b',"payload_root_sha256":"evil"}\n'),
)

hash_observations: dict[str, int] = {}
rows: list[dict[str, Any]] = []
before = len(os.listdir("/proc/self/fd"))
for name, fn, expected in cases:
    original_sha1 = target.hashlib.sha1
    original_sha256 = target.hashlib.sha256
    calls = 0

    def spy_sha1(value: Any = b"") -> Any:
        nonlocal_calls[0] += 1
        return original_sha1(value)

    def spy_sha256(value: Any = b"") -> Any:
        nonlocal_calls[0] += 1
        return original_sha256(value)

    nonlocal_calls = [0]
    target.hashlib.sha1 = spy_sha1
    target.hashlib.sha256 = spy_sha256
    try:
        try:
            result = fn()
            actual, detail = "ACCEPT", type(result).__name__
        except (MappingAuthorityError, ReviewError) as exc:
            actual = "TYPED_REJECT"
            detail = getattr(exc, "code", type(exc).__name__)
        except Exception as exc:
            actual, detail = "UNTYPED_ERROR", type(exc).__name__
    finally:
        target.hashlib.sha1 = original_sha1
        target.hashlib.sha256 = original_sha256
    calls = nonlocal_calls[0]
    if name.startswith("raw-") and expected == "TYPED_REJECT":
        hash_observations[name] = calls
    rows.append({
        "name": name,
        "expected": expected,
        "actual": actual,
        "detail": detail,
        "hash_calls": calls,
        "match": actual == expected,
    })
after = len(os.listdir("/proc/self/fd"))
summary = {
    "cases": len(rows),
    "expected_accepts": sum(row["expected"] == "ACCEPT" for row in rows),
    "unsafe_accepts": sum(row["expected"] != "ACCEPT" and row["actual"] == "ACCEPT" for row in rows),
    "false_rejects": sum(row["expected"] == "ACCEPT" and row["actual"] != "ACCEPT" for row in rows),
    "untyped_errors": sum(row["actual"] == "UNTYPED_ERROR" for row in rows),
    "mismatches": sum(not row["match"] for row in rows),
    "wrong_type_hash_invocations": sum(
        count > 0 for name, count in hash_observations.items()
        if name.startswith("raw-git-blob-sha1-")
    ),
    "fd_delta": after - before,
}
output = {"summary": summary, "rows": rows}
encoded_output = (
    json.dumps(output, sort_keys=True, separators=(",", ":"), ensure_ascii=True) + "\n"
).encode("utf-8")
if len(sys.argv) == 2:
    pathlib.Path(sys.argv[1]).write_bytes(encoded_output)
print(json.dumps(summary, sort_keys=True, separators=(",", ":")))
print("receipt_sha256=" + hashlib.sha256(encoded_output).hexdigest())
for row in rows:
    if not row["match"]:
        print(json.dumps(row, sort_keys=True, separators=(",", ":")))
if summary["fd_delta"]:
    raise SystemExit(2)
if summary["mismatches"]:
    raise SystemExit(1)

