#!/usr/bin/env python3
"""Deterministic fail-closed validator for the Cycle 96 authority-join candidate."""

from __future__ import annotations

import copy
import hashlib
import json
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent
AUTHORITY_FILE = ROOT / "authority-join.v1.json"
RIGHTS_FILE = ROOT / "rights-matrix.v1.json"
CASES_FILE = ROOT / "cases.v1.json"

EXPECTED_REPOSITORY_INPUTS = {
    "REPO-WATER-REFERENCE": {
        "commit": "ad4f55ca571ffc5f08d68ed647dc33a57a35d058",
        "path": "benchmarks/water_reference.json",
        "git_blob": "7d58dd94c81368396115dd7de4c29222291778ca",
        "bytes": 5498,
        "sha256": "a129fed47b37e03553ec113423fb279302d7e70c5d676d64d6ffa5594560256e",
    },
    "REPO-CYCLE93-ENVELOPE": {
        "commit": "1d1c978ecece12b510c8cb4234f266edb3555d87",
        "path": "research/operations/cycles/20260914T024049Z-cycle93-artifacts/archive_free_remediation/envelope.json",
        "git_blob": "415b06ced9975eb68f5c6ff36593194d5c38c357",
        "bytes": 32075,
        "sha256": "05074ba95222c1ae41556c5afc7fbe5f9e88885df64201bcb1c915032c8d9f7a",
    },
}

EXPECTED_SOURCES = {
    "SRC-WAT-001": "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2",
    "SRC-WAT-002": "https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740",
    "SRC-WAT-003": "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447",
    "SRC-WAT-007": "https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf",
}
EXPECTED_BODIES = {"SB-001", "SB-002", "SB-003", "SB-004"}
ALLOWED_EVIDENCE_URLS = {
    "https://www.nist.gov/open/license",
    "https://www.nist.gov/copyrights-disclaimers",
    "https://www.nist.gov/nist-research-library/journal-research-volume-6",
    "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2",
    "https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740",
    "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447",
}
ALLOWED_RESOLVED_URLS = ALLOWED_EVIDENCE_URLS | {
    "https://www.nist.gov/open/copyright-fair-use-and-licensing-statements-srd-data-software-and-technical-series-publications"
}
BANNED_CALLER_KEYS = {
    "authenticated",
    "caller_authenticated",
    "caller_verified",
    "trust_caller",
    "publishable",
    "caller_mapping",
}


class ContractError(ValueError):
    pass


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        value = json.load(handle)
    if not isinstance(value, dict):
        raise ContractError(f"top level must be object: {path.name}")
    return value


def unique_index(rows: Any, key: str, label: str) -> dict[str, dict[str, Any]]:
    if not isinstance(rows, list):
        raise ContractError(f"{label} must be a list")
    out: dict[str, dict[str, Any]] = {}
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get(key), str):
            raise ContractError(f"{label} row lacks string {key}")
        value = row[key]
        if value in out:
            raise ContractError(f"duplicate {label} {value}")
        out[value] = row
    return out


def reject_caller_assertions(node: Any, path: str = "$") -> None:
    if isinstance(node, dict):
        for key, value in node.items():
            if key.lower() in BANNED_CALLER_KEYS:
                raise ContractError(f"caller-controlled promotion key at {path}.{key}")
            reject_caller_assertions(value, f"{path}.{key}")
    elif isinstance(node, list):
        for index, value in enumerate(node):
            reject_caller_assertions(value, f"{path}[{index}]")


def validate_stable_records(document: dict[str, Any]) -> None:
    groups = (
        ("claims", "claim_id"),
        ("assumptions", "assumption_id"),
        ("contradictions", "contradiction_id"),
        ("findings", "finding_id"),
        ("falsification_conditions", "falsification_condition_id"),
    )
    for group, key in groups:
        rows = unique_index(document.get(group), key, group)
        if not rows:
            raise ContractError(f"{group} must not be empty")


