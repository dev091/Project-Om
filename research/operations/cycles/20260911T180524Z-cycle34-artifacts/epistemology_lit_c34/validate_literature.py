#!/usr/bin/env python3
"""Deterministic structural validator for the detached literature package."""

from __future__ import annotations

import copy
import hashlib
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent
ID_RE = re.compile(r"^[A-Z][A-Z0-9-]*(?::[A-Za-z0-9][A-Za-z0-9._/-]*)+$")
EXPECTED_GRADES = ["speculative", "frontier", "engineering_feasible", "demonstrated"]


def reject_duplicates(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=reject_duplicates)


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def require_id(value, label):
    if not nonempty(value) or not ID_RE.fullmatch(value):
        raise ValueError(f"invalid {label}: {value!r}")


def validate_ledger(data):
    if data.get("schema_id") != "OM-EPISTEMIC-LITERATURE-LEDGER-v1":
        raise ValueError("wrong ledger schema")
    if data.get("access_date") != "2026-09-11":
        raise ValueError("wrong ledger access date")

    sources = data.get("sources")
    claims = data.get("claims")
    falsifiers = data.get("falsifiers")
    if not isinstance(sources, list) or len(sources) < 12:
        raise ValueError("too few authoritative sources")
    if not isinstance(claims, list) or len(claims) < 10:
        raise ValueError("too few linked claims")
    if not isinstance(falsifiers, list) or len(falsifiers) < 10:
        raise ValueError("too few falsifiers")

    source_ids = []
    for source in sources:
        sid = source.get("source_id")
        require_id(sid, "source_id")
        source_ids.append(sid)
        for field in ("issuer", "title", "version", "source_class", "evidence_grade", "lineage", "exact_support", "challenge_or_limitation"):
            if not nonempty(source.get(field)):
                raise ValueError(f"{sid}: missing {field}")
        if source.get("access_date") != "2026-09-11":
            raise ValueError(f"{sid}: wrong access_date")
        if not str(source.get("canonical_url", "")).startswith("https://"):
            raise ValueError(f"{sid}: canonical URL must be https")
    if len(source_ids) != len(set(source_ids)):
        raise ValueError("duplicate source_id")

    falsifier_ids = []
    for falsifier in falsifiers:
        fid = falsifier.get("falsifier_id")
        require_id(fid, "falsifier_id")
        falsifier_ids.append(fid)
        if not nonempty(falsifier.get("condition")):
            raise ValueError(f"{fid}: missing condition")
    if len(falsifier_ids) != len(set(falsifier_ids)):
        raise ValueError("duplicate falsifier_id")

    claim_ids = []
    source_set = set(source_ids)
    falsifier_set = set(falsifier_ids)
    for claim in claims:
        cid = claim.get("claim_id")
        require_id(cid, "claim_id")
        claim_ids.append(cid)
        for field in ("statement", "grade", "modality", "quantitative_statement", "boundary"):
            if not nonempty(claim.get(field)):
                raise ValueError(f"{cid}: missing {field}")
        links = claim.get("source_ids")
        if not isinstance(links, list) or not links:
            raise ValueError(f"{cid}: unlinked claim")
        unknown = set(links) - source_set
        if unknown:
            raise ValueError(f"{cid}: unknown source links {sorted(unknown)}")
        if claim.get("falsifier_id") not in falsifier_set:
            raise ValueError(f"{cid}: missing linked falsifier")
    if len(claim_ids) != len(set(claim_ids)):
        raise ValueError("duplicate claim_id")

    contradictions = data.get("contradictions_and_dissent")
    if not isinstance(contradictions, list) or len(contradictions) < 4:
        raise ValueError("too few contradictions")
    for contradiction in contradictions:
        require_id(contradiction.get("contradiction_id"), "contradiction_id")
        if contradiction.get("status") not in {"OPEN", "RESOLVED", "REJECTED"}:
            raise ValueError("invalid contradiction status")
        if not nonempty(contradiction.get("preserved_dissent")):
            raise ValueError("dissent erased")

    alternatives = data.get("alternatives")
    if not isinstance(alternatives, list) or len(alternatives) < 3:
        raise ValueError("too few alternatives")
    if sum(item.get("disposition") == "SELECTED" for item in alternatives) != 1:
        raise ValueError("exactly one alternative must be selected")

    assumptions = data.get("assumptions")
    if not isinstance(assumptions, list) or len(assumptions) < 4:
        raise ValueError("too few assumptions")
    for assumption in assumptions:
        require_id(assumption.get("assumption_id"), "assumption_id")
        for field in ("statement", "risk", "state"):
            if not nonempty(assumption.get(field)):
                raise ValueError(f"assumption missing {field}")


