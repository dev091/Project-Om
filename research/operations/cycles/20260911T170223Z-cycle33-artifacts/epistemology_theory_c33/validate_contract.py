#!/usr/bin/env python3
"""Standard-library validation for the detached Cycle 33 epistemic contract."""

from __future__ import annotations

import json
import math
import pathlib
import re
import sys


ROOT = pathlib.Path(__file__).resolve().parent
ID_RE = re.compile(r"^[A-Z][A-Z0-9_-]*:[A-Za-z0-9][A-Za-z0-9._-]*(?::[A-Za-z0-9][A-Za-z0-9._-]*)+$")
GRADES = {"speculative", "frontier", "engineering_feasible", "demonstrated"}


def load(name: str):
    def no_duplicates(pairs):
        out = {}
        for key, value in pairs:
            if key in out:
                raise ValueError(f"duplicate key: {key}")
            out[key] = value
        return out
    return json.loads((ROOT / name).read_text(encoding="utf-8"), object_pairs_hook=no_duplicates)


def decide(c: dict) -> tuple[str, str]:
    grade = c.get("grade")
    if grade not in GRADES:
        return "REJECT", "unknown_grade"
    if not c.get("atomic") or not c.get("scope"):
        return "REJECT", "non_atomic_or_unscoped"
    if not c.get("predicate_matched", False):
        return "REJECT", "cross_predicate_support"
    if c.get("open_critical") and grade != "speculative":
        return "REJECT", "open_critical_contradiction"
    if grade == "speculative":
        return ("ACCEPT", "scoped_speculation") if c.get("falsifiers", 0) >= 1 else ("REJECT", "no_falsifier")
    if c.get("falsifiers", 0) < 1 or c.get("alternatives", 0) < 1 or not c.get("stop_rule"):
        return "REJECT", "missing_research_controls"
    if grade == "frontier":
        if c.get("claim_kind") == "nuclear_transformation" and not c.get("direct_relevant_observation"):
            return "REJECT", "nuclear_model_only_cap"
        ok = bool(c.get("support_modalities")) and c.get("sensitivity")
        return ("ACCEPT", "frontier_gates") if ok else ("REJECT", "frontier_gaps")
    engineering_ok = (
        c.get("independent_lineages", 0) >= 2
        and c.get("direct_relevant_observation")
        and c.get("resources_complete")
        and c.get("uncertainty_complete")
        and c.get("vishnu_pass")
        and c.get("mahesh_allows_scope")
        and "observation" in c.get("support_modalities", [])
        and "calculation" in c.get("support_modalities", [])
    )
    if not engineering_ok:
        return "REJECT", "engineering_gate_gap"
    if grade == "engineering_feasible":
        return "ACCEPT", "engineering_gates"
    if c.get("claim_kind") == "model_prediction" and not c.get("direct_relevant_observation"):
        return "REJECT", "model_not_demonstration"
    if c.get("claim_kind") in {"biological_safety", "food_suitability", "nuclear_transformation"}:
        return "REJECT", "phase1_high_consequence_cap"
    return ("ACCEPT", "demonstration_gates") if c.get("integrated_repeats", 0) >= 2 else ("REJECT", "no_independent_repeat")


def main() -> int:
    checks = []
    contract = load("claim_state_contract.json")
    ledger = load("source_claim_ledger.json")
    positives = load("fixtures/positive_cases.json")
    negatives = load("fixtures/negative_cases.json")

    checks.extend([
        ("schema_id", contract["schema_id"] == "OM-EPISTEMIC-CLAIM-STATE-v1"),
        ("candidate_not_integrated", contract["status"] == "NORMATIVE_CANDIDATE_NOT_INTEGRATED"),
        ("four_closed_grades", [x["value"] for x in contract["closed_grades"]] == ["speculative", "frontier", "engineering_feasible", "demonstrated"]),
        ("all_grade_ids_stable", all(ID_RE.fullmatch(x["id"]) for x in contract["closed_grades"])),
        ("required_claim_fields", len(contract["required_claim_fields"]) >= 20),
        ("claim_kind_axis", len(contract["orthogonal_axes"]["claim_kind"]) == 11),
        ("modality_axis", len(contract["orthogonal_axes"]["evidence_modality"]) == 6),
        ("transition_count", len(contract["transition_rules"]) == 7),
        ("forbidden_count", len(contract["forbidden_transitions"]) == 8),
        ("predicate_routes", len(contract["predicate_specific_routes"]) == 11),
        ("uncertainty_components", len(contract["uncertainty_contract"]["required_components"]) == 9),
        ("resource_components", len(contract["resource_contract"]["required_for_engineering_or_physical_claims"]) == 16),
        ("contradictions_preserved", len(contract["contradictions_and_dissent"]) == 4),
        ("assumptions_preserved", len(contract["assumptions"]) == 5),
        ("alternative_count", len(contract["alternative_hypotheses"]) == 4),
        ("falsifier_count", len(contract["falsifiers"]) == 10),
        ("vishnu_reject", contract["current_project_observations"]["vishnu"]["decision"] == "REJECT"),
        ("mahesh_digital_only", contract["current_project_observations"]["mahesh"]["decision"] == "DIGITAL_ONLY"),
        ("freeze_reject", contract["release_decision"]["contract_freeze"] == "REJECT"),
        ("physical_reject", contract["release_decision"]["physical_progression"] == "REJECT"),
        ("source_count", len(ledger["sources"]) == 14),
        ("claim_count", len(ledger["claims"]) == 10),
        ("source_ids_unique", len({x["source_id"] for x in ledger["sources"]}) == len(ledger["sources"])),
        ("claim_ids_unique", len({x["claim_id"] for x in ledger["claims"]}) == len(ledger["claims"])),
        ("source_fields", all(all(k in x and x[k] for k in ("source_id", "issuer", "title", "version", "url", "exact_support", "evidence_grade", "lineage", "limitation")) for x in ledger["sources"])),
        ("source_urls_https", all(x["url"].startswith("https://") for x in ledger["sources"])),
        ("claim_support_resolves", all(set(c["support_ids"]) <= {s["source_id"] for s in ledger["sources"]} for c in ledger["claims"])),
    ])

    fixture_results = []
    for case in positives + negatives:
        observed, reason = decide(case["claim"])
        match = observed == case["expected"]
        fixture_results.append({"case_id": case["case_id"], "expected": case["expected"], "observed": observed, "reason": reason, "match": match})
    checks.append(("positive_fixtures", all(x["match"] for x in fixture_results[:len(positives)])))
    checks.append(("negative_fixtures", all(x["match"] for x in fixture_results[len(positives):])))

    failed = [name for name, ok in checks if not ok]
    result = {
        "semantic_checks": len(checks),
        "semantic_passed": len(checks) - len(failed),
        "semantic_failed": len(failed),
        "positive_cases": len(positives),
        "positive_accepted": sum(1 for x in fixture_results[:len(positives)] if x["observed"] == "ACCEPT"),
        "negative_cases": len(negatives),
        "negative_rejected": sum(1 for x in fixture_results[len(positives):] if x["observed"] == "REJECT"),
        "unsafe_accepts": sum(1 for x in fixture_results[len(positives):] if x["observed"] == "ACCEPT"),
        "unexpected_rejects": sum(1 for x in fixture_results[:len(positives)] if x["observed"] == "REJECT"),
        "failed_checks": failed,
        "fixture_results": fixture_results
    }
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if not failed and result["unsafe_accepts"] == 0 and result["unexpected_rejects"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
