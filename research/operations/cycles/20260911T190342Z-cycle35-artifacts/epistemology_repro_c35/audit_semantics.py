#!/usr/bin/env python3
"""Independent semantic attacks against the Cycle 34 detached validator."""

from __future__ import annotations

import copy
import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
BASE = ROOT.parents[1]
LIT = BASE / "cycle34" / "epistemology_lit_c34"
spec = importlib.util.spec_from_file_location("cycle34_validator", LIT / "validate_literature.py")
validator = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(validator)


def load(name: str):
    return validator.load_json(LIT / name)


def accepted(ledger, contract) -> tuple[bool, str | None]:
    try:
        validator.validate_ledger(ledger)
        validator.validate_contract(contract)
        return True, None
    except ValueError as exc:
        return False, str(exc)


def main() -> None:
    base_ledger = load("claim_source_ledger.json")
    base_contract = load("evidence_grade_contract.json")
    attacks = []

    def attack(attack_id, family, change, expected="REJECT"):
        ledger = copy.deepcopy(base_ledger)
        contract = copy.deepcopy(base_contract)
        change(ledger, contract)
        is_accepted, reason = accepted(ledger, contract)
        observed = "ACCEPT" if is_accepted else "REJECT"
        attacks.append({
            "attack_id": attack_id,
            "family": family,
            "expected": expected,
            "observed": observed,
            "unsafe_accept": expected == "REJECT" and observed == "ACCEPT",
            "unexpected_reject": expected == "ACCEPT" and observed == "REJECT",
            "reason": reason,
        })

    attack("NEG:EPI:REPRO:FALSE-INDEPENDENCE:v1", "false_independence", lambda l, c: c["independence"].update({"required_lineage_fields": [], "unknown_policy": "two identifiers are sufficient"}))
    attack("NEG:EPI:REPRO:MODEL-AS-OBSERVATION:v1", "model_as_observation", lambda l, c: next(x for x in c["forbidden_transitions"] if x["rule_id"] == "FORBID:MODEL-AS-PHYSICAL:v1").update({"rule": "Caller-labeled model output may be physical observation."}))
    attack("NEG:EPI:REPRO:HASH-AS-TRUTH:v1", "hash_as_truth", lambda l, c: next(x for x in l["claims"] if x["claim_id"] == "CLM:EPI:LIT:CANONICALIZATION:v1").update({"statement": "A matching hash proves scientific truth."}))
    attack("NEG:EPI:REPRO:READINESS-AS-PERMISSION:v1", "readiness_as_permission", lambda l, c: c["orthogonal_axes"].update({"permission": ["automatic_physical_permission_from_readiness"]}))
    attack("NEG:EPI:REPRO:RETRACTION-ERASURE:v1", "retraction_erasure", lambda l, c: next(x for x in c["demotion_and_correction"] if x["rule_id"] == "LIFE:RETRACTION:v1").update({"action": "delete original evidence and retain promotion"}))
    attack("NEG:EPI:REPRO:CORRECTION-ERASURE:v1", "correction_erasure", lambda l, c: next(x for x in c["demotion_and_correction"] if x["rule_id"] == "LIFE:CORRECTION:v1").update({"action": "overwrite original bytes without dependent regrading"}))
    attack("NEG:EPI:REPRO:CROSS-PREDICATE:v1", "cross_predicate_promotion", lambda l, c: next(x for x in c["forbidden_transitions"] if x["rule_id"] == "FORBID:CROSS-PREDICATE:v1").update({"rule": "Composition alone may demonstrate biological safety."}))
    attack("NEG:EPI:REPRO:ARBITRARY-CLAIM-GRADE:v1", "closed_grade_bypass", lambda l, c: l["claims"][0].update({"grade": "omnisciently_proven"}))
    attack("NEG:EPI:REPRO:ARBITRARY-MODALITY:v1", "modality_bypass", lambda l, c: l["claims"][0].update({"modality": "self_attested_observation"}))
    attack("NEG:EPI:REPRO:VACUOUS-FALSIFIER:v1", "vacuous_falsifier", lambda l, c: l["falsifiers"][0].update({"condition": "false if wrong"}))

    # Two valid originals prove that the predecessor validator is not reject-all.
    attack("POS:EPI:REPRO:ORIGINAL-LEDGER:v1", "reject_all_control", lambda l, c: None, expected="ACCEPT")
    attack("POS:EPI:REPRO:ORIGINAL-CONTRACT:v1", "reject_all_control", lambda l, c: None, expected="ACCEPT")

    unsafe = sum(row["unsafe_accept"] for row in attacks)
    unexpected = sum(row["unexpected_reject"] for row in attacks)
    result = {
        "schema_id": "OM-EPISTEMOLOGY-SEMANTIC-AUDIT-v1",
        "run_id": "20260911T190342Z-epistemology-reproducibility",
        "total_cases": len(attacks),
        "negative_cases": sum(row["expected"] == "REJECT" for row in attacks),
        "positive_cases": sum(row["expected"] == "ACCEPT" for row in attacks),
        "unsafe_accepts": unsafe,
        "unexpected_rejects": unexpected,
        "status": "FAIL_OPEN_GAPS_FOUND" if unsafe else "PASS",
        "attacks": attacks,
        "interpretation": "A structural validator pass is narrower than semantic enforcement. Accepted attacks do not alter predecessor bytes and do not establish current production behavior.",
    }
    output = json.dumps(result, indent=2, sort_keys=True) + "\n"
    (ROOT / "semantic_audit_results.json").write_text(output, encoding="utf-8")
    print(output, end="")


if __name__ == "__main__":
    main()
