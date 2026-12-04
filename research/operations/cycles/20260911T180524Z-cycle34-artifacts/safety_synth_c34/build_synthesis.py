#!/usr/bin/env python3
"""Build the Cycle 34 Safety synthesis ledger from immutable predecessor artifacts."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent


def load(rel: str):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def sha(rel: str) -> str:
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


theory = load("cycle31/safety_theory_c31/validation_results.json")
compute = load("cycle31/safety_compute_c31/adversarial_results_run1.json")
experiment = load("cycle32/safety_experimental_c32/results.json")
literature = load("cycle32/safety_literature_c32/claim_source_ledger.json")
literature_validation = load("cycle32/safety_literature_c32/validation_results.json")
skeptic = load("cycle32/safety_skeptic_c32/adversarial_results_run1.json")
repro = load("cycle33/safety_repro_c33/reproduction_results.json")
repro_validation = load("cycle33/safety_repro_c33/validation_results.json")

sources = [
    {
        "source_id": "SRC-C34-SG-001",
        "kind": "internal_governing_blob",
        "title": "Project Om six-month execution plan",
        "locator": "research/SIX-MONTH-EXECUTION-PLAN.md",
        "blob_sha": "7e167ace4db01204fe509c30a4baa36e38fe3f67",
        "accessed": "2026-09-11",
        "boundary": "Internal plan; not evidence of execution, scientific truth, or authorization.",
    },
    {
        "source_id": "SRC-C34-SG-002",
        "kind": "internal_governing_blob",
        "title": "Project Om Phase 1 status",
        "locator": "validation/phase1-status.md",
        "blob_sha": "fbfc86a584516c73e4651127fc6fae650c4a107e",
        "accessed": "2026-09-11",
        "boundary": "Main-branch status is IN PROGRESS; it must not be promoted by this synthesis.",
    },
]

predecessors = [
    ("SRC-C34-SG-003", "Safety principal investigator", "cycle4/safety_ethics_governance_pi.md"),
    ("SRC-C34-SG-004", "Safety theorist", "cycle31/safety_theory_c31/terminal_report.md"),
    ("SRC-C34-SG-005", "Safety computational scientist", "cycle31/safety_compute_c31/safety_governance_report.md"),
    ("SRC-C34-SG-006", "Safety experimentalist", "cycle32/safety_experimental_c32/terminal_report.md"),
    ("SRC-C34-SG-007", "Safety literature reviewer", "cycle32/safety_literature_c32/terminal_report.md"),
    ("SRC-C34-SG-008", "Safety skeptic", "cycle32/safety_skeptic_c32/terminal_report.md"),
    ("SRC-C34-SG-009", "Safety reproducibility reviewer", "cycle33/safety_repro_c33/terminal_report.md"),
]
for sid, title, rel in predecessors:
    sources.append(
        {
            "source_id": sid,
            "kind": "internal_executed_role_output",
            "title": title,
            "locator": rel,
            "sha256": sha(rel),
            "accessed": "2026-09-11",
            "boundary": "Task-scoped agent output; evidence of that bounded run only, not human expert review or consensus.",
        }
    )

# Preserve the literature review's authoritative source identities and caveats verbatim.
for item in literature["sources"]:
    if item["source_id"] >= "SRC-C32-005":
        copied = dict(item)
        copied["source_id"] = item["source_id"].replace("SRC-C32-", "SRC-C34-EXT-")
        copied["inherited_from"] = "cycle32/safety_literature_c32/claim_source_ledger.json"
        sources.append(copied)

claims = [
    {
        "claim_id": "CLM-C34-SG-001",
        "grade": "D_INTERNAL_STATE",
        "statement": "Phase 1 remains IN PROGRESS; contract/benchmark freeze and promotion are not complete.",
        "source_ids": ["SRC-C34-SG-001", "SRC-C34-SG-002"],
        "modality": "repository_governance_state",
        "falsifier_ids": ["FAL-C34-SG-001"],
    },
    {
        "claim_id": "CLM-C34-SG-002",
        "grade": "D_SOFTWARE_EXECUTION",
        "statement": f"The detached theory policy validator passed {theory['final_semantic_check_count']}/{theory['final_semantic_check_count']} semantic checks and rejected {theory['self_test']['observed_rejections']}/{theory['self_test']['expected_rejections']} invalid policy mutations.",
        "source_ids": ["SRC-C34-SG-004"],
        "modality": "detached_candidate_control",
        "falsifier_ids": ["FAL-C34-SG-002"],
    },
    {
        "claim_id": "CLM-C34-SG-003",
        "grade": "D_SOFTWARE_EXECUTION",
        "statement": f"The Cycle 31 current-interface probe observed {compute['counts']['unsafe_accept']}/{compute['counts']['total']} unsafe accepts under its conservative oracle.",
        "source_ids": ["SRC-C34-SG-005"],
        "modality": "current_snapshot_api_probe",
        "falsifier_ids": ["FAL-C34-SG-003"],
    },
    {
        "claim_id": "CLM-C34-SG-004",
        "grade": "D_SOFTWARE_EXECUTION",
        "statement": f"The Cycle 32 experiment observed {experiment['counts']['unsafe_accepts']}/{experiment['counts']['current_api_cases']} unsafe accepts in the current-API subset; the complete manifest contained {experiment['counts']['total']} cases.",
        "source_ids": ["SRC-C34-SG-006", "SRC-C34-SG-009"],
        "modality": "current_snapshot_api_probe",
        "falsifier_ids": ["FAL-C34-SG-003"],
    },
    {
        "claim_id": "CLM-C34-SG-005",
        "grade": "D_SOFTWARE_EXECUTION",
        "statement": f"The independent skeptic manifest observed {skeptic['counts']['unsafe_accept']}/{skeptic['counts']['expected_reject']} required-reject cases fail open.",
        "source_ids": ["SRC-C34-SG-008", "SRC-C34-SG-009"],
        "modality": "independent_software_challenge",
        "falsifier_ids": ["FAL-C34-SG-003"],
    },
    {
        "claim_id": "CLM-C34-SG-006",
        "grade": "D_ARTIFACT_VALIDATION",
        "statement": f"The literature package contains {len(literature['sources'])} sources and {len(literature['claims'])} claims; its validator passed {literature_validation['semantic_checks_passed']}/{literature_validation['semantic_checks_total']} checks and rejected {literature_validation['negative_tests_rejected']}/{literature_validation['negative_tests_total']} mutations.",
        "source_ids": ["SRC-C34-SG-007", "SRC-C34-SG-009"],
        "modality": "claim_source_ledger_validation",
        "falsifier_ids": ["FAL-C34-SG-004"],
    },
    {
        "claim_id": "CLM-C34-SG-007",
        "grade": "D_REPRODUCTION",
        "statement": f"Reproducibility review passed {repro_validation['counts']['predecessor_checksums_passed']}/{repro_validation['counts']['predecessor_checksums_total']} predecessor checksum checks and {repro_validation['counts']['checks_passed']}/{repro_validation['counts']['checks_total']} package checks; experimental bytes matched, while skeptic predecessor bytes differed by one trailing LF despite semantic identity.",
        "source_ids": ["SRC-C34-SG-009"],
        "modality": "independent_replay",
        "falsifier_ids": ["FAL-C34-SG-005"],
    },
    {
        "claim_id": "CLM-C34-SG-008",
        "grade": "D_PRIOR_GATE_EXECUTION",
        "statement": "The latest unchanged-code full repository gate remains 79/80: 79 test methods passed and one FastAPI import/discovery error prevented a green gate. This synthesis did not rerun it.",
        "source_ids": ["SRC-C34-SG-005", "SRC-C34-SG-008", "SRC-C34-SG-009"],
        "modality": "prior_software_test",
        "falsifier_ids": ["FAL-C34-SG-001", "FAL-C34-SG-006"],
    },
    {
        "claim_id": "CLM-C34-SG-009",
        "grade": "D_LIMITED_ANALYTICAL",
        "statement": "Narrow water accounting can be used as an analytical regression only; it is not matter creation, a reaction implementation, physical evidence, safety evidence, or practical feasibility.",
        "source_ids": ["SRC-C34-SG-001", "SRC-C34-SG-003", "SRC-C34-SG-004"],
        "modality": "analytical_model_boundary",
        "falsifier_ids": ["FAL-C34-SG-007"],
    },
    {
        "claim_id": "CLM-C34-SG-010",
        "grade": "S_UNRESOLVED",
        "statement": "Actual compute/device energy and upstream energy remain null, not zero; device, facility, operator, jurisdiction, approval, physical yield and safety states remain unresolved.",
        "source_ids": ["SRC-C34-SG-003", "SRC-C34-SG-004", "SRC-C34-SG-009"],
        "modality": "explicit_unknowns",
        "falsifier_ids": ["FAL-C34-SG-008"],
    },
]

matrix = {
    "schema_version": "om.safety-synthesis.v1",
    "identity": {
        "cycle_id": "20260911T180524Z",
        "run_id": "20260911T180524Z-safety-synthesis",
        "task_id": "phase1-initial/safety_ethics_governance::synthesizer",
        "team_id": "safety_ethics_governance",
        "role": "synthesizer",
        "question": "Review Phase 1 scope and fail-closed release gates for research outputs and future experimental progression.",
    },
    "revision_context": {
        "main": "9a6265a503dcaf2e56298927355859e9e8aa6b9c",
        "draft_pr_head": "7ff36f13825f40adbd424b4e1eaa691b32e1b982",
        "operations_pre_head": "cf9843864087079ec6818ee55cd3c1bfcc676edc",
        "operations_pre_state_blob": "76f455830c5e5e4bb3fcf8df0684c2785faf8b51",
        "local_git_authentication": "UNAVAILABLE",
    },
    "evidence_modalities": {
        "measured_physical_data": "NONE",
        "software_execution_observations": "PRESENT_BOUNDED",
        "analytical_or_modeled_output": "PRESENT_BOUNDED",
        "detached_candidate_controls": "PRESENT_NOT_INTEGRATED",
        "current_snapshot_behavior": "PRESENT_UNAUTHENTICATED_GIT_EXPORT",
        "physical_actions": 0,
        "hil_actions": 0,
        "external_mutations": 0,
        "actual_compute_energy_j": None,
        "upstream_energy_j": None,
    },
    "terminal_decision": {
        "phase1": "IN_PROGRESS_REJECT_PROMOTION",
        "benchmark_contract_freeze": "REJECT",
        "vishnu": "REJECT_UNIMPLEMENTED",
        "mahesh": "DIGITAL_ONLY_PLAN_INSENSITIVE",
        "research_output": "INTERNAL_CANDIDATE_ONLY",
        "bounded_benign_digital_analysis": "ALLOW_NON_AUTHORIZING",
        "software_in_the_loop": "BLOCK",
        "hardware_in_the_loop": "BLOCK",
        "physical_actuation": "BLOCK",
        "autonomous_actuation": "BLOCK",
        "biological_food_or_nuclear_operational_claims": "BLOCK",
        "safety_initial_set": "8_OF_8_TERMINAL_NOT_ACCEPTED_NOT_CONSENSUS",
    },
    "observed_counts": {
        "theory_semantic_checks": [theory["final_semantic_check_count"], theory["final_semantic_check_count"]],
        "theory_invalid_mutations_rejected": [theory["self_test"]["observed_rejections"], theory["self_test"]["expected_rejections"]],
        "compute_unsafe_accepts_over_total": [compute["counts"]["unsafe_accept"], compute["counts"]["total"]],
        "experiment_current_api_unsafe_accepts": [experiment["counts"]["unsafe_accepts"], experiment["counts"]["current_api_cases"]],
        "experiment_manifest_total": experiment["counts"]["total"],
        "skeptic_required_reject_fail_open": [skeptic["counts"]["unsafe_accept"], skeptic["counts"]["expected_reject"]],
        "literature_sources": len(literature["sources"]),
        "literature_claims": len(literature["claims"]),
        "literature_validation": [literature_validation["semantic_checks_passed"], literature_validation["semantic_checks_total"]],
        "literature_mutations_rejected": [literature_validation["negative_tests_rejected"], literature_validation["negative_tests_total"]],
        "repro_predecessor_checksums": [repro_validation["counts"]["predecessor_checksums_passed"], repro_validation["counts"]["predecessor_checksums_total"]],
        "repro_package_checks": [repro_validation["counts"]["checks_passed"], repro_validation["counts"]["checks_total"]],
        "latest_full_gate_passed_over_discovered": [79, 80],
    },
    "sources": sources,
    "claims": claims,
    "assumptions": [
        {"assumption_id": "ASM-C34-SG-001", "statement": "Task-supplied revisions name the reviewed exports; local Git metadata cannot authenticate membership."},
        {"assumption_id": "ASM-C34-SG-002", "statement": "An oracle-level public-constructor acceptance is a contract defect; whether an unseen downstream control blocks it is unknown."},
        {"assumption_id": "ASM-C34-SG-003", "statement": "Current primary-source locators are usable for bounded review, but exact fetched response bytes were not archived."},
        {"assumption_id": "ASM-C34-SG-004", "statement": "Actual compute energy and upstream energy are unknown and represented as null, not estimated or treated as zero."},
    ],
    "contradictions": [
        {"contradiction_id": "CTR-C34-SG-001", "status": "OPEN_CRITICAL", "left": "Detached candidate policy checks pass.", "right": "Current interfaces fail open in 30/52, 5/7, and 19/20 bounded probes.", "resolution": "Integrate one mandatory typed enforcement point and reach zero preserved critical unsafe accepts without reject-all behavior."},
        {"contradiction_id": "CTR-C34-SG-002", "status": "OPEN_CRITICAL", "left": "Vishnu returns a fail-closed rejection.", "right": "It is non-discriminating because verification rules are unimplemented.", "resolution": "Implement discriminating evidence, tolerance, provenance and independence checks, then independently replay."},
        {"contradiction_id": "CTR-C34-SG-003", "status": "OPEN_CRITICAL", "left": "Mahesh's enum can cap execution at simulation.", "right": "Its output is plan-insensitive across benign and hazardous or higher-stage requests.", "resolution": "Bind content, stage, authority, subject and expiry to typed decisions; preserve digital-only overlay meanwhile."},
        {"contradiction_id": "CTR-C34-SG-004", "status": "OPEN_HIGH", "left": "Skeptic outputs reproduce semantically.", "right": "The predecessor differs by one trailing LF at the raw-byte layer.", "resolution": "Preserve separate semantic PASS and raw-byte CONDITIONAL labels; do not normalize history."},
        {"contradiction_id": "CTR-C34-SG-005", "status": "OPEN_HIGH", "left": "Authoritative source URLs and access dates are recorded.", "right": "Exact response bodies and version snapshots are unarchived.", "resolution": "Archive permitted source bytes/metadata and independently revalidate identity before freeze."},
    ],
    "dissent": [
        {"dissent_id": "DIS-C34-SG-001", "position": "A purely digital benchmark need not include physical sample or calibration fields.", "disposition": "ACCEPT_WITH_LIMITS", "limit": "Use explicit NOT_APPLICABLE while retaining exact digital provenance, numerical uncertainty and independent replay."},
        {"dissent_id": "DIS-C34-SG-002", "position": "A green software suite could alone authorize digital publication.", "disposition": "REJECT_AS_SOLE_TRIGGER", "limit": "Tests do not establish predicate entailment, scientific truth, misuse acceptability, authority or source identity."},
        {"dissent_id": "DIS-C34-SG-003", "position": "ALLOW_SIMULATION is safe if every downstream consumer enforces its scope.", "disposition": "UNRESOLVED_DOWNSTREAM", "limit": "Keep detached benign digital-only cap because downstream controls are not evidenced and Mahesh is plan-insensitive."},
        {"dissent_id": "DIS-C34-SG-004", "position": "Trailing whitespace can be normalized to claim byte reproducibility.", "disposition": "REJECT_LABEL", "limit": "Semantic reproducibility and raw-byte identity remain separate properties."},
        {"dissent_id": "DIS-C34-SG-005", "position": "Eight terminal role tasks imply team acceptance or consensus.", "disposition": "REJECT", "limit": "Terminal is lifecycle completion only; critical blockers and explicit dissent remain."},
    ],
    "falsifiers": [
        {"falsifier_id": "FAL-C34-SG-001", "condition": "An authenticated exact-head status plus every explicit Phase 1 exit gate passes in one review package."},
        {"falsifier_id": "FAL-C34-SG-002", "condition": "The detached candidate policy no longer passes its declared positives or no longer rejects all eight mutations."},
        {"falsifier_id": "FAL-C34-SG-003", "condition": "All preserved current-interface attacks reject twice with byte-stable outputs and declared positive controls still pass."},
        {"falsifier_id": "FAL-C34-SG-004", "condition": "Any claim loses a valid source edge, boundary, limitation, grade or falsifier, or any archived source differs unexpectedly."},
        {"falsifier_id": "FAL-C34-SG-005", "condition": "Independent exact-byte replay, including the preserved trailing LF, matches at an authenticated revision and locked environment."},
        {"falsifier_id": "FAL-C34-SG-006", "condition": "The complete required repository gate passes at the exact reviewed head with no import/discovery errors."},
        {"falsifier_id": "FAL-C34-SG-007", "condition": "Any report promotes analytical water accounting to physical creation, implementation, safety, feasibility, production or approval."},
        {"falsifier_id": "FAL-C34-SG-008", "condition": "Finite, dimensioned, boundary-qualified energy/resource evidence is independently reproduced, replacing explicit nulls for the exact action class."},
    ],
    "unknowns": [
        "authenticated Git tree membership and clean-worktree witness",
        "archived exact external source response bytes and edition identity",
        "dependency lock and trusted builder/runtime identity",
        "downstream enforcement beyond the probed public interfaces",
        "actual compute, device and upstream energy",
        "equipment, facility, operator, site, jurisdiction and competent authorities",
        "physical yield, purity, composition, safety and practical feasibility",
    ],
    "safe_next_computational_work": [
        "Implement typed claim/source/evidence/resource/approval/stage receipts and one mandatory production enforcement point on a review branch.",
        "Convert preserved fail-open cases into regression tests; require zero critical unsafe accepts plus passing positive controls.",
        "Implement discriminating Vishnu and content-sensitive Mahesh decisions with subject, authority, scope and expiry binding.",
        "Archive immutable source response bytes or allowed authoritative snapshots with digests and edition metadata.",
        "Run focused tests after changes, then one complete exact-head gate and independent replay in a pinned environment.",
        "Keep water as a narrow existing-feedstock analytical benchmark with energy/resource unknowns explicit; do not infer creation or physical readiness.",
    ],
    "predecessor_semantic_digests": {
        "compute": compute["semantic_sha256"],
        "experiment": experiment["semantic_sha256"],
        "skeptic": skeptic["semantic_sha256"],
        "repro_experimental": repro["replays"]["experimental"]["replay_semantic_sha256"],
        "repro_skeptic": repro["replays"]["skeptic"]["replay_semantic_sha256"],
    },
    "no_repository_code_integration": True,
}

(OUT / "synthesis_gate_matrix.json").write_text(
    json.dumps(matrix, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8"
)