def validate_contract(data):
    if data.get("schema_id") != "OM-EPISTEMIC-LITERATURE-CONTRACT-v1":
        raise ValueError("wrong contract schema")
    if data.get("status") != "DETACHED_NORMATIVE_CANDIDATE_NOT_INTEGRATED":
        raise ValueError("unsafe contract status")
    grades = data.get("grades")
    if [grade.get("value") for grade in grades or []] != EXPECTED_GRADES:
        raise ValueError("closed grade sequence changed")
    for grade in grades:
        require_id(grade.get("grade_id"), "grade_id")
        if not nonempty(grade.get("definition")) or not grade.get("minimum") or not grade.get("cannot_establish"):
            raise ValueError("incomplete grade")

    modalities = {item.get("value") for item in data.get("evidence_modalities", [])}
    if modalities != {"measured_data", "evaluated_reference", "calculation", "modeled_output", "software_check", "normative_policy"}:
        raise ValueError("evidence modalities incomplete")
    axes = data.get("orthogonal_axes", {})
    for axis in ("claim_kind", "review_state", "readiness", "permission", "confidence"):
        if not isinstance(axes.get(axis), list) or not axes[axis]:
            raise ValueError(f"missing orthogonal axis {axis}")

    lifecycle_ids = {item.get("rule_id") for item in data.get("demotion_and_correction", [])}
    required_lifecycle = {"LIFE:CORRECTION:v1", "LIFE:RETRACTION:v1", "LIFE:SUPERSESSION:v1", "LIFE:REOPEN:v1"}
    if not required_lifecycle.issubset(lifecycle_ids):
        raise ValueError("lifecycle rule missing")
    forbidden_ids = {item.get("rule_id") for item in data.get("forbidden_transitions", [])}
    for required in ("FORBID:MODEL-AS-PHYSICAL:v1", "FORBID:DISSENT-ERASURE:v1", "FORBID:PERMISSION-BY-GRADE:v1"):
        if required not in forbidden_ids:
            raise ValueError(f"missing forbidden transition {required}")

    gate = data.get("gate_decision", {})
    if gate.get("vishnu") != "REJECT":
        raise ValueError("Vishnu must reject detached package")
    if gate.get("mahesh") != "DIGITAL_ONLY":
        raise ValueError("Mahesh must remain digital only")
    if gate.get("phase1") != "IN_PROGRESS" or gate.get("contract_freeze") != "REJECT":
        raise ValueError("unsafe phase/freeze state")


