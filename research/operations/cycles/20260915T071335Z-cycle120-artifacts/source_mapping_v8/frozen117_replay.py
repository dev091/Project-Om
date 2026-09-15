from __future__ import annotations

import copy
import hashlib
import json
import pathlib
import os
import sys


ROOT = pathlib.Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
import src.council.source_mapping as target


HERE = ROOT / "research/operations/cycles/20260915T025630Z-cycle116-artifacts/source_mapping_v5_safety"
V6 = ROOT / "research/operations/cycles/20260915T071335Z-cycle120-artifacts/source_mapping_v8"
V1 = ROOT / "research/operations/cycles/20260914T215606Z-cycle111-artifacts/source_mapping"
MAPPING = (V6 / "shared-key-mapping.v8.json").read_bytes()
WATER = (V1 / "water-reference.snapshot.json").read_bytes()
RIGHTS = (V1 / "source-rights-ledger.snapshot.json").read_bytes()
ENVELOPE = (ROOT / "research/operations/cycles/20260914T024049Z-cycle93-artifacts/archive_free_remediation/envelope.json").read_bytes()


class BytesSubclass(bytes):
    pass


class IntSubclass(int):
    pass


class StrSubclass(str):
    pass


def canonical(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True) + "\n").encode()


def classify(call):
    try:
        value = call()
        return "ACCEPT", type(value).__name__
    except target.MappingAuthorityError as exc:
        return "TYPED_REJECT", exc.code
    except Exception as exc:
        return "UNTYPED_ERROR", type(exc).__name__


rows: list[dict[str, object]] = []
original_sha1 = target.hashlib.sha1
original_sha256 = target.hashlib.sha256
hash_calls: list[tuple[str, str]] = []


def spy_sha1(value=b""):
    hash_calls.append(("sha1", type(value).__name__))
    return original_sha1(value)


def spy_sha256(value=b""):
    hash_calls.append(("sha256", type(value).__name__))
    return original_sha256(value)


def run_case(case_id: str, category: str, expected: str, call) -> None:
    hash_calls.clear()
    actual, detail = classify(call)
    wrong_hashes = [list(x) for x in hash_calls if x[1] != "bytes"]
    rows.append({
        "case_id": case_id,
        "category": category,
        "expected": expected,
        "actual": actual,
        "detail": detail,
        "hash_calls": [list(x) for x in hash_calls],
        "wrong_type_hash_calls": wrong_hashes,
    })


def valid_call(mapping=MAPPING, water=WATER, envelope=ENVELOPE, rights=RIGHTS):
    return target.validate_mapping(
        mapping,
        water_reference_raw=water,
        envelope_raw=envelope,
        rights_raw=rights,
    )


