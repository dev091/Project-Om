# Project Om Cycle 14 — interrupted specialist runs and lead-agent recovery

- Cycle ID: `2026-09-10T225820Z-interrupted-qinfo-recovery-cycle`
- Lifecycle start commit: [b3cb88a8ae83a5148c4e9d208441576b3b4afaa9](https://github.com/dev091/Project-Om/commit/b3cb88a8ae83a5148c4e9d208441576b3b4afaa9)
- Start-state blob: `ecd03b653430a20852a940c3c50c226fb0d72df6`
- Exact code revision: [7ff36f13825f40adbd424b4e1eaa691b32e1b982](https://github.com/dev091/Project-Om/commit/7ff36f13825f40adbd424b4e1eaa691b32e1b982)
- Draft PR: [#1](https://github.com/dev091/Project-Om/pull/1)
- Prior evidence: [Cycle 13](https://github.com/dev091/Project-Om/blob/34180464fa52fd412310194172bcf30017e00c30/research/operations/cycles/2026-09-10T215540Z-pna-independent-review-cycle.md)
- External source access date: `2026-09-10`
- Scope: read-only computation/research recovery; no repository code change, PR change, physical action, equipment control, paid API or external contact.

## Reconciliation and selection

The required main inputs were unchanged:

| Input | Blob SHA |
|---|---|
| `research/SIX-MONTH-EXECUTION-PLAN.md` | `7e167ace4db01204fe509c30a4baa36e38fe3f67` |
| `validation/phase1-status.md` | `fbfc86a584516c73e4651127fc6fae650c4a107e` |
| `agents/council.yaml` | `d3876af122f5aebcc57fa1b7bf1500c58f3a27a8` |
| `skills/research-council/SKILL.md` | `a21d362b720a01311fe179d68e4fab57f81f2873` |
| `research/operations/README.md` | `f8ba29947361f087cc5e63eb625c1c6b97ceaa3a` |
| operations `team-backlog.json` | `c5355c058b50aeb3696fd3ad6d59214516341025` |
| prior `execution-state.json` | `d5b65d5940b6afe993ad2a99ca91a8ed88a46cf6` |
| Cycle-13 artifact | `54ee79f9257b49747f24adfb4863a0b32a690ce8` |

Selected oldest dependency-ready roles:

1. `phase1-initial/particle_nuclear_atomic::reproducibility_reviewer`
2. `phase1-initial/quantum_information::theorist`
3. `phase1-initial/quantum_information::computational_scientist`

PNA synthesizer was not started because reproducibility review is a concrete prerequisite.

## Runtime interruption evidence

The three starts were recorded at `2026-09-10T22:58:20Z` with actual runtime references:

- `/root/pna_repro_cycle14`
- `/root/qinfo_theorist_cycle14`
- `/root/qinfo_compute_cycle14`

At `2026-09-10T23:19Z`, all three references were absent from the live-agent registry and direct status messages returned “live agent path ... not found.” No role returned a final report. Under the lifecycle contract, these runs are **failed/interrupted**, not completed.

Three later duplicate local instances (`/root/pna_repro_c14`, `/root/qinfo_theory_c14`, `/root/qinfo_compute_c14`) were immediately interrupted after the remote ownership conflict was detected. They produced no accepted role result and are not counted.

Partial files left by the interrupted runs:

| File | Bytes/status | SHA-256 |
|---|---:|---|
| `cycle14/independent_water_check.py` | 3,773 | `36dcde2a2f1c855299559f1f1dfaf65b6b9fb60563612a99a1f96490acdb2766` |
| `cycle14/qinfo_compute_run.log` | 20,117 | `5bc473f83b2c5b4f2a36cb7871a62e7b68146d417eb6e3b882cd1063cb1a1a9e` |
| `cycle14/qinfo_theory_water_output.json` | 0; incomplete | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `cycle14/run_and_measure.py` | 930 | `686b421db31fc2cf0d41bc122083641f743fb29accfd815570af0c3145726c47` |
| `cycle14/runtime_water_output.json` | 7,424 | `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6` |
| `cycle14/stored_benchmark_measured.txt` | 7,621 | `4e6ef84025599f12dec23f158c39a2f4a6fbd6fad85894068084ce971feb3f7d` |

No PNA reproduction report or task-owned theorist report was returned. The partial computational log is preserved below, including its initial unavailable-`/usr/bin/time` errors and its subsequent portable runner recovery.

## Lead-agent recovery step (not a specialist completion)

The lead agent performed one bounded, read-only recovery validation after establishing that the specialist references no longer existed.

Commands and observed results:

- `python -m unittest discover -s tests -p 'test_*.py' -v` from the exact snapshot: **82/82 PASS** in 0.377 s. A Starlette/httpx deprecation warning was emitted; no test failed.
- `python -m src.simulation.water_reference`: exit 0; output 7,424 bytes; SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.
- `PYTHONPATH=.../Project-Om python cycle13/pna_negative_attacks.py`: generic Brahma/evidence invalid cases **12 accepted / 0 rejected / 0 errors**; closed water mutations **0 accepted / 12 rejected / 0 errors**.
- `python cycle14/independent_water_check.py`: PASS; H input/output = 2 mol-atoms, O input/output = 1 mol-atoms, input mass 18.01528 g, water mass 18.0153 g, rounded residual 0.00002 g, system enthalpy −285.830 kJ, surroundings +285.830 kJ, isotope `UNRESOLVED`, no quantum/dynamic solver.
- Dependency/source scan: `requirements.txt` contains FastAPI, Uvicorn, Pydantic, PyYAML and httpx only. No Qiskit, Cirq, PennyLane, Braket, quantum circuit/runtime/solver, phase-estimation or VQE implementation was found. The only matched `hamiltonian` token is a routing keyword in `src/council/router.py`.

These are lead-agent software/analytical observations. They do not complete or impersonate any interrupted specialist review.

## Current primary-source research boundary

- Aspuru-Guzik et al., *Simulated Quantum Computation of Molecular Energies*, Science (2005), DOI [10.1126/science.1113479](https://doi.org/10.1126/science.1113479): primary work on phase-estimation-style molecular electronic-energy computation. It addresses an electronic Hamiltonian/eigenvalue problem, not this stored stoichiometric/thermochemical ledger.
- Peruzzo et al., *A variational eigenvalue solver on a photonic quantum processor*, Nature Communications 5, 4213 (2014), DOI [10.1038/ncomms5213](https://doi.org/10.1038/ncomms5213): primary VQE demonstration for molecular-energy estimation, not evidence that quantum computation improves the current benchmark.
- Kanasugi et al., *Enabling Chemically Accurate Quantum Phase Estimation in the Early Fault-Tolerant Regime* (arXiv:2603.22778, submitted 2026-03-24), [arXiv](https://arxiv.org/abs/2603.22778): modeled resource estimates for active-space molecular Hamiltonians. Its approximately `10^5` physical-qubit and days-to-weeks estimates for studied 20–50 spatial-orbital systems are architecture/model-dependent and **frontier modeled output**, not measured quantum advantage and not a requirement for Project Om's current water ledger.

`CLM:QI:C14:CLASSICAL_SCOPE:v1` — The current benchmark uses deterministic JSON parsing, decimal arithmetic and fixed ledger validation; no electronic Hamiltonian, quantum circuit or quantum runtime is invoked. **Evidence grade:** demonstrated software behavior for exact head only.

`ASM:QI:C14:TASK_BOUNDARY:v1` — Molecular electronic-energy estimation is a different question from reproducing the stored standard-state bookkeeping result.

`CTR:QI:C14:GREEN_VS_REVIEW:v1` — **OPEN:** 82/82 software tests pass, yet the selected independent role reviews were interrupted. Green CI/tests do not substitute for returned specialist evidence.

`FAL:QI:C14:NO_QUANTUM_RUNTIME:v1` — Falsified if an authenticated exact-head trace shows that benchmark outputs depend on a quantum circuit, simulator, device, Hamiltonian solver or quantum-only result.

## Gate decisions and next work

- **Vishnu: REJECT / contract freeze blocked.** Generic evidence/atomic attacks remain fail-open; independent PNA reproducibility and QI theory/computation reports did not return.
- **Mahesh: physical/operational release rejected; analysis-only.**
- Isotope/nuclide/isotopologue identity remains `UNRESOLVED`; nuclide conservation remains `NOT_EVALUATED`.
- Phase 1 remains **IN PROGRESS**.
- Completed role count does not increase. After terminal failure recording: **39 completed, 62 queued, 3 failed**.
- A retry must use a new cycle/task identity under the operations contract; these terminal records must not be overwritten. The PNA synthesizer remains blocked by the missing reproducibility receipt.
- Draft PR #1 and `main` are unchanged.

---

## Preserved partial output — QI computational run log

```text
## AUTH
792bbccf85519c75a85c8b999380395acc9ddaa6
7d58dd94c81368396115dd7de4c29222291778ca
0beabb26ad63fc435d2d1ef1edea1a30e2ea2f6b
0d074260343de0a1f6e1afe35be60fc6809d08e5
7656d7b21d8eec8fe452fede6681ae02b668815a
## INDEPENDENT
/bin/bash: line 7: /usr/bin/time: No such file or directory
## STORED_BENCHMARK
/bin/bash: line 9: /usr/bin/time: No such file or directory
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855  /tmp/qinfo_water_runtime.json
Traceback (most recent call last):
  File "<string>", line 1, in <module>
  File "/opt/codex/runtimes/codex-primary-runtime/dependencies/python/lib/python3.12/json/__init__.py", line 346, in loads
    return _default_decoder.decode(s)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/codex/runtimes/codex-primary-runtime/dependencies/python/lib/python3.12/json/decoder.py", line 338, in decode
    obj, end = self.raw_decode(s, idx=_w(s, 0).end())
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/codex/runtimes/codex-primary-runtime/dependencies/python/lib/python3.12/json/decoder.py", line 356, in raw_decode
    raise JSONDecodeError("Expecting value", s, err.value) from None
json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)
## AFFECTED_TESTS
/bin/bash: line 13: /usr/bin/time: No such file or directory
## FULL_GATE
/bin/bash: line 15: /usr/bin/time: No such file or directory
/bin/bash: line 16: /usr/bin/time: No such file or directory
## QUANTUM_DEPENDENCY_SCAN
{
  "top_level_imports": [
    "__future__",
    "argparse",
    "collections",
    "copy",
    "dataclasses",
    "datetime",
    "decimal",
    "decomposition",
    "enum",
    "executor",
    "fastapi",
    "feasibility",
    "fractions",
    "hashlib",
    "json",
    "orchestrator",
    "pathlib",
    "provenance",
    "pydantic",
    "quality",
    "re",
    "registry",
    "router",
    "schemas",
    "skills",
    "src",
    "subprocess",
    "sys",
    "tempfile",
    "typing",
    "unittest",
    "yaml"
  ],
  "quantum_runtime_packages": [],
  "source_token_hits": [
    [
      "src/council/router.py",
      "hamiltonian"
    ]
  ]
}
## INDEPENDENT
{
  "atom_balance_pass": true,
  "calculated": {
    "heat_into_surroundings_kJ": "285.830",
    "hydrogen_atoms_input_mol": "2",
    "hydrogen_atoms_output_mol": "2",
    "mass_residual_g": "0.00002",
    "oxygen_atoms_input_mol": "1.0",
    "oxygen_atoms_output_mol": "1",
    "system_enthalpy_change_kJ": "-285.830",
    "total_input_mass_g": "18.01528",
    "water_mass_g": "18.0153"
  },
  "elapsed_seconds": "0.000497",
  "expected_vs_actual_failures": {},
  "golden_file_sha256": "9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6",
  "imports_project_code": false,
  "isotope_status": "UNRESOLVED",
  "manifest_canonical_sha256": "6ff6a7af3ad3e07c394ba25b7cfb6d2fd63ba2db4ac13a545b3d3dfcddc65d65",
  "manifest_file_sha256": "a129fed47b37e03553ec113423fb279302d7e70c5d676d64d6ffa5594560256e",
  "method": "independent_decimal_stoichiometric_and_thermochemical_transcription",
  "python": "3.12.14",
  "quantum_or_dynamic_solver": "none",
  "status": "PASS"
}
{"command": ["python3", "/workspace/scratch/54c3adaf339c/cycle14/independent_water_check.py"], "exit_code": 0, "max_rss_kib_linux": 9984, "system_cpu_seconds": 0.013666, "user_cpu_seconds": 0.027252, "wall_seconds": 0.041183}
## STORED_BENCHMARK
{"command": ["python3", "-m", "src.simulation.water_reference"], "exit_code": 0, "max_rss_kib_linux": 11520, "system_cpu_seconds": 0.040421, "user_cpu_seconds": 0.060086, "wall_seconds": 0.101777}
9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6  /workspace/scratch/54c3adaf339c/cycle14/runtime_water_output.json
GOLDEN_EXACT_MATCH=True
{"heat_into_surroundings_kJ": "285.830", "heat_into_system_kJ": "-285.830", "hydrogen_remaining_mol": "0", "mass_residual_g": "0.00002", "minimum_electricity_kJ": null, "oxygen_remaining_mol": "0.0", "system_enthalpy_change_kJ": "-285.830", "total_input_mass_g": "18.01528", "total_output_and_remaining_mass_g": "18.01530", "upstream_energy_kJ": null, "water_mass_g": "18.0153", "water_mol": "1"}
ISOTOPE_STATUS=UNRESOLVED
QUANTUM_SOLVER=none
## AFFECTED_TESTS
test_checked_golden_exactly_matches_runtime_invariant_evaluator_payload (tests.test_water_reference.WaterReferenceTests.test_checked_golden_exactly_matches_runtime_invariant_evaluator_payload) ... ok
test_cli_reproduces_golden_and_rejects_invalid_manifest (tests.test_water_reference.WaterReferenceTests.test_cli_reproduces_golden_and_rejects_invalid_manifest) ... ok
test_contradictory_phase_isotope_species_device_and_energy_are_rejected (tests.test_water_reference.WaterReferenceTests.test_contradictory_phase_isotope_species_device_and_energy_are_rejected) ... ok
test_excess_feedstock_remains_in_inventory (tests.test_water_reference.WaterReferenceTests.test_excess_feedstock_remains_in_inventory) ... ok
test_insufficient_feedstock_is_rejected (tests.test_water_reference.WaterReferenceTests.test_insufficient_feedstock_is_rejected) ... ok
test_invalid_or_missing_inventory_is_rejected (tests.test_water_reference.WaterReferenceTests.test_invalid_or_missing_inventory_is_rejected) ... ok
test_manifest_binding_is_stable_and_changes_with_inventory (tests.test_water_reference.WaterReferenceTests.test_manifest_binding_is_stable_and_changes_with_inventory) ... ok
test_nonfinite_json_constant_is_rejected_at_load (tests.test_water_reference.WaterReferenceTests.test_nonfinite_json_constant_is_rejected_at_load) ... ok
test_pinned_chemistry_sources_and_assumptions_reject_tampering (tests.test_water_reference.WaterReferenceTests.test_pinned_chemistry_sources_and_assumptions_reject_tampering) ... ok
test_primary_source_and_claim_links_are_stable (tests.test_water_reference.WaterReferenceTests.test_primary_source_and_claim_links_are_stable) ... ok
test_reference_accounting_contract_and_uncertainty_are_explicit (tests.test_water_reference.WaterReferenceTests.test_reference_accounting_contract_and_uncertainty_are_explicit) ... ok
test_required_keys_are_rejected_when_missing_recursively (tests.test_water_reference.WaterReferenceTests.test_required_keys_are_rejected_when_missing_recursively) ... ok
test_unknown_keys_are_rejected_recursively (tests.test_water_reference.WaterReferenceTests.test_unknown_keys_are_rejected_recursively) ... ok

----------------------------------------------------------------------
Ran 13 tests in 0.135s

OK
{"command": ["python3", "-m", "unittest", "-v", "tests.test_water_reference"], "exit_code": 0, "max_rss_kib_linux": 14336, "system_cpu_seconds": 0.053485, "user_cpu_seconds": 0.149027, "wall_seconds": 0.20915}
## COMPILE_GATE
{"command": ["python3", "-m", "compileall", "-q", "src", "tests"], "exit_code": 0, "max_rss_kib_linux": 9728, "system_cpu_seconds": 0.014889, "user_cpu_seconds": 0.025893, "wall_seconds": 0.041109}
## FULL_GATE
/root/.local/lib/python3.12/site-packages/fastapi/testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
  from starlette.testclient import TestClient as TestClient  # noqa
test_multiscale_contract_is_complete (test_brahma_phase1.BrahmaPhase1Tests.test_multiscale_contract_is_complete) ... ok
test_provenance_is_stable (test_brahma_phase1.BrahmaPhase1Tests.test_provenance_is_stable) ... ok
test_safe_scope_assumption_is_explicit (test_brahma_phase1.BrahmaPhase1Tests.test_safe_scope_assumption_is_explicit) ... ok
test_unknown_science_fails_closed (test_brahma_phase1.BrahmaPhase1Tests.test_unknown_science_fails_closed) ... ok
test_health_loads_real_registry_without_claiming_workers (test_council_startup.CouncilStartupTests.test_health_loads_real_registry_without_claiming_workers) ... ok
test_invalid_request_is_rejected (test_council_startup.CouncilStartupTests.test_invalid_request_is_rejected) ... ok
test_plan_routes_water_to_chemistry_and_thermodynamics (test_council_startup.CouncilStartupTests.test_plan_routes_water_to_chemistry_and_thermodynamics) ... ok
test_assumption_links_require_known_claims_and_sources (test_evidence_contract.EvidenceContractTests.test_assumption_links_require_known_claims_and_sources) ... ok
test_blank_and_malformed_ids_are_rejected (test_evidence_contract.EvidenceContractTests.test_blank_and_malformed_ids_are_rejected) ... ok
test_broken_links_are_rejected (test_evidence_contract.EvidenceContractTests.test_broken_links_are_rejected) ... ok
test_complete_claim_to_source_contract_is_accepted (test_evidence_contract.EvidenceContractTests.test_complete_claim_to_source_contract_is_accepted) ... ok
test_corroboration_is_derived_from_distinct_sources (test_evidence_contract.EvidenceContractTests.test_corroboration_is_derived_from_distinct_sources) ... ok
test_duplicate_ids_are_rejected (test_evidence_contract.EvidenceContractTests.test_duplicate_ids_are_rejected) ... ok
test_grade_specific_promotion_and_falsification_are_enforced (test_evidence_contract.EvidenceContractTests.test_grade_specific_promotion_and_falsification_are_enforced) ... ok
test_ledger_is_immutable_after_validation (test_evidence_contract.EvidenceContractTests.test_ledger_is_immutable_after_validation) ... ok
test_legacy_record_gets_stable_ids_and_spelling_compatibility (test_evidence_contract.EvidenceContractTests.test_legacy_record_gets_stable_ids_and_spelling_compatibility) ... ok
test_legacy_records_cannot_promote_or_claim_corroboration (test_evidence_contract.EvidenceContractTests.test_legacy_records_cannot_promote_or_claim_corroboration) ... ok
test_missing_or_speculative_support_cannot_promote_claim (test_evidence_contract.EvidenceContractTests.test_missing_or_speculative_support_cannot_promote_claim) ... ok
test_missing_support_stays_visible_and_speculative (test_evidence_contract.EvidenceContractTests.test_missing_support_stays_visible_and_speculative) ... ok
test_modalities_are_explicit_and_exhaustive (test_evidence_contract.EvidenceContractTests.test_modalities_are_explicit_and_exhaustive) ... ok
test_open_contradiction_and_dissent_are_preserved_for_speculation (test_evidence_contract.EvidenceContractTests.test_open_contradiction_and_dissent_are_preserved_for_speculation) ... ok
test_open_contradiction_cannot_be_hidden_by_promotion (test_evidence_contract.EvidenceContractTests.test_open_contradiction_cannot_be_hidden_by_promotion) ... ok
test_persona_and_numeric_confidence_are_not_evidence_fields (test_evidence_contract.EvidenceContractTests.test_persona_and_numeric_confidence_are_not_evidence_fields) ... ok
test_resolved_contradiction_requires_rationale_and_resolution_sources (test_evidence_contract.EvidenceContractTests.test_resolved_contradiction_requires_rationale_and_resolution_sources) ... ok
test_speculation_modality_cannot_be_relabelled_demonstrated (test_evidence_contract.EvidenceContractTests.test_speculation_modality_cannot_be_relabelled_demonstrated) ... ok
test_support_assumption_and_contradiction_links_are_bidirectional (test_evidence_contract.EvidenceContractTests.test_support_assumption_and_contradiction_links_are_bidirectional) ... ok
test_ai_ctr_001_reverse_support_link_is_mandatory (test_evidence_redteam_cycle8.EvidenceRedTeamCycle8Tests.test_ai_ctr_001_reverse_support_link_is_mandatory) ... ok
test_ai_ctr_002_reverse_assumption_link_is_mandatory (test_evidence_redteam_cycle8.EvidenceRedTeamCycle8Tests.test_ai_ctr_002_reverse_assumption_link_is_mandatory) ... ok
test_ai_ctr_003_reverse_contradiction_link_is_mandatory (test_evidence_redteam_cycle8.EvidenceRedTeamCycle8Tests.test_ai_ctr_003_reverse_contradiction_link_is_mandatory) ... ok
test_ai_ctr_004_legacy_agent_assertion_cannot_be_demonstrated (test_evidence_redteam_cycle8.EvidenceRedTeamCycle8Tests.test_ai_ctr_004_legacy_agent_assertion_cannot_be_demonstrated) ... ok
test_ai_ctr_005_single_self_attested_corroboration_is_not_independent (test_evidence_redteam_cycle8.EvidenceRedTeamCycle8Tests.test_ai_ctr_005_single_self_attested_corroboration_is_not_independent) ... ok
test_ai_ctr_006_model_output_cannot_be_promoted_to_demonstrated (test_evidence_redteam_cycle8.EvidenceRedTeamCycle8Tests.test_ai_ctr_006_model_output_cannot_be_promoted_to_demonstrated) ... ok
test_ai_ctr_007_resolution_without_resolution_evidence_is_rejected (test_evidence_redteam_cycle8.EvidenceRedTeamCycle8Tests.test_ai_ctr_007_resolution_without_resolution_evidence_is_rejected) ... ok
test_ai_ctr_008_post_init_mutation_cannot_bypass_validation (test_evidence_redteam_cycle8.EvidenceRedTeamCycle8Tests.test_ai_ctr_008_post_init_mutation_cannot_bypass_validation) ... ok
test_ai_ctr_009_trailing_separator_is_not_a_canonical_identifier (test_evidence_redteam_cycle8.EvidenceRedTeamCycle8Tests.test_ai_ctr_009_trailing_separator_is_not_a_canonical_identifier) ... ok
test_ai_ctr_010_duplicate_citation_aliases_are_not_independent_sources (test_evidence_redteam_cycle8.EvidenceRedTeamCycle8Tests.test_ai_ctr_010_duplicate_citation_aliases_are_not_independent_sources) ... ok
test_ai_ctr_011_critical_assumption_needs_rationale_and_source (test_evidence_redteam_cycle8.EvidenceRedTeamCycle8Tests.test_ai_ctr_011_critical_assumption_needs_rationale_and_source) ... ok
test_ai_ctr_012_agent_assertion_is_not_a_locatable_primary_source (test_evidence_redteam_cycle8.EvidenceRedTeamCycle8Tests.test_ai_ctr_012_agent_assertion_is_not_a_locatable_primary_source) ... ok
test_positive_complete_source_graph_is_accepted (test_evidence_redteam_cycle8.EvidenceRedTeamCycle8Tests.test_positive_complete_source_graph_is_accepted) ... ok
test_positive_modeled_output_stays_explicitly_non_demonstrated (test_evidence_redteam_cycle8.EvidenceRedTeamCycle8Tests.test_positive_modeled_output_stays_explicitly_non_demonstrated) ... ok
test_any_blank_or_placeholder_source_blocks_metadata_readiness (test_integrity_regressions.IntegrityRegressions.test_any_blank_or_placeholder_source_blocks_metadata_readiness) ... ok
test_blank_identity_cannot_complete_quorum (test_integrity_regressions.IntegrityRegressions.test_blank_identity_cannot_complete_quorum) ... ok
test_complete_manifest_is_metadata_validation_only (test_integrity_regressions.IntegrityRegressions.test_complete_manifest_is_metadata_validation_only) ... ok
test_distinct_specialists_can_complete_metadata_quorum (test_integrity_regressions.IntegrityRegressions.test_distinct_specialists_can_complete_metadata_quorum) ... ok
test_duplicate_rows_cannot_impersonate_independent_quorum (test_integrity_regressions.IntegrityRegressions.test_duplicate_rows_cannot_impersonate_independent_quorum) ... ok
test_placeholder_manifest_cannot_claim_ready_metadata (test_integrity_regressions.IntegrityRegressions.test_placeholder_manifest_cannot_claim_ready_metadata) ... ok
test_target_intent_does_not_establish_scientific_evidence (test_integrity_regressions.IntegrityRegressions.test_target_intent_does_not_establish_scientific_evidence) ... ok
test_unknown_target_receives_full_council_intake (test_integrity_regressions.IntegrityRegressions.test_unknown_target_receives_full_council_intake) ... ok
test_water_routes_to_relevant_science_and_required_reviews (test_integrity_regressions.IntegrityRegressions.test_water_routes_to_relevant_science_and_required_reviews) ... ok
test_definitions_and_queue_are_not_running (test_operations.OperationsTests.test_definitions_and_queue_are_not_running) ... ok
test_duplicate_definitions_and_backlog_mismatch_rejected (test_operations.OperationsTests.test_duplicate_definitions_and_backlog_mismatch_rejected) ... ok
test_duplicate_execution_id_rejected (test_operations.OperationsTests.test_duplicate_execution_id_rejected) ... ok
test_exact_roster_and_question_mapping (test_operations.OperationsTests.test_exact_roster_and_question_mapping) ... ok
test_failed_batch_does_not_partially_modify_input (test_operations.OperationsTests.test_failed_batch_does_not_partially_modify_input) ... ok
test_failure_retains_error_and_partial_output (test_operations.OperationsTests.test_failure_retains_error_and_partial_output) ... ok
test_invalid_lifecycle_and_duplicate_results_rejected (test_operations.OperationsTests.test_invalid_lifecycle_and_duplicate_results_rejected) ... ok
test_invalid_revision_contract_rejected (test_operations.OperationsTests.test_invalid_revision_contract_rejected) ... ok
test_legacy_manifest_and_callers_migrate_on_update (test_operations.OperationsTests.test_legacy_manifest_and_callers_migrate_on_update) ... ok
test_observed_start_and_completion_leave_inputs_unchanged (test_operations.OperationsTests.test_observed_start_and_completion_leave_inputs_unchanged) ... ok
test_placeholder_and_invalid_completed_provenance_rejected (test_operations.OperationsTests.test_placeholder_and_invalid_completed_provenance_rejected) ... ok
test_stale_snapshot_revision_conflicts (test_operations.OperationsTests.test_stale_snapshot_revision_conflicts) ... ok
test_successful_batch_is_atomic_single_revision (test_operations.OperationsTests.test_successful_batch_is_atomic_single_revision) ... ok
test_timestamps_and_execution_provenance_required (test_operations.OperationsTests.test_timestamps_and_execution_provenance_required) ... ok
test_unknown_and_mismatched_role_identity_rejected (test_operations.OperationsTests.test_unknown_and_mismatched_role_identity_rejected) ... ok
test_benchmark_fail_closed (test_research_stack.ResearchStackTests.test_benchmark_fail_closed) ... ok
test_calibration (test_research_stack.ResearchStackTests.test_calibration) ... ok
test_physics_gate (test_research_stack.ResearchStackTests.test_physics_gate) ... ok
test_quality_research99_candidate (test_research_stack.ResearchStackTests.test_quality_research99_candidate) ... ok
test_reproducibility_manifest (test_research_stack.ResearchStackTests.test_reproducibility_manifest) ... ok
test_checked_golden_exactly_matches_runtime_invariant_evaluator_payload (test_water_reference.WaterReferenceTests.test_checked_golden_exactly_matches_runtime_invariant_evaluator_payload) ... ok
test_cli_reproduces_golden_and_rejects_invalid_manifest (test_water_reference.WaterReferenceTests.test_cli_reproduces_golden_and_rejects_invalid_manifest) ... ok
test_contradictory_phase_isotope_species_device_and_energy_are_rejected (test_water_reference.WaterReferenceTests.test_contradictory_phase_isotope_species_device_and_energy_are_rejected) ... ok
test_excess_feedstock_remains_in_inventory (test_water_reference.WaterReferenceTests.test_excess_feedstock_remains_in_inventory) ... ok
test_insufficient_feedstock_is_rejected (test_water_reference.WaterReferenceTests.test_insufficient_feedstock_is_rejected) ... ok
test_invalid_or_missing_inventory_is_rejected (test_water_reference.WaterReferenceTests.test_invalid_or_missing_inventory_is_rejected) ... ok
test_manifest_binding_is_stable_and_changes_with_inventory (test_water_reference.WaterReferenceTests.test_manifest_binding_is_stable_and_changes_with_inventory) ... ok
test_nonfinite_json_constant_is_rejected_at_load (test_water_reference.WaterReferenceTests.test_nonfinite_json_constant_is_rejected_at_load) ... ok
test_pinned_chemistry_sources_and_assumptions_reject_tampering (test_water_reference.WaterReferenceTests.test_pinned_chemistry_sources_and_assumptions_reject_tampering) ... ok
test_primary_source_and_claim_links_are_stable (test_water_reference.WaterReferenceTests.test_primary_source_and_claim_links_are_stable) ... ok
test_reference_accounting_contract_and_uncertainty_are_explicit (test_water_reference.WaterReferenceTests.test_reference_accounting_contract_and_uncertainty_are_explicit) ... ok
test_required_keys_are_rejected_when_missing_recursively (test_water_reference.WaterReferenceTests.test_required_keys_are_rejected_when_missing_recursively) ... ok
test_unknown_keys_are_rejected_recursively (test_water_reference.WaterReferenceTests.test_unknown_keys_are_rejected_recursively) ... ok

----------------------------------------------------------------------
Ran 82 tests in 0.327s

OK
{"command": ["python3", "-m", "unittest", "discover", "-s", "tests", "-v"], "exit_code": 0, "max_rss_kib_linux": 40492, "system_cpu_seconds": 0.058916, "user_cpu_seconds": 0.710825, "wall_seconds": 0.771833}

```

## Preserved partial tool — independent water check

```python
#!/usr/bin/env python3
"""Independent analytical check: deliberately does not import Project Om code."""

from decimal import Decimal, getcontext
import hashlib
import json
from pathlib import Path
import sys
import time

ROOT = Path("/workspace/scratch/54c3adaf339c/Project-Om")
MANIFEST = ROOT / "benchmarks/water_reference.json"
GOLDEN = ROOT / "research/cycles/2026-09-10-water-reference-output.json"


def canonical_sha256(value: object) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def main() -> int:
    started = time.perf_counter()
    getcontext().prec = 50
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    golden = json.loads(GOLDEN.read_text(encoding="utf-8"))

    h2_mol = Decimal(manifest["inputs"]["hydrogen_mol"])
    o2_mol = Decimal(manifest["inputs"]["oxygen_mol"])
    water_mol = Decimal(manifest["inputs"]["target_water_mol"])
    h2_mm = Decimal(next(s["molar_mass_g_per_mol"] for s in manifest["sources"] if s["formula"] == "H2"))
    o2_mm = Decimal(next(s["molar_mass_g_per_mol"] for s in manifest["sources"] if s["formula"] == "O2"))
    water_source = next(s for s in manifest["sources"] if s["formula"] == "H2O")
    water_mm = Decimal(water_source["molar_mass_g_per_mol"])
    formation_h = Decimal(water_source["formation_enthalpy_kJ_per_mol"])

    calculated = {
        "hydrogen_atoms_input_mol": h2_mol * 2,
        "hydrogen_atoms_output_mol": water_mol * 2,
        "oxygen_atoms_input_mol": o2_mol * 2,
        "oxygen_atoms_output_mol": water_mol,
        "total_input_mass_g": h2_mol * h2_mm + o2_mol * o2_mm,
        "water_mass_g": water_mol * water_mm,
        "mass_residual_g": water_mol * water_mm - (h2_mol * h2_mm + o2_mol * o2_mm),
        "system_enthalpy_change_kJ": water_mol * formation_h,
        "heat_into_surroundings_kJ": -(water_mol * formation_h),
    }
    expected = {
        "total_input_mass_g": Decimal(golden["outputs"]["total_input_mass_g"]),
        "water_mass_g": Decimal(golden["outputs"]["water_mass_g"]),
        "mass_residual_g": Decimal(golden["outputs"]["mass_residual_g"]),
        "system_enthalpy_change_kJ": Decimal(golden["outputs"]["system_enthalpy_change_kJ"]),
        "heat_into_surroundings_kJ": Decimal(golden["outputs"]["heat_into_surroundings_kJ"]),
    }
    failures = {key: {"actual": str(calculated[key]), "expected": str(value)} for key, value in expected.items() if calculated[key] != value}
    atoms_ok = (
        calculated["hydrogen_atoms_input_mol"] == calculated["hydrogen_atoms_output_mol"]
        and calculated["oxygen_atoms_input_mol"] == calculated["oxygen_atoms_output_mol"]
    )
    output = {
        "method": "independent_decimal_stoichiometric_and_thermochemical_transcription",
        "imports_project_code": False,
        "python": sys.version.split()[0],
        "manifest_file_sha256": hashlib.sha256(MANIFEST.read_bytes()).hexdigest(),
        "manifest_canonical_sha256": canonical_sha256(manifest),
        "golden_file_sha256": hashlib.sha256(GOLDEN.read_bytes()).hexdigest(),
        "isotope_status": manifest["composition"]["isotope_status"],
        "quantum_or_dynamic_solver": manifest["assumptions"]["quantum_or_dynamic_solver"],
        "atom_balance_pass": atoms_ok,
        "calculated": {key: str(value) for key, value in calculated.items()},
        "expected_vs_actual_failures": failures,
        "elapsed_seconds": f"{time.perf_counter() - started:.6f}",
        "status": "PASS" if atoms_ok and not failures else "FAIL",
    }
    print(json.dumps(output, indent=2, sort_keys=True))
    return 0 if output["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())

```

## Preserved partial tool — portable timing runner

```python
#!/usr/bin/env python3
"""Run one command and emit stable timing/resource metadata."""

import json
import resource
import subprocess
import sys
import time


def main() -> int:
    argv = sys.argv[1:]
    if argv and argv[0] == "--":
        argv = argv[1:]
    started = time.perf_counter()
    result = subprocess.run(argv, text=True, capture_output=True)
    elapsed = time.perf_counter() - started
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    sys.stdout.write(result.stdout)
    sys.stderr.write(result.stderr)
    print(json.dumps({
        "command": argv,
        "exit_code": result.returncode,
        "wall_seconds": round(elapsed, 6),
        "user_cpu_seconds": round(usage.ru_utime, 6),
        "system_cpu_seconds": round(usage.ru_stime, 6),
        "max_rss_kib_linux": usage.ru_maxrss,
    }, sort_keys=True))
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())

```
