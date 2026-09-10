# Project Om Council cycle — Phase 1 contract-hardening build

- **Cycle ID:** `2026-09-10T145830Z-contract-hardening-build-cycle`
- **Observed role start UTC:** `2026-09-10T14:58:30Z`
- **Finished UTC:** `2026-09-10T15:18:10Z`
- **Authoritative base revision:** `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- **Pre-cycle operations head:** `96a28e53522d9252ad0860ae1e90710a83725750`
- **Pre-cycle recorded state:** 15 completed, 89 queued, 0 running, 0 failed
- **Code branch:** `codex/phase1-contract-hardening-20260910t1458z`
- **Code head:** `90570576de50ff2769f39514d73d2608d66f1c5c`
- **Draft PR:** [#1 Phase 1: harden evidence, water, and lifecycle contracts](https://github.com/dev091/Project-Om/pull/1)
- **Code changes:** nine reviewable files on the separate branch; main was not changed or auto-merged
- **Phase status:** Phase 1 remains IN PROGRESS; contract freeze remains blocked pending independent review and remaining integration/gates

## Counted role executions

| Logical task | Runtime execution reference | Output SHA-256 | Terminal status |
|---|---|---|---|
| `phase1-initial/chemistry_molecular::computational_scientist` | `/root/chem_compute_cycle6` | `2419c35bfa5d79583aba393d8d5709502e5f3c7345f671eb31a0a11df6d180ce` | completed |
| `phase1-initial/ai_for_science::computational_scientist` | `/root/ai_compute_cycle6` | `b5897462d6912ecb25fe405f6e6cff9a23121fe921e12e91bc1469d3b739987a` | completed |
| `phase1-initial/scientific_computing::computational_scientist` | `/root/scicomp_compute_cycle6` | `4ac55aab251a80721d909eb18a39e42aa15fc24e0f1e2379ccc5b8eb4abd98d3` | completed |

These were bounded implementation runs with disjoint file ownership. They are not permanent agents, human reviewers, or evidence of continuous uptime.

## Council synthesis

1. **Water contract hardened:** the v1.1 manifest now has recursive exact-key validation; explicit H2(g), O2(g), H2O(l) species/formulas/phases/rational stoichiometry; `isotope_status=UNRESOLVED`; no physical device; null electricity/upstream energy; stable claim/source IDs; and a primary calorimetry reference with its exact scope.
2. **Prior skeptic attacks closed in the branch:** contradictory phases, isotope declarations, extra species, device/energy claims, unknown fields, fabricated provenance-shaped fields, phase/value/unit/sign/source tampering, and missing required fields are rejected in tests.
3. **Deterministic golden:** runtime metadata was removed from the scientific evaluator payload. The checked golden is asserted exactly and matches a fresh run. Manifest binding is `6ff6a7af3ad3e07c394ba25b7cfb6d2fd63ba2db4ac13a545b3d3dfcddc65d65`.
4. **Evidence contract added:** stable source/claim/support/assumption/contradiction IDs, explicit evidence modality, referential-integrity checks, unsupported-claim fail-closed behavior, visible open dissent, and rejection of persona/uncalibrated numeric confidence as evidence.
5. **Lifecycle strengthened:** new manifests have schema 1.1 and monotonic revisions; callers can use expected revisions for optimistic stale-snapshot rejection; completed results require a 40-lowercase-hex revision and reject placeholder sources/references. Legacy 1.0 manifests migrate on mutation.
6. **Boundaries preserved:** revision validation is syntactic, not authentication; expected revision is optional for compatibility; persistence/distributed CAS, retry lineage and stale-run recovery remain unimplemented; source bytes are not content-pinned; Brahma end-to-end evidence/water integration and enforced Vishnu/Mahesh gates remain open.
7. **Scientific interpretation:** passing the analytical water contract establishes evaluated-data transcription and deterministic arithmetic only, not kinetics, device feasibility, physical production, or matter creation.

## Validation actually run

- Chemistry role: water tests 13/13 PASS; CLI exit 0; all checks true; exact golden match.
- Scientific-computing role: operations tests 15/15 PASS.
- AI-for-science role: 26 focused/directly affected tests PASS; Python compilation PASS. Ruff was unavailable and no lint result is claimed.
- Combined repository gate: `python -m compileall -q src` PASS.
- Combined repository gate: `python -m unittest discover -s tests -p 'test_*.py' -v` → **62/62 PASS** with one nonfatal Starlette/httpx deprecation warning.
- Fresh `python -m src.simulation.water_reference` → `analytical_accounting_passed`, all checks true, exact checked-golden equality.
- Draft PR CI: [Research-99 Core CI run 34494700900](https://github.com/dev091/Project-Om/actions/runs/34494700900) completed **SUCCESS** on head `90570576de50ff2769f39514d73d2608d66f1c5c`.

## Vishnu and Mahesh gates

- **Vishnu:** NOT PASSED. The engine remains unimplemented/failing; code and CI success are not a Vishnu scientific acceptance.
- **Mahesh:** computational-only boundary preserved, but the general hazard/legal/misuse gate remains unenforced and authorizes no physical progression.
- **Phase 1:** remains IN PROGRESS. This branch resolves specific contract defects but is unmerged and still needs independent code/scientific review plus Brahma integration, source-content binding, persistent lifecycle CAS/recovery, and enforced gates.

## Next bounded work

Run independent skeptic and reproducibility review against draft PR #1 and its exact head. If accepted, keep the PR reviewable for explicit merge authorization; do not auto-merge. Then implement Brahma water/evidence integration and executable Vishnu/Mahesh decisions in a later reviewed branch.

---

## Result 1 — Chemistry/Molecular Computational Scientist

# Chemistry/Molecular Computational Scientist — water benchmark, cycle 6

## Terminal completion

Identity: `team_id=chemistry_molecular`; `role=computational_scientist`; `task_id=phase1-initial/chemistry_molecular::computational_scientist`.

The bounded implementation is complete. The water benchmark is now a closed, deterministic v1.1 thermochemical-transcription contract. This result does not freeze Phase 1 or claim physical/practical water production.

## Implemented contract

- Versioned the manifest with `schema_version=1.1` and `contract_version=1.1.0`; model version is `1.1.0`.
- Required the reaction `H2(g) + 0.5 O2(g) -> H2O(l)` at extent `1 mol`, `298.15 K`, and `1 bar`.
- Added closed species records for H2, O2, and H2O containing stable species ID, role, neutral formula, material phase, and exact rational coefficient.
- Added `isotope_status=UNRESOLVED`, conventional-formula mass basis, and neutral charge-state declarations.
- Added the explicit boundary values `physical_device_present=false`, `minimum_electricity_kJ=null`, and `upstream_energy_kJ=null`.
- Added stable source IDs `SRC-WAT-001`, `002`, `003`, and `007`; added stable claim IDs `CLM-WAT-001` through `003` and exact claim-to-source links.
- Included Rossini (1931), *The Heat of Formation of Water*, as primary constant-pressure calorimetry supporting the reaction sign, liquid product phase, and approximately `285.9 kJ mol-1` heat-liberation scale. The exact `-285.830 +/- 0.040 kJ mol-1` value remains an evaluated NIST/CODATA-lineage reference value, not an independently replicated modern primary measurement.
- Enforced exact keys and required values recursively for every manifest object and array. Inputs retain the prior bounded decimal domain and excess-inventory behavior.
- Computed elemental residuals from stored formulas and rational stoichiometric coefficients rather than from duplicate hard-coded atom equations.
- Removed runtime metadata from the evaluator result. The stored golden is the deterministic complete evaluator payload and is asserted exactly in tests.

## Falsification coverage

Tests now reject all cycle-5 attack classes:

- unknown top-level and nested fields;
- contradictory reactant or product phases;
- contradictory isotope declarations;
- extra or fabricated species/source records;
- device-present, minimum-electricity, or upstream-energy assertions;
- fabricated source hash or claim provenance fields;
- gas-phase, magnitude, sign, URL, access-date, uncertainty, or heat-sign substitutions;
- missing required fields at root and nested levels;
- insufficient, nonfinite, non-string, negative, or out-of-domain inventory.

## Reproducibility results

Executed from the supplied `Project-Om` root with Python 3.12.14 and `PYTHONDONTWRITEBYTECODE=1`:

```text
python -m unittest tests.test_water_reference -v
Ran 13 tests in 0.139s
OK

