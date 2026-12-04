from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
import src.council.source_mapping as target

V3 = ROOT / "research/operations/cycles/20260915T010331Z-cycle114-artifacts/source_mapping_v4"
OLD = ROOT / "research/operations/cycles/20260914T215606Z-cycle111-artifacts/source_mapping"
MAPPING = (V3 / "shared-key-mapping.v4.json").read_bytes()
WATER = (OLD / "water-reference.snapshot.json").read_bytes()
RIGHTS = (OLD / "source-rights-ledger.snapshot.json").read_bytes()
ENVELOPE = (ROOT / "research/operations/cycles/20260914T024049Z-cycle93-artifacts/archive_free_remediation/envelope.json").read_bytes()

original = target.hashlib.sha256
observed: list[str] = []


def spy(value=b""):
    observed.append(type(value).__name__)
    return original(value)


rows = []
target.hashlib.sha256 = spy
try:
    for parameter, raw in (
        ("mapping_raw", MAPPING),
        ("water_reference_raw", WATER),
        ("envelope_raw", ENVELOPE),
        ("rights_raw", RIGHTS),
    ):
        for kind, mutated in (("bytearray", bytearray(raw)), ("memoryview", memoryview(raw))):
            observed.clear()
            mapping = MAPPING
            kwargs = {"water_reference_raw": WATER, "envelope_raw": ENVELOPE, "rights_raw": RIGHTS}
            if parameter == "mapping_raw":
                mapping = mutated
            else:
                kwargs[parameter] = mutated
            try:
                target.validate_mapping(mapping, **kwargs)
                outcome = "ACCEPT"
                detail = ""
            except target.MappingAuthorityError as exc:
                outcome = "TYPED_REJECT"
                detail = exc.code
            except Exception as exc:
                outcome = "UNTYPED_ERROR"
                detail = type(exc).__name__
            rows.append({
                "parameter": parameter,
                "type": kind,
                "outcome": outcome,
                "detail": detail,
                "wrong_type_reached_sha256": kind in observed,
                "sha256_argument_types": list(observed),
            })
finally:
    target.hashlib.sha256 = original

summary = {
    "cases": len(rows),
    "wrong_types_reaching_sha256": sum(row["wrong_type_reached_sha256"] for row in rows),
    "typed_rejects": sum(row["outcome"] == "TYPED_REJECT" for row in rows),
    "untyped_errors": sum(row["outcome"] == "UNTYPED_ERROR" for row in rows),
}
encoded = (json.dumps({"summary": summary, "rows": rows}, sort_keys=True, separators=(",", ":")) + "\n").encode()
if len(sys.argv) == 2:
    pathlib.Path(sys.argv[1]).write_bytes(encoded)
print(encoded.decode(), end="")
if summary != {"cases": 8, "wrong_types_reaching_sha256": 0, "typed_rejects": 8, "untyped_errors": 0}:
    raise SystemExit(1)