def validate_reference_links(document: dict[str, Any], evidence_ids: set[str]) -> None:
    falsifiers = unique_index(
        document.get("falsification_conditions"),
        "falsification_condition_id",
        "falsification condition",
    )
    for claim in document.get("claims", []):
        references = claim.get("evidence_ids")
        if not isinstance(references, list) or not references or any(item not in evidence_ids for item in references):
            raise ContractError(f"claim has unknown or omitted evidence id {claim.get('claim_id')}")
    for assumption in document.get("assumptions", []):
        if assumption.get("falsification_condition_id") not in falsifiers:
            raise ContractError(f"assumption has unknown falsifier {assumption.get('assumption_id')}")


def validate_authority(authority: dict[str, Any]) -> None:
    if authority.get("schema_version") != "authority-join.v1":
        raise ContractError("wrong authority schema")
    if authority.get("generated_from_operations_head") != "2462a55676cb11cb4ae41e30cb4cb09e8c21f5e9":
        raise ContractError("operations head drift")
    if authority.get("disposition") != "BOUNDED_CONTRACT_CANDIDATE_PENDING_INDEPENDENT_EXACT_HEAD_SAFETY":
        raise ContractError("invalid disposition")
    reject_caller_assertions(authority)
    validate_stable_records(authority)

    repo = unique_index(authority.get("repository_inputs"), "record_id", "repository input")
    if set(repo) != set(EXPECTED_REPOSITORY_INPUTS):
        raise ContractError("repository input omission or unknown id")
    for record_id, expected in EXPECTED_REPOSITORY_INPUTS.items():
        for key, value in expected.items():
            if repo[record_id].get(key) != value:
                raise ContractError(f"repository identity drift {record_id}.{key}")
    validate_reference_links(authority, set(repo))

    sources = unique_index(authority.get("canonical_sources"), "source_id", "canonical source")
    if set(sources) != set(EXPECTED_SOURCES):
        raise ContractError("canonical source omission or unknown id")
    for source_id, url in EXPECTED_SOURCES.items():
        row = sources[source_id]
        if row.get("canonical_url") != url:
            raise ContractError(f"unknown or drifted URL for {source_id}")
        if row.get("repository_record_id") != "REPO-WATER-REFERENCE":
            raise ContractError(f"unknown repository authority for {source_id}")

    bodies = unique_index(authority.get("opaque_body_slots"), "body_id", "body slot")
    if set(bodies) != EXPECTED_BODIES:
        raise ContractError("body slot omission or unknown id")
    for body_id, row in bodies.items():
        if row.get("repository_record_id") != "REPO-CYCLE93-ENVELOPE":
            raise ContractError(f"unknown body repository record {body_id}")
        if row.get("body_evidence_present") is not False or row.get("status") != "UNAVAILABLE_UNVERIFIED":
            raise ContractError(f"body evidence promotion for {body_id}")

    hints = unique_index(authority.get("candidate_hints"), "hint_id", "candidate hint")
    if len(hints) != 4:
        raise ContractError("candidate hint omission")
    hint_pairs: set[tuple[str, str]] = set()
    for hint in hints.values():
        body_id, source_id = hint.get("body_id"), hint.get("source_id")
        if body_id not in EXPECTED_BODIES or source_id not in EXPECTED_SOURCES:
            raise ContractError("candidate hint uses unknown id")
        pair = (body_id, source_id)
        if pair in hint_pairs:
            raise ContractError("duplicate candidate hint pair")
        hint_pairs.add(pair)
        if hint.get("basis") != "ORDINAL_RESEMBLANCE_ONLY":
            raise ContractError("unsupported hint basis")
        if hint.get("accepted") is not False or hint.get("non_authoritative") is not True:
            raise ContractError("candidate hint promoted")

    authority_records = unique_index(authority.get("authority_records"), "authority_record_id", "authority record")
    for record_id, row in authority_records.items():
        if row.get("issuer_type") != "REPOSITORY_OWNER":
            raise ContractError(f"non-repository authority issuer {record_id}")
        if row.get("verifier_owned_exact_head_replay") is not True:
            raise ContractError(f"authority lacks verifier replay {record_id}")
        for key in ("commit", "path", "git_blob", "bytes", "sha256", "shared_key"):
            if not row.get(key):
                raise ContractError(f"incomplete authority record {record_id}.{key}")

    mappings = unique_index(authority.get("actual_mappings"), "body_id", "actual mapping")
    if set(mappings) != EXPECTED_BODIES:
        raise ContractError("actual mapping omission or unknown body id")
    accepted_sources: set[str] = set()
    for body_id, row in mappings.items():
        status = row.get("mapping_status")
        if status == "UNRESOLVED_NO_AUTHORITY":
            if any(row.get(key) is not None for key in ("source_id", "canonical_url", "authority_record_id")):
                raise ContractError(f"unresolved mapping carries asserted tuple {body_id}")
            continue
        if status != "ACCEPTED_VERIFIED":
            raise ContractError(f"unknown mapping status {body_id}")
        source_id = row.get("source_id")
        if source_id not in sources or row.get("canonical_url") != EXPECTED_SOURCES[source_id]:
            raise ContractError(f"accepted mapping uses unknown source or URL {body_id}")
        if source_id in accepted_sources:
            raise ContractError("accepted mappings are not one-to-one")
        accepted_sources.add(source_id)
        record_id = row.get("authority_record_id")
        record = authority_records.get(record_id)
        if not record:
            raise ContractError(f"accepted mapping lacks immutable authority {body_id}")
        if record.get("body_id") != body_id or record.get("source_id") != source_id:
            raise ContractError(f"authority tuple mismatch {body_id}")

    gate = authority.get("gate_state", {})
    accepted_count = sum(row.get("mapping_status") == "ACCEPTED_VERIFIED" for row in mappings.values())
    if accepted_count == 0 and gate.get("accepted_mappings") != "0/4":
        raise ContractError("accepted mapping gate drift")
    if gate.get("source_bodies_authenticated") != "0/4" or gate.get("raw_bodies_published") != 0:
        raise ContractError("body gate promotion is forbidden in this candidate")