python -m src.simulation.water_reference
exit=0
status=analytical_accounting_passed
contract_version=1.1.0
manifest_sha256=6ff6a7af3ad3e07c394ba25b7cfb6d2fd63ba2db4ac13a545b3d3dfcddc65d65
system_enthalpy_change_kJ=-285.830
mass_residual_g=0.00002
all_checks=true
runtime_field_present=false
golden_byte_equal=true
```

Only the requested targeted water tests and CLI were run; the main agent owns the full suite.

File SHA-256 values after validation:

```text
a129fed47b37e03553ec113423fb279302d7e70c5d676d64d6ffa5594560256e  benchmarks/water_reference.json
2f9ec42482fc710d6af46b502d9e9c6f05a8e15bbc546f1e288cbd082189b5df  src/simulation/water_reference.py
facbc4934f99b4995a7ded390e45b017afecc664df173a0981dc1d1f6eeed70d  tests/test_water_reference.py
9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6  research/cycles/2026-09-10-water-reference-output.json
```

The supplied workspace is not a Git repository, so `main@9a6265a503dcaf2e56298927355859e9e8aa6b9c` could not be authenticated locally and no diff command against that revision was available.

## Preserved numerical assertions

- Conventional formula-mass input: `18.01528 g`.
- Tabulated one-mole water mass: `18.0153 g`.
- Rounding residual: `+0.00002 g`, within the existing `0.0001 g` arithmetic tolerance; this is not an exact rest-mass or measured conservation claim.
- Standard-state reaction/system enthalpy at one-mole extent: `-285.830 kJ`.
- Heat into surroundings under the declared constant-pressure, PV-work-only, positive-into-system convention: `+285.830 kJ`.
- Publisher-reported uncertainty text: `+/-0.040 kJ mol-1`; coverage and covariance remain unknown. The `0.000001 kJ` regression tolerance is numerical, not physical uncertainty.

## Assumptions and explicit unknowns

Assumptions remain: existing neutral H2 and O2 feed is inside the boundary; ideal-gas reactant standard states and pure liquid-water standard state; constant pressure with PV work only; endpoints restored to `298.15 K`; stipulated one-mole endpoint; conventional formula molar masses; no physical experiment, kinetic/dynamic solver, or quantum solver.

Explicit unknowns remain:

- isotope composition and sample provenance;
- uncertainty coverage/covariance and modern primary-measurement lineage;
- immutable retrieved source bytes/content hashes;
- kinetics, conversion, actual yield, purity, and activities;
- device design, efficiency, and heat recovery;
- minimum electricity and upstream energy.

The contract is URL/value-pinned, not source-content-pinned. It makes no practical-feasibility, device-performance, minimum-energy, or physical matter-creation claim.

## Vishnu and Mahesh status

- **Vishnu: BLOCKED/not enforced.** This bounded implementation closes the reported water-contract and golden defects, but the existing `VishnuEngine.verify()` remains unimplemented and returns a failed verification. Independent re-review is still required before any freeze decision.
- **Mahesh: simulation-only boundary remains allowable, but gate not implemented.** No physical protocol or progression is authorized. The existing scaffold does not perform a substantive hazard, legal, or misuse assessment.

Final status: **TERMINAL COMPLETION — bounded chemistry/computational implementation and targeted verification complete; Project Om Phase 1 freeze remains pending broader integration and enforced Vishnu/Mahesh review.**


---

## Result 2 — AI-for-Science Computational Scientist

# Cycle 6 AI-for-science computational scientist report

**Identity:** `team_id=ai_for_science`; `role=computational_scientist`; `task_id=phase1-initial/ai_for_science::computational_scientist`  
**Question:** Specify evidence-grounded intent interpretation and contradiction handling without fabricated pathways or confidence.  
**Terminal result:** **IMPLEMENTED AND FOCUSED TESTS PASS.** This is a bounded Phase 1 contract increment, not a Phase 1 completion, scientific validation, pathway implementation, or confidence-calibration result.

## Implemented contract

- Added immutable `SourceRecord`, `ClaimRecord`, and `SupportRecord` types with required, prefix-validated `SRC:...`, `CLM:...`, and `SUP:...` identifiers. Blank/malformed identifiers and blank claim/citation content fail at construction.
- Added the explicit support modalities `source_report`, `observation`, `calculation`, `model_inference`, `extrapolation`, and `speculation`. Unsupported labels such as `persona` are rejected. A speculation item cannot be relabelled above `speculative`.
- Extended `ResearchAssumption` and `ContradictionRecord` with stable `ASM:...` / `CTR:...` identifiers and typed claim/source ID links. Contradiction status is limited to `OPEN`, `RESOLVED`, or `REJECTED`; dissent remains stored and is emitted in ledger summaries.
- `ClaimLedger` now validates duplicate IDs and all support, assumption, contradiction, claim, and source references. Ledger assumptions and contradictions must link to at least one known claim. A non-speculative claim with no substantive linked support is rejected. A non-speculative claim affected by an open contradiction is rejected, even when the claim omits the contradiction from its own forward-link list; this prevents a contradiction from being hidden by asymmetric linking.
- Unsupported claims remain constructible only at the default `speculative` grade and appear in `unsupported_claims`; source-less claims remain visible in `claims_without_sources`.
- Added no confidence field or numeric-confidence inference. Persona, prestige, corroboration language, and confidence are not support modalities and cannot promote a grade through this contract.
- Preserved the four-field legacy `EvidenceRecord` constructor by deriving deterministic SHA-256-based compatibility IDs when IDs are omitted. Explicit blank IDs still fail. The corrected `independently_corroborated` spelling is canonical, while `independently_corrobated` remains readable/accepted and the legacy summary key remains available.

## Adversarial coverage

`tests/test_evidence_contract.py` covers:

1. exact modality enumeration;
2. blank/malformed IDs and blank content;
3. broken claim/source/support links;
4. duplicate IDs;
5. a complete accepted claim-to-source/assumption contract;
6. missing support and speculative-only support;
7. attempted unsupported grade promotion;
8. attempted hiding of an open contradiction;
9. preservation of open contradictions and dissent;
10. assumption links to unknown claims/sources;
11. persona as a fabricated evidence type;
12. numeric confidence injected into a claim;
13. legacy deterministic IDs and spelling compatibility.

## Changed paths

- `Project-Om/src/council/evidence.py`: strict claim/source/support records, modality enum, compatibility record, ledger integrity checks, unsupported/open-contradiction handling, dissent summary.
- `Project-Om/src/brahma/schemas.py`: stable/linkable assumptions and contradictions, constrained contradiction status, nonblank validation, deterministic compatibility IDs for pre-ID callers.
- `Project-Om/tests/test_evidence_contract.py`: 13 focused/adversarial contract tests.
- `cycle6/ai_compute_report.md`: this report.

No other repository or GitHub files were modified by this role.

## Exact verification commands and results

```text
PYTHONDONTWRITEBYTECODE=1 python -m unittest tests.test_evidence_contract -v
# Ran 12 tests in 0.001s — OK (initial focused run before the final valid-contract case was added)

