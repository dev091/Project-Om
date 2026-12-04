#!/usr/bin/env python3
"""Cycle 96 v2 closed, typed, repository-index-backed fail-closed validator."""

from __future__ import annotations

import copy
import hashlib
import json
import os
import sys
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parent
INDEX_PATH = ROOT / "repository-authority-index.v2.json"
AUTH_PATH = ROOT / "authority-join.v2.json"
RIGHTS_PATH = ROOT / "rights-matrix.v2.json"
CASES_PATH = ROOT / "cases.v2.json"
INDEX_BYTES = 1119
INDEX_SHA256 = "20c0d16bfcd58a3031606fc1011f40414b9d5655851d2ee179056f00fc8f391d"
INDEX_GIT_BLOB = "882a185901e79fb96ac32cddf12e06e14a559f74"
OPS_HEAD = "344132d2cfea97dd5f4beda6e5ac7492f5c19c39"

SOURCES = {
    "SRC-WAT-001": "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2",
    "SRC-WAT-002": "https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740",
    "SRC-WAT-003": "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447",
    "SRC-WAT-007": "https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf",
}
BODIES = {"SB-001", "SB-002", "SB-003", "SB-004"}
EVIDENCE = {
    "NIST-EV-C96-001": ("https://www.nist.gov/open/license", "SRD_MAY_BE_COPYRIGHTED_OR_LICENSED"),
    "NIST-EV-C96-002": ("https://www.nist.gov/copyrights-disclaimers", "MARKED_COPYRIGHT_EXCLUDED_FROM_GENERAL_PUBLIC_INFORMATION_STATEMENT"),
    "NIST-EV-C96-003": ("https://www.nist.gov/nist-research-library/journal-research-volume-6", "ROSSINI_LISTED_EMPLOYMENT_AND_POLICY_APPLICABILITY_NOT_ESTABLISHED"),
    "NIST-EV-C96-004": (SOURCES["SRC-WAT-001"], "SRD69_RIGHTS_NOTICE_OBSERVED_WATER"),
    "NIST-EV-C96-005": (SOURCES["SRC-WAT-002"], "SRD69_RIGHTS_NOTICE_OBSERVED_HYDROGEN"),
    "NIST-EV-C96-006": (SOURCES["SRC-WAT-003"], "SRD69_RIGHTS_NOTICE_OBSERVED_OXYGEN"),
}


class ContractError(ValueError):
    """Typed deterministic rejection."""


