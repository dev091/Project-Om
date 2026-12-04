# Metrology/Verification synthesis — first one-mole water benchmark

## Identity, scope and terminal decision

- `team_id`: `metrology_verification`
- `role`: `synthesizer`
- `task_id`: `phase1-initial/metrology_verification::synthesizer`
- `run_id`: `20260911T150349Z-metrology-synthesis`
- execution reference: `/root/metrology_synth_c31`
- scope: independent synthesis and focused digital validation only; no network retrieval, package install, full repository gate, HIL, sample, instrument, calibration or physical action
- supplied PR head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- supplied main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- local revision status: **not authenticated**; `Project-Om` has no `.git`, so both SHAs remain supplied context

The narrow deterministic water ledger is **PASS** as local analytical/software evidence. Benchmark contract freeze is **REJECT**. Phase 1 progression is **REJECT**. Physical progression is **REJECT**. The frozen-candidate contract in this directory is explicitly a **proposal until integrated**, not an operative Project Om contract.

Completion of this bounded synthesis makes the Metrology/Verification initial role set **8/8 terminal**. It does **not** freeze the benchmark, complete Phase 1, certify Council continuous-runtime readiness, or provide physical evidence.

## Seven predecessor results synthesized

The terminal predecessor set is: Cycle 4 principal investigator; Cycle 5 reproducibility reviewer retry; Cycle 27 theorist; Cycle 28 computational scientist; Cycle 29 experimentalist; Cycle 30 literature reviewer; and Cycle 30 skeptic/red team. The earlier interrupted reproducibility attempt produced no terminal artifact and remains excluded.

All locally available predecessor `SHA256SUMS` records relied upon were reverified: **25/25 entries match** across Cycle 27 (4), Cycle 28 (5), Cycle 29 (5), Cycle 30 literature (5), and Cycle 30 skeptic (6). The Cycle 4 and Cycle 5 reports have no adjacent local `SHA256SUMS`; their content is readable but lacks that integrity layer. This access/integrity gap is preserved rather than reconstructed. Cycle 30's public retrieval of the immutable prior GitHub artifact returned 404; root separately reported authenticated access, but those remote bytes are not included here.

## Decision tiers

| Tier | Decision | Exact meaning |
|---|---|---|
| Narrow analytical ledger | **PASS** | The pinned transcription, atom balance, Decimal/Fraction arithmetic, closed current water manifest behavior and stored golden reproduction are suitable as a regression oracle for the bound local files. |
| Benchmark contract freeze | **REJECT** | The Cycle 30 matrix remains 32 criteria: **15 PASS, 6 PARTIAL, 11 FAIL**; all criteria are freeze-required and **17 are not PASS**. Source bytes, exact Git/environment binding, complete uncertainty/covariance, conformity rule, fail-closed production validation, Vishnu, green full gate and Brahma integration remain open. |
| Phase 1 progression | **REJECT** | `validation/phase1-status.md` remains `IN PROGRESS`; the first benchmark is not reproducible from an integrated frozen manifest and the exact-head repository gate is not green. |
| Physical progression | **REJECT** | No physical measurement exists; actual Mahesh permits simulation only. No sample/device/instrument/calibration/actuation evidence is present. |

The 15 narrow/matrix PASS findings do not outweigh the 17 freeze-required non-PASS findings. Freeze is conjunctive and fail-closed: any required non-PASS is sufficient to reject. The skeptic result is decisive corroboration: **30 cases**, comprising 4 expected-accept/observed-accept, 8 expected-reject/observed-reject, and **18 expected-reject/observed-accept unsafe accepts** in the detached candidate path. This does not invalidate the closed current water evaluator's narrow arithmetic; it invalidates promotion through the proposed broader validator.

## Exact one-mole analytical reference

Pinned scope: `H2(g) + 0.5 O2(g) -> H2O(l)`, extent `1 mol`, `298.15 K`, `1 bar`, constant pressure/only pV work, heat positive into the reacting system. Feedstock and complete conversion are stipulated, not predicted.

| Quantity | Value | Unit | Class / disposition |
|---|---:|---|---|
| H atom residual | 0 | atom count per reaction extent | local arithmetic/software |
| O atom residual | 0 | atom count per reaction extent | local arithmetic/software |
| H2 input | 1 | mol | stipulated input |
| O2 input | 0.5 | mol | stipulated input |
| H2O endpoint | 1 | mol | stipulated analytical endpoint |
| Total input mass | 18.01528 | g | local arithmetic from evaluated conventional molar masses |
| Product formula mass | 18.0153 | g | local arithmetic from evaluated conventional molar mass |
| Rounding residual | +0.00002 | g | local arithmetic; separately rounded formula masses |
| System enthalpy | -285.830 | kJ | local arithmetic using evaluated reference value |
| Heat into surroundings | +285.830 | kJ | local sign conversion |
| Displayed reference interval | ±0.040 | kJ/mol | evaluated reference datum; coverage not established |
| Minimum electricity | `null` | kJ | unknown; no process model |
| Upstream/process energy | `null` | kJ | unknown; no process model |
| Isotope/sample composition | `UNRESOLVED` | — | must not be inferred from conventional formula mass |