PYTHONDONTWRITEBYTECODE=1 python -m unittest tests.test_brahma_phase1 tests.test_integrity_regressions -v
# Ran 13 tests in 0.015s — OK

python -m ruff check src/council/evidence.py src/brahma/schemas.py tests/test_evidence_contract.py
# Exit 1: No module named ruff. No lint result is claimed.

PYTHONDONTWRITEBYTECODE=1 python -m py_compile src/council/evidence.py src/brahma/schemas.py tests/test_evidence_contract.py
# Exit 0

PYTHONDONTWRITEBYTECODE=1 python -m unittest tests.test_evidence_contract tests.test_brahma_phase1 tests.test_integrity_regressions -v && PYTHONDONTWRITEBYTECODE=1 python -m py_compile src/council/evidence.py src/brahma/schemas.py tests/test_evidence_contract.py
# Combined pre-back-link-tightening run: Ran 26 tests in 0.012s — OK; py_compile exit 0

PYTHONDONTWRITEBYTECODE=1 python -m unittest tests.test_evidence_contract tests.test_brahma_phase1 tests.test_integrity_regressions -v
# After adding mandatory contradiction back-links: one intermediate fixture failed because it retained a forward link to a different omitted contradiction. The fixture was corrected; no product-code relaxation was made.

PYTHONDONTWRITEBYTECODE=1 python -m unittest tests.test_evidence_contract tests.test_brahma_phase1 tests.test_integrity_regressions -v
# Latest run after correction: Ran 26 tests in 0.011s — OK
```

## Assumptions and known gaps

- `CLM:AUTO`, `SRC:AUTO`, `SUP:AUTO`, `ASM:AUTO`, and `CTR:AUTO` compatibility IDs are deterministic content hashes, not durable semantic-version governance. New persisted records should supply explicit versioned IDs; supersession/version lifecycle is still a future contract.
- The ledger validates identity, linkage, modality, unsupported-state discipline, and contradiction visibility. It does not decide whether a real source is scientifically adequate for G1/G2/G3, authenticate source bytes, check retractions/replications, establish investigator independence, or calibrate probabilistic confidence.
- A linked `source_report` can be appropriate for a bounded authoritative reference claim; material grade adequacy still requires the Council promotion gates and cannot be inferred from linkage alone.
- The Brahma engine is intentionally not broadly integrated with the ledger in this role. It still returns no invented pathways, and intent/target text remains speculative rather than evidence. Blueprint claim embedding, adapter evidence, and pathway generation remain open.
- The supplied project export has no `.git` metadata, so this role did not authenticate or diff against main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`. The main agent retains full-suite, exact-revision, CI, and publication responsibility.
- Ruff was unavailable. Syntax compilation and the scoped tests passed; no full-suite or lint-clean claim is made.

