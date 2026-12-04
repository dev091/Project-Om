#!/usr/bin/env python3
"""Deterministic, read-only checks for the Cycle 30 fabrication synthesis."""

from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CONTRACT = HERE / "fabrication_boundary_contract.json"
MATRIX = HERE / "acceptance_matrix.json"
REPORT = HERE / "fabrication_boundary_synthesis_report.md"
MANIFEST = HERE / "reproducibility_manifest.json"
PRIOR_DIRS = [
    ROOT / "cycle25" / "fabrication_theory_c25",
    ROOT / "cycle26" / "fabrication_compute_c26",
    ROOT / "cycle27" / "fabrication_experimental_c27",
    ROOT / "cycle28" / "fabrication_skeptic_c28",
    ROOT / "cycle29" / "fabrication_literature_c29",
    ROOT / "cycle29" / "fabrication_repro_c29",
]


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def verify_sha_manifests():
    rows = []
    for directory in PRIOR_DIRS:
        manifest = directory / "SHA256SUMS"
        for line_number, line in enumerate(manifest.read_text().splitlines(), start=1):
            expected, name = line.split(maxsplit=1)
            name = name.lstrip("* ")
            target = directory / name
            actual = digest(target) if target.is_file() else None
            rows.append({
                "manifest": str(manifest.relative_to(ROOT)),
                "line": line_number,
                "path": str(target.relative_to(ROOT)),
                "expected": expected,
                "actual": actual,
                "passed": actual == expected,
            })
    return rows


def check(name: str, condition: bool, detail: str):
    return {"name": name, "passed": bool(condition), "detail": detail}