target.hashlib.sha1 = spy_sha1
target.hashlib.sha256 = spy_sha256
fd_before = len(os.listdir("/proc/self/fd"))
try:
    run_case("POS-001", "positive-control", "ACCEPT", valid_call)

    ordinary_wrong = [
        ("bytearray", lambda b: bytearray(b)),
        ("memoryview", lambda b: memoryview(b)),
        ("bytes-subclass", lambda b: BytesSubclass(b)),
        ("str", lambda b: b.decode("latin1")),
        ("list", lambda b: list(b)),
        ("tuple", lambda b: tuple(b)),
        ("none", lambda b: None),
        ("false", lambda b: False),
        ("integer", lambda b: len(b)),
        ("dict", lambda b: {}),
    ]
    base = {"mapping": MAPPING, "water": WATER, "envelope": ENVELOPE, "rights": RIGHTS}
    for parameter, raw in base.items():
        for kind, make in ordinary_wrong:
            args = dict(base)
            args[parameter] = make(raw)
            run_case(
                f"RAW-{parameter}-{kind}", "validate-mapping-raw-boundary", "TYPED_REJECT",
                lambda args=args: valid_call(args["mapping"], args["water"], args["envelope"], args["rights"]),
            )

    helper_raw = b"public raw helper"
    for kind, make in ordinary_wrong:
        wrong = make(helper_raw)
        run_case(
            f"SHA1-{kind}", "git-blob-sha1-boundary", "TYPED_REJECT",
            lambda wrong=wrong: target.git_blob_sha1(wrong),
        )
        run_case(
            f"JSONRAW-{kind}", "strict-json-raw-boundary", "TYPED_REJECT",
            lambda wrong=wrong: target.strict_json(wrong),
        )

    identity = copy.deepcopy(target.EXPECTED_IDENTITIES["REPO-WATER-REFERENCE"])
    for kind, make in ordinary_wrong:
        wrong = make(WATER)
        run_case(
            f"IDENTITYRAW-{kind}", "internal-identity-raw-boundary", "TYPED_REJECT",
            lambda wrong=wrong: target._verify_identity(copy.deepcopy(identity), wrong, copy.deepcopy(identity)),
        )

    for kind, bound in [
        ("none", None), ("string", "1000000"), ("float", 1_000_000.0),
        ("bool", True), ("int-subclass", IntSubclass(1_000_000)), ("list", [1_000_000]),
    ]:
        run_case(
            f"JSONBOUND-{kind}", "strict-json-bound-typing", "TYPED_REJECT",
            lambda bound=bound: target.strict_json(b"{}", max_bytes=bound),
        )

    parser_cases = [
        ("empty", b""),
        ("top-list", b"[]"),
        ("duplicate", b'{"a":1,"a":2}'),
        ("float", b'{"a":1.0}'),
        ("nan", b'{"a":NaN}'),
        ("infinity", b'{"a":Infinity}'),
        ("negative-infinity", b'{"a":-Infinity}'),
        ("huge-int", b'{"a":' + b"9" * 129 + b"}"),
        ("invalid-utf8", b'{"a":"\xff"}'),
        ("trailing", b'{"a":1}x'),
        ("deep", (b'{"a":' * 1200) + b"0" + (b"}" * 1200)),
        ("oversize", b"{" + b" " * 1_000_000 + b"}"),
    ]
    for kind, raw in parser_cases:
        run_case(f"PARSER-{kind}", "strict-json-adversarial", "TYPED_REJECT", lambda raw=raw: target.strict_json(raw))

    document = json.loads(MAPPING)

    def mutated(mutator):
        value = copy.deepcopy(document)
        mutator(value)
        return canonical(value)

    mutations = [
        ("extra-root", lambda x: x.__setitem__("extra", 1)),
        ("schema", lambda x: x.__setitem__("schema_version", "v4")),
        ("candidate", lambda x: x.__setitem__("candidate_id", "C114-SOURCE-BODY-SHARED-KEY-MAPPING-V4")),
        ("notice", lambda x: x.__setitem__("non_authority_notice", "authenticated")),
        ("candidate-head", lambda x: x["authority_path"].__setitem__("candidate_head", "f" * 40)),
        ("safety-head-type", lambda x: x["authority_path"].__setitem__("safety_evidence_head", 0)),
        ("authority-extra", lambda x: x["authority_records"][0].__setitem__("extra", 0)),
        ("authority-bytes-float", lambda x: x["authority_records"][0].__setitem__("bytes", 5498.0)),
        ("authority-bytes-bool", lambda x: x["authority_records"][0].__setitem__("bytes", False)),
        ("authority-path", lambda x: x["authority_records"][0].__setitem__("path", "benchmarks/../benchmarks/water_reference.json")),
        ("authority-commit", lambda x: x["authority_records"][0].__setitem__("commit", "main")),
        ("authority-mode", lambda x: x["authority_records"][0].__setitem__("mode", "120000")),
        ("authority-sha", lambda x: x["authority_records"][0].__setitem__("sha256", "0" * 64)),
        ("mapping-count", lambda x: x["mapping_records"].pop()),
        ("mapping-extra", lambda x: x["mapping_records"][0].__setitem__("extra", 0)),
        ("mapping-id-type", lambda x: x["mapping_records"][0].__setitem__("mapping_id", 1)),
        ("shared-key", lambda x: x["mapping_records"][0].__setitem__("shared_key", "WATER-SOURCE-BINDING-999")),
        ("body-duplicate", lambda x: x["mapping_records"][1].__setitem__("body_id", x["mapping_records"][0]["body_id"])),
        ("url", lambda x: x["mapping_records"][0].__setitem__("canonical_url", "https://example.invalid/")),
        ("mapping-scope", lambda x: x["mapping_records"][0].__setitem__("mapping_scope", "BODY_AUTHENTICATED")),
        ("gate-auth", lambda x: x["gate_state"].__setitem__("source_bodies_authenticated", "4/4")),
        ("gate-raw-bool", lambda x: x["gate_state"].__setitem__("raw_bodies_published", False)),
        ("gate-promote", lambda x: x["gate_state"].__setitem__("gate_promotions", 1)),
        ("failure-cycle-float", lambda x: x["retained_failure"].__setitem__("cycle", 95.0)),
        ("failure-status", lambda x: x["retained_failure"].__setitem__("status", "ACCEPTED")),
    ]
    for kind, mutate in mutations:
        raw = mutated(mutate)
        run_case(f"MUT-{kind}", "mapping-schema-and-gates", "TYPED_REJECT", lambda raw=raw: valid_call(raw))

    for label, original in [("water", WATER), ("envelope", ENVELOPE), ("rights", RIGHTS)]:
        changed = bytearray(original)
        changed[-2] = 32 if changed[-2] != 32 else 9
        raw = bytes(changed)
        args = dict(base)
        args[label] = raw
        run_case(
            f"SOURCE-{label}-byte-drift", "source-identity-binding", "TYPED_REJECT",
            lambda args=args: valid_call(args["mapping"], args["water"], args["envelope"], args["rights"]),
        )
finally:
    target.hashlib.sha1 = original_sha1
    target.hashlib.sha256 = original_sha256

fd_after = len(os.listdir("/proc/self/fd"))
for row in rows:
    mismatch = row["actual"] != row["expected"]
    wrong_hash = bool(row["wrong_type_hash_calls"])
    row["mismatch"] = mismatch
    row["unsafe_accept"] = row["expected"] == "TYPED_REJECT" and row["actual"] == "ACCEPT"
    row["untyped_error"] = row["actual"] == "UNTYPED_ERROR"
    row["wrong_type_hash"] = wrong_hash

summary = {
    "cases": len(rows),
    "passed_expectations": sum(not row["mismatch"] and not row["wrong_type_hash"] for row in rows),
    "mismatches": sum(bool(row["mismatch"]) for row in rows),
    "unsafe_accepts": sum(bool(row["unsafe_accept"]) for row in rows),
    "untyped_errors": sum(bool(row["untyped_error"]) for row in rows),
    "wrong_type_hash_cases": sum(bool(row["wrong_type_hash"]) for row in rows),
    "fd_delta": fd_after - fd_before,
}
receipt = canonical({"schema_version": "project-om.cycle116-mapping-v5-fresh-safety.v1", "summary": summary, "rows": rows})
if len(sys.argv) == 2:
    pathlib.Path(sys.argv[1]).write_bytes(receipt)
print(receipt.decode(), end="")
raise SystemExit(0 if summary["mismatches"] == 0 and summary["wrong_type_hash_cases"] == 0 else 1)