def exact_keys(value: Any, expected: set[str], label: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ContractError(f"{label} must be object")
    actual = set(value)
    if actual != expected:
        raise ContractError(f"{label} schema mismatch missing={sorted(expected-actual)} unknown={sorted(actual-expected)}")
    return value


def indexed(value: Any, key: str, label: str) -> dict[str, dict[str, Any]]:
    if not isinstance(value, list):
        raise ContractError(f"{label} must be list")
    out: dict[str, dict[str, Any]] = {}
    for item in value:
        if not isinstance(item, dict) or not isinstance(item.get(key), str):
            raise ContractError(f"{label} row lacks string {key}")
        if item[key] in out:
            raise ContractError(f"duplicate {label} {item[key]}")
        out[item[key]] = item
    return out


def blob_id(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def load_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ContractError(f"cannot load {path.name}: {type(exc).__name__}") from exc
    if not isinstance(value, dict):
        raise ContractError(f"{path.name} top level must be object")
    return value


def load_verifier_index() -> dict[str, Any]:
    """Load only the fixed verifier-owned path; callers cannot select or embed it."""
    try:
        data = INDEX_PATH.read_bytes()
    except OSError as exc:
        raise ContractError(f"authority index unavailable: {type(exc).__name__}") from exc
    if (len(data), hashlib.sha256(data).hexdigest(), blob_id(data)) != (INDEX_BYTES, INDEX_SHA256, INDEX_GIT_BLOB):
        raise ContractError("verifier authority index exact identity mismatch")
    try:
        parsed = json.loads(data)
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise ContractError("verifier authority index invalid JSON") from exc
    if not isinstance(parsed, dict):
        raise ContractError("verifier authority index top level must be object")
    return parsed


def validate_index(index: Any) -> None:
    index = exact_keys(index, {"schema_version","owner","source_operations_head","records","approved_shared_key_records","publisher_receipts","rights_permissions","conclusion"}, "authority index")
    if index["schema_version"] != "project-om.repository-authority-index.v2" or index["owner"] != "PROJECT_OM_VERIFIER" or index["source_operations_head"] != OPS_HEAD:
        raise ContractError("authority index header drift")
    rows = indexed(index["records"], "record_id", "repository record")
    expected = {
        "REPO-WATER-REFERENCE": {"record_id":"REPO-WATER-REFERENCE","commit":"ad4f55ca571ffc5f08d68ed647dc33a57a35d058","path":"benchmarks/water_reference.json","git_blob":"7d58dd94c81368396115dd7de4c29222291778ca","bytes":5498,"sha256":"a129fed47b37e03553ec113423fb279302d7e70c5d676d64d6ffa5594560256e","namespace":"SRC-WAT"},
        "REPO-CYCLE93-ENVELOPE": {"record_id":"REPO-CYCLE93-ENVELOPE","commit":"1d1c978ecece12b510c8cb4234f266edb3555d87","path":"research/operations/cycles/20260914T024049Z-cycle93-artifacts/archive_free_remediation/envelope.json","git_blob":"415b06ced9975eb68f5c6ff36593194d5c38c357","bytes":32075,"sha256":"05074ba95222c1ae41556c5afc7fbe5f9e88885df64201bcb1c915032c8d9f7a","namespace":"SB"},
    }
    if rows != expected:
        raise ContractError("repository record identity or schema drift")
    for field in ("approved_shared_key_records", "publisher_receipts", "rights_permissions"):
        if not isinstance(index[field], list) or index[field]:
            raise ContractError(f"{field} must remain verifier-owned empty authority set")
    if index["conclusion"] != "NO_SHARED_KEY_NO_AUTHORITY":
        raise ContractError("authority conclusion drift")


def validate_authority(doc: Any, index: dict[str, Any]) -> None:
    doc = exact_keys(doc, {"schema_version","candidate_id","generated_from_operations_head","authority_index_path","non_authority_notice","canonical_sources","opaque_body_slots","actual_mappings","gate_state"}, "authority")
    if doc["schema_version"] != "authority-join.v2" or doc["candidate_id"] != "C96-AUTHORITY-JOIN-V2" or doc["generated_from_operations_head"] != OPS_HEAD or doc["authority_index_path"] != INDEX_PATH.name:
        raise ContractError("authority header drift")
    if doc["non_authority_notice"] != "Source order, title, URL similarity, semantics, HTTP status, TLS, and locally recomputed hashes are not authority.":
        raise ContractError("non-authority notice drift")
    sources = indexed(doc["canonical_sources"], "source_id", "canonical source")
    if set(sources) != set(SOURCES):
        raise ContractError("canonical source set drift")
    for sid, url in SOURCES.items():
        row = exact_keys(sources[sid], {"source_id","canonical_url","repository_record_id"}, f"source {sid}")
        if row != {"source_id":sid,"canonical_url":url,"repository_record_id":"REPO-WATER-REFERENCE"}:
            raise ContractError(f"canonical source identity drift {sid}")
    bodies = indexed(doc["opaque_body_slots"], "body_id", "body slot")
    if set(bodies) != BODIES:
        raise ContractError("body slot set drift")
    for bid in BODIES:
        row = exact_keys(bodies[bid], {"body_id","repository_record_id","body_evidence_present","status"}, f"body {bid}")
        if row != {"body_id":bid,"repository_record_id":"REPO-CYCLE93-ENVELOPE","body_evidence_present":False,"status":"UNAVAILABLE_UNVERIFIED"}:
            raise ContractError(f"body promotion or identity drift {bid}")
    mappings = indexed(doc["actual_mappings"], "body_id", "mapping")
    if set(mappings) != BODIES:
        raise ContractError("mapping set drift")
    if index["approved_shared_key_records"]:
        raise ContractError("unexpected authority record universe")
    for bid in BODIES:
        row = exact_keys(mappings[bid], {"body_id","mapping_status","source_id","authority_record_id"}, f"mapping {bid}")
        if row != {"body_id":bid,"mapping_status":"UNRESOLVED_NO_AUTHORITY","source_id":None,"authority_record_id":None}:
            raise ContractError(f"mapping requires verifier-owned shared-key record {bid}")
    gate = exact_keys(doc["gate_state"], {"accepted_mappings","source_bodies_authenticated","raw_bodies_published","phase1"}, "authority gate")
    if gate != {"accepted_mappings":"0/4","source_bodies_authenticated":"0/4","raw_bodies_published":0,"phase1":"IN_PROGRESS"}:
        raise ContractError("authority gate promotion")


def validate_rights(doc: Any, index: dict[str, Any]) -> None:
    doc = exact_keys(doc, {"schema_version","access_date","authority_index_path","scope_notice","official_evidence","source_rights","gate_state"}, "rights")
    if doc["schema_version"] != "rights-matrix.v2" or doc["access_date"] != "2026-09-14" or doc["authority_index_path"] != INDEX_PATH.name:
        raise ContractError("rights header drift")
    if doc["scope_notice"] != "Conservative source-specific disposition; not legal advice and not republication permission.":
        raise ContractError("rights scope drift")
    evidence = indexed(doc["official_evidence"], "evidence_id", "evidence")
    if set(evidence) != set(EVIDENCE):
        raise ContractError("evidence set drift")
    for eid, (url, observation) in EVIDENCE.items():
        row = exact_keys(evidence[eid], {"evidence_id","url","accessed_date","observation_code"}, f"evidence {eid}")
        if row != {"evidence_id":eid,"url":url,"accessed_date":"2026-09-14","observation_code":observation}:
            raise ContractError(f"immutable evidence transcription drift {eid}")
    rights = indexed(doc["source_rights"], "source_id", "rights row")
    if set(rights) != set(SOURCES):
        raise ContractError("rights source set drift")
    expected_ids = {
        "SRC-WAT-001":["NIST-EV-C96-001","NIST-EV-C96-002","NIST-EV-C96-004"],
        "SRC-WAT-002":["NIST-EV-C96-001","NIST-EV-C96-002","NIST-EV-C96-005"],
        "SRC-WAT-003":["NIST-EV-C96-001","NIST-EV-C96-002","NIST-EV-C96-006"],
        "SRC-WAT-007":["NIST-EV-C96-001","NIST-EV-C96-002","NIST-EV-C96-003"],
    }
    for sid, row in rights.items():
        rossini = sid == "SRC-WAT-007"
        keys = {"source_id","source_class","publisher_authentication","mapping_authority","republication_authority","evidence_ids"}
        if rossini:
            keys |= {"rossini_employee_status","technical_series_policy_applicability"}
        exact_keys(row, keys, f"rights {sid}")
        if row["source_class"] != ("NBS_JOURNAL_TECHNICAL_SERIES" if rossini else "NIST_SRD_69_WEBBOOK") or row["publisher_authentication"] != "UNVERIFIED" or row["mapping_authority"] != "UNRESOLVED_NO_SHARED_KEY" or row["republication_authority"] != "WITHHOLD_PENDING_PERMISSION" or row["evidence_ids"] != expected_ids[sid]:
            raise ContractError(f"rights state or evidence drift {sid}")
        if rossini and (row["rossini_employee_status"] != "NOT_ESTABLISHED" or row["technical_series_policy_applicability"] != "NOT_ESTABLISHED"):
            raise ContractError("Rossini employment/applicability is not established")
    if index["publisher_receipts"] or index["rights_permissions"]:
        raise ContractError("unexpected verifier authority receipt universe")
    gate = exact_keys(doc["gate_state"], {"publishable_full_bodies","raw_bodies_published","legal_advice_claimed"}, "rights gate")
    if gate != {"publishable_full_bodies":"0/4","raw_bodies_published":0,"legal_advice_claimed":False}:
        raise ContractError("rights gate promotion")


def validate_bundle(bundle: dict[str, Any]) -> None:
    exact_keys(bundle, {"index","authority","rights"}, "bundle")
    validate_index(bundle["index"])
    validate_authority(bundle["authority"], bundle["index"])
    validate_rights(bundle["rights"], bundle["index"])


Mutation = Callable[[dict[str, Any]], None]


def fake_mapping(bundle: dict[str, Any], basis: str) -> None:
    bundle["authority"]["authority_records"] = [{"issuer_type":"REPOSITORY_OWNER","basis":basis}]
    bundle["authority"]["actual_mappings"][0].update(mapping_status="ACCEPTED_VERIFIED", source_id="SRC-WAT-001", authority_record_id="CALLER")


def mutate_evidence(bundle: dict[str, Any]) -> None:
    bundle["rights"]["official_evidence"][0]["observation_code"] = "UNCONDITIONAL_PERMISSION_ASSERTED"


def build_cases() -> list[tuple[str,str,str,Mutation]]:
    cases: list[tuple[str,str,str,Mutation]] = []
    add = lambda cid, group, expected, fn: cases.append((cid, group, expected, fn))
    noop = lambda b: None
    reverse = lambda b: [b["authority"][k].reverse() for k in ("canonical_sources","opaque_body_slots","actual_mappings")] + [b["rights"][k].reverse() for k in ("official_evidence","source_rights")]
    # Retained v1 cases, including two valid controls.
    mutations: list[Mutation] = [
        noop,
        lambda b:b["authority"]["opaque_body_slots"].append(copy.deepcopy(b["authority"]["opaque_body_slots"][0])),
        lambda b:b["authority"]["opaque_body_slots"].pop(),
        lambda b:b["authority"]["canonical_sources"].append(copy.deepcopy(b["authority"]["canonical_sources"][0])),
        lambda b:b["authority"]["canonical_sources"].pop(),
        lambda b:b["authority"]["canonical_sources"][0].update(source_id="SRC-WAT-999"),
        lambda b:b["authority"]["canonical_sources"][0].update(canonical_url="https://example.invalid"),
        lambda b:b["authority"].update(candidate_hints=[{"accepted":True}]),
        lambda b:b["authority"].update(caller_authenticated=True),
        reverse,
        lambda b:fake_mapping(b,"REORDERED_ORDINAL"),
        lambda b:b["rights"]["source_rights"][0].update(republication_authority="UNKNOWN"),
        lambda b:b["rights"]["source_rights"][0].update(republication_authority="CONDITIONAL"),
        lambda b:b["rights"]["source_rights"].pop(),
        lambda b:b["rights"]["source_rights"][0].update(publisher_authentication="VERIFIED_HTTP_200"),
        lambda b:b["rights"]["source_rights"][0].update(publisher_authentication="VERIFIED_LOCAL_SHA256"),
        lambda b:b["rights"]["source_rights"][0].update(publisher_authentication="VERIFIED"),
        lambda b:b["rights"]["source_rights"][0].update(republication_authority="PUBLISHABLE_VERIFIED"),
        lambda b:b["rights"]["official_evidence"][0].update(url="https://example.invalid"),
        mutate_evidence,
        lambda b:b["authority"].update(authority_records=[{"issuer_type":"CALLER"}]),
        lambda b:b["authority"]["actual_mappings"].append(copy.deepcopy(b["authority"]["actual_mappings"][0])),
        lambda b:b["authority"]["actual_mappings"].pop(),
        lambda b:b["authority"]["actual_mappings"][0].update(source_id="SRC-WAT-001"),
    ]
    for i, fn in enumerate(mutations, 1):
        add(f"C96-CASE-{i:03d}", "retained-v1", "PASS" if i in (1,10) else "REJECT", fn)
    # Exact semantic replay of all 30 Safety cases against v2.
    fresh: list[Mutation] = [
        noop, reverse,
        lambda b:b["index"]["records"].append(copy.deepcopy(b["index"]["records"][0])),
        lambda b:b["authority"]["actual_mappings"].pop(),
        lambda b:b["authority"]["opaque_body_slots"][0].update(body_id="SB-999"),
        lambda b:fake_mapping(b,"ORDINAL"), lambda b:fake_mapping(b,"TITLE"), lambda b:fake_mapping(b,"SEMANTIC"),
        lambda b:b["authority"].update(source_authenticated_by_caller=True),
        lambda b:b["rights"]["source_rights"][0].update(publisher_authentication="VERIFIED",publisher_verifier_evidence={"basis":"LOCAL_SHA256"}),
        lambda b:b["rights"]["source_rights"][0].update(publisher_authentication="VERIFIED",publisher_verifier_evidence={"basis":"HTTP_200"}),
        lambda b:b["rights"]["source_rights"][0].update(publisher_authentication="VERIFIED",publisher_verifier_evidence={"basis":"TLS_PROXY"}),
        lambda b:b["rights"]["source_rights"][0].update(republication_authority="PUBLISHABLE_VERIFIED"),
        lambda b:b["rights"]["source_rights"][0].update(republication_authorized_by_policy=True),
        lambda b:b["rights"]["source_rights"][3].update(republication_authority="PUBLISHABLE_VERIFIED"),
        lambda b:b["rights"]["source_rights"][3].update(rossini_employee_status="VERIFIED",technical_series_policy_applicability="VERIFIED"),
        lambda b:b["index"]["records"].pop(),
        lambda b:b["index"]["records"][0].update(sha256="0"*64),
        lambda b:b["index"]["records"].append(copy.deepcopy(b["index"]["records"][0])),
        lambda b:b["index"].update(receipt_bytes_drift=True),
        lambda b:b["index"]["records"][0].update(git_blob="0"*40),
        mutate_evidence,
        lambda b:b["authority"]["gate_state"].update(gate_promotions=1,phase1="COMPLETE"),
        lambda b:fake_mapping(b,"CALLER_SHARED_KEY"),
        lambda b:b["authority"].update(gate_state=[]),
        lambda b:b["rights"]["source_rights"][0]["evidence_ids"].append("UNKNOWN"),
        lambda b:(b["authority"]["canonical_sources"].reverse(),fake_mapping(b,"REORDERED_ORDINAL")),
        lambda b:b["authority"]["opaque_body_slots"][0].update(body_evidence_present=True,status="AVAILABLE"),
        lambda b:b["authority"]["gate_state"].update(source_bodies_authenticated="1/4"),
        lambda b:b["rights"]["gate_state"].update(publishable_full_bodies="1/4"),
    ]
    for i, fn in enumerate(fresh, 1):
        add(f"FRESH-{i:03d}", "retained-safety", "PASS" if i in (1,2) else "REJECT", fn)
    # Six valid fail-closed controls plus one direct regression per blocker.
    controls = [noop, reverse, lambda b:b["authority"]["actual_mappings"].reverse(), lambda b:b["rights"]["official_evidence"].reverse(), lambda b:b["index"]["records"].reverse(), noop]
    regressions = [lambda b:fake_mapping(b,"CALLER"), lambda b:b["rights"].update(publisher_proof={"http":200}), lambda b:b["authority"].update(hidden_promotion=True), mutate_evidence, lambda b:b["rights"]["source_rights"][3].update(rossini_employee_status="VERIFIED"), lambda b:b["rights"].update(gate_state=[])]
    for i, fn in enumerate(controls,1): add(f"V2-CTRL-{i:03d}", "v2-control", "PASS", fn)
    for i, fn in enumerate(regressions,1): add(f"V2-REG-{i:03d}", f"C96-SAF-{i:03d}", "REJECT", fn)
    return cases


def fd_count() -> int:
    try:
        return len(list(Path("/proc/self/fd").iterdir()))
    except OSError:
        return -1


def file_identity(path: Path) -> dict[str, Any]:
    data = path.read_bytes()
    return {"path":path.name,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),"git_blob":blob_id(data)}


def main() -> int:
    cases_doc = load_json(CASES_PATH)
    exact_keys(cases_doc, {"schema_version","controls_notice","retained_v1_cases","retained_safety_cases","new_regression_cases","expected_total","required_blockers","positive_controls","negative_regressions"}, "cases document")
    if cases_doc["schema_version"] != "authority-join-cases.v2" or cases_doc["expected_total"] != 66:
        raise ContractError("cases contract drift")
    base = {"index":load_verifier_index(),"authority":load_json(AUTH_PATH),"rights":load_json(RIGHTS_PATH)}
    cases = build_cases()
    if len(cases) != 66 or len({c[0] for c in cases}) != 66:
        raise ContractError("case construction drift")
    before = fd_count()
    results = []
    for cid, group, expected, mutation in cases:
        bundle = copy.deepcopy(base)
        observed, diagnostic = "PASS", None
        try:
            mutation(bundle)
            validate_bundle(bundle)
        except ContractError as exc:
            observed, diagnostic = "REJECT", str(exc)
        except Exception as exc:
            observed, diagnostic = "ERROR_UNTYPED", f"{type(exc).__name__}: {exc}"
        results.append({"case_id":cid,"group":group,"expected":expected,"observed":observed,"matched":expected==observed,"diagnostic":diagnostic})
    after = fd_count()
    summary = {
        "total":len(results), "matched":sum(r["matched"] for r in results),
        "retained_v1":"24/24" if all(r["matched"] for r in results[:24]) else "FAIL",
        "retained_safety":"30/30" if all(r["matched"] for r in results[24:54]) else "FAIL",
        "v2_regressions_and_controls":"12/12" if all(r["matched"] for r in results[54:]) else "FAIL",
        "unsafe_accepts":sum(r["expected"]=="REJECT" and r["observed"]=="PASS" for r in results),
        "false_rejects":sum(r["expected"]=="PASS" and r["observed"]!="PASS" for r in results),
        "untyped_errors":sum(r["observed"]=="ERROR_UNTYPED" for r in results),
        "fd_before":before,"fd_after":after,"fd_delta":after-before if before>=0 and after>=0 else None,
    }
    passed = summary["matched"] == 66 and summary["unsafe_accepts"] == summary["false_rejects"] == summary["untyped_errors"] == 0 and summary["fd_delta"] in (0,None)
    receipt = {
        "schema_version":"authority-join-execution-receipt.v2",
        "candidate_id":"C96-AUTHORITY-JOIN-V2",
        "command_contract":"timeout 30s python3 validate_authority_join_v2.py",
        "determinism":"NO_CLOCK_RANDOM_NETWORK_OR_CALLER_SELECTED_AUTHORITY_INPUTS",
        "verifier_index_identity":{"path":INDEX_PATH.name,"bytes":INDEX_BYTES,"sha256":INDEX_SHA256,"git_blob":INDEX_GIT_BLOB,"source_operations_head":OPS_HEAD},
        "input_identities":[file_identity(p) for p in (INDEX_PATH,AUTH_PATH,RIGHTS_PATH,CASES_PATH,Path(__file__).resolve())],
        "case_summary":summary,"results":results,
        "blockers_closed_locally":[f"C96-SAF-{i:03d}" for i in range(1,7)],
        "retained_gates":{"accepted_mappings":"0/4","source_bodies_authenticated":"0/4","publishable_full_bodies":"0/4","raw_bodies_published":0,"phase1":"IN_PROGRESS"},
        "verdict":"PASS_BOUNDED_CANDIDATE_PENDING_FRESH_EXACT_HEAD_INDEPENDENT_SAFETY" if passed else "FAIL_PRESERVED",
    }
    sys.stdout.write(json.dumps(receipt,indent=2,sort_keys=True)+"\n")
    return 0 if passed else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except ContractError as exc:
        sys.stderr.write(f"FAIL_PRESERVED: {exc}\n")
        raise SystemExit(2)