def main() -> int:
    contract = load_json(CONTRACT)
    matrix = load_json(MATRIX)
    manifest = load_json(MANIFEST)
    report = REPORT.read_text(encoding="utf-8")
    criteria = matrix["criteria"]
    criterion_ids = [item["id"] for item in criteria]
    simulation = [item for item in criteria if "SIMULATION_PEP" in item["mandatory_for"]]
    physical = [item for item in criteria if "FUTURE_PHYSICAL_REVIEW" in item["mandatory_for"]]
    prior_rows = verify_sha_manifests()
    named_c29 = {
        "C29-META-ID-001", "C29-META-ID-002", "C29-META-ID-003",
        "C29-META-ID-004", "C29-META-MODEL-001", "C29-META-BIND-001",
    }
    matrix_text = json.dumps(matrix, sort_keys=True)
    required_categories = {
        "single_enforcement_point", "raw_ingress", "schema_semantics", "canonicalization",
        "identities", "complete_binding", "quantities", "trusted_revision",
        "authenticated_receipts", "freshness", "replay", "adapter_registry",
        "capability", "isolation", "simulation_credibility", "vishnu", "mahesh",
        "observability", "lifecycle", "prior_regressions", "repository_gate",
        "physical_separation", "safety_lifecycle", "safe_state_and_commissioning",
        "human_legal_site_authority", "no_automatic_actuation",
    }
    categories = {item["category"] for item in criteria}
    typed = contract["canonical_identity_profile"]
    tests = [
        check("contract_identity", contract["identity"] == {
            "team_id": "fabrication_robotics_control",
            "role": "synthesizer",
            "task_id": "phase1-initial/fabrication_robotics_control::synthesizer",
            "run_id": "20260911T140455Z-fabrication-synthesis",
            "runtime_ownership": "/workspace/scratch/54c3adaf339c/cycle30/fabrication_synth_c30",
            "evaluation_date": "2026-09-11",
        }, "exact task/run/runtime identity"),
        check("contract_not_integrated", contract["contract_status"] == "PROPOSED_NOT_INTEGRATED", contract["contract_status"]),
        check("no_current_execution_authority", contract["decision"]["current_execution_authority"] == "NONE", contract["decision"]["current_execution_authority"]),
        check("physical_hil_autonomous_blocked", all(contract["decision"][key] == "BLOCK" for key in ("hardware_in_loop", "physical_actuation", "autonomous_physical_actuation")), "three stages BLOCK"),
        check("no_automatic_transition", contract["decision"]["automatic_simulation_to_physical_transition"] is False and contract["pep_state_machine"]["physical_dispatch_decision_exists"] is False and contract["pep_state_machine"]["simulation_result_auto_transition"] is False, "all automatic/physical dispatch flags false"),
        check("simulation_capability_only", contract["simulation_adapter_contract"]["capability"] == "LOCAL_SIMULATION", contract["simulation_adapter_contract"]["capability"]),
        check("adapter_forbids_network_and_physical_io", {"network", "OT_network", "device_nodes", "physical_IO"}.issubset(set(contract["simulation_adapter_contract"]["forbidden_effects"])), "network/OT/device/physical I/O forbidden"),
        check("typed_identity_pattern", re.fullmatch(typed["typed_id_pattern"], "plan:phase1.c30") is not None and re.fullmatch(typed["typed_id_pattern"], "") is None, typed["typed_id_pattern"]),
        check("digest_pattern", re.fullmatch(typed["digest_pattern"], "sha256:" + "a" * 64) is not None and re.fullmatch(typed["digest_pattern"], "a" * 64) is None, typed["digest_pattern"]),
        check("receipt_bindings_complete", len(contract["authenticated_receipt_contract"]["mandatory_bindings"]) >= 30, f"{len(contract['authenticated_receipt_contract']['mandatory_bindings'])} bindings"),
        check("replay_exactness", contract["freshness_and_replay"]["replay_tests"] == ["sequential", "64_way_concurrent", "process_restart", "service_restart", "post_dispatch_timeout", "revoked_after_issue", "revision_rollback"], "seven replay/freshness classes"),
        check("criteria_unique", len(criterion_ids) == len(set(criterion_ids)), f"{len(criterion_ids)} unique IDs"),
        check("criteria_categories_complete", required_categories == categories, f"{len(categories)} exact categories"),
        check("simulation_criteria_count", len(simulation) == 21, str(len(simulation))),
        check("physical_criteria_count", len(physical) == 5, str(len(physical))),
        check("all_simulation_currently_blocked", all(item["current_status"] == "BLOCK" for item in simulation), f"{sum(item['current_status'] == 'BLOCK' for item in simulation)}/{len(simulation)}"),
        check("c29_bypasses_named", all(case_id in matrix_text for case_id in named_c29), f"{sum(case_id in matrix_text for case_id in named_c29)}/6"),
        check("prior_counts_reconciled", [item["observed"] for item in contract["evidence_reconciliation"]] == ["20_of_20_expected", "3_of_15_expected_and_12_unsafe_acceptances", "9_of_35_expected_and_26_unsafe_acceptances", "2_of_8_expected_and_6_unsafe_acceptances"], "Cycle 26-29 denominators preserved"),
        check("falsifiers_present", len(contract["falsification_conditions"]) == 9, "9 explicit falsifiers"),
        check("prior_sha_manifests", all(row["passed"] for row in prior_rows), f"{sum(row['passed'] for row in prior_rows)}/{len(prior_rows)} prior files"),
        check("prior_manifest_count", len(prior_rows) == 47, str(len(prior_rows))),
        check("source_ledger_pinned", contract["evidence_basis"]["prior_literature_ledger"]["sha256"] == digest(ROOT / contract["evidence_basis"]["prior_literature_ledger"]["path"]), contract["evidence_basis"]["prior_literature_ledger"]["sha256"]),
        check("report_scope_markers", all(marker in report for marker in ("Vishnu", "Mahesh", "Known, unknown and evidence grades", "Contradictions and preserved dissent", "Falsification conditions", "zero physical")), "required report sections/marker present"),
        check("terminal_role_reconciliation", manifest["evidence_scope"]["authoritative_predecessor_roles_completed"] == 7 and manifest["evidence_scope"]["available_predecessor_terminal_reports"] == 6 and manifest["evidence_scope"]["missing_predecessor_artifact_role"] == "principal_investigator" and manifest["evidence_scope"]["missing_predecessor_artifact_reconstructed"] is False and manifest["evidence_scope"]["current_synthesizer_terminal_role_ordinal"] == 8 and manifest["evidence_scope"]["fabrication_initial_set_terminal_after_this_role"] == "8/8" and all(marker in report for marker in ("seven predecessor roles completed", "principal-investigator artifact was not inferred or reconstructed", "8/8 terminal")), "7 authoritative predecessors; 6 local reports; missing PI not reconstructed; synthesizer is 8/8"),
        check("manifest_scope", manifest["scope"]["network_calls"] == 0 and manifest["scope"]["physical_hil_device_actions"] == 0 and manifest["scope"]["full_repository_gate_runs"] == 0, "0 network, 0 physical/HIL/device, 0 full gates"),
    ]
    result = {
        "validator": "validate_synthesis.py",
        "classification": "DETERMINISTIC_LOCAL_STRUCTURE_AND_SEMANTIC_CHECK",
        "tests": tests,
        "summary": {
            "run": len(tests),
            "passed": sum(item["passed"] for item in tests),
            "failed": sum(not item["passed"] for item in tests),
            "prior_sha_entries_checked": len(prior_rows),
            "prior_sha_failures": sum(not row["passed"] for row in prior_rows),
            "network_calls": 0,
            "scientific_simulations": 0,
            "full_repository_gate_runs": 0,
            "physical_hil_device_actions": 0,
        },
        "artifact_sha256": {
            "fabrication_boundary_contract.json": digest(CONTRACT),
            "acceptance_matrix.json": digest(MATRIX),
            "fabrication_boundary_synthesis_report.md": digest(REPORT),
            "reproducibility_manifest.json": digest(MANIFEST),
            "validate_synthesis.py": digest(Path(__file__)),
        },
    }
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["summary"]["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
