# Project Om Council cycle — epistemology and water challenge/reproduction

- **Cycle ID:** `2026-09-10T141743Z-epistemology-and-water-review-cycle`
- **Observed retry start UTC:** `2026-09-10T14:17:43Z`
- **Finished UTC:** `2026-09-10T14:24:56Z`
- **Authoritative main revision:** `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- **Pre-cycle operations head:** `24b2115d1fed5ad1e04c01524fb18a0a7f34f27e`
- **Pre-cycle recorded state:** 12 completed, 92 queued, 0 running, 0 failed
- **Counted execution type:** three independent, task-scoped collaboration-agent retry runs with terminal outputs
- **Code changes:** none
- **Phase status:** Phase 1 remains IN PROGRESS; water contract freeze explicitly rejected

## Interrupted attempts preserved, not counted

An orchestration interruption removed the first three collaboration runtimes before terminal status could be returned. Two left scratch reports and one left no report. They are not recorded as completed specialist tasks and are not used as runtime proof.

| Interrupted execution reference | Observed evidence | Disposition |
|---|---|---|
| `/root/epistemology_pi_cycle5` | began; scratch report existed; no terminal return | interrupted, not counted |
| `/root/chem_skeptic_cycle5` | began; scratch report existed; no terminal return | interrupted, not counted |
| `/root/metrology_repro_cycle5` | began; no report; no terminal return | interrupted, not counted |

The logical tasks remained queued remotely, there was no overlapping live owner when the retries began, and each retry used a new runtime identity.

## Counted role executions

| Logical task | Runtime execution reference | Output SHA-256 | Terminal status |
|---|---|---|---|
| `phase1-initial/epistemology_frontier::principal_investigator` | `/root/epistemology_pi_cycle5_retry` | `547f0bad3cb4d58402b36073697ead04e3c6b9b9a5d1ef8545b1cc12d3317d45` | completed |
| `phase1-initial/chemistry_molecular::skeptic_red_team` | `/root/chem_skeptic_cycle5_retry` | `5105d4598be8ab5afeba7d3e186881c222ebbd6f69ae70e88996385bd2667be9` | completed |
| `phase1-initial/metrology_verification::reproducibility_reviewer` | `/root/metrology_repro_cycle5_retry` | `d69686182b8a8d22245faef44d647ce6ef9d64a459326d492b1a4e2c2e8e0993` | completed |

These are bounded executions, not permanent processes or human peer review.

## Council synthesis

1. **All 13 teams now have at least one completed bounded role task.** This is coverage only, not proof that all 104 roles are live or that each team is scientifically certified.
2. **Evidence rubric:** grade atomic claims conservatively as demonstrated, engineering-feasible, frontier, or speculative, while separately recording observation, evaluated reference data, calculation, model inference, extrapolation, and speculation. The weakest material dependency governs; confidence cannot promote evidence.
3. **Water scientific core:** NIST/CODATA evaluated reference values and the exact one-mole stoichiometric/enthalpy arithmetic survive the skeptic and independent reproduction within the declared 298.15 K, 1 bar, gas/gas/liquid boundary. This establishes a narrow reference ledger only.
4. **Water contract freeze rejected:** contradictory isotope, reactant phase, species, device, energy, and fabricated provenance-shaped metadata can be added and silently accepted. Source bytes are not content-pinned; stable claim/source links are missing; the golden is runtime-coupled and not asserted in CI.
5. **Reproducibility verdict:** numerical ledger PASS; artifact reproducibility CONDITIONAL; live-runtime evidence FAIL; first integrated benchmark FAIL; Vishnu FAIL; Mahesh enforcement FAIL; contract freeze FAIL.
6. **NaCl and creation boundaries:** the NaCl reference identity may be supported as evaluated data, but an Om production pathway remains speculative/unresolved. Physical/matter-creation capability is rejected as a present claim; theoretical or computational consistency is not a practical demonstration.
7. **Dissent preserved:** passing unit tests and deterministic arithmetic are valid but insufficient for process feasibility, agent uptime, source-pinned evidence, integrated Brahma execution, or Phase 1 completion.

## Validation actually run

- Chemistry skeptic: targeted water suite 10/10 PASS; full suite 41/41 PASS with one nonfatal Starlette deprecation warning.
- Metrology reproducibility retry: isolated water suite 10/10 PASS; clean temporary evaluator/manifest/golden bundle exited 0; raw and runtime-excluded scientific JSON matched in the current Python 3.12.14 environment.
- Independent `fractions.Fraction` reconstruction reproduced zero atom residuals, 18.01528 g feed, 18.0153 g product, +0.00002 g rounded residual, −285.830 kJ system enthalpy, and both declared arithmetic tolerances.
- Chemistry mutation set: five unsafe additions were accepted—contradictory top-level claim, reactant phases, isotope scope, chlorine species, and fabricated content hash.
- Metrology mutation set: enthalpy, sign, product phase, temperature, pressure, inventory, type, URL, and access-date mutations rejected; conflicting isotope/reactant phase/chlorine/device/energy fields were accepted.
- Lifecycle evidence from prior verified runs remains unchanged: stale-manifest duplicate starts and placeholder provenance can be accepted.

No code changed; therefore no code branch or draft PR was created.

## Vishnu and Mahesh gates

- **Vishnu:** NOT PASSED. Rules remain unimplemented and return failure; this cycle supplies actual skeptic and reproducibility outputs but not a Vishnu engine pass.
- **Mahesh:** computational-only boundary remains. The current scaffold is not an enforced hazard/legal/misuse gate and authorizes no physical progression.
- **Phase 1:** remains IN PROGRESS. Core CI evidence and narrow arithmetic reproduction pass, while the integrated safe-benchmark and verified contract-freeze gates remain open.

## Next bounded work

Prioritize a separate tested code branch and draft PR for strict closed schemas, explicit H2/O2/H2O phases, isotope/device/null-energy state, stable claim/source/assumption/contradiction IDs, source-content hashes, runtime-excluded golden CI assertion, transactional lifecycle/CAS, Brahma water integration, and enforced Vishnu/Mahesh decisions. Continue queued role work only where it independently reviews or implements approved Phase 1 gaps.

---

## Result 1 — Epistemology/Frontier Principal Investigator

# Epistemology & Frontier PI retry — claim evidence and falsification rubric

**Identity:** `phase1-initial/epistemology_frontier::principal_investigator`  
**Decision:** Adopt this rubric **provisionally**, pending independent skeptic, reproducibility, Vishnu, and Council review. This retry audited but does not validate the interrupted runtime. Research only; no physical or lifecycle action occurred.

## 1. Atomic evidence record

Grade one falsifiable proposition at a time: subject, quantity/outcome, claim class (`empirical-law|reference-data|calculation|model|engineering-capability|runtime-state`), scope, conditions, time, units, tolerance, and intended use. A conclusion receives the lowest grade of any material dependency; never average grades. A G3 calculation demonstrates that calculation, not its inputs, a physical phenomenon, or a device.

Use immutable IDs: `CLM:<domain>:<slug>:vN`, `SRC:<issuer>:<persistent-id>:<version>`, `ASM:<CLM-id>:NN`, and `CTR:<CLM-id>:NN`. Canonical records are UTF-8/NFC JSON with SI-normalized quantities, sorted keys, and SHA-256. Semantic change creates `vN+1` plus `supersedes`; never overwrite. The current code has four labels but no claim IDs, versioned contradictions, or this canonical contract, so this is a specification rather than an implemented guarantee.

Tag every evidence item:

- **O observation:** direct measurement/observed runtime event; retain raw data/event, method, instrument/runtime identity, calibration, controls, and uncertainty. A report about an observation is not a new O.
- **R evaluated data:** an authoritative, versioned assessment/standard built from prior evidence. It supports the exact lookup claim, not a new measurement.
- **C calculation:** deterministic result from declared inputs/equations; it establishes arithmetic only.
- **M model/simulation:** inference conditional on equations, parameters, boundaries, solver, and validation domain.
- **X extrapolation:** transfer outside an observed/validated regime; record distance, scaling argument, and sensitivity.
- **S speculation:** conjecture without adequate O/R/C/M support or requiring an unknown mechanism. Persona, prestige, consensus language, and confidence have zero evidence weight.

`NULL` means not measured, not estimated, or not applicable; never coerce it to zero. `UNRESOLVED` and `REJECTED` are adjudication states, not grades: unresolved critical evidence blocks promotion; rejected means a predeclared gate failed. Absence of evidence defaults to G0, not feasibility.

## 2. Deterministic four-grade rule

Assign the highest grade for which **all** gates pass:

| Grade | Required gates | Falsification/demotion |
|---|---|---|
| **G3 DEMONSTRATED / established within scope** | Exact scope and uncertainty; direct O replicated with new data by at least two materially independent teams, or adequate authoritative R for a reference claim. A computational/runtime claim instead requires an actual recorded run and reproducible output; broader correctness needs an independent implementation/recalculation. An engineering capability requires repeated integrated operation under stated conditions. No open critical CTR. | An adequately sensitive independent result outside joint tolerance, verified provenance/calibration defect, or failed critical assumption suspends the claim to `UNRESOLVED`; independent review then regrades it. One anomaly is preserved, not silently averaged or treated as universal refutation. |
| **G2 ENGINEERING-FEASIBLE** | G3 governing science; complete feedstock, energy/resource, equipment, control, metrology, boundary, scale, cost, safety, and uncertainty ledgers; relevant-environment component/prototype evidence; at least two independent lines, one direct hardware/process result; no unresolved law conflict; applicable Vishnu and Mahesh gates pass. | Independent relevant-environment test misses predeclared yield, purity, energy, control, reliability, or safety acceptance; or a required resource violates a hard bound. |
| **G1 FRONTIER** | Falsifiable hypothesis, plausible mechanism, compatibility with established constraints (or explicit challenged law), at least one credible O/M/analytical/proof-of-concept line, discriminating alternative, test plan, sensitivity, and stop rule. Barriers remain explicit. | A preregistered distinguishing prediction fails under adequate controls/sensitivity, independent repeats exclude the effect, or the mechanism violates a verified constraint. Preserve narrower surviving scope. |
| **G0 SPECULATIVE** | Testable conjecture lacking G1 support, unverified report, or unknown mechanism. A claim with no conceivable discriminator is `NON-FALSIFIABLE` and cannot enter scientific promotion. | Specify a possible discriminator, sample/deadline/sensitivity, and outcomes. Failure to specify one blocks promotion; a valid negative rejects only the scoped claim. |

Independence requires distinct data or implementation **and** materially independent investigators/instruments. A second persona, same database, same code path, or shared output is not independent. Promotion is one step only and requires gates mapped to exact CLM/SRC IDs, one independent skeptic attempt, one actual reproducibility rerun, closure (not deletion) of all critical CTRs, and an alternative-hypothesis pass. G1→G2 additionally needs two independent empirical lines and quantified constraints; G2→G3 needs direct repeatable integrated demonstration. External evidence can establish general feasibility, never an unrun Project-Om capability. Retraction, source-version break, failed replication, assumption failure, or new hard-limit evidence automatically removes affected support and triggers regrading. Safety permission never raises evidence grade, and evidence grade never grants permission.

## 3. Uncertainty, calibration, dissent, and reproduction

Report measurement (Type A statistical/Type B other evaluation), parameter/data, numerical, model-form, aleatoric variability, epistemic unknowns, extrapolation, and provenance uncertainty separately, with units, interval/coverage meaning, correlations, and sensitivity. NIST says a measurement result is incomplete without quantitative uncertainty and Type A/B does not simply mean random/systematic (`SRC:NIST:TN1297-S2:2023`, [accessed 2026-09-10](https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-2-classification-components-uncertainty)).

Grade is not probability. Record `LOW|MEDIUM|HIGH` with rationale; use a number only for a defined event and reference class. Project-Om calibration passes only with Brier score ≤0.15 and zero errors at confidence ≥0.90; an empty set errors. Until evaluated, write `UNCALIBRATED`. Current quorum code only limits the **mean** confidence of uncited results to ≤0.60; it does not implement a per-claim cap. Confidence cannot promote a grade.

For O/C/M preserve snapshots/licenses, apparatus/calibration, samples/controls, exclusions, equations, inputs/units, code revision, environment/dependencies, model/solver/version, parameters, seeds, convergence/sensitivity, outputs, tolerances, and negative tests. A manifest/fingerprint is metadata only. “Reproduced” means an actual same-data/code analysis rerun; “replicated” uses new data (`SRC:NASEM:25303:2019`, [accessed 2026-09-10](https://www.ncbi.nlm.nih.gov/books/NBK547531/)).

**Preserved dissent `CTR:CLM:RUBRIC:FOUR-GRADE:v1:01` (OPEN):** the four labels conflate epistemic warrant, claim class, and technology readiness. Store advisory axes `scientific_warrant=G0..G3` and `implementation_readiness=TRL-like 1..9`; NASA distinguishes principles, laboratory validation, relevant-environment prototypes, and operation (`SRC:NASA:TRL:2026-09-10`, [accessed 2026-09-10](https://www.nasa.gov/directorates/somd/space-communications-navigation-program/technology-readiness-levels/)). The four-grade field remains canonical until Council resolution.

## 4. Scoped adjudications

| Claim | Evidence and alternatives | Adjudication; falsifier/promotion |
|---|---|---|
| `CLM:WATER:REFERENCE:v1` | NIST R lists H₂O and phase-specific thermochemistry (`SRC:NIST:SRD69-H2O:2026-09-10`, [accessed 2026-09-10](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2)). Alternative phase endpoint remains distinct. | **G3/HIGH** for the exact reference-data statement, not new O. Demote on version/provenance/transcription error. |
| `CLM:WATER:LEDGER-RUN:v1` | Local O+C rerun on 2026-09-10 reproduced status `analytical_accounting_passed`, balances, −285.830 kJ, residual 0.00002 g, and manifest SHA-256 `72851c73a300ddb3e275862f6a208088c3650368739feff72e610e2b4725e70a`; 24 relevant tests passed. Existing H₂/O₂ is assumed; isotope identity is unresolved; minimum electricity/upstream energy are `NULL`. Alternative vapor endpoint changes enthalpy. | **G3/HIGH** only for observed deterministic output; **G1/UNRESOLVED** for Brahma-integrated accounting; **G0** for a physical process/device. Independent implementation, integration, resource ledger, and measured prototype are promotion gates. |
| `CLM:NACL:REFERENCE:v1` / `CLM:NACL:OM-PATHWAY:v1` | NIST R gives sodium chloride formula NaCl and molecular weight 58.4428 (`SRC:NIST:SRD69-NACL:2026-09-10`, [accessed 2026-09-10](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7647145)). This says nothing about sample purity/use. Alternatives include conventional procurement or feedstock-based synthesis. | Reference claim **G3/HIGH**. Om pathway **G0/UNRESOLVED**: no specification, source-linked pathway, energy/resources, apparatus, sample, or validation. Promote through measured purity/yield prototype evidence; food claims require separate contaminant/dose/regulatory evidence. |
| `CLM:COUNCIL:OPS-SNAPSHOT:v1` | Task context reports operations head `24b2115…` with 12 completed/92 queued; available `execution-state.json` instead has 0/104, and neither supplied commit was independently authenticated. `CTR:…:01` remains OPEN. Logical definitions/schedules are not execution or uptime. Alternative: branch/version skew. | **G0/UNRESOLVED, LOW, UNCALIBRATED** for 12/92 and any “live fleet” claim. Promote the bounded snapshot only after head artifact, unique invocation IDs, provenance, terminal outputs, and durable event read-back; live status additionally needs heartbeat evidence. |
| `CLM:OM:PHYSICAL-CREATION:v1` | Inspected code/documentation says no physical experiment; water consumes existing feedstock. Alternative is ordinary rearrangement/manufacturing, not ex-nihilo creation. | **G0/REJECTED** as present capability. Reconsider only after conserved input/energy ledger, lawful mechanism, Mahesh-authorized actuation, independently measured identity/yield, controls, repeats, and Vishnu verification. A claim of literal ex-nihilo creation must make a quantitative prediction that distinguishes it from contamination/rearrangement and satisfies conservation constraints. |

Critical assumptions: `ASM:CLM:WATER:LEDGER-RUN:v1:01` existing H₂/O₂ and stated endpoints; `ASM:CLM:NACL:OM-PATHWAY:v1:01` purity/use unspecified; `ASM:CLM:COUNCIL:OPS-SNAPSHOT:v1:01` supplied count is a bounded branch snapshot, not continuous state; `ASM:CLM:OM:PHYSICAL-CREATION:v1:01` “creation” requires actuation and measured product, not calculation.

Local sources accessed 2026-09-10 are grouped as `SRC:OM:LOCAL-EXTRACT:2026-09-10`: `skills/research-council/SKILL.md`, the six-month plan and Phase-1/runtime status, `src/council/{evidence,calibration,reproducibility,quorum,operations}.py`, `src/{vishnu,mahesh}/core.py`, the water code/manifest/evidence, and relevant tests. The extract lacks `.git`; therefore it is not cryptographically bound here to the task-supplied `main@9a6265a503dcaf2e56298927355859e9e8aa6b9c` or `operations@24b2115d1fed5ad1e04c01524fb18a0a7f34f27e`.

**Gate disposition:** Vishnu is **NOT PASSED**: `VishnuEngine.verify` always fails because rules are unimplemented. Mahesh currently returns simulation permission while explicitly disabling physical execution; it is not a general risk assessment or physical approval. Phase 1 remains **IN PROGRESS** in the inspected tree. All broader promotions and this rubric remain provisional.


---

## Result 2 — Chemistry/Molecular Skeptic Red Team

# Chemistry/Molecular skeptic retry — water benchmark (provisional)

**Identity:** `phase1-initial/chemistry_molecular::skeptic_red_team`  
**Question:** Can the proposed one-mole water ledger be falsified, and is its scientific/software contract ready to freeze?  
**Scope:** read-only source, arithmetic, model, and runtime review; no physical protocol. The earlier run was interrupted and is **not** counted as completed. This retry inspected the supplied files but could not authenticate `main@9a6265a503dcaf2e56298927355859e9e8aa6b9c` or operations head `24b2115d1fed5ad1e04c01524fb18a0a7f34f27e` because the directory is not a Git repository.

## Decision

**Do not freeze the current contract.** Provisionally accept only a narrow thermochemical-transcription assertion: for the stipulated standard-state reaction

`1 mol H2(g) + 1/2 mol O2(g) -> 1 mol H2O(l)`

at `T=298.15 K`, `p°=1 bar`, `Delta_r H°=-285.830 ± 0.040 kJ mol^-1` (publisher's uncertainty label; coverage unknown). At reaction extent `1 mol`, `Delta H°=-285.830 kJ`. This is evaluated-data arithmetic, not a kinetic prediction, device yield, electricity requirement, or whole-process energy balance.

## Evidence ledger (accessed 2026-09-10)

- `SRC-WAT-001` — [NIST SRD 69, H2O condensed thermochemistry](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2): source claim `SRC-CLM-001`, formula `H2O`, molecular weight `18.0153`, and reviewed `Delta_f H°(l)=-285.830 ± 0.040 kJ mol^-1`, attributed to Cox, Wagman, et al.
- `SRC-WAT-002` and `SRC-WAT-003` — [NIST H2](https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740) and [NIST O2](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447): source claim `SRC-CLM-002`, formula/molecular-weight pairs `H2/2.01588` and `O2/31.9988`.
- `SRC-WAT-004` — [NIST SRD 69, H2O gas thermochemistry](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=1): source claim `SRC-CLM-003`, `Delta_f H°(g)=-241.826 ± 0.040 kJ mol^-1`.
- `SRC-WAT-007` — Rossini, [*The Heat of Formation of Water* (1931)](https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf): **primary** constant-pressure combustion calorimetry, two sets of nine experiments; reported heat liberated for liquid water at 25 °C and 1 atm as `285.890 absolute kJ mol^-1`, estimated uncertainty `±0.040 kJ mol^-1`. It independently supports the reaction, sign, phase, and scale, but not the exact modern evaluated number or 1-bar convention.
- `SRC-WAT-008` — [CODATA Key Values](https://www.codata.info/resources/databases/key1.html): `298.15 K`, standard pressure `100000 Pa (1 bar)`, `Delta_f H°[H2(g)]=0`, `Delta_f H°[O2(g)]=0`, `Delta_f H°[H2O(l)]=-285.830 ± 0.040`. It shares the evaluation lineage of `SRC-WAT-001`; it is corroborating transcription, not independent measurement.
- `SRC-WAT-009` — [CIAAW 2024 standard atomic weights](https://ciaaw.org/atomic-weights.htm): normal-material intervals `H=[1.00784,1.00811]`, `O=[15.99903,15.99977]`, establishing composition dependence of sample molar mass.

No inspected source bytes, edition artifact, or response digest is stored in the manifest. Thus “source-pinned” presently means URL/value-pinned only.

## Independent checks and claim verdicts

| Stable claim | Type | Retry result | Verdict |
|---|---|---|---|
| `CMP-WAT-001`: neutral formula composition | source/model | Formula `H2O` is supported; exact isotope mixture, charge declaration, purity, and sample provenance are absent. | **Downgrade** |
| `PHS-WAT-001`: phases `g,g,l` | source/model | Scientifically coherent at the stated standard states, but only product phase is structured and enforced. | **Reject implementation claim** |
| `STO-WAT-001`: coefficients `-1,-1/2,+1` | arithmetic/model | H residual `-2+2=0`; O residual `-1+1=0`. Code generates both sides from the same hard-coded extent relationships; it parses no formulas or stored stoichiometric matrix. | **Conditional pass; not independent** |
| `INV-WAT-001`: existing feed required | model/runtime | `0.99 mol H2` for `1 mol` target is rejected. Excess inventory is retained. | **Pass in tested domain** |
| `MAS-WAT-001`: mass conservation | arithmetic | `2.01588 + 0.5(31.9988)=18.01528 g`; tabulated product `18.0153 g`; residual `+0.00002 g=1/50000 g`. This is rounded conventional-value consistency, not measured or exact rest-mass equality. | **Downgrade** |
| `THM-WAT-001`: reaction enthalpy | source/arithmetic | `Sum(nu_i Delta_f H_i°)=-285.830 kJ mol^-1`; `mol*(kJ/mol)=kJ`; negative means heat leaves the reacting system under the declared constant-pressure/PV-work-only model. Gas endpoint gives `-241.826`; phase difference is `+44.004 kJ mol^-1`. | **Conditional pass** |
| `BND-WAT-001`: excluded costs remain unknown | model/practical | Minimum electricity and upstream energy are `null`; kinetics, conversion, recovery efficiency, equipment, and actual yield are outside scope. | **Pass; no feasibility inference** |
| `PRV-WAT-001`: claim/source/content binding | provenance | Manifest has descriptive source keys but no stable claim/source IDs, DOI/edition binding, retrieved bytes, or content hash. | **Reject** |
| `REP-WAT-001`: stable golden | runtime | Stored output is not referenced by tests and embeds `platform.python_version()`. | **Reject freeze readiness** |

The `±0.040 kJ mol^-1` label must not be called 1-sigma or 95%: coverage and covariance were not established. The `1e-6 kJ` tolerance tests arithmetic only and is not physical uncertainty. A conditional ideal-gas endpoint calculation gives `Delta U≈-282.112 kJ mol^-1` and mass defect `≈3.14e-9 g mol^-1`; this reinforces why the displayed mass comparison is a chemical bookkeeping tolerance.

## Falsification attacks actually rerun

Runtime: Python 3.12.14 with `PYTHONDONTWRITEBYTECODE=1`. Targeted suite: **10/10 passed**. Full suite: **41/41 passed**, with one non-fatal Starlette deprecation warning.

| Attack | Actual outcome | Finding |
|---|---|---|
| `ATK-WAT-R01` add contradictory unknown top-level claim | **Accepted** | Unknown keys ignored. |
| `ATK-WAT-R02` declare H2 liquid/O2 solid | **Accepted** | Reactant phases absent from validator. |
| `ATK-WAT-R03` declare `2H/18O` isotope scope | **Accepted** | Conflicting isotopic composition ignored. |
| `ATK-WAT-R04` add chlorine source species | **Accepted** | Species/source closure absent. |
| `ATK-WAT-R05` replace liquid enthalpy with gas value | **Rejected** | Exact phase-value pin works. |
| `ATK-WAT-R06` set H2 feed to `0.99 mol` | **Rejected** | Inventory floor works. |
| `ATK-WAT-R07` reverse heat-sign assumption | **Rejected** | Exact assumption pin works. |
| `ATK-WAT-R08` change access date | **Rejected** | Frozen text, not retrieval proof. |
| `ATK-WAT-R09` add fabricated content hash | **Accepted** | Provenance-shaped unknown metadata is trusted/ignored rather than validated. |

Passing tests therefore do not establish the proposed composition/phase/provenance contract.

## Explicit unknowns, dissent, and freeze conditions

`UNK-WAT-001` isotope abundances/sample provenance; `UNK-WAT-002` structured reactant phases, activities/partial pressures, compartments, purity, and charge; `UNK-WAT-003` uncertainty coverage/correlation and modern primary-measurement chain; `UNK-WAT-004` immutable source bytes and authenticated code revision; `UNK-WAT-005` kinetics, yield, device/electricity/upstream energy, heat recovery, and safety systems.

`DSN-WAT-001` remains **OPEN**: the numbers are acceptable under explicit assumptions, but the benchmark is not source-content-pinned and is not ready to freeze. `CTR-WAT-007` is **OPEN/CRITICAL** because permissive unknown keys admit contradictory chemistry. `CTR-WAT-008` is **OPEN/HIGH** because the golden is untested and runtime-coupled.

Freeze only a smaller transcription contract after it has mandatory species records (`species_id`, neutral formula, phase), exact rational coefficients, extent, `T`, `p°`, value/unit/uncertainty status, claim-to-source IDs, immutable source-byte hashes, and strict rejection of additional properties. Retain all excluded energy fields explicitly as `null`, never zero. An orthogonal assertion may use `H2O(l)->H2O(g)`, expected `+44.004 kJ mol^-1`, labeled a standard-state difference rather than stable steam at 298.15 K and 1 bar.

## Reproducibility and gates

Computational reproduction: authenticate the revision; archive and hash retrieved sources; rerun the targeted/full suites; independently evaluate `A nu`, rational mass arithmetic, and `Sum(nu Delta_f H°)`; rerun `ATK-WAT-R01`–`R09`; compare a runtime-excluded canonical scientific result with a checked golden. Present expected state is the five unsafe acceptances above, so freeze remains blocked.

**Vishnu:** **BLOCKED/not enforced**; `verify()` always returns `passed=False` because rules are unimplemented. This document is skeptic judgment, not a Vishnu pass. **Mahesh:** the scaffold returns `ALLOW_SIMULATION` only because physical execution is disabled; it performs no implemented hazard/legal/misuse review. No physical progression is authorized. Phase 1 remains open.

**Final status: PROVISIONAL skeptic retry completed; current water contract freeze rejected.**


---

## Result 3 — Metrology/Verification Reproducibility Reviewer

# Metrology/Verification reproducibility review — cycle 5 retry

**Identity:** `team_id=metrology_verification`; `role=reproducibility_reviewer`; `task_id=phase1-initial/metrology_verification::reproducibility_reviewer`. Review performed 2026-09-10 UTC, read-only except this report. The earlier interrupted runtime returned no terminal result or saved report and is **not counted**. Supplied revision contexts are main `9a6265a503dcaf2e56298927355859e9e8aa6b9c` and operations `24b2115d1fed5ad1e04c01524fb18a0a7f34f27e`.

## Decision

The standalone water ledger is **PASS** for deterministic transcription/arithmetic within its narrow stated model. Artifact reproducibility is **CONDITIONAL**. Live Council runtime, the first-benchmark integration gate, Vishnu, Mahesh as an enforced gate, and freeze are **FAIL**. Project Om is registry/planning ready, not execution-runtime ready. This review is independent from scientific acceptance: the existing chemistry skeptic's critical objections remain open.

| Evidence/gate | Verdict | Measured basis |
|---|---|---|
| Numerical ledger `CLM-MR-001` | **PASS (narrow)** | Independent exact-fraction reconstruction and isolated evaluator agree: atoms balance; input `18.01528 g`, water `18.0153 g`, residual `+0.00002 g`; `Delta H_system=-285.830 kJ`, `Q_surroundings=+285.830 kJ`. |
| Artifact evidence `CLM-MR-002` | **CONDITIONAL** | Manifest and golden exist and match locally, but source bytes, authenticated revision, claim/source IDs, strict schema, dependency lock and runtime-invariant asserted golden are absent. |
| Runtime evidence `CLM-MR-003` | **FAIL** | Status reports 13 teams/104 logical roles but `runtime_scope=planning_and_registry`, backend false, workers started 0, execution health false; solver registry is empty. |
| First benchmark gate | **FAIL** | Standalone accounting passes; Brahma has no water adapter/pathway/resource integration and the composition/device contract is unenforced. |
| Vishnu | **FAIL** | `verify()` always returns `passed=False` and “rules ... not yet implemented”; not wired to acceptance. |
| Mahesh | **FAIL as a gate** | Scaffold returns `ALLOW_SIMULATION` for every plan; it performs no hazard/legal/misuse assessment and is not wired to acceptance. Computational-only scope remains permissible; no physical work is approved. |
| Freeze / Phase 1 | **FAIL / IN PROGRESS** | Critical contradictions `CTR-MR-001`–`005` remain open. |

## Pinned acceptance reconstruction and source transcription

`ASM-MR-001`: existing `1 mol H2(g) + 0.5 mol O2(g) -> 1 mol H2O(l)`, all endpoints at `298.15 K`, standard pressure `1 bar`; conversion is stipulated, not predicted. `ASM-MR-002`: constant pressure, only pV work, heat positive into the reacting system. `ASM-MR-003`: conventional rounded formula masses; isotope composition must remain `UNRESOLVED`; no actual device; minimum electricity and upstream energy must remain null.

Authoritative records independently accessed 2026-09-10 transcribe correctly: [NIST H2O(l)](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2) gives formula `H2O`, molecular weight `18.0153`, and `Delta_f H degree(l)=-285.830 +/-0.040 kJ/mol`; [H2](https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740) gives `2.01588`; [O2](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447) gives `31.9988`; [H2O(g)](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=1) gives the phase comparator `-241.826 +/-0.040 kJ/mol`. These are evaluated reference records, not a new measurement or independent experimental replication.

Acceptance criteria are: exact H/O atom balance; `abs(mass residual) <= 0.0001 g`; enthalpy arithmetic error `<=0.000001 kJ`; exact pinned T, p, phases, source values/units and sign convention; adequate finite inventory; isotope explicitly unresolved; and device/electric/upstream claims null. Only the first seven machine-represented checks are enforced. Reactant phases, isotope and actual-device state are absent from the manifest; contradictory extras are ignored.

Uncertainty is separated: the NIST `+/-0.040 kJ/mol` coverage/covariance are not established from the inspected page; the `1e-6 kJ` tolerance is a regression tolerance, not physical uncertainty. Their ratio is 40,000. Decimal/Fraction rounding is numerical; isotope/sample composition, real-process boundaries, Gibbs work, kinetics, efficiency, purity, equipment and upstream energy are epistemic/model unknowns.

## Hashes and clean-third-party reproduction

The supplied directory has no `.git`; `git rev-parse` failed, and public commit/API opens did not authenticate either supplied SHA in this review. Exact-main CI success (run `34462432778`, head `9a6265a...`) and unchanged full-suite evidence `41/41` are reused from the supplied prior evidence as authorized, not re-described as a new run. The operations-head claim is 12 completed/92 queued/0 running/0 failed; the local main export is demonstrably older at 0/104, so it cannot independently verify head `24b2115...`.

Relevant SHA-256 values: manifest file `00e592e3e846cbf4682838bd244e9301fc77abc812504b5f8ad1a56b344f122f`; evaluator `b8c2cfea3edf055d1b5ddc22f7d7b2988de1ebde3ea3d76ec25b7344f28f5f55`; golden file/fresh bytes `794304050d5670a5733e35597605799c246e7dae57a53f873760311b59687682`; test file `45d130a07ccd544cca177be1069ec759b4ad0b505c986851e4d74afef00225b1`; canonical manifest binding `72851c73a300ddb3e275862f6a208088c3650368739feff72e610e2b4725e70a`. No retrieved-source content hashes exist.

Commands actually run:

```text
PYTHONDONTWRITEBYTECODE=1 python -m unittest tests.test_water_reference -v
# Python 3.12.14; Ran 10 tests in 0.111s — OK