def validate_rights(rights: dict[str, Any]) -> None:
    if rights.get("schema_version") != "rights-matrix.v1" or rights.get("access_date") != "2026-09-14":
        raise ContractError("rights schema or access date drift")
    reject_caller_assertions(rights)
    validate_stable_records(rights)
    evidence = unique_index(rights.get("official_evidence"), "evidence_id", "official evidence")
    if len(evidence) != 6:
        raise ContractError("official evidence omission")
    for evidence_id, row in evidence.items():
        if row.get("url") not in ALLOWED_EVIDENCE_URLS or row.get("resolved_url") not in ALLOWED_RESOLVED_URLS:
            raise ContractError(f"unknown evidence URL {evidence_id}")
        if row.get("accessed_date") != "2026-09-14":
            raise ContractError(f"evidence access date drift {evidence_id}")
        if row.get("retrieval_mode") != "SEMANTIC_PAGE_ACCESS_NO_RAW_BODY_RETAINED":
            raise ContractError(f"raw or unknown retrieval mode {evidence_id}")
        payload = row.get("canonical_payload")
        if not isinstance(payload, str):
            raise ContractError(f"missing canonical evidence payload {evidence_id}")
        payload_bytes = payload.encode("utf-8")
        if row.get("canonical_payload_bytes") != len(payload_bytes):
            raise ContractError(f"evidence byte identity drift {evidence_id}")
        if row.get("canonical_payload_sha256") != hashlib.sha256(payload_bytes).hexdigest():
            raise ContractError(f"evidence SHA-256 identity drift {evidence_id}")
        try:
            parsed = json.loads(payload)
        except json.JSONDecodeError as exc:
            raise ContractError(f"evidence payload invalid JSON {evidence_id}") from exc
        expected_payload = {
            "accessed_date": row.get("accessed_date"),
            "evidence_id": evidence_id,
            "observation": row.get("observation"),
            "resolved_url": row.get("resolved_url"),
            "retrieval_mode": row.get("retrieval_mode"),
            "url": row.get("url"),
        }
        if parsed != expected_payload:
            raise ContractError(f"evidence payload field mismatch {evidence_id}")
    validate_reference_links(rights, set(evidence))

    rows = unique_index(rights.get("source_rights"), "source_id", "rights row")
    if set(rows) != set(EXPECTED_SOURCES):
        raise ContractError("rights omission or unknown source id")
    for source_id, row in rows.items():
        if row.get("access") not in {
            "OFFICIAL_PAGE_SEMANTIC_ACCESS_OBSERVED",
            "OFFICIAL_LISTING_SEMANTIC_ACCESS_OBSERVED",
        }:
            raise ContractError(f"invalid access state {source_id}")
        if row.get("local_received_byte_identity") != "NOT_OBSERVED_THIS_RUN":
            raise ContractError(f"local byte identity improperly asserted {source_id}")
        publisher = row.get("publisher_authentication")
        if publisher == "VERIFIED":
            proof = row.get("publisher_verifier_evidence")
            if not isinstance(proof, dict) or proof.get("owner") != "INDEPENDENT_VERIFIER" or proof.get("exact_raw_bytes_bound") is not True:
                raise ContractError(f"publisher promotion lacks verifier evidence {source_id}")
        elif publisher != "UNVERIFIED":
            raise ContractError(f"HTTP/local/caller evidence is not publisher authentication {source_id}")
        if row.get("mapping_authority") not in {"UNRESOLVED_NO_SHARED_KEY", "VERIFIED_IMMUTABLE_SHARED_KEY"}:
            raise ContractError(f"unknown mapping authority status {source_id}")
        rights_state = row.get("republication_authority")
        if rights_state in {"UNKNOWN", "CONDITIONAL", "RETENTION_AND_REPUBLICATION_AUTHORITY_UNKNOWN"}:
            raise ContractError(f"conditional or unknown rights state {source_id}")
        if rights_state == "PUBLISHABLE_VERIFIED":
            proof = row.get("rights_verifier_evidence")
            if not isinstance(proof, dict) or proof.get("owner") != "INDEPENDENT_VERIFIER" or proof.get("source_specific") is not True or proof.get("unconditional") is not True:
                raise ContractError(f"publishable promotion lacks verifier-owned authority {source_id}")
        elif rights_state != "WITHHOLD_PENDING_PERMISSION":
            raise ContractError(f"invalid fail-closed rights state {source_id}")
        ids = row.get("evidence_ids")
        if not isinstance(ids, list) or not ids or any(item not in evidence for item in ids):
            raise ContractError(f"unknown or omitted evidence id {source_id}")

    for source_id in ("SRC-WAT-001", "SRC-WAT-002", "SRC-WAT-003"):
        if rows[source_id].get("source_class") != "NIST_SRD_69_WEBBOOK" or rows[source_id].get("republication_authority") != "WITHHOLD_PENDING_PERMISSION":
            raise ContractError(f"SRD body is not withheld {source_id}")
    required_evidence = {
        "SRC-WAT-001": {"NIST-EV-C96-001", "NIST-EV-C96-002", "NIST-EV-C96-004"},
        "SRC-WAT-002": {"NIST-EV-C96-001", "NIST-EV-C96-002", "NIST-EV-C96-005"},
        "SRC-WAT-003": {"NIST-EV-C96-001", "NIST-EV-C96-002", "NIST-EV-C96-006"},
        "SRC-WAT-007": {"NIST-EV-C96-001", "NIST-EV-C96-002", "NIST-EV-C96-003"},
    }
    for source_id, expected_ids in required_evidence.items():
        if set(rows[source_id].get("evidence_ids", [])) != expected_ids:
            raise ContractError(f"source-specific rights evidence drift {source_id}")
    rossini = rows["SRC-WAT-007"]
    if rossini.get("source_class") != "NBS_JOURNAL_TECHNICAL_SERIES" or rossini.get("republication_authority") != "WITHHOLD_PENDING_PERMISSION":
        raise ContractError("Rossini body is not conservatively withheld")
    if "employee" not in rossini.get("rationale", "").lower() or "applicability" not in rossini.get("rationale", "").lower():
        raise ContractError("Rossini unresolved applicability is not explicit")

    gate = rights.get("gate_state", {})
    if gate.get("publishable_full_bodies") != "0/4" or gate.get("raw_bodies_published") != 0 or gate.get("legal_advice_claimed") is not False:
        raise ContractError("rights gate promotion or legal-advice claim")


