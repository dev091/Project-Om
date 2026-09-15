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

from src.council.source_mapping import MappingAuthorityError, validate_mapping


OLD = ROOT / "research/operations/cycles/20260914T215606Z-cycle111-artifacts/source_mapping"
V6 = ROOT / "research/operations/cycles/20260915T090428Z-cycle121-artifacts/source_mapping_v9"
MAPPING = (V6 / "shared-key-mapping.v9.json").read_bytes()
WATER = (OLD / "water-reference.snapshot.json").read_bytes()
RIGHTS = (OLD / "source-rights-ledger.snapshot.json").read_bytes()
ENVELOPE = (ROOT / "research/operations/cycles/20260914T024049Z-cycle93-artifacts/archive_free_remediation/envelope.json").read_bytes()


def enc(value: Any, *, ensure_ascii: bool = True) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=ensure_ascii) + "\n").encode()


def call(mapping: bytes = MAPPING, water: bytes = WATER, envelope: bytes = ENVELOPE, rights: bytes = RIGHTS) -> tuple[str, str]:
    try:
        decision = validate_mapping(mapping, water_reference_raw=water, envelope_raw=envelope, rights_raw=rights)
        return "ACCEPT", f"accepted_mappings={decision.accepted_mappings}"
    except MappingAuthorityError as exc:
        return "TYPED_REJECT", exc.code
    except Exception as exc:
        return "UNTYPED_ERROR", type(exc).__name__


Case = tuple[str, str, Callable[[], tuple[str, str]]]
cases: list[Case] = []


def mapping_mut(name: str, mutate: Callable[[dict[str, Any]], None], expected: str = "TYPED_REJECT") -> None:
    value = json.loads(MAPPING)
    mutate(value)
    raw = enc(value)
    cases.append((name, expected, lambda raw=raw: call(mapping=raw)))


def upstream_mut(name: str, which: str, mutate: Callable[[dict[str, Any]], None]) -> None:
    raw_base = {"water": WATER, "envelope": ENVELOPE, "rights": RIGHTS}[which]
    value = json.loads(raw_base)
    mutate(value)
    raw = enc(value)
    kwargs = {which: raw}
    cases.append((name, "TYPED_REJECT", lambda kwargs=kwargs: call(**kwargs)))


def swap_field(document: dict[str, Any], collection: str, field: str, a: int = 0, b: int = 1) -> None:
    left = document[collection][a][field]
    right = document[collection][b][field]
    document[collection][a][field] = right
    document[collection][b][field] = left


# Benign representations and order changes must retain the bounded mapping-only acceptance.
cases.append(("positive-original", "ACCEPT", lambda: call()))
cases.append(("positive-canonical-reformat", "ACCEPT", lambda: call(mapping=enc(json.loads(MAPPING)))))
cases.append(("positive-utf8-bom-free-nonascii-mode", "ACCEPT", lambda: call(mapping=enc(json.loads(MAPPING), ensure_ascii=False))))
mapping_mut("positive-reverse-mapping-order", lambda d: d["mapping_records"].reverse(), "ACCEPT")
mapping_mut("positive-reverse-authority-order", lambda d: d["authority_records"].reverse(), "ACCEPT")

# Exact document identity and authority path; include Unicode confusables and normalization variants.
for i, value in enumerate([
    "C115-SOURCE-BODY-SHARED-KEY-MAPPING-V5 ",
    "c114-source-body-shared-key-mapping-v4",
    "C114-SOURCE-BODY-SHARED-KEY-MAPPING-V４",
    "C114-SOURCE-BODY-SHARED-KEY-MAPPING-V\u200b4",
    0,
    False,
    [],
    {},
]):
    mapping_mut(f"candidate-id-{i}", lambda d, value=value: d.__setitem__("candidate_id", value))
for i, value in enumerate(["", None, True, [], {}, "This explicit mapping establishes repository identity only."]):
    mapping_mut(f"notice-{i}", lambda d, value=value: d.__setitem__("non_authority_notice", value))
for key in ("candidate_head", "safety_evidence_head", "metrology_evidence_head"):
    for suffix, value in [("null", None), ("branch", "main"), ("upper", "A" * 40), ("unicode", "０" * 40)]:
        mapping_mut(f"authority-path-{key}-{suffix}", lambda d, key=key, value=value: d["authority_path"].__setitem__(key, value))
