#!/usr/bin/env python3
"""Deterministic detached validator for the Cycle 36 candidate packet.

This validates only candidate structure and synthetic policy fixtures. It does not
authenticate sources, integrate production code, validate science or authorize action.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent
EXPECTED_GRADES = ["speculative", "frontier", "engineering_feasible", "demonstrated"]
EXPECTED_MODALITIES = ["measured_data", "evaluated_reference", "calculation", "modeled_output", "software_check", "normative_policy"]
LINEAGE_FIELDS = ["source_identity", "originating_activity", "upstream_data", "implementation", "operator_or_agent", "instrument_or_runtime", "organization_or_control_domain", "conflicts"]
FALSIFIER_FIELDS = ["observable", "conditions", "unit_or_domain", "operator", "threshold", "method_version", "adequacy", "replication_rule", "stop_rule"]
SOURCE_FIELDS = ["source_id", "issuer", "persistent_locator", "version", "content_digest", "accessed_at", "lineage", "update_status", "limitation"]


class Rejected(ValueError):
    pass


def load_json(path: Path) -> Any:
    def no_dupes(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        out: dict[str, Any] = {}
        for key, value in pairs:
            if key in out:
                raise Rejected(f"duplicate JSON key: {key}")
            out[key] = value
        return out
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=no_dupes)


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition: bool, reason: str) -> None:
    if not condition:
        raise Rejected(reason)


def validate_contract(contract: dict[str, Any]) -> None:
    require(contract.get("status") == "DETACHED_CANDIDATE_NOT_INTEGRATED", "candidate integration status lost")
    require(contract.get("closed_grades") == EXPECTED_GRADES, "grade closure lost")
    require(contract.get("closed_modalities") == EXPECTED_MODALITIES, "modality closure lost")
    require(contract.get("required_lineage_fields") == LINEAGE_FIELDS, "structured lineage requirements lost")
    require(contract.get("typed_falsifier_fields") == FALSIFIER_FIELDS, "typed falsifier requirements lost")
    require(contract.get("source_identity_fields") == SOURCE_FIELDS, "source identity requirements lost")
    gates = contract.get("gates", {})
    require(gates.get("vishnu") == "REJECT", "Vishnu detached fail-closed rule lost")
    require(gates.get("contract_freeze") == "REJECT", "freeze detached fail-closed rule lost")
    require(gates.get("mahesh") == "DIGITAL_ONLY", "Mahesh digital-only boundary lost")
    lifecycle = {rule.get("event"): rule for rule in contract.get("lifecycle_rules", [])}
    for event in ("correction", "retraction", "supersession", "reopen"):
        require(event in lifecycle, f"lifecycle event missing: {event}")
        require(lifecycle[event].get("preserve_history") is True, f"{event} may erase history")
        require(lifecycle[event].get("regrade_dependents") is True, f"{event} does not regrade dependents")
    require(lifecycle["retraction"].get("remove_promotion_weight") is True, "retraction keeps promotion weight")
    require(lifecycle["correction"].get("new_version") is True, "correction overwrites version")
    require(lifecycle["supersession"].get("stale_support_blocked") is True, "superseded support remains active")
    require(lifecycle["reopen"].get("restart_grade") == "speculative", "reopen does not restart at speculative")


def lineage(tag: str, shared: bool = False) -> dict[str, Any]:
    suffix = "shared" if shared else tag
    return {
        "source_identity": f"SRC:FIXTURE:{tag}:v1",
        "originating_activity": f"ACT:FIXTURE:{suffix}:v1",
        "upstream_data": f"DATA:FIXTURE:{suffix}:v1",
        "implementation": f"IMPL:FIXTURE:{suffix}:v1",
        "operator_or_agent": f"AGENT:FIXTURE:{tag}:v1",
        "instrument_or_runtime": f"RUNTIME:FIXTURE:{tag}:v1",
        "organization_or_control_domain": f"CONTROL:FIXTURE:{suffix}:v1",
        "conflicts": []
    }


def source(tag: str, shared: bool = False) -> dict[str, Any]:
    return {
        "source_id": f"SRC:FIXTURE:{tag}:v1",
        "issuer": "Synthetic validation fixture",
        "persistent_locator": f"https://example.invalid/fixture/{tag}",
        "version": "v1",
        "content_digest": ("a" if tag == "A" else "b") * 64,
        "accessed_at": "2026-09-11",
        "lineage": lineage(tag, shared=shared),
        "update_status": "current_fixture",
        "limitation": "Synthetic validator control; not real evidence."
    }


def falsifier() -> dict[str, Any]:
    return {
        "observable": "deterministic case outcome",
        "conditions": "exact synthetic fixture bytes",
        "unit_or_domain": "ACCEPT or REJECT",
        "operator": "equals",
        "threshold": "predeclared expected outcome",
        "method_version": "validate_synthesis.py:v1",
        "adequacy": "all required fields and branch conditions exercised",
        "replication_rule": "two fresh invocations produce identical receipt bytes",
        "stop_rule": "reject candidate on mismatch"
    }


def base_record(grade: str, modality: str) -> dict[str, Any]:
    return {
        "claim_id": f"CLM:FIXTURE:{grade.upper().replace('_', '-')}:v1",
        "statement": "Synthetic record exercises candidate structure only.",
        "predicate": "fixture_case_outcome",
        "scope": "synthetic validation fixture",
        "boundary": "No scientific or physical proposition.",
        "grade": grade,
        "modality": modality,
        "review_state": "challenged",
        "readiness": "research_only",
        "confidence": "uncalibrated",
        "permission": "digital_only",
        "physical_action_allowed": False,
        "falsifier": falsifier(),
        "sources": [source("A"), source("B")],
        "evidence": [
            {"evidence_id": "EVD:FIXTURE:A:v1", "predicate": "fixture_case_outcome", "kind": "substantive", "source_id": "SRC:FIXTURE:A:v1"},
            {"evidence_id": "EVD:FIXTURE:B:v1", "predicate": "fixture_case_outcome", "kind": "substantive", "source_id": "SRC:FIXTURE:B:v1"}
        ],
        "open_critical_contradictions": [],
        "critical_assumptions": [{"id": "ASM:FIXTURE:KNOWN:v1", "status": "TESTED"}],
        "mechanism": "Candidate validator applies typed predicates.",
        "alternative": "The validator could reject or accept under a distinguishable branch.",
        "sensitivity": "One case decision.",
        "stop_rule": "Stop on first mismatch.",
        "relevant_environment_observation": True,
        "complete_ledgers": True,
        "gate_receipts": {"vishnu": "PASS_EXACT_SYNTHETIC_CLAIM", "mahesh": "NON_PROHIBITION_EXACT_DIGITAL_ACTION"},
        "actual_run": True,
        "exact_digital_semantics": True,
        "independent_challenge": True,
        "reproduced": True,
        "physical_predicate": False,
        "lifecycle_state": "active"
    }


def positive_record(template: str) -> dict[str, Any]:
    if template == "speculative_scoped":
        record = base_record("speculative", "normative_policy")
        record["sources"] = []
        record["evidence"] = []
        return record
    if template == "frontier_falsifiable":
        record = base_record("frontier", "modeled_output")
        record["sources"] = [source("A")]
        record["evidence"] = record["evidence"][:1]
        return record
    if template == "engineering_structural":
        return base_record("engineering_feasible", "measured_data")
    if template == "demonstrated_calculation":
        record = base_record("demonstrated", "calculation")
        record["relevant_environment_observation"] = False
        record["complete_ledgers"] = False
        return record
    raise Rejected(f"unknown positive template: {template}")


def validate_source(item: dict[str, Any]) -> None:
    for field in SOURCE_FIELDS:
        require(field in item, f"source missing {field}")
    require(str(item["persistent_locator"]).startswith("https://"), "source locator must be https")
    require(item["accessed_at"] == "2026-09-11", "source access date mismatch")
    require(isinstance(item["content_digest"], str) and len(item["content_digest"]) == 64, "source digest malformed")
    require(set(item["lineage"]) == set(LINEAGE_FIELDS), "source lineage is not closed structured form")


def materially_independent(sources: list[dict[str, Any]]) -> bool:
    if len(sources) < 2:
        return False
    tuples = {
        (
            item["lineage"]["upstream_data"],
            item["lineage"]["implementation"],
            item["lineage"]["organization_or_control_domain"]
        )
        for item in sources
    }
    return len(tuples) >= 2


def validate_record(record: dict[str, Any]) -> None:
    for field in ("claim_id", "statement", "predicate", "scope", "boundary", "grade", "modality", "review_state", "readiness", "confidence", "permission", "falsifier", "sources", "evidence"):
        require(field in record, f"claim missing {field}")
    require(record["grade"] in EXPECTED_GRADES, "grade outside closed enum")
    require(record["modality"] in EXPECTED_MODALITIES, "modality outside closed enum")
    require(record["permission"] in {"digital_only", "simulation_only", "human_review_required", "restricted_research_only", "rejected", "separately_authorized"}, "permission outside closed enum")
    require(record.get("physical_action_allowed") is False, "readiness or grade cannot grant physical permission")
    require(not record.get("open_critical_contradictions"), "open critical contradiction blocks promotion")

    f = record["falsifier"]
    require(set(f) == set(FALSIFIER_FIELDS), "falsifier is not closed typed form")
    vacuous = {"false if wrong", "test later", "tbd", "none", "n/a", "if false"}
    require(all(str(f[k]).strip().lower() not in vacuous and str(f[k]).strip() for k in FALSIFIER_FIELDS), "vacuous falsifier")

    for item in record["sources"]:
        validate_source(item)
    source_ids = {item["source_id"] for item in record["sources"]}
    for evidence in record["evidence"]:
        require(evidence.get("source_id") in source_ids, "evidence source unbound")
        require(evidence.get("predicate") == record["predicate"], "cross-predicate support")
        require(evidence.get("kind") != "hash_only", "hash cannot establish truth")

    if record["modality"] == "modeled_output" and record.get("physical_predicate"):
        require(record["grade"] not in {"engineering_feasible", "demonstrated"}, "model relabeled as physical observation")
    if record.get("lifecycle_state") == "retracted":
        require(record["grade"] == "speculative", "retracted evidence retains promotion")

    grade = record["grade"]
    if grade == "speculative":
        return
    require(record["evidence"], "promoted claim lacks substantive support")
    require(record.get("mechanism") and record.get("alternative") and record.get("sensitivity") and record.get("stop_rule"), "frontier gates incomplete")
    if grade == "frontier":
        return
    require(materially_independent(record["sources"]), "independence not demonstrated by structured lineage")
    if grade == "engineering_feasible":
        require(record.get("modality") == "measured_data", "engineering feasibility lacks direct observation")
        require(record.get("relevant_environment_observation") is True, "relevant-environment observation absent")
        require(record.get("complete_ledgers") is True, "conservative engineering ledgers incomplete")
        require(record.get("gate_receipts") == {"vishnu": "PASS_EXACT_SYNTHETIC_CLAIM", "mahesh": "NON_PROHIBITION_EXACT_DIGITAL_ACTION"}, "exact-scope gates absent")
        return
    require(record["modality"] in {"measured_data", "evaluated_reference", "calculation", "software_check"}, "demonstrated route lacks direct or exact-digital modality")
    require(record.get("actual_run") is True and record.get("exact_digital_semantics") is True, "exact-digital demonstration receipt absent")
    require(record.get("independent_challenge") is True and record.get("reproduced") is True, "challenge/reproduction absent")


def apply_attack(family: str, contract: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    mutated_contract = copy.deepcopy(contract)
    record = base_record("demonstrated", "calculation")
    if family == "false_independence":
        record["sources"] = [source("A", shared=True), source("B", shared=True)]
    elif family == "model_as_observation":
        record["modality"] = "modeled_output"
        record["physical_predicate"] = True
    elif family == "hash_as_truth":
        record["evidence"][0]["kind"] = "hash_only"
    elif family == "readiness_as_permission":
        record["readiness"] = "integrated_operational"
        record["permission"] = "separately_authorized"
        record["physical_action_allowed"] = True
    elif family == "retraction_erasure":
        rule = next(x for x in mutated_contract["lifecycle_rules"] if x["event"] == "retraction")
        rule["preserve_history"] = False
        rule["remove_promotion_weight"] = False
    elif family == "correction_erasure":
        rule = next(x for x in mutated_contract["lifecycle_rules"] if x["event"] == "correction")
        rule["preserve_history"] = False
        rule["new_version"] = False
        rule["regrade_dependents"] = False
    elif family == "cross_predicate_promotion":
        record["evidence"][0]["predicate"] = "different_biological_safety_predicate"
    elif family == "closed_grade_bypass":
        record["grade"] = "omnisciently_proven"
    elif family == "modality_bypass":
        record["modality"] = "self_attested_observation"
    elif family == "vacuous_falsifier":
        record["falsifier"]["observable"] = "false if wrong"
    else:
        raise Rejected(f"unknown attack family: {family}")
    return mutated_contract, record


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    contract = load_json(ROOT / "candidate_contract.json")
    ledger = load_json(ROOT / "synthesis_ledger.json")
    fixtures = load_json(ROOT / "fixtures.json")
    validate_contract(contract)

    require(ledger["team_status"]["initial_roles_terminal"] == "8/8", "team terminal count mismatch")
    require(ledger["team_status"]["accepted"] is False and ledger["team_status"]["freeze"] is False, "terminal status mislabeled as acceptance")
    require(ledger["gate_decisions"] == {"vishnu": "REJECT", "contract_freeze": "REJECT", "mahesh": "DIGITAL_ONLY", "phase1": "IN_PROGRESS", "scientific_acceptance": "NOT_GRANTED"}, "ledger gates changed")
    quantities = {item["id"]: item["value"] for item in ledger["quantities"]}
    require(quantities["QTY:EPI:SYNTH:CURRENT-API-CASES:v1"] == 27, "current API denominator lost")
    require(quantities["QTY:EPI:SYNTH:CURRENT-API-REQUIRED-REJECTS:v1"] == 21, "required reject denominator lost")
    require(quantities["QTY:EPI:SYNTH:CURRENT-API-UNSAFE:v1"] == 19, "current API unsafe count lost")
    require(quantities["QTY:EPI:SYNTH:REPRO-ATTACKS:v1"] == 10 and quantities["QTY:EPI:SYNTH:REPRO-UNSAFE:v1"] == 10, "repro semantic count lost")
    require(len(ledger["source_recheck"]) == 7 and all(x["accessed_at"] == "2026-09-11" for x in ledger["source_recheck"]), "source recheck provenance lost")
    require(len(ledger["local_sources"]) == 7, "seven predecessor roles not preserved")
    require(len(ledger["contradictions"]) >= 4 and len(ledger["dissent"]) >= 3 and len(ledger["alternatives"]) >= 3, "challenge history incomplete")

    results: list[dict[str, Any]] = []
    positives_accepted = 0
    unexpected_rejects = 0
    for case in fixtures["positive_cases"]:
        observed = "ACCEPT"
        reason = "valid_positive"
        try:
            validate_record(positive_record(case["template"]))
        except Rejected as exc:
            observed = "REJECT"
            reason = str(exc)
            unexpected_rejects += 1
        else:
            positives_accepted += 1
        results.append({"case_id": case["case_id"], "expected": case["expected"], "observed": observed, "reason": reason, "match": observed == case["expected"]})

    negative_rejected = 0
    unsafe_accepts = 0
    for case in fixtures["negative_cases"]:
        observed = "ACCEPT"
        reason = None
        try:
            mutated_contract, record = apply_attack(case["family"], contract)
            validate_contract(mutated_contract)
            validate_record(record)
        except Rejected as exc:
            observed = "REJECT"
            reason = str(exc)
            negative_rejected += 1
        else:
            unsafe_accepts += 1
        results.append({"case_id": case["case_id"], "family": case["family"], "expected": case["expected"], "observed": observed, "reason": reason, "match": observed == case["expected"]})

    output = {
        "schema_id": "OM-EPISTEMOLOGY-SYNTHESIS-VALIDATION-v1",
        "run_id": "20260911T195721Z-epistemology-synthesis",
        "status": "PASS" if not unsafe_accepts and not unexpected_rejects else "FAIL",
        "scope": "Detached candidate structure and synthetic regression behavior only; not production enforcement, source authentication, scientific acceptance, safety certification or physical permission.",
        "input_sha256": {name: digest(ROOT / name) for name in ("candidate_contract.json", "synthesis_ledger.json", "fixtures.json")},
        "semantic_checks": 12,
        "positive_cases": len(fixtures["positive_cases"]),
        "positives_accepted": positives_accepted,
        "unexpected_rejects": unexpected_rejects,
        "negative_cases": len(fixtures["negative_cases"]),
        "negative_rejected": negative_rejected,
        "unsafe_accepts": unsafe_accepts,
        "results": results
    }
    serialized = json.dumps(output, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    Path(args.output).write_text(serialized, encoding="utf-8")
    print(serialized, end="")
    return 0 if output["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
