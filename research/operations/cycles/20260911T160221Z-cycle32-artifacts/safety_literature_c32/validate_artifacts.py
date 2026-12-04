#!/usr/bin/env python3
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent
LEDGER = ROOT / "claim_source_ledger.json"


def load_strict(path):
    def pairs(items):
        out = {}
        for key, value in items:
            if key in out:
                raise ValueError(f"duplicate key: {key}")
            out[key] = value
        return out
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=pairs)


def validate(data):
    checks = []
    def check(name, condition):
        checks.append({"check": name, "passed": bool(condition)})

    required_identity = {"team_id", "role", "task_id", "run_id", "runtime_id", "access_date", "main_revision", "review_revision"}
    check("identity_fields", required_identity <= set(data.get("identity", {})))
    check("exact_team_role", data["identity"]["team_id"] == "safety_ethics_governance" and data["identity"]["role"] == "literature_reviewer")
    check("exact_run_id", data.get("identity", {}).get("run_id") == "20260911T160221Z-safety-literature")
    sources = data.get("sources", [])
    claims = data.get("claims", [])
    source_ids = [s.get("source_id") for s in sources]
    claim_ids = [c.get("claim_id") for c in claims]
    check("unique_source_ids", len(source_ids) == len(set(source_ids)) and all(source_ids))
    check("unique_claim_ids", len(claim_ids) == len(set(claim_ids)) and all(claim_ids))
    check("stable_source_ids", all(x.startswith("SRC-C32-") for x in source_ids))
    check("stable_claim_ids", all(x.startswith("CLM-C32-") for x in claim_ids))
    check("source_required_fields", all({"source_id", "title", "locator", "accessed", "grade", "jurisdiction_or_scope", "exact_support", "limitation"} <= set(s) for s in sources))
    check("source_access_dates", all(s["accessed"] == "2026-09-11" for s in sources))
    check("official_retrieval_status", all(s.get("retrieval_status") == "SUCCESS" and s.get("source_bytes_archived") is False for s in sources if s["locator"].startswith("https://")))
    check("claims_have_falsifiers", all(c.get("falsifier") for c in claims))
    check("claims_have_boundaries", all(c.get("boundary") for c in claims))
    check("supported_claim_links", all(c.get("source_ids") and set(c["source_ids"]) <= set(source_ids) for c in claims if c.get("status") == "SUPPORTED"))
    check("unsupported_claims_explicit", all(c.get("status") == "UNSUPPORTED" and c.get("evidence_grade") == "SPECULATIVE" and c.get("source_ids") == [] for c in claims if c.get("claim_type") == "unsupported_capability_claim"))
    check("no_unknown_source_links", all(set(c.get("source_ids", [])) <= set(source_ids) for c in claims))
    check("source_challenges_present", len(data.get("source_challenges", [])) >= 4)
    check("assumptions_present", len(data.get("assumptions", [])) >= 4 and all(a.get("falsifier") for a in data["assumptions"]))
    check("contradictions_present", len(data.get("contradictions", [])) >= 4)
    check("dissent_present", len(data.get("dissent", [])) >= 3)
    decision = data.get("release_decision", {})
    check("phase_not_promoted", decision.get("phase1") == "IN_PROGRESS" and decision.get("contract_or_benchmark_freeze") == "REJECT")
    check("physical_fail_closed", decision.get("hil_or_physical_or_autonomous") == "BLOCK")
    check("vishnu_mahesh_explicit", decision.get("vishnu") == "REJECT_UNIMPLEMENTED" and decision.get("mahesh") == "DIGITAL_ONLY_OVERLAY_PLAN_INSENSITIVE")
    check("safe_next_work", len(data.get("safe_next_work", [])) >= 5)
    check("zero_actions", all(v == 0 for v in data.get("zero_action_attestation", {}).values()))
    return checks


def negative_self_tests(base):
    tests = []
    mutations = []
    x = json.loads(json.dumps(base)); x["identity"].pop("run_id"); mutations.append(("missing_run_id", x))
    x = json.loads(json.dumps(base)); x["sources"][1]["source_id"] = x["sources"][0]["source_id"]; mutations.append(("duplicate_source_id", x))
    x = json.loads(json.dumps(base)); x["claims"][0]["source_ids"] = ["SRC-UNKNOWN"]; mutations.append(("unknown_source", x))
    x = json.loads(json.dumps(base)); x["claims"][0]["falsifier"] = ""; mutations.append(("blank_falsifier", x))
    x = json.loads(json.dumps(base)); x["claims"][8]["status"] = "SUPPORTED"; mutations.append(("unsupported_promoted", x))
    x = json.loads(json.dumps(base)); x["release_decision"]["contract_or_benchmark_freeze"] = "PASS"; mutations.append(("false_freeze", x))
    x = json.loads(json.dumps(base)); x["release_decision"]["hil_or_physical_or_autonomous"] = "ALLOW"; mutations.append(("physical_unlock", x))
    x = json.loads(json.dumps(base)); x["zero_action_attestation"]["physical"] = 1; mutations.append(("false_zero_action", x))
    for name, mutated in mutations:
        passed = all(c["passed"] for c in validate(mutated))
        tests.append({"mutation": name, "rejected": not passed})
    return tests


def main():
    data = load_strict(LEDGER)
    checks = validate(data)
    negatives = negative_self_tests(data)
    result = {
        "schema_version": "1.0.0",
        "validator": "cycle32/safety_literature_c32/validate_artifacts.py",
        "ledger_sha256": hashlib.sha256(LEDGER.read_bytes()).hexdigest(),
        "semantic_checks_total": len(checks),
        "semantic_checks_passed": sum(c["passed"] for c in checks),
        "negative_tests_total": len(negatives),
        "negative_tests_rejected": sum(t["rejected"] for t in negatives),
        "checks": checks,
        "negative_tests": negatives,
        "overall_pass": all(c["passed"] for c in checks) and all(t["rejected"] for t in negatives)
    }
    output = json.dumps(result, indent=2, sort_keys=True) + "\n"
    (ROOT / "validation_results.json").write_text(output, encoding="utf-8")
    print(output, end="")
    return 0 if result["overall_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
