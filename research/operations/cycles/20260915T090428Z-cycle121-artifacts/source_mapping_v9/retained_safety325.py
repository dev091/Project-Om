from __future__ import annotations

import copy
import hashlib
import json
import os
import pathlib
import sys
import time
from typing import Any, Callable


ROOT = pathlib.Path(__file__).resolve().parents[5]
HERE = pathlib.Path(__file__).resolve().parent
V9 = ROOT / "research/operations/cycles/20260915T090428Z-cycle121-artifacts/source_mapping_v9"
V1 = ROOT / "research/operations/cycles/20260914T215606Z-cycle111-artifacts/source_mapping"
MAPPING = (V9 / "shared-key-mapping.v9.json").read_bytes()
WATER = (V1 / "water-reference.snapshot.json").read_bytes()
ENVELOPE = (ROOT / "research/operations/cycles/20260914T024049Z-cycle93-artifacts/archive_free_remediation/envelope.json").read_bytes()
RIGHTS = (V1 / "source-rights-ledger.snapshot.json").read_bytes()

sys.path.insert(0, str(ROOT))
import src.council.source_mapping as target  # noqa: E402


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


def encode(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode("utf-8")


def validate(mapping: Any = MAPPING, water: Any = WATER, envelope: Any = ENVELOPE, rights: Any = RIGHTS) -> object:
    return target.validate_mapping(
        mapping,
        water_reference_raw=water,
        envelope_raw=envelope,
        rights_raw=rights,
    )


Case = tuple[str, str, Callable[[], object], bool]
cases: list[Case] = []


def add(name: str, expected: str, fn: Callable[[], object], *, prehash: bool = False) -> None:
    cases.append((name, expected, fn, prehash))


add("control-canonical", "ACCEPT", validate)
add("control-reformatted", "ACCEPT", lambda: validate(encode(json.loads(MAPPING))))

wrong_factories = [
    ("bytearray", lambda b: bytearray(b)),
    ("memoryview", lambda b: memoryview(b)),
    ("bytes-subclass", lambda b: BytesSubclass(b)),
    ("str", lambda b: b.decode("utf-8")),
    ("str-subclass", lambda b: StrSubclass(b.decode("utf-8"))),
    ("list", lambda b: list(b)),
    ("tuple", lambda b: tuple(b)),
    ("none", lambda b: None),
    ("bool", lambda b: False),
    ("int", lambda b: len(b)),
]

raws = {"mapping": MAPPING, "water": WATER, "envelope": ENVELOPE, "rights": RIGHTS}
for parameter, raw in raws.items():
    for label, factory in wrong_factories:
        wrong = factory(raw)
        kwargs = dict(raws)
        kwargs[parameter] = wrong
        add(
            f"validate-raw-{parameter}-{label}",
            "TYPED_REJECT",
            lambda kwargs=kwargs: validate(kwargs["mapping"], kwargs["water"], kwargs["envelope"], kwargs["rights"]),
            prehash=True,
        )

for label, factory in wrong_factories:
    wrong = factory(MAPPING)
    add(f"strict-json-raw-{label}", "TYPED_REJECT", lambda wrong=wrong: target.strict_json(wrong), prehash=True)
    add(f"git-blob-raw-{label}", "TYPED_REJECT", lambda wrong=wrong: target.git_blob_sha1(wrong), prehash=True)
    add(
        f"verify-identity-raw-{label}",
        "TYPED_REJECT",
        lambda wrong=wrong: target._verify_identity(
            copy.deepcopy(target.EXPECTED_IDENTITIES["REPO-WATER-REFERENCE"]),
            wrong,
            copy.deepcopy(target.EXPECTED_IDENTITIES["REPO-WATER-REFERENCE"]),
        ),
        prehash=True,
    )
    # The depth scanner is an internal raw consumer on the parser trust path.
    # It must have the same exact-byte fail-closed behavior as _verify_identity.
    add(f"depth-raw-{label}", "TYPED_REJECT", lambda wrong=wrong: target._enforce_json_depth(wrong))

max_values = [None, False, True, 0.0, "64", StrSubclass("64"), IntSubclass(64), [], {}, b"64"]
for index, value in enumerate(max_values):
    add(
        f"depth-max-type-{index}-{type(value).__name__}",
        "TYPED_REJECT",
        lambda value=value: target._enforce_json_depth(b"{}", max_depth=value),
    )

for index, value in enumerate(max_values):
    add(
        f"json-max-bytes-type-{index}-{type(value).__name__}",
        "TYPED_REJECT",
        lambda value=value: target.strict_json(b"{}", max_bytes=value),
    )

for value in (0, -1, target.MAX_JSON_BYTES + 1):
    add(f"json-max-bytes-range-{value}", "TYPED_REJECT", lambda value=value: target.strict_json(b"{}", max_bytes=value))

for value in (0, -1, target.MAX_JSON_DEPTH + 1, 10**100):
    add(f"depth-max-range-{value}", "TYPED_REJECT", lambda value=value: target._enforce_json_depth(b"{}", max_depth=value))

add("depth-max-lower-bound", "ACCEPT", lambda: target._enforce_json_depth(b"{}", max_depth=1))
add("depth-max-upper-bound", "ACCEPT", lambda: target._enforce_json_depth(b"{}", max_depth=target.MAX_JSON_DEPTH))
add("json-size-exact-bound", "ACCEPT", lambda: target.strict_json(b"{" + b" " * (target.MAX_JSON_BYTES - 2) + b"}"))

# A repository authority parser must not emit lone Unicode surrogate code
# points.  They have no UTF-8 scalar representation and can later turn an
# otherwise typed rejection into a host-dependent encoding failure.
unicode_cases = [
    ("lone-high-surrogate", b'{"x":"\\ud800"}', "TYPED_REJECT"),
    ("lone-low-surrogate", b'{"x":"\\udfff"}', "TYPED_REJECT"),
    ("reversed-surrogate-pair", b'{"x":"\\udfff\\ud800"}', "TYPED_REJECT"),
    ("valid-surrogate-pair", b'{"x":"\\ud83d\\ude00"}', "ACCEPT"),
    ("nested-lone-high", b'{"x":[{"y":"\\ud800"}]}', "TYPED_REJECT"),
    ("nested-lone-low", b'{"x":{"y":["\\udc00"]}}', "TYPED_REJECT"),
    ("key-lone-high", b'{"\\ud800":"x"}', "TYPED_REJECT"),
    ("key-lone-low", b'{"\\udfff":"x"}', "TYPED_REJECT"),
    ("key-reversed-pair", b'{"\\udfff\\ud800":"x"}', "TYPED_REJECT"),
    ("valid-min-supplementary", b'{"x":"\\ud800\\udc00"}', "ACCEPT"),
    ("valid-max-supplementary", b'{"x":"\\udbff\\udfff"}', "ACCEPT"),
    ("valid-pair-in-key", b'{"\\ud83d\\ude00":"x"}', "ACCEPT"),
    ("surrogate-after-valid-pair", b'{"x":"\\ud83d\\ude00\\ud800"}', "TYPED_REJECT"),
    ("surrogate-before-valid-pair", b'{"x":"\\ud800\\ud83d\\ude00"}', "TYPED_REJECT"),
]
for name, raw, expected in unicode_cases:
    add(f"strict-json-unicode-{name}", expected, lambda raw=raw: target.strict_json(raw))

direct_token_cases = [
    ("int-token-str-subclass", lambda: target._bounded_json_int(StrSubclass("1"))),
    ("int-token-bytes", lambda: target._bounded_json_int(b"1")),
    ("int-token-plus", lambda: target._bounded_json_int("+1")),
    ("int-token-too-wide", lambda: target._bounded_json_int("9" * 129)),
    ("float-token-str-subclass", lambda: target._reject_json_float(StrSubclass("1.0"))),
    ("float-token-bytes", lambda: target._reject_json_float(b"1.0")),
    ("float-token-canonical", lambda: target._reject_json_float("1.0")),
]
for name, fn in direct_token_cases:
    add(f"direct-{name}", "TYPED_REJECT", fn)

# Fresh direct-helper challenges for the exact helper introduced by v8.  Its
# input can only be exact decoded JSON built-ins; caller-created subclasses
# and non-JSON scalars must fail closed.  Nested keys and values are both
# exercised independently of strict_json.
for label, value in [
    ("str-subclass", StrSubclass("ok")),
    ("dict-subclass", DictSubclass(x="ok")),
    ("list-subclass", ListSubclass(["ok"])),
    ("int-subclass", IntSubclass(1)),
    ("tuple", ("ok",)),
    ("bytes", b"ok"),
    ("float", 1.0),
    ("object", object()),
]:
    add(f"unicode-helper-{label}", "TYPED_REJECT", lambda value=value: target._reject_unicode_surrogates(value))

add("unicode-helper-clean-string", "ACCEPT", lambda: target._reject_unicode_surrogates("ok"))
add("unicode-helper-clean-tree", "ACCEPT", lambda: target._reject_unicode_surrogates({"emoji": "\U0001f600", "v": [None, True, 1]}))
add("unicode-helper-surrogate-value", "TYPED_REJECT", lambda: target._reject_unicode_surrogates({"x": "\ud800"}))
add("unicode-helper-surrogate-key", "TYPED_REJECT", lambda: target._reject_unicode_surrogates({"\udfff": "x"}))
add("unicode-helper-nonstr-key", "TYPED_REJECT", lambda: target._reject_unicode_surrogates({1: "x"}))

add("exact-keys-dict-subclass", "TYPED_REJECT", lambda: target._exact_keys(type("D", (dict,), {})(a=1), {"a"}, "probe"))
add("typed-string-subclass", "TYPED_REJECT", lambda: target._typed_string(StrSubclass("x"), "probe"))
add("typed-int-bool", "TYPED_REJECT", lambda: target._typed_integer(False, "probe"))
add("typed-int-subclass", "TYPED_REJECT", lambda: target._typed_integer(IntSubclass(1), "probe"))
add("unique-list-subclass", "TYPED_REJECT", lambda: target._unique(type("L", (list,), {})([{"id": "a"}]), "id", "probe"))
add("unique-dict-subclass", "TYPED_REJECT", lambda: target._unique([type("D", (dict,), {})(id="a")], "id", "probe"))
add("unique-duplicate", "TYPED_REJECT", lambda: target._unique([{"id": "a"}, {"id": "a"}], "id", "probe"))

malformed = [
    ("empty", b""),
    ("invalid-utf8", b"\xff"),
    ("bom", b"\xef\xbb\xbf{}"),
    ("array", b"[]"),
    ("scalar", b"1"),
    ("unterminated-object", b"{"),
    ("unterminated-string", b'{"x":"abc}'),
    ("duplicate", b'{"x":1,"x":2}'),
    ("nan", b'{"x":NaN}'),
    ("infinity", b'{"x":Infinity}'),
    ("negative-infinity", b'{"x":-Infinity}'),
    ("float", b'{"x":1.0}'),
    ("exponent", b'{"x":1e0}'),
    ("huge-int", b'{"x":' + b"9" * 129 + b"}"),
    ("deep-array", b'{"x":' + b"[" * 65 + b"0" + b"]" * 65 + b"}"),
    ("deep-object", b'{"x":' * 65 + b"0" + b"}" * 65),
    ("over-size", b"{" + b" " * target.MAX_JSON_BYTES + b"}"),
    ("control", b'{"x":"\x01"}'),
    ("invalid-utf8-surrogate-high", b'{"x":"\xed\xa0\x80"}'),
    ("invalid-utf8-surrogate-low", b'{"x":"\xed\xbf\xbf"}'),
    ("duplicate-escaped-equivalent", b'{"a":1,"\\u0061":2}'),
]
for name, raw in malformed:
    add(f"strict-json-malformed-{name}", "TYPED_REJECT", lambda raw=raw: target.strict_json(raw))

# Structural limit boundary: the root object consumes one level.  Sixty-three
# nested arrays reach exactly 64 and must pass; one more must reject.
depth_64 = b'{"x":' + b"[" * 63 + b"0" + b"]" * 63 + b"}"
depth_65 = b'{"x":' + b"[" * 64 + b"0" + b"]" * 64 + b"}"
add("strict-json-depth-exact-64", "ACCEPT", lambda: target.strict_json(depth_64))
add("strict-json-depth-65", "TYPED_REJECT", lambda: target.strict_json(depth_65))

base = json.loads(MAPPING)
wrong_json_values = [False, True, 0, 1, 0.0, -0.0, None, [], {}, "", "x"]
string_paths = [
    ("schema_version",),
    ("candidate_id",),
    ("non_authority_notice",),
    ("authority_path", "candidate_head"),
    ("authority_records", 0, "record_id"),
    ("mapping_records", 0, "mapping_id"),
    ("mapping_records", 0, "shared_key"),
    ("mapping_records", 0, "body_id"),
    ("mapping_records", 0, "source_id"),
    ("mapping_records", 0, "canonical_url"),
]


def mutate(path: tuple[object, ...], value: object) -> bytes:
    doc = copy.deepcopy(base)
    cursor: Any = doc
    for part in path[:-1]:
        cursor = cursor[part]
    cursor[path[-1]] = value
    return encode(doc)


for path in string_paths:
    for index, value in enumerate(wrong_json_values):
        add(
            "field-type-" + "-".join(map(str, path)) + f"-{index}",
            "TYPED_REJECT",
            lambda raw=mutate(path, value): validate(raw),
        )

# Fresh repository-identity/path aliases: exact immutable identity, rather
# than filesystem interpretation or Unicode appearance, is the authority.
identity_path = ("authority_records", 0, "path")
for index, value in enumerate([
    "./benchmarks/water_reference.json",
    "benchmarks//water_reference.json",
    "benchmarks/../benchmarks/water_reference.json",
    "benchmarks\\water_reference.json",
    "/benchmarks/water_reference.json",
    "benchmarks/water_reference.json/",
    "benchmarks/water_reference.json.",
    "benchmarks/water_reference.json ",
    "benchmarks/water_reference.json\x00",
    "benchmarks/\u202ewater_reference.json",
]):
    add(f"identity-path-alias-{index}", "TYPED_REJECT", lambda raw=mutate(identity_path, value): validate(raw))

for field in ("commit", "git_blob", "sha256"):
    current = base["authority_records"][0][field]
    for label, value in [
        ("uppercase", current.upper()),
        ("short", current[:-1]),
        ("long", current + "0"),
        ("nonhex", "g" + current[1:]),
        ("bool", False),
        ("int", 0),
    ]:
        add(
            f"identity-{field}-{label}",
            "TYPED_REJECT",
            lambda raw=mutate(("authority_records", 0, field), value): validate(raw),
        )

expected_identity = copy.deepcopy(target.EXPECTED_IDENTITIES["REPO-WATER-REFERENCE"])
add(
    "identity-helper-dict-subclass",
    "TYPED_REJECT",
    lambda: target._verify_identity(DictSubclass(expected_identity), WATER, expected_identity),
)
for field in ("record_id", "commit", "path", "mode", "object_type", "git_blob", "sha256"):
    altered = copy.deepcopy(expected_identity)
    altered[field] = StrSubclass(altered[field])
    add(
        f"identity-helper-{field}-str-subclass",
        "TYPED_REJECT",
        lambda altered=altered: target._verify_identity(altered, WATER, expected_identity),
    )
altered_bytes = copy.deepcopy(expected_identity)
altered_bytes["bytes"] = IntSubclass(altered_bytes["bytes"])
add(
    "identity-helper-bytes-int-subclass",
    "TYPED_REJECT",
    lambda: target._verify_identity(altered_bytes, WATER, expected_identity),
)

# Raw lexical alternates are included as observational controls. Reformatting
# is explicitly supported, so -0 is classified separately rather than called
# an unsafe accept.
for field in (b'"raw_bodies_published":0', b'"gate_promotions":0'):
    alternate = MAPPING.replace(field, field[:-1] + b"-0")
    add(f"lexical-negative-zero-{field.decode()}", "ACCEPT", lambda alternate=alternate: validate(alternate))


def classify(fn: Callable[[], object], prehash: bool) -> tuple[str, str, list[str]]:
    hash_types: list[str] = []
    old1, old256 = target.hashlib.sha1, target.hashlib.sha256

    def sha1(value: object = b""):
        hash_types.append("sha1:" + type(value).__name__)
        return old1(value)

    def sha256(value: object = b""):
        hash_types.append("sha256:" + type(value).__name__)
        return old256(value)

    if prehash:
        target.hashlib.sha1, target.hashlib.sha256 = sha1, sha256
    try:
        fn()
        return "ACCEPT", "", hash_types
    except target.MappingAuthorityError as exc:
        return "TYPED_REJECT", exc.code, hash_types
    except Exception as exc:  # preserved as a review failure
        return "UNTYPED_ERROR", type(exc).__name__ + ":" + str(exc), hash_types
    finally:
        target.hashlib.sha1, target.hashlib.sha256 = old1, old256


fd_before = len(list(pathlib.Path("/proc/self/fd").iterdir())) if pathlib.Path("/proc/self/fd").is_dir() else None
started = time.monotonic()
rows = []
for name, expected, fn, prehash in cases:
    actual, detail, hash_types = classify(fn, prehash)
    wrong_hash = [entry for entry in hash_types if not entry.endswith(":bytes")]
    rows.append({
        "name": name,
        "expected": expected,
        "actual": actual,
        "detail": detail,
        "hash_types": hash_types,
        "wrong_type_hashes": wrong_hash,
        "match": expected == actual and not wrong_hash,
    })

elapsed = time.monotonic() - started
fd_after = len(list(pathlib.Path("/proc/self/fd").iterdir())) if pathlib.Path("/proc/self/fd").is_dir() else None
summary = {
    "schema_version": "project-om.cycle121-mapping-v9-retained-safety325.v1",
    "source_safety_evidence_head": "15b382374613f7951f5cf330f208f371adcb9396",
    "source_metrology_evidence_head": "469ec923b76a2bb40a5294a10a04ea267af2f476",
    "execution_commit": "a43eafd7123816e5dd9349097c48d302f6d581c6",
    "manifest_blob": "369d1c17a2fe19ff09dfc39c2e683277d99eea98",
    "environment": {
        "python": sys.version.split()[0],
        "pythonhashseed": os.environ.get("PYTHONHASHSEED"),
        "timezone": os.environ.get("TZ"),
        "locale": os.environ.get("LC_ALL"),
    },
    "counts": {
        "total": len(rows),
        "matched": sum(row["match"] for row in rows),
        "unexpected_accepts": sum(row["expected"] != "ACCEPT" and row["actual"] == "ACCEPT" for row in rows),
        "false_rejects": sum(row["expected"] == "ACCEPT" and row["actual"] != "ACCEPT" for row in rows),
        "untyped_errors": sum(row["actual"] == "UNTYPED_ERROR" for row in rows),
        "wrong_type_hashes": sum(len(row["wrong_type_hashes"]) for row in rows),
        "fd_delta": None if fd_before is None or fd_after is None else fd_after - fd_before,
    },
    "elapsed_seconds": "$ELAPSED",
    "rows": rows,
}
out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "fresh-safety.json"
out.write_text(json.dumps(summary, ensure_ascii=True, sort_keys=True, indent=2) + "\n", encoding="utf-8")
print(json.dumps(summary["counts"], sort_keys=True, separators=(",", ":")))
