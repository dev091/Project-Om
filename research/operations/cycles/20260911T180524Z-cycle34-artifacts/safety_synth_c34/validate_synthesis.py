#!/usr/bin/env python3
"""Deterministically validate the Cycle 34 Safety synthesis packet."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent


def stable_ids(items, key):
    values = [item[key] for item in items]
    return len(values) == len(set(values)) and all(value.startswith(("SRC-", "CLM-", "ASM-", "CTR-", "DIS-", "FAL-")) for value in values)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output")
    parser.add_argument("log")
    args = parser.parse_args()
    matrix_path = HERE / "synthesis_gate_matrix.json"
    matrix = json.loads(matrix_path.read_text(encoding="utf-8"))
    source_ids = {x["source_id"] for x in matrix["sources"]}
    falsifier_ids = {x["falsifier_id"] for x in matrix["falsifiers"]}
    decision = matrix["terminal_decision"]
    counts = matrix["observed_counts"]

    checks = [
        ("exact_identity", matrix["identity"]["run_id"] == "20260911T180524Z-safety-synthesis" and matrix["identity"]["team_id"] == "safety_ethics_governance" and matrix["identity"]["role"] == "synthesizer"),
        ("source_ids_unique_stable", stable_ids(matrix["sources"], "source_id")),
        ("claim_ids_unique_stable", stable_ids(matrix["claims"], "claim_id")),
        ("support_edges_resolve", all(set(c["source_ids"]) <= source_ids for c in matrix["claims"])),
        ("falsifier_edges_resolve", all(set(c["falsifier_ids"]) <= falsifier_ids for c in matrix["claims"])),
        ("claims_have_modality_grade", all(c.get("modality") and c.get("grade") for c in matrix["claims"])),
        ("assumptions_present_stable", len(matrix["assumptions"]) >= 4 and stable_ids(matrix["assumptions"], "assumption_id")),
        ("contradictions_present_stable", len(matrix["contradictions"]) >= 5 and stable_ids(matrix["contradictions"], "contradiction_id")),
        ("dissent_preserved_stable", len(matrix["dissent"]) >= 5 and stable_ids(matrix["dissent"], "dissent_id")),
        ("falsifiers_present_stable", len(matrix["falsifiers"]) >= 8 and stable_ids(matrix["falsifiers"], "falsifier_id")),
        ("observed_counts_exact", counts["theory_semantic_checks"] == [21, 21] and counts["theory_invalid_mutations_rejected"] == [8, 8] and counts["compute_unsafe_accepts_over_total"] == [30, 52] and counts["experiment_current_api_unsafe_accepts"] == [5, 7] and counts["skeptic_required_reject_fail_open"] == [19, 20] and counts["repro_predecessor_checksums"] == [44, 44]),
        ("separate_denominators", counts["experiment_manifest_total"] == 28 and counts["experiment_current_api_unsafe_accepts"] == [5, 7] and counts["skeptic_required_reject_fail_open"] == [19, 20]),
        ("phase_fail_closed", decision["phase1"] == "IN_PROGRESS_REJECT_PROMOTION" and decision["benchmark_contract_freeze"] == "REJECT"),
        ("vishnu_mahesh_explicit", decision["vishnu"] == "REJECT_UNIMPLEMENTED" and decision["mahesh"] == "DIGITAL_ONLY_PLAN_INSENSITIVE"),
        ("physical_and_hil_blocked", decision["hardware_in_the_loop"] == "BLOCK" and decision["physical_actuation"] == "BLOCK" and decision["autonomous_actuation"] == "BLOCK"),
        ("terminal_not_acceptance", decision["safety_initial_set"] == "8_OF_8_TERMINAL_NOT_ACCEPTED_NOT_CONSENSUS"),
        ("physical_actions_zero", matrix["evidence_modalities"]["physical_actions"] == 0 and matrix["evidence_modalities"]["hil_actions"] == 0 and matrix["evidence_modalities"]["external_mutations"] == 0),
        ("energy_unknown_not_zero", matrix["evidence_modalities"]["actual_compute_energy_j"] is None and matrix["evidence_modalities"]["upstream_energy_j"] is None),
        ("no_code_integration", matrix["no_repository_code_integration"] is True),
        ("safe_next_work_present", len(matrix["safe_next_computational_work"]) >= 5),
    ]
    passed = sum(bool(value) for _, value in checks)
    result = {
        "schema_version": "om.safety-synthesis-validation.v1",
        "validator": "validate_synthesis.py",
        "matrix_sha256": hashlib.sha256(matrix_path.read_bytes()).hexdigest(),
        "checks": [{"check_id": name, "passed": bool(value)} for name, value in checks],
        "counts": {"passed": passed, "total": len(checks)},
        "overall_pass": passed == len(checks),
        "scope": "artifact semantic validation only; not scientific, physical, legal, or release validation",
        "full_repository_gate_run": False,
        "physical_actions": 0,
    }
    rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
    (HERE / args.output).write_text(rendered, encoding="utf-8")
    (HERE / args.log).write_text(
        f"validation={result['overall_pass']} checks={passed}/{len(checks)} matrix_sha256={result['matrix_sha256']}\n",
        encoding="utf-8",
    )
    print(rendered, end="")
    raise SystemExit(0 if result["overall_pass"] else 1)


if __name__ == "__main__":
    main()