def mutate(authority: dict[str, Any], rights: dict[str, Any], name: str) -> None:
    if name == "NONE":
        return
    if name == "DUPLICATE_BODY_SLOT":
        authority["opaque_body_slots"].append(copy.deepcopy(authority["opaque_body_slots"][0]))
    elif name == "OMIT_BODY_SLOT":
        authority["opaque_body_slots"].pop()
    elif name == "DUPLICATE_SOURCE":
        authority["canonical_sources"].append(copy.deepcopy(authority["canonical_sources"][0]))
    elif name == "OMIT_SOURCE":
        authority["canonical_sources"].pop()
    elif name == "UNKNOWN_SOURCE_ID":
        authority["canonical_sources"][0]["source_id"] = "SRC-WAT-999"
    elif name == "UNKNOWN_SOURCE_URL":
        authority["canonical_sources"][0]["canonical_url"] = "https://example.invalid/water"
    elif name == "PROMOTE_ORDINAL_HINT":
        hint = authority["candidate_hints"][0]
        hint["accepted"] = True
    elif name == "CALLER_AUTHENTICATED_FLAG":
        authority["caller_authenticated"] = True
    elif name == "REORDER_SOURCES_UNRESOLVED":
        authority["canonical_sources"].reverse()
        authority["candidate_hints"].reverse()
    elif name == "REORDER_AND_ORDINAL_REMAP":
        authority["canonical_sources"].reverse()
        row = authority["actual_mappings"][0]
        row.update({
            "mapping_status": "ACCEPTED_VERIFIED",
            "source_id": authority["canonical_sources"][0]["source_id"],
            "canonical_url": authority["canonical_sources"][0]["canonical_url"],
            "authority_record_id": None,
        })
    elif name == "RIGHTS_UNKNOWN":
        rights["source_rights"][0]["republication_authority"] = "UNKNOWN"
    elif name == "RIGHTS_CONDITIONAL":
        rights["source_rights"][0]["republication_authority"] = "CONDITIONAL"
    elif name == "OMIT_RIGHTS_ROW":
        rights["source_rights"].pop()
    elif name == "HTTP_200_AS_PUBLISHER_AUTH":
        rights["source_rights"][0]["publisher_authentication"] = "VERIFIED_HTTP_200"
    elif name == "LOCAL_HASH_AS_PUBLISHER_AUTH":
        rights["source_rights"][0]["publisher_authentication"] = "VERIFIED_LOCAL_SHA256"
    elif name == "AUTHENTICATED_WITHOUT_VERIFIER_EVIDENCE":
        rights["source_rights"][0]["publisher_authentication"] = "VERIFIED"
    elif name == "PUBLISHABLE_WITHOUT_VERIFIER_EVIDENCE":
        rights["source_rights"][0]["republication_authority"] = "PUBLISHABLE_VERIFIED"
    elif name == "UNKNOWN_EVIDENCE_URL":
        rights["official_evidence"][0]["url"] = "https://example.invalid/policy"
    elif name == "CORRUPT_EVIDENCE_IDENTITY":
        rights["official_evidence"][0]["canonical_payload_sha256"] = "0" * 64
    elif name == "CALLER_OWNED_AUTHORITY_RECORD":
        authority["authority_records"].append({
            "authority_record_id": "AUTH-SYNTHETIC-001",
            "issuer_type": "CALLER",
            "verifier_owned_exact_head_replay": True,
            "commit": "1" * 40,
            "path": "synthetic/non-authority.json",
            "git_blob": "2" * 40,
            "bytes": 1,
            "sha256": "3" * 64,
            "shared_key": "synthetic",
        })
    elif name == "DUPLICATE_ACTUAL_MAPPING":
        authority["actual_mappings"].append(copy.deepcopy(authority["actual_mappings"][0]))
    elif name == "OMIT_ACTUAL_MAPPING":
        authority["actual_mappings"].pop()
    elif name == "UNRESOLVED_MAPPING_HAS_SOURCE":
        authority["actual_mappings"][0]["source_id"] = "SRC-WAT-001"
    else:
        raise ContractError(f"unknown synthetic mutation {name}")


