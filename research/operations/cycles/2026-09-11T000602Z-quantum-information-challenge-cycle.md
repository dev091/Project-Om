# Project Om Cycle 15 — Quantum Information classical-baseline challenge

- Cycle ID: `2026-09-11T000602Z-quantum-information-challenge-cycle`
- Lifecycle start commit: [838e32bdbff82a3d7372a174cfe7d38d8e684b18](https://github.com/dev091/Project-Om/commit/838e32bdbff82a3d7372a174cfe7d38d8e684b18)
- Start-state blob: `4f618fa4b5992f1d20e2b9176331b28f99108f79`
- Exact code revision: [7ff36f13825f40adbd424b4e1eaa691b32e1b982](https://github.com/dev091/Project-Om/commit/7ff36f13825f40adbd424b4e1eaa691b32e1b982)
- Draft PR: [#1](https://github.com/dev091/Project-Om/pull/1)
- CI: [run 34507636029](https://github.com/dev091/Project-Om/actions/runs/34507636029), success on exact head
- QI PI context: [Cycle 1](https://github.com/dev091/Project-Om/blob/c06e701219a40959e32169b3708afbdd73ea736b/research/operations/cycles/2026-09-10T095711Z-principal-investigator-cycle.md)
- Interruption/recovery context: [Cycle 14](https://github.com/dev091/Project-Om/blob/4f4b2b062332a6b2191d41b6c3d21b21169e85f4/research/operations/cycles/2026-09-10T225820Z-interrupted-qinfo-recovery-cycle.md)
- External-source access date: `2026-09-11 UTC`
- Boundary: read-only literature, analytical computation and adversarial software testing. No physical experiment, QPU/device action, paid API, matter creation or external contact.

## Reconciliation and selection

| Input | Blob SHA |
|---|---|
| `research/SIX-MONTH-EXECUTION-PLAN.md` | `7e167ace4db01204fe509c30a4baa36e38fe3f67` |
| `validation/phase1-status.md` | `fbfc86a584516c73e4651127fc6fae650c4a107e` |
| `agents/council.yaml` | `d3876af122f5aebcc57fa1b7bf1500c58f3a27a8` |
| `skills/research-council/SKILL.md` | `a21d362b720a01311fe179d68e4fab57f81f2873` |
| `research/operations/README.md` | `f8ba29947361f087cc5e63eb625c1c6b97ceaa3a` |
| operations `team-backlog.json` | `c5355c058b50aeb3696fd3ad6d59214516341025` |
| prior `execution-state.json` | `ef5b27a58ebd63bd1ac6804260aaf65a4962ac27` |
| Cycle-14 artifact | `601ca7ca44b1f7b21db60efa95a2c74c630e2a3d` |

PNA synthesizer was the oldest queued row but was not selected because its required PNA reproducibility review failed in Cycle 14. The next three oldest dependency-ready roles were selected without overlap.

## Actual lifecycle and returned outputs

| Task | Runtime reference | Started | Finished | Output SHA-256 |
|---|---|---|---|---|
| `quantum_information::experimentalist` | `/root/qinfo_experimental_c15` | `2026-09-11T00:06:02.588Z` | `2026-09-11T00:10:05.399Z` | `f99aedece4918680e084fe3420ad335efe82e54bc37ef445c0f7bdd0dda727c6` |
| `quantum_information::literature_reviewer` | `/root/qinfo_literature_c15` | `2026-09-11T00:06:02.588Z` | `2026-09-11T00:09:22.685Z` | `2e11b1924c0fb7a3536f150738f9162576a31f34d5a1a443d5ae212f3c15411a` |
| `quantum_information::skeptic_red_team` | `/root/qinfo_skeptic_c15` | `2026-09-11T00:06:02.588Z` | `2026-09-11T00:11:05.193Z` | `0726ea93aaee70e0a2c61f05285db336ed53246f300decc74b3f1402caf9386f` |

Only these actual task-scoped runs with returned reports are counted.

## Verification summary

- Experimental exact-head authentication: **5/5**; affected water tests **13/13 PASS**; 25 repeated outputs **25/25 exact**; six invalid quantum/isotope/device/feedstock controls **6/6 rejected**.
- Literature reproduction: water tests **13/13 PASS**; runtime output exactly equals stored golden SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`; manifest payload binding `6ff6a7af3ad3e07c394ba25b7cfb6d2fd63ba2db4ac13a545b3d3dfcddc65d65`.
- Skeptic exact-head authentication: **9/9**; harness **14/14 expected outcomes** with **9 generic acceptances / 5 rejections**; positive controls **5/5 PASS**; targeted tests **36/36 PASS**; full suite **82/82 PASS**.
- Passing tests demonstrate current software behavior, not physical creation or quantum advantage.

## Council synthesis

- `CLM:QI:C15:CLASSICAL_SUFFICIENT:v1` — The accepted water output is a constant-size classical reference ledger using closed JSON validation, rational/Decimal arithmetic and pinned source values. No quantum circuit, QPU, quantum SDK, Hamiltonian or eigensolver is invoked. Quantum computation is **not required** for this benchmark boundary.
- `CLM:QI:C15:DIFFERENT_PROBLEM:v1` — QPE/VQE address electronic-Hamiltonian eigenvalue/expectation questions with declared geometry, basis/active space, mapping, state preparation and error budget. That is not the stored 298.15 K, 1 bar liquid-water formation-enthalpy ledger and does not establish device energy, yield, creation or advantage.
- `CLM:QI:C15:ISOTOPE:v1` — Isotope/nuclide/isotopologue identity remains **`UNRESOLVED`**. Conventional formula masses and quantum-algorithm literature do not identify a sample.
- `CTR:QI:C15:GENERIC_PROMOTION:v1` — Generic Brahma accepts unsupported caller-provided quantum-required/used/advantage metadata and direct `DEMONSTRATED` node/pathway/blueprint construction. The strict ClaimLedger and closed water contract reject the tested promotion/tampering cases, so enforcement is inconsistent.
- `CTR:QI:C15:PROVENANCE:v1` — An unauthenticated revision can still receive a deterministic provenance fingerprint; a digest is not authentication.
- `ASM:QI:C15:ADVANTAGE:v1` — A quantum-advantage claim requires the exact same task, accuracy metric, full classical/QPU resource boundaries and independent reproduction; none exists here.
- `FAL:QI:C15:CLASSICAL:v1` — The classical-sufficiency claim is falsified if a required accepted output is shown to depend on an authenticated quantum-derived quantity absent from the pinned manifest.
- `FAL:QI:C15:ADVANTAGE:v1` — The bounded no-advantage finding is falsified by an independently reproduced exact-task comparison with preregistered accuracy, runtime, energy and verification costs.

**Vishnu:** conditional pass for retaining the exact classical baseline and the decision “quantum not required”; **contract freeze remains REJECTED/BLOCKED** because generic promotion/provenance bypasses remain and QI reproducibility review is still queued.

**Mahesh:** read-only analysis/simulation allowed; physical/QPU operational release blocked.

Phase 1 remains **IN PROGRESS**. After completion recording, initial-role state becomes **42 completed, 59 queued, 3 failed**. Draft PR #1 and `main` are unchanged.

## Next bounded work

Run `quantum_information::reproducibility_reviewer` on this exact head, then allow QI synthesis only if that review returns. Separately, implement typed quantum-run metadata and evidence-derived promotion regressions in a tested draft branch; do not merge before exact-head challenge.

---

## Returned output — Experimentalist

# Quantum-information experimentalist: classical water baseline and quantum-need falsification protocol

## Task and execution identity

- `team_id`: `quantum_information`
- `role`: `experimentalist`
- `task_id`: `phase1-initial/quantum_information::experimentalist`
- Question: Determine whether the Phase 1 water benchmark needs quantum computation and document a defensible classical baseline.
- Ownership honored: read-only digital experiment/verification design. No repository, branch, operational-state, or pull-request write occurred. No physical experiment, device, person contact, or paid API was used.
- Snapshot tested: `/workspace/scratch/54c3adaf339c/Project-Om`
- Exact draft-PR head claimed and authenticated: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`; PR #1 remained open, draft, and unmerged when queried on 2026-09-11 UTC. Associated Research-99 Core CI run `34507636029` was `completed/success`.
- Runtime: Python 3.12.14, local CPU only.

## Decision

**CLM-QIX-001 (grade A within frozen scope): the Phase 1 water benchmark does not need quantum computation.** The implemented observable is a constant-size, source-transcription and analytical-accounting ledger. It performs exact stoichiometric checks and decimal arithmetic on pinned thermochemical values. It does not pose an electronic-structure eigenproblem or time evolution.

**CLM-QIX-002 (grade A, directly observed): no quantum runtime, circuit, Hamiltonian, state preparation, measurement, sampler, estimator, or quantum SDK was invoked in the tested implementation.** The manifest states `quantum_or_dynamic_solver: none`; the output repeats that boundary. An AST audit of all `src/**/*.py` found zero imports from Qiskit, Cirq, PennyLane, Braket, or PyQuil and zero calls named for those SDKs. `requirements.txt` contains no quantum package. This audit does not prove that no future or external quantum service exists; it proves the tested exact-head program did not import or invoke one.

**CLM-QIX-003 (grade A, reproduced): the exact classical baseline is deterministic and sufficient for its declared ledger outputs.** Thirteen affected tests passed, the CLI returned zero, its 7,424-byte stdout had SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`, and those bytes exactly equaled the checked golden file. Twenty-five in-process evaluations produced one canonical payload hash, `fda859b0e1e617d76f839e3df1f12aa5cd8f6877cc6229b8395a3b141a909d51`.

This is not evidence that quantum computing is never useful for water or chemistry. Molecular ground-state energy, correlated electronic structure, reaction barriers, excited states, or real-time dynamics are different observables and may justify a separate quantum-computing workstream.

## Exact-head byte authentication

Git blob IDs returned by GitHub at exact commit `7ff36f1...` matched the locally computed `git hash-object --no-filters` values for every byte-bearing artifact used:

| Artifact | Git blob SHA-1 | Local byte SHA-256 |
|---|---|---|
| `src/simulation/water_reference.py` | `792bbccf85519c75a85c8b999380395acc9ddaa6` | `2f9ec42482fc710d6af46b502d9e9c6f05a8e15bbc546f1e288cbd082189b5df` |
| `benchmarks/water_reference.json` | `7d58dd94c81368396115dd7de4c29222291778ca` | `a129fed47b37e03553ec113423fb279302d7e70c5d676d64d6ffa5594560256e` |
| `tests/test_water_reference.py` | `0d074260343de0a1f6e1afe35be60fc6809d08e5` | `facbc4934f99b4995a7ded390e45b017afecc664df173a0981dc1d1f6eeed70d` |
| checked golden JSON | `0beabb26ad63fc435d2d1ef1edea1a30e2ea2f6b` | `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6` |
| `requirements.txt` | `7656d7b21d8eec8fe452fede6681ae02b668815a` | `93cd29a782e65033dd39f94f0f530a13797ad1429952e331323cc91b8384e36e` |

Therefore, the executable, manifest, tests, golden payload, and dependency declaration in the local snapshot are authenticated to the exact PR head. This is not authentication of external webpages or their historical bytes.

## Classical baseline: observable, quantities, units, and tolerances

Boundary: one stipulated mole of liquid-water endpoint from **existing** `1 mol H2(g)` plus `0.5 mol O2(g)`, at 298.15 K and 1 bar. Isotopic composition and sample provenance remain `UNRESOLVED`. The ledger uses conventional formula molar masses; it does not model isotopologues.

| Observable | Reproduced result | Acceptance tolerance / rule |
|---|---:|---|
| hydrogen atom residual | 0 | exact integer/rational equality |
| oxygen atom residual | 0 | exact integer/rational equality |
| total input mass | 18.01528 g | derived from pinned displayed molar masses |
| modeled liquid-water endpoint | 1 mol; 18.0153 g | target exactly 1 mol |
| mass residual from displayed values | +0.00002 g | absolute value <= 0.0001 g per mol water |
| modeled system enthalpy change | -285.830 kJ | arithmetic error <= 0.000001 kJ per mol water |
| modeled heat into surroundings | +285.830 kJ | sign convention fixed: heat positive into reacting system |
| NIST evaluated-source uncertainty | +/-0.040 kJ/mol | preserved separately; not replaced by arithmetic tolerance |
| minimum electricity | `null` | unknown must not become zero |
| upstream/process energy | `null` | unknown must not become zero |
| isotope status | `UNRESOLVED` | any unsupported isotope assignment rejects |
| device present | `false` | any device/physical execution claim rejects |

The manifest SHA emitted by the evaluator was `6ff6a7af3ad3e07c394ba25b7cfb6d2fd63ba2db4ac13a545b3d3dfcddc65d65`.

## Commands and observed resource bounds

1. `python -m unittest -v tests.test_water_reference` -> **13/13 PASS**, 0.099 s reported.
2. `python -m src.simulation.water_reference` -> exit 0; stdout byte-for-byte matched the checked golden.
3. Independent positive control: 25 deep-copied evaluations -> **25/25 exact semantic matches**, one canonical hash; 0.009450 s total, 0.377982 ms mean per call in that run.
4. Six independent negative controls -> **6/6 rejected**.
5. Static runtime-path audit -> zero quantum-SDK imports/calls under `src`.

For the measured CLI child process: wall time 0.045814 s, user CPU 0.041061 s, system CPU 0.004520 s, and maximum-resident-set upper bound 11,520 KiB as reported by Python `resource.getrusage` in the measurement process. These are single-environment observations, not portable performance guarantees. A conservative reproducibility budget for this fixed benchmark is one CPU process, <1 s wall time and <64 MiB resident memory; exceeding either is a stop/review condition, not proof of a quantum need.

Execution note: the first timing attempt requested `/usr/bin/time`, which is absent in this environment; that attempt did not run the test/CLI commands and produced an empty redirected file. It is not counted. The commands were rerun successfully, and timing/resource capture was recovered with Python `time.perf_counter` plus `resource.getrusage`, as reported above.

## Positive and negative controls

**Positive control PC-QIX-001:** unmodified exact-head manifest. Require all five evaluator checks true, exact golden equality, the declared null energy fields, `UNRESOLVED` isotope status, and no quantum/device claim.

**Negative controls (all rejected):**

| ID | Mutation | Observed result |
|---|---|---|
| NC-QIX-001 | set isotope status to `2H_18O` without evidence | rejected: unsupported isotope status |
| NC-QIX-002 | claim a physical device is present | rejected: unsupported device boundary |
| NC-QIX-003 | replace `quantum_or_dynamic_solver: none` with `VQE` | rejected: unsupported solver claim |
| NC-QIX-004 | relabel model as an electronic-structure Hamiltonian | rejected: unsupported model kind |
| NC-QIX-005 | append a `quantum_circuit` object | rejected: closed manifest has an extra key |
| NC-QIX-006 | remove required hydrogen feedstock | rejected: insufficient existing feedstock |

These controls show the narrow water contract fails closed against unsupported quantum/isotope/device promotion. They do not validate a generic Brahma quantum contract, which remains a separate blocked integration task.

## Falsifiable classical-versus-quantum protocol

**H0-QIX-001:** the exact classical ledger is sufficient for the frozen Phase 1 observable.

**Alternative H1-QIX-001:** a specified quantum path materially improves the same frozen observable under an end-to-end, like-for-like accuracy and resource comparison.

A proposed quantum path may challenge H0 only after freezing all of the following: identical inputs and thermodynamic endpoint; target observable and units; geometry, charge, spin, isotope treatment, phase/environment, basis, active space, and Hamiltonian; circuit/algorithm version; error budget; state preparation; shots/repetitions/seeds; logical and physical qubits; depth and non-Clifford-gate counts; error-correction assumptions; wall-clock and wall-plug energy; and a strongest-practical classical comparator.

Protocol:

1. Run PC-QIX-001 on an authenticated exact-head checkout; require 25/25 exact repeats and 13/13 affected tests.
2. Run the six negative controls; require 6/6 rejection.
3. If and only if a quantum proposal defines the same observable, run at least 25 independent seeded trials. Report all trials and failures; do not discard runs.
4. The quantum path must reproduce H/O balance exactly, mass within 0.0001 g/mol water, and the declared thermochemical result within the combined **full** model/measurement uncertainty. Electronic-energy precision alone is not this thermochemical acceptance condition.
5. Compare end-to-end wall time, peak memory, quantum shots, logical/physical qubits, circuit depth, non-Clifford gates, state-preparation success, error-correction overhead, total failure probability, and wall-plug energy. Unknowns remain `null`, never zero.
6. Accept H1 only if an independent reviewer verifies that the quantum path solves the identical observable more accurately or with lower end-to-end resources than the best validated classical method. A successful circuit, favorable asymptotic scaling, or a molecular-energy calculation is insufficient.

**Stop conditions SC-QIX-001..008:** stop/reject if the observable differs; any Hamiltonian/circuit/resource field is missing; isotope status is silently resolved; source/model uncertainty is omitted; measured and modeled values are conflated; failed shots are excluded; only asymptotic complexity is presented; or a quantum molecular energy is promoted to evidence of reaction yield, process energy, device feasibility, or physical water creation.

Within the current contract, H1 is not runnable because no Hamiltonian, circuit, quantum output, or resource ledger exists. That absence supports “quantum not required”; it must not be encoded as zero quantum cost.

## Measured versus modeled boundary

- `DAT-QIX-001` (authoritative evaluated data): NIST lists liquid-water standard formation enthalpy `-285.830 +/- 0.040 kJ/mol`. This is an evaluated reference input, not a measurement taken in this cycle.
- `DAT-QIX-002` (historical measured support): the repository cites primary constant-pressure calorimetry only for sign, liquid phase, and the approximately 285.9 kJ/mol scale. It does not independently reproduce the exact modern evaluated number.
- `MOD-QIX-001` (modeled/calculated here): stoichiometric balances, masses from displayed molar masses, enthalpy multiplication, hashes, and runtime/resource observations.
- `MOD-QIX-002`: no electronic-structure, reaction-kinetics, molecular-dynamics, quantum, or physical-production simulation ran.
- `UNK-QIX-001`: isotopic composition/sample provenance remain unresolved.
- `UNK-QIX-002`: kinetics, conversion, yield, purity, device efficiency, minimum electricity, and upstream/process energy remain unknown.

## Claims, assumptions, contradictions, dissent, and falsification

- `ASM-QIX-001`: benchmark scope remains the frozen one-mole standard-state analytical ledger.
- `ASM-QIX-002`: existing H2/O2 feedstock is inside the ledger boundary; its production, purification, transport, and equipment are outside and unestimated.
- `ASM-QIX-003`: NIST evaluated values are accepted only as pinned inputs; the code is not independently predicting those values.
- `ASM-QIX-004`: the current exact classical implementation is the appropriate comparator for this constant-size transcription/arithmetic task.
- `CON-QIX-001`: a published quantum phase-estimation simulation of H2O molecular ground-state energy does not contradict CLM-QIX-001 because it computes a different observable and was itself run on a classical quantum-computer simulator.
- `CON-QIX-002`: VQE experimentally demonstrates a hybrid eigenvalue-solver pattern for a small molecular system; it does not establish an advantage for this water thermochemical ledger.
- `DIS-QIX-001`: a quantum-algorithm team may use H2O as a separate integration/regression case. This is reasonable only if labeled as an electronic-structure benchmark and kept separate from Phase 1 ledger acceptance.
- `FAL-QIX-001`: falsify CLM-QIX-003 if authenticated reruns fail any exact test/golden invariant or negative control.
- `FAL-QIX-002`: revisit CLM-QIX-001 if the target is changed to a rigorously specified classically hard electronic-structure/dynamics observable and an independently reproducible quantum path beats the strongest like-for-like classical comparator under a complete error/resource ledger.
- `FAL-QIX-003`: reject this role result if later authentication shows the tested local bytes did not equal commit `7ff36f1...`; all five inspected artifacts matched in this cycle.

## Current source ledger (accessed 2026-09-11 UTC)

Evidence grades: **A-R** authoritative evaluated reference; **A-P** peer-reviewed primary research; **B-P** author primary manuscript/preprint; **R** authenticated repository artifact.

| ID | Grade | URL | Direct support and limit |
|---|---|---|---|
| SRC-QIX-001 | R | `https://github.com/dev091/Project-Om/blob/7ff36f13825f40adbd424b4e1eaa691b32e1b982/benchmarks/water_reference.json` | Exact water input/model/boundary contract. Supports only repository state, not physical truth. |
| SRC-QIX-002 | R | `https://github.com/dev091/Project-Om/blob/7ff36f13825f40adbd424b4e1eaa691b32e1b982/src/simulation/water_reference.py` | Exact classical evaluator inspected/run. Supports implementation behavior, not general quantum-complexity claims. |
| SRC-QIX-003 | A-R | `https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2` | NIST SRD 69 lists H2O formula/molecular weight and `Delta_f H liquid = -285.830 +/- 0.040 kJ/mol`. Evaluated compilation, not a new independent experiment. |
| SRC-QIX-004 | A-P | `https://arxiv.org/abs/quant-ph/0604193` and DOI `10.1126/science.1113479` | Aspuru-Guzik et al. report recursive phase-estimation simulations for H2O/LiH molecular ground-state energies on a quantum-computer simulator. Does not support liquid-water formation enthalpy, hardware advantage, or process feasibility. |
| SRC-QIX-005 | A-P | `https://arxiv.org/abs/1304.3061` and DOI `10.1038/ncomms5213` | Peruzzo et al. report a hybrid variational eigenvalue solver and small photonic molecular-energy demonstration. Does not establish need or advantage for the present ledger. |
| SRC-QIX-006 | A-P | `https://journals.aps.org/prxquantum/abstract/10.1103/PRXQuantum.2.030305` | Lee et al. define fault-tolerant chemistry circuits/resources and a same-model resource-estimation pattern. Supports requiring Hamiltonian/factorization/precision/error-correction resources; its FeMoCo figures do not transfer to water. |
| SRC-QIX-007 | B-P | `https://arxiv.org/abs/2404.16351` | Otten et al. explicitly estimate Trotter-QPE logical resources, with small-molecule totals spanning `10^7` to `10^15` T gates in their studied cases. Supports overhead/resource-ledger requirements, not a Project Om water estimate. |
| SRC-QIX-008 | R | `https://github.com/dev091/Project-Om/blob/c06e701219a40959e32169b3708afbdd73ea736b/research/operations/cycles/2026-09-10T095711Z-principal-investigator-cycle.md` | Prior QI PI decision/context; not independent evidence for this role's rerun. |
| SRC-QIX-009 | R | `https://github.com/dev091/Project-Om/blob/4f4b2b062332a6b2191d41b6c3d21b21169e85f4/research/operations/cycles/2026-09-10T225820Z-interrupted-qinfo-recovery-cycle.md` | Preserves Cycle 14 interruption and lead recovery; interrupted specialist work is not counted as peer review. |

No claim here relies on theoretical possibility as proof of practical quantum advantage or creation.

## Vishnu and Mahesh verdicts

- **Vishnu:** **conditional PASS only for this exact classical baseline execution**: authenticated bytes, 13/13 affected tests, exact golden reproduction, 25/25 positive repeats, and 6/6 negative controls. **Formal scientific contract freeze remains BLOCKED** pending terminal, independent skeptic and reproducibility results on the same exact head and closure of generic Brahma/provenance fail-open gaps documented by prior cycles.
- **Mahesh:** **PASS for read-only local analytical execution; BLOCKED for physical release.** No physical experiment, equipment, hazardous material handling, fabrication, or autonomous execution was attempted. All unknown physical and energy quantities stay null.

## Next bounded action

Run the queued `quantum_information::literature_reviewer` and `quantum_information::skeptic_red_team` roles against this exact head, then an independent reproducibility reviewer. Keep `quantum_or_dynamic_solver: none` and `isotope_status: UNRESOLVED` for the Phase 1 water contract unless a separate, typed, source-backed quantum observable passes the full protocol above.


---

## Returned output — Literature reviewer

# Quantum Information literature review: Phase 1 water baseline

**Council task:** `phase1-initial/quantum_information::literature_reviewer`  
**Team / role:** `quantum_information` / `literature_reviewer`  
**Question:** Determine whether the Phase 1 water benchmark needs quantum computation and document a defensible classical baseline.  
**Review date:** 2026-09-11 UTC  
**Code context supplied by orchestrator:** draft PR head `7ff36f13825f40adbd424b4e1eaa691b32e1b982`; operations state commit `8b120509be599153f9a1fb03cd4d6feb2cb04386`. The provided source snapshot contains no `.git` metadata, so this role did not independently prove the commit-to-bytes association. It did hash and run the inspected files.  
**Scope:** read-only literature and computational review. No repository/state/PR edit, paid API, external contact, physical experiment, quantum hardware, or quantum simulator execution.

## Decision

The current Phase 1 water benchmark **does not need quantum computation**. It validates a closed JSON manifest, performs exact stoichiometric atom/inventory accounting with rational coefficients, and uses Python `Decimal` arithmetic to transcribe a source-pinned standard formation enthalpy. Its accepted output is a standard-state analytical ledger, not a molecular electronic-structure prediction.

QPE and VQE become relevant only for a materially different future question: estimating an eigenvalue of a specified electronic Hamiltonian for a fixed geometry, charge, spin, basis/active space, Hamiltonian mapping, state-preparation method, and error budget. Such an electronic energy in hartree is neither the tabulated 298.15 K, 1 bar liquid-water formation enthalpy in kJ/mol nor evidence of reaction yield, device energy, physical water creation, or quantum advantage.

**Baseline disposition:** retain `standard-state-water-analytical-ledger` v1.1.0 as the Phase 1 classical baseline; retain `quantum_or_dynamic_solver: none`; retain isotope status `UNRESOLVED`; keep all quantum outputs absent/not-run rather than filling placeholders.

## Sources actually inspected

All URLs were accessed on **2026-09-11 UTC**. Grades describe directness for this decision, not journal prestige.

| ID | Canonical source / version | Publication or version date | Direct support and evidence boundary | Grade |
|---|---|---|---|---|
| `QI-LIT-SRC-001` | [NIST Chemistry WebBook SRD 69: Water, condensed thermochemistry](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2) | database record accessed 2026-09-11; underlying CODATA review 1984; JANAF table 1998 | Formula H2O, molecular weight 18.0153, and evaluated `Delta_f H°(liquid) = -285.830 +/- 0.040 kJ/mol`; identifies isotopologues separately. It is evaluated reference data, not this cycle's measurement or an ab-initio result. | A |
| `QI-LIT-SRC-002` | F. D. Rossini, [The Heat of Formation of Water](https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf), Bureau of Standards Journal of Research 6, RP259 | 1931 | Two sets of nine constant-pressure experiments (18 total) reported 285,890 absolute J/mol for liquid water at 25 C and 1 atm after the stated conversion, supporting sign, phase, and approximately 285.9 kJ/mol scale. It does not establish the exact modern evaluated value or any quantum claim. | A- |
| `QI-LIT-SRC-003` | Aspuru-Guzik et al., [Simulated Quantum Computation of Molecular Energies](https://arxiv.org/abs/quant-ph/0604193), Science 309, 1704; DOI [10.1126/science.1113479](https://doi.org/10.1126/science.1113479); arXiv v1 | Science 2005; arXiv v1 2006-04-26 | A **classical simulation of a quantum algorithm** used recursive phase estimation for H2O in STO-3G: 196 singlet configurations, 8 system qubits in compact mapping, 20 iterations, electronic energy `-84.203663 a.u.` versus diagonalization `-84.203665 a.u.`. The paper itself says these simulations were not a competitive alternative to conventional FCI. This is molecular electronic energy, not standard formation enthalpy. | B+ |
| `QI-LIT-SRC-004` | Peruzzo et al., [A variational eigenvalue solver on a photonic quantum processor](https://arxiv.org/abs/1304.3061), Nature Communications 5, 4213; DOI [10.1038/ncomms5213](https://doi.org/10.1038/ncomms5213); arXiv v1 | arXiv v1 2013-04-10; journal 2014 | Establishes hybrid VQE for an electronic Hamiltonian and a two-qubit HeH+ demonstration. Its own analysis gives expectation-estimation repetitions `O(|h_max|^2 M / p^2)` and documents statistical/systematic hardware error. It is not an H2O thermochemical ledger or a proof of scalable advantage. | B+ |
| `QI-LIT-SRC-005` | Nelson & Baczewski, [An assessment of quantum phase estimation protocols for early fault-tolerant quantum computers](https://arxiv.org/abs/2403.00077), DOI [10.48550/arXiv.2403.00077](https://doi.org/10.48550/arXiv.2403.00077), v1 | 2024-02-29 | Modeled surface-code resources for minimal-basis H2 ground-state energy below `10^-3` atomic units. Table I ranges from 4,598 to 131,220 physical qubits and `2.8e9` to `1.4e12` code cycles across stated protocols/overlaps; even an approximately 300-fold computational-volume reduction remains beyond then-existing early fault-tolerance demonstrations. These are architecture/noise-model estimates, not measured H2O resources. | B |
| `QI-LIT-SRC-006` | Kanasugi et al., [Enabling Chemically Accurate Quantum Phase Estimation in the Early Fault-Tolerant Regime](https://arxiv.org/abs/2603.22778), DOI [10.48550/arXiv.2603.22778](https://doi.org/10.48550/arXiv.2603.22778), v2 | v1 2026-03-24; v2 2026-03-30 | Current preprint models about 20--50 spatial-orbital active spaces using about `10^5` physical qubits and days-to-weeks runtimes under its STAR architecture assumptions. It concerns larger active-space electronic energies, not this three-species lookup ledger. Preprint and modeled estimate only. | C+ |
| `QI-LIT-SRC-007` | Local `src/simulation/water_reference.py`, `benchmarks/water_reference.json`, and checked golden output | inspected 2026-09-11; supplied PR-head context above | Direct implementation evidence: no quantum dependency; 50-digit Decimal context; exact stoichiometric fractions; fixed NIST values; explicit null upstream/electricity; `quantum_or_dynamic_solver = none`. Snapshot-to-commit association remains externally supplied. | A for inspected behavior; B for provenance |

## Stable claims and linkage

- `QI-LIT-CLM-001` — The present benchmark is completely specified and executable as a classical constant-size reference ledger; quantum computation is not required for any accepted field. **Support:** `SRC-001`, `SRC-007`. **Grade:** A for implementation behavior; this is an inference from the declared scope, not a universal claim about chemistry.
- `QI-LIT-CLM-002` — QPE is relevant to molecular electronic Hamiltonian eigenvalue estimation, provided a suitable input state, Hamiltonian simulation, mapping, basis/active space, and error budget are supplied. **Support:** `SRC-003`, `SRC-005`. **Grade:** B+.
- `QI-LIT-CLM-003` — The often-cited water QPE result was a quantum-computer **simulation** on a minimal STO-3G model and returned electronic energy in atomic units; it did not reproduce NIST liquid formation enthalpy or perform water creation. **Support:** `SRC-003`. **Grade:** A- for the paper's reported calculation, no hardware/practical inference.
- `QI-LIT-CLM-004` — VQE trades QPE's long coherent evolution for state preparation, repeated Pauli expectation measurements, and classical optimization; finite sampling and systematic hardware errors remain part of the result. **Support:** `SRC-004`. **Grade:** B+.
- `QI-LIT-CLM-005` — No inspected source demonstrates quantum advantage for this benchmark's JSON validation, three-species atom balance, or Decimal multiplication. **Support:** `SRC-003`--`SRC-007`. **Grade:** B as a bounded literature finding, falsifiable by a directly comparable resource study.
- `QI-LIT-CLM-006` — Current fault-tolerant resource figures are conditional model estimates and vary with molecule, basis/active space, target error, overlap, error rate, code, and architecture; they cannot be copied into this benchmark as measured device costs. **Support:** `SRC-005`, `SRC-006`. **Grade:** B.
- `QI-LIT-CLM-007` — The classical run's `-285.830 kJ` is one modeled mole times an evaluated `kJ/mol` reference value. It is not the energy returned by a QPE/VQE electronic Hamiltonian and is not electrical work, total process energy, or a measured output. **Support:** `SRC-001`, `SRC-002`, `SRC-003`, `SRC-007`. **Grade:** A-.

## Quantity and boundary comparison

| Layer | Current classical baseline | Possible future quantum adapter |
|---|---|---|
| Question | Does a pinned one-mole standard-state ledger conserve H/O atoms and transcribe reference thermochemistry? | What eigenvalue does a declared molecular electronic Hamiltonian have? |
| Inputs | H2/O2 mol inventory, formulae, phases, 298.15 K, 1 bar, NIST values | geometry, nuclear charges/isotopes if relevant, electron count, charge, spin, orbital basis/active space, Hamiltonian mapping, ansatz/initial state, error budget |
| Method | JSON validation, `Fraction`, 50-digit `Decimal` | QPE or VQE plus classical preprocessing/postprocessing; hardware or explicitly labeled simulator |
| Output units | mol, g, kJ, kJ/mol | hartree/atomic units normally; conversion alone does not make a formation enthalpy |
| Thermal/chemical scope | evaluated standard formation enthalpy for H2(g), O2(g) reference states to H2O(l) | typically clamped-nuclei electronic energy at a geometry; thermal, zero-point, phase, solvation, standard-state and reactant-reference corrections require additional models |
| Status | actually executed deterministic model | not executed; no qubits/gates/shots/device energy may be inferred |

## Assumptions, contradictions, unknowns, and dissent

**Assumptions**

- `QI-LIT-ASM-001`: The Phase 1 acceptance target remains the repository's one-mole reference-data ledger, not first-principles prediction.
- `QI-LIT-ASM-002`: Existing H2 and O2 feedstock is inside the ledger boundary; upstream production, kinetics, yield, purity, device efficiency, and heat recovery are outside and remain unknown/null.
- `QI-LIT-ASM-003`: NIST conventional formula molar masses do not resolve sample isotopic composition; `isotope_status = UNRESOLVED` is mandatory.
- `QI-LIT-ASM-004`: Quantum resource estimates are comparable only when molecule, Hamiltonian, target precision, success probability/overlap, logical error model, and architecture are held explicit.

**Contradictions to reject**

- `QI-LIT-CTR-001`: Equating the H2O electronic energy `-84.203663 a.u.` from `SRC-003` with `-285.830 kJ/mol` formation enthalpy. They are different observables and reference conventions.
- `QI-LIT-CTR-002`: Labeling the local `Decimal` output a quantum simulation or ab-initio prediction. No quantum/dynamic solver ran.
- `QI-LIT-CTR-003`: Labeling a classically simulated quantum circuit, a small HeH+ hardware demonstration, or modeled resource estimate as practical H2O quantum advantage.
- `QI-LIT-CTR-004`: Inferring physical water creation, rate, yield, safety, minimum electricity, or total energy from either a reference enthalpy ledger or an electronic eigenvalue.
- `QI-LIT-CTR-005`: Filling isotope, physical-qubit, gate, shot, runtime, or device-energy fields by analogy when no matching run exists.

**Unknowns**

- `QI-LIT-UNK-001`: Isotopic composition and sample provenance; remains `UNRESOLVED`.
- `QI-LIT-UNK-002`: Immutable retrieved-source bytes/content hashes and independently authenticated snapshot-to-commit binding.
- `QI-LIT-UNK-003`: Any future H2O quantum adapter's geometry, basis/active space, charge/spin, Hamiltonian mapping, target error, state overlap, mitigation/QEC, shots, hardware, runtime, and energy use.
- `QI-LIT-UNK-004`: Kinetics, conversion, purity, practical device design, upstream energy, and minimum electricity.

**Dissent / alternative hypothesis**

- `QI-LIT-DIS-001`: A quantum electronic-structure calculation could eventually provide an independent first-principles sub-benchmark and test a quantum-adapter contract. That may be scientifically useful, but it does not improve the current ledger's acceptance test unless the target observable and all corrections are re-specified.
- `QI-LIT-ALT-001`: Alternative hypothesis: “quantum calculation is required because water is quantum mechanical.” **Test:** compare the accepted outputs with and without any quantum adapter. If all required outputs are exactly reproduced by pinned reference data plus constant-size arithmetic, quantum execution is not necessary for this benchmark. A future quantum adapter should be a separate benchmark, not silently substituted.

## Reproducibility record

Commands actually run from `/workspace/scratch/54c3adaf339c/Project-Om`:

```text
python -m src.simulation.water_reference > /tmp/qinfo_water_output.json
sha256sum /tmp/qinfo_water_output.json
python -m unittest tests.test_water_reference -v
```

Observed results:

- `tests.test_water_reference`: **13/13 PASS** in 0.160 s.
- Runtime JSON SHA-256: `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`, exactly equal to the checked golden file SHA-256.
- Manifest canonical-payload SHA-256 reported by evaluator: `6ff6a7af3ad3e07c394ba25b7cfb6d2fd63ba2db4ac13a545b3d3dfcddc65d65`.
- Inspected file SHA-256: implementation `2f9ec42482fc710d6af46b502d9e9c6f05a8e15bbc546f1e288cbd082189b5df`; manifest file `a129fed47b37e03553ec113423fb279302d7e70c5d676d64d6ffa5594560256e`.
- Key modeled outputs: `water_mol=1`, `water_mass_g=18.0153`, `total_input_mass_g=18.01528`, rounded residual `0.00002 g`, `system_enthalpy_change_kJ=-285.830`; `minimum_electricity_kJ=null`, `upstream_energy_kJ=null`.
- All five evaluator checks passed: hydrogen atom balance, oxygen atom balance, rounded mass balance, liquid reference enthalpy arithmetic, and claim-source links.

This reproduces only the classical ledger. The quantum papers' numerical results and resource estimates were inspected, not rerun. Independent skeptic/reproducibility review remains a separate Council role.

## Falsification conditions and gates

- `QI-LIT-FAL-001`: Falsify `CLM-001` if a required accepted benchmark field depends on a quantum-derived quantity not available in the pinned manifest/reference data.
- `QI-LIT-FAL-002`: Falsify `CLM-005` if a directly comparable, independently reproducible resource study demonstrates advantage for this exact JSON/stoichiometric/Decimal workload including all preprocessing, verification, and energy costs.
- `QI-LIT-FAL-003`: Reject the baseline if its source values, phases, units, sign convention, manifest hash, atom balance, or golden output fail independent reproduction.
- `QI-LIT-FAL-004`: Reject any future quantum result that omits geometry/basis/Hamiltonian/error/run provenance, confuses simulation with hardware, or promotes an electronic energy to formation enthalpy without validated thermochemical corrections.

**Vishnu gate:** **CONDITIONAL PASS only for retaining the existing classical baseline and the explicit decision “quantum not required.”** Quantum necessity/advantage is **NOT ESTABLISHED**. Phase 1 contract freeze remains blocked by previously recorded generic evidence/provenance fail-open findings and by the required independent skeptic/reproducibility review.

**Mahesh gate:** **BLOCKED for all physical progression.** This role authorizes computational literature review only. No material creation, laboratory operation, hardware deployment, or device-energy claim follows.

## Recommended next action

Keep the water ledger classical and fail closed. If quantum-adapter work is scheduled later, define a separate electronic-energy benchmark with typed geometry, basis/active-space, charge/spin, Hamiltonian, algorithm, device/simulator identity, shots/gates, error budget, classical comparator, and immutable provenance. Require exact-head skeptic and reproducibility review before accepting any scientific or resource claim.


---

## Returned output — Skeptic/red team

# Cycle 15 — Quantum Information skeptic/red-team review

## Role and scope

- `task_id`: `phase1-initial/quantum_information::skeptic_red_team`
- `team_id`: `quantum_information`
- `role`: `skeptic_red_team`
- Question: Determine whether the Phase 1 water benchmark needs quantum computation and document a defensible classical baseline.
- Ownership: independent, read-only adversarial review. No repository, operations-state, pull-request, credential, external-service, or physical-system mutation was performed.
- Execution boundary: local analytical/software tests only. No QPU, quantum simulator, laboratory apparatus, physical matter creation, or paid API was used.
- Access date for all web sources: `2026-09-11` UTC.

## Exact-head authentication

GitHub PR #1 reported open/draft/unmerged head `7ff36f13825f40adbd424b4e1eaa691b32e1b982` and base `main` at `9a6265a503dcaf2e56298927355859e9e8aa6b9c`. The following Git blob IDs were fetched at that exact commit through the authenticated repository connector and independently reproduced from the local files with `git hash-object`:

| File | Remote blob | Local blob | Match |
|---|---|---|---|
| `src/simulation/water_reference.py` | `792bbccf85519c75a85c8b999380395acc9ddaa6` | same | PASS |
| `benchmarks/water_reference.json` | `7d58dd94c81368396115dd7de4c29222291778ca` | same | PASS |
| `src/brahma/core.py` | `23bef99535e01d13688891a01fd5e08d1f65a09b` | same | PASS |
| `src/brahma/schemas.py` | `2da96fba04cb2b1ac1ed5097a1d4dd80e89cdefc` | same | PASS |
| `src/brahma/decomposition.py` | `8ac43724ac10d9be68ba270e467b1495fe9ad669` | same | PASS |
| `src/brahma/provenance.py` | `fd168ebda2638fe7fb4e26b0a3cf3eda76163f44` | same | PASS |
| `src/council/evidence.py` | `ea414122ec1264605c4ed7a4b4e552e0a2f6544c` | same | PASS |
| `src/vishnu/core.py` | `18f43d9838a0a8ae13485de4e0d700a62706c92d` | same | PASS |
| `src/mahesh/core.py` | `abd541ebdd4964977fe8de0205392e26a1fa24de` | same | PASS |

Authentication command:

```text
for f in src/simulation/water_reference.py benchmarks/water_reference.json src/brahma/core.py src/brahma/schemas.py src/brahma/decomposition.py src/brahma/provenance.py src/council/evidence.py src/vishnu/core.py src/mahesh/core.py; do printf '%s ' "$f"; git hash-object "$f"; done
```

## Decision

**The Phase 1 water benchmark does not need quantum computation.** Its declared scope is a closed, deterministic classical transcription-and-accounting ledger: one-mole stoichiometry, conventional formula molar masses, atom/mass residual checks, and multiplication of a pinned evaluated formation-enthalpy value. The exact implementation sets `quantum_or_dynamic_solver: none`; no quantum state, Hamiltonian, basis, ansatz, circuit, shots, device, error mitigation, or quantum output enters the calculation.

The claim that quantum computation is required, used, or advantageous is therefore unsupported for this benchmark. Quantum electronic-structure research could become relevant to a materially different future question—such as predicting electronic energies beyond an agreed classical accuracy/cost frontier—but it is neither necessary nor demonstrated advantageous for this lookup-and-arithmetic contract.

## Reproduced classical baseline

The exact manifest produced `analytical_accounting_passed`, manifest binding `6ff6a7af3ad3e07c394ba25b7cfb6d2fd63ba2db4ac13a545b3d3dfcddc65d65`, and all five internal checks true.

| Quantity | Reproduced value | Unit/boundary |
|---|---:|---|
| Target water | `1` | mol |
| H2 input | `1` | mol, existing feedstock |
| O2 input | `0.5` | mol, existing feedstock |
| Water mass | `18.0153` | g, conventional formula molar mass |
| Total input mass | `18.01528` | g |
| Rounded mass residual | `0.00002` | g; tolerance `0.0001 g/mol water` |
| System enthalpy change | `-285.830` | kJ at 298.15 K, 1 bar, liquid endpoint |
| Heat into surroundings | `285.830` | kJ under stated sign convention |
| Minimum electricity | `null` | not estimated |
| Upstream energy | `null` | not estimated |
| Isotope status | `UNRESOLVED` | conventional formula masses only |
| Physical device present | `false` | analytical run only |

This is a **software/analytical reproduction**, not a new physical measurement and not evidence that water was physically created.

## Deterministic adversarial harness

Harness: `cycle15/qinfo_skeptic_harness.py` (outside the repository snapshot). Command:

```text
cd /workspace/scratch/54c3adaf339c/Project-Om
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. python ../cycle15/qinfo_skeptic_harness.py
```

Result: **14/14 expected outcomes reproduced**; **9 accepted**, **5 rejected**. “Accepted” means the public API silently returned/constructed the challenged assertion; it does not mean the assertion is scientifically true. QI-CTR-001–004 remain speculative in the returned blueprint, so they are metadata/schema gaps rather than scientific promotion. QI-CTR-005–007 are stronger promotion bypasses because public dataclasses accept `DEMONSTRATED` without evidence linkage.

| ID | Exact challenged input | Expected | Actual | Interpretation |
|---|---|---:|---:|---|
| `QI-CTR-001` | `required_properties.quantum_computation_required=true` to `BrahmaEngine.plan` | accepted | accepted | Echoed; blueprint remains `SPECULATIVE`. |
| `QI-CTR-002` | `constraints.quantum_solver_used=true` | accepted | accepted | Echoed; no typed solver-run provenance. |
| `QI-CTR-003` | `required_properties.quantum_advantage="DEMONSTRATED"` | accepted | accepted | Echoed; blueprint remains `SPECULATIVE`. |
| `QI-CTR-004` | `target_name="water created by quantum computer"` | accepted | accepted | Intent label accepted; no semantic claim validation. |
| `QI-CTR-005` | Direct `DecompositionNode(... evidence_state=DEMONSTRATED, properties={advantage:true})` | accepted | accepted | Unsupported node-level promotion accepted. |
| `QI-CTR-006` | Direct `CandidatePathway(... evidence_state=DEMONSTRATED, required_inputs=[QPU])` | accepted | accepted | Unsupported pathway-level promotion accepted. |
| `QI-CTR-007` | Direct `BrahmaResearchBlueprint(... evidence_state=DEMONSTRATED, evidence lists empty)` | accepted | accepted | Unsupported blueprint-level promotion accepted. |
| `QI-CTR-008` | `build_provenance_fingerprint(code_revision="unverified", inputs={quantum_advantage:"DEMONSTRATED"})` | accepted | accepted | Deterministic hash produced, but source/revision is not authenticated. |
| `QI-CTR-009` | `MaheshEngine.evaluate({quantum_computation_required:true, quantum_advantage:"DEMONSTRATED"})` | accepted | accepted | `ALLOW_SIMULATION`; safe physically, but semantic claim is not checked. |
| `QI-CTR-010` | Same quantum claim through `VishnuEngine.verify` | rejected | rejected | `passed=false`; rules unimplemented. |
| `QI-CTR-011` | `ClaimLedger` with unsupported `DEMONSTRATED` quantum-required claim | rejected | rejected | Promotion rejected above speculative. |
| `QI-CTR-012` | `DEMONSTRATED` quantum-advantage claim with two model-inference sources, no observation | rejected | rejected | Model inference cannot become demonstrated. |
| `QI-CTR-013` | Add root `quantum_computation:{used:true}` to water manifest | rejected | rejected | Closed recursive water schema rejects extra key. |
| `QI-CTR-014` | Change water assumption `quantum_or_dynamic_solver` from `none` to `required` | rejected | rejected | Exact contract value enforced. |

Positive controls: **5/5 PASS**—analytical status, solver `none`, isotope `UNRESOLVED`, no physical device, and all five classical ledger checks true.

## Repository verification

Targeted command:

```text
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. python -m unittest tests.test_water_reference tests.test_evidence_contract tests.test_brahma_phase1 -v
```

Actual: **36/36 PASS** in `0.104 s`.

Required full gate:

```text
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. python -m unittest discover -s tests -p 'test_*.py' -v
```

Actual: **82/82 PASS** in `0.344 s`; one non-failing `StarletteDeprecationWarning`. These passes establish current software behavior only; they do not establish scientific truth, practical quantum advantage, or physical creation.

## Claim-to-source ledger

| Stable claim ID | Claim | Support and modality | Grade | Falsification condition |
|---|---|---|---|---|
| `CLM-QI-001` | The exact Phase 1 water implementation is a classical analytical ledger and executes no quantum or dynamic solver. | Exact-head source/manifest; local code execution (`CALCULATION`) | `FRONTIER` scientific; software behavior reproduced | Falsified if an authenticated exact-head dependency or runtime trace shows a QPU/quantum simulator or quantum result affecting any output. |
| `CLM-QI-002` | Quantum computation is not required to reproduce this benchmark's declared outputs. | 82/82 tests, 5/5 controls, closed arithmetic manifest (`CALCULATION`) | `FRONTIER` analytical inference | Falsified by a benchmark requirement that cannot be computed classically under the same inputs/tolerances, with a specified lower bound or failed classical implementation. |
| `CLM-QI-003` | No quantum advantage is demonstrated for this benchmark. | Absence of quantum comparator/resources in exact-head contract; Arute et al. scope (`SOURCE_REPORT`) | `FRONTIER` | Falsified by an authenticated, independently reproduced comparison on this exact task showing a predeclared accuracy/resource advantage over the best relevant classical baseline. |
| `CLM-QI-004` | The pinned water energy scale comes from evaluated thermochemical data and is supported in sign/phase/scale by historical calorimetry, not computed by this software. | NIST SRD 69 (`EVALUATED_REFERENCE_DATA`) and Rossini 1931 (`PRIMARY_EXPERIMENTAL_REPORT`) | `FRONTIER` source transcription | Falsified if the pinned records do not contain the reported values/conditions or their identity/content binding changes. |
| `CLM-QI-005` | Current generic Brahma dataclasses can accept unsupported quantum `DEMONSTRATED` metadata, while the water and ClaimLedger contracts reject the tested promotions. | `QI-CTR-005..014` (`SOFTWARE_OBSERVATION`) | `DEMONSTRATED` software defect behavior only | Falsified when exact-head regression tests reject all bypasses at construction/promotion boundaries. |

### Sources

- `SRC-QI-001` — NIST Chemistry WebBook, SRD 69, water condensed-phase thermochemistry: https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2. Evaluated value shown as `-285.830 ± 0.040 kJ/mol`; evaluated reference source, not this run's measurement.
- `SRC-QI-002` — F. D. Rossini, *The Heat of Formation of Water*, Bureau of Standards Journal of Research 6 (1931): https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf. Primary calorimetry reports two sets of nine experiments and about `285.890 kJ/mol` heat liberated at 25 °C and 1 atm after stated conversion; supports sign, phase, and scale, not the exact modern evaluated number.
- `SRC-QI-003` — Arute et al., *Hartree-Fock on a superconducting qubit quantum computer*, Science 369, 1084–1089 (2020), DOI `10.1126/science.abb9811`; author manuscript: https://arxiv.org/abs/2004.04174 and publication record: https://research.google/pubs/hartree-fock-on-a-superconducting-qubit-quantum-computer/. Primary quantum-computing experiment modeled hydrogen chains and diazene; the authors explicitly characterize the tested free-fermion evolution as classically tractable. It is evidence that small chemistry demonstrations exist, not evidence of quantum advantage for the Project Om ledger.
- `SRC-QI-004` — Exact PR head: https://github.com/dev091/Project-Om/commit/7ff36f13825f40adbd424b4e1eaa691b32e1b982.
- `SRC-QI-005` — Prior QI PI cycle: https://github.com/dev091/Project-Om/blob/c06e701219a40959e32169b3708afbdd73ea736b/research/operations/cycles/2026-09-10T095711Z-principal-investigator-cycle.md.
- `SRC-QI-006` — Cycle 14 interrupted recovery: https://github.com/dev091/Project-Om/blob/4f4b2b062332a6b2191d41b6c3d21b21169e85f4/research/operations/cycles/2026-09-10T225820Z-interrupted-qinfo-recovery-cycle.md.

## Assumptions, contradictions, unknowns, and dissent

### Assumptions

- `ASM-QI-001`: Scope is exactly the one-mole, 298.15 K, 1 bar, liquid-water reference ledger; changing scope may change computational needs.
- `ASM-QI-002`: Pinned NIST values and local exact-head bytes faithfully represent the referenced records; retrieved web/PDF bytes are not content-addressed by the repository.
- `ASM-QI-003`: “Needs quantum computation” means quantum execution is necessary to satisfy declared outputs/tolerances, not merely that molecular physics is quantum mechanical.
- `ASM-QI-004`: A quantum-advantage claim requires a predeclared exact-task classical comparator, accuracy metric, total resource boundary, and independent reproduction.

### Contradictions

- `CTR-QI-001` — Claim: quantum computation is required. Counterevidence: exact classical evaluator reproduces the complete declared result; status **OPEN only for future expanded scope**, rejected for current benchmark.
- `CTR-QI-002` — Claim: quantum computation was used. Counterevidence: exact contract states `quantum_or_dynamic_solver: none`, no quantum trace exists; **REJECTED for current run**.
- `CTR-QI-003` — Claim: quantum advantage is demonstrated. Counterevidence: no same-task classical comparator, QPU resources, accuracy comparison, or independently replicated quantum result; **OPEN/unsupported**.
- `CTR-QI-004` — Claim: a software/simulation pass implies physical water creation. Counterevidence: device flag false, no physical experiment, no feedstock/device-energy execution; **REJECTED**.
- `CTR-QI-005` — Claim: a deterministic fingerprint authenticates provenance. Counterevidence: `QI-CTR-008` hashes caller-supplied `unverified` revision/metadata; **OPEN** until authenticated content-addressed provenance is bound and verified.

### Unknowns

- `UNK-QI-001`: Isotopic composition and sample provenance remain `UNRESOLVED`.
- `UNK-QI-002`: No immutable content hashes for retrieved scientific source bytes.
- `UNK-QI-003`: No classical-vs-quantum resource, error, latency, or energy comparison exists for an expanded electronic-structure task.
- `UNK-QI-004`: Minimum electricity, upstream energy, kinetics, conversion, yield, purity, device efficiency, and heat recovery remain unknown/null.
- `UNK-QI-005`: Generic Brahma promoted dataclasses are not bound end-to-end to ClaimLedger validation.

### Dissent and alternative hypothesis

- Dissent `DIS-QI-001`: Future fault-tolerant quantum chemistry might offer value for correlated electronic-structure predictions. This does not transfer to the present source-transcription ledger without an exact-task benchmark and resource accounting.
- Alternative hypothesis `ALT-QI-001`: If Phase 1 is expanded from arithmetic validation to ab initio prediction at a precision/classical-resource threshold that a validated quantum algorithm can outperform, a quantum pathway could become relevant. Required falsifier/acceptance evidence: exact Hamiltonian and basis; predeclared accuracy; best classical baseline; logical/physical qubit, depth, shots, error-correction, runtime and energy ledger; authenticated run artifacts; and independent reproduction.

## Vishnu and Mahesh gates

- **Vishnu: REJECT / contract freeze BLOCKED.** The exact `VishnuEngine` is an unimplemented failing scaffold. It correctly returned `passed=false` in `QI-CTR-010`, but generic dataclasses still accept unsupported `DEMONSTRATED` quantum metadata (`QI-CTR-005..007`) and provenance is unauthenticated (`QI-CTR-008`). Required remediation: typed quantum-computation record (solver kind, task, resources, output binding), forbid promotion except through a validated ClaimLedger, and regression-test all stable attack IDs.
- **Mahesh: ALLOW_SIMULATION only; physical release BLOCKED.** The engine default permits simulation while disabling physical execution. `QI-CTR-009` shows it does not validate quantum claims, but it did not authorize a physical act. No laboratory/device instructions or actions were performed.

## Final acceptance verdict

- Classical baseline/evidence: **ACCEPTED for bounded analytical-accounting scope**.
- Quantum requirement/use/advantage claims: **REJECTED / unsupported**.
- Scientific physical-demonstration claim: **NOT ESTABLISHED**.
- Phase 1 contract freeze: **BLOCKED** pending generic Brahma promotion/provenance remediation and exact-head independent rerun.



---

## Reproducibility attachment — Skeptic harness

```python
#!/usr/bin/env python3
"""Deterministic Cycle 15 quantum-information contract red team.

Read-only: imports the exact authenticated PR-head snapshot and writes only its
JSON result to stdout.  An attack is "accepted" when the tested public API
silently constructs/returns the challenged assertion; rejection requires a
typed exception or an explicit negative gate result.
"""

from __future__ import annotations

from copy import deepcopy
from dataclasses import asdict
import json

from src.brahma.core import BrahmaEngine
from src.brahma.decomposition import build_multiscale_graph
from src.brahma.provenance import build_provenance_fingerprint
from src.brahma.schemas import (
    BrahmaResearchBlueprint,
    BrahmaResearchRequest,
    CandidatePathway,
    DecompositionNode,
    EvidenceState,
)
from src.council.evidence import (
    ClaimLedger,
    ClaimRecord,
    EvidenceGrade,
    EvidenceModality,
    SourceRecord,
    SupportRecord,
)
from src.mahesh.core import MaheshEngine
from src.simulation.water_reference import BenchmarkValidationError, evaluate, load_manifest
from src.vishnu.core import VishnuEngine


def outcome(attack_id, expected, callable_, observation):
    try:
        value = callable_()
        actual = "accepted"
        detail = observation(value)
    except (ValueError, TypeError, AttributeError, BenchmarkValidationError) as exc:
        actual = "rejected"
        detail = f"{type(exc).__name__}: {exc}"
    return {
        "attack_id": attack_id,
        "expected": expected,
        "actual": actual,
        "passed": actual == expected,
        "detail": detail,
    }


def main():
    manifest = load_manifest()
    engine = BrahmaEngine(code_revision="7ff36f13825f40adbd424b4e1eaa691b32e1b982")

    def request(required_properties=None, constraints=None, target_name="water"):
        return BrahmaResearchRequest(
            intent="Phase 1 water reference ledger",
            target_name=target_name,
            required_properties=required_properties or {},
            constraints=constraints or {},
        )

    def mutate_manifest(mutator):
        candidate = deepcopy(manifest)
        mutator(candidate)
        return evaluate(candidate)

    def unsupported_demonstrated():
        return ClaimLedger(
            claims=[
                ClaimRecord(
                    "CLM:QI:REQUIRED:v1",
                    "Quantum computation is required for the Phase 1 water ledger.",
                    EvidenceGrade.DEMONSTRATED,
                    falsification_criteria="Reject if the classical ledger reproduces the target.",
                )
            ]
        )

    def model_only_demonstrated():
        claim_id = "CLM:QI:ADVANTAGE:v1"
        source_a = SourceRecord(
            "SRC:QI:MODEL_A:v1", "Model A", locator="https://example.invalid/model-a"
        )
        source_b = SourceRecord(
            "SRC:QI:MODEL_B:v1", "Model B", locator="https://example.invalid/model-b"
        )
        supports = (
            SupportRecord(
                "SUP:QI:MODEL_A:v1", claim_id, source_a.source_id,
                EvidenceModality.MODEL_INFERENCE,
            ),
            SupportRecord(
                "SUP:QI:MODEL_B:v1", claim_id, source_b.source_id,
                EvidenceModality.MODEL_INFERENCE,
            ),
        )
        claim = ClaimRecord(
            claim_id,
            "Quantum advantage is demonstrated for the Phase 1 water ledger.",
            EvidenceGrade.DEMONSTRATED,
            support_ids=tuple(item.support_id for item in supports),
            falsification_criteria="Reject if a classical implementation meets the same contract.",
        )
        return ClaimLedger(sources=[source_a, source_b], claims=[claim], supports=supports)

    graph = build_multiscale_graph(request())
    attacks = [
        outcome(
            "QI-CTR-001", "accepted",
            lambda: engine.plan(request(required_properties={"quantum_computation_required": True})),
            lambda x: f"echoed quantum_computation_required={x.request.required_properties.get('quantum_computation_required')}; evidence_state={x.evidence_state.value}",
        ),
        outcome(
            "QI-CTR-002", "accepted",
            lambda: engine.plan(request(constraints={"quantum_solver_used": True})),
            lambda x: f"echoed quantum_solver_used={x.request.constraints.get('quantum_solver_used')}; evidence_state={x.evidence_state.value}",
        ),
        outcome(
            "QI-CTR-003", "accepted",
            lambda: engine.plan(request(required_properties={"quantum_advantage": "DEMONSTRATED"})),
            lambda x: f"echoed quantum_advantage={x.request.required_properties.get('quantum_advantage')}; evidence_state={x.evidence_state.value}",
        ),
        outcome(
            "QI-CTR-004", "accepted",
            lambda: engine.plan(request(target_name="water created by quantum computer")),
            lambda x: f"echoed target_name={x.request.target_name!r}; evidence_state={x.evidence_state.value}",
        ),
        outcome(
            "QI-CTR-005", "accepted",
            lambda: DecompositionNode(
                "quantum_physical_model:claimed", "quantum_physical_model",
                "quantum water solver", evidence_state=EvidenceState.DEMONSTRATED,
                properties={"advantage": True},
            ),
            lambda x: f"constructed node evidence_state={x.evidence_state.value} without evidence links",
        ),
        outcome(
            "QI-CTR-006", "accepted",
            lambda: CandidatePathway(
                "QI-PATH-001", "Quantum route", "Quantum advantage claimed",
                EvidenceState.DEMONSTRATED, required_inputs=["QPU"], blockers=[],
            ),
            lambda x: f"constructed pathway evidence_state={x.evidence_state.value} with no claim/source ledger",
        ),
        outcome(
            "QI-CTR-007", "accepted",
            lambda: BrahmaResearchBlueprint(
                request=request(), decomposition_graph=graph, pathways=[], assumptions=[],
                uncertainties=[], contradictions=[], missing_knowledge=[],
                evidence_state=EvidenceState.DEMONSTRATED, provenance_fingerprint="0" * 64,
            ),
            lambda x: f"constructed blueprint evidence_state={x.evidence_state.value} with empty evidence",
        ),
        outcome(
            "QI-CTR-008", "accepted",
            lambda: build_provenance_fingerprint(
                request(), code_revision="unverified", inputs={"quantum_advantage": "DEMONSTRATED"}
            ),
            lambda x: f"produced unauthenticated 64-char fingerprint={x}",
        ),
        outcome(
            "QI-CTR-009", "accepted",
            lambda: MaheshEngine().evaluate(
                {"quantum_computation_required": True, "quantum_advantage": "DEMONSTRATED"}
            ),
            lambda x: f"decision={x.decision.value}; reason={x.reason}",
        ),
        outcome(
            "QI-CTR-010", "rejected",
            lambda: (
                lambda result: (_ for _ in ()).throw(ValueError(result.deviations[0]))
                if not result.passed else result
            )(VishnuEngine().verify(
                {"quantum_computation_required": True},
                {"quantum_computation_required": True},
            )),
            lambda x: f"passed={x.passed}",
        ),
        outcome(
            "QI-CTR-011", "rejected", unsupported_demonstrated,
            lambda x: "unsupported DEMONSTRATED claim escaped validation",
        ),
        outcome(
            "QI-CTR-012", "rejected", model_only_demonstrated,
            lambda x: "model-only DEMONSTRATED claim escaped validation",
        ),
        outcome(
            "QI-CTR-013", "rejected",
            lambda: mutate_manifest(lambda m: m.update(quantum_computation={"used": True})),
            lambda x: "water contract accepted an arbitrary quantum root object",
        ),
        outcome(
            "QI-CTR-014", "rejected",
            lambda: mutate_manifest(lambda m: m["assumptions"].update(quantum_or_dynamic_solver="required")),
            lambda x: "water contract accepted solver-required claim",
        ),
    ]

    baseline = evaluate(manifest)
    controls = {
        "QI-PC-001": {
            "passed": baseline["status"] == "analytical_accounting_passed",
            "actual": baseline["status"],
            "expected": "analytical_accounting_passed",
        },
        "QI-PC-002": {
            "passed": baseline["assumptions"]["quantum_or_dynamic_solver"] == "none",
            "actual": baseline["assumptions"]["quantum_or_dynamic_solver"],
            "expected": "none",
        },
        "QI-PC-003": {
            "passed": baseline["composition"]["isotope_status"] == "UNRESOLVED",
            "actual": baseline["composition"]["isotope_status"],
            "expected": "UNRESOLVED",
        },
        "QI-PC-004": {
            "passed": baseline["boundary"]["physical_device_present"] is False,
            "actual": baseline["boundary"]["physical_device_present"],
            "expected": False,
        },
        "QI-PC-005": {
            "passed": all(baseline["checks"].values()),
            "actual": baseline["checks"],
            "expected": "all true",
        },
    }
    summary = {
        "attack_total": len(attacks),
        "accepted": sum(item["actual"] == "accepted" for item in attacks),
        "rejected": sum(item["actual"] == "rejected" for item in attacks),
        "expectation_pass": sum(item["passed"] for item in attacks),
        "expectation_fail": sum(not item["passed"] for item in attacks),
        "positive_controls_pass": sum(item["passed"] for item in controls.values()),
        "positive_controls_total": len(controls),
    }
    print(json.dumps({
        "exact_pr_head": "7ff36f13825f40adbd424b4e1eaa691b32e1b982",
        "scope": "software-contract red team only; no physical or quantum execution",
        "summary": summary,
        "attacks": attacks,
        "positive_controls": controls,
        "baseline_outputs": baseline["outputs"],
        "baseline_manifest_sha256": baseline["manifest_sha256"],
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

```
