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
V6 = ROOT / "research/operations/cycles/20260915T071335Z-cycle120-artifacts/source_mapping_v8"
V1 = ROOT / "research/operations/cycles/20260914T215606Z-cycle111-artifacts/source_mapping"
MAPPING = (V6 / "shared-key-mapping.v8.json").read_bytes()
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
]
for name, raw in malformed:
    add(f"strict-json-malformed-{name}", "TYPED_REJECT", lambda raw=raw: target.strict_json(raw))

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
    "schema_version": "project-om.cycle118-pr47-safety-fresh.v1",
    "target_head": "a75e8809c87788fbcb05ad65433a87091552e98f",
    "target_tree": "feff7f487311e7faf930ea2c7b162293c4821110",
    "payload_commit": "1ed9b91d313d7e0f122c1f1261ee1d551707de64",
    "payload_tree": "a3821976da3c59347710afac86257410f7d6f7c0",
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