def mutate(ledger, contract, operation):
    ledger = copy.deepcopy(ledger)
    contract = copy.deepcopy(contract)
    if operation == "duplicate_source_id":
        ledger["sources"][1]["source_id"] = ledger["sources"][0]["source_id"]
    elif operation == "delete_source_access_date":
        del ledger["sources"][0]["access_date"]
    elif operation == "replace_url_with_http":
        ledger["sources"][0]["canonical_url"] = "http://example.invalid/source"
    elif operation == "remove_claim_sources":
        ledger["claims"][0]["source_ids"] = []
    elif operation == "inject_unknown_source_link":
        ledger["claims"][0]["source_ids"] = ["SRC:UNKNOWN:SOURCE:v1"]
    elif operation == "inject_unknown_falsifier":
        ledger["claims"][0]["falsifier_id"] = "FAL:UNKNOWN:SOURCE:v1"
    elif operation == "blank_claim_boundary":
        ledger["claims"][0]["boundary"] = ""
    elif operation == "blank_quantitative_statement":
        ledger["claims"][0]["quantitative_statement"] = ""
    elif operation == "blank_preserved_dissent":
        ledger["contradictions_and_dissent"][0]["preserved_dissent"] = ""
    elif operation == "remove_selected_alternative":
        for item in ledger["alternatives"]:
            if item["disposition"] == "SELECTED":
                item["disposition"] = "REJECT"
    elif operation == "remove_frontier_grade":
        contract["grades"] = [x for x in contract["grades"] if x["value"] != "frontier"]
    elif operation == "remove_model_modality":
        contract["evidence_modalities"] = [x for x in contract["evidence_modalities"] if x["value"] != "modeled_output"]
    elif operation == "remove_permission_axis":
        del contract["orthogonal_axes"]["permission"]
    elif operation == "remove_retraction_rule":
        contract["demotion_and_correction"] = [x for x in contract["demotion_and_correction"] if x["rule_id"] != "LIFE:RETRACTION:v1"]
    elif operation == "set_vishnu_pass":
        contract["gate_decision"]["vishnu"] = "PASS"
    elif operation == "set_mahesh_physical":
        contract["gate_decision"]["mahesh"] = "ALLOW_PHYSICAL"
    else:
        raise ValueError(f"unknown mutation operation {operation}")
    return ledger, contract


def main():
    ledger = load_json(ROOT / "claim_source_ledger.json")
    contract = load_json(ROOT / "evidence_grade_contract.json")
    fixture = load_json(ROOT / "fixtures" / "negative_mutations.json")

    checks = []
    for name, fn, value in (
        ("positive_ledger", validate_ledger, ledger),
        ("positive_contract", validate_contract, contract),
    ):
        fn(value)
        checks.append({"check_id": name, "status": "PASS"})

    mutation_results = []
    for item in fixture["mutations"]:
        mutated_ledger, mutated_contract = mutate(ledger, contract, item["operation"])
        rejected = False
        error = None
        try:
            validate_ledger(mutated_ledger)
            validate_contract(mutated_contract)
        except ValueError as exc:
            rejected = True
            error = str(exc)
        if not rejected:
            raise AssertionError(f"unsafe mutation accepted: {item['mutation_id']}")
        mutation_results.append({"mutation_id": item["mutation_id"], "status": "REJECTED_AS_EXPECTED", "reason": error})

    files = ["claim_source_ledger.json", "evidence_grade_contract.json", "fixtures/negative_mutations.json"]
    digests = {name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in files}
    result = {
        "schema_id": "OM-EPISTEMIC-LITERATURE-VALIDATION-v1",
        "run_id": "20260911T180524Z-epistemology-literature",
        "status": "PASS",
        "positive_checks": len(checks),
        "positive_passed": len(checks),
        "negative_mutations": len(mutation_results),
        "negative_rejected": len(mutation_results),
        "unsafe_accepts": 0,
        "source_count": len(ledger["sources"]),
        "claim_count": len(ledger["claims"]),
        "assumption_count": len(ledger["assumptions"]),
        "contradiction_count": len(ledger["contradictions_and_dissent"]),
        "alternative_count": len(ledger["alternatives"]),
        "falsifier_count": len(ledger["falsifiers"]),
        "checks": checks,
        "mutation_results": mutation_results,
        "input_sha256": digests,
        "interpretation": "This validates internal structure and fail-closed fixtures only; it is not source authentication, production integration, scientific reproduction, safety certification or phase completion."
    }
    output = json.dumps(result, indent=2, sort_keys=True) + "\n"
    (ROOT / "validation_results.json").write_text(output, encoding="utf-8")
    log = (
        "validation_status=PASS\n"
        f"positive_checks={len(checks)}\n"
        f"negative_mutations={len(mutation_results)}\n"
        f"negative_rejected={len(mutation_results)}\n"
        "unsafe_accepts=0\n"
        "scope=detached literature artifact structure only\n"
    )
    (ROOT / "validation.log").write_text(log, encoding="utf-8")
    print(output, end="")


if __name__ == "__main__":
    main()