Narrow regression criteria are exact H/O balance; absolute mass residual at most `0.0001 g`; enthalpy arithmetic error at most `0.000001 kJ`; exact pinned reaction, extent, T, p, phase, units and sign; finite adequate inventory; isotope explicitly unresolved; and actual-device/electric/upstream claims absent. The mass and enthalpy thresholds are software regression tolerances, not physical uncertainties, specifications or guard bands.

## Normative evidence classes and grades

1. **Evaluated reference data — grade A-/authoritative evaluated source.** NIST SRD 69 supports the transcribed H2O(l) value/phase/molar mass and H2/O2 conventional molar masses. It is not a local measurement and the displayed `±0.040 kJ/mol` does not expose enough information here to assign a standard uncertainty, coverage probability or covariance.
2. **Historical measurement — grade B/primary historical experiment.** The 1931 NBS calorimetry supports reaction sign, liquid phase and approximately 285.9 kJ/mol scale in its historical conditions. It is neither the exact modern evaluated value nor a Project Om replication.
3. **Local arithmetic/software — grade C/local directly observed computation.** Independent exact arithmetic and byte-equal local replay support only deterministic behavior for the bound input/evaluator/golden bytes.
4. **Model/simulation — absent.** No quantum, kinetic, dynamic, thermodynamic process or device solver was executed. The analytical ledger must not be called simulation validation.
5. **Physical measurement — absent.** No sample, batch, custody, instrument, configuration, firmware, calibration chain, repeatability/reproducibility series or actual-device output exists.

No new source was added. Source identities, access date `2026-09-11`, grades and limitations are reused from `cycle30/metrology_lit_c30/claim_source_ledger.json` and its report. External response bodies are not archived in this package, so their recorded response digests do not establish immutable source-byte binding.

## Readiness: configuration claims versus measured evidence

`agents/council.yaml` contains 13 teams and 8 standard roles, hence 104 logical role definitions. This is configuration. It is not evidence of 104 workers, continuous execution, scheduler uptime or scientific readiness.

The authoritative pre-cycle operations context supplied for this run is operations head `9e6b46b261b9cdd55a3a76a6ffd381acac9beeb6`, state blob `cf99ca5f20da4092829ccd764560c8c720ad4749`, and **87 completed, 14 queued, 3 failed, 0 running**. The static local main state differs and is not treated as current operations truth. Bounded task-scoped executions, including this synthesis, are observed; no durable platform receipt available to this validator binds agent runtime, start/end, inputs/code and output digest, and no heartbeat/uptime evidence establishes continuous readiness. Once the root records this terminal result, the expected lifecycle counts are **88 completed, 13 queued, 3 failed, 0 running**; those post-close counts are an expectation, not an observation by this role.

Measured readiness is therefore:

- roster/planning readiness: **PASS**;
- bounded task execution capability: **PASS within observed task scope**;
- durable end-to-end receipt binding: **PARTIAL**;
- continuous Council runtime readiness / 104-worker claim: **NOT ESTABLISHED**;
- scientific promotion readiness: **REJECT**.

## Reproducibility, source/code/runtime binding and actual gates

The valid proposal fixture binds local manifest SHA-256 `a129fed4...`, evaluator `2f9ec424...`, golden `9eb47087...`, Vishnu `e801da08...`, and Mahesh `a41299c...`; focused validation rehashes the actual bytes. This is useful local software binding. It is not freeze-grade reproducibility because:

- the source response bodies are absent;
- local Git cannot authenticate the supplied PR/main revisions;
- there is no exact dependency lock or runtime image digest;
- the stored golden includes runtime identity in prior analysis and is not demonstrated as an invariant science payload asserted by integrated CI;
- the acceptance proposal is detached from Brahma and production CI.

The focused validator actually invokes the local implementations. Vishnu returns `passed=false` with `Verification rules are not yet implemented.` Mahesh returns `ALLOW_SIMULATION` with physical execution disabled. A self-declared gate field cannot override either result. The only Cycle 30 full repository gate, owned and run by the skeptic, discovered 80 tests: **79 passed and 1 import error** (`ModuleNotFoundError: No module named 'fastapi'`). This synthesis intentionally did not rerun the full gate.

## Uncertainty, covariance and conformity

