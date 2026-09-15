from __future__ import annotations

import hashlib
import json
import pathlib
import sys


ROOT = pathlib.Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
import src.council.source_mapping as target


HERE = ROOT / "research/operations/cycles/20260915T090428Z-cycle121-artifacts/source_mapping_v9"
OLD = ROOT / "research/operations/cycles/20260914T215606Z-cycle111-artifacts/source_mapping"
MAPPING = (HERE / "shared-key-mapping.v9.json").read_bytes()
WATER = (OLD / "water-reference.snapshot.json").read_bytes()
RIGHTS = (OLD / "source-rights-ledger.snapshot.json").read_bytes()
ENVELOPE = (ROOT / "research/operations/cycles/20260914T024049Z-cycle93-artifacts/archive_free_remediation/envelope.json").read_bytes()


class BytesSubclass(bytes):
    pass


def outcome(call):
    try:
        call()
        return "ACCEPT", ""
    except target.MappingAuthorityError as exc:
        return "TYPED_REJECT", exc.code
    except Exception as exc:
        return "UNTYPED_ERROR", type(exc).__name__


rows = []
original_sha1 = target.hashlib.sha1
original_sha256 = target.hashlib.sha256
observed = []


def spy_sha1(value=b""):
    observed.append(("sha1", type(value).__name__))
    return original_sha1(value)


def spy_sha256(value=b""):
    observed.append(("sha256", type(value).__name__))
    return original_sha256(value)


target.hashlib.sha1 = spy_sha1
target.hashlib.sha256 = spy_sha256
try:
    raw_arguments = {
        "mapping_raw": MAPPING,
        "water_reference_raw": WATER,
        "envelope_raw": ENVELOPE,
        "rights_raw": RIGHTS,
    }
    for parameter, raw in raw_arguments.items():
        for kind, wrong in (("bytearray", bytearray(raw)), ("memoryview", memoryview(raw))):
            observed.clear()
            kwargs = dict(raw_arguments)
            kwargs[parameter] = wrong
            actual, detail = outcome(lambda kwargs=kwargs: target.validate_mapping(
                kwargs["mapping_raw"],
                water_reference_raw=kwargs["water_reference_raw"],
                envelope_raw=kwargs["envelope_raw"],
                rights_raw=kwargs["rights_raw"],
            ))
            rows.append({"boundary": "validate_mapping", "parameter": parameter, "kind": kind,
                         "actual": actual, "detail": detail, "hash_calls": list(observed)})

    helper_raw = b"public raw boundary"
    variants = (
        ("bytearray", bytearray(helper_raw)),
        ("memoryview", memoryview(helper_raw)),
        ("bytes_subclass", BytesSubclass(helper_raw)),
        ("str", helper_raw.decode()),
        ("list", list(helper_raw)),
        ("tuple", tuple(helper_raw)),
        ("none", None),
        ("bool", False),
        ("int", len(helper_raw)),
        ("dict", {}),
    )
    for kind, wrong in variants:
        observed.clear()
        actual, detail = outcome(lambda wrong=wrong: target.git_blob_sha1(wrong))
        rows.append({"boundary": "git_blob_sha1", "parameter": "raw", "kind": kind,
                     "actual": actual, "detail": detail, "hash_calls": list(observed)})
finally:
    target.hashlib.sha1 = original_sha1
    target.hashlib.sha256 = original_sha256

summary = {
    "cases": len(rows),
    "typed_rejects": sum(row["actual"] == "TYPED_REJECT" for row in rows),
    "untyped_errors": sum(row["actual"] == "UNTYPED_ERROR" for row in rows),
    "unsafe_accepts": sum(row["actual"] == "ACCEPT" for row in rows),
    "wrong_type_hash_invocations": sum(bool(row["hash_calls"]) for row in rows),
}
encoded = (json.dumps({"summary": summary, "rows": rows}, sort_keys=True, separators=(",", ":")) + "\n").encode()
if len(sys.argv) == 2:
    pathlib.Path(sys.argv[1]).write_bytes(encoded)
print(encoded.decode(), end="")
if summary != {"cases": 18, "typed_rejects": 18, "untyped_errors": 0,
               "unsafe_accepts": 0, "wrong_type_hash_invocations": 0}:
    raise SystemExit(1)