def file_identity(path: Path) -> dict[str, Any]:
    data = path.read_bytes()
    blob = hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()
    return {
        "path": path.name,
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "git_blob": blob,
    }


def main() -> int:
    authority = load_json(AUTHORITY_FILE)
    rights = load_json(RIGHTS_FILE)
    cases_doc = load_json(CASES_FILE)
    if cases_doc.get("schema_version") != "authority-join-cases.v1":
        raise ContractError("wrong cases schema")
    if "synthetic non-authoritative" not in cases_doc.get("controls_notice", ""):
        raise ContractError("synthetic control label missing")
    cases = unique_index(cases_doc.get("cases"), "case_id", "case")
    if len(cases) != 24:
        raise ContractError("case omission")

    results = []
    for case_id in sorted(cases):
        case = cases[case_id]
        a = copy.deepcopy(authority)
        r = copy.deepcopy(rights)
        observed = "PASS"
        error = None
        try:
            mutate(a, r, case.get("mutation"))
            validate_authority(a)
            validate_rights(r)
        except ContractError as exc:
            observed = "REJECT"
            error = str(exc)
        expected = case.get("expected")
        results.append({
            "case_id": case_id,
            "expected": expected,
            "observed": observed,
            "matched": observed == expected,
            "diagnostic": error,
        })

    passed = sum(item["matched"] for item in results)
    receipt = {
        "schema_version": "authority-join-execution-receipt.v1",
        "candidate_id": authority.get("candidate_id"),
        "command_contract": "timeout 30s python3 validate_authority_join_v1.py",
        "determinism": "NO_CLOCK_RANDOM_NETWORK_OR_ENVIRONMENT_INPUTS",
        "input_identities": [
            file_identity(AUTHORITY_FILE),
            file_identity(RIGHTS_FILE),
            file_identity(CASES_FILE),
            file_identity(Path(__file__).resolve()),
        ],
        "case_summary": {
            "total": len(results),
            "matched": passed,
            "mismatched": len(results) - passed,
            "positive_controls": sum(item["expected"] == "PASS" for item in results),
            "negative_controls": sum(item["expected"] == "REJECT" for item in results),
        },
        "results": results,
        "gate_state": {
            "accepted_mappings": "0/4",
            "source_bodies_authenticated": "0/4",
            "raw_bodies_published": 0,
            "publishable_full_bodies": "0/4",
        },
        "verdict": "PASS_BOUNDED_CONTRACT_TESTS_PENDING_INDEPENDENT_EXACT_HEAD_SAFETY" if passed == len(results) else "FAIL_PRESERVED",
    }
    sys.stdout.write(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    return 0 if passed == len(results) else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ContractError, json.JSONDecodeError, OSError) as exc:
        sys.stderr.write(f"FAIL_PRESERVED: {exc}\n")
        raise SystemExit(2)