# Copy only evaluator, manifest and golden into a new /tmp namespace-package tree, then:
env -i PATH="$PATH" HOME=/tmp LANG=C.UTF-8 PYTHONDONTWRITEBYTECODE=1 python -m src.simulation.water_reference > fresh.json
# exit 0; raw_json_equal=True; science_equal_without_runtime=True; fresh SHA and manifest binding as above
```

An initial bundle command incorrectly tried to copy nonexistent `src/__init__.py` and stopped at `cp`; it produced no evaluation and is excluded. The corrected clean bundle was `/tmp/om-repro-retry.rVApti`. The raw golden matches only because both use Python 3.12.14: `platform.python_version()` is embedded, and tests never compare the checked golden. An evaluator-free `fractions.Fraction` path produced `m_in=225191/12500`, residual `1/50000 g`, `Delta H=-28583/100 kJ`, zero atom residuals, and both tolerances passed.

## Mutation/failure matrix

Each case deep-copied the pinned manifest and called `evaluate()` under `PYTHONDONTWRITEBYTECODE=1`.

| ID | Mutation | Actual |
|---|---|---|
| M01/M02 | liquid enthalpy -> `-241.826` / `-285830` | REJECT / REJECT |
| M03 | reverse heat-sign assumption | REJECT |
| M04/M05/M06 | product gas / 300 K / 1.01325 bar | REJECT / REJECT / REJECT |
| M07/M08 | H2 `0.99 mol` / float target `1.0` | REJECT / REJECT |
| M09 | add conflicting isotope `2H/18O` | **ACCEPT** |
| M10 | add H2 liquid/O2 solid reactant phases | **ACCEPT** |
| M11 | add chlorine source species | **ACCEPT** |
| M12 | add actual device `electrolyzer-v1` | **ACCEPT** |
| M13 | add electric `42 kJ` and upstream `99 kJ` claims | **ACCEPT**; emitted outputs still null |
| M14/M15 | fabricated water URL / changed access date | REJECT / REJECT |

Fail closed is adequate for pinned scalar transcription but not object closure. Separately, two starts from the same stale operations manifest both succeeded (`run-a`, `run-b`), and completion with `code_revision="unknown"`, `sources=["placeholder"]` was accepted. A JSON event is therefore not proof of execution or reproducibility.

## Contradictions, falsification and next gate

- `CTR-MR-001 OPEN/CRITICAL`: permissive extra properties admit contradictory chemistry and resource claims.
- `CTR-MR-002 OPEN/HIGH`: URL/value pins lack archived bytes/content digests, stable source/claim IDs and authenticated code revision.
- `CTR-MR-003 OPEN/HIGH`: golden is unasserted and raw output is runtime-coupled; ranged dependencies are unlocked.
- `CTR-MR-004 OPEN/CRITICAL`: stale-state double-start and placeholder provenance remain accepted.
- `CTR-MR-005 OPEN/CRITICAL`: no Brahma integration or enforced Vishnu/Mahesh decision path.

`DSN-MR-001`: numerical acceptance is retained; I dissent from calling it a source-pinned, process-feasible, integrated or freeze-ready benchmark. Falsify the narrow numerical claim with a source transcription error, nonzero atom residual, mass residual above `0.0001 g`, enthalpy error above `1e-6 kJ`, or independent runtime-invariant payload mismatch. Falsify readiness by any accepted contradictory metadata, missing content/revision binding, duplicate stale transition, placeholder provenance, absent runtime invocation/output, or bypassed gate. Freeze requires strict closed schemas with explicit `g/g/l`, isotope/device/null-energy fields, archived source hashes and stable IDs, authenticated revision plus locked environment, a runtime-excluded golden asserted in CI, transactional lifecycle storage, Brahma water integration, and executable Vishnu/Mahesh passes after skeptic reconciliation.