## Gate disposition

- **Claim/source schema increment:** PASS for the implemented and tested scope.
- **Unsupported-claim and open-contradiction fail-closed behavior:** PASS for the tested scope.
- **Calibrated confidence:** NOT IMPLEMENTED here; no numeric confidence was added.
- **Evidence-backed Brahma integration / first benchmark / contract freeze / full CI / Vishnu / Mahesh / Phase 1:** NOT PASSED by this role and remain open.


---

## Result 3 — Scientific Computing Computational Scientist

# Scientific computing implementation report — Cycle 6

**Terminal status:** COMPLETE for the bounded implementation role  
**Identity:** `team_id=scientific_computing`; `role=computational_scientist`; `task_id=phase1-initial/scientific_computing::computational_scientist`  
**Question:** Implement and validate reproducible execution tracking and deterministic benchmark contracts for the Phase 1 research workflow.  
**Date:** 2026-09-10 UTC  
**Supplied main context:** `9a6265a503dcaf2e56298927355859e9e8aa6b9c`

## Outcome

Implemented bounded hardening in the two assigned source/test files. New manifests use schema `1.1` with integer `manifest_revision=0`. Each successful `record_start` or `record_result` increments the revision once. A nonempty `record_results` batch remains atomic and increments the manifest revision once for the whole batch. The three mutation APIs accept `expected_revision`; a mismatch fails before lifecycle mutation with a manifest revision conflict.