The `±0.040 kJ/mol` evaluated-reference interval is kept verbatim in meaning: reported interval, coverage not established. It is **40,000 times** the `0.000001 kJ` arithmetic regression tolerance, but that ratio does not create a probability statement.

No complete GUM measurement model, Type A/B budget, distributions, degrees of freedom, sensitivity coefficients or material cross-input covariance exists. Therefore combined standard uncertainty and expanded uncertainty remain null. The proposal validator implements the linear recomputation `u_c² = cᵀUc`, requiring finite, symmetric, dimensionally interpretable positive-semidefinite covariance with diagonal terms matching squared component standard uncertainties; it also checks `U = k u_c`. Its focused self-test accepts a consistent example (`u_c=0.08`) and rejects an inconsistent declaration. This validates the checker mechanism, not the water uncertainty budget.

Conformity is `NOT_EVALUATED`. A future `CONFORMING` or `NONCONFORMING` decision must prospectively define intended use, specification interval, acceptance interval, guard band, coverage semantics, consumer risk and producer risk. Missing or materially unknown covariance fails closed. Current regression thresholds cannot be repurposed as a fitness-for-purpose specification.

## Assumptions, contradictions and dissent

Assumptions retained: existing H2/O2 feedstock; exact one-mole analytical endpoint; standard reference state; constant pressure/only pV work; conventional rounded formula masses; neutral species; unresolved isotopes; no bounded process-energy model. Unknown and not inferred: real conversion, kinetics, yield, purity, apparatus, efficiency, heat recovery, minimum electricity and upstream energy.

Open contradictions:

- byte-identical local output versus absent immutable source bytes, authenticated revision and locked runtime;
- arithmetic precision versus incomplete reference/measurement uncertainty and no conformity rule;
- declared digests versus missing bytes for sources, method inputs and calibration artifacts in prior candidate paths;
- mandatory Vishnu/Mahesh policy versus non-discriminating scaffolds and unbound self-declarations;
- early positive fixtures versus 18 later unsafe accepts;
- 104 logical definitions versus no evidence for 104 concurrent or continuous workers;
- standalone water ledger versus missing Brahma adapter, pathway and resource/energy integration.

Preserved dissent: deterministic equality is sufficient for a narrow software regression, but not for source immutability, metrological conformity, runtime readiness, Phase 1 completion or physical production. A purely computational benchmark need not fabricate physical calibration fields; it must explicitly mark physical measurement absent and still meet source/code/runtime binding, fail-closed semantics and uncertainty-aware decision requirements appropriate to its claim.

## Falsifiers and fail-closed conditions

Reject the narrow analytical PASS if any independent exact path changes an atom residual, pinned mass/enthalpy/sign quantity, unit, phase, state or endpoint, or if a bound-file digest/replay differs. Reject freeze on any nonfinite value, unknown unit, cross-class promotion, source digest without supplied matching bytes, unauthenticated revision, unlocked environment, unbound method/runtime, unsafe accept, incomplete material uncertainty/covariance, missing conformity rule, actual Vishnu failure, bypassed Mahesh scope, red exact-head gate or absent Brahma integration. Reject runtime readiness if configuration is substituted for a durable execution receipt or continuity evidence. Reject any isotope, electricity, upstream energy or physical claim until its bounded evidence record exists. Any one critical condition is sufficient; absence is not treated as a pass.

## Required next work

1. Integrate a single strict, closed record-class contract and semantic validator into Brahma/CI; include all 30 skeptic cases and require zero unsafe accepts.
2. Lawfully archive authoritative source bytes and bind their SHA-256/media type/locator/retrieval time; preserve unavailable/private artifacts explicitly.
3. Use an authenticated exact Git checkout; bind commit/tree, evaluator, manifest, method inputs, dependency lock, command, runtime/container and invariant science golden.
4. Define intended use. Either complete/justify immaterial uncertainty and covariance plus a prospective conformity rule, or retain `NOT_EVALUATED`.
5. Implement discriminating Vishnu rules and content/scope-sensitive Mahesh enforcement, invoke both on exact bound bytes, and make promotion depend on their actual results.
6. Integrate the water adapter, evidence ledger, pathway and resource/energy unknowns into Brahma; run the exact-head full repository gate once in the owner-controlled pinned environment.
7. Only after all freeze and Phase 1 gates pass should a separately authorized physical protocol be designed; no physical progression follows from this report.

## Focused validation outcome

The deterministic standard-library validator parses the contract, matrix and fixtures; verifies matrix counts; invokes actual Vishnu/Mahesh; verifies the valid conservative package; rejects 6/6 invalid examples; recomputes/checks covariance arithmetic; verifies 25/25 predecessor SHA entries; and confirms 13×8=104 configured logical roles. **10/10 focused checks pass, 0 fail; 0 physical actions.** This proves only the proposal's internal consistency within the checked local scope.