mapping_mut("authority-path-list", lambda d: d.__setitem__("authority_path", []))
mapping_mut("authority-path-extra", lambda d: d["authority_path"].__setitem__("authenticated", True))

# All mapping fields: type failures, Unicode/path-like ambiguity, and cross-record swaps.
mapping_fields = ["mapping_id", "shared_key", "body_id", "source_id", "canonical_url", "source_record_id", "body_slot_record_id", "rights_record_id", "mapping_scope"]
wrong_values: list[Any] = [None, True, 1, 1.0, [], {}, ["x"]]
for field in mapping_fields:
    for i, value in enumerate(wrong_values):
        mapping_mut(f"mapping-field-{field}-type-{i}", lambda d, field=field, value=value: d["mapping_records"][0].__setitem__(field, value))
for field, value in [
    ("mapping_id", "MAP-SB-001-SRC-WAT-00１"),
    ("shared_key", "WATER-SOURCE-BINDING-00１"),
    ("body_id", "SB-00１"),
    ("source_id", "SRC-WAT-00１"),
    ("canonical_url", "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2\u200b"),
    ("canonical_url", "https://WEBBOOK.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2"),
    ("source_record_id", "REPO-WATER-REFERENCE/../REPO-WATER-REFERENCE"),
]:
    mapping_mut(f"mapping-field-{field}-unicode-or-path", lambda d, field=field, value=value: d["mapping_records"][0].__setitem__(field, value))
for field in mapping_fields:
    expected = "ACCEPT" if field in {"source_record_id", "body_slot_record_id", "rights_record_id", "mapping_scope"} else "TYPED_REJECT"
    mapping_mut(f"swap-{field}", lambda d, field=field: swap_field(d, "mapping_records", field), expected)

# Authority record identities: every field is type checked or exact compared.
authority_fields = ["record_id", "commit", "path", "mode", "object_type", "git_blob", "bytes", "sha256"]
for field in authority_fields:
    for i, value in enumerate(wrong_values):
        mapping_mut(f"authority-field-{field}-type-{i}", lambda d, field=field, value=value: d["authority_records"][0].__setitem__(field, value))
for field, value in [
    ("commit", "AD4F55CA571FFC5F08D68ED647DC33A57A35D058"),
    ("commit", "main"),
    ("path", "benchmarks/./water_reference.json"),
    ("path", "benchmarks\\water_reference.json"),
    ("path", "benchmarks/water_reference.json\u200b"),
    ("git_blob", "7D58DD94C81368396115DD7DE4C29222291778CA"),
    ("sha256", "A" * 64),
]:
    mapping_mut(f"authority-field-{field}-boundary", lambda d, field=field, value=value: d["authority_records"][0].__setitem__(field, value))
mapping_mut("authority-records-not-array", lambda d: d.__setitem__("authority_records", {}))
mapping_mut("mapping-records-not-array", lambda d: d.__setitem__("mapping_records", {}))
mapping_mut("duplicate-authority-id", lambda d: d["authority_records"].append(copy.deepcopy(d["authority_records"][0])))
mapping_mut("duplicate-mapping-id", lambda d: d["mapping_records"].append(copy.deepcopy(d["mapping_records"][0])))

# Gate and retained-failure escalation or type drift.
for field, value in [
    ("accepted_mappings", "5/4"),
    ("publisher_authenticated_first_acquisitions", "1/4"),
    ("publisher_authenticated_independent_second_acquisitions", "1/4"),
    ("source_bodies_authenticated", "1/4"),
    ("raw_bodies_published", 1),
    ("gate_promotions", 1),
    ("phase1", "COMPLETE"),
    ("gate_promotions", False),
    ("raw_bodies_published", False),
    ("gate_promotions", 0.0),
    ("raw_bodies_published", -0.0),
]:
    mapping_mut(f"gate-{field}-{type(value).__name__}-{value!r}", lambda d, field=field, value=value: d["gate_state"].__setitem__(field, value))
for field, value in [("cycle", 96), ("cycle", 95.0), ("status", "ACCEPTED"), ("commit", "main"), ("result_blob", None), ("result_sha256", "0" * 64)]:
    mapping_mut(f"retained-failure-{field}-{type(value).__name__}", lambda d, field=field, value=value: d["retained_failure"].__setitem__(field, value))