Completed results now require `provenance.code_revision` to be exactly 40 lowercase hexadecimal characters. Explicit placeholder values are rejected for code revisions, source references, and execution references. This is syntactic fail-closed validation, not authentication of a revision, source, or executor.

Queued, running, completed, and failed transitions remain intact. All transformations still deep-copy before mutation and leave the caller's input unchanged.

## Exact owned changes

### `Project-Om/src/council/operations.py`

- Declared schema `1.1` and legacy schema `1.0` behavior.
- Added monotonic nonnegative integer `manifest_revision` to initial manifests.
- Added revision validation, optimistic `expected_revision` checks, and one-step commit helpers.
- Added legacy migration: a schema `1.0` manifest without a revision is interpreted as revision `0`; its first successful mutation returns schema `1.1`, revision `1`, without changing the input.
- Kept `expected_revision=None` as an explicit compatibility path for existing callers. Such calls increment revisions but do not request stale-snapshot enforcement.
- Refactored result application so a batch validates/applies against a private copy and commits exactly one revision only after every result succeeds.
- Required a 40-character lowercase hexadecimal code revision for completed results.
- Rejected explicit stand-ins including `unknown`, `placeholder`, `tbd`, `todo`, `n/a`, `none`, `null`, `unspecified`, and `pending` when used as provenance/reference values.
- Preserved failed-result behavior: an error remains mandatory, partial text output remains allowed, and sources may remain empty. A non-placeholder code revision is still required by the pre-existing provenance contract, but the strict 40-hex rule applies only to completed results.
- Expanded module documentation to state that the API records external events and does not prove execution, heartbeat, uptime, independent review, persistence, or distributed locking.

Final file: 350 lines; SHA-256 `3c8f30bd515415c63456eae166fe62f67aef37e5e0eb50b8ce87e9def1df03a8`.

### `Project-Om/tests/test_operations.py`

- Updated the successful fixture to use the supplied 40-lower-hex revision as a syntactic test value; the test does not authenticate that revision.
- Asserted schema `1.1`, initial revision `0`, start revision `1`, and result revision `2`.
- Added stale expected-revision conflict tests for start and result updates.
- Added legacy schema/caller migration coverage.
- Added invalid revision type/value coverage.
- Added rejection coverage for placeholder, short, long, uppercase, nonhex, and descriptive-but-non-SHA completed revisions; placeholder sources; and placeholder execution references.
- Added a two-result success case proving batch completion increments the revision once while preserving both state transitions.
- Preserved and reran the prior failed-batch input-immutability test.

