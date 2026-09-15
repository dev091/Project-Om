from __future__ import annotations

import json
import os
import pathlib
import sys

ROOT = pathlib.Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT))

from src.council.source_mapping import MappingAuthorityError, validate_mapping

OLD = ROOT / "research/operations/cycles/20260914T215606Z-cycle111-artifacts/source_mapping"
HERE = ROOT / "research/operations/cycles/20260915T071335Z-cycle120-artifacts/source_mapping_v8"
MAPPING = (HERE / "shared-key-mapping.v8.json").read_bytes()
WATER = (OLD / "water-reference.snapshot.json").read_bytes()
RIGHTS = (OLD / "source-rights-ledger.snapshot.json").read_bytes()
ENVELOPE = (ROOT / "research/operations/cycles/20260914T024049Z-cycle93-artifacts/archive_free_remediation/envelope.json").read_bytes()


def enc(value: dict) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()


def run(raw: bytes) -> tuple[str, str]:
    try:
        decision = validate_mapping(
            raw,
            water_reference_raw=WATER,
            envelope_raw=ENVELOPE,
            rights_raw=RIGHTS,
        )
        return "ACCEPT", str(decision)
    except MappingAuthorityError as exc:
        return "TYPED_REJECT", exc.code
    except Exception as exc:  # pragma: no cover - classifier for regression evidence
        return "UNTYPED_ERROR", type(exc).__name__


cases: list[tuple[str, bytes, str]] = []
for field, replacement in [
    ("body_id", 1), ("source_id", 1), ("shared_key", 1),
    ("body_id", None), ("source_id", None), ("shared_key", None),
]:
    doc = json.loads(MAPPING)
    doc["mapping_records"][0][field] = replacement
    cases.append((f"{type(replacement).__name__}-{field}", enc(doc), "TYPED_REJECT"))
for name, field, replacement in [
    ("list-body", "body_id", ["SB-001"]),
    ("object-source", "source_id", {"id": "SRC-WAT-001"}),
    ("bool-shared", "shared_key", True),
]:
    doc = json.loads(MAPPING)
    doc["mapping_records"][0][field] = replacement
    cases.append((name, enc(doc), "TYPED_REJECT"))
cases.extend([
    ("reformatted", enc(json.loads(MAPPING)), "ACCEPT"),
    ("trailing-whitespace", MAPPING + b" ", "ACCEPT"),
])
for field, replacement in [
    ("candidate_id", "ATTACKER-CANDIDATE"),
    ("candidate_id", None),
    ("non_authority_notice", "ALL BODIES AUTHENTICATED"),
    ("non_authority_notice", None),
]:
    doc = json.loads(MAPPING)
    doc[field] = replacement
    cases.append((f"{field}-{type(replacement).__name__}", enc(doc), "TYPED_REJECT"))
cases.append((
    "huge-integer",
    MAPPING.replace(b'"gate_promotions":0', b'"gate_promotions":' + b"9" * 5000),
    "TYPED_REJECT",
))
cases.append(("deep-json", b'{"x":' + b"[" * 2000 + b"0" + b"]" * 2000 + b"}", "TYPED_REJECT"))

before = len(os.listdir("/proc/self/fd"))
rows = [(name, expected, *run(raw)) for name, raw, expected in cases]
after = len(os.listdir("/proc/self/fd"))
summary = {
    "cases": len(rows),
    "expected_accepts": sum(row[1] == "ACCEPT" for row in rows),
    "unsafe_accepts": sum(row[1] != "ACCEPT" and row[2] == "ACCEPT" for row in rows),
    "false_rejects": sum(row[1] == "ACCEPT" and row[2] != "ACCEPT" for row in rows),
    "untyped_errors": sum(row[2] == "UNTYPED_ERROR" for row in rows),
    "mismatches": sum(row[1] != row[2] for row in rows),
    "fd_delta": after - before,
}
lines = [" ".join(str(item) for item in row) for row in rows]
lines.append("SUMMARY " + json.dumps(summary, sort_keys=True, separators=(",", ":")))
encoded = ("\n".join(lines) + "\n").encode("utf-8")
if len(sys.argv) == 3:
    pathlib.Path(sys.argv[2]).write_bytes(encoded)
print(lines[-1])
if any(summary[key] for key in ("unsafe_accepts", "false_rejects", "untyped_errors", "mismatches", "fd_delta")):
    raise SystemExit(1)

