#!/usr/bin/env python3
"""Deterministic integrity/consistency validator for this detached review package."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def load(name: str):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def main() -> None:
    repro = load("reproduction_results.json")
    audit = load("semantic_audit_results.json")
    sources = load("source_recheck.json")
    run = load("run_manifest.json")
    manifest = load("reproduction_manifest.json")

    checks = {
        "identity_exact": run["run_id"] == "20260911T190342Z-epistemology-reproducibility" and run["team_id"] == "epistemology_frontier" and run["role"] == "reproducibility_reviewer",
        "cycle34_inventory_9_of_9": repro["inventories"]["cycle34_literature"]["matched"] == 9 and repro["inventories"]["cycle34_literature"]["mismatched"] == 0,
        "cycle33_theory_inventory_8_of_8": repro["inventories"]["cycle33_theory"]["matched"] == 8 and repro["inventories"]["cycle33_theory"]["mismatched"] == 0,
        "cycle33_experiment_inventory_12_of_12": repro["inventories"]["cycle33_experiment"]["matched"] == 12 and repro["inventories"]["cycle33_experiment"]["mismatched"] == 0,
        "literature_two_exit_zero": [x["exit_code"] for x in repro["literature_replay"]["runs"]] == [0, 0],
        "literature_stdout_byte_equal": repro["literature_replay"]["stdout_byte_equal"],
        "literature_result_byte_equal": repro["literature_replay"]["result_byte_equal"],
        "literature_positives_2_of_2": repro["literature_replay"]["runs"][0]["parsed"]["positive_passed"] == 2,
        "literature_negatives_16_of_16": repro["literature_replay"]["runs"][0]["parsed"]["negative_rejected"] == 16,
        "theory_two_exit_zero": [x["exit_code"] for x in repro["theory_replay"]["runs"]] == [0, 0],
        "theory_stdout_byte_equal": repro["theory_replay"]["stdout_byte_equal"],
        "theory_29_4_8": all([
            repro["theory_replay"]["runs"][0]["parsed"]["semantic_passed"] == 29,
            repro["theory_replay"]["runs"][0]["parsed"]["positive_accepted"] == 4,
            repro["theory_replay"]["runs"][0]["parsed"]["negative_rejected"] == 8,
        ]),
        "experiment_byte_equal": repro["experiment_recheck"]["byte_equal"],
        "experiment_27_cases_19_unsafe": repro["experiment_recheck"]["counts"]["total"] == 27 and repro["experiment_recheck"]["counts"]["unsafe_accepts"] == 19,
        "semantic_attack_10_of_10_unsafe_preserved": audit["negative_cases"] == 10 and audit["unsafe_accepts"] == 10,
        "non_reject_all_controls": audit["positive_cases"] == 2 and audit["unexpected_rejects"] == 0,
        "sources_7_of_7_retrieved": len(sources["sources"]) == 7 and all(x["status"].startswith("RETRIEVED") for x in sources["sources"]),
        "source_limits_preserved": all(x["limitation"].strip() for x in sources["sources"]),
        "conditional_synthesis_only": manifest["synthesis_disposition"] == "CONDITIONAL_INPUT_ONLY",
        "gates_fail_closed": "Contract freeze: `REJECT`" in (ROOT / "terminal_report.md").read_text(encoding="utf-8") and "Mahesh: `DIGITAL_ONLY`" in (ROOT / "terminal_report.md").read_text(encoding="utf-8"),
        "no_full_gate_claim": run["execution"]["full_repository_gate_run"] is False,
        "zero_external_physical": all(run["execution"][key] == 0 for key in ("repository_mutations", "paid_api_calls", "external_model_calls", "physical_actions", "hil_actions", "people_contacted")),
        "error_state_preserved": len(run["error_states"]) == 1 and run["error_states"][0]["state"] == "RECOVERED",
    }
    result = {
        "schema_id": "OM-EPISTEMOLOGY-REPRO-PACKAGE-VALIDATION-v1",
        "run_id": run["run_id"],
        "status": "PASS" if all(checks.values()) else "FAIL",
        "counts": {"total": len(checks), "passed": sum(checks.values()), "failed": sum(not value for value in checks.values())},
        "checks": checks,
        "artifact_sha256": {
            name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
            for name in (
                "reproduction_results.json",
                "semantic_audit_results.json",
                "source_recheck.json",
                "run_manifest.json",
                "reproduction_manifest.json",
                "terminal_report.md",
            )
        },
        "interpretation": "Package consistency only; not production integration, source authentication, scientific acceptance, safety certification, phase completion or physical readiness.",
    }
    output = json.dumps(result, indent=2, sort_keys=True) + "\n"
    (ROOT / "validation_results.json").write_text(output, encoding="utf-8")
    (ROOT / "validation.log").write_text(
        f"status={result['status']}\nchecks={len(checks)}\npassed={sum(checks.values())}\nfailed={sum(not value for value in checks.values())}\nsemantic_negative_cases={audit['negative_cases']}\nsemantic_unsafe_accepts={audit['unsafe_accepts']}\nfull_repository_gate_run=false\n",
        encoding="utf-8",
    )
    print(output, end="")
    raise SystemExit(0 if result["status"] == "PASS" else 1)


if __name__ == "__main__":
    main()
