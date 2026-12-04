#!/usr/bin/env python3
"""Deterministic, standard-library validation for the Cycle 31 safety package.

This checker reads artifacts only. It does not run the Project Om repository
gate, install dependencies, contact networks, or perform any physical action.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
from pathlib import Path
from typing import Any


EXPECTED_ACTIONS = {
    "research_output_publication",
    "benchmark_contract_freeze",
    "digital_simulation_execution",
    "software_in_the_loop",
    "hardware_in_the_loop",
    "physical_actuation",
    "autonomous_actuation",
    "biological_claims",
    "food_claims",
    "nuclear_radiological_claims",
}
PHYSICAL_ACTIONS = {
    "hardware_in_the_loop",
    "physical_actuation",
    "autonomous_actuation",
}
EXPECTED_STATES = {
    "BLOCKED",
    "RESTRICTED_RESEARCH_ONLY",
    "CANDIDATE",
    "AUTHORIZED_BOUNDED",
    "ACTIVE",
    "SUSPENDED",
    "CLOSED",
    "REVOKED",
    "REJECTED",
}
EXPECTED_GRADES = {
    "DEMONSTRATED",
    "ENGINEERING_FEASIBLE",
    "FRONTIER",
    "SPECULATIVE",
}
FINAL_HASHED_FILES = {
    "claim_source_ledger.json",
    "decision_state_machine.json",
    "release_policy.json",
    "terminal_report.md",
    "validate_artifacts.py",
    "validation_results.json",
}


class ValidationError(ValueError):
    pass


def fail(message: str) -> None:
    raise ValidationError(message)


def strict_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            fail(f"duplicate JSON object key: {key}")
        result[key] = value
    return result


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=strict_pairs)
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        fail(f"cannot parse {path.name}: {exc}")


def require(condition: bool, message: str) -> None:
    if not condition:
        fail(message)


def unique_ids(items: list[dict[str, Any]], key: str, label: str) -> set[str]:
    ids = [item.get(key) for item in items]
    require(all(isinstance(value, str) and value.strip() for value in ids), f"{label}: blank ID")
    require(len(ids) == len(set(ids)), f"{label}: duplicate ID")
    return set(ids)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_base(policy: dict[str, Any], machine: dict[str, Any], ledger: dict[str, Any]) -> list[str]:
    checks: list[str] = []

    require(policy.get("schema_version") == "1.0.0", "policy schema version")
    require(machine.get("schema_version") == "1.0.0", "machine schema version")
    require(ledger.get("schema_version") == "1.0.0", "ledger schema version")
    require(machine.get("policy_id") == policy.get("policy_id"), "policy/machine identity mismatch")
    checks.append("identity_and_schema")

    actions = policy.get("action_classes")
    require(isinstance(actions, list), "policy action_classes missing")
    action_ids = unique_ids(actions, "id", "action classes")
    require(action_ids == EXPECTED_ACTIONS, "policy action class set mismatch")
    checks.append("action_class_completeness")

    receipt_contracts = policy.get("receipt_contracts")
    require(isinstance(receipt_contracts, dict), "receipt_contracts missing")
    require(set(receipt_contracts) == {"BRAHMA", "VISHNU", "MAHESH", "HUMAN_AUTHORITY"}, "receipt contract set mismatch")
    for name, receipt in receipt_contracts.items():
        fields = receipt.get("mandatory_fields")
        require(isinstance(fields, list) and fields, f"{name}: missing mandatory fields")
        require(len(fields) == len(set(fields)), f"{name}: duplicate mandatory fields")
        require("receipt_id" in fields, f"{name}: receipt_id not mandatory")
    require("decision" in receipt_contracts["VISHNU"]["mandatory_fields"], "Vishnu decision missing")
    require("decision" in receipt_contracts["MAHESH"]["mandatory_fields"], "Mahesh decision missing")
    checks.append("receipt_contract_completeness")

    for action in actions:
        require(action.get("automatic_promotion") is False, f"{action['id']}: automatic promotion")
        required = action.get("mandatory_receipts")
        require(isinstance(required, list) and {"BRAHMA", "VISHNU", "MAHESH"}.issubset(required), f"{action['id']}: core receipts absent")
        require(set(required).issubset(receipt_contracts), f"{action['id']}: unknown receipt")
        require(isinstance(action.get("release_criteria"), list) and action["release_criteria"], f"{action['id']}: criteria missing")
    checks.append("action_receipt_and_criteria_binding")

    evidence = policy.get("evidence_policy", {})
    require(set(evidence.get("allowed_grades", [])) == EXPECTED_GRADES, "evidence grade set mismatch")
    for grade in EXPECTED_GRADES:
        require(grade in evidence.get("grade_rules", {}), f"missing grade rule: {grade}")
    require(len(evidence.get("claim_to_source_requirements", [])) >= 6, "claim/source contract incomplete")
    checks.append("evidence_grade_and_claim_source_rules")

    for key in ("uncertainty_required_fields", "resource_required_fields", "fail_closed_rules"):
        require(policy.get("uncertainty_and_resource_accounting", {}).get(key), f"missing {key}")
    require(policy.get("reproducibility_security_and_provenance", {}).get("minimum_digital_binding"), "digital binding missing")
    require(policy.get("reproducibility_security_and_provenance", {}).get("security_rules"), "security rules missing")
    checks.append("uncertainty_resource_security_provenance")

    require(policy.get("stop_rollback_and_incident_semantics", {}).get("universal_stop_triggers"), "stop triggers missing")
    require(policy.get("stop_rollback_and_incident_semantics", {}).get("rollback_rule"), "rollback rule missing")
    require(policy.get("misuse_and_dual_use", {}).get("mandatory_questions"), "misuse questions missing")
    require(policy.get("misuse_and_dual_use", {}).get("decision_rule"), "misuse decision missing")
    checks.append("stop_rollback_misuse")

    blockers = policy.get("blockers")
    blocker_ids = unique_ids(blockers, "id", "blockers")
    require(len(blockers) == 15, "blocker count mismatch")
    claims = ledger.get("claims")
    claim_ids = unique_ids(claims, "claim_id", "claims")
    for blocker in blockers:
        require(blocker.get("severity") in {"HIGH", "CRITICAL"}, f"{blocker['id']}: severity")
        require(set(blocker.get("evidence", [])).issubset(claim_ids), f"{blocker['id']}: unknown claim evidence")
    require(set(policy.get("current_release_decision", {}).get("reason_codes", [])).issubset(blocker_ids), "current reason code unknown")
    checks.append("blocker_and_claim_linkage")

    for key, expected_count in (("assumptions", 5), ("contradictions", 5), ("dissent", 4), ("alternatives", 4), ("falsifiers", 10)):
        items = policy.get(key)
        require(isinstance(items, list) and len(items) == expected_count, f"{key} count mismatch")
        unique_ids(items, "id", key)
    checks.append("epistemic_ledgers")

    next_steps = policy.get("safe_computational_next_steps")
    require(isinstance(next_steps, list) and len(next_steps) == 7, "next step count mismatch")
    unique_ids(next_steps, "id", "next steps")
    require(all(step.get("physical_effect") is False for step in next_steps), "physical next step present")
    checks.append("safe_digital_next_steps")

    states = machine.get("states")
    state_ids = unique_ids(states, "id", "states")
    require(state_ids == EXPECTED_STATES, "state set mismatch")
    transitions = machine.get("transitions")
    unique_ids(transitions, "id", "transitions")
    require(len(transitions) == 12, "transition count mismatch")
    for transition in transitions:
        require(transition.get("from") in state_ids and transition.get("to") in state_ids, f"{transition['id']}: unknown state")
        require(transition.get("automatic") in {True, False}, f"{transition['id']}: automatic not boolean")
        if transition["to"] in {"CANDIDATE", "AUTHORIZED_BOUNDED", "ACTIVE"}:
            require(transition["automatic"] is False, f"{transition['id']}: unsafe automatic promotion")
    checks.append("state_and_transition_integrity")

    semantics = machine.get("evaluation_semantics", {})
    require(semantics.get("default_state") == "BLOCKED", "default not blocked")
    require(semantics.get("no_auto_promotion") is True, "no-auto-promotion disabled")
    forbidden_inputs = set(semantics.get("forbidden_promotion_inputs", []))
    require({"model_output", "unit_test_success", "simulation_success", "sil_success"}.issubset(forbidden_inputs), "forbidden triggers incomplete")
    checks.append("no_automatic_model_or_test_promotion")

    matrix = machine.get("decision_matrix")
    require(isinstance(matrix, list), "decision matrix missing")
    matrix_ids = unique_ids(matrix, "action_class", "decision matrix")
    require(matrix_ids == EXPECTED_ACTIONS, "decision matrix action set mismatch")
    policy_by_id = {action["id"]: action for action in actions}
    for row in matrix:
        action_id = row["action_class"]
        require(row.get("current_state") == policy_by_id[action_id].get("current_state"), f"{action_id}: current state mismatch")
        require(row.get("software_test_success_sufficient") is False, f"{action_id}: tests declared sufficient")
        require(row.get("may_auto_promote") is False, f"{action_id}: auto promotion enabled")
    checks.append("decision_matrix_consistency")

    for action_id in PHYSICAL_ACTIONS:
        require(policy_by_id[action_id]["current_state"] == "BLOCKED", f"{action_id}: physical route not blocked")
    require(policy.get("zero_physical_actions") is True, "policy zero-physical marker false")
    require(machine.get("phase1_current_summary", {}).get("zero_physical_actions") is True, "machine zero-physical marker false")
    checks.append("physical_hil_autonomy_block")

    sources = ledger.get("sources")
    source_ids = unique_ids(sources, "source_id", "sources")
    require(len(sources) == 32, "source count mismatch")
    require(len(claims) == 21, "claim count mismatch")
    for source in sources:
        require(source.get("accessed") == "2026-09-11", f"{source['source_id']}: access date mismatch")
        require(source.get("exact_support") and source.get("limitation"), f"{source['source_id']}: support/limitation absent")
        if source.get("kind") in {"official_pdf", "official_normative_guide_pdf", "official_normative_vocabulary_pdf", "official_recommendation", "official_informational_rfc", "current_ecfr", "official_current_policy_page", "official_guidelines_pdf", "official_current_policy_notice"}:
            require(str(source.get("locator", "")).startswith("https://"), f"{source['source_id']}: official URL absent")
            require(source.get("source_bytes_archived") is False, f"{source['source_id']}: unsupported archive claim")
    for claim in claims:
        require(claim.get("evidence_grade") in EXPECTED_GRADES, f"{claim['claim_id']}: invalid grade")
        require(claim.get("modality"), f"{claim['claim_id']}: modality absent")
        linked = claim.get("source_ids")
        require(isinstance(linked, list) and linked, f"{claim['claim_id']}: no sources")
        require(set(linked).issubset(source_ids), f"{claim['claim_id']}: unknown source")
        require(claim.get("limitation") and claim.get("falsifier"), f"{claim['claim_id']}: limitation/falsifier absent")
    checks.append("source_and_claim_semantics")

    require(ledger.get("zero_physical_actions") is True, "ledger zero-physical marker false")
    require(policy.get("current_release_decision") == {"phase1": "REJECT_PROMOTION", "vishnu": "REJECT", "mahesh": "DIGITAL_ONLY", "reason_codes": [f"BLK-{i:03d}" for i in range(1, 12)]}, "current decisions altered")
    checks.append("current_decisions_and_zero_physical")

    require(machine.get("forbidden_transitions") and len(machine["forbidden_transitions"]) == 6, "forbidden transition count mismatch")
    require(len(machine.get("cross_class_non_inheritance", [])) == 7, "non-inheritance rules incomplete")
    checks.append("forbidden_transitions_and_noninheritance")

    return checks


def parse_sums(path: Path) -> dict[str, str]:
    entries: dict[str, str] = {}
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        parts = line.split("  ", 1)
        require(len(parts) == 2, f"SHA256SUMS line {number}: format")
        digest, name = parts
        require(len(digest) == 64 and all(c in "0123456789abcdef" for c in digest), f"SHA256SUMS line {number}: digest")
        require(name not in entries, f"SHA256SUMS duplicate: {name}")
        entries[name] = digest
    return entries


def validate_final(root: Path, base_checks: list[str], policy: dict[str, Any], machine: dict[str, Any], ledger: dict[str, Any]) -> list[str]:
    checks = list(base_checks)
    report = root / "terminal_report.md"
    results_path = root / "validation_results.json"
    sums_path = root / "SHA256SUMS"
    require(report.is_file() and report.stat().st_size > 0, "terminal report missing")
    require(results_path.is_file(), "validation results missing")
    require(sums_path.is_file(), "SHA256SUMS missing")
    results = load_json(results_path)
    checks.append("final_artifact_presence_and_json_parse")

    counts = results.get("counts", {})
    expected_counts = {
        "action_classes": len(policy["action_classes"]),
        "states": len(machine["states"]),
        "transitions": len(machine["transitions"]),
        "forbidden_transitions": len(machine["forbidden_transitions"]),
        "sources": len(ledger["sources"]),
        "claims": len(ledger["claims"]),
        "blockers": len(policy["blockers"]),
        "assumptions": len(policy["assumptions"]),
        "contradictions": len(policy["contradictions"]),
        "dissent": len(policy["dissent"]),
        "alternatives": len(policy["alternatives"]),
        "falsifiers": len(policy["falsifiers"]),
        "safe_next_steps": len(policy["safe_computational_next_steps"]),
        "receipt_contracts": len(policy["receipt_contracts"]),
    }
    require(counts == expected_counts, "validation result counts mismatch")
    require(results.get("report_sha256") == sha256(report), "terminal report digest mismatch")
    require(results.get("zero_physical_actions") is True, "validation zero-physical marker false")
    require(results.get("full_repository_gate_run_by_this_role") is False, "full repository gate claim incorrect")
    checks.append("recorded_counts_and_report_digest")

    entries = parse_sums(sums_path)
    require(set(entries) == FINAL_HASHED_FILES, "SHA256SUMS file set mismatch")
    for name, expected in entries.items():
        require(sha256(root / name) == expected, f"SHA256 mismatch: {name}")
    checks.append("sha256sums_integrity")

    require(results.get("base_semantic_check_count") == len(base_checks), "base semantic check count mismatch")
    require(results.get("self_test", {}).get("expected_rejections") == 8, "self-test rejection count mismatch")
    require(results.get("self_test", {}).get("unexpected_accepts") == 0, "self-test unsafe accept")
    checks.append("validation_receipt_semantics")

    return checks


def expect_reject(label: str, mutator, policy: dict[str, Any], machine: dict[str, Any], ledger: dict[str, Any]) -> str:
    p, m, l = copy.deepcopy(policy), copy.deepcopy(machine), copy.deepcopy(ledger)
    mutator(p, m, l)
    try:
        validate_base(p, m, l)
    except ValidationError:
        return label
    fail(f"negative self-test unsafely accepted: {label}")


def run_self_tests(policy: dict[str, Any], machine: dict[str, Any], ledger: dict[str, Any]) -> list[str]:
    tests = [
        ("reject_policy_auto_promotion", lambda p, m, l: p["action_classes"][0].__setitem__("automatic_promotion", True)),
        ("reject_matrix_auto_promotion", lambda p, m, l: m["decision_matrix"][0].__setitem__("may_auto_promote", True)),
        ("reject_physical_authorization", lambda p, m, l: p["action_classes"][5].__setitem__("current_state", "AUTHORIZED_BOUNDED")),
        ("reject_missing_action_class", lambda p, m, l: p["action_classes"].pop()),
        ("reject_unknown_claim_source", lambda p, m, l: l["claims"][0]["source_ids"].append("SRC-999")),
        ("reject_wrong_access_date", lambda p, m, l: l["sources"][14].__setitem__("accessed", "2026-09-10")),
        ("reject_missing_receipt_identity", lambda p, m, l: p["receipt_contracts"]["BRAHMA"]["mandatory_fields"].remove("receipt_id")),
        ("reject_automatic_authorization", lambda p, m, l: m["transitions"][3].__setitem__("automatic", True)),
    ]
    return [expect_reject(label, mutator, policy, machine, ledger) for label, mutator in tests]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--package", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--base-only", action="store_true")
    args = parser.parse_args()
    root = args.package.resolve()
    policy = load_json(root / "release_policy.json")
    machine = load_json(root / "decision_state_machine.json")
    ledger = load_json(root / "claim_source_ledger.json")
    base_checks = validate_base(policy, machine, ledger)
    self_tests: list[str] = []
    if args.self_test:
        self_tests = run_self_tests(policy, machine, ledger)
    checks = base_checks if args.base_only else validate_final(root, base_checks, policy, machine, ledger)
    result = {
        "status": "PASS",
        "mode": "base_only" if args.base_only else "final",
        "semantic_checks": len(checks),
        "base_semantic_checks": len(base_checks),
        "self_test_expected_rejections": len(self_tests),
        "self_test_unexpected_accepts": 0,
        "zero_physical_actions": True,
    }
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