Final file: 239 lines; SHA-256 `b526a3d6ce051746122fe0b1598815c8175019e22da6812b19a5c65c4a6a7d06`.

No other repository or GitHub files were modified by this role. This report is the only additional owned artifact.

## Validation actually executed

Command:

```text
PYTHONDONTWRITEBYTECODE=1 python -m unittest tests.test_operations -v
```

Result:

```text
Ran 15 tests in 0.285s
OK
```

All 15 targeted tests passed. Per role scope, no full suite, CI workflow, external executor, benchmark solver, or GitHub action was run. The supplied workspace contains no `.git` metadata, so the supplied main SHA was not locally authenticated and no Git diff/stat could be generated. The change list and final file hashes above are the bounded diff evidence available in this export.

## Acceptance and gate assessment

| Item | Result | Basis |
|---|---|---|
| Identity mapping and queued/running/completed/failed lifecycle | PASS | Existing and updated targeted tests pass. |
| Input immutability | PASS | Start, result, and failed batch tests confirm source manifests remain unchanged. |
| Manifest revision increment | PASS | Start/result and two-result batch tests assert `0 -> 1 -> 2` and one batch commit. |
| Stale expected-revision rejection | PASS, bounded | Stale expectations fail against a newer supplied manifest before lifecycle mutation. |
| Placeholder provenance rejection | PASS, syntactic | Targeted tests reject placeholder revision/source/execution-reference values. |
| Completed 40-lower-hex revision contract | PASS, syntactic | Invalid length, case, alphabet, placeholder, and descriptive revisions fail. |
| Atomic batch behavior | PASS | Invalid batch leaves input unchanged; valid two-result batch commits both states and one revision. |
| Schema/caller compatibility | PASS, explicit | Legacy unversioned `1.0` manifests migrate on mutation; omitted expected revisions remain supported. |
| Actual executor/source/revision authentication | NOT VERIFIED | This module validates records only; no executor or external evidence was invoked. |
| First stored benchmark reproducibility gate | NOT SATISFIED BY THIS CHANGE ALONE | No benchmark adapter, source-byte binding, locked environment, or golden-output integration was in scope. |

## Limitations and required follow-on gates

1. Optimistic revision checking is not persistence or a distributed lock. If two writers independently apply the same revision-`N` snapshot, both pure function calls can produce candidate revision `N+1` manifests. The caller must perform an atomic compare-and-swap against its authoritative store to accept only one. This module cannot detect a competing write it was not given.
2. `expected_revision` is optional for backward compatibility. Callers requiring stale-write protection must supply it and must couple it to an atomic persistence check. Omission provides lifecycle validation and revision incrementing, not concurrency protection.
3. There is no retry lineage, lease, heartbeat, timeout policy, abandoned-run detection, or stale-running recovery. The existing rule remains: terminal records cannot be overwritten and retry requires a new cycle/task. A future schema must add explicit `attempt_id`/parent lineage and a governed stale-recovery transition before claiming retry support.
4. A 40-lower-hex value is only shaped like a Git object ID. The implementation does not prove repository membership, reachability, signature, checkout identity, or clean-tree state.
5. A non-placeholder source string is not proof that bytes were retrieved or preserved. Content digests, stable claim/source IDs, archival records, and source-to-output bindings remain open.
6. An execution reference and output digest are bookkeeping evidence, not proof that an external model, solver, independent reviewer, Vishnu, or Mahesh actually ran.
7. Full-suite/CI verification and publication are reserved to the main agent. Phase 1 freeze remains gated on those checks plus the stored benchmark and the broader open metrology contradictions.

## Scientific claim grading

- **Demonstrated in the targeted local test:** pure-function lifecycle preservation, deterministic revision increments, expected-revision conflict detection against a supplied newer snapshot, atomic batch semantics, schema migration, and syntactic provenance rejection.
- **Engineering-feasible but not implemented here:** authoritative-store CAS, authenticated Git/source binding, explicit retry lineage, stale-run leases/recovery, and end-to-end stored benchmark replay.
- **Not claimed:** distributed concurrency safety, continuous runtime, executor authenticity, independent scientific review, benchmark reproduction, or Phase 1 completion.