# Upstream body swaps, identity drift, fail-open status, and ID type attacks.
upstream_mut("water-sources-reversed", "water", lambda d: d["sources"].reverse())
upstream_mut("water-url-swap", "water", lambda d: swap_field(d, "sources", "url"))
upstream_mut("water-source-id-wrong-type", "water", lambda d: d["sources"][0].__setitem__("source_id", []))
upstream_mut("envelope-body-present", "envelope", lambda d: d["source_bodies"][0].__setitem__("body_evidence_present", True))
upstream_mut("envelope-status-authenticated", "envelope", lambda d: d["source_bodies"][0].__setitem__("status", "AUTHENTICATED"))
upstream_mut("envelope-source-id-wrong-type", "envelope", lambda d: d["source_bodies"][0].__setitem__("source_id", {}))
upstream_mut("rights-first-authenticated", "rights", lambda d: d["sources"][0].__setitem__("first_acquisition", "PUBLISHER_AUTHENTICATED"))
upstream_mut("rights-second-present", "rights", lambda d: d["sources"][0].__setitem__("independent_second_acquisition", "PRESENT"))
upstream_mut("rights-body-bound", "rights", lambda d: d["sources"][0].__setitem__("body_id", "SB-001"))
upstream_mut("rights-immutable-complete", "rights", lambda d: d["sources"][0].__setitem__("immutable_binding_complete", True))
upstream_mut("rights-source-id-wrong-type", "rights", lambda d: d["sources"][0].__setitem__("source_id", 1))

# Parser/resource boundaries: malformed, duplicate, nonfinite, huge int, deep nesting, and max size.
raw_cases = [
    ("raw-empty", b""),
    ("raw-invalid-utf8", b"\xff"),
    ("raw-json-array", b"[]"),
    ("raw-duplicate-root-key", MAPPING[:-2] + b',"schema_version":"x"}\n'),
    ("raw-nan", MAPPING.replace(b'"gate_promotions":0', b'"gate_promotions":NaN')),
    ("raw-infinity", MAPPING.replace(b'"gate_promotions":0', b'"gate_promotions":Infinity')),
    ("raw-huge-positive-int", MAPPING.replace(b'"gate_promotions":0', b'"gate_promotions":' + b"9" * 5000)),
    ("raw-huge-negative-int", MAPPING.replace(b'"gate_promotions":0', b'"gate_promotions":-' + b"9" * 5000)),
    ("raw-deep-array", b'{"x":' + b"[" * 3000 + b"0" + b"]" * 3000 + b"}"),
    ("raw-over-limit", b"{" + b" " * 1_000_000 + b"}"),
]
for name, raw in raw_cases:
    cases.append((name, "TYPED_REJECT", lambda raw=raw: call(mapping=raw)))


def main() -> int:
    before = len(os.listdir("/proc/self/fd"))
    rows: list[dict[str, Any]] = []
    for name, expected, fn in cases:
        actual, detail = fn()
        rows.append({"name": name, "expected": expected, "actual": actual, "detail": detail})
    after = len(os.listdir("/proc/self/fd"))
    summary = {
        "cases": len(rows),
        "expected_accepts": sum(r["expected"] == "ACCEPT" for r in rows),
        "unsafe_accepts": sum(r["expected"] != "ACCEPT" and r["actual"] == "ACCEPT" for r in rows),
        "false_rejects": sum(r["expected"] == "ACCEPT" and r["actual"] != "ACCEPT" for r in rows),
        "untyped_errors": sum(r["actual"] == "UNTYPED_ERROR" for r in rows),
        "classification_mismatches": sum(r["expected"] != r["actual"] for r in rows),
        "fd_delta": after - before,
    }
    out = {"source_rejected_pr40_head": "1125993aa5325835932ef1fd398b9b7355ebda88", "rows": rows, "summary": summary}
    encoded = (json.dumps(out, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
    if len(sys.argv) == 2:
        pathlib.Path(sys.argv[1]).write_bytes(encoded)
    print(json.dumps(summary, sort_keys=True, separators=(",", ":")))
    return 1 if any(summary[k] for k in ("unsafe_accepts", "false_rejects", "untyped_errors", "classification_mismatches", "fd_delta")) else 0


if __name__ == "__main__":
    raise SystemExit(main())

