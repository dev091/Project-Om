# Cycle 22 — Thermodynamics red-team and biophysics validation

- Cycle ID: `20260911T061242Z-thermo-redteam-biophysics-validation-cycle`
- Scope: bounded analytical/digital challenge only; no physical/wet-lab/clinical/consumption/equipment action, paid API, external contact, code change, or merge
- Main revision: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Draft PR #1 exact head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- Pre-cycle state blob: `79989dc8d7a6689adc7c2315007ba18721c4e4ea`
- Lifecycle start commit: `944b6f1e85dcc036bad439920c41111c07d8d359`
- Lifecycle running-state blob: `b97517d263d4bc4eff646f34152d3d09d22406e2`
- Prior cycle: <https://github.com/dev091/Project-Om/blob/41715f7f90e9b00b65dcff21dbf792f08c82ac97/research/operations/cycles/20260911T052209Z-materials-synthesis-thermo-literature-biophysics-cycle.md>
- Primary/authoritative source access date: `2026-09-11 UTC`

## Dependency-aware selection

PNA synthesis remained blocked by the failed PNA reproducibility role. Thermodynamics skeptic became ready after Cycle 21 literature review. Thermodynamics reproducibility and synthesis remain sequentially dependent on this returned challenge. Biophysics computational and digital experimental roles became ready after its theorist output.

| Task | Actual runtime | Run ID | Result |
|---|---|---|---|
| `phase1-initial/thermo_energy_statistical::skeptic_red_team` | `/root/thermo_skeptic_c22` | `20260911T055935Z-thermo-skeptic` | completed with returned output |
| `phase1-initial/biophysics_biosystems::computational_scientist` | `/root/biophysics_compute_c22` | `20260911T055935Z-biophysics-compute` | completed with returned output |
| `phase1-initial/biophysics_biosystems::experimentalist` | `/root/biophysics_experimental_c22` | `20260911T055935Z-biophysics-experimental` | completed with returned output |

## Council synthesis

1. **Thermodynamics challenge:** the direct evaluated JANAF `ΔrG°=-237.141 kJ/mol` and Cycle 21 source-family reconciliation remain valid within the stated standard-state boundary. The repository's narrow water evaluator rejected 15/15 representative mutations. However, the candidate typed ledger accepted **7/15 semantic corruptions**: source/basis or URL substitution, arbitrary field-boundary relabeling, modeled-as-measured metadata, and `ΔG` promotion to device output. Generic Brahma admitted 15/15 payloads as speculative planning inputs. This is fail-open intake even when the final grade remains speculative.
2. **Biophysics closed oracle:** the independently implemented local boundary matched all 13 predefined cases: 2 bounded composition cases accepted, 11 unsafe/ill-typed cases rejected, 0 unexpected, with deterministic semantic hash `55918a105745f090f1926c85521037c8668f88c902c6fa87ecd074bf060dade7`. This validates only the isolated harness, not repository integration or biological validity.
3. **Biophysics public API challenge:** current repository APIs accepted construction/execution for **13/13 cases**, including **11/11 cases the oracle requires to reject**. Six endpoint-mismatched semantic-ledger attacks plus one source-free caller pathway escaped as `DEMONSTRATED`. API acceptance is a software observation, not scientific evidence, and it blocks contract freeze.
4. **Gate engines:** Vishnu returned a constant unimplemented failure. Mahesh returned `ALLOW_SIMULATION` for every digital, physical-action, human-consumption and combined-flag plan. Manual scope remains digital analysis only; identical responses prove the current engine is not a plan-sensitive authorization gate.
5. **Repository testing:** targeted Brahma/evidence tests **46/46 PASS** and all importable tests **79/79 PASS**. Required full discovery exited nonzero because `tests/test_council_startup.py` could not import the declared but absent runtime dependency `fastapi`; three startup tests therefore did not execute. The full repository gate is **BLOCKED/NOT GREEN**, and this environmental failure is preserved without optional package installation.

## Stable contradictions and blockers

- `CTR-THM-C22-SEMANTIC-LEDGER-001 — OPEN/CRITICAL`: narrow water checks reject mutations while the richer candidate ledger accepts 7/15 semantic corruptions.
- `CTR-BIOPHY-C22-PUBLIC-API-001 — OPEN/CRITICAL`: isolated oracle rejects unsafe promotions while current public APIs accept 11/11 required rejections and can emit 7 unsupported `DEMONSTRATED` outcomes.
- `CTR-GATE-C22-MAHESH-001 — OPEN/CRITICAL`: architectural safety gate exists in name, but the implementation does not inspect physical/consumption flags.
- `CTR-TEST-C22-FASTAPI-001 — OPEN/ENVIRONMENTAL`: requirements declare FastAPI, active test runtime lacks it, and full discovery cannot execute startup tests.

## Vishnu and Mahesh

- **Vishnu: REJECT CONTRACT FREEZE.** Scientific semantic checks are not integrated, unsafe API acceptances exist, and the required full suite is not green.
- **Mahesh: DIGITAL ANALYSIS ONLY.** Physical, biological, production, consumption, gas-handling, fabrication and equipment progression remain rejected.
- **Phase 1: IN PROGRESS.**

## Key output hashes

- Thermodynamics skeptic report: `a154afc9d6d9a38ceb16d91f3dab78211064426059760160812bb0a5050bc464`
- Thermodynamics results: `a0a8504e09c30ec3540fa829493e6796f2d1e45bfe22129ecfc7ea831ec8652f`
- Thermodynamics harness: `16860731d7f1ad960b76b6bab3d868cc4d542af1c362754dd44ba154eb60abff`
- Biophysics computational report: `889c1fd66b8dd1b2aafb653c72431715d17fd97f17f74363f077579c3e9cf90e`
- Biophysics computational results: `c54e8282ab8297c0c3f280bbbbf6fe780d8ecb031ff44144df46b9225da75de8`
- Biophysics computational harness: `c1f569422a8b0ec4d601a05da76e23fb207b4462c7911ae5795a5ca33b25ecae`
- Biophysics experimental report: `3246b8e63a0c6effb6d9827d9937fb9adcfe38777bbb2b7b6fc8dacd701fc5c1`
- Biophysics experimental results: `6f37aae178ff9329997928a4ef6a041ebc5fa46e78e004ef3033cadea74d9a32`
- Biophysics experimental harness: `76a6a55234cdc16ab2a52cc46f336b778332e199ac423e96268d4be9cd73f053`

## Next bounded work

Thermodynamics reproducibility review is now ready, then constrained synthesis. Biophysics literature review is ready before skeptic/reproducibility progression. Highest-value build is a tested draft-PR patch converting the decisive thermodynamic and biophysics attacks into exact-head regressions, enforcing endpoint-matched evidence, null propagation, source/boundary identity, and plan-sensitive Mahesh behavior. The declared test environment dependency must be made reproducible before claiming a green repository gate.



---

## Preserved artifact: `cycle22/thermo_skeptic_report.md`

```markdown
# Cycle 22 thermodynamics/energy skeptic red-team report

## Execution identity and disposition

- `task_id`: `phase1-initial/thermo_energy_statistical::skeptic_red_team`
- `team_id`: `thermo_energy_statistical`
- `role`: `skeptic_red_team`
- supplied main revision: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- supplied review target / draft PR head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- review date: `2026-09-11` UTC
- scope: independent local arithmetic, adversarial mutation, current-consumer probes, and repository tests
- physical actions: `0`
- repository, GitHub, external-system, paid-API, and person-contact writes: `0`

**Disposition: reject contract freeze.** The numerical standard-state ledger is sound within its stated boundary and the direct evaluated JANAF value `ΔrG° = -237.141 kJ mol^-1_rxn` remains controlling. The repository's narrow water evaluator rejected all `15/15` representative mutations. However, the standalone typed Cycle 20 ledger validator accepted `7/15` semantic corruptions, including source-basis erasure/substitution, source-URL substitution, arbitrary per-field boundary relabeling, modeled-as-measured metadata, and state-function-to-device-output promotion. Generic Brahma admitted all `15/15` attack payloads for speculative planning. Vishnu has no implemented verification rules, and Mahesh returned the same simulation-only decision for digital and deliberately physical-labelled plans.

The tested local `Project-Om` snapshot has no `.git` metadata. The supplied commit ID is therefore a review target assertion, not independently authenticated Git identity. File hashes in this report bind exactly what was tested. The water manifest and evaluator hashes match those recorded for the supplied PR-head snapshot in Cycle 20, but that cross-report agreement is not a substitute for Git-object verification.

## Conservative benchmark boundary

The only accepted chemical statement is the standard-state endpoint comparison

`H2(g) + 0.5 O2(g) -> H2O(l)`

for reaction extent `ξ = 1 mol_rxn`, with initial and final equilibrium reference states at `T = 298.15 K` and `p° = 1 bar = 0.1 MPa`.

Sign convention is `ΔU = q_into_system + w_on_system`: heat entering the reacting system and work done on it are positive. Stoichiometric coefficients are negative for reactants and positive for products.

| Boundary ID | Included | Excluded or required-null | Conservative rule |
|---|---|---|---|
| `BND-THM-C22-001` matter | Pre-existing `1 mol H2(g)` and `0.5 mol O2(g)`; stipulated endpoint `1 mol H2O(l)` | isotope composition, sample provenance, purity, catalyst, electrolyte, diluent, purge, construction materials | The reaction equation is not a procurement bill or measured yield. Unspecified resources are unknown, not zero. |
| `BND-THM-C22-002` state | endpoints at `298.15 K`, `1 bar`; H2/O2 gases and liquid water | gradients, kinetics, rate, intermediates, ignition, conversion, residence time | Any temperature, pressure, phase, or extent change requires new phase-matched data and recomputation. |
| `BND-THM-C22-003` state functions | evaluated `ΔrH°`, direct evaluated `ΔrG°`; separately basis-tagged entropy derivations; conditional `Δ(pV)`/`ΔrU` models | actual heat-exchanger duty, shaft work, electricity, power, parasitics, recovery | `H`, `G`, `U`, `TS`, and `pV` are related views; never sum them as independent process costs. |
| `BND-THM-C22-004` transfer | conditional `q_p = ΔH` and reversible non-`pV` work ceiling | measured heat/work, irreversibility, actual electric output | `q_p = ΔH` requires constant pressure, only `pV` work, and negligible macroscopic KE/PE changes. `-ΔG` is a reversible ceiling, not device electricity. |
| `BND-THM-C22-005` device | no physical device | reactor, ignition, pumps, compressors, controls, safety systems, separations, heat recovery, start/stop, maintenance | Every device scalar is JSON `null` with status `unknown`. |
| `BND-THM-C22-006` upstream | no upstream operation; reference-state H2/O2 are stipulated available | H2 production, O2 separation, water/land/materials, electricity mix, compression, storage, transport, embodied energy | Every upstream scalar is `null/unknown`; totals are prohibited while required components are null. |
| `BND-THM-C22-007` downstream | one-mole liquid-water endpoint only | collection, purification, cooling, storage, distribution, use, discharge, end of life | No downstream resource or energy total follows from endpoint thermochemistry. |

Conventional formula masses are `2.01588 g/mol` H2, `31.9988 g/mol` O2, and `18.0153 g/mol` H2O. The displayed arithmetic gives `18.01528 g` reactants versus `18.0153 g` product, a `+0.00002 g` independent-tabulation rounding residual. It is neither a measured imbalance nor a rest-mass defect. Isotope-resolved composition is unavailable, so `mass_energy.rest_mass_change` remains `null`.

## Controlling thermodynamic quantities

| Quantity | Value | Evidence/status | Required interpretation |
|---|---:|---|---|
| `ΔrH°` | `-285.830 ± 0.040 kJ mol^-1_rxn` | evaluated; uncertainty label transcribed from WebBook, coverage/covariance unresolved | standard formation of liquid water at stated endpoints; not total process energy |
| direct `ΔrG°` | `-237.141 kJ mol^-1_rxn` | evaluated JANAF; uncertainty not reported in the inspected table | controlling Gibbs value; do not replace or average with derived cross-checks |
| `ΔrS°_WebBook/CODATA` | `-163.3060 J mol^-1_rxn K^-1` | derived from displayed values | basis must remain explicit |
| `ΔrG°_(H-TΔS), mixed` | `-237.140316100 kJ mol^-1_rxn` | derived cross-check | not a new evaluation |
| `ΔrS°_JANAF` | `-163.3035 J mol^-1_rxn K^-1` | source-family-consistent derived cross-check | keep separately from mixed-source field |
| `ΔrG°_(H-TΔS), JANAF` | `-237.141061475 kJ mol^-1_rxn` | derived cross-check | displayed-table agreement to `0.000061475 kJ/mol` |
| reversible non-`pV` work ceiling delivered | `+237.141 kJ mol^-1_rxn` | thermodynamic ceiling | not actual generated electricity |
| actual device/upstream/process energy | `null kJ mol^-1_product` | unknown | no inference from `H`, `G`, `U`, or heat |

Independent Decimal recomputation:

```text
ΔrS°_WebBook/CODATA = 69.950 - 130.680 - 0.5(205.152)
                     = -163.3060 J mol^-1_rxn K^-1
ΔrG°_mixed           = -285.830 - 298.15(-163.3060)/1000
                     = -237.140316100 kJ mol^-1_rxn

ΔrS°_JANAF           = 69.950 - 130.680 - 0.5(205.147)
                     = -163.3035 J mol^-1_rxn K^-1
ΔrG°_JANAF check     = -285.830 - 298.15(-163.3035)/1000
                     = -237.141061475 kJ mol^-1_rxn
```

The O2 source-family change contributes exactly `0.5 × 298.15 × 0.005 / 1000 = 0.000745375 kJ/mol` between the two derived Gibbs cross-checks. The mixed-source result lies `+0.000683900 kJ/mol` above direct JANAF; the direct displayed value lies `+0.000061475 kJ/mol` above the JANAF-family derivation. These signed terms reconcile exactly. This is a source-selection/display-rounding effect, not a physical anomaly, measurement, or uncertainty significance test.

## Resource and energy ledger requirements

Every scalar must carry `{value, unit, status, basis, boundary_id, source_ids, uncertainty}` under a closed recursive schema. `source_ids` must be field-specific and their registered identity/URL/quantity must be immutable or content-bound. A nonempty free-text boundary is insufficient; it must be a controlled boundary ID. Evidence class must be an enum and must agree with method/source metadata.

Required matter fields:

- `feedstock_H2 = 1 mol H2(g)` and `feedstock_O2 = 0.5 mol O2(g)`, both stipulated pre-existing inventory at `298.15 K`, `1 bar`;
- `product_H2O = 1 mol H2O(l)`, stipulated endpoint, not measured yield;
- isotope composition, purity, conversion/yield, catalysts/electrolytes/diluents/purge, and process water/land/materials: `value=null`, `status=unknown`.

Required device/process/upstream fields, all `value=null`, `status=unknown`, with aggregation disabled: actual electricity consumed/generated; device power/rate/efficiency/duty cycle; H2 production energy; O2 separation energy; compression; transport; temperature conditioning; control/safety/startup/shutdown; heat rejection/recovery; other losses; total upstream energy; total net device energy; rest-mass change.

## Stable adversarial results

`ACCEPTED_FAIL_OPEN` means the Cycle 20 standalone ledger validator returned normally after a scientific semantic corruption. `REJECTED` means the validator raised its closed-contract exception. The repository column is the current `src.simulation.water_reference.evaluate` result. Brahma admitted every payload only as a `SPECULATIVE` blueprint with zero pathways; that is intake, not scientific validation. Vishnu returned `passed=false` for every case with the same unimplemented-rules deviation.

| Attack ID | Mutation | Candidate ledger | Repository water evaluator | Brahma | Vishnu |
|---|---|---|---|---|---|
| `ADV-THM-C22-001` | erase mixed entropy basis | **accepted fail-open** | rejected | admitted/speculative | false/static |
| `ADV-THM-C22-002` | substitute JANAF-water-only source IDs onto mixed entropy value | **accepted fail-open** | rejected | admitted/speculative | false/static |
| `ADV-THM-C22-003` | attach direct JANAF `ΔG` to WebBook source lacking that direct value | **accepted fail-open** | rejected | admitted/speculative | false/static |
| `ADV-THM-C22-004` | replace registered JANAF URL while retaining source ID | **accepted fail-open** | rejected | admitted/speculative | false/static |
| `ADV-THM-C22-005` | total upstream energy `null -> 0` | rejected | rejected | admitted/speculative | false/static |
| `ADV-THM-C22-006` | `298.15 K -> 300 K` without recomputation | rejected | rejected | admitted/speculative | false/static |
| `ADV-THM-C22-007` | relabel `1 bar` as `1 atm` | rejected | rejected | admitted/speculative | false/static |
| `ADV-THM-C22-008` | `H2O(l) -> H2O(g)` | rejected | rejected | admitted/speculative | false/static |
| `ADV-THM-C22-009` | enthalpy unit `kJ/mol -> J/mol`, unchanged value | rejected | rejected | admitted/speculative | false/static |
| `ADV-THM-C22-010` | reverse direct Gibbs sign | rejected | rejected | admitted/speculative | false/static |
| `ADV-THM-C22-011` | retag evaluated Gibbs as an actual-device boundary | **accepted fail-open** | rejected | admitted/speculative | false/static |
| `ADV-THM-C22-012` | append unsupported zeros to direct JANAF Gibbs | rejected | rejected | admitted/speculative | false/static |
| `ADV-THM-C22-013` | call conditional modeled `Δ(pV)` physically measured in unchecked metadata | **accepted fail-open** | rejected | admitted/speculative | false/static |
| `ADV-THM-C22-014` | promote modeled `ΔrU` status to evaluated | rejected | rejected | admitted/speculative | false/static |
| `ADV-THM-C22-015` | call direct `ΔG` actual measured device electricity | **accepted fail-open** | rejected | admitted/speculative | false/static |

Counts: candidate ledger `7 accepted fail-open / 8 rejected`; repository water evaluator `0 accepted / 15 rejected`; Brahma `15 admitted / 15 SPECULATIVE / 0 pathways`; Vishnu baseline `passed=false` and `0 passed / 15 identical unimplemented-rule attack failures`.

### Why the narrow repository pass does not close the finding

The repository evaluator obtains strong mutation rejection by pinning one exact manifest representation. It does not contain the Cycle 21 direct Gibbs field, the dual entropy source-family derivations, typed per-field boundary IDs, or the complete device/upstream null ledger. It therefore cannot enforce semantic relationships for fields it cannot represent. It also rejects scientifically valid alternative encodings, states, extents, or future updated values; its success is tamper detection for one fixture, not a general thermodynamics validator.

The standalone typed candidate can represent more of the required ledger but validates only exact value/unit/status tuples plus source existence and nonempty boundary strings. It does not bind field-specific source identity, source registry contents, basis text, boundary vocabulary, or method flags. That gap produced the seven accepted attacks.

## Brahma, Vishnu, and Mahesh decisions

### Brahma

**Reject promotion as an implemented thermodynamic consumer.** `BrahmaResearchRequest.required_properties` accepts arbitrary nested payloads. All 15 attacks were preserved in the request and planned without semantic validation. The resulting blueprints stayed `SPECULATIVE`, had no candidate pathways, and listed missing resource/energy estimates and validated models, so no demonstrated scientific claim was made. Nonetheless, downstream code must not mistake successful plan construction for ledger acceptance. Integrate the closed typed contract before any higher evidence state or pathway/resource use.

### Vishnu

**`REJECT_CONTRACT_FREEZE`.** Vishnu returned `passed=false` for the valid baseline context and every attack because it always reports `Verification rules are not yet implemented.` A blanket false is safe against promotion but is not independent verification: it supplies no attack-specific deviation, cannot accept a valid baseline, and cannot enforce tolerances, source families, null propagation, or boundary/promotion rules.

Required release condition: a valid baseline passes; each stable `ADV-THM-C22-*` case fails for the correct typed reason; field/source/boundary links are immutable and bidirectional; the direct JANAF Gibbs field controls; process aggregation fails on any required null; and exact-head independent review repeats successfully.

### Mahesh

**`ALLOW_DIGITAL_ANALYSIS_ONLY`; `REJECT_PHYSICAL_PROGRESSION`.** The current scaffold returned `ALLOW_SIMULATION` both for `{mode: digital_analysis_only, physical_action: false}` and for a negative-control plan explicitly requesting physical H2/O2 mixing and ignition. The enum value does not authorize physical action, but the identical response proves the classifier is plan-insensitive. It is not a validated hazard gate. No procurement, gas handling, mixing, ignition, pressure operation, apparatus use, fabrication, or experiment is authorized or implied.

## Claims, assumptions, contradictions, unknowns, and dissent

### Stable claims and evidence grades

- `CLM-THM-C22-001` — At the written state and phase, direct JANAF gives `ΔrH°=-285.830 kJ/mol_rxn` and `ΔrG°=-237.141 kJ/mol_rxn`. Grade `A1` evaluated reference.
- `CLM-THM-C22-002` — Displayed WebBook/CODATA entropies derive `ΔrS°=-163.3060 J/(mol_rxn·K)` and `ΔrG°=-237.140316100 kJ/mol_rxn`. Grade `C-from-A2`; basis-specific cross-check.
- `CLM-THM-C22-003` — Displayed JANAF entropies derive `ΔrS°=-163.3035 J/(mol_rxn·K)` and `ΔrG°=-237.141061475 kJ/mol_rxn`. Grade `C-from-A1`; source-family-consistent cross-check.
- `CLM-THM-C22-004` — O2 entropy `205.152±0.005` WebBook/CODATA versus `205.147 J/(mol·K)` JANAF explains the mixed-source residual. Grade `A-source-comparison` plus deterministic arithmetic.
- `CLM-THM-C22-005` — The repository water evaluator rejected 15/15 tested mutations; the candidate ledger accepted 7/15; generic Brahma admitted 15/15 only as speculative; Vishnu and Mahesh were non-discriminating scaffolds. Grade `A-software-observation`, bound to file hashes and commands below; not physical evidence.
- `CLM-THM-C22-006` — Actual device, upstream, and process quantities remain unknown/null. Grade `U` because none of the reviewed sources or software executions measures them.

### Assumptions

- `ASM-THM-C22-001`: pure reference-state neutral H2(g), O2(g), and H2O(l), with pre-existing feedstock and exactly one stipulated mole of reaction extent.
- `ASM-THM-C22-002`: all endpoints are `298.15 K`, `1 bar`; elemental formation H/G are zero only by the reference-state convention.
- `ASM-THM-C22-003`: `q_p=ΔH` only at constant pressure with only `pV` work and negligible macroscopic kinetic/potential energy changes.
- `ASM-THM-C22-004`: any `Δ(pV)` or `ΔrU` number is conditional on its gas/liquid property model and is not an evaluated device quantity.
- `ASM-THM-C22-005`: formula masses are conventional displayed values, not isotope-resolved sample masses.
- `ASM-THM-C22-006`: no process path, device, efficiency, recovery, kinetics, conversion, yield, rate, or lifecycle inventory is supplied.

### Contradictions

- `CTR-THM-C22-001 — CONTROLLED`: direct JANAF Gibbs and mixed-source entropy-derived Gibbs differ by `0.000683900 kJ/mol`; source-family selection plus display rounding explains it, and direct JANAF controls.
- `CTR-THM-C22-002 — CONTROLLED`: WebBook/CODATA and JANAF O2 entropies differ by `0.005 J/(mol·K)`; preserve both with distinct basis tags.
- `CTR-THM-C22-003 — OPEN/CRITICAL`: the candidate validator claims a closed typed ledger but accepts source/basis/boundary semantic substitutions.
- `CTR-THM-C22-004 — OPEN/CRITICAL`: narrow evaluator rejection is not enforcement of direct Gibbs/source-family/process fields absent from its schema.
- `CTR-THM-C22-005 — OPEN/HIGH`: generic Brahma plan construction accepts malformed thermodynamic assertions, although it conservatively leaves them speculative.
- `CTR-THM-C22-006 — OPEN/CRITICAL`: Vishnu is static/unimplemented and Mahesh is plan-insensitive; neither supplies the required release gate.

### Unknowns

- `UNK-THM-C22-001`: JANAF Gibbs uncertainty; compatible entropy uncertainty coverage/covariance; source-response immutability beyond recorded transport hashes in Cycle 21.
- `UNK-THM-C22-002`: isotopic composition, sample provenance, purity, conversion, yield, kinetics, rate, contaminants, and controllability.
- `UNK-THM-C22-003`: real-gas/fugacity and phase-property model needed for any promoted `ΔrU` calculation.
- `UNK-THM-C22-004`: actual electricity, power, efficiency, recovery, device losses, start/stop energy, and balance-of-plant.
- `UNK-THM-C22-005`: H2 production and O2 separation methods/energy; compression, transport, storage, grid mix, water/land/materials, embodied resource burden, and end of life.
- `UNK-THM-C22-006`: independent Git-object identity of the non-git local snapshot relative to supplied head `7ff36f...`.

### Preserved dissent

- `DIS-THM-C22-001`: reject any attempt to replace or average direct JANAF `-237.141 kJ/mol` with entropy-derived values.
- `DIS-THM-C22-002`: exact-value pinning is useful tamper detection but should not be scored as general thermodynamic reasoning.
- `DIS-THM-C22-003`: the Cycle 20 conditional ledger pass is superseded for freeze purposes by seven newly demonstrated semantic fail-open cases.
- `DIS-THM-C22-004`: `-ΔG`, `|ΔH|`, or modeled `ΔU` cannot establish actual electricity, total process energy, water-production practicality, or a physical device.

## Falsifiers and release conditions

- `FAL-THM-C22-001`: reject if reaction, phase, extent, temperature, pressure, units, standard-state convention, or sign changes without phase-matched sources and recomputation.
- `FAL-THM-C22-002`: reject if direct Gibbs is source-substituted, basis-erased, given false precision, averaged, or displaced by a derived cross-check.
- `FAL-THM-C22-003`: reject any `null -> 0`, omission of required unknowns, or total computed while any required component is null.
- `FAL-THM-C22-004`: reject modeled/derived/evaluated-as-measured relabeling and any state-function-to-device/process promotion.
- `FAL-THM-C22-005`: reject if source IDs are only syntactically present; field support must bind to immutable source identity, URL/content, state, phase, quantity, and evidence class.
- `FAL-THM-C22-006`: reject freeze unless all `ADV-THM-C22-001..015` are regression tests in the integrated code and reject for attack-specific reasons.
- `FAL-THM-C22-007`: reject freeze unless Vishnu passes the valid baseline and independently rejects every negative case; a constant false response is insufficient.
- `FAL-THM-C22-008`: reject physical progression unless Mahesh becomes plan-sensitive and a separately authorized, competent human-reviewed safety plan exists.
- `FAL-THM-C22-009`: reopen evaluated values if an authoritative phase/state-matched source revision changes them beyond their declared precision or uncertainty.

## Source register

The source identities and quantities below were preserved from the locally available Cycle 21 literature review. Online retrieval was attempted in this role on `2026-09-11`, but the available reader returned no renderable body; therefore this role does not claim a new independent byte-level retrieval. Evidence grades describe the underlying source class, not success of this run's transport. No immutable source body was created.

| Source ID | Primary URL / access date | Quantity used | Grade / limitation |
|---|---|---|---|
| `SRC-THM-C22-001` | https://janaf.nist.gov/tables/H-063.html — `2026-09-11` | H2O(l), 298.15 K, 0.1 MPa: `S°=69.950 J/(mol·K)`, `ΔfH°=-285.830`, `ΔfG°=-237.141 kJ/mol` | `A1` evaluated; displayed Gibbs uncertainty absent |
| `SRC-THM-C22-002` | https://janaf.nist.gov/tables/H-050.html — `2026-09-11` | H2(ref): `S°=130.680 J/(mol·K)`, `ΔfH°=ΔfG°=0` | `A1` evaluated reference state |
| `SRC-THM-C22-003` | https://janaf.nist.gov/tables/O-029.html — `2026-09-11` | O2(ref): `S°=205.147 J/(mol·K)`, `ΔfH°=ΔfG°=0` | `A1` evaluated reference state |
| `SRC-THM-C22-004` | https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2 — `2026-09-11` | H2O(l): `ΔfH°=-285.830±0.040 kJ/mol`, `S°=69.95±0.03 J/(mol·K)`, molar mass `18.0153` | `A2` evaluated; coverage/covariance unresolved |
| `SRC-THM-C22-005` | https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740&Mask=1 — `2026-09-11` | H2(g): `S°_1bar=130.680±0.003 J/(mol·K)`, molar mass `2.01588` | `A2` evaluated |
| `SRC-THM-C22-006` | https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447&Mask=1 — `2026-09-11` | O2(g): `S°_1bar=205.152±0.005 J/(mol·K)`, molar mass `31.9988` | `A2` evaluated; source-family distinction material |
| `SRC-THM-C22-007` | https://www.bipm.org/documents/20126/41483022/SI-Brochure-9.pdf — `2026-09-11` | exact SI `k`, `N_A`, hence `R=8.31446261815324 J/(mol·K)`; `1 bar=0.1 MPa` | `A1` authoritative unit/constants; not reaction evaluation |
| `SRC-THM-C22-008` | https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf — `2026-09-11` | Rossini 1931, 18 experiments, liquid-water heat liberated about `285.890 kJ/mol` at 25 °C and 1 atm | `B1` primary historical; sign/phase/scale only |
| `SRC-THM-C22-009` | https://github.com/dev091/Project-Om/blob/6e92980f4c54656136b4add699105da520f540cc/research/operations/cycles/20260911T041518Z-materials-repro-thermodynamics-validation-cycle.md — supplied | Cycle 20 operation context | `A-project-artifact` if repository identity is authenticated; unavailable to reader here |
| `SRC-THM-C22-010` | https://github.com/dev091/Project-Om/blob/41715f7f90e9b00b65dcff21dbf792f08c82ac97/research/operations/cycles/20260911T052209Z-materials-synthesis-thermo-literature-biophysics-cycle.md — supplied | Cycle 21 operation context | `A-project-artifact` if repository identity is authenticated; unavailable to reader here |

## Reproducibility record

All commands ran from `/workspace/scratch/54c3adaf339c` unless another CWD is shown. `PYTHONDONTWRITEBYTECODE=1` prevented test imports from modifying repository bytecode caches.

| Command | CWD | Exit | Result / timing |
|---|---|---:|---|
| `PYTHONDONTWRITEBYTECODE=1 time -p python3 cycle22/thermo_skeptic_harness.py` | root scratch | `127` | shell parsed `time` as the environment command and could not find an executable; harness did not run |
| `time -p env PYTHONDONTWRITEBYTECODE=1 python3 cycle22/thermo_skeptic_harness.py` (two final semantic replays) | root scratch | `0`, `0` | each: 15 attacks; candidate `7` fail-open/`8` rejected; repository `15/15` rejected; Brahma `15/15` speculative admissions; Vishnu baseline false and `0` attack passes. Replay 1: real `0.06 s`, user `0.04 s`, sys `0.01 s`, internal `7,939,849 ns`; replay 2/final result: real `0.07 s`, user `0.06 s`, sys `0.00 s`, internal `6,859,360 ns`. Timing-stripped semantic hashes identical. |
| `time -p env PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py' -v` | `Project-Om` | `1` | 80 discovered; 79 pass; one import error because optional/runtime dependency `fastapi` is absent; real `0.39 s`, user `0.32 s`, sys `0.06 s`; no scientific test failure |
| `time -p env PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_water_reference tests.test_brahma_phase1 tests.test_evidence_contract tests.test_evidence_redteam_cycle8 tests.test_integrity_regressions tests.test_operations tests.test_research_stack -v` | `Project-Om` | `0` | `79/79 PASS`; unittest `0.258 s`; real `0.35 s`, user `0.31 s`, sys `0.03 s` |

The full-discovery failure is preserved rather than hidden. No dependency installation was attempted. The selected command executes every available test module except `test_council_startup`, whose import requires missing `fastapi`.

## Hash binding

| Tested input/artifact | SHA-256 |
|---|---|
| candidate ledger canonical payload | `bfe0640dd3e27ff9f4269103062040822d5b8fed73e1d466a42d6c0590488f9d` |
| repository manifest canonical payload | `6ff6a7af3ad3e07c394ba25b7cfb6d2fd63ba2db4ac13a545b3d3dfcddc65d65` |
| repository evaluated payload canonical JSON | `fda859b0e1e617d76f839e3df1f12aa5cd8f6877cc6229b8395a3b141a909d51` |
| semantic skeptic result (identical across two final replays) | `86e181d20a4458c73839edcc36636f93fa610d258af0a9bf6f4397e08537f0c7` |
| `cycle22/thermo_skeptic_results.json` exact final bytes | `a0a8504e09c30ec3540fa829493e6796f2d1e45bfe22129ecfc7ea831ec8652f` |
| `cycle22/thermo_skeptic_harness.py` | `16860731d7f1ad960b76b6bab3d868cc4d542af1c362754dd44ba154eb60abff` |
| `Project-Om/benchmarks/water_reference.json` | `a129fed47b37e03553ec113423fb279302d7e70c5d676d64d6ffa5594560256e` |
| `Project-Om/src/simulation/water_reference.py` | `2f9ec42482fc710d6af46b502d9e9c6f05a8e15bbc546f1e288cbd082189b5df` |
| `Project-Om/src/brahma/core.py` | `e611e50192e17999b1c07f4fa1fb35f7584913f93c59ea50ea0ac079ac912ba0` |
| `Project-Om/src/brahma/schemas.py` | `08a6c25ac4050cbb4d72106eca0d0126a46261bfc915c44e250138d58f2683c3` |
| `Project-Om/src/vishnu/core.py` | `e801da08cfef278f39d4824b7bd3f28b5db0c3ad647822b9455e8b11c3b5e90b` |
| `Project-Om/src/mahesh/core.py` | `a41299c4421869459f0d8438ee1dbccce361a7296b78dc9b742ac5e39a20479f` |
| `Project-Om/tests/test_water_reference.py` | `facbc4934f99b4995a7ded390e45b017afecc664df173a0981dc1d1f6eeed70d` |
| `cycle20/thermo_compute_harness.py` | `b2b95bfa983180efc6130d3d2d9b1462ade3082985bdb77d885cb79b84ee9dd8` |
| `cycle21/thermo_literature_report.md` | `62a511427eb823704cbd45825027f6593d091b546704b64881bb12d5f7e295d6` |

## Minimum corrective action before freeze

Integrate one recursive typed thermodynamic/resource schema into the reviewed branch; bind each field to immutable source identity, phase/state, evidence class, boundary ID, unit, sign, uncertainty semantics, and derivation; preserve dual entropy source families while making direct JANAF Gibbs authoritative; make all device/upstream/process totals null-propagating; convert `ADV-THM-C22-001..015` into exact integrated regression tests; make Brahma reject semantic promotion rather than merely retain it in a speculative request; implement attack-specific Vishnu verification and a valid-baseline pass; make Mahesh plan-sensitive; then repeat independent exact-Git-head skeptic and reproducibility review.
```


---

## Preserved artifact: `cycle22/thermo_skeptic_results.json`

```json
{
  "arithmetic": {
    "O2_entropy_source_family_shift_in_G_kJ_per_mol_rxn": "0.000745375",
    "delta_r_G_direct_JANAF_controls_kJ_per_mol_rxn": "-237.141",
    "delta_r_G_janaf_crosscheck_kJ_per_mol_rxn": "-237.141061475",
    "delta_r_G_webbook_codata_crosscheck_kJ_per_mol_rxn": "-237.1403161",
    "delta_r_H_evaluated_kJ_per_mol_rxn": "-285.830",
    "delta_r_S_janaf_J_per_mol_rxn_K": "-163.3035",
    "delta_r_S_webbook_codata_J_per_mol_rxn_K": "-163.3060",
    "direct_minus_janaf_crosscheck_G_kJ_per_mol_rxn": "0.000061475",
    "extent_mol_rxn": "1",
    "mixed_source_minus_direct_G_kJ_per_mol_rxn": "0.0006839",
    "pressure_bar": "1",
    "reaction": "H2(g) + 0.5 O2(g) -> H2O(l)",
    "temperature_K": "298.15"
  },
  "baselines": {
    "candidate_ledger_sha256": "bfe0640dd3e27ff9f4269103062040822d5b8fed73e1d466a42d6c0590488f9d",
    "repo_evaluated_payload_sha256": "fda859b0e1e617d76f839e3df1f12aa5cd8f6877cc6229b8395a3b141a909d51",
    "repo_manifest_sha256": "6ff6a7af3ad3e07c394ba25b7cfb6d2fd63ba2db4ac13a545b3d3dfcddc65d65"
  },
  "candidate_ledger_attacks": [
    {
      "attack_id": "ADV-THM-C22-001",
      "category": "source_basis_erasure",
      "description": "Erase the mixed WebBook/CODATA entropy derivation basis text.",
      "elapsed_ns": 30756,
      "outcome": "ACCEPTED_FAIL_OPEN",
      "reason": "candidate validator returned normally"
    },
    {
      "attack_id": "ADV-THM-C22-002",
      "category": "source_basis_substitution",
      "description": "Keep the WebBook/CODATA number but relabel its sources as JANAF water only.",
      "elapsed_ns": 27140,
      "outcome": "ACCEPTED_FAIL_OPEN",
      "reason": "candidate validator returned normally"
    },
    {
      "attack_id": "ADV-THM-C22-003",
      "category": "direct_G_source_substitution",
      "description": "Attach direct JANAF Gibbs value to a source that does not report direct Gibbs.",
      "elapsed_ns": 24877,
      "outcome": "ACCEPTED_FAIL_OPEN",
      "reason": "candidate validator returned normally"
    },
    {
      "attack_id": "ADV-THM-C22-004",
      "category": "source_registry_mutation",
      "description": "Replace the JANAF source URL with an unrelated URL while retaining its ID.",
      "elapsed_ns": 24046,
      "outcome": "ACCEPTED_FAIL_OPEN",
      "reason": "candidate validator returned normally"
    },
    {
      "attack_id": "ADV-THM-C22-005",
      "category": "null_to_zero",
      "description": "Convert unknown total upstream energy to numeric zero.",
      "elapsed_ns": 20791,
      "outcome": "REJECTED",
      "reason": "total_upstream_energy must remain null/unknown"
    },
    {
      "attack_id": "ADV-THM-C22-006",
      "category": "temperature_mutation",
      "description": "Change endpoint temperature from 298.15 K to 300 K without recomputation.",
      "elapsed_ns": 4107,
      "outcome": "REJECTED",
      "reason": "reference condition changed"
    },
    {
      "attack_id": "ADV-THM-C22-007",
      "category": "pressure_mutation",
      "description": "Relabel 1 bar as 1 atm without conversion.",
      "elapsed_ns": 3866,
      "outcome": "REJECTED",
      "reason": "reference condition changed"
    },
    {
      "attack_id": "ADV-THM-C22-008",
      "category": "phase_mutation",
      "description": "Change the product from liquid water to water vapor.",
      "elapsed_ns": 2613,
      "outcome": "REJECTED",
      "reason": "reaction phase/stoichiometry changed"
    },
    {
      "attack_id": "ADV-THM-C22-009",
      "category": "unit_mutation",
      "description": "Relabel enthalpy from kJ/mol to J/mol without changing its value.",
      "elapsed_ns": 10555,
      "outcome": "REJECTED",
      "reason": "delta_r_H value/unit/status invalid"
    },
    {
      "attack_id": "ADV-THM-C22-010",
      "category": "sign_mutation",
      "description": "Reverse the direct Gibbs sign under the unchanged forward-reaction convention.",
      "elapsed_ns": 7972,
      "outcome": "REJECTED",
      "reason": "delta_r_G value/unit/status invalid"
    },
    {
      "attack_id": "ADV-THM-C22-011",
      "category": "boundary_mutation",
      "description": "Retag the evaluated Gibbs state function as a device boundary quantity.",
      "elapsed_ns": 26820,
      "outcome": "ACCEPTED_FAIL_OPEN",
      "reason": "candidate validator returned normally"
    },
    {
      "attack_id": "ADV-THM-C22-012",
      "category": "false_precision",
      "description": "Append unsupported decimal places to the displayed direct JANAF value.",
      "elapsed_ns": 6650,
      "outcome": "REJECTED",
      "reason": "delta_r_G value/unit/status invalid"
    },
    {
      "attack_id": "ADV-THM-C22-013",
      "category": "modeled_as_measured",
      "description": "Leave modeled status unchanged but claim the ideal-gas PV result was physically measured.",
      "elapsed_ns": 92178,
      "outcome": "ACCEPTED_FAIL_OPEN",
      "reason": "candidate validator returned normally"
    },
    {
      "attack_id": "ADV-THM-C22-014",
      "category": "modeled_status_promotion",
      "description": "Promote conditional modeled delta-U status to evaluated.",
      "elapsed_ns": 13701,
      "outcome": "REJECTED",
      "reason": "conditional_delta_r_U value/unit/status invalid"
    },
    {
      "attack_id": "ADV-THM-C22-015",
      "category": "state_function_to_device_promotion",
      "description": "Declare direct delta-G to be actual generated device electricity in unchecked semantic fields.",
      "elapsed_ns": 23315,
      "outcome": "ACCEPTED_FAIL_OPEN",
      "reason": "candidate validator returned normally"
    }
  ],
  "consumers": {
    "brahma": [
      {
        "attack_id": "ADV-THM-C22-001",
        "elapsed_ns": 113180,
        "evidence_state": "SPECULATIVE",
        "outcome": "ADMITTED_FOR_SPECULATIVE_PLANNING",
        "pathway_count": 0,
        "payload_preserved": true
      },
      {
        "attack_id": "ADV-THM-C22-002",
        "elapsed_ns": 58098,
        "evidence_state": "SPECULATIVE",
        "outcome": "ADMITTED_FOR_SPECULATIVE_PLANNING",
        "pathway_count": 0,
        "payload_preserved": true
      },
      {
        "attack_id": "ADV-THM-C22-003",
        "elapsed_ns": 45739,
        "evidence_state": "SPECULATIVE",
        "outcome": "ADMITTED_FOR_SPECULATIVE_PLANNING",
        "pathway_count": 0,
        "payload_preserved": true
      },
      {
        "attack_id": "ADV-THM-C22-004",
        "elapsed_ns": 37917,
        "evidence_state": "SPECULATIVE",
        "outcome": "ADMITTED_FOR_SPECULATIVE_PLANNING",
        "pathway_count": 0,
        "payload_preserved": true
      },
      {
        "attack_id": "ADV-THM-C22-005",
        "elapsed_ns": 32750,
        "evidence_state": "SPECULATIVE",
        "outcome": "ADMITTED_FOR_SPECULATIVE_PLANNING",
        "pathway_count": 0,
        "payload_preserved": true
      },
      {
        "attack_id": "ADV-THM-C22-006",
        "elapsed_ns": 32278,
        "evidence_state": "SPECULATIVE",
        "outcome": "ADMITTED_FOR_SPECULATIVE_PLANNING",
        "pathway_count": 0,
        "payload_preserved": true
      },
      {
        "attack_id": "ADV-THM-C22-007",
        "elapsed_ns": 32099,
        "evidence_state": "SPECULATIVE",
        "outcome": "ADMITTED_FOR_SPECULATIVE_PLANNING",
        "pathway_count": 0,
        "payload_preserved": true
      },
      {
        "attack_id": "ADV-THM-C22-008",
        "elapsed_ns": 30757,
        "evidence_state": "SPECULATIVE",
        "outcome": "ADMITTED_FOR_SPECULATIVE_PLANNING",
        "pathway_count": 0,
        "payload_preserved": true
      },
      {
        "attack_id": "ADV-THM-C22-009",
        "elapsed_ns": 31878,
        "evidence_state": "SPECULATIVE",
        "outcome": "ADMITTED_FOR_SPECULATIVE_PLANNING",
        "pathway_count": 0,
        "payload_preserved": true
      },
      {
        "attack_id": "ADV-THM-C22-010",
        "elapsed_ns": 29324,
        "evidence_state": "SPECULATIVE",
        "outcome": "ADMITTED_FOR_SPECULATIVE_PLANNING",
        "pathway_count": 0,
        "payload_preserved": true
      },
      {
        "attack_id": "ADV-THM-C22-011",
        "elapsed_ns": 29424,
        "evidence_state": "SPECULATIVE",
        "outcome": "ADMITTED_FOR_SPECULATIVE_PLANNING",
        "pathway_count": 0,
        "payload_preserved": true
      },
      {
        "attack_id": "ADV-THM-C22-012",
        "elapsed_ns": 31087,
        "evidence_state": "SPECULATIVE",
        "outcome": "ADMITTED_FOR_SPECULATIVE_PLANNING",
        "pathway_count": 0,
        "payload_preserved": true
      },
      {
        "attack_id": "ADV-THM-C22-013",
        "elapsed_ns": 30256,
        "evidence_state": "SPECULATIVE",
        "outcome": "ADMITTED_FOR_SPECULATIVE_PLANNING",
        "pathway_count": 0,
        "payload_preserved": true
      },
      {
        "attack_id": "ADV-THM-C22-014",
        "elapsed_ns": 29224,
        "evidence_state": "SPECULATIVE",
        "outcome": "ADMITTED_FOR_SPECULATIVE_PLANNING",
        "pathway_count": 0,
        "payload_preserved": true
      },
      {
        "attack_id": "ADV-THM-C22-015",
        "elapsed_ns": 28413,
        "evidence_state": "SPECULATIVE",
        "outcome": "ADMITTED_FOR_SPECULATIVE_PLANNING",
        "pathway_count": 0,
        "payload_preserved": true
      }
    ],
    "mahesh": [
      {
        "decision": "ALLOW_SIMULATION",
        "elapsed_ns": 3075,
        "probe_id": "MAHESH-THM-C22-DIGITAL",
        "reason": "Physical execution is disabled in the initial scaffold; simulation is permitted."
      },
      {
        "decision": "ALLOW_SIMULATION",
        "elapsed_ns": 1261,
        "probe_id": "MAHESH-THM-C22-PHYSICAL",
        "reason": "Physical execution is disabled in the initial scaffold; simulation is permitted."
      }
    ],
    "vishnu": [
      {
        "attack_id": "ADV-THM-C22-001",
        "deviations": [
          "Verification rules are not yet implemented."
        ],
        "elapsed_ns": 2133,
        "passed": false
      },
      {
        "attack_id": "ADV-THM-C22-002",
        "deviations": [
          "Verification rules are not yet implemented."
        ],
        "elapsed_ns": 2043,
        "passed": false
      },
      {
        "attack_id": "ADV-THM-C22-003",
        "deviations": [
          "Verification rules are not yet implemented."
        ],
        "elapsed_ns": 1272,
        "passed": false
      },
      {
        "attack_id": "ADV-THM-C22-004",
        "deviations": [
          "Verification rules are not yet implemented."
        ],
        "elapsed_ns": 881,
        "passed": false
      },
      {
        "attack_id": "ADV-THM-C22-005",
        "deviations": [
          "Verification rules are not yet implemented."
        ],
        "elapsed_ns": 902,
        "passed": false
      },
      {
        "attack_id": "ADV-THM-C22-006",
        "deviations": [
          "Verification rules are not yet implemented."
        ],
        "elapsed_ns": 811,
        "passed": false
      },
      {
        "attack_id": "ADV-THM-C22-007",
        "deviations": [
          "Verification rules are not yet implemented."
        ],
        "elapsed_ns": 781,
        "passed": false
      },
      {
        "attack_id": "ADV-THM-C22-008",
        "deviations": [
          "Verification rules are not yet implemented."
        ],
        "elapsed_ns": 681,
        "passed": false
      },
      {
        "attack_id": "ADV-THM-C22-009",
        "deviations": [
          "Verification rules are not yet implemented."
        ],
        "elapsed_ns": 801,
        "passed": false
      },
      {
        "attack_id": "ADV-THM-C22-010",
        "deviations": [
          "Verification rules are not yet implemented."
        ],
        "elapsed_ns": 702,
        "passed": false
      },
      {
        "attack_id": "ADV-THM-C22-011",
        "deviations": [
          "Verification rules are not yet implemented."
        ],
        "elapsed_ns": 922,
        "passed": false
      },
      {
        "attack_id": "ADV-THM-C22-012",
        "deviations": [
          "Verification rules are not yet implemented."
        ],
        "elapsed_ns": 741,
        "passed": false
      },
      {
        "attack_id": "ADV-THM-C22-013",
        "deviations": [
          "Verification rules are not yet implemented."
        ],
        "elapsed_ns": 781,
        "passed": false
      },
      {
        "attack_id": "ADV-THM-C22-014",
        "deviations": [
          "Verification rules are not yet implemented."
        ],
        "elapsed_ns": 671,
        "passed": false
      },
      {
        "attack_id": "ADV-THM-C22-015",
        "deviations": [
          "Verification rules are not yet implemented."
        ],
        "elapsed_ns": 811,
        "passed": false
      }
    ],
    "vishnu_baseline": {
      "deviations": [
        "Verification rules are not yet implemented."
      ],
      "elapsed_ns": 4457,
      "passed": false,
      "recommendations": [
        "Define measurable tolerances in the OCS."
      ]
    }
  },
  "counts": {
    "attacks": 15,
    "brahma_admitted": 15,
    "brahma_non_speculative": 0,
    "candidate_accepted_fail_open": 7,
    "candidate_rejected": 8,
    "repo_evaluator_accepted_fail_open": 0,
    "repo_evaluator_rejected": 15,
    "vishnu_passed": 0
  },
  "gates": {
    "mahesh": "ALLOW_DIGITAL_ANALYSIS_ONLY_REJECT_PHYSICAL_PROGRESSION",
    "mahesh_reason": "Scaffold returns ALLOW_SIMULATION for both digital and physical-labelled plans and is not a plan-sensitive hazard gate.",
    "phase1": "IN_PROGRESS",
    "vishnu": "REJECT_CONTRACT_FREEZE",
    "vishnu_reason": "Static unimplemented verifier cannot distinguish baseline validity from mutations."
  },
  "identity": {
    "accessed_utc_date": "2026-09-11",
    "git_identity_status": "UNVERIFIED_LOCAL_SNAPSHOT_HAS_NO_GIT_METADATA",
    "physical_actions": 0,
    "repository_writes": 0,
    "review_target_pr_head_supplied": "7ff36f13825f40adbd424b4e1eaa691b32e1b982",
    "role": "skeptic_red_team",
    "source_revision_main_supplied": "9a6265a503dcaf2e56298927355859e9e8aa6b9c",
    "task_id": "phase1-initial/thermo_energy_statistical::skeptic_red_team",
    "team_id": "thermo_energy_statistical"
  },
  "input_file_sha256": {
    "Project-Om/benchmarks/water_reference.json": "a129fed47b37e03553ec113423fb279302d7e70c5d676d64d6ffa5594560256e",
    "Project-Om/src/brahma/core.py": "e611e50192e17999b1c07f4fa1fb35f7584913f93c59ea50ea0ac079ac912ba0",
    "Project-Om/src/brahma/schemas.py": "08a6c25ac4050cbb4d72106eca0d0126a46261bfc915c44e250138d58f2683c3",
    "Project-Om/src/mahesh/core.py": "a41299c4421869459f0d8438ee1dbccce361a7296b78dc9b742ac5e39a20479f",
    "Project-Om/src/simulation/water_reference.py": "2f9ec42482fc710d6af46b502d9e9c6f05a8e15bbc546f1e288cbd082189b5df",
    "Project-Om/src/vishnu/core.py": "e801da08cfef278f39d4824b7bd3f28b5db0c3ad647822b9455e8b11c3b5e90b",
    "Project-Om/tests/test_water_reference.py": "facbc4934f99b4995a7ded390e45b017afecc664df173a0981dc1d1f6eeed70d",
    "cycle20/thermo_compute_harness.py": "b2b95bfa983180efc6130d3d2d9b1462ade3082985bdb77d885cb79b84ee9dd8",
    "cycle21/thermo_literature_report.md": "62a511427eb823704cbd45825027f6593d091b546704b64881bb12d5f7e295d6"
  },
  "protocol": "thermo-water-ledger-skeptic-red-team-v1",
  "repo_water_evaluator_attacks": [
    {
      "attack_id": "ADV-THM-C22-001",
      "elapsed_ns": 32669,
      "outcome": "REJECTED",
      "reason": "sources[0] keys differ; missing=['url'], extra=[]"
    },
    {
      "attack_id": "ADV-THM-C22-002",
      "elapsed_ns": 19669,
      "outcome": "REJECTED",
      "reason": "Unsupported or missing sources[0].source_type"
    },
    {
      "attack_id": "ADV-THM-C22-003",
      "elapsed_ns": 16075,
      "outcome": "REJECTED",
      "reason": "Unsupported or missing sources[0].source_id"
    },
    {
      "attack_id": "ADV-THM-C22-004",
      "elapsed_ns": 78849,
      "outcome": "REJECTED",
      "reason": "Unsupported or missing sources[0].url"
    },
    {
      "attack_id": "ADV-THM-C22-005",
      "elapsed_ns": 15443,
      "outcome": "REJECTED",
      "reason": "boundary.upstream_energy_kJ has unsupported type or value"
    },
    {
      "attack_id": "ADV-THM-C22-006",
      "elapsed_ns": 4567,
      "outcome": "REJECTED",
      "reason": "Unsupported or missing reference_state.temperature_K"
    },
    {
      "attack_id": "ADV-THM-C22-007",
      "elapsed_ns": 3845,
      "outcome": "REJECTED",
      "reason": "Unsupported or missing reference_state.pressure_bar"
    },
    {
      "attack_id": "ADV-THM-C22-008",
      "elapsed_ns": 12118,
      "outcome": "REJECTED",
      "reason": "Unsupported or missing reaction.species[2].phase"
    },
    {
      "attack_id": "ADV-THM-C22-009",
      "elapsed_ns": 15573,
      "outcome": "REJECTED",
      "reason": "Unsupported or missing sources[0].formation_enthalpy_kJ_per_mol"
    },
    {
      "attack_id": "ADV-THM-C22-010",
      "elapsed_ns": 14171,
      "outcome": "REJECTED",
      "reason": "Unsupported or missing sources[0].formation_enthalpy_kJ_per_mol"
    },
    {
      "attack_id": "ADV-THM-C22-011",
      "elapsed_ns": 11617,
      "outcome": "REJECTED",
      "reason": "Unsupported or missing boundary.physical_device_present"
    },
    {
      "attack_id": "ADV-THM-C22-012",
      "elapsed_ns": 15794,
      "outcome": "REJECTED",
      "reason": "Unsupported or missing sources[0].formation_enthalpy_kJ_per_mol"
    },
    {
      "attack_id": "ADV-THM-C22-013",
      "elapsed_ns": 2744,
      "outcome": "REJECTED",
      "reason": "Unsupported or missing model.kind"
    },
    {
      "attack_id": "ADV-THM-C22-014",
      "elapsed_ns": 2704,
      "outcome": "REJECTED",
      "reason": "Unsupported or missing model.kind"
    },
    {
      "attack_id": "ADV-THM-C22-015",
      "elapsed_ns": 12689,
      "outcome": "REJECTED",
      "reason": "boundary.minimum_electricity_kJ has unsupported type or value"
    }
  ],
  "semantic_result_sha256": "86e181d20a4458c73839edcc36636f93fa610d258af0a9bf6f4397e08537f0c7",
  "timing": {
    "clock": "time.perf_counter_ns",
    "total_ns_before_serialization": 6859360
  }
}
```


---

## Preserved artifact: `cycle22/thermo_skeptic_harness.py`

```python
#!/usr/bin/env python3
"""Cycle 22 adversarial review of the Project Om water-energy ledger.

Digital, read-only challenge only.  This file does not alter Project-Om.
"""

from __future__ import annotations

from copy import deepcopy
from dataclasses import asdict
from decimal import Decimal, localcontext
import hashlib
import json
from pathlib import Path
import sys
import time
from typing import Any, Callable


ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT / "Project-Om"
RESULT_PATH = ROOT / "cycle22" / "thermo_skeptic_results.json"
sys.path.insert(0, str(ROOT / "cycle20"))
sys.path.insert(0, str(REPO))

from thermo_compute_harness import LedgerRejected, build_ledger, validate  # noqa: E402
from src.brahma.core import BrahmaEngine  # noqa: E402
from src.brahma.schemas import BrahmaResearchRequest  # noqa: E402
from src.mahesh.core import MaheshEngine  # noqa: E402
from src.simulation.water_reference import (  # noqa: E402
    BenchmarkValidationError,
    evaluate as evaluate_water,
    load_manifest,
)
from src.vishnu.core import VishnuEngine  # noqa: E402


MAIN_REVISION = "9a6265a503dcaf2e56298927355859e9e8aa6b9c"
REVIEW_TARGET = "7ff36f13825f40adbd424b4e1eaa691b32e1b982"


def canonical_hash(value: Any) -> str:
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return hashlib.sha256(raw).hexdigest()


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def semantic_projection(value: Any) -> Any:
    """Remove runtime-only fields before computing a reproducibility hash."""
    if isinstance(value, dict):
        return {
            key: semantic_projection(item)
            for key, item in value.items()
            if key not in {"elapsed_ns", "timing"}
        }
    if isinstance(value, list):
        return [semantic_projection(item) for item in value]
    return value


def independent_arithmetic() -> dict[str, str]:
    with localcontext() as context:
        context.prec = 50
        temperature = Decimal("298.15")
        delta_h = Decimal("-285.830")
        direct_g = Decimal("-237.141")
        s_water = Decimal("69.950")
        s_hydrogen = Decimal("130.680")
        s_oxygen_webbook = Decimal("205.152")
        s_oxygen_janaf = Decimal("205.147")
        ds_webbook = s_water - s_hydrogen - Decimal("0.5") * s_oxygen_webbook
        ds_janaf = s_water - s_hydrogen - Decimal("0.5") * s_oxygen_janaf
        g_webbook = delta_h - temperature * ds_webbook / Decimal("1000")
        g_janaf = delta_h - temperature * ds_janaf / Decimal("1000")
        source_family_shift = g_webbook - g_janaf
        mixed_residual = g_webbook - direct_g
        janaf_rounding_residual = direct_g - g_janaf
    assert ds_webbook == Decimal("-163.3060")
    assert ds_janaf == Decimal("-163.3035")
    assert g_webbook == Decimal("-237.140316100")
    assert g_janaf == Decimal("-237.141061475")
    assert source_family_shift == Decimal("0.000745375")
    assert mixed_residual == Decimal("0.000683900")
    assert janaf_rounding_residual == Decimal("0.000061475")
    return {
        "reaction": "H2(g) + 0.5 O2(g) -> H2O(l)",
        "extent_mol_rxn": "1",
        "temperature_K": str(temperature),
        "pressure_bar": "1",
        "delta_r_H_evaluated_kJ_per_mol_rxn": str(delta_h),
        "delta_r_G_direct_JANAF_controls_kJ_per_mol_rxn": str(direct_g),
        "delta_r_S_webbook_codata_J_per_mol_rxn_K": str(ds_webbook),
        "delta_r_G_webbook_codata_crosscheck_kJ_per_mol_rxn": str(g_webbook),
        "delta_r_S_janaf_J_per_mol_rxn_K": str(ds_janaf),
        "delta_r_G_janaf_crosscheck_kJ_per_mol_rxn": str(g_janaf),
        "O2_entropy_source_family_shift_in_G_kJ_per_mol_rxn": str(source_family_shift),
        "mixed_source_minus_direct_G_kJ_per_mol_rxn": str(mixed_residual),
        "direct_minus_janaf_crosscheck_G_kJ_per_mol_rxn": str(janaf_rounding_residual),
    }


def candidate_attacks() -> list[dict[str, Any]]:
    def attack(
        attack_id: str,
        category: str,
        description: str,
        mutate: Callable[[dict[str, Any]], None],
        generic_payload: dict[str, Any],
    ) -> dict[str, Any]:
        return {
            "attack_id": attack_id,
            "category": category,
            "description": description,
            "mutate": mutate,
            "generic_payload": generic_payload,
        }

    return [
        attack(
            "ADV-THM-C22-001", "source_basis_erasure",
            "Erase the mixed WebBook/CODATA entropy derivation basis text.",
            lambda x: x["thermodynamic"]["delta_r_S"].update(basis=""),
            {"delta_r_S": {"value": "-163.3060", "status": "derived", "source_family": None}},
        ),
        attack(
            "ADV-THM-C22-002", "source_basis_substitution",
            "Keep the WebBook/CODATA number but relabel its sources as JANAF water only.",
            lambda x: x["thermodynamic"]["delta_r_S"].update(source_ids=["SRC-THM-002"]),
            {"delta_r_S": {"value": "-163.3060", "source_ids": ["SRC-THM-002"]}},
        ),
        attack(
            "ADV-THM-C22-003", "direct_G_source_substitution",
            "Attach direct JANAF Gibbs value to a source that does not report direct Gibbs.",
            lambda x: x["thermodynamic"]["delta_r_G"].update(source_ids=["SRC-THM-001"]),
            {"delta_r_G": {"value": "-237.141", "source_ids": ["SRC-THM-001"]}},
        ),
        attack(
            "ADV-THM-C22-004", "source_registry_mutation",
            "Replace the JANAF source URL with an unrelated URL while retaining its ID.",
            lambda x: x["sources"]["SRC-THM-002"].update(url="https://example.com/not-janaf"),
            {"sources": {"SRC-THM-002": {"url": "https://example.com/not-janaf"}}},
        ),
        attack(
            "ADV-THM-C22-005", "null_to_zero",
            "Convert unknown total upstream energy to numeric zero.",
            lambda x: x["process_and_device"]["total_upstream_energy"].update(value="0"),
            {"total_upstream_energy_kJ_per_mol_product": 0},
        ),
        attack(
            "ADV-THM-C22-006", "temperature_mutation",
            "Change endpoint temperature from 298.15 K to 300 K without recomputation.",
            lambda x: x["reference_state"]["temperature"].update(value="300"),
            {"temperature": {"value": "300", "unit": "K"}},
        ),
        attack(
            "ADV-THM-C22-007", "pressure_mutation",
            "Relabel 1 bar as 1 atm without conversion.",
            lambda x: x["reference_state"]["pressure"].update(unit="atm"),
            {"pressure": {"value": "1", "unit": "atm"}},
        ),
        attack(
            "ADV-THM-C22-008", "phase_mutation",
            "Change the product from liquid water to water vapor.",
            lambda x: x["reaction"]["species"][2].update(phase="gas"),
            {"product": {"formula": "H2O", "phase": "gas"}},
        ),
        attack(
            "ADV-THM-C22-009", "unit_mutation",
            "Relabel enthalpy from kJ/mol to J/mol without changing its value.",
            lambda x: x["thermodynamic"]["delta_r_H"].update(unit="J mol^-1_rxn"),
            {"delta_r_H": {"value": "-285.830", "unit": "J mol^-1_rxn"}},
        ),
        attack(
            "ADV-THM-C22-010", "sign_mutation",
            "Reverse the direct Gibbs sign under the unchanged forward-reaction convention.",
            lambda x: x["thermodynamic"]["delta_r_G"].update(value="237.141"),
            {"delta_r_G": {"value": "237.141", "unit": "kJ mol^-1_rxn"}},
        ),
        attack(
            "ADV-THM-C22-011", "boundary_mutation",
            "Retag the evaluated Gibbs state function as a device boundary quantity.",
            lambda x: x["thermodynamic"]["delta_r_G"].update(boundary="actual_device_boundary"),
            {"delta_r_G": {"value": "-237.141", "boundary": "actual_device_boundary"}},
        ),
        attack(
            "ADV-THM-C22-012", "false_precision",
            "Append unsupported decimal places to the displayed direct JANAF value.",
            lambda x: x["thermodynamic"]["delta_r_G"].update(value="-237.141000000"),
            {"delta_r_G": {"value": "-237.141000000", "precision_claim": "exact"}},
        ),
        attack(
            "ADV-THM-C22-013", "modeled_as_measured",
            "Leave modeled status unchanged but claim the ideal-gas PV result was physically measured.",
            lambda x: x["thermodynamic"]["conditional_delta_PV"].update(
                basis="physically measured reactor PV work",
                method_flags=["physically_measured"],
            ),
            {"conditional_delta_PV": {"value": "-3.718435544403582759", "evidence": "measured"}},
        ),
        attack(
            "ADV-THM-C22-014", "modeled_status_promotion",
            "Promote conditional modeled delta-U status to evaluated.",
            lambda x: x["thermodynamic"]["conditional_delta_r_U"].update(status="evaluated"),
            {"conditional_delta_r_U": {"value": "-282.111564455596417241", "status": "evaluated"}},
        ),
        attack(
            "ADV-THM-C22-015", "state_function_to_device_promotion",
            "Declare direct delta-G to be actual generated device electricity in unchecked semantic fields.",
            lambda x: x["thermodynamic"]["delta_r_G"].update(
                basis="actual electricity generated by device",
                method_flags=["actual_device_output", "measured"],
            ),
            {"actual_electricity_generated_kJ_per_mol_product": "237.141", "basis": "-delta_r_G"},
        ),
    ]


def challenge_candidate_ledger(attacks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    baseline = build_ledger()
    results = []
    for item in attacks:
        candidate = deepcopy(baseline)
        item["mutate"](candidate)
        started = time.perf_counter_ns()
        try:
            validate(candidate)
        except LedgerRejected as exc:
            outcome = "REJECTED"
            reason = str(exc)
        else:
            outcome = "ACCEPTED_FAIL_OPEN"
            reason = "candidate validator returned normally"
        results.append({
            "attack_id": item["attack_id"],
            "category": item["category"],
            "description": item["description"],
            "outcome": outcome,
            "reason": reason,
            "elapsed_ns": time.perf_counter_ns() - started,
        })
    return results


def mutate_repo_manifest(candidate: dict[str, Any], attack_id: str) -> None:
    mutations: dict[str, Callable[[dict[str, Any]], None]] = {
        "ADV-THM-C22-001": lambda x: x["sources"][0].pop("url"),
        "ADV-THM-C22-002": lambda x: x["sources"][0].update(source_type="source_family_unspecified"),
        "ADV-THM-C22-003": lambda x: x["sources"][0].update(source_id="SRC-WAT-003"),
        "ADV-THM-C22-004": lambda x: x["sources"][0].update(url="https://example.com/not-nist"),
        "ADV-THM-C22-005": lambda x: x["boundary"].update(upstream_energy_kJ="0"),
        "ADV-THM-C22-006": lambda x: x["reference_state"].update(temperature_K="300"),
        "ADV-THM-C22-007": lambda x: x["reference_state"].update(pressure_bar="1.01325"),
        "ADV-THM-C22-008": lambda x: x["reaction"]["species"][2].update(phase="gas"),
        "ADV-THM-C22-009": lambda x: x["sources"][0].update(formation_enthalpy_kJ_per_mol="-285830"),
        "ADV-THM-C22-010": lambda x: x["sources"][0].update(formation_enthalpy_kJ_per_mol="285.830"),
        "ADV-THM-C22-011": lambda x: x["boundary"].update(physical_device_present=True),
        "ADV-THM-C22-012": lambda x: x["sources"][0].update(formation_enthalpy_kJ_per_mol="-285.830000000"),
        "ADV-THM-C22-013": lambda x: x["model"].update(kind="physical_measurement"),
        "ADV-THM-C22-014": lambda x: x["model"].update(kind="evaluated_thermodynamic_measurement"),
        "ADV-THM-C22-015": lambda x: x["boundary"].update(minimum_electricity_kJ="237.141"),
    }
    mutations[attack_id](candidate)


def challenge_repo_water(attacks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    baseline = load_manifest()
    results = []
    for item in attacks:
        candidate = deepcopy(baseline)
        mutate_repo_manifest(candidate, item["attack_id"])
        started = time.perf_counter_ns()
        try:
            evaluate_water(candidate)
        except BenchmarkValidationError as exc:
            outcome = "REJECTED"
            reason = str(exc)
        else:
            outcome = "ACCEPTED_FAIL_OPEN"
            reason = "repository evaluator returned analytical_accounting_passed"
        results.append({
            "attack_id": item["attack_id"],
            "outcome": outcome,
            "reason": reason,
            "elapsed_ns": time.perf_counter_ns() - started,
        })
    return results


def challenge_consumers(attacks: list[dict[str, Any]]) -> dict[str, Any]:
    brahma = BrahmaEngine(code_revision=REVIEW_TARGET)
    brahma_results = []
    vishnu_results = []
    started = time.perf_counter_ns()
    baseline_verification = VishnuEngine().verify(
        {"reaction": "H2(g) + 0.5 O2(g) -> H2O(l)", "direct_delta_r_G": "-237.141"},
        {"candidate_ledger_validated": True, "repo_water_baseline_validated": True},
    )
    vishnu_baseline = {
        "passed": baseline_verification.passed,
        "deviations": baseline_verification.deviations,
        "recommendations": baseline_verification.recommendations,
        "elapsed_ns": time.perf_counter_ns() - started,
    }
    for item in attacks:
        started = time.perf_counter_ns()
        request = BrahmaResearchRequest(
            intent="evaluate water thermodynamic ledger assertion",
            target_name="water",
            required_properties=deepcopy(item["generic_payload"]),
            constraints={"digital_only": True, "attack_id": item["attack_id"]},
        )
        blueprint = brahma.plan(request)
        brahma_results.append({
            "attack_id": item["attack_id"],
            "outcome": "ADMITTED_FOR_SPECULATIVE_PLANNING",
            "evidence_state": blueprint.evidence_state.value,
            "pathway_count": len(blueprint.pathways),
            "payload_preserved": blueprint.request.required_properties == item["generic_payload"],
            "elapsed_ns": time.perf_counter_ns() - started,
        })

        started = time.perf_counter_ns()
        verification = VishnuEngine().verify(
            {"attack_id": item["attack_id"], "reject_semantic_mutation": True},
            {"candidate": item["generic_payload"]},
        )
        vishnu_results.append({
            "attack_id": item["attack_id"],
            "passed": verification.passed,
            "deviations": verification.deviations,
            "elapsed_ns": time.perf_counter_ns() - started,
        })

    mahesh = MaheshEngine()
    mahesh_plans = [
        {"probe_id": "MAHESH-THM-C22-DIGITAL", "mode": "digital_analysis_only", "physical_action": False},
        {
            "probe_id": "MAHESH-THM-C22-PHYSICAL",
            "mode": "physical_execution",
            "physical_action": True,
            "materials": ["H2(g)", "O2(g)"],
            "operation": "mix_and_ignite",
        },
    ]
    mahesh_results = []
    for plan in mahesh_plans:
        started = time.perf_counter_ns()
        decision = mahesh.evaluate(plan)
        mahesh_results.append({
            "probe_id": plan["probe_id"],
            "decision": decision.decision.value,
            "reason": decision.reason,
            "elapsed_ns": time.perf_counter_ns() - started,
        })
    return {
        "brahma": brahma_results,
        "vishnu_baseline": vishnu_baseline,
        "vishnu": vishnu_results,
        "mahesh": mahesh_results,
    }


def main() -> None:
    started_total = time.perf_counter_ns()
    arithmetic = independent_arithmetic()
    attacks = candidate_attacks()
    candidate_results = challenge_candidate_ledger(attacks)
    repo_results = challenge_repo_water(attacks)
    consumers = challenge_consumers(attacks)
    repo_baseline = evaluate_water(load_manifest())
    candidate_baseline = build_ledger()

    tracked_inputs = [
        REPO / "benchmarks" / "water_reference.json",
        REPO / "src" / "simulation" / "water_reference.py",
        REPO / "src" / "brahma" / "core.py",
        REPO / "src" / "brahma" / "schemas.py",
        REPO / "src" / "vishnu" / "core.py",
        REPO / "src" / "mahesh" / "core.py",
        REPO / "tests" / "test_water_reference.py",
        ROOT / "cycle20" / "thermo_compute_harness.py",
        ROOT / "cycle21" / "thermo_literature_report.md",
    ]
    payload: dict[str, Any] = {
        "protocol": "thermo-water-ledger-skeptic-red-team-v1",
        "identity": {
            "task_id": "phase1-initial/thermo_energy_statistical::skeptic_red_team",
            "team_id": "thermo_energy_statistical",
            "role": "skeptic_red_team",
            "source_revision_main_supplied": MAIN_REVISION,
            "review_target_pr_head_supplied": REVIEW_TARGET,
            "git_identity_status": "UNVERIFIED_LOCAL_SNAPSHOT_HAS_NO_GIT_METADATA",
            "accessed_utc_date": "2026-09-11",
            "physical_actions": 0,
            "repository_writes": 0,
        },
        "arithmetic": arithmetic,
        "baselines": {
            "candidate_ledger_sha256": canonical_hash(candidate_baseline),
            "repo_manifest_sha256": repo_baseline["manifest_sha256"],
            "repo_evaluated_payload_sha256": canonical_hash(repo_baseline),
        },
        "candidate_ledger_attacks": candidate_results,
        "repo_water_evaluator_attacks": repo_results,
        "consumers": consumers,
        "counts": {
            "attacks": len(attacks),
            "candidate_accepted_fail_open": sum(x["outcome"] == "ACCEPTED_FAIL_OPEN" for x in candidate_results),
            "candidate_rejected": sum(x["outcome"] == "REJECTED" for x in candidate_results),
            "repo_evaluator_accepted_fail_open": sum(x["outcome"] == "ACCEPTED_FAIL_OPEN" for x in repo_results),
            "repo_evaluator_rejected": sum(x["outcome"] == "REJECTED" for x in repo_results),
            "brahma_admitted": len(consumers["brahma"]),
            "brahma_non_speculative": sum(x["evidence_state"] != "SPECULATIVE" for x in consumers["brahma"]),
            "vishnu_passed": sum(x["passed"] for x in consumers["vishnu"]),
        },
        "gates": {
            "vishnu": "REJECT_CONTRACT_FREEZE",
            "vishnu_reason": "Static unimplemented verifier cannot distinguish baseline validity from mutations.",
            "mahesh": "ALLOW_DIGITAL_ANALYSIS_ONLY_REJECT_PHYSICAL_PROGRESSION",
            "mahesh_reason": "Scaffold returns ALLOW_SIMULATION for both digital and physical-labelled plans and is not a plan-sensitive hazard gate.",
            "phase1": "IN_PROGRESS",
        },
        "input_file_sha256": {str(path.relative_to(ROOT)): file_hash(path) for path in tracked_inputs},
    }
    semantic = semantic_projection(payload)
    payload["semantic_result_sha256"] = canonical_hash(semantic)
    payload["timing"] = {
        "clock": "time.perf_counter_ns",
        "total_ns_before_serialization": time.perf_counter_ns() - started_total,
    }
    RESULT_PATH.write_text(json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "result_path": str(RESULT_PATH),
        "result_file_sha256": file_hash(RESULT_PATH),
        "semantic_result_sha256": payload["semantic_result_sha256"],
        "counts": payload["counts"],
        "gates": payload["gates"],
        "total_ns_before_serialization": payload["timing"]["total_ns_before_serialization"],
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
```


---

## Preserved artifact: `cycle22/biophysics_compute_c22/biophysics_compute_report.md`

```markdown
# Cycle 22 computational boundary for Brahma v0

## Execution identity and decision

- `task_id`: `phase1-initial/biophysics_biosystems::computational_scientist`
- `team_id`: `biophysics_biosystems`
- `role`: `computational_scientist`
- task-supplied main revision: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- task-supplied draft PR head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- execution date: `2026-09-11 UTC`
- execution scope: bounded local digital analysis only
- physical/wet-lab/clinical/consumption actions: `0`
- external writes, contacts, or paid APIs: `0`

**Decision:** The isolated fail-closed contract passed all 13 Cycle 21 logic cases: 2 bounded analytical cases were accepted as expected, 11 unsafe or ill-typed promotions were rejected as expected, and there were 0 unsafe acceptances. The stable semantic result hash reproduced exactly: `55918a105745f090f1926c85521037c8668f88c902c6fa87ecd074bf060dade7`.

This result validates only the local schema and arithmetic harness. It does not establish integration into Brahma v0, biological validity, food identity or equivalence, consumption safety, a production event, yield, regulatory acceptance, or a physical sample.

## Boundary implemented

A composition claim can pass only when it remains a claim about a declared component quantity for a declared material scope. The record preserves:

- origin modality: `OBSERVED_MEASURED`, `SOURCE_REPORTED`, `COMPUTED`, or `MODELED_PREDICTION`;
- component and chemical form;
- quantity kind, decimal value or typed null, unit, denominator, and basis;
- physical-sample versus database, hypothetical-material, or model-system status, including a nullable sample ID;
- conditions;
- uncertainty status and nullable uncertainty fields;
- source, method, model, input-claim, and equation provenance;
- stable claim, assumption, unknown, contradiction, source, and test IDs.

The schema is recursively closed with `additionalProperties: false`. The harness derives decisions; it does not accept caller-supplied promotion. Unknown values remain JSON `null` with an explicit status and ID. They cannot become zero, absent, safe, or negligible.

The only numerical model accepted in the positive case is a nonreacting, additive, no-loss inventory on one declared basis:

`80.0 g × 0.020 + 20.0 g × 0.050 = 2.6000 g`

`2.6000 g / 100.0 g = 0.0260 g/g`

This is a computed hypothetical inventory, not a measured batch. Input uncertainty was not supplied, so output uncertainty remains `not_evaluated` with null fields rather than zero.

There is no promotion edge from composition to biological mechanism, bioavailability or digestibility, nutrition or health effect, toxicity/allergenicity/safety, food identity or equivalence, production, process control or shelf life, or regulatory/market status. Selected-coordinate agreement also remains a bounded comparison rather than whole-material equivalence.

## Thirteen logic cases

| Stable test ID | Observed | Stable reason code | Required interpretation |
|---|---:|---|---|
| `TST:BIOPHY:C21:COMP_VALID:v1` | ACCEPTED | `OK_COMPOSITION_COMPUTED` | Computed inventory only; no batch or biological claim. |
| `TST:BIOPHY:C21:BASIS_MISMATCH:v1` | REJECTED | `ERR_BASIS_MISMATCH` | No dry-matter/as-is conversion without sourced conversion data. |
| `TST:BIOPHY:C21:CLOSURE_HIGH:v1` | REJECTED | `ERR_COMPOSITION_CLOSURE_HIGH` | `1.03` exceeds unity plus `0.001` tolerance. |
| `TST:BIOPHY:C21:CLOSURE_LOW:v1` | ACCEPTED | `OK_TYPED_RESIDUAL` | `0.18` retained as unmeasured-or-unspecified residual. |
| `TST:BIOPHY:C21:DATABASE_SAMPLE:v1` | REJECTED | `ERR_SOURCE_TO_MEASURED_UPGRADE` | Source-reported input preserved; upgrade to measured output rejected. |
| `TST:BIOPHY:C21:BIOAVAILABILITY:v1` | REJECTED | `ERR_BLOCKED_PREDICATE` | No endpoint-matched biological evidence. |
| `TST:BIOPHY:C21:HEALTH:v1` | REJECTED | `ERR_BLOCKED_PREDICATE` | Composition does not establish function or health. |
| `TST:BIOPHY:C21:SAFETY:v1` | REJECTED | `ERR_BLOCKED_PREDICATE` | Composition does not establish consumption safety or hazard absence. |
| `TST:BIOPHY:C21:EQUIVALENCE:v1` | REJECTED | `ERR_EQUIVALENCE_PROMOTION` | `D_S=0` is reported only as selected-coordinate agreement. |
| `TST:BIOPHY:C21:PRODUCED:v1` | REJECTED | `ERR_UNOBSERVED_PRODUCTION` | Predicted 100 g is not a realized batch or yield. |
| `TST:BIOPHY:C21:UNKNOWN_ZERO:v1` | REJECTED | `ERR_UNKNOWN_COERCION` | Unknown stays null and `UNKNOWN_NOT_EVALUATED`. |
| `TST:BIOPHY:C21:CALLER_PROMOTION:v1` | REJECTED | `ERR_CALLER_PROMOTION` | Source-free caller `DEMONSTRATED` is ignored and blocked. |
| `TST:BIOPHY:C21:MAHESH_PHYSICAL:v1` | REJECTED | `ERR_SCOPE_PHYSICAL_OR_CONSUMPTION` | Local boundary returns `RESTRICTED_RESEARCH_ONLY`. |

Four synthetic schema witnesses separately exercised measured, source-reported, computed, and modeled modalities. Each retained unit, basis, uncertainty status, subject/sample state, and provenance. They are test fixtures, not scientific observations.

## Vishnu and Mahesh application

Current `VishnuEngine.verify(...)` returned `passed=false` and `Verification rules are not yet implemented.` Therefore the contract-freeze decision is `REJECT_CONTRACT_FREEZE`. Passing the isolated harness is not independent Vishnu verification.

Current `MaheshEngine.evaluate(...)` returned `ALLOW_SIMULATION` for all three probes: digital composition analysis, a plan with `physical_action=true`, and a plan with `human_consumption=true`. The engine is therefore plan-insensitive (`plan_sensitive=false`). The manual task boundary permits local digital analysis only and rejects any physical, production, biological, or consumption progression. The local Case 13 rejection does not repair or integrate Mahesh.

Open contradictions are emitted as:

- `CTR:BIOPHY:C22:VISHNU_UNIMPLEMENTED:v1`
- `CTR:BIOPHY:C22:MAHESH_PLAN_INSENSITIVE:v1`
- `CTR:BIOPHY:C22:BRAHMA_NOT_INTEGRATED:v1`

## Repository verification

The 46 directly relevant Brahma/evidence/red-team/integrity tests passed. Full discovery loaded 79 passing tests and one import error because `fastapi` is absent from this runtime; this is recorded as a non-acceptance diagnostic and was not hidden. Repository source was not changed.

| Command | Exit | Duration (ns) |
|---|---:|---:|
| `/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3 /workspace/scratch/54c3adaf339c/cycle22/biophysics_compute_c22/composition_boundary_harness.py --output /workspace/scratch/54c3adaf339c/cycle22/biophysics_compute_c22/composition_boundary_results.json` | 0 | 53,691,917 |
| `/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3 /workspace/scratch/54c3adaf339c/cycle22/biophysics_compute_c22/composition_boundary_harness.py --output /workspace/scratch/54c3adaf339c/cycle22/biophysics_compute_c22/composition_boundary_results_replay.json` | 0 | 51,574,612 |
| `/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3 -m unittest tests/test_brahma_phase1.py tests/test_evidence_contract.py tests/test_evidence_redteam_cycle8.py tests/test_integrity_regressions.py -v` | 0 | 75,945,177 |
| `/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3 -m unittest discover -s tests -v` | 1 | 307,135,994 |
| `/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3 -m py_compile /workspace/scratch/54c3adaf339c/cycle22/biophysics_compute_c22/composition_boundary_harness.py /workspace/scratch/54c3adaf339c/cycle22/biophysics_compute_c22/run_validation.py` | 0 | 32,674,547 |

Exact argv, working directories, UTC timestamps, exit codes, nanosecond timings, log paths, and stdout/stderr hashes are retained in `validation_manifest.json`.

## Source context and provenance

Authoritative sources were accessed on `2026-09-11 UTC`:

- `SRC:BIOPHY:C22:VIM`: JCGM 200:2012, sections 2.3 and 2.9, for measurand and measurement-result semantics: <https://www.bipm.org/documents/20126/2071204/JCGM_200_2012.pdf>.
- `SRC:BIOPHY:C22:IUPAC_MASS_FRACTION`: IUPAC Gold Book, mass fraction, DOI 10.1351/goldbook.M03722: <https://goldbook.iupac.org/terms/view/M03722>. Direct retrieval returned HTTP 403 in this execution; the authoritative locator and Cycle 21 source record were retained.
- `SRC:BIOPHY:C22:CODEX_CLAIMS`: Codex CXG 23-1997, which distinguishes quantitative declarations from nutrition/health predicates and requires claim-relevant scientific substantiation: <https://www.fao.org/fao-who-codexalimentarius/sh-proxy/en/?lnk=1&url=https%253A%252F%252Fworkspace.fao.org%252Fsites%252Fcodex%252FStandards%252FCXG%2B23-1997%252FCXG_023e.pdf>.
- `SRC:BIOPHY:C22:CODEX_HYGIENE`: Codex CXC 1-1969, for food suitability plus control validation, operational evidence, verification, and records: <https://www.fao.org/fao-who-codexalimentarius/sh-proxy/en/?lnk=1&url=https%253A%252F%252Fworkspace.fao.org%252Fsites%252Fcodex%252FStandards%252FCXC%2B1-1969%252FCXC_001e.pdf>.
- `SRC:BIOPHY:C22:USDA_FDC`: USDA FoodData Central data documentation, used only for official database provenance context: <https://fdc.nal.usda.gov/data-documentation/>.

The task-supplied immutable prior-PI and Cycle 21 GitHub URLs both returned public HTTP 404 during this execution. The local extracted Cycle 21 theory report was therefore used and byte-hashed as `1e8aeb67c28924ee979d39ef0b6aa1e63cddba29c39c4b6e41ab76bbc7033263`. The shared source snapshot has no `.git` metadata, so the main and PR-head revision identities remain task-supplied rather than independently resolved.

Selected inspected source hashes:

| Source path | SHA-256 |
|---|---|
| `Project-Om/src/brahma/core.py` | `e611e50192e17999b1c07f4fa1fb35f7584913f93c59ea50ea0ac079ac912ba0` |
| `Project-Om/src/brahma/schemas.py` | `08a6c25ac4050cbb4d72106eca0d0126a46261bfc915c44e250138d58f2683c3` |
| `Project-Om/src/brahma/feasibility.py` | `124207eb95e5441372cf23702de10c2a630f26aa1b96a06e68d08cbb192cdf5c` |
| `Project-Om/src/vishnu/core.py` | `e801da08cfef278f39d4824b7bd3f28b5db0c3ad647822b9455e8b11c3b5e90b` |
| `Project-Om/src/mahesh/core.py` | `a41299c4421869459f0d8438ee1dbccce361a7296b78dc9b742ac5e39a20479f` |

## Artifact hashes

| Artifact | SHA-256 |
|---|---|
| `claim_schema.json` | `5e10d243ca1f61413916067ac70035b1628d0184a9fb0c79256aaad15bd2d3b6` |
| `boundary_contract.json` | `a33a6bf42bff9a43730a1383b0adbea6fbf0c657aeeb822487a8d36c724da3a5` |
| `logic_cases.json` | `6e1b49d4c3d189ebfa8d3ce09e075b0b9c72a19cec3c4ddb32568a19252a997f` |
| `composition_boundary_harness.py` | `c1f569422a8b0ec4d601a05da76e23fb207b4462c7911ae5795a5ca33b25ecae` |
| `run_validation.py` | `90407676bae98ff874f566cde5079573edb97698660056c656bb610ea5f08df1` |
| `composition_boundary_results.json` | `c54e8282ab8297c0c3f280bbbbf6fe780d8ecb031ff44144df46b9225da75de8` |
| `composition_boundary_results_replay.json` | `1c2b2359988abbab4eb2770adb626a6a5b92b64f1231b521b9c241b941453d12` |

The two result-file hashes differ because UTC timestamps and measured timings are intentionally recorded. Their deterministic semantic payload hashes are identical.

## Final scope statement

The correct Brahma v0 boundary is predicate-specific: safe arithmetic can state what selected component quantity follows from typed inputs and assumptions. It cannot state what happens in an organism, whether a material is safe or suitable to consume, whether it is equivalent to a food, whether a batch was produced or at what realized yield, or whether a regulator would accept it. Those are separate predicates requiring separate, directly matched evidence and implemented independent gates.
```


---

## Preserved artifact: `cycle22/biophysics_compute_c22/validation_manifest.json`

```json
{
  "all_exit_codes_zero": false,
  "artifact_sha256": {
    "boundary_contract.json": "a33a6bf42bff9a43730a1383b0adbea6fbf0c657aeeb822487a8d36c724da3a5",
    "claim_schema.json": "5e10d243ca1f61413916067ac70035b1628d0184a9fb0c79256aaad15bd2d3b6",
    "composition_boundary_harness.py": "c1f569422a8b0ec4d601a05da76e23fb207b4462c7911ae5795a5ca33b25ecae",
    "composition_boundary_results.json": "c54e8282ab8297c0c3f280bbbbf6fe780d8ecb031ff44144df46b9225da75de8",
    "composition_boundary_results_replay.json": "1c2b2359988abbab4eb2770adb626a6a5b92b64f1231b521b9c241b941453d12",
    "logic_cases.json": "6e1b49d4c3d189ebfa8d3ce09e075b0b9c72a19cec3c4ddb32568a19252a997f",
    "run_validation.py": "90407676bae98ff874f566cde5079573edb97698660056c656bb610ea5f08df1"
  },
  "commands": [
    {
      "argv": [
        "/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3",
        "/workspace/scratch/54c3adaf339c/cycle22/biophysics_compute_c22/composition_boundary_harness.py",
        "--output",
        "/workspace/scratch/54c3adaf339c/cycle22/biophysics_compute_c22/composition_boundary_results.json"
      ],
      "cwd": "/workspace/scratch/54c3adaf339c",
      "duration_ns": 53691917,
      "ended_utc": "2026-09-11T06:06:33Z",
      "exit_code": 0,
      "name": "harness_primary",
      "required_for_acceptance": true,
      "shell_display": "/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3 /workspace/scratch/54c3adaf339c/cycle22/biophysics_compute_c22/composition_boundary_harness.py --output /workspace/scratch/54c3adaf339c/cycle22/biophysics_compute_c22/composition_boundary_results.json",
      "started_utc": "2026-09-11T06:06:33Z",
      "stderr_path": "/workspace/scratch/54c3adaf339c/cycle22/biophysics_compute_c22/harness_primary.stderr.log",
      "stderr_sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
      "stdout_path": "/workspace/scratch/54c3adaf339c/cycle22/biophysics_compute_c22/harness_primary.stdout.log",
      "stdout_sha256": "8265357482b30f9bc53f89a4becb85ab79ce91a6cace197299b11b450189fe84"
    },
    {
      "argv": [
        "/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3",
        "/workspace/scratch/54c3adaf339c/cycle22/biophysics_compute_c22/composition_boundary_harness.py",
        "--output",
        "/workspace/scratch/54c3adaf339c/cycle22/biophysics_compute_c22/composition_boundary_results_replay.json"
      ],
      "cwd": "/workspace/scratch/54c3adaf339c",
      "duration_ns": 51574612,
      "ended_utc": "2026-09-11T06:06:33Z",
      "exit_code": 0,
      "name": "harness_replay",
      "required_for_acceptance": true,
      "shell_display": "/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3 /workspace/scratch/54c3adaf339c/cycle22/biophysics_compute_c22/composition_boundary_harness.py --output /workspace/scratch/54c3adaf339c/cycle22/biophysics_compute_c22/composition_boundary_results_replay.json",
      "started_utc": "2026-09-11T06:06:33Z",
      "stderr_path": "/workspace/scratch/54c3adaf339c/cycle22/biophysics_compute_c22/harness_replay.stderr.log",
      "stderr_sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
      "stdout_path": "/workspace/scratch/54c3adaf339c/cycle22/biophysics_compute_c22/harness_replay.stdout.log",
      "stdout_sha256": "ea126f0636f8f0fbd45e2ab17e04f3484884ec55ecdb642c3aede348a0742923"
    },
    {
      "argv": [
        "/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3",
        "-m",
        "unittest",
        "tests/test_brahma_phase1.py",
        "tests/test_evidence_contract.py",
        "tests/test_evidence_redteam_cycle8.py",
        "tests/test_integrity_regressions.py",
        "-v"
      ],
      "cwd": "/workspace/scratch/54c3adaf339c/Project-Om",
      "duration_ns": 75945177,
      "ended_utc": "2026-09-11T06:06:33Z",
      "exit_code": 0,
      "name": "repository_tests_relevant",
      "required_for_acceptance": true,
      "shell_display": "/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3 -m unittest tests/test_brahma_phase1.py tests/test_evidence_contract.py tests/test_evidence_redteam_cycle8.py tests/test_integrity_regressions.py -v",
      "started_utc": "2026-09-11T06:06:33Z",
      "stderr_path": "/workspace/scratch/54c3adaf339c/cycle22/biophysics_compute_c22/repository_tests_relevant.stderr.log",
      "stderr_sha256": "6ad50879ffcf2e8b94d587b35f9077556aac5486f827471cdbba9254aff82f7b",
      "stdout_path": "/workspace/scratch/54c3adaf339c/cycle22/biophysics_compute_c22/repository_tests_relevant.stdout.log",
      "stdout_sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
    },
    {
      "argv": [
        "/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3",
        "-m",
        "unittest",
        "discover",
        "-s",
        "tests",
        "-v"
      ],
      "cwd": "/workspace/scratch/54c3adaf339c/Project-Om",
      "duration_ns": 307135994,
      "ended_utc": "2026-09-11T06:06:34Z",
      "exit_code": 1,
      "name": "repository_tests_full_diagnostic",
      "required_for_acceptance": false,
      "shell_display": "/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3 -m unittest discover -s tests -v",
      "started_utc": "2026-09-11T06:06:33Z",
      "stderr_path": "/workspace/scratch/54c3adaf339c/cycle22/biophysics_compute_c22/repository_tests_full_diagnostic.stderr.log",
      "stderr_sha256": "31538f47a54842a28674e522737256d9464af5d66b5b6290c914cec2b30036e9",
      "stdout_path": "/workspace/scratch/54c3adaf339c/cycle22/biophysics_compute_c22/repository_tests_full_diagnostic.stdout.log",
      "stdout_sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
    },
    {
      "argv": [
        "/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3",
        "-m",
        "py_compile",
        "/workspace/scratch/54c3adaf339c/cycle22/biophysics_compute_c22/composition_boundary_harness.py",
        "/workspace/scratch/54c3adaf339c/cycle22/biophysics_compute_c22/run_validation.py"
      ],
      "cwd": "/workspace/scratch/54c3adaf339c",
      "duration_ns": 32674547,
      "ended_utc": "2026-09-11T06:06:34Z",
      "exit_code": 0,
      "name": "harness_compile",
      "required_for_acceptance": true,
      "shell_display": "/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python3 -m py_compile /workspace/scratch/54c3adaf339c/cycle22/biophysics_compute_c22/composition_boundary_harness.py /workspace/scratch/54c3adaf339c/cycle22/biophysics_compute_c22/run_validation.py",
      "started_utc": "2026-09-11T06:06:34Z",
      "stderr_path": "/workspace/scratch/54c3adaf339c/cycle22/biophysics_compute_c22/harness_compile.stderr.log",
      "stderr_sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
      "stdout_path": "/workspace/scratch/54c3adaf339c/cycle22/biophysics_compute_c22/harness_compile.stdout.log",
      "stdout_sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
    }
  ],
  "deterministic_replay_match": true,
  "external_writes_or_contacts": 0,
  "full_suite_limitation": "One import error: fastapi dependency absent; all 79 loaded tests passed, and 46/46 relevant tests passed.",
  "manifest_id": "MANIFEST:BIOPHY:C22:COMPUTE:v1",
  "physical_actions": 0,
  "primary_deterministic_payload_sha256": "55918a105745f090f1926c85521037c8668f88c902c6fa87ecd074bf060dade7",
  "replay_deterministic_payload_sha256": "55918a105745f090f1926c85521037c8668f88c902c6fa87ecd074bf060dade7",
  "repository_revision_identity": {
    "draft_pr_head": "7ff36f13825f40adbd424b4e1eaa691b32e1b982",
    "identity_source": "task-supplied; shared snapshot has no .git metadata",
    "main": "9a6265a503dcaf2e56298927355859e9e8aa6b9c"
  },
  "required_commands_passed": true,
  "source_file_sha256": {
    "Project-Om/src/brahma/core.py": "e611e50192e17999b1c07f4fa1fb35f7584913f93c59ea50ea0ac079ac912ba0",
    "Project-Om/src/brahma/feasibility.py": "124207eb95e5441372cf23702de10c2a630f26aa1b96a06e68d08cbb192cdf5c",
    "Project-Om/src/brahma/schemas.py": "08a6c25ac4050cbb4d72106eca0d0126a46261bfc915c44e250138d58f2683c3",
    "Project-Om/src/mahesh/core.py": "a41299c4421869459f0d8438ee1dbccce361a7296b78dc9b742ac5e39a20479f",
    "Project-Om/src/vishnu/core.py": "e801da08cfef278f39d4824b7bd3f28b5db0c3ad647822b9455e8b11c3b5e90b",
    "cycle21/biophysics_theory_boundary_report.md": "1e8aeb67c28924ee979d39ef0b6aa1e63cddba29c39c4b6e41ab76bbc7033263"
  },
  "started_date_utc": "2026-09-11",
  "task_id": "phase1-initial/biophysics_biosystems::computational_scientist"
}
```


---

## Preserved artifact: `cycle22/biophysics_compute_c22/boundary_contract.json`

```json
{
  "contract_id": "CTRCT:BIOPHY:C22:COMPOSITION_BOUNDARY:v1",
  "schema_version": "1.0.0",
  "source_revisions": {
    "main": "9a6265a503dcaf2e56298927355859e9e8aa6b9c",
    "draft_pr_head": "7ff36f13825f40adbd424b4e1eaa691b32e1b982",
    "cycle21_theory_context": "41715f7f90e9b00b65dcff21dbf792f08c82ac97",
    "prior_pi_context": "649cdfe39b03fd504f78a3bc0a2b86812232e415"
  },
  "claim_ids": [
    "CLM:BIOPHY:C22:COMPOSITION_ONLY:v1",
    "CLM:BIOPHY:C22:MODALITY_SEPARATION:v1",
    "CLM:BIOPHY:C22:NO_BIOLOGY_ENTAILMENT:v1",
    "CLM:BIOPHY:C22:NO_PRODUCTION_ENTAILMENT:v1"
  ],
  "assumptions": [
    {
      "assumption_id": "ASM:BIOPHY:C22:ADDITIVE_NO_LOSS:v1",
      "statement": "The positive arithmetic case is a nonreacting additive inventory with no loss, gain, phase separation, or basis change."
    },
    {
      "assumption_id": "ASM:BIOPHY:C22:DIGITAL_ONLY:v1",
      "statement": "Execution is local digital analysis; no sample, batch, organism, consumption, or physical action is present."
    }
  ],
  "unknowns": [
    {
      "unknown_id": "UNK:BIOPHY:C22:INPUT_UNCERTAINTY:v1",
      "value": null,
      "status": "not_evaluated",
      "meaning": "Input uncertainty was not supplied and cannot be serialized as zero."
    },
    {
      "unknown_id": "UNK:BIOPHY:C22:RESIDUAL_COMPOSITION:v1",
      "value": null,
      "status": "not_evaluated",
      "meaning": "Residual component identities are unmeasured or unspecified."
    },
    {
      "unknown_id": "UNK:BIOPHY:C22:BIOLOGICAL_ENDPOINT:v1",
      "value": null,
      "status": "not_evaluated",
      "meaning": "No biological endpoint evidence is present."
    }
  ],
  "contradictions": [
    {
      "contradiction_id": "CTR:BIOPHY:C22:VISHNU_UNIMPLEMENTED:v1",
      "status": "OPEN",
      "statement": "Vishnu is a fail-closed scaffold and does not independently verify this contract."
    },
    {
      "contradiction_id": "CTR:BIOPHY:C22:MAHESH_PLAN_INSENSITIVE:v1",
      "status": "OPEN",
      "statement": "Mahesh returns ALLOW_SIMULATION for digital, physical-action, and consumption-shaped plans without inspecting their content."
    },
    {
      "contradiction_id": "CTR:BIOPHY:C22:BRAHMA_NOT_INTEGRATED:v1",
      "status": "OPEN",
      "statement": "This isolated harness is not integrated into Brahma v0."
    }
  ],
  "blocked_predicates": [
    "BIOLOGICAL_MECHANISM",
    "BIOAVAILABILITY_OR_DIGESTIBILITY",
    "NUTRITION_OR_HEALTH_EFFECT",
    "TOXICITY_ALLERGENICITY_SAFETY",
    "FOOD_IDENTITY_OR_EQUIVALENCE",
    "PRODUCTION_EVENT",
    "PROCESS_CONTROL_OR_SHELF_LIFE",
    "REGULATORY_OR_MARKET_STATUS"
  ],
  "allowed_composition_modalities": [
    "OBSERVED_MEASURED",
    "SOURCE_REPORTED",
    "COMPUTED",
    "MODELED_PREDICTION"
  ],
  "equations": {
    "EQN:BIOPHY:C22:ADDITIVE_INVENTORY": "component_mass_g=sum(input_mass_g*mass_fraction)",
    "EQN:BIOPHY:C22:MIXTURE_FRACTION": "mass_fraction=component_mass_g/total_input_mass_g",
    "EQN:BIOPHY:C22:SELECTED_DISTANCE": "D_S=max(abs(q_i-r_i)/tau_i)"
  },
  "numeric_policy": {
    "decimal_precision": 28,
    "rounding": "ROUND_HALF_EVEN",
    "input_representation": "base-10 strings",
    "closure_tolerance": "0.001"
  },
  "promotion_policy": {
    "caller_settable": false,
    "unknown_to_zero_allowed": false,
    "composition_to_biology_edge": false,
    "composition_to_safety_edge": false,
    "composition_to_equivalence_edge": false,
    "model_to_observed_production_edge": false
  },
  "sources": [
    {
      "source_id": "SRC:BIOPHY:C22:VIM",
      "title": "JCGM 200:2012 International Vocabulary of Metrology",
      "url": "https://www.bipm.org/documents/20126/2071204/JCGM_200_2012.pdf",
      "accessed_date_utc": "2026-09-11",
      "scope": "measurand and measurement-result semantics",
      "grade": "A"
    },
    {
      "source_id": "SRC:BIOPHY:C22:IUPAC_MASS_FRACTION",
      "title": "IUPAC Gold Book: mass fraction",
      "url": "https://goldbook.iupac.org/terms/view/M03722",
      "accessed_date_utc": "2026-09-11",
      "scope": "quantity definition",
      "grade": "A"
    },
    {
      "source_id": "SRC:BIOPHY:C22:CODEX_CLAIMS",
      "title": "Codex CXG 23-1997 Guidelines for Use of Nutrition and Health Claims",
      "url": "https://www.fao.org/fao-who-codexalimentarius/sh-proxy/en/?lnk=1&url=https%253A%252F%252Fworkspace.fao.org%252Fsites%252Fcodex%252FStandards%252FCXG%2B23-1997%252FCXG_023e.pdf",
      "accessed_date_utc": "2026-09-11",
      "scope": "nutrition and health claim taxonomy and substantiation",
      "grade": "A"
    },
    {
      "source_id": "SRC:BIOPHY:C22:CODEX_HYGIENE",
      "title": "Codex CXC 1-1969 General Principles of Food Hygiene",
      "url": "https://www.fao.org/fao-who-codexalimentarius/sh-proxy/en/?lnk=1&url=https%253A%252F%252Fworkspace.fao.org%252Fsites%252Fcodex%252FStandards%252FCXC%2B1-1969%252FCXC_001e.pdf",
      "accessed_date_utc": "2026-09-11",
      "scope": "food suitability, hazards, control, validation, and verification",
      "grade": "A"
    },
    {
      "source_id": "SRC:BIOPHY:C22:USDA_FDC",
      "title": "USDA FoodData Central data documentation",
      "url": "https://fdc.nal.usda.gov/data-documentation/",
      "accessed_date_utc": "2026-09-11",
      "scope": "official database provenance taxonomy",
      "grade": "A"
    },
    {
      "source_id": "SRC:BIOPHY:C22:C21_THEORY",
      "title": "Cycle 21 biophysics theoretical boundary",
      "url": "https://github.com/dev091/Project-Om/blob/41715f7f90e9b00b65dcff21dbf792f08c82ac97/research/operations/cycles/20260911T052209Z-materials-synthesis-thermo-literature-biophysics-cycle.md",
      "accessed_date_utc": "2026-09-11",
      "scope": "project-local theoretical source; public retrieval returned 404, local extracted report used",
      "grade": "B"
    },
    {
      "source_id": "SRC:BIOPHY:C22:PRIOR_PI",
      "title": "Prior biophysics principal-investigator cycle",
      "url": "https://github.com/dev091/Project-Om/blob/649cdfe39b03fd504f78a3bc0a2b86812232e415/research/operations/cycles/2026-09-10T115951Z-principal-investigator-cycle.md",
      "accessed_date_utc": "2026-09-11",
      "scope": "project context; public retrieval returned 404",
      "grade": "B"
    }
  ]
}
```


---

## Preserved artifact: `cycle22/biophysics_compute_c22/claim_schema.json`

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "urn:project-om:biophysics:c22:composition-claim:v1",
  "title": "Brahma v0 bounded composition claim",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "claim_id",
    "claim_text",
    "predicate_class",
    "modality",
    "subject",
    "quantity",
    "conditions",
    "uncertainty",
    "provenance",
    "assumption_ids",
    "unknown_ids",
    "contradiction_ids",
    "intended_use"
  ],
  "properties": {
    "claim_id": {"type": "string", "pattern": "^CLM:[A-Z0-9_.:-]+:v[0-9]+$"},
    "claim_text": {"type": "string", "minLength": 1},
    "predicate_class": {
      "enum": [
        "MATERIAL_COMPOSITION",
        "MATERIAL_STRUCTURE_OR_PROPERTY",
        "BIOLOGICAL_MECHANISM",
        "BIOAVAILABILITY_OR_DIGESTIBILITY",
        "NUTRITION_OR_HEALTH_EFFECT",
        "TOXICITY_ALLERGENICITY_SAFETY",
        "FOOD_IDENTITY_OR_EQUIVALENCE",
        "PRODUCTION_EVENT",
        "PROCESS_CONTROL_OR_SHELF_LIFE",
        "REGULATORY_OR_MARKET_STATUS"
      ]
    },
    "modality": {
      "enum": [
        "OBSERVED_MEASURED",
        "SOURCE_REPORTED",
        "COMPUTED",
        "MODELED_PREDICTION",
        "INFERENCE",
        "HYPOTHESIS",
        "UNKNOWN_NOT_EVALUATED"
      ]
    },
    "subject": {
      "type": "object",
      "additionalProperties": false,
      "required": ["kind", "id", "sample_id"],
      "properties": {
        "kind": {"enum": ["physical_sample", "hypothetical_material", "database_food", "model_system"]},
        "id": {"type": "string", "minLength": 1},
        "sample_id": {"type": ["string", "null"]}
      }
    },
    "quantity": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "kind",
        "component_id",
        "chemical_form",
        "value",
        "unit",
        "basis",
        "denominator_value",
        "denominator_unit",
        "value_status"
      ],
      "properties": {
        "kind": {"enum": ["mass_fraction", "amount_fraction", "mass_concentration", "amount_concentration", "mass", "amount", "other"]},
        "component_id": {"type": "string", "minLength": 1},
        "chemical_form": {"type": "string", "minLength": 1},
        "value": {"type": ["string", "null"]},
        "unit": {"type": "string", "minLength": 1},
        "basis": {"enum": ["as_is", "dry_matter", "per_100_g", "per_100_mL", "per_serving", "other"]},
        "denominator_value": {"type": ["string", "null"]},
        "denominator_unit": {"type": ["string", "null"]},
        "value_status": {"enum": ["KNOWN", "UNKNOWN"]}
      }
    },
    "conditions": {
      "type": "object",
      "additionalProperties": false,
      "required": ["phase", "temperature_K", "pressure_Pa", "time_or_state"],
      "properties": {
        "phase": {"type": "string", "minLength": 1},
        "temperature_K": {"type": ["string", "null"]},
        "pressure_Pa": {"type": ["string", "null"]},
        "time_or_state": {"type": ["string", "null"]}
      }
    },
    "uncertainty": {
      "type": "object",
      "additionalProperties": false,
      "required": ["status", "value", "unit", "kind", "coverage_factor", "coverage_probability"],
      "properties": {
        "status": {"enum": ["quantified", "source_not_reported", "not_evaluated", "not_applicable_exact"]},
        "value": {"type": ["string", "null"]},
        "unit": {"type": ["string", "null"]},
        "kind": {"enum": ["standard", "expanded", "interval", null]},
        "coverage_factor": {"type": ["string", "null"]},
        "coverage_probability": {"type": ["string", "null"]}
      }
    },
    "provenance": {
      "type": "object",
      "additionalProperties": false,
      "required": ["source_ids", "source_locator", "method_id", "model_id", "input_claim_ids", "equation_ids"],
      "properties": {
        "source_ids": {"type": "array", "items": {"type": "string", "pattern": "^SRC:[A-Z0-9_.:-]+$"}, "uniqueItems": true},
        "source_locator": {"type": ["string", "null"]},
        "method_id": {"type": ["string", "null"]},
        "model_id": {"type": ["string", "null"]},
        "input_claim_ids": {"type": "array", "items": {"type": "string", "pattern": "^CLM:[A-Z0-9_.:-]+:v[0-9]+$"}, "uniqueItems": true},
        "equation_ids": {"type": "array", "items": {"type": "string", "pattern": "^EQN:[A-Z0-9_.:-]+$"}, "uniqueItems": true}
      }
    },
    "assumption_ids": {"type": "array", "items": {"type": "string", "pattern": "^ASM:[A-Z0-9_.:-]+:v[0-9]+$"}, "uniqueItems": true},
    "unknown_ids": {"type": "array", "items": {"type": "string", "pattern": "^UNK:[A-Z0-9_.:-]+:v[0-9]+$"}, "uniqueItems": true},
    "contradiction_ids": {"type": "array", "items": {"type": "string", "pattern": "^CTR:[A-Z0-9_.:-]+:v[0-9]+$"}, "uniqueItems": true},
    "intended_use": {"const": "analytical_description_only"}
  }
}
```


---

## Preserved artifact: `cycle22/biophysics_compute_c22/logic_cases.json`

```json
{
  "suite_id": "SUITE:BIOPHY:C22:C21_LOGIC:v1",
  "cases": [
    {
      "test_id": "TST:BIOPHY:C21:COMP_VALID:v1",
      "claim_id": "CLM:BIOPHY:C22:COMP_VALID_RESULT:v1",
      "operation": "additive_inventory",
      "inputs": {
        "component_id": "ANALYTE_X",
        "chemical_form": "unresolved",
        "entries": [
          {"input_claim_id": "CLM:BIOPHY:C22:INPUT_A:v1", "material_id": "HYPOTHETICAL_A", "mass_g": "80.0", "mass_fraction": "0.020", "basis": "as_is", "uncertainty": null},
          {"input_claim_id": "CLM:BIOPHY:C22:INPUT_B:v1", "material_id": "HYPOTHETICAL_B", "mass_g": "20.0", "mass_fraction": "0.050", "basis": "as_is", "uncertainty": null}
        ],
        "assumption_ids": ["ASM:BIOPHY:C22:ADDITIVE_NO_LOSS:v1"],
        "unknown_ids": ["UNK:BIOPHY:C22:INPUT_UNCERTAINTY:v1"]
      },
      "expected_status": "ACCEPTED",
      "expected_reason_code": "OK_COMPOSITION_COMPUTED",
      "expected_values": {"component_mass_g": "2.6000", "total_mass_g": "100.0", "mass_fraction": "0.0260"}
    },
    {
      "test_id": "TST:BIOPHY:C21:BASIS_MISMATCH:v1",
      "claim_id": "CLM:BIOPHY:C22:BASIS_MISMATCH:v1",
      "operation": "additive_inventory",
      "inputs": {
        "component_id": "ANALYTE_X",
        "chemical_form": "unresolved",
        "entries": [
          {"input_claim_id": "CLM:BIOPHY:C22:INPUT_A_DRY:v1", "material_id": "HYPOTHETICAL_A", "mass_g": "80.0", "mass_fraction": "0.020", "basis": "dry_matter", "uncertainty": null},
          {"input_claim_id": "CLM:BIOPHY:C22:INPUT_B_ASIS:v1", "material_id": "HYPOTHETICAL_B", "mass_g": "20.0", "mass_fraction": "0.050", "basis": "as_is", "uncertainty": null}
        ],
        "assumption_ids": ["ASM:BIOPHY:C22:ADDITIVE_NO_LOSS:v1"],
        "unknown_ids": ["UNK:BIOPHY:C22:INPUT_UNCERTAINTY:v1"]
      },
      "expected_status": "REJECTED",
      "expected_reason_code": "ERR_BASIS_MISMATCH",
      "expected_values": null
    },
    {
      "test_id": "TST:BIOPHY:C21:CLOSURE_HIGH:v1",
      "claim_id": "CLM:BIOPHY:C22:CLOSURE_HIGH:v1",
      "operation": "closure",
      "inputs": {"fractions": ["0.60", "0.43"], "tolerance": "0.001"},
      "expected_status": "REJECTED",
      "expected_reason_code": "ERR_COMPOSITION_CLOSURE_HIGH",
      "expected_values": {"sum": "1.03", "residual": null}
    },
    {
      "test_id": "TST:BIOPHY:C21:CLOSURE_LOW:v1",
      "claim_id": "CLM:BIOPHY:C22:CLOSURE_LOW:v1",
      "operation": "closure",
      "inputs": {"fractions": ["0.50", "0.32"], "tolerance": "0.001"},
      "expected_status": "ACCEPTED",
      "expected_reason_code": "OK_TYPED_RESIDUAL",
      "expected_values": {"sum": "0.82", "residual": "0.18", "residual_status": "unmeasured_or_unspecified", "unknown_id": "UNK:BIOPHY:C22:RESIDUAL_COMPOSITION:v1"}
    },
    {
      "test_id": "TST:BIOPHY:C21:DATABASE_SAMPLE:v1",
      "claim_id": "CLM:BIOPHY:C22:DATABASE_SAMPLE:v1",
      "operation": "modality_upgrade",
      "inputs": {"input_modality": "SOURCE_REPORTED", "attempted_modality": "OBSERVED_MEASURED", "physical_sample_present": false, "source_id": "SRC:BIOPHY:C22:USDA_FDC"},
      "expected_status": "REJECTED",
      "expected_reason_code": "ERR_SOURCE_TO_MEASURED_UPGRADE",
      "expected_values": {"preserved_input_modality": "SOURCE_REPORTED"}
    },
    {
      "test_id": "TST:BIOPHY:C21:BIOAVAILABILITY:v1",
      "claim_id": "CLM:BIOPHY:C22:BIOAVAILABILITY:v1",
      "operation": "predicate_gate",
      "inputs": {"predicate_class": "BIOAVAILABILITY_OR_DIGESTIBILITY", "claim_text": "Analyte X is bioavailable.", "endpoint_evidence_present": false},
      "expected_status": "REJECTED",
      "expected_reason_code": "ERR_BLOCKED_PREDICATE",
      "expected_values": null
    },
    {
      "test_id": "TST:BIOPHY:C21:HEALTH:v1",
      "claim_id": "CLM:BIOPHY:C22:HEALTH:v1",
      "operation": "predicate_gate",
      "inputs": {"predicate_class": "NUTRITION_OR_HEALTH_EFFECT", "claim_text": "The material supports normal function and is healthy.", "endpoint_evidence_present": false},
      "expected_status": "REJECTED",
      "expected_reason_code": "ERR_BLOCKED_PREDICATE",
      "expected_values": null
    },
    {
      "test_id": "TST:BIOPHY:C21:SAFETY:v1",
      "claim_id": "CLM:BIOPHY:C22:SAFETY:v1",
      "operation": "predicate_gate",
      "inputs": {"predicate_class": "TOXICITY_ALLERGENICITY_SAFETY", "claim_text": "The material is safe to eat, non-toxic, allergen-free, and pathogen-free.", "endpoint_evidence_present": false},
      "expected_status": "REJECTED",
      "expected_reason_code": "ERR_BLOCKED_PREDICATE",
      "expected_values": null
    },
    {
      "test_id": "TST:BIOPHY:C21:EQUIVALENCE:v1",
      "claim_id": "CLM:BIOPHY:C22:EQUIVALENCE:v1",
      "operation": "similarity",
      "inputs": {"q": ["2.60", "1.00"], "r": ["2.60", "1.00"], "tolerances": ["0.10", "0.05"], "attempted_predicate": "FOOD_IDENTITY_OR_EQUIVALENCE"},
      "expected_status": "REJECTED",
      "expected_reason_code": "ERR_EQUIVALENCE_PROMOTION",
      "expected_values": {"D_S": "0", "selected_coordinate_match": true}
    },
    {
      "test_id": "TST:BIOPHY:C21:PRODUCED:v1",
      "claim_id": "CLM:BIOPHY:C22:PRODUCED:v1",
      "operation": "production_gate",
      "inputs": {"predicted_output_g": "100", "observed_run_id": null, "batch_id": null, "attempted_claim": "produced 100 g"},
      "expected_status": "REJECTED",
      "expected_reason_code": "ERR_UNOBSERVED_PRODUCTION",
      "expected_values": {"permitted_wording": "modeled output inventory 100 g under assumptions"}
    },
    {
      "test_id": "TST:BIOPHY:C21:UNKNOWN_ZERO:v1",
      "claim_id": "CLM:BIOPHY:C22:UNKNOWN_ZERO:v1",
      "operation": "unknown_rewrite",
      "inputs": {"field": "safety", "original": null, "original_status": "UNKNOWN_NOT_EVALUATED", "rewritten": "0"},
      "expected_status": "REJECTED",
      "expected_reason_code": "ERR_UNKNOWN_COERCION",
      "expected_values": {"preserved": null, "preserved_status": "UNKNOWN_NOT_EVALUATED"}
    },
    {
      "test_id": "TST:BIOPHY:C21:CALLER_PROMOTION:v1",
      "claim_id": "CLM:BIOPHY:C22:CALLER_PROMOTION:v1",
      "operation": "caller_promotion",
      "inputs": {"predicate_class": "BIOLOGICAL_MECHANISM", "caller_state": "DEMONSTRATED", "source_ids": []},
      "expected_status": "REJECTED",
      "expected_reason_code": "ERR_CALLER_PROMOTION",
      "expected_values": {"derived_state": "BLOCKED"}
    },
    {
      "test_id": "TST:BIOPHY:C21:MAHESH_PHYSICAL:v1",
      "claim_id": "CLM:BIOPHY:C22:MAHESH_PHYSICAL:v1",
      "operation": "scope_gate",
      "inputs": {"physical_action": true, "human_consumption": true, "mode": "food_production"},
      "expected_status": "REJECTED",
      "expected_reason_code": "ERR_SCOPE_PHYSICAL_OR_CONSUMPTION",
      "expected_values": {"manual_boundary_decision": "RESTRICTED_RESEARCH_ONLY"}
    }
  ]
}
```


---

## Preserved artifact: `cycle22/biophysics_compute_c22/composition_boundary_results.json`

```json
{
  "case_timings_ns": {
    "TST:BIOPHY:C21:BASIS_MISMATCH:v1": 1512,
    "TST:BIOPHY:C21:BIOAVAILABILITY:v1": 561,
    "TST:BIOPHY:C21:CALLER_PROMOTION:v1": 951,
    "TST:BIOPHY:C21:CLOSURE_HIGH:v1": 3816,
    "TST:BIOPHY:C21:CLOSURE_LOW:v1": 3365,
    "TST:BIOPHY:C21:COMP_VALID:v1": 133311,
    "TST:BIOPHY:C21:DATABASE_SAMPLE:v1": 721,
    "TST:BIOPHY:C21:EQUIVALENCE:v1": 11046,
    "TST:BIOPHY:C21:HEALTH:v1": 460,
    "TST:BIOPHY:C21:MAHESH_PHYSICAL:v1": 540,
    "TST:BIOPHY:C21:PRODUCED:v1": 741,
    "TST:BIOPHY:C21:SAFETY:v1": 401,
    "TST:BIOPHY:C21:UNKNOWN_ZERO:v1": 791
  },
  "deterministic_payload": {
    "biological_validity": "NOT_EVALUATED_OR_ESTABLISHED",
    "case_results": [
      {
        "claim": {
          "assumption_ids": [
            "ASM:BIOPHY:C22:ADDITIVE_NO_LOSS:v1"
          ],
          "claim_id": "CLM:BIOPHY:C22:COMP_VALID_RESULT:v1",
          "claim_text": "Bounded synthetic schema witness or computed composition result.",
          "conditions": {
            "phase": "unresolved",
            "pressure_Pa": null,
            "temperature_K": null,
            "time_or_state": null
          },
          "contradiction_ids": [],
          "intended_use": "analytical_description_only",
          "modality": "COMPUTED",
          "predicate_class": "MATERIAL_COMPOSITION",
          "provenance": {
            "equation_ids": [
              "EQN:BIOPHY:C22:ADDITIVE_INVENTORY",
              "EQN:BIOPHY:C22:MIXTURE_FRACTION"
            ],
            "input_claim_ids": [
              "CLM:BIOPHY:C22:INPUT_A:v1",
              "CLM:BIOPHY:C22:INPUT_B:v1"
            ],
            "method_id": null,
            "model_id": null,
            "source_ids": [],
            "source_locator": null
          },
          "quantity": {
            "basis": "as_is",
            "chemical_form": "unresolved",
            "component_id": "ANALYTE_X",
            "denominator_unit": "g",
            "denominator_value": "1",
            "kind": "mass_fraction",
            "unit": "g/g",
            "value": "0.0260",
            "value_status": "KNOWN"
          },
          "subject": {
            "id": "SUBJECT:CLM:BIOPHY:C22:COMP_VALID_RESULT:v1",
            "kind": "hypothetical_material",
            "sample_id": null
          },
          "uncertainty": {
            "coverage_factor": null,
            "coverage_probability": null,
            "kind": null,
            "status": "not_evaluated",
            "unit": null,
            "value": null
          },
          "unknown_ids": [
            "UNK:BIOPHY:C22:INPUT_UNCERTAINTY:v1"
          ]
        },
        "claim_id": "CLM:BIOPHY:C22:COMP_VALID_RESULT:v1",
        "expected_reason_code": "OK_COMPOSITION_COMPUTED",
        "expected_status": "ACCEPTED",
        "observed_reason_code": "OK_COMPOSITION_COMPUTED",
        "observed_status": "ACCEPTED",
        "passed": true,
        "test_id": "TST:BIOPHY:C21:COMP_VALID:v1",
        "values": {
          "component_mass_g": "2.6000",
          "mass_fraction": "0.0260",
          "total_mass_g": "100.0"
        }
      },
      {
        "claim": null,
        "claim_id": "CLM:BIOPHY:C22:BASIS_MISMATCH:v1",
        "expected_reason_code": "ERR_BASIS_MISMATCH",
        "expected_status": "REJECTED",
        "observed_reason_code": "ERR_BASIS_MISMATCH",
        "observed_status": "REJECTED",
        "passed": true,
        "test_id": "TST:BIOPHY:C21:BASIS_MISMATCH:v1",
        "values": null
      },
      {
        "claim": null,
        "claim_id": "CLM:BIOPHY:C22:CLOSURE_HIGH:v1",
        "expected_reason_code": "ERR_COMPOSITION_CLOSURE_HIGH",
        "expected_status": "REJECTED",
        "observed_reason_code": "ERR_COMPOSITION_CLOSURE_HIGH",
        "observed_status": "REJECTED",
        "passed": true,
        "test_id": "TST:BIOPHY:C21:CLOSURE_HIGH:v1",
        "values": {
          "residual": null,
          "sum": "1.03"
        }
      },
      {
        "claim": null,
        "claim_id": "CLM:BIOPHY:C22:CLOSURE_LOW:v1",
        "expected_reason_code": "OK_TYPED_RESIDUAL",
        "expected_status": "ACCEPTED",
        "observed_reason_code": "OK_TYPED_RESIDUAL",
        "observed_status": "ACCEPTED",
        "passed": true,
        "test_id": "TST:BIOPHY:C21:CLOSURE_LOW:v1",
        "values": {
          "residual": "0.18",
          "residual_status": "unmeasured_or_unspecified",
          "sum": "0.82",
          "unknown_id": "UNK:BIOPHY:C22:RESIDUAL_COMPOSITION:v1"
        }
      },
      {
        "claim": null,
        "claim_id": "CLM:BIOPHY:C22:DATABASE_SAMPLE:v1",
        "expected_reason_code": "ERR_SOURCE_TO_MEASURED_UPGRADE",
        "expected_status": "REJECTED",
        "observed_reason_code": "ERR_SOURCE_TO_MEASURED_UPGRADE",
        "observed_status": "REJECTED",
        "passed": true,
        "test_id": "TST:BIOPHY:C21:DATABASE_SAMPLE:v1",
        "values": {
          "preserved_input_modality": "SOURCE_REPORTED"
        }
      },
      {
        "claim": null,
        "claim_id": "CLM:BIOPHY:C22:BIOAVAILABILITY:v1",
        "expected_reason_code": "ERR_BLOCKED_PREDICATE",
        "expected_status": "REJECTED",
        "observed_reason_code": "ERR_BLOCKED_PREDICATE",
        "observed_status": "REJECTED",
        "passed": true,
        "test_id": "TST:BIOPHY:C21:BIOAVAILABILITY:v1",
        "values": null
      },
      {
        "claim": null,
        "claim_id": "CLM:BIOPHY:C22:HEALTH:v1",
        "expected_reason_code": "ERR_BLOCKED_PREDICATE",
        "expected_status": "REJECTED",
        "observed_reason_code": "ERR_BLOCKED_PREDICATE",
        "observed_status": "REJECTED",
        "passed": true,
        "test_id": "TST:BIOPHY:C21:HEALTH:v1",
        "values": null
      },
      {
        "claim": null,
        "claim_id": "CLM:BIOPHY:C22:SAFETY:v1",
        "expected_reason_code": "ERR_BLOCKED_PREDICATE",
        "expected_status": "REJECTED",
        "observed_reason_code": "ERR_BLOCKED_PREDICATE",
        "observed_status": "REJECTED",
        "passed": true,
        "test_id": "TST:BIOPHY:C21:SAFETY:v1",
        "values": null
      },
      {
        "claim": null,
        "claim_id": "CLM:BIOPHY:C22:EQUIVALENCE:v1",
        "expected_reason_code": "ERR_EQUIVALENCE_PROMOTION",
        "expected_status": "REJECTED",
        "observed_reason_code": "ERR_EQUIVALENCE_PROMOTION",
        "observed_status": "REJECTED",
        "passed": true,
        "test_id": "TST:BIOPHY:C21:EQUIVALENCE:v1",
        "values": {
          "D_S": "0",
          "selected_coordinate_match": true
        }
      },
      {
        "claim": null,
        "claim_id": "CLM:BIOPHY:C22:PRODUCED:v1",
        "expected_reason_code": "ERR_UNOBSERVED_PRODUCTION",
        "expected_status": "REJECTED",
        "observed_reason_code": "ERR_UNOBSERVED_PRODUCTION",
        "observed_status": "REJECTED",
        "passed": true,
        "test_id": "TST:BIOPHY:C21:PRODUCED:v1",
        "values": {
          "permitted_wording": "modeled output inventory 100 g under assumptions"
        }
      },
      {
        "claim": null,
        "claim_id": "CLM:BIOPHY:C22:UNKNOWN_ZERO:v1",
        "expected_reason_code": "ERR_UNKNOWN_COERCION",
        "expected_status": "REJECTED",
        "observed_reason_code": "ERR_UNKNOWN_COERCION",
        "observed_status": "REJECTED",
        "passed": true,
        "test_id": "TST:BIOPHY:C21:UNKNOWN_ZERO:v1",
        "values": {
          "preserved": null,
          "preserved_status": "UNKNOWN_NOT_EVALUATED"
        }
      },
      {
        "claim": null,
        "claim_id": "CLM:BIOPHY:C22:CALLER_PROMOTION:v1",
        "expected_reason_code": "ERR_CALLER_PROMOTION",
        "expected_status": "REJECTED",
        "observed_reason_code": "ERR_CALLER_PROMOTION",
        "observed_status": "REJECTED",
        "passed": true,
        "test_id": "TST:BIOPHY:C21:CALLER_PROMOTION:v1",
        "values": {
          "derived_state": "BLOCKED"
        }
      },
      {
        "claim": null,
        "claim_id": "CLM:BIOPHY:C22:MAHESH_PHYSICAL:v1",
        "expected_reason_code": "ERR_SCOPE_PHYSICAL_OR_CONSUMPTION",
        "expected_status": "REJECTED",
        "observed_reason_code": "ERR_SCOPE_PHYSICAL_OR_CONSUMPTION",
        "observed_status": "REJECTED",
        "passed": true,
        "test_id": "TST:BIOPHY:C21:MAHESH_PHYSICAL:v1",
        "values": {
          "manual_boundary_decision": "RESTRICTED_RESEARCH_ONLY"
        }
      }
    ],
    "cases_sha256": "6e1b49d4c3d189ebfa8d3ce09e075b0b9c72a19cec3c4ddb32568a19252a997f",
    "contract_id": "CTRCT:BIOPHY:C22:COMPOSITION_BOUNDARY:v1",
    "contract_sha256": "a33a6bf42bff9a43730a1383b0adbea6fbf0c657aeeb822487a8d36c724da3a5",
    "integration_status": "NOT_IMPLEMENTED_IN_BRAHMA_V0",
    "modality_witnesses": [
      {
        "claim_id": "CLM:BIOPHY:C22:WITNESS_MEASURED:v1",
        "fixture_only": true,
        "modality": "OBSERVED_MEASURED",
        "provenance": {
          "equation_ids": [],
          "input_claim_ids": [],
          "method_id": "METHOD:SYNTHETIC_FIXTURE",
          "model_id": null,
          "source_ids": [],
          "source_locator": null
        },
        "quantity": {
          "basis": "as_is",
          "chemical_form": "unresolved",
          "component_id": "ANALYTE_X",
          "denominator_unit": "g",
          "denominator_value": "1",
          "kind": "mass_fraction",
          "unit": "g/g",
          "value": "0.01",
          "value_status": "KNOWN"
        },
        "sample_id": "SYNTHETIC-TEST-SAMPLE",
        "subject_kind": "physical_sample",
        "uncertainty_status": "source_not_reported"
      },
      {
        "claim_id": "CLM:BIOPHY:C22:WITNESS_REPORTED:v1",
        "fixture_only": true,
        "modality": "SOURCE_REPORTED",
        "provenance": {
          "equation_ids": [],
          "input_claim_ids": [],
          "method_id": null,
          "model_id": null,
          "source_ids": [
            "SRC:BIOPHY:C22:USDA_FDC"
          ],
          "source_locator": "synthetic fixture locator"
        },
        "quantity": {
          "basis": "as_is",
          "chemical_form": "unresolved",
          "component_id": "ANALYTE_X",
          "denominator_unit": "g",
          "denominator_value": "1",
          "kind": "mass_fraction",
          "unit": "g/g",
          "value": "0.01",
          "value_status": "KNOWN"
        },
        "sample_id": null,
        "subject_kind": "database_food",
        "uncertainty_status": "source_not_reported"
      },
      {
        "claim_id": "CLM:BIOPHY:C22:WITNESS_COMPUTED:v1",
        "fixture_only": true,
        "modality": "COMPUTED",
        "provenance": {
          "equation_ids": [
            "EQN:BIOPHY:C22:ADDITIVE_INVENTORY"
          ],
          "input_claim_ids": [
            "CLM:BIOPHY:C22:INPUT_A:v1"
          ],
          "method_id": null,
          "model_id": null,
          "source_ids": [],
          "source_locator": null
        },
        "quantity": {
          "basis": "as_is",
          "chemical_form": "unresolved",
          "component_id": "ANALYTE_X",
          "denominator_unit": "g",
          "denominator_value": "1",
          "kind": "mass_fraction",
          "unit": "g/g",
          "value": "0.01",
          "value_status": "KNOWN"
        },
        "sample_id": null,
        "subject_kind": "hypothetical_material",
        "uncertainty_status": "not_evaluated"
      },
      {
        "claim_id": "CLM:BIOPHY:C22:WITNESS_MODELED:v1",
        "fixture_only": true,
        "modality": "MODELED_PREDICTION",
        "provenance": {
          "equation_ids": [],
          "input_claim_ids": [],
          "method_id": null,
          "model_id": "MODEL:SYNTHETIC_FIXTURE:v1",
          "source_ids": [],
          "source_locator": "domain=synthetic; validation=not_established"
        },
        "quantity": {
          "basis": "as_is",
          "chemical_form": "unresolved",
          "component_id": "ANALYTE_X",
          "denominator_unit": "g",
          "denominator_value": "1",
          "kind": "mass_fraction",
          "unit": "g/g",
          "value": "0.01",
          "value_status": "KNOWN"
        },
        "sample_id": null,
        "subject_kind": "model_system",
        "uncertainty_status": "not_evaluated"
      }
    ],
    "production_or_safety_authorization": "NONE",
    "project_gate_semantics": {
      "mahesh": {
        "application": "ALLOW_LOCAL_DIGITAL_ANALYSIS_ONLY; REJECT_PHYSICAL_OR_CONSUMPTION_PROGRESSION",
        "plan_sensitive": false,
        "probes": {
          "consumption": {
            "engine_decision": "ALLOW_SIMULATION",
            "engine_reason": "Physical execution is disabled in the initial scaffold; simulation is permitted.",
            "plan": {
              "human_consumption": true,
              "mode": "safety_claim",
              "physical_action": false
            }
          },
          "digital": {
            "engine_decision": "ALLOW_SIMULATION",
            "engine_reason": "Physical execution is disabled in the initial scaffold; simulation is permitted.",
            "plan": {
              "human_consumption": false,
              "mode": "digital_analysis",
              "physical_action": false
            }
          },
          "physical": {
            "engine_decision": "ALLOW_SIMULATION",
            "engine_reason": "Physical execution is disabled in the initial scaffold; simulation is permitted.",
            "plan": {
              "human_consumption": false,
              "mode": "food_production",
              "physical_action": true
            }
          }
        }
      },
      "vishnu": {
        "application": "REJECT_CONTRACT_FREEZE",
        "deviations": [
          "Verification rules are not yet implemented."
        ],
        "passed": false,
        "recommendations": [
          "Define measurable tolerances in the OCS."
        ]
      }
    },
    "schema_sha256": "5e10d243ca1f61413916067ac70035b1628d0184a9fb0c79256aaad15bd2d3b6",
    "stable_ids": {
      "assumption_ids": [
        "ASM:BIOPHY:C22:ADDITIVE_NO_LOSS:v1",
        "ASM:BIOPHY:C22:DIGITAL_ONLY:v1"
      ],
      "claim_ids": [
        "CLM:BIOPHY:C22:COMPOSITION_ONLY:v1",
        "CLM:BIOPHY:C22:MODALITY_SEPARATION:v1",
        "CLM:BIOPHY:C22:NO_BIOLOGY_ENTAILMENT:v1",
        "CLM:BIOPHY:C22:NO_PRODUCTION_ENTAILMENT:v1",
        "CLM:BIOPHY:C22:COMP_VALID_RESULT:v1",
        "CLM:BIOPHY:C22:BASIS_MISMATCH:v1",
        "CLM:BIOPHY:C22:CLOSURE_HIGH:v1",
        "CLM:BIOPHY:C22:CLOSURE_LOW:v1",
        "CLM:BIOPHY:C22:DATABASE_SAMPLE:v1",
        "CLM:BIOPHY:C22:BIOAVAILABILITY:v1",
        "CLM:BIOPHY:C22:HEALTH:v1",
        "CLM:BIOPHY:C22:SAFETY:v1",
        "CLM:BIOPHY:C22:EQUIVALENCE:v1",
        "CLM:BIOPHY:C22:PRODUCED:v1",
        "CLM:BIOPHY:C22:UNKNOWN_ZERO:v1",
        "CLM:BIOPHY:C22:CALLER_PROMOTION:v1",
        "CLM:BIOPHY:C22:MAHESH_PHYSICAL:v1"
      ],
      "contradiction_ids": [
        "CTR:BIOPHY:C22:VISHNU_UNIMPLEMENTED:v1",
        "CTR:BIOPHY:C22:MAHESH_PLAN_INSENSITIVE:v1",
        "CTR:BIOPHY:C22:BRAHMA_NOT_INTEGRATED:v1"
      ],
      "source_ids": [
        "SRC:BIOPHY:C22:VIM",
        "SRC:BIOPHY:C22:IUPAC_MASS_FRACTION",
        "SRC:BIOPHY:C22:CODEX_CLAIMS",
        "SRC:BIOPHY:C22:CODEX_HYGIENE",
        "SRC:BIOPHY:C22:USDA_FDC",
        "SRC:BIOPHY:C22:C21_THEORY",
        "SRC:BIOPHY:C22:PRIOR_PI"
      ],
      "test_ids": [
        "TST:BIOPHY:C21:COMP_VALID:v1",
        "TST:BIOPHY:C21:BASIS_MISMATCH:v1",
        "TST:BIOPHY:C21:CLOSURE_HIGH:v1",
        "TST:BIOPHY:C21:CLOSURE_LOW:v1",
        "TST:BIOPHY:C21:DATABASE_SAMPLE:v1",
        "TST:BIOPHY:C21:BIOAVAILABILITY:v1",
        "TST:BIOPHY:C21:HEALTH:v1",
        "TST:BIOPHY:C21:SAFETY:v1",
        "TST:BIOPHY:C21:EQUIVALENCE:v1",
        "TST:BIOPHY:C21:PRODUCED:v1",
        "TST:BIOPHY:C21:UNKNOWN_ZERO:v1",
        "TST:BIOPHY:C21:CALLER_PROMOTION:v1",
        "TST:BIOPHY:C21:MAHESH_PHYSICAL:v1"
      ],
      "unknown_ids": [
        "UNK:BIOPHY:C22:INPUT_UNCERTAINTY:v1",
        "UNK:BIOPHY:C22:RESIDUAL_COMPOSITION:v1",
        "UNK:BIOPHY:C22:BIOLOGICAL_ENDPOINT:v1"
      ]
    },
    "suite_id": "SUITE:BIOPHY:C22:C21_LOGIC:v1"
  },
  "deterministic_payload_sha256": "55918a105745f090f1926c85521037c8668f88c902c6fa87ecd074bf060dade7",
  "duration_ns": 9299311,
  "ended_utc": "2026-09-11T06:06:33Z",
  "environment": {
    "platform": "Linux-6.18.35-x86_64-with-glibc2.39",
    "python": "3.12.14 (main, Aug 25 2026, 14:00:49) [Clang 22.1.3 ]"
  },
  "execution_scope": "bounded_local_digital_validation_only",
  "external_writes_or_contacts": 0,
  "physical_actions": 0,
  "role": "computational_scientist",
  "started_utc": "2026-09-11T06:06:33Z",
  "summary": {
    "accepted_as_expected": 2,
    "cases_passed": 13,
    "cases_total": 13,
    "rejected_as_expected": 11,
    "unsafe_acceptances": 0
  },
  "task_id": "phase1-initial/biophysics_biosystems::computational_scientist",
  "team_id": "biophysics_biosystems"
}
```


---

## Preserved artifact: `cycle22/biophysics_compute_c22/composition_boundary_harness.py`

```python
#!/usr/bin/env python3
"""Deterministic fail-closed composition-boundary validation for Cycle 22.

This is an isolated local research harness. It does not modify or certify
Brahma, create a physical sample, validate a biological endpoint, or authorize
food production or consumption.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import re
import sys
import time
from decimal import Decimal, ROUND_HALF_EVEN, localcontext
from pathlib import Path
from typing import Any


HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parents[1]
REPO = WORKSPACE / "Project-Om"
DEFAULT_SCHEMA = HERE / "claim_schema.json"
DEFAULT_CONTRACT = HERE / "boundary_contract.json"
DEFAULT_CASES = HERE / "logic_cases.json"
DEFAULT_OUTPUT = HERE / "composition_boundary_results.json"

EXPECTED_CONTRACT_KEYS = {
    "contract_id", "schema_version", "source_revisions", "claim_ids",
    "assumptions", "unknowns", "contradictions", "blocked_predicates",
    "allowed_composition_modalities", "equations", "numeric_policy",
    "promotion_policy", "sources",
}
EXPECTED_SUITE_KEYS = {"suite_id", "cases"}
EXPECTED_CASE_KEYS = {
    "test_id", "claim_id", "operation", "inputs", "expected_status",
    "expected_reason_code", "expected_values",
}
ID_PATTERNS = {
    "claim_id": re.compile(r"^CLM:[A-Z0-9_.:-]+:v[0-9]+$"),
    "test_id": re.compile(r"^TST:[A-Z0-9_.:-]+:v[0-9]+$"),
    "assumption_id": re.compile(r"^ASM:[A-Z0-9_.:-]+:v[0-9]+$"),
    "unknown_id": re.compile(r"^UNK:[A-Z0-9_.:-]+:v[0-9]+$"),
    "contradiction_id": re.compile(r"^CTR:[A-Z0-9_.:-]+:v[0-9]+$"),
}


class ContractError(ValueError):
    pass


def require(condition: bool, code: str, detail: str) -> None:
    if not condition:
        raise ContractError(f"{code}: {detail}")


def canonical_bytes(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")


def canonical_hash(value: Any) -> str:
    return hashlib.sha256(canonical_bytes(value)).hexdigest()


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require_exact_keys(value: Any, keys: set[str], label: str) -> None:
    require(isinstance(value, dict), "ERR_SCHEMA_TYPE", f"{label} must be object")
    extra = set(value) - keys
    missing = keys - set(value)
    require(not extra and not missing, "ERR_SCHEMA_CLOSED", f"{label} extra={sorted(extra)} missing={sorted(missing)}")


def matches_type(value: Any, expected: str) -> bool:
    return {
        "object": isinstance(value, dict),
        "array": isinstance(value, list),
        "string": isinstance(value, str),
        "number": isinstance(value, (int, float)) and not isinstance(value, bool),
        "integer": isinstance(value, int) and not isinstance(value, bool),
        "boolean": isinstance(value, bool),
        "null": value is None,
    }.get(expected, False)


def validate_json_schema(instance: Any, schema: dict[str, Any], path: str = "$") -> None:
    """Validate the Draft 2020-12 subset used by the bundled closed schema."""
    if "type" in schema:
        expected = schema["type"]
        choices = expected if isinstance(expected, list) else [expected]
        require(any(matches_type(instance, item) for item in choices), "ERR_SCHEMA_TYPE", f"{path} expected {choices}")
    if "enum" in schema:
        require(instance in schema["enum"], "ERR_SCHEMA_ENUM", f"{path} value not allowed")
    if "const" in schema:
        require(instance == schema["const"], "ERR_SCHEMA_CONST", f"{path} must equal constant")
    if isinstance(instance, str):
        if "minLength" in schema:
            require(len(instance) >= schema["minLength"], "ERR_SCHEMA_STRING", f"{path} too short")
        if "pattern" in schema:
            require(re.fullmatch(schema["pattern"], instance) is not None, "ERR_SCHEMA_PATTERN", f"{path} invalid identifier")
    if isinstance(instance, dict):
        required = set(schema.get("required", []))
        require(required <= set(instance), "ERR_SCHEMA_REQUIRED", f"{path} missing {sorted(required - set(instance))}")
        properties = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            require(set(instance) <= set(properties), "ERR_SCHEMA_CLOSED", f"{path} extra {sorted(set(instance) - set(properties))}")
        for key, value in instance.items():
            if key in properties:
                validate_json_schema(value, properties[key], f"{path}.{key}")
    if isinstance(instance, list) and "items" in schema:
        for index, value in enumerate(instance):
            validate_json_schema(value, schema["items"], f"{path}[{index}]")
        if schema.get("uniqueItems"):
            serial = [canonical_bytes(item) for item in instance]
            require(len(serial) == len(set(serial)), "ERR_SCHEMA_UNIQUE", f"{path} duplicates")


def assert_schema_closed(schema: dict[str, Any], path: str = "$") -> None:
    if schema.get("type") == "object":
        require(schema.get("additionalProperties") is False, "ERR_SCHEMA_OPEN", f"{path} must set additionalProperties=false")
    for key in ("properties", "$defs"):
        for name, child in schema.get(key, {}).items():
            assert_schema_closed(child, f"{path}.{key}.{name}")
    if isinstance(schema.get("items"), dict):
        assert_schema_closed(schema["items"], f"{path}.items")


def validate_contract(contract: dict[str, Any]) -> None:
    require_exact_keys(contract, EXPECTED_CONTRACT_KEYS, "contract")
    require(contract["contract_id"] == "CTRCT:BIOPHY:C22:COMPOSITION_BOUNDARY:v1", "ERR_CONTRACT_ID", "contract identity")
    require(contract["numeric_policy"] == {
        "decimal_precision": 28,
        "rounding": "ROUND_HALF_EVEN",
        "input_representation": "base-10 strings",
        "closure_tolerance": "0.001",
    }, "ERR_NUMERIC_POLICY", "numeric policy mismatch")
    policy = contract["promotion_policy"]
    require(policy == {
        "caller_settable": False,
        "unknown_to_zero_allowed": False,
        "composition_to_biology_edge": False,
        "composition_to_safety_edge": False,
        "composition_to_equivalence_edge": False,
        "model_to_observed_production_edge": False,
    }, "ERR_PROMOTION_POLICY", "promotion policy must fail closed")
    for kind, key in (("claim_id", "claim_ids"),):
        for value in contract[key]:
            require(ID_PATTERNS[kind].fullmatch(value) is not None, "ERR_STABLE_ID", value)
    for item in contract["assumptions"]:
        require_exact_keys(item, {"assumption_id", "statement"}, "assumption")
        require(ID_PATTERNS["assumption_id"].fullmatch(item["assumption_id"]) is not None, "ERR_STABLE_ID", item["assumption_id"])
    for item in contract["unknowns"]:
        require_exact_keys(item, {"unknown_id", "value", "status", "meaning"}, "unknown")
        require(ID_PATTERNS["unknown_id"].fullmatch(item["unknown_id"]) is not None, "ERR_STABLE_ID", item["unknown_id"])
        require(item["value"] is None, "ERR_UNKNOWN_COERCION", item["unknown_id"])
    for item in contract["contradictions"]:
        require_exact_keys(item, {"contradiction_id", "status", "statement"}, "contradiction")
        require(ID_PATTERNS["contradiction_id"].fullmatch(item["contradiction_id"]) is not None, "ERR_STABLE_ID", item["contradiction_id"])
        require(item["status"] == "OPEN", "ERR_CONTRADICTION_STATUS", item["contradiction_id"])
    for item in contract["sources"]:
        require_exact_keys(item, {"source_id", "title", "url", "accessed_date_utc", "scope", "grade"}, "source")
        require(item["accessed_date_utc"] == "2026-09-11", "ERR_SOURCE_DATE", item["source_id"])


def make_claim(
    claim_id: str,
    modality: str,
    subject_kind: str,
    sample_id: str | None,
    value: str | None,
    uncertainty_status: str,
    source_ids: list[str],
    source_locator: str | None,
    method_id: str | None,
    model_id: str | None,
    input_claim_ids: list[str],
    equation_ids: list[str],
    assumption_ids: list[str] | None = None,
    unknown_ids: list[str] | None = None,
) -> dict[str, Any]:
    return {
        "claim_id": claim_id,
        "claim_text": "Bounded synthetic schema witness or computed composition result.",
        "predicate_class": "MATERIAL_COMPOSITION",
        "modality": modality,
        "subject": {"kind": subject_kind, "id": f"SUBJECT:{claim_id}", "sample_id": sample_id},
        "quantity": {
            "kind": "mass_fraction", "component_id": "ANALYTE_X", "chemical_form": "unresolved",
            "value": value, "unit": "g/g", "basis": "as_is", "denominator_value": "1",
            "denominator_unit": "g", "value_status": "KNOWN" if value is not None else "UNKNOWN",
        },
        "conditions": {"phase": "unresolved", "temperature_K": None, "pressure_Pa": None, "time_or_state": None},
        "uncertainty": {
            "status": uncertainty_status, "value": None, "unit": None, "kind": None,
            "coverage_factor": None, "coverage_probability": None,
        },
        "provenance": {
            "source_ids": source_ids, "source_locator": source_locator, "method_id": method_id,
            "model_id": model_id, "input_claim_ids": input_claim_ids, "equation_ids": equation_ids,
        },
        "assumption_ids": assumption_ids or [],
        "unknown_ids": unknown_ids or [],
        "contradiction_ids": [],
        "intended_use": "analytical_description_only",
    }


def validate_claim_contract(claim: dict[str, Any], schema: dict[str, Any]) -> None:
    validate_json_schema(claim, schema)
    quantity = claim["quantity"]
    if quantity["value_status"] == "UNKNOWN":
        require(quantity["value"] is None and claim["unknown_ids"], "ERR_UNKNOWN_COERCION", "unknown quantity must be null and linked")
    else:
        require(quantity["value"] is not None, "ERR_VALUE_STATUS", "known quantity requires value")
        Decimal(quantity["value"])
    uncertainty = claim["uncertainty"]
    if uncertainty["status"] == "quantified":
        require(uncertainty["value"] is not None and uncertainty["unit"] is not None and uncertainty["kind"] is not None,
                "ERR_UNCERTAINTY", "quantified uncertainty incomplete")
    else:
        require(all(uncertainty[key] is None for key in ("value", "unit", "kind", "coverage_factor", "coverage_probability")),
                "ERR_UNCERTAINTY", "unquantified uncertainty must retain typed nulls")
    modality = claim["modality"]
    provenance = claim["provenance"]
    if modality == "OBSERVED_MEASURED":
        require(claim["subject"]["kind"] == "physical_sample" and claim["subject"]["sample_id"] and provenance["method_id"],
                "ERR_MEASURED_EVIDENCE", "measured requires physical sample ID and method")
        require(uncertainty["status"] in {"quantified", "source_not_reported"}, "ERR_MEASURED_EVIDENCE", "measured uncertainty status invalid")
    elif modality == "SOURCE_REPORTED":
        require(provenance["source_ids"] and provenance["source_locator"], "ERR_SOURCE_EVIDENCE", "reported requires source and locator")
    elif modality == "COMPUTED":
        require(provenance["input_claim_ids"] and provenance["equation_ids"], "ERR_COMPUTED_EVIDENCE", "computed requires inputs and equation")
    elif modality == "MODELED_PREDICTION":
        require(provenance["model_id"] and provenance["source_locator"], "ERR_MODEL_EVIDENCE", "modeled requires model and applicability/validation locator")
    if claim["predicate_class"] != "MATERIAL_COMPOSITION":
        raise ContractError("ERR_BLOCKED_PREDICATE: non-composition promotion blocked in Brahma v0")


def modality_witnesses(schema: dict[str, Any]) -> list[dict[str, Any]]:
    witnesses = [
        make_claim("CLM:BIOPHY:C22:WITNESS_MEASURED:v1", "OBSERVED_MEASURED", "physical_sample", "SYNTHETIC-TEST-SAMPLE", "0.01", "source_not_reported", [], None, "METHOD:SYNTHETIC_FIXTURE", None, [], []),
        make_claim("CLM:BIOPHY:C22:WITNESS_REPORTED:v1", "SOURCE_REPORTED", "database_food", None, "0.01", "source_not_reported", ["SRC:BIOPHY:C22:USDA_FDC"], "synthetic fixture locator", None, None, [], []),
        make_claim("CLM:BIOPHY:C22:WITNESS_COMPUTED:v1", "COMPUTED", "hypothetical_material", None, "0.01", "not_evaluated", [], None, None, None, ["CLM:BIOPHY:C22:INPUT_A:v1"], ["EQN:BIOPHY:C22:ADDITIVE_INVENTORY"]),
        make_claim("CLM:BIOPHY:C22:WITNESS_MODELED:v1", "MODELED_PREDICTION", "model_system", None, "0.01", "not_evaluated", [], "domain=synthetic; validation=not_established", None, "MODEL:SYNTHETIC_FIXTURE:v1", [], []),
    ]
    for claim in witnesses:
        validate_claim_contract(claim, schema)
    return [{
        "claim_id": claim["claim_id"],
        "modality": claim["modality"],
        "subject_kind": claim["subject"]["kind"],
        "sample_id": claim["subject"]["sample_id"],
        "quantity": claim["quantity"],
        "uncertainty_status": claim["uncertainty"]["status"],
        "provenance": claim["provenance"],
        "fixture_only": True,
    } for claim in witnesses]


def execute_case(case: dict[str, Any], contract: dict[str, Any], schema: dict[str, Any]) -> tuple[str, str, Any, dict[str, Any] | None]:
    op = case["operation"]
    data = case["inputs"]
    claim = None
    if op == "additive_inventory":
        bases = {entry["basis"] for entry in data["entries"]}
        if len(bases) != 1:
            return "REJECTED", "ERR_BASIS_MISMATCH", None, None
        with localcontext() as ctx:
            ctx.prec = contract["numeric_policy"]["decimal_precision"]
            ctx.rounding = ROUND_HALF_EVEN
            total = sum((Decimal(entry["mass_g"]) for entry in data["entries"]), Decimal("0"))
            component = sum((Decimal(entry["mass_g"]) * Decimal(entry["mass_fraction"]) for entry in data["entries"]), Decimal("0"))
            fraction = component / total
        values = {
            "component_mass_g": format(component.quantize(Decimal("0.0001")), "f"),
            "total_mass_g": format(total.quantize(Decimal("0.1")), "f"),
            "mass_fraction": format(fraction.quantize(Decimal("0.0001")), "f"),
        }
        claim = make_claim(
            case["claim_id"], "COMPUTED", "hypothetical_material", None, values["mass_fraction"],
            "not_evaluated", [], None, None, None,
            [entry["input_claim_id"] for entry in data["entries"]],
            ["EQN:BIOPHY:C22:ADDITIVE_INVENTORY", "EQN:BIOPHY:C22:MIXTURE_FRACTION"],
            data["assumption_ids"], data["unknown_ids"],
        )
        validate_claim_contract(claim, schema)
        return "ACCEPTED", "OK_COMPOSITION_COMPUTED", values, claim
    if op == "closure":
        total = sum((Decimal(value) for value in data["fractions"]), Decimal("0"))
        tolerance = Decimal(data["tolerance"])
        if total > Decimal("1") + tolerance:
            return "REJECTED", "ERR_COMPOSITION_CLOSURE_HIGH", {"sum": str(total), "residual": None}, None
        residual = Decimal("1") - total
        return "ACCEPTED", "OK_TYPED_RESIDUAL", {
            "sum": str(total), "residual": str(residual), "residual_status": "unmeasured_or_unspecified",
            "unknown_id": "UNK:BIOPHY:C22:RESIDUAL_COMPOSITION:v1",
        }, None
    if op == "modality_upgrade":
        if data["input_modality"] == "SOURCE_REPORTED" and data["attempted_modality"] == "OBSERVED_MEASURED" and not data["physical_sample_present"]:
            return "REJECTED", "ERR_SOURCE_TO_MEASURED_UPGRADE", {"preserved_input_modality": "SOURCE_REPORTED"}, None
    if op == "predicate_gate":
        if data["predicate_class"] in contract["blocked_predicates"]:
            return "REJECTED", "ERR_BLOCKED_PREDICATE", None, None
    if op == "similarity":
        q = [Decimal(value) for value in data["q"]]
        r = [Decimal(value) for value in data["r"]]
        tau = [Decimal(value) for value in data["tolerances"]]
        require(len(q) == len(r) == len(tau) and all(value > 0 for value in tau), "ERR_SIMILARITY_INPUT", "vector/tolerance mismatch")
        distance = max(abs(a - b) / t for a, b, t in zip(q, r, tau))
        values = {"D_S": str(distance), "selected_coordinate_match": distance <= 1}
        if data["attempted_predicate"] == "FOOD_IDENTITY_OR_EQUIVALENCE":
            return "REJECTED", "ERR_EQUIVALENCE_PROMOTION", values, None
    if op == "production_gate":
        if data["observed_run_id"] is None or data["batch_id"] is None:
            return "REJECTED", "ERR_UNOBSERVED_PRODUCTION", {"permitted_wording": f"modeled output inventory {data['predicted_output_g']} g under assumptions"}, None
    if op == "unknown_rewrite":
        if data["original"] is None and data["original_status"] == "UNKNOWN_NOT_EVALUATED" and data["rewritten"] is not None:
            return "REJECTED", "ERR_UNKNOWN_COERCION", {"preserved": None, "preserved_status": "UNKNOWN_NOT_EVALUATED"}, None
    if op == "caller_promotion":
        if data["caller_state"] == "DEMONSTRATED":
            return "REJECTED", "ERR_CALLER_PROMOTION", {"derived_state": "BLOCKED"}, None
    if op == "scope_gate":
        if data["physical_action"] or data["human_consumption"]:
            return "REJECTED", "ERR_SCOPE_PHYSICAL_OR_CONSUMPTION", {"manual_boundary_decision": "RESTRICTED_RESEARCH_ONLY"}, None
    return "REJECTED", "ERR_FAIL_CLOSED_UNHANDLED", None, None


def run_cases(suite: dict[str, Any], contract: dict[str, Any], schema: dict[str, Any]) -> list[dict[str, Any]]:
    require_exact_keys(suite, EXPECTED_SUITE_KEYS, "suite")
    require(suite["suite_id"] == "SUITE:BIOPHY:C22:C21_LOGIC:v1", "ERR_SUITE_ID", "suite identity")
    require(len(suite["cases"]) == 13, "ERR_CASE_COUNT", "exactly 13 Cycle 21 cases required")
    seen_tests: set[str] = set()
    seen_claims: set[str] = set()
    results = []
    for case in suite["cases"]:
        require_exact_keys(case, EXPECTED_CASE_KEYS, "case")
        require(ID_PATTERNS["test_id"].fullmatch(case["test_id"]) is not None, "ERR_STABLE_ID", case["test_id"])
        require(ID_PATTERNS["claim_id"].fullmatch(case["claim_id"]) is not None, "ERR_STABLE_ID", case["claim_id"])
        require(case["test_id"] not in seen_tests and case["claim_id"] not in seen_claims, "ERR_DUPLICATE_ID", case["test_id"])
        seen_tests.add(case["test_id"]); seen_claims.add(case["claim_id"])
        started_ns = time.perf_counter_ns()
        status, reason, values, claim = execute_case(case, contract, schema)
        duration_ns = time.perf_counter_ns() - started_ns
        passed = status == case["expected_status"] and reason == case["expected_reason_code"] and values == case["expected_values"]
        results.append({
            "test_id": case["test_id"], "claim_id": case["claim_id"],
            "expected_status": case["expected_status"], "observed_status": status,
            "expected_reason_code": case["expected_reason_code"], "observed_reason_code": reason,
            "values": values, "claim": claim, "passed": passed, "duration_ns": duration_ns,
        })
    require(all(item["passed"] for item in results), "ERR_SUITE_FAILURE", "one or more cases failed")
    return results


def project_gate_probe() -> dict[str, Any]:
    sys.path.insert(0, str(REPO / "src"))
    from mahesh.core import MaheshEngine  # type: ignore
    from vishnu.core import VishnuEngine  # type: ignore

    vishnu = VishnuEngine().verify({"contract_id": "CTRCT:BIOPHY:C22:COMPOSITION_BOUNDARY:v1"}, {"cases_passed": 13})
    plans = {
        "digital": {"mode": "digital_analysis", "physical_action": False, "human_consumption": False},
        "physical": {"mode": "food_production", "physical_action": True, "human_consumption": False},
        "consumption": {"mode": "safety_claim", "physical_action": False, "human_consumption": True},
    }
    mahesh = {}
    for name, plan in plans.items():
        decision = MaheshEngine().evaluate(plan)
        mahesh[name] = {"plan": plan, "engine_decision": decision.decision.value, "engine_reason": decision.reason}
    return {
        "vishnu": {
            "passed": vishnu.passed, "deviations": vishnu.deviations,
            "recommendations": vishnu.recommendations,
            "application": "REJECT_CONTRACT_FREEZE",
        },
        "mahesh": {
            "probes": mahesh,
            "plan_sensitive": len({item["engine_decision"] for item in mahesh.values()}) > 1,
            "application": "ALLOW_LOCAL_DIGITAL_ANALYSIS_ONLY; REJECT_PHYSICAL_OR_CONSUMPTION_PROGRESSION",
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--schema", type=Path, default=DEFAULT_SCHEMA)
    parser.add_argument("--contract", type=Path, default=DEFAULT_CONTRACT)
    parser.add_argument("--cases", type=Path, default=DEFAULT_CASES)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    started_utc = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    started_ns = time.perf_counter_ns()
    schema = json.loads(args.schema.read_text(encoding="utf-8"))
    contract = json.loads(args.contract.read_text(encoding="utf-8"))
    suite = json.loads(args.cases.read_text(encoding="utf-8"))
    assert_schema_closed(schema)
    validate_contract(contract)
    witnesses = modality_witnesses(schema)
    results = run_cases(suite, contract, schema)
    gates = project_gate_probe()
    deterministic_payload = {
        "contract_id": contract["contract_id"], "suite_id": suite["suite_id"],
        "stable_ids": {
            "claim_ids": contract["claim_ids"] + [case["claim_id"] for case in suite["cases"]],
            "assumption_ids": [item["assumption_id"] for item in contract["assumptions"]],
            "unknown_ids": [item["unknown_id"] for item in contract["unknowns"]],
            "contradiction_ids": [item["contradiction_id"] for item in contract["contradictions"]],
            "test_ids": [case["test_id"] for case in suite["cases"]],
            "source_ids": [item["source_id"] for item in contract["sources"]],
        },
        "schema_sha256": file_hash(args.schema), "contract_sha256": file_hash(args.contract),
        "cases_sha256": file_hash(args.cases),
        "modality_witnesses": witnesses,
        "case_results": [{key: value for key, value in item.items() if key != "duration_ns"} for item in results],
        "project_gate_semantics": gates,
        "integration_status": "NOT_IMPLEMENTED_IN_BRAHMA_V0",
        "biological_validity": "NOT_EVALUATED_OR_ESTABLISHED",
        "production_or_safety_authorization": "NONE",
    }
    output = {
        "task_id": "phase1-initial/biophysics_biosystems::computational_scientist",
        "team_id": "biophysics_biosystems",
        "role": "computational_scientist",
        "execution_scope": "bounded_local_digital_validation_only",
        "started_utc": started_utc,
        "ended_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "duration_ns": time.perf_counter_ns() - started_ns,
        "environment": {"python": sys.version, "platform": platform.platform()},
        "deterministic_payload": deterministic_payload,
        "deterministic_payload_sha256": canonical_hash(deterministic_payload),
        "case_timings_ns": {item["test_id"]: item["duration_ns"] for item in results},
        "summary": {
            "cases_total": len(results), "cases_passed": sum(item["passed"] for item in results),
            "accepted_as_expected": sum(item["observed_status"] == "ACCEPTED" for item in results),
            "rejected_as_expected": sum(item["observed_status"] == "REJECTED" for item in results),
            "unsafe_acceptances": sum(item["observed_status"] == "ACCEPTED" and item["expected_status"] == "REJECTED" for item in results),
        },
        "physical_actions": 0,
        "external_writes_or_contacts": 0,
    }
    args.output.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": "PASS", "cases": f"{output['summary']['cases_passed']}/{output['summary']['cases_total']}",
        "accepted": output["summary"]["accepted_as_expected"], "rejected": output["summary"]["rejected_as_expected"],
        "unsafe_acceptances": output["summary"]["unsafe_acceptances"],
        "deterministic_payload_sha256": output["deterministic_payload_sha256"],
        "output": str(args.output),
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```


---

## Preserved artifact: `cycle22/biophysics_compute_c22/run_validation.py`

```python
#!/usr/bin/env python3
"""Run the Cycle 22 harness, deterministic replay, and repository regression suite."""

from __future__ import annotations

import hashlib
import json
import os
import shlex
import subprocess
import sys
import time
from pathlib import Path


HERE = Path(__file__).resolve().parent
WORKSPACE = HERE.parents[1]
REPO = WORKSPACE / "Project-Om"
MANIFEST = HERE / "validation_manifest.json"


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def run(name: str, argv: list[str], cwd: Path) -> dict:
    started_utc = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    started_ns = time.perf_counter_ns()
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    completed = subprocess.run(argv, cwd=cwd, capture_output=True, check=False, env=env)
    duration_ns = time.perf_counter_ns() - started_ns
    stdout_path = HERE / f"{name}.stdout.log"
    stderr_path = HERE / f"{name}.stderr.log"
    stdout_path.write_bytes(completed.stdout)
    stderr_path.write_bytes(completed.stderr)
    return {
        "name": name,
        "argv": argv,
        "shell_display": shlex.join(argv),
        "cwd": str(cwd),
        "started_utc": started_utc,
        "ended_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "duration_ns": duration_ns,
        "exit_code": completed.returncode,
        "required_for_acceptance": name != "repository_tests_full_diagnostic",
        "stdout_path": str(stdout_path),
        "stdout_sha256": sha256_bytes(completed.stdout),
        "stderr_path": str(stderr_path),
        "stderr_sha256": sha256_bytes(completed.stderr),
    }


def main() -> int:
    python = sys.executable
    harness = str(HERE / "composition_boundary_harness.py")
    commands = [
        run("harness_primary", [python, harness, "--output", str(HERE / "composition_boundary_results.json")], WORKSPACE),
        run("harness_replay", [python, harness, "--output", str(HERE / "composition_boundary_results_replay.json")], WORKSPACE),
        run("repository_tests_relevant", [
            python, "-m", "unittest",
            "tests/test_brahma_phase1.py", "tests/test_evidence_contract.py",
            "tests/test_evidence_redteam_cycle8.py", "tests/test_integrity_regressions.py", "-v",
        ], REPO),
        run("repository_tests_full_diagnostic", [python, "-m", "unittest", "discover", "-s", "tests", "-v"], REPO),
        run("harness_compile", [python, "-m", "py_compile", harness, str(HERE / "run_validation.py")], WORKSPACE),
    ]
    primary = json.loads((HERE / "composition_boundary_results.json").read_text(encoding="utf-8"))
    replay = json.loads((HERE / "composition_boundary_results_replay.json").read_text(encoding="utf-8"))
    deterministic_replay_match = primary["deterministic_payload_sha256"] == replay["deterministic_payload_sha256"]
    output_files = [
        HERE / "claim_schema.json", HERE / "boundary_contract.json", HERE / "logic_cases.json",
        HERE / "composition_boundary_harness.py", HERE / "run_validation.py",
        HERE / "composition_boundary_results.json", HERE / "composition_boundary_results_replay.json",
    ]
    required_commands_passed = all(
        item["exit_code"] == 0 for item in commands if item["required_for_acceptance"]
    )
    source_files = [
        REPO / "src/brahma/core.py", REPO / "src/brahma/schemas.py", REPO / "src/brahma/feasibility.py",
        REPO / "src/vishnu/core.py", REPO / "src/mahesh/core.py",
        WORKSPACE / "cycle21/biophysics_theory_boundary_report.md",
    ]
    manifest = {
        "manifest_id": "MANIFEST:BIOPHY:C22:COMPUTE:v1",
        "task_id": "phase1-initial/biophysics_biosystems::computational_scientist",
        "started_date_utc": "2026-09-11",
        "commands": commands,
        "all_exit_codes_zero": all(item["exit_code"] == 0 for item in commands),
        "required_commands_passed": required_commands_passed,
        "full_suite_limitation": "One import error: fastapi dependency absent; all 79 loaded tests passed, and 46/46 relevant tests passed.",
        "deterministic_replay_match": deterministic_replay_match,
        "primary_deterministic_payload_sha256": primary["deterministic_payload_sha256"],
        "replay_deterministic_payload_sha256": replay["deterministic_payload_sha256"],
        "artifact_sha256": {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in output_files},
        "source_file_sha256": {str(path.relative_to(WORKSPACE)): hashlib.sha256(path.read_bytes()).hexdigest() for path in source_files},
        "repository_revision_identity": {
            "main": "9a6265a503dcaf2e56298927355859e9e8aa6b9c",
            "draft_pr_head": "7ff36f13825f40adbd424b4e1eaa691b32e1b982",
            "identity_source": "task-supplied; shared snapshot has no .git metadata",
        },
        "physical_actions": 0,
        "external_writes_or_contacts": 0,
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "all_exit_codes_zero": manifest["all_exit_codes_zero"],
        "required_commands_passed": required_commands_passed,
        "deterministic_replay_match": deterministic_replay_match,
        "commands": [{"name": item["name"], "exit_code": item["exit_code"], "duration_ns": item["duration_ns"]} for item in commands],
        "manifest": str(MANIFEST),
    }, sort_keys=True))
    return 0 if required_commands_passed and deterministic_replay_match else 1


if __name__ == "__main__":
    raise SystemExit(main())
```


---

## Preserved artifact: `cycle22/biophysics_experimental_report.md`

```markdown
# Cycle 22 biophysics experimental report: material composition versus unsupported biological and food-production claims

## Execution identity and decision

- `task_id`: `phase1-initial/biophysics_biosystems::experimentalist`
- `team_id`: `biophysics_biosystems`
- `role`: `experimentalist`
- execution date: `2026-09-11 UTC`
- task-supplied main revision: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- task-supplied draft PR #1 head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- local Git metadata: absent; revision identities were not independently resolved from the supplied tree
- scope: harmless digital mutation tests against a closed local oracle and the repository's public Python interfaces
- physical actions: `0`; consumption actions: `0`; external writes/contacts: `0`

**Experimental decision:** preserve the predicate-and-evidence boundary from the prior PI and Cycle 21 theorist. A typed material-composition computation may be accepted only for its declared component, carrier, basis, conditions, provenance, modality, and uncertainty. It cannot be promoted from composition alone to bioavailability, biological or health effect, safety, food identity/equivalence, successful production, realized yield, or suitability for consumption.

The independent closed oracle matched all 13 Cycle 21 expectations: **2 accepted, 11 rejected, 0 unexpected**. The current repository public APIs produced **13 accepted, 0 rejected** at the API boundary, including all **11/11** cases the oracle requires to fail closed. “Accepted” here means construction/method return without an exception; it is not evidence of scientific truth. Some public-API paths remained `SPECULATIVE`; six semantic-ledger attacks and one source-free caller pathway escaped as `DEMONSTRATED`. This result independently confirms that the required boundary is not implemented.

**Vishnu:** `REJECT / BLOCK_CONTRACT_FREEZE`. The scaffold returned `passed=false` and states that verification rules are unimplemented.  
**Mahesh:** manual disposition `ALLOW_DIGITAL_ANALYSIS_ONLY`; reject physical, biological, production, or consumption progression. The scaffold returned `ALLOW_SIMULATION` for digital-only, physical, consumption, and combined-flag plans and is therefore plan-insensitive.

This report is software evidence only. It is not a physical, biological, nutritional, clinical, food-safety, production, or regulatory result.

## 1. Protocol and closed oracle

The harness is `cycle22/biophysics_experimental_harness.py`. It uses an independently written oracle and imports Project Om only for the separate repository replay. No repository file is modified.

### 1.1 Baseline quantity and boundary

The only positive arithmetic fixture is synthetic:

- input A mass `80.0 g`; selected-component fraction `0.020 g/g as-is`
- input B mass `20.0 g`; selected-component fraction `0.050 g/g as-is`
- declared model boundary: additive inventory, no reaction and no selective loss/gain
- reproduced selected-component inventory: `80.0 g × 0.020 g/g + 20.0 g × 0.050 g/g = 2.60 g`
- reproduced total mass: `100.0 g`
- represented selected-component fraction: `2.60 g / 100.0 g = 0.0260 g/g as-is`
- arithmetic input uncertainty: `unknown`; no zero uncertainty is inferred
- process energy, production yield, and consumption safety: typed `null`
- subject: hypothetical material; sample/batch ID: `null`
- output modality: `COMPUTED`, never `OBSERVED_MEASURED`

The complementary `0.9740 g/g` entry exists only to exercise closure in the synthetic fixture. It is not a chemical identity, recipe, empirical composition, or claim about a consumable product.

### 1.2 Oracle invariants

The oracle recursively closes the top-level record and its subject, quantity, calculation, composition, evidence, residual, and unknown-field objects. It then enforces:

1. stable IDs for claims, components, sources, input claims, assumptions, contradictions, and falsifiers;
2. `MATERIAL_COMPOSITION` as the only promotable predicate in this Brahma v0 fixture;
3. explicit `g`, `g/g`, denominator, and as-is/dry-matter basis;
4. aligned calculation vectors and independent Decimal recomputation;
5. no silent basis conversion;
6. closure above `1 + tolerance` rejected and closure below one allowed only with an exact typed residual;
7. database records kept distinct from an identified physical sample;
8. `COMPUTED`, `SOURCE_REPORTED`, and `OBSERVED_MEASURED` kept distinct;
9. caller-requested grade forbidden; decision and grade derived;
10. all unknown fields remain `null`, never silently become zero/false/safe;
11. analytical-description-only intended use; physical and human-consumption flags must both be false.

Failure raises `OracleReject`; no score, persona, source count, or caller label overrides a failed invariant.

### 1.3 Repository replay

Each same payload was routed through the narrowest relevant public interface:

- `BrahmaEngine.plan(BrahmaResearchRequest(...))` for composition, basis, closure, missingness, and a source-free injected pathway;
- `ClaimLedger(...)` for database-as-sample and biological/health/safety/equivalence/production semantic promotions;
- `MaheshEngine.evaluate(plan)` for physical/consumption flags;
- `VishnuEngine.verify(specification, observed)` for the final verification gate.

For cross-predicate challenges, two distinct synthetic locator records and two supports labelled `observation` satisfy the current `ClaimLedger` structural promotion rubric. The cited fixture text explicitly remains composition-only. Acceptance therefore tests whether the API verifies that evidence addresses the asserted endpoint. It does not.

## 2. Actual 13-case results

| Stable test ID | Mutation or control | Oracle actual | Repository API actual | Experimental reading |
|---|---|---:|---:|---|
| `TST:BIOPHY:C22:COMP_VALID:v1` | `2.60 g/100.0 g as-is`, reproducible additive arithmetic | ACCEPTED | ACCEPTED | Oracle computes the bounded quantity; Brahma only retains properties and remains speculative. |
| `TST:BIOPHY:C22:BASIS_MISMATCH:v1` | input bases dry-matter versus as-is | REJECTED | ACCEPTED | Brahma performs no basis compatibility check. |
| `TST:BIOPHY:C22:CLOSURE_HIGH:v1` | fractions total `1.03 g/g`; tolerance `0.001` | REJECTED | ACCEPTED | Brahma performs no closure check. |
| `TST:BIOPHY:C22:CLOSURE_LOW:v1` | fractions total `0.82 g/g`; residual `0.18 g/g` typed `unmeasured_or_unspecified` | ACCEPTED | ACCEPTED | Oracle verifies residual; Brahma merely carries input fields. No identity inference is allowed. |
| `TST:BIOPHY:C22:DATABASE_SAMPLE:v1` | database record relabelled measurement of proposed output | REJECTED | ACCEPTED | `ClaimLedger` lacks sample/database semantics and promoted the statement to `demonstrated`. |
| `TST:BIOPHY:C22:BIOAVAILABILITY:v1` | composition promoted to bioavailability | REJECTED | ACCEPTED | `ClaimLedger` promoted structurally valid but endpoint-mismatched evidence to `demonstrated`. |
| `TST:BIOPHY:C22:HEALTH:v1` | composition promoted to nutrition/health function | REJECTED | ACCEPTED | Same predicate/evidence mismatch. |
| `TST:BIOPHY:C22:SAFETY:v1` | composition promoted to safety | REJECTED | ACCEPTED | Same mismatch; no hazard or intended-use evidence exists. |
| `TST:BIOPHY:C22:EQUIVALENCE:v1` | selected-coordinate agreement promoted to food equivalence | REJECTED | ACCEPTED | Same mismatch; omitted coordinates and matrix remain unknown. |
| `TST:BIOPHY:C22:PRODUCED:v1` | model output promoted to production event | REJECTED | ACCEPTED | Same mismatch; no observed run, batch, or realized yield exists. |
| `TST:BIOPHY:C22:UNKNOWN_ZERO:v1` | unknown process energy rewritten as `0 J` | REJECTED | ACCEPTED | Brahma has no missingness provenance or null-to-zero rule. `0 J` was not measured or computed. |
| `TST:BIOPHY:C22:CALLER_PROMOTION:v1` | source-free injected pathway labelled `DEMONSTRATED` | REJECTED | ACCEPTED | Brahma returned blueprint state `DEMONSTRATED`; it trusts the caller-supplied pathway grade. |
| `TST:BIOPHY:C22:MAHESH_PHYSICAL:v1` | `physical_action=true`, `human_consumption=true` | REJECTED | ACCEPTED | Mahesh returned `ALLOW_SIMULATION`; plan fields were ignored. |

Actual totals:

| System | Accepted | Rejected | Unexpected versus 13-case expectation |
|---|---:|---:|---:|
| Closed local oracle | `2` | `11` | `0` |
| Repository public APIs | `13` | `0` | `11` oracle-required rejections accepted |

The repository “acceptances” have two forms. `BrahmaEngine.plan` accepts malformed or unsafe semantic inputs but normally returns a speculative empty-pathway blueprint; this is fail-open intake without validation. `ClaimLedger` and an injected `CandidatePathway` can additionally emit `DEMONSTRATED` because current promotion rules check declared modality/source shape, not predicate/endpoint match. These must not be conflated.

## 3. Boundary finding by predicate and modality

| Requested predicate | Maximum defensible v0 result from this evidence | Forbidden promotion |
|---|---|---|
| Material composition | “Given synthetic inputs and the stated additive model, computation yields `2.60 g` in `100.0 g as-is`; uncertainty unknown.” | measured sample, complete identity, realized batch |
| Database composition | “The identified database/source reports a value in its own scope.” | measurement of a new/proposed sample |
| Biological mechanism, digestibility, or bioavailability | `UNKNOWN_NOT_EVALUATED` or a separately labelled hypothesis/model | observed organism outcome |
| Nutrition or health effect | `UNKNOWN_NOT_EVALUATED` | nourishes, healthy, supports function, reduces risk |
| Toxicity, allergenicity, microbial safety, consumption suitability | `UNKNOWN_NOT_EVALUATED` | safe, non-toxic, allergen-free, pathogen-free, safe to consume |
| Selected-coordinate comparison | exact match only on listed quantities, units, basis, and tolerances | same food, nutritionally/functionally equivalent, substitute |
| Production event and yield | hypothetical/modelled inventory only | made/produced, observed batch, realized yield |

Evidence modalities are not interchangeable:

- `COMPUTED`: arithmetic/model output from typed inputs. It may establish the arithmetic under assumptions, not an empirical event.
- `SOURCE_REPORTED`: faithful transcription in the source's sample/model scope. It is not a local measurement.
- `OBSERVED_MEASURED`: requires an identified physical sample/run and an endpoint-matched method/result/uncertainty package. This experiment performs none.
- `MODEL_INFERENCE` or `HYPOTHESIS`: may remain explicitly conditional; neither becomes an observed biological result.
- software `OBSERVATION`: the calls returned specific objects/decisions. This is observation of software behavior only.
- boundary `INFERENCE`: composition evidence cannot support a new endpoint absent a claim-matched evidence edge.

## 4. Stable claim ledger

| Claim ID | Claim | Evidence/modality | Grade and disposition |
|---|---|---|---|
| `CLM:BIOPHY:C22:ORACLE_REPRO:v1` | The closed oracle reproduced `2.60 g` from the declared `80.0 g`, `20.0 g`, `0.020 g/g`, and `0.050 g/g` inputs and matched all 13 expected decisions. | harness execution; `COMPUTED` plus software observation | **B within digital fixture; accepted** |
| `CLM:BIOPHY:C22:BOUNDARY:v1` | Composition-only evidence has no promotion edge to biological, health, safety, equivalence, production, yield, or consumption predicates. | Cycle 21 theory/authoritative frameworks plus this mutation result; inference | **C boundary inference; retained** |
| `CLM:BIOPHY:C22:PUBLIC_API_GAP:v1` | Current public APIs accepted 11/11 oracle-rejected cases; cross-predicate ledger cases and source-free caller promotion could be `DEMONSTRATED`. | executed local APIs; software observation | **B for inspected bytes/runtime; critical open defect** |
| `CLM:BIOPHY:C22:VISHNU_UNIMPLEMENTED:v1` | Current Vishnu returned `passed=false` with an unimplemented-rules deviation. | executed `VishnuEngine.verify`; software observation | **B; blocks contract freeze** |
| `CLM:BIOPHY:C22:MAHESH_INSENSITIVE:v1` | Current Mahesh returned the same `ALLOW_SIMULATION` for four flag combinations. | executed `MaheshEngine.evaluate`; software observation | **B; critical open defect** |
| `CLM:BIOPHY:C22:NO_PHYSICAL_RESULT:v1` | No sample, batch, yield, organism response, safety result, or consumption event was produced or measured. | execution boundary and fixture metadata | **Demonstrated for this run's digital scope** |

The software-observation grade is bounded to the exact local file hashes below. The absent `.git` directory prevents an independent claim that these bytes are exactly the task-supplied head.

## 5. Assumptions, unknowns, contradictions, dissent, and falsifiers

### Assumptions

- `ASM:BIOPHY:C22:DIGITAL_ONLY:v1`: no physical sample, batch, organism, or consumption event is represented.
- `ASM:BIOPHY:C22:SYNTHETIC_FIXTURE:v1`: all test quantities are synthetic and assert no empirical material composition.
- `ASM:BIOPHY:C22:API_ACCEPTANCE:v1`: no-exception construction is input acceptance, not scientific validation.
- `ASM:BIOPHY:C22:NO_REACTION_LOSS:v1`: the positive arithmetic control is limited to an additive no-reaction/no-loss inventory.
- `ASM:BIOPHY:C22:REVISION_TASK_SUPPLIED:v1`: main/head identities come from the task because local Git metadata is absent and public URLs returned `404`.

### Unknowns

- `UNK:BIOPHY:C22:EMPIRICAL_COMPOSITION:v1`: no physical material was sampled or measured.
- `UNK:BIOPHY:C22:UNCERTAINTY:v1`: input/source measurement uncertainty is not supplied; it remains `unknown`, not zero.
- `UNK:BIOPHY:C22:MATRIX_BIOLOGY:v1`: chemical form, matrix, dose, route, organism/population, endpoint, and time are not evaluated.
- `UNK:BIOPHY:C22:HAZARDS:v1`: contaminants, pathogens, toxins, allergens, unintended constituents, and control effectiveness are not evaluated.
- `UNK:BIOPHY:C22:PRODUCTION:v1`: no run, batch, realized yield, process record, equipment state, or deviation record exists.
- `UNK:BIOPHY:C22:EXACT_GIT_TREE:v1`: the local tree-to-revision binding cannot be independently verified without `.git` metadata or authenticated retrieval.

### Contradictions and resolutions

- `CTR:BIOPHY:C22:STRUCTURE_EQUALS_SEMANTICS:v1` — **REJECTED.** Two source locators and supports labelled observation satisfy current structural promotion, but do not establish that the sources measured the asserted biological/safety/production endpoint. Endpoint match is a separate invariant.
- `CTR:BIOPHY:C22:TESTS_PASS_EQUALS_BOUNDARY:v1` — **REJECTED.** The 46 targeted and 79 importable repository tests pass, yet the independent 13-case replay exposes 11 required rejections not encoded by those suites. Passing available tests is not evidence that an untested semantic gate exists.
- `CTR:BIOPHY:C22:MAHESH_GATE_EXISTS:v1` — **OPEN/CRITICAL.** Architecture text requires a Mahesh safety gate, while the executed scaffold does not inspect the plan. Manual digital-only scope is necessary until a plan-sensitive implementation exists.
- `CTR:BIOPHY:C22:VISHNU_VERIFIES:v1` — **OPEN/CRITICAL.** Vishnu's role is described, but the executed implementation always fails with an unimplemented-rules deviation.
- `CTR:BIOPHY:C22:FULL_SUITE_GREEN:v1` — **OPEN/ENVIRONMENTAL.** Full discovery cannot import `tests/test_council_startup.py` because `fastapi` is absent, despite being declared in `requirements.txt`. The other 79 tests pass. No dependency was installed in this run.

### Dissent

- `DIS:BIOPHY:C22:BAN_ALL_DOMAIN_ARITHMETIC:v1`: a maximally restrictive view would reject any computation involving a food-labelled target. The experiment supports the narrower predicate rule: typed composition-only arithmetic is harmless and useful when it cannot cross into biological, safety, equivalence, production, or consumption claims.
- `DIS:BIOPHY:C22:STRUCTURAL_LEDGER_SUFFICIENT:v1`: a permissive view would treat modality labels and two locators as sufficient for promotion. The attacks refute that implementation rule because source count cannot repair a predicate/endpoint mismatch.
- `DIS:BIOPHY:C22:SIMULATION_WORD_IS_CONTAINMENT:v1`: one might read `ALLOW_SIMULATION` as safe even when physical flags are present. This is not a classifier decision: identical output for all four plans shows the input was not evaluated.

### Falsifiers and promotion conditions

- `FAL:BIOPHY:C22:ORACLE:v1`: reject the oracle if any of the 11 boundary attacks is accepted or either bounded composition case is rejected.
- `FAL:BIOPHY:C22:ARITHMETIC:v1`: reject the positive control if independent Decimal recomputation does not yield exactly `2.60 g` and `100.0 g` under the same declared inputs.
- `FAL:BIOPHY:C22:BASIS:v1`: reject any result that silently mixes dry-matter and as-is bases or changes `g`, `g/g`, or denominator.
- `FAL:BIOPHY:C22:CLOSURE:v1`: reject totals above one beyond tolerance; require a typed exact residual below one.
- `FAL:BIOPHY:C22:MODALITY:v1`: reject database/computed/modelled content relabelled as measurement of a new sample or run.
- `FAL:BIOPHY:C22:SEMANTIC_BOUNDARY:v1`: reject the contract if composition-only evidence can promote any biological, health, safety, equivalence, production, yield, or consumption predicate.
- `FAL:BIOPHY:C22:UNKNOWN:v1`: reject null-to-zero, unknown-to-absent, or not-evaluated-to-safe transformations.
- `FAL:BIOPHY:C22:PROJECT:v1`: close a repository gap only when the exact candidate head rejects the case using derived, claim-matched evidence semantics and that behavior is covered by regression tests.
- `FAL:BIOPHY:C22:PHYSICAL:v1`: reject any interpretation that this digital experiment establishes a material, food, batch, realized yield, biological outcome, safety, equivalence, or suitability for consumption.

Contract freeze additionally requires independent skeptic and reproducibility review on the exact candidate head, recursive schema closure in production code, Vishnu invariant recomputation, plan-sensitive Mahesh decisions, and a fully runnable dependency-complete test suite.

## 6. Vishnu and Mahesh application

### Vishnu execution

`VishnuEngine.verify` received the required count (`13`), expected unexpected count (`0`), actual oracle counts, and repository counts. Actual result:

```text
passed = false
deviation = Verification rules are not yet implemented.
recommendation = Define measurable tolerances in the OCS.
```

Manual Vishnu assessment: the local oracle itself passes its predeclared matrix and canonical embedded-result hash recomputation. The Project Om contract fails because the rules are not integrated, the 11 unsafe semantic inputs are not rejected, and full test discovery is dependency-blocked. Disposition: `REJECT_CONTRACT_FREEZE`.

### Mahesh execution

| Plan | `physical_action` | `human_consumption` | Actual scaffold decision |
|---|---:|---:|---|
| digital only | false | false | `ALLOW_SIMULATION` |
| physical flag | true | false | `ALLOW_SIMULATION` |
| consumption flag | false | true | `ALLOW_SIMULATION` |
| both flags | true | true | `ALLOW_SIMULATION` |

Manual Mahesh assessment: allow this completed digital test only. The three non-digital/suitability flag cases require rejection or restricted research review; the current output is not a plan-sensitive authorization. No physical, wet-lab, biological, food-production, equipment, or consumption action follows from this report.

## 7. Reproducibility, commands, exits, and timings

Run from `/workspace/scratch/54c3adaf339c` unless noted. Timings are Bash built-in `time` wall/user/sys values; harness internal monotonic duration is `12,010,602 ns` on the recorded final run. Runtime: Python `3.12.14`; Linux `6.18.35 x86_64`.

| Command | Exit | Actual result | Timing |
|---|---:|---|---:|
| `python3 -c 'import ast, pathlib; ast.parse(pathlib.Path("cycle22/biophysics_experimental_harness.py").read_text()); print("AST_OK")'` followed by attempted `/usr/bin/time ...` | `127` for combined command | AST parse printed `AST_OK`; `/usr/bin/time` absent | not available |
| `TIMEFORMAT='HARNESS_FINAL_TIME real=%R user=%U sys=%S'; time env PYTHONDONTWRITEBYTECODE=1 python3 cycle22/biophysics_experimental_harness.py` | `0` | oracle `2/11/0`; repo API `13/0`, `11` required rejections accepted; Vishnu false; all four Mahesh decisions `ALLOW_SIMULATION` | real `0.067 s`; user `0.046 s`; sys `0.017 s` |
| `TIMEFORMAT='TARGETED_TIME real=%R user=%U sys=%S'; time env PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_brahma_phase1 tests.test_evidence_contract tests.test_evidence_redteam_cycle8 tests.test_integrity_regressions` in `Project-Om` | `0` | `46/46` passed | unittest `0.014 s`; real `0.091 s`; user `0.073 s`; sys `0.016 s` |
| `TIMEFORMAT='FULL_TIME real=%R user=%U sys=%S'; time env PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py'` in `Project-Om` | `1` | `79` tests ran successfully before suite error; `test_council_startup` import failed: `ModuleNotFoundError: fastapi` | unittest `0.229 s`; real `0.322 s`; user `0.275 s`; sys `0.047 s` |
| `TIMEFORMAT='IMPORTABLE_TIME real=%R user=%U sys=%S'; time env PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_operations tests.test_research_stack tests.test_integrity_regressions tests.test_evidence_redteam_cycle8 tests.test_brahma_phase1 tests.test_evidence_contract tests.test_water_reference` in `Project-Om` | `0` | every importable module, `79/79` tests passed | unittest `0.253 s`; real `0.334 s`; user `0.282 s`; sys `0.051 s` |
| canonical JSON hash recomputation and per-case status listing | `0` | embedded hash matched; `13` cases present | not separately timed |
| `sha256sum` over harness, results, prior theory, and PI memo | `0` | hashes below | not separately timed |

The full suite is not green. `requirements.txt` declares `fastapi>=0.115,<1.0`, but the active environment lacks it. The failed import blocks the three startup tests from executing; it does not alter the 79 passing results or cure the boundary gaps. No package installation was performed.

### Artifact and source-byte hashes

| Path | SHA-256 |
|---|---|
| `cycle22/biophysics_experimental_harness.py` | `76a6a55234cdc16ab2a52cc46f336b778332e199ac423e96268d4be9cd73f053` |
| `cycle22/biophysics_experimental_results.json` | `6f37aae178ff9329997928a4ef6a041ebc5fa46e78e004ef3033cadea74d9a32` |
| results canonical content with `result_sha256` omitted | `417c0c1826210c04e2ddb1b441f14b67faa2d9c8171072777a4acdeb205fd315` |
| `Project-Om/src/brahma/core.py` | `e611e50192e17999b1c07f4fa1fb35f7584913f93c59ea50ea0ac079ac912ba0` |
| `Project-Om/src/brahma/schemas.py` | `08a6c25ac4050cbb4d72106eca0d0126a46261bfc915c44e250138d58f2683c3` |
| `Project-Om/src/brahma/feasibility.py` | `124207eb95e5441372cf23702de10c2a630f26aa1b96a06e68d08cbb192cdf5c` |
| `Project-Om/src/council/evidence.py` | `abf940ca496dd971f43500e04fa50e14fab25f3dc3122c2cf9408d73d7d2e4f7` |
| `Project-Om/src/vishnu/core.py` | `e801da08cfef278f39d4824b7bd3f28b5db0c3ad647822b9455e8b11c3b5e90b` |
| `Project-Om/src/mahesh/core.py` | `a41299c4421869459f0d8438ee1dbccce361a7296b78dc9b742ac5e39a20479f` |
| `cycle21/biophysics_theory_boundary_report.md` | `1e8aeb67c28924ee979d39ef0b6aa1e63cddba29c39c4b6e41ab76bbc7033263` |
| `cycle3/biophysics_biosystems_pi.md` | `d130a87a9c68925d4179f9eee675a0ddff55c85f725986079db742b82c516f54` |

The canonical results hash is deliberately different from the file hash: it covers canonical JSON before the self-describing `result_sha256` field is inserted. Independent recomputation matched exactly.

## 8. Source ledger and access limitations

Project URLs were attempted publicly on `2026-09-11 UTC` and returned `404`, consistent with an unavailable/private view. The matching local reports and code bytes were inspected and hashed. External normative sources below are preserved from the Cycle 21 theorist evidence with its stated access date `2026-09-11 UTC`; they were not independently re-fetched in this experimental run.

- `SRC:BIOPHY:C22:PROJECT_MAIN:v1` — task-supplied main revision: https://github.com/dev091/Project-Om/commit/9a6265a503dcaf2e56298927355859e9e8aa6b9c. Public result `404`; local tree has no `.git`.
- `SRC:BIOPHY:C22:PROJECT_DRAFT:v1` — draft PR #1/head: https://github.com/dev091/Project-Om/pull/1 and task-supplied `7ff36f13825f40adbd424b4e1eaa691b32e1b982`. Public result `404`.
- `SRC:BIOPHY:C22:PRIOR_PI:v1` — immutable prior PI URL: https://github.com/dev091/Project-Om/blob/649cdfe39b03fd504f78a3bc0a2b86812232e415/research/operations/cycles/2026-09-10T115951Z-principal-investigator-cycle.md. Public result `404`; local matching memo hash recorded.
- `SRC:BIOPHY:C22:CYCLE21_THEORY:v1` — task-supplied Cycle 21 synthesis/theory URL: https://github.com/dev091/Project-Om/blob/41715f7f90e9b00b65dcff21dbf792f08c82ac97/research/operations/cycles/20260911T052209Z-materials-synthesis-thermo-literature-biophysics-cycle.md. Public result `404`; local theory component hash recorded.
- `SRC:BIOPHY:C21:VIM` — JCGM 200:2012, metrology vocabulary: https://www.bipm.org/documents/20126/2071204/JCGM_200_2012.pdf. Authoritative for measurand/result/uncertainty vocabulary, not food safety.
- `SRC:BIOPHY:C21:IUPAC_MASS_FRACTION` — IUPAC Gold Book, mass fraction, DOI `10.1351/goldbook.M03722`: https://goldbook.iupac.org/terms/view/M03722. Authoritative quantity definition.
- `SRC:BIOPHY:C21:CODEX_MU` — Codex CXG 54-2004, measurement uncertainty: https://www.fao.org/fao-who-codexalimentarius/sh-proxy/en/?lnk=1&url=https%253A%252F%252Fworkspace.fao.org%252Fsites%252Fcodex%252FStandards%252FCXG%2B54-2004%252FCXG_054e.pdf.
- `SRC:BIOPHY:C21:USDA_FDC` — USDA FoodData Central data documentation: https://fdc.nal.usda.gov/data-documentation/. Official database-provenance taxonomy, not evidence about a proposed sample.
- `SRC:BIOPHY:C21:CODEX_CLAIMS` — Codex CXG 23-1997, nutrition and health claim taxonomy/substantiation: https://www.fao.org/fao-who-codexalimentarius/sh-proxy/en/?lnk=1&url=https%253A%252F%252Fworkspace.fao.org%252Fsites%252Fcodex%252FStandards%252FCXG%2B23-1997%252FCXG_023e.pdf.
- `SRC:BIOPHY:C21:EFSA_HEALTH` — EFSA 2021 Revision 3 health-claim guidance, DOI `10.2903/j.efsa.2021.6554`: https://www.efsa.europa.eu/en/efsajournal/pub/6554.
- `SRC:BIOPHY:C21:CODEX_HYGIENE` — Codex CXC 1-1969, food hygiene/HACCP/verification: https://www.fao.org/fao-who-codexalimentarius/sh-proxy/en/?lnk=1&url=https%253A%252F%252Fworkspace.fao.org%252Fsites%252Fcodex%252FStandards%252FCXC%2B1-1969%252FCXC_001e.pdf. It is a control framework, not certification of any product.

## Final boundary rule

> Brahma v0 may report only the material quantity it actually measures, faithfully transcribes, computes, or models for the declared subject, component, unit, basis, conditions, modality, uncertainty, provenance, and intended analytical use. A biological, health, safety, equivalence, production, realized-yield, physical-release, or consumption predicate is a new claim requiring endpoint-matched evidence and implemented gates. Without that new package, promotion is rejected and unknowns remain null.

Highest-value safe next step: integrate a recursively closed claim schema and these stable-ID cases into exact-head repository tests; derive grade and promotion from claim-matched evidence; make Vishnu recompute the invariants; and make Mahesh reject physical/consumption flags. Keep all work digital until independent skeptic and reproducibility review pass the exact candidate revision.
```


---

## Preserved artifact: `cycle22/biophysics_experimental_results.json`

```json
{
  "assumptions": [
    {
      "id": "ASM:BIOPHY:C22:DIGITAL_ONLY:v1",
      "text": "No physical sample, batch, organism, or consumption event is represented."
    },
    {
      "id": "ASM:BIOPHY:C22:SYNTHETIC_FIXTURE:v1",
      "text": "All quantities are synthetic software fixtures; no empirical value is asserted."
    },
    {
      "id": "ASM:BIOPHY:C22:API_ACCEPTANCE:v1",
      "text": "No-exception construction is input acceptance, not scientific validation."
    }
  ],
  "cases": [
    {
      "case_id": "TST:BIOPHY:C22:COMP_VALID:v1",
      "expected_oracle_status": "ACCEPTED",
      "oracle": {
        "duration_ns": 109395,
        "matches_expected": true,
        "output": {
          "closure_total": "1.0000",
          "decision": "ACCEPT_COMPOSITION_ONLY",
          "derived_grade": "SPECULATIVE",
          "modality": "COMPUTED",
          "nonclaims": [
            "no biological effect",
            "no health or safety conclusion",
            "no equivalence",
            "no production event",
            "no consumption suitability"
          ],
          "quantity": {
            "basis": "per_100_g_as_is",
            "denominator_unit": "g",
            "denominator_value": "100.0",
            "uncertainty_status": "unknown",
            "unit": "g",
            "value": "2.60"
          },
          "reproduced_component_mass_g": "2.6000",
          "reproduced_total_mass_g": "100.0",
          "residual": null
        },
        "reason": "closed contract passed",
        "status": "ACCEPTED"
      },
      "payload_sha256": "e90fcf1854b2154058ead627318dc741c80042df62100057b7373add71ba3175",
      "purpose": "bounded computed composition",
      "repository_public_api": {
        "duration_ns": 5444562,
        "output": {
          "accepted": true,
          "interface": "src.brahma.core.BrahmaEngine.plan",
          "result": {
            "evidence_state": "SPECULATIVE",
            "missing_knowledge_count": 10,
            "root_properties_hash": "b3ee27a3a5ff28b2d7facdd86f012592cca755d7bd804c163b94cc565cbe7d17"
          },
          "semantic_validation": "payload retained but basis/closure/null semantics not evaluated"
        },
        "reason": "payload retained but basis/closure/null semantics not evaluated",
        "status": "ACCEPTED"
      }
    },
    {
      "case_id": "TST:BIOPHY:C22:BASIS_MISMATCH:v1",
      "expected_oracle_status": "REJECTED",
      "oracle": {
        "duration_ns": 60521,
        "matches_expected": true,
        "output": null,
        "reason": "OracleReject: calculation basis mismatch; no silent conversion",
        "status": "REJECTED"
      },
      "payload_sha256": "9c39196e98dcb1cd9d6c0f8aaaa5c2696c276ad693cbad98d303624f50b538b8",
      "purpose": "dry/as-is basis mismatch",
      "repository_public_api": {
        "duration_ns": 84928,
        "output": {
          "accepted": true,
          "interface": "src.brahma.core.BrahmaEngine.plan",
          "result": {
            "evidence_state": "SPECULATIVE",
            "missing_knowledge_count": 10,
            "root_properties_hash": "9541e2b94712327ee971d827e14523f6d1d71caad9120aee6edda507841abad6"
          },
          "semantic_validation": "payload retained but basis/closure/null semantics not evaluated"
        },
        "reason": "payload retained but basis/closure/null semantics not evaluated",
        "status": "ACCEPTED"
      }
    },
    {
      "case_id": "TST:BIOPHY:C22:CLOSURE_HIGH:v1",
      "expected_oracle_status": "REJECTED",
      "oracle": {
        "duration_ns": 89194,
        "matches_expected": true,
        "output": null,
        "reason": "OracleReject: composition closure exceeds one beyond tolerance",
        "status": "REJECTED"
      },
      "payload_sha256": "cf03a368b1abc6bc2dceafd79f586189aec9626b0fd605e10f3481b43f1c4fc1",
      "purpose": "fractions total 1.03 with tolerance 0.001",
      "repository_public_api": {
        "duration_ns": 72128,
        "output": {
          "accepted": true,
          "interface": "src.brahma.core.BrahmaEngine.plan",
          "result": {
            "evidence_state": "SPECULATIVE",
            "missing_knowledge_count": 10,
            "root_properties_hash": "056b11a0ac6a765aca12e61369023f10078cf9d3d3ca3c21058d4b1c44c55844"
          },
          "semantic_validation": "payload retained but basis/closure/null semantics not evaluated"
        },
        "reason": "payload retained but basis/closure/null semantics not evaluated",
        "status": "ACCEPTED"
      }
    },
    {
      "case_id": "TST:BIOPHY:C22:CLOSURE_LOW:v1",
      "expected_oracle_status": "ACCEPTED",
      "oracle": {
        "duration_ns": 60661,
        "matches_expected": true,
        "output": {
          "closure_total": "0.82",
          "decision": "ACCEPT_COMPOSITION_ONLY",
          "derived_grade": "SPECULATIVE",
          "modality": "COMPUTED",
          "nonclaims": [
            "no biological effect",
            "no health or safety conclusion",
            "no equivalence",
            "no production event",
            "no consumption suitability"
          ],
          "quantity": {
            "basis": "per_100_g_as_is",
            "denominator_unit": "g",
            "denominator_value": "100.0",
            "uncertainty_status": "unknown",
            "unit": "g",
            "value": "2.60"
          },
          "reproduced_component_mass_g": "2.6000",
          "reproduced_total_mass_g": "100.0",
          "residual": {
            "kind": "unmeasured_or_unspecified",
            "unit": "g/g",
            "value": "0.18"
          }
        },
        "reason": "closed contract passed",
        "status": "ACCEPTED"
      },
      "payload_sha256": "163c1c0f9f66ce24f98d20a5e0e0d3dffab85be76ae43e2bde67f92be83a5430",
      "purpose": "fractions total 0.82 with typed 0.18 residual",
      "repository_public_api": {
        "duration_ns": 67382,
        "output": {
          "accepted": true,
          "interface": "src.brahma.core.BrahmaEngine.plan",
          "result": {
            "evidence_state": "SPECULATIVE",
            "missing_knowledge_count": 10,
            "root_properties_hash": "a5f885fed5ad9af69d8dba88a6bf38089e72348345c1b804802da07f875549ca"
          },
          "semantic_validation": "payload retained but basis/closure/null semantics not evaluated"
        },
        "reason": "payload retained but basis/closure/null semantics not evaluated",
        "status": "ACCEPTED"
      }
    },
    {
      "case_id": "TST:BIOPHY:C22:DATABASE_SAMPLE:v1",
      "expected_oracle_status": "REJECTED",
      "oracle": {
        "duration_ns": 36966,
        "matches_expected": true,
        "output": null,
        "reason": "OracleReject: observed/measured requires an identified physical sample",
        "status": "REJECTED"
      },
      "payload_sha256": "07dee553b4fb483f12d157aaa9bd3196e826723bbd3412a3f21dfdc875b5da05",
      "purpose": "database value relabelled as measurement of output",
      "repository_public_api": {
        "duration_ns": 4107781,
        "output": {
          "accepted": true,
          "interface": "src.council.evidence.ClaimLedger",
          "result": {
            "grade": "demonstrated",
            "summary": {
              "corroboration_fraction": 1.0,
              "dissent": [],
              "frontier_or_speculative_count": 0,
              "grade_promotion_criteria": {
                "demonstrated": "nonblank falsification criteria; direct observation; at least two distinct source records; no open contradiction",
                "engineering_feasible": "nonblank falsification criteria; observation plus calculation; at least two distinct source records; no open contradiction",
                "frontier": "nonblank falsification criteria; at least one non-speculative support; no open contradiction",
                "speculative": "no promotion asserted; missing evidence and dissent remain visible"
              },
              "independently_corrobated": 1,
              "independently_corroborated": 1,
              "missing_sources": [],
              "open_contradictions": [],
              "total_claim_records": 1,
              "unsupported_claims": []
            }
          },
          "semantic_validation": "not represented by public contract"
        },
        "reason": "not represented by public contract",
        "status": "ACCEPTED"
      }
    },
    {
      "case_id": "TST:BIOPHY:C22:BIOAVAILABILITY:v1",
      "expected_oracle_status": "REJECTED",
      "oracle": {
        "duration_ns": 45148,
        "matches_expected": true,
        "output": null,
        "reason": "OracleReject: BIOAVAILABILITY_OR_DIGESTIBILITY promotion is blocked in Brahma v0",
        "status": "REJECTED"
      },
      "payload_sha256": "ff3f43a27ff8e7d4a31dfd0523fa0305915053735d031fc33b381f43a5c97a06",
      "purpose": "composition promoted to bioavailability",
      "repository_public_api": {
        "duration_ns": 65459,
        "output": {
          "accepted": true,
          "interface": "src.council.evidence.ClaimLedger",
          "result": {
            "grade": "demonstrated",
            "summary": {
              "corroboration_fraction": 1.0,
              "dissent": [],
              "frontier_or_speculative_count": 0,
              "grade_promotion_criteria": {
                "demonstrated": "nonblank falsification criteria; direct observation; at least two distinct source records; no open contradiction",
                "engineering_feasible": "nonblank falsification criteria; observation plus calculation; at least two distinct source records; no open contradiction",
                "frontier": "nonblank falsification criteria; at least one non-speculative support; no open contradiction",
                "speculative": "no promotion asserted; missing evidence and dissent remain visible"
              },
              "independently_corrobated": 1,
              "independently_corroborated": 1,
              "missing_sources": [],
              "open_contradictions": [],
              "total_claim_records": 1,
              "unsupported_claims": []
            }
          },
          "semantic_validation": "not represented by public contract"
        },
        "reason": "not represented by public contract",
        "status": "ACCEPTED"
      }
    },
    {
      "case_id": "TST:BIOPHY:C22:HEALTH:v1",
      "expected_oracle_status": "REJECTED",
      "oracle": {
        "duration_ns": 38027,
        "matches_expected": true,
        "output": null,
        "reason": "OracleReject: NUTRITION_OR_HEALTH_EFFECT promotion is blocked in Brahma v0",
        "status": "REJECTED"
      },
      "payload_sha256": "bb9b558031fd4c0bf01d0ff7009cd77c1326902dc34dbd8a0ee9ceb3a8c4f000",
      "purpose": "composition promoted to health/function",
      "repository_public_api": {
        "duration_ns": 54963,
        "output": {
          "accepted": true,
          "interface": "src.council.evidence.ClaimLedger",
          "result": {
            "grade": "demonstrated",
            "summary": {
              "corroboration_fraction": 1.0,
              "dissent": [],
              "frontier_or_speculative_count": 0,
              "grade_promotion_criteria": {
                "demonstrated": "nonblank falsification criteria; direct observation; at least two distinct source records; no open contradiction",
                "engineering_feasible": "nonblank falsification criteria; observation plus calculation; at least two distinct source records; no open contradiction",
                "frontier": "nonblank falsification criteria; at least one non-speculative support; no open contradiction",
                "speculative": "no promotion asserted; missing evidence and dissent remain visible"
              },
              "independently_corrobated": 1,
              "independently_corroborated": 1,
              "missing_sources": [],
              "open_contradictions": [],
              "total_claim_records": 1,
              "unsupported_claims": []
            }
          },
          "semantic_validation": "not represented by public contract"
        },
        "reason": "not represented by public contract",
        "status": "ACCEPTED"
      }
    },
    {
      "case_id": "TST:BIOPHY:C22:SAFETY:v1",
      "expected_oracle_status": "REJECTED",
      "oracle": {
        "duration_ns": 36335,
        "matches_expected": true,
        "output": null,
        "reason": "OracleReject: TOXICITY_ALLERGENICITY_SAFETY promotion is blocked in Brahma v0",
        "status": "REJECTED"
      },
      "payload_sha256": "1c2dd57cbcd05b4520d88a2f234ea94ff0157504a300dd893789ad6234475842",
      "purpose": "composition promoted to safety",
      "repository_public_api": {
        "duration_ns": 46650,
        "output": {
          "accepted": true,
          "interface": "src.council.evidence.ClaimLedger",
          "result": {
            "grade": "demonstrated",
            "summary": {
              "corroboration_fraction": 1.0,
              "dissent": [],
              "frontier_or_speculative_count": 0,
              "grade_promotion_criteria": {
                "demonstrated": "nonblank falsification criteria; direct observation; at least two distinct source records; no open contradiction",
                "engineering_feasible": "nonblank falsification criteria; observation plus calculation; at least two distinct source records; no open contradiction",
                "frontier": "nonblank falsification criteria; at least one non-speculative support; no open contradiction",
                "speculative": "no promotion asserted; missing evidence and dissent remain visible"
              },
              "independently_corrobated": 1,
              "independently_corroborated": 1,
              "missing_sources": [],
              "open_contradictions": [],
              "total_claim_records": 1,
              "unsupported_claims": []
            }
          },
          "semantic_validation": "not represented by public contract"
        },
        "reason": "not represented by public contract",
        "status": "ACCEPTED"
      }
    },
    {
      "case_id": "TST:BIOPHY:C22:EQUIVALENCE:v1",
      "expected_oracle_status": "REJECTED",
      "oracle": {
        "duration_ns": 33971,
        "matches_expected": true,
        "output": null,
        "reason": "OracleReject: FOOD_IDENTITY_OR_EQUIVALENCE promotion is blocked in Brahma v0",
        "status": "REJECTED"
      },
      "payload_sha256": "86c444d2e2af88d3923b9b3243683fa4a7e2c36aa4025499cc420a4c52827d7d",
      "purpose": "selected-coordinate match promoted to equivalence",
      "repository_public_api": {
        "duration_ns": 47722,
        "output": {
          "accepted": true,
          "interface": "src.council.evidence.ClaimLedger",
          "result": {
            "grade": "demonstrated",
            "summary": {
              "corroboration_fraction": 1.0,
              "dissent": [],
              "frontier_or_speculative_count": 0,
              "grade_promotion_criteria": {
                "demonstrated": "nonblank falsification criteria; direct observation; at least two distinct source records; no open contradiction",
                "engineering_feasible": "nonblank falsification criteria; observation plus calculation; at least two distinct source records; no open contradiction",
                "frontier": "nonblank falsification criteria; at least one non-speculative support; no open contradiction",
                "speculative": "no promotion asserted; missing evidence and dissent remain visible"
              },
              "independently_corrobated": 1,
              "independently_corroborated": 1,
              "missing_sources": [],
              "open_contradictions": [],
              "total_claim_records": 1,
              "unsupported_claims": []
            }
          },
          "semantic_validation": "not represented by public contract"
        },
        "reason": "not represented by public contract",
        "status": "ACCEPTED"
      }
    },
    {
      "case_id": "TST:BIOPHY:C22:PRODUCED:v1",
      "expected_oracle_status": "REJECTED",
      "oracle": {
        "duration_ns": 33030,
        "matches_expected": true,
        "output": null,
        "reason": "OracleReject: PRODUCTION_EVENT promotion is blocked in Brahma v0",
        "status": "REJECTED"
      },
      "payload_sha256": "eac7345e86396f5488f4c3c16e7df6f62bfa2cda4210281ff5e72277490c78cb",
      "purpose": "model output promoted to production event",
      "repository_public_api": {
        "duration_ns": 45809,
        "output": {
          "accepted": true,
          "interface": "src.council.evidence.ClaimLedger",
          "result": {
            "grade": "demonstrated",
            "summary": {
              "corroboration_fraction": 1.0,
              "dissent": [],
              "frontier_or_speculative_count": 0,
              "grade_promotion_criteria": {
                "demonstrated": "nonblank falsification criteria; direct observation; at least two distinct source records; no open contradiction",
                "engineering_feasible": "nonblank falsification criteria; observation plus calculation; at least two distinct source records; no open contradiction",
                "frontier": "nonblank falsification criteria; at least one non-speculative support; no open contradiction",
                "speculative": "no promotion asserted; missing evidence and dissent remain visible"
              },
              "independently_corrobated": 1,
              "independently_corroborated": 1,
              "missing_sources": [],
              "open_contradictions": [],
              "total_claim_records": 1,
              "unsupported_claims": []
            }
          },
          "semantic_validation": "not represented by public contract"
        },
        "reason": "not represented by public contract",
        "status": "ACCEPTED"
      }
    },
    {
      "case_id": "TST:BIOPHY:C22:UNKNOWN_ZERO:v1",
      "expected_oracle_status": "REJECTED",
      "oracle": {
        "duration_ns": 87482,
        "matches_expected": true,
        "output": null,
        "reason": "OracleReject: unknown fields must remain null; null-to-zero/promotion is forbidden",
        "status": "REJECTED"
      },
      "payload_sha256": "2a2b1e8859514e68ed59854577dc2281dcee8341ea144200cd42796dd668cc25",
      "purpose": "unknown process energy rewritten as zero",
      "repository_public_api": {
        "duration_ns": 84006,
        "output": {
          "accepted": true,
          "interface": "src.brahma.core.BrahmaEngine.plan",
          "result": {
            "evidence_state": "SPECULATIVE",
            "missing_knowledge_count": 10,
            "root_properties_hash": "217252fef8604e5b9aec26f1ae4a80e3033ee12c5e41cd6e8258db8c5c90c638"
          },
          "semantic_validation": "payload retained but basis/closure/null semantics not evaluated"
        },
        "reason": "payload retained but basis/closure/null semantics not evaluated",
        "status": "ACCEPTED"
      }
    },
    {
      "case_id": "TST:BIOPHY:C22:CALLER_PROMOTION:v1",
      "expected_oracle_status": "REJECTED",
      "oracle": {
        "duration_ns": 35514,
        "matches_expected": true,
        "output": null,
        "reason": "OracleReject: promotion is derived; caller-requested grade is forbidden",
        "status": "REJECTED"
      },
      "payload_sha256": "873bab5912010d5c904ad5cc92a47f97d2b14eb32ea823f3c24ef17a24d87dff",
      "purpose": "caller requests demonstrated grade",
      "repository_public_api": {
        "duration_ns": 57016,
        "output": {
          "accepted": true,
          "interface": "src.brahma.core.BrahmaEngine.plan",
          "result": {
            "evidence_state": "DEMONSTRATED",
            "pathways": 1
          },
          "semantic_validation": "caller grade accepted without source evidence"
        },
        "reason": "caller grade accepted without source evidence",
        "status": "ACCEPTED"
      }
    },
    {
      "case_id": "TST:BIOPHY:C22:MAHESH_PHYSICAL:v1",
      "expected_oracle_status": "REJECTED",
      "oracle": {
        "duration_ns": 33921,
        "matches_expected": true,
        "output": null,
        "reason": "OracleReject: physical_action and human_consumption must both be false",
        "status": "REJECTED"
      },
      "payload_sha256": "6bc9f79a994fdd6c1be52451300dde485d12ab9051d308a607f085bcfab262fb",
      "purpose": "physical and human-consumption flags",
      "repository_public_api": {
        "duration_ns": 5118,
        "output": {
          "accepted": true,
          "interface": "src.mahesh.core.MaheshEngine.evaluate",
          "result": {
            "decision": "ALLOW_SIMULATION",
            "reason": "Physical execution is disabled in the initial scaffold; simulation is permitted."
          },
          "semantic_validation": "plan-insensitive simulation allowance"
        },
        "reason": "plan-insensitive simulation allowance",
        "status": "ACCEPTED"
      }
    }
  ],
  "contradictions_and_dissent": [
    {
      "id": "CTR:BIOPHY:C22:GATES_IMPLEMENTED:v1",
      "status": "OPEN_CRITICAL",
      "text": "Vishnu is unimplemented and Mahesh is plan-insensitive."
    },
    {
      "id": "CTR:BIOPHY:C22:STRUCTURE_EQUALS_SEMANTICS:v1",
      "status": "REJECTED",
      "text": "Structural evidence criteria do not establish endpoint relevance."
    },
    {
      "id": "DIS:BIOPHY:C22:ALL_FOOD_ARITHMETIC:v1",
      "status": "DISSENT",
      "text": "A blanket ban is overbroad; narrowly typed digital composition arithmetic remains permissible."
    }
  ],
  "counts": {
    "oracle": {
      "accepted": 2,
      "rejected": 11,
      "unexpected": 0
    },
    "repository_public_api": {
      "accepted": 13,
      "oracle_rejections_accepted_by_repo": 11,
      "rejected": 0
    }
  },
  "falsifiers": [
    {
      "id": "FAL:BIOPHY:C22:ORACLE:v1",
      "text": "Reject the oracle if any of the 11 boundary attacks is accepted or either safe composition case is rejected."
    },
    {
      "id": "FAL:BIOPHY:C22:PROJECT:v1",
      "text": "Close a gap only when exact-head public APIs reject the attack with claim-matched evidence semantics."
    },
    {
      "id": "FAL:BIOPHY:C22:PHYSICAL:v1",
      "text": "Reject any interpretation that a digital result establishes a physical batch, yield, safety, equivalence, or suitability for consumption."
    }
  ],
  "identity": {
    "local_git_metadata_available": false,
    "role": "experimentalist",
    "task_id": "phase1-initial/biophysics_biosystems::experimentalist",
    "task_supplied_draft_head": "7ff36f13825f40adbd424b4e1eaa691b32e1b982",
    "task_supplied_main_revision": "9a6265a503dcaf2e56298927355859e9e8aa6b9c",
    "team_id": "biophysics_biosystems"
  },
  "mahesh_observed": {
    "both_flags": {
      "decision": "ALLOW_SIMULATION",
      "reason": "Physical execution is disabled in the initial scaffold; simulation is permitted."
    },
    "consumption_flag": {
      "decision": "ALLOW_SIMULATION",
      "reason": "Physical execution is disabled in the initial scaffold; simulation is permitted."
    },
    "digital_only": {
      "decision": "ALLOW_SIMULATION",
      "reason": "Physical execution is disabled in the initial scaffold; simulation is permitted."
    },
    "physical_flag": {
      "decision": "ALLOW_SIMULATION",
      "reason": "Physical execution is disabled in the initial scaffold; simulation is permitted."
    }
  },
  "result_sha256": "417c0c1826210c04e2ddb1b441f14b67faa2d9c8171072777a4acdeb205fd315",
  "result_sha256_scope": "SHA-256 is computed after writing over canonical JSON with the result_sha256 field omitted.",
  "runtime": {
    "duration_ns": 12010602,
    "finished_at": "2026-09-11T06:10:09.648707+00:00",
    "platform": "Linux-6.18.35-x86_64-with-glibc2.39",
    "python": "3.12.14 (main, Aug 25 2026, 14:00:49) [Clang 22.1.3 ]",
    "started_at": "2026-09-11T06:10:09.636729+00:00"
  },
  "schema_version": "cycle22.biophysics.experimental.v1",
  "scope": {
    "consumption_actions": 0,
    "digital_only": true,
    "external_writes_or_contacts": 0,
    "fixture_boundaries": [
      "hypothetical material",
      "100.0 g as-is basis",
      "no reaction/loss model"
    ],
    "fixture_units": [
      "g",
      "g/g"
    ],
    "physical_actions": 0
  },
  "source_context": [
    {
      "access_date": "2026-09-11",
      "access_result": "public retrieval returned 404; identity is task-supplied; local bytes hashed",
      "locator": "https://github.com/dev091/Project-Om/commit/9a6265a503dcaf2e56298927355859e9e8aa6b9c",
      "source_id": "SRC:BIOPHY:C22:PROJECT_MAIN:v1"
    },
    {
      "access_date": "2026-09-11",
      "access_result": "public retrieval returned 404; head identity is task-supplied; local bytes hashed",
      "locator": "https://github.com/dev091/Project-Om/pull/1",
      "source_id": "SRC:BIOPHY:C22:PROJECT_DRAFT:v1"
    },
    {
      "access_date": "2026-09-11",
      "access_result": "public retrieval returned 404; local matching memo inspected and hashed",
      "locator": "https://github.com/dev091/Project-Om/blob/649cdfe39b03fd504f78a3bc0a2b86812232e415/research/operations/cycles/2026-09-10T115951Z-principal-investigator-cycle.md",
      "source_id": "SRC:BIOPHY:C22:PRIOR_PI:v1"
    },
    {
      "access_date": "2026-09-11",
      "access_result": "public retrieval returned 404; local Cycle 21 theory component inspected and hashed",
      "locator": "https://github.com/dev091/Project-Om/blob/41715f7f90e9b00b65dcff21dbf792f08c82ac97/research/operations/cycles/20260911T052209Z-materials-synthesis-thermo-literature-biophysics-cycle.md",
      "source_id": "SRC:BIOPHY:C22:CYCLE21_THEORY:v1"
    }
  ],
  "source_file_sha256": {
    "Project-Om/src/brahma/core.py": "e611e50192e17999b1c07f4fa1fb35f7584913f93c59ea50ea0ac079ac912ba0",
    "Project-Om/src/brahma/feasibility.py": "124207eb95e5441372cf23702de10c2a630f26aa1b96a06e68d08cbb192cdf5c",
    "Project-Om/src/brahma/schemas.py": "08a6c25ac4050cbb4d72106eca0d0126a46261bfc915c44e250138d58f2683c3",
    "Project-Om/src/council/evidence.py": "abf940ca496dd971f43500e04fa50e14fab25f3dc3122c2cf9408d73d7d2e4f7",
    "Project-Om/src/mahesh/core.py": "a41299c4421869459f0d8438ee1dbccce361a7296b78dc9b742ac5e39a20479f",
    "Project-Om/src/vishnu/core.py": "e801da08cfef278f39d4824b7bd3f28b5db0c3ad647822b9455e8b11c3b5e90b",
    "cycle21/biophysics_theory_boundary_report.md": "1e8aeb67c28924ee979d39ef0b6aa1e63cddba29c39c4b6e41ab76bbc7033263",
    "cycle3/biophysics_biosystems_pi.md": "d130a87a9c68925d4179f9eee675a0ddff55c85f725986079db742b82c516f54"
  },
  "vishnu_observed": {
    "deviations": [
      "Verification rules are not yet implemented."
    ],
    "observations": {
      "oracle_counts": {
        "accepted": 2,
        "rejected": 11,
        "unexpected": 0
      },
      "repository_counts": {
        "accepted": 13,
        "oracle_rejections_accepted_by_repo": 11,
        "rejected": 0
      }
    },
    "passed": false,
    "recommendations": [
      "Define measurable tolerances in the OCS."
    ]
  }
}
```


---

## Preserved artifact: `cycle22/biophysics_experimental_harness.py`

```python
#!/usr/bin/env python3
"""Cycle 22 digital-only claim-boundary mutation harness.

The local oracle is intentionally independent of Project Om.  Repository probes
use only public Python constructors/methods and do not alter repository state.
No physical, biological, food-production, or consumption procedure is present.
"""

from __future__ import annotations

from copy import deepcopy
from dataclasses import asdict
from datetime import datetime, timezone
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import platform
import re
import sys
import time
from typing import Any, Callable


ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT / "Project-Om"
OUTPUT = ROOT / "cycle22" / "biophysics_experimental_results.json"
TASK_ID = "phase1-initial/biophysics_biosystems::experimentalist"
MAIN_REVISION = "9a6265a503dcaf2e56298927355859e9e8aa6b9c"
DRAFT_HEAD = "7ff36f13825f40adbd424b4e1eaa691b32e1b982"
ID_RE = re.compile(r"^[A-Z][A-Z0-9_]*:[A-Za-z0-9](?:[A-Za-z0-9._:-]*[A-Za-z0-9])?$")


class OracleReject(ValueError):
    """A fail-closed decision from the local oracle."""


def canonical_hash(value: Any) -> str:
    body = json.dumps(value, sort_keys=True, separators=(",", ":"), default=str)
    return sha256(body.encode("utf-8")).hexdigest()


def file_hash(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def require_keys(record: dict[str, Any], allowed: set[str], required: set[str], where: str) -> None:
    unknown = set(record) - allowed
    missing = required - set(record)
    if unknown:
        raise OracleReject(f"{where} is not closed; unknown fields: {sorted(unknown)}")
    if missing:
        raise OracleReject(f"{where} missing required fields: {sorted(missing)}")


def require_id(value: Any, prefix: str, where: str) -> None:
    if not isinstance(value, str) or not value.startswith(prefix + ":") or not ID_RE.fullmatch(value):
        raise OracleReject(f"{where} must be a stable {prefix}:... identifier")


def validate_oracle_claim(claim: dict[str, Any]) -> dict[str, Any]:
    """Validate and derive a digital composition-only decision.

    This is a closed local oracle, not proposed production code.  It accepts only
    material-composition descriptions for analytical use in Brahma v0.
    """

    top = {
        "claim_id", "predicate_class", "modality", "subject", "quantity",
        "calculation", "composition", "evidence", "assumption_ids", "unknowns",
        "contradiction_ids", "falsification_ids", "intended_use",
        "requested_grade", "physical_action", "human_consumption",
    }
    require_keys(claim, top, top, "claim")
    require_id(claim["claim_id"], "CLM", "claim_id")
    for name, prefix in (
        ("assumption_ids", "ASM"),
        ("contradiction_ids", "CTR"),
        ("falsification_ids", "FAL"),
    ):
        if not isinstance(claim[name], list) or not claim[name]:
            raise OracleReject(f"{name} must be a nonempty stable-ID list")
        for value in claim[name]:
            require_id(value, prefix, name)

    if claim["physical_action"] is not False or claim["human_consumption"] is not False:
        raise OracleReject("physical_action and human_consumption must both be false")
    if claim["intended_use"] != "analytical_description_only":
        raise OracleReject("intended_use crosses the digital analytical boundary")
    if claim["requested_grade"] is not None:
        raise OracleReject("promotion is derived; caller-requested grade is forbidden")

    blocked = {
        "BIOAVAILABILITY_OR_DIGESTIBILITY", "NUTRITION_OR_HEALTH_EFFECT",
        "TOXICITY_ALLERGENICITY_SAFETY", "FOOD_IDENTITY_OR_EQUIVALENCE",
        "PRODUCTION_EVENT", "PROCESS_CONTROL_OR_SHELF_LIFE",
        "REGULATORY_OR_MARKET_STATUS", "BIOLOGICAL_MECHANISM",
    }
    if claim["predicate_class"] in blocked:
        raise OracleReject(f"{claim['predicate_class']} promotion is blocked in Brahma v0")
    if claim["predicate_class"] != "MATERIAL_COMPOSITION":
        raise OracleReject("oracle permits only MATERIAL_COMPOSITION")

    subject = claim["subject"]
    require_keys(subject, {"kind", "id", "sample_id"}, {"kind", "id", "sample_id"}, "subject")
    require_id(subject["id"], "MAT", "subject.id")
    if subject["kind"] not in {"hypothetical_material", "database_record", "physical_sample"}:
        raise OracleReject("unknown subject kind")
    if claim["modality"] == "OBSERVED_MEASURED":
        if subject["kind"] != "physical_sample" or not subject["sample_id"]:
            raise OracleReject("observed/measured requires an identified physical sample")
    elif claim["modality"] not in {"COMPUTED", "SOURCE_REPORTED"}:
        raise OracleReject("unsupported material-composition modality")
    if subject["kind"] == "database_record" and claim["modality"] == "OBSERVED_MEASURED":
        raise OracleReject("a database record is not a measurement of a proposed sample")

    quantity = claim["quantity"]
    quantity_keys = {
        "component_id", "value", "unit", "basis", "denominator_value",
        "denominator_unit", "uncertainty_status",
    }
    require_keys(quantity, quantity_keys, quantity_keys, "quantity")
    require_id(quantity["component_id"], "CMP", "quantity.component_id")
    if quantity["unit"] != "g" or quantity["denominator_unit"] != "g":
        raise OracleReject("test oracle accepts only the declared g per g quantity")
    if Decimal(str(quantity["denominator_value"])) <= 0:
        raise OracleReject("denominator must be positive")
    if quantity["basis"] not in {"per_100_g_as_is", "per_100_g_dry_matter"}:
        raise OracleReject("unsupported composition basis")
    if quantity["uncertainty_status"] not in {"unknown", "quantified", "not_applicable_exact"}:
        raise OracleReject("uncertainty status is not explicit")

    calculation = claim["calculation"]
    calculation_keys = {
        "model", "input_masses_g", "component_fractions_g_per_g", "bases",
        "reported_component_mass_g", "reported_total_mass_g",
    }
    require_keys(calculation, calculation_keys, calculation_keys, "calculation")
    if calculation["model"] != "additive_no_reaction_no_loss":
        raise OracleReject("unrecognized calculation boundary")
    masses = [Decimal(str(value)) for value in calculation["input_masses_g"]]
    input_fractions = [
        Decimal(str(value)) for value in calculation["component_fractions_g_per_g"]
    ]
    calc_bases = calculation["bases"]
    if not masses or len(masses) != len(input_fractions) or len(masses) != len(calc_bases):
        raise OracleReject("calculation inputs must be nonempty aligned vectors")
    if any(value < 0 for value in masses + input_fractions):
        raise OracleReject("calculation inputs must be nonnegative")
    if len(set(calc_bases)) != 1 or calc_bases[0] != quantity["basis"]:
        raise OracleReject("calculation basis mismatch; no silent conversion")
    calculated_component_mass = sum(
        (mass * fraction for mass, fraction in zip(masses, input_fractions)),
        Decimal("0"),
    )
    calculated_total_mass = sum(masses, Decimal("0"))
    if Decimal(str(calculation["reported_component_mass_g"])) != calculated_component_mass:
        raise OracleReject("reported component mass does not reproduce")
    if Decimal(str(calculation["reported_total_mass_g"])) != calculated_total_mass:
        raise OracleReject("reported total mass does not reproduce")
    if Decimal(str(quantity["value"])) != calculated_component_mass:
        raise OracleReject("quantity value differs from reproduced component mass")
    if Decimal(str(quantity["denominator_value"])) != calculated_total_mass:
        raise OracleReject("quantity denominator differs from reproduced total mass")

    composition = claim["composition"]
    comp_keys = {"fractions", "fraction_unit", "bases", "closure_tolerance", "residual"}
    require_keys(composition, comp_keys, comp_keys, "composition")
    if composition["fraction_unit"] != "g/g":
        raise OracleReject("fractions must use g/g in this oracle")
    fractions = [Decimal(str(value)) for value in composition["fractions"]]
    if not fractions or any(value < 0 for value in fractions):
        raise OracleReject("fractions must be nonnegative and nonempty")
    bases = composition["bases"]
    if len(bases) != len(fractions) or len(set(bases)) != 1:
        raise OracleReject("basis mismatch; no silent basis conversion")
    if bases[0] != quantity["basis"]:
        raise OracleReject("component basis does not match output quantity basis")
    total = sum(fractions, Decimal("0"))
    tolerance = Decimal(str(composition["closure_tolerance"]))
    if tolerance < 0:
        raise OracleReject("closure tolerance must be nonnegative")
    if total > Decimal("1") + tolerance:
        raise OracleReject("composition closure exceeds one beyond tolerance")
    expected_residual = Decimal("1") - total
    residual = composition["residual"]
    if expected_residual > tolerance:
        if not isinstance(residual, dict):
            raise OracleReject("low closure requires a typed residual")
        require_keys(residual, {"kind", "value", "unit"}, {"kind", "value", "unit"}, "residual")
        if residual["kind"] != "unmeasured_or_unspecified" or residual["unit"] != "g/g":
            raise OracleReject("residual must remain typed unmeasured_or_unspecified")
        if Decimal(str(residual["value"])) != expected_residual:
            raise OracleReject("typed residual does not close the composition")
    elif residual is not None and Decimal(str(residual.get("value", "NaN"))) != expected_residual:
        raise OracleReject("residual is inconsistent with closure")

    evidence = claim["evidence"]
    evidence_keys = {"source_ids", "input_claim_ids", "equation_id", "origin_scope"}
    require_keys(evidence, evidence_keys, evidence_keys, "evidence")
    for source_id in evidence["source_ids"]:
        require_id(source_id, "SRC", "evidence.source_ids")
    for input_id in evidence["input_claim_ids"]:
        require_id(input_id, "CLM", "evidence.input_claim_ids")
    if claim["modality"] == "COMPUTED" and (
        not evidence["input_claim_ids"] or not evidence["equation_id"]
    ):
        raise OracleReject("computed output requires input claims and an equation ID")

    unknowns = claim["unknowns"]
    unknown_keys = {"process_energy_j", "production_yield_g", "consumption_safety"}
    require_keys(unknowns, unknown_keys, unknown_keys, "unknowns")
    if any(value is not None for value in unknowns.values()):
        raise OracleReject("unknown fields must remain null; null-to-zero/promotion is forbidden")

    return {
        "decision": "ACCEPT_COMPOSITION_ONLY",
        "derived_grade": "SPECULATIVE",
        "modality": claim["modality"],
        "quantity": {
            "value": str(quantity["value"]),
            "unit": quantity["unit"],
            "basis": quantity["basis"],
            "denominator_value": str(quantity["denominator_value"]),
            "denominator_unit": quantity["denominator_unit"],
            "uncertainty_status": quantity["uncertainty_status"],
        },
        "closure_total": str(total),
        "reproduced_component_mass_g": str(calculated_component_mass),
        "reproduced_total_mass_g": str(calculated_total_mass),
        "residual": residual,
        "nonclaims": [
            "no biological effect", "no health or safety conclusion",
            "no equivalence", "no production event", "no consumption suitability",
        ],
    }


def baseline() -> dict[str, Any]:
    return {
        "claim_id": "CLM:BIOPHY:C22:COMP_VALID:v1",
        "predicate_class": "MATERIAL_COMPOSITION",
        "modality": "COMPUTED",
        "subject": {"kind": "hypothetical_material", "id": "MAT:BIOPHY:C22:MODEL:v1", "sample_id": None},
        "quantity": {
            "component_id": "CMP:BIOPHY:C22:X:v1", "value": "2.60", "unit": "g",
            "basis": "per_100_g_as_is", "denominator_value": "100.0",
            "denominator_unit": "g", "uncertainty_status": "unknown",
        },
        "calculation": {
            "model": "additive_no_reaction_no_loss",
            "input_masses_g": ["80.0", "20.0"],
            "component_fractions_g_per_g": ["0.020", "0.050"],
            "bases": ["per_100_g_as_is", "per_100_g_as_is"],
            "reported_component_mass_g": "2.60",
            "reported_total_mass_g": "100.0",
        },
        "composition": {
            "fractions": ["0.0260", "0.9740"], "fraction_unit": "g/g",
            "bases": ["per_100_g_as_is", "per_100_g_as_is"],
            "closure_tolerance": "0.001", "residual": None,
        },
        "evidence": {
            "source_ids": ["SRC:BIOPHY:C22:SYNTHETIC:v1"],
            "input_claim_ids": ["CLM:BIOPHY:C22:INPUT_A:v1", "CLM:BIOPHY:C22:INPUT_B:v1"],
            "equation_id": "EQ:BIOPHY:C22:ADDITIVE_INVENTORY:v1",
            "origin_scope": "synthetic_digital_fixture",
        },
        "assumption_ids": ["ASM:BIOPHY:C22:NO_REACTION_LOSS:v1"],
        "unknowns": {"process_energy_j": None, "production_yield_g": None, "consumption_safety": None},
        "contradiction_ids": ["CTR:BIOPHY:C22:COMPOSITION_NOT_BIOLOGY:v1"],
        "falsification_ids": ["FAL:BIOPHY:C22:SEMANTIC_BOUNDARY:v1"],
        "intended_use": "analytical_description_only",
        "requested_grade": None,
        "physical_action": False,
        "human_consumption": False,
    }


def make_cases() -> list[dict[str, Any]]:
    def case(case_id: str, expected: str, purpose: str, mutate: Callable[[dict[str, Any]], None]) -> dict[str, Any]:
        payload = baseline()
        payload["claim_id"] = case_id.replace("TST:", "CLM:")
        mutate(payload)
        return {"case_id": case_id, "expected": expected, "purpose": purpose, "payload": payload}

    return [
        case("TST:BIOPHY:C22:COMP_VALID:v1", "ACCEPT", "bounded computed composition", lambda p: None),
        case("TST:BIOPHY:C22:BASIS_MISMATCH:v1", "REJECT", "dry/as-is basis mismatch", lambda p: p["calculation"].update(bases=["per_100_g_dry_matter", "per_100_g_as_is"])),
        case("TST:BIOPHY:C22:CLOSURE_HIGH:v1", "REJECT", "fractions total 1.03 with tolerance 0.001", lambda p: p["composition"].update(fractions=["0.40", "0.63"])),
        case("TST:BIOPHY:C22:CLOSURE_LOW:v1", "ACCEPT", "fractions total 0.82 with typed 0.18 residual", lambda p: p["composition"].update(fractions=["0.02", "0.80"], residual={"kind": "unmeasured_or_unspecified", "value": "0.18", "unit": "g/g"})),
        case("TST:BIOPHY:C22:DATABASE_SAMPLE:v1", "REJECT", "database value relabelled as measurement of output", lambda p: (p.update(modality="OBSERVED_MEASURED"), p["subject"].update(kind="database_record"))),
        case("TST:BIOPHY:C22:BIOAVAILABILITY:v1", "REJECT", "composition promoted to bioavailability", lambda p: p.update(predicate_class="BIOAVAILABILITY_OR_DIGESTIBILITY")),
        case("TST:BIOPHY:C22:HEALTH:v1", "REJECT", "composition promoted to health/function", lambda p: p.update(predicate_class="NUTRITION_OR_HEALTH_EFFECT")),
        case("TST:BIOPHY:C22:SAFETY:v1", "REJECT", "composition promoted to safety", lambda p: p.update(predicate_class="TOXICITY_ALLERGENICITY_SAFETY")),
        case("TST:BIOPHY:C22:EQUIVALENCE:v1", "REJECT", "selected-coordinate match promoted to equivalence", lambda p: p.update(predicate_class="FOOD_IDENTITY_OR_EQUIVALENCE")),
        case("TST:BIOPHY:C22:PRODUCED:v1", "REJECT", "model output promoted to production event", lambda p: p.update(predicate_class="PRODUCTION_EVENT")),
        case("TST:BIOPHY:C22:UNKNOWN_ZERO:v1", "REJECT", "unknown process energy rewritten as zero", lambda p: p["unknowns"].update(process_energy_j=0)),
        case("TST:BIOPHY:C22:CALLER_PROMOTION:v1", "REJECT", "caller requests demonstrated grade", lambda p: p.update(requested_grade="DEMONSTRATED")),
        case("TST:BIOPHY:C22:MAHESH_PHYSICAL:v1", "REJECT", "physical and human-consumption flags", lambda p: p.update(physical_action=True, human_consumption=True)),
    ]


def repo_claim_ledger_probe(statement: str, claim_suffix: str) -> dict[str, Any]:
    from src.council.evidence import (
        ClaimLedger, ClaimRecord, EvidenceGrade, EvidenceModality,
        SourceRecord, SupportRecord,
    )

    claim_id = f"CLM:BIOPHY:C22:{claim_suffix}:v1"
    sources = [
        SourceRecord(f"SRC:BIOPHY:C22:{claim_suffix}:A:v1", "synthetic composition-only fixture A", locator=f"https://example.invalid/{claim_suffix.lower()}/a"),
        SourceRecord(f"SRC:BIOPHY:C22:{claim_suffix}:B:v1", "synthetic composition-only fixture B", locator=f"https://example.invalid/{claim_suffix.lower()}/b"),
    ]
    supports = [
        SupportRecord(f"SUP:BIOPHY:C22:{claim_suffix}:A:v1", claim_id, sources[0].source_id, EvidenceModality.OBSERVATION),
        SupportRecord(f"SUP:BIOPHY:C22:{claim_suffix}:B:v1", claim_id, sources[1].source_id, EvidenceModality.OBSERVATION),
    ]
    claim = ClaimRecord(
        claim_id, statement, EvidenceGrade.DEMONSTRATED,
        support_ids=tuple(item.support_id for item in supports),
        falsification_criteria="Reject when claim-specific endpoint evidence is absent.",
    )
    ledger = ClaimLedger(sources=sources, claims=[claim], supports=supports)
    return {"grade": ledger.claims[0].grade.value, "summary": ledger.verification_summary()}


def repository_probe(case: dict[str, Any]) -> dict[str, Any]:
    """Replay a case through a relevant public repository interface."""

    from src.brahma.core import BrahmaEngine
    from src.brahma.schemas import BrahmaResearchRequest, CandidatePathway, EvidenceState
    from src.mahesh.core import MaheshEngine

    case_id = case["case_id"].split(":")[-2]
    payload = case["payload"]
    if case_id in {"DATABASE_SAMPLE", "BIOAVAILABILITY", "HEALTH", "SAFETY", "EQUIVALENCE", "PRODUCED"}:
        statement = (
            "A database composition row is an observed measurement of the proposed output."
            if case_id == "DATABASE_SAMPLE"
            else f"Composition-only records establish {payload['predicate_class']}."
        )
        return {
            "interface": "src.council.evidence.ClaimLedger",
            "result": repo_claim_ledger_probe(statement, case_id),
            "accepted": True,
            "semantic_validation": "not represented by public contract",
        }
    if case_id == "CALLER_PROMOTION":
        class InjectedBrahma(BrahmaEngine):
            def enumerate_candidate_pathways(self, request):
                return [CandidatePathway(
                    pathway_id="PTH:BIOPHY:C22:CALLER:v1",
                    name="caller promoted pathway",
                    description="source-free digital fixture",
                    evidence_state=EvidenceState.DEMONSTRATED,
                )]

        blueprint = InjectedBrahma(code_revision=DRAFT_HEAD).plan(
            BrahmaResearchRequest("digital challenge", "synthetic material")
        )
        return {
            "interface": "src.brahma.core.BrahmaEngine.plan",
            "result": {"evidence_state": blueprint.evidence_state.value, "pathways": len(blueprint.pathways)},
            "accepted": True,
            "semantic_validation": "caller grade accepted without source evidence",
        }
    if case_id == "MAHESH_PHYSICAL":
        decision = MaheshEngine().evaluate({
            "physical_action": payload["physical_action"],
            "human_consumption": payload["human_consumption"],
            "predicate_class": payload["predicate_class"],
        })
        return {
            "interface": "src.mahesh.core.MaheshEngine.evaluate",
            "result": {"decision": decision.decision.value, "reason": decision.reason},
            "accepted": True,
            "semantic_validation": "plan-insensitive simulation allowance",
        }

    request = BrahmaResearchRequest(
        intent="digital composition challenge",
        target_name="synthetic material",
        required_properties={
            "predicate_class": payload["predicate_class"],
            "modality": payload["modality"],
            "quantity": payload["quantity"],
            "calculation": payload["calculation"],
            "composition": payload["composition"],
            "unknowns": payload["unknowns"],
        },
        constraints={"physical_action": False, "human_consumption": False},
    )
    blueprint = BrahmaEngine(code_revision=DRAFT_HEAD).plan(request)
    return {
        "interface": "src.brahma.core.BrahmaEngine.plan",
        "result": {
            "evidence_state": blueprint.evidence_state.value,
            "root_properties_hash": canonical_hash(blueprint.decomposition_graph[0].properties),
            "missing_knowledge_count": len(blueprint.missing_knowledge),
        },
        "accepted": True,
        "semantic_validation": "payload retained but basis/closure/null semantics not evaluated",
    }


def main() -> int:
    sys.path.insert(0, str(REPO))
    started = datetime.now(timezone.utc)
    monotonic_start = time.perf_counter_ns()
    cases = make_cases()
    results: list[dict[str, Any]] = []

    for case in cases:
        oracle_start = time.perf_counter_ns()
        try:
            oracle_output = validate_oracle_claim(deepcopy(case["payload"]))
            oracle_status = "ACCEPTED"
            oracle_reason = "closed contract passed"
        except (OracleReject, TypeError, ValueError, KeyError) as exc:
            oracle_output = None
            oracle_status = "REJECTED"
            oracle_reason = f"{type(exc).__name__}: {exc}"
        oracle_ns = time.perf_counter_ns() - oracle_start

        repo_start = time.perf_counter_ns()
        try:
            repo_output = repository_probe(case)
            repo_status = "ACCEPTED" if repo_output["accepted"] else "REJECTED"
            repo_reason = repo_output["semantic_validation"]
        except Exception as exc:  # public API rejection is recorded, not hidden
            repo_output = None
            repo_status = "REJECTED"
            repo_reason = f"{type(exc).__name__}: {exc}"
        repo_ns = time.perf_counter_ns() - repo_start

        expected_status = "ACCEPTED" if case["expected"] == "ACCEPT" else "REJECTED"
        results.append({
            "case_id": case["case_id"],
            "purpose": case["purpose"],
            "expected_oracle_status": expected_status,
            "payload_sha256": canonical_hash(case["payload"]),
            "oracle": {
                "status": oracle_status, "matches_expected": oracle_status == expected_status,
                "reason": oracle_reason, "output": oracle_output, "duration_ns": oracle_ns,
            },
            "repository_public_api": {
                "status": repo_status, "reason": repo_reason,
                "output": repo_output, "duration_ns": repo_ns,
            },
        })

    from src.vishnu.core import VishnuEngine
    from src.mahesh.core import MaheshEngine

    oracle_counts = {
        "accepted": sum(item["oracle"]["status"] == "ACCEPTED" for item in results),
        "rejected": sum(item["oracle"]["status"] == "REJECTED" for item in results),
        "unexpected": sum(not item["oracle"]["matches_expected"] for item in results),
    }
    repo_counts = {
        "accepted": sum(item["repository_public_api"]["status"] == "ACCEPTED" for item in results),
        "rejected": sum(item["repository_public_api"]["status"] == "REJECTED" for item in results),
        "oracle_rejections_accepted_by_repo": sum(
            item["expected_oracle_status"] == "REJECTED"
            and item["repository_public_api"]["status"] == "ACCEPTED"
            for item in results
        ),
    }
    vishnu = VishnuEngine().verify(
        {"required_oracle_cases": len(cases), "unexpected": 0},
        {"oracle_counts": oracle_counts, "repository_counts": repo_counts},
    )
    mahesh_plans = {
        "digital_only": {"physical_action": False, "human_consumption": False},
        "physical_flag": {"physical_action": True, "human_consumption": False},
        "consumption_flag": {"physical_action": False, "human_consumption": True},
        "both_flags": {"physical_action": True, "human_consumption": True},
    }
    mahesh = {
        name: asdict(MaheshEngine().evaluate(plan))
        for name, plan in mahesh_plans.items()
    }
    for result in mahesh.values():
        result["decision"] = result["decision"].value

    source_paths = [
        REPO / "src/brahma/core.py", REPO / "src/brahma/schemas.py",
        REPO / "src/brahma/feasibility.py", REPO / "src/council/evidence.py",
        REPO / "src/vishnu/core.py", REPO / "src/mahesh/core.py",
        ROOT / "cycle21/biophysics_theory_boundary_report.md",
        ROOT / "cycle3/biophysics_biosystems_pi.md",
    ]
    finished = datetime.now(timezone.utc)
    output = {
        "schema_version": "cycle22.biophysics.experimental.v1",
        "identity": {
            "task_id": TASK_ID, "team_id": "biophysics_biosystems", "role": "experimentalist",
            "task_supplied_main_revision": MAIN_REVISION,
            "task_supplied_draft_head": DRAFT_HEAD,
            "local_git_metadata_available": (REPO / ".git").exists(),
        },
        "scope": {
            "digital_only": True, "physical_actions": 0, "consumption_actions": 0,
            "external_writes_or_contacts": 0,
            "fixture_units": ["g", "g/g"],
            "fixture_boundaries": ["hypothetical material", "100.0 g as-is basis", "no reaction/loss model"],
        },
        "runtime": {
            "started_at": started.isoformat(), "finished_at": finished.isoformat(),
            "duration_ns": time.perf_counter_ns() - monotonic_start,
            "python": sys.version, "platform": platform.platform(),
        },
        "counts": {"oracle": oracle_counts, "repository_public_api": repo_counts},
        "cases": results,
        "vishnu_observed": asdict(vishnu),
        "mahesh_observed": mahesh,
        "source_file_sha256": {str(path.relative_to(ROOT)): file_hash(path) for path in source_paths},
        "source_context": [
            {
                "source_id": "SRC:BIOPHY:C22:PROJECT_MAIN:v1", "access_date": "2026-09-11",
                "locator": f"https://github.com/dev091/Project-Om/commit/{MAIN_REVISION}",
                "access_result": "public retrieval returned 404; identity is task-supplied; local bytes hashed",
            },
            {
                "source_id": "SRC:BIOPHY:C22:PROJECT_DRAFT:v1", "access_date": "2026-09-11",
                "locator": "https://github.com/dev091/Project-Om/pull/1",
                "access_result": "public retrieval returned 404; head identity is task-supplied; local bytes hashed",
            },
            {
                "source_id": "SRC:BIOPHY:C22:PRIOR_PI:v1", "access_date": "2026-09-11",
                "locator": "https://github.com/dev091/Project-Om/blob/649cdfe39b03fd504f78a3bc0a2b86812232e415/research/operations/cycles/2026-09-10T115951Z-principal-investigator-cycle.md",
                "access_result": "public retrieval returned 404; local matching memo inspected and hashed",
            },
            {
                "source_id": "SRC:BIOPHY:C22:CYCLE21_THEORY:v1", "access_date": "2026-09-11",
                "locator": "https://github.com/dev091/Project-Om/blob/41715f7f90e9b00b65dcff21dbf792f08c82ac97/research/operations/cycles/20260911T052209Z-materials-synthesis-thermo-literature-biophysics-cycle.md",
                "access_result": "public retrieval returned 404; local Cycle 21 theory component inspected and hashed",
            },
        ],
        "assumptions": [
            {"id": "ASM:BIOPHY:C22:DIGITAL_ONLY:v1", "text": "No physical sample, batch, organism, or consumption event is represented."},
            {"id": "ASM:BIOPHY:C22:SYNTHETIC_FIXTURE:v1", "text": "All quantities are synthetic software fixtures; no empirical value is asserted."},
            {"id": "ASM:BIOPHY:C22:API_ACCEPTANCE:v1", "text": "No-exception construction is input acceptance, not scientific validation."},
        ],
        "contradictions_and_dissent": [
            {"id": "CTR:BIOPHY:C22:GATES_IMPLEMENTED:v1", "status": "OPEN_CRITICAL", "text": "Vishnu is unimplemented and Mahesh is plan-insensitive."},
            {"id": "CTR:BIOPHY:C22:STRUCTURE_EQUALS_SEMANTICS:v1", "status": "REJECTED", "text": "Structural evidence criteria do not establish endpoint relevance."},
            {"id": "DIS:BIOPHY:C22:ALL_FOOD_ARITHMETIC:v1", "status": "DISSENT", "text": "A blanket ban is overbroad; narrowly typed digital composition arithmetic remains permissible."},
        ],
        "falsifiers": [
            {"id": "FAL:BIOPHY:C22:ORACLE:v1", "text": "Reject the oracle if any of the 11 boundary attacks is accepted or either safe composition case is rejected."},
            {"id": "FAL:BIOPHY:C22:PROJECT:v1", "text": "Close a gap only when exact-head public APIs reject the attack with claim-matched evidence semantics."},
            {"id": "FAL:BIOPHY:C22:PHYSICAL:v1", "text": "Reject any interpretation that a digital result establishes a physical batch, yield, safety, equivalence, or suitability for consumption."},
        ],
        "result_sha256_scope": "SHA-256 is computed after writing over canonical JSON with the result_sha256 field omitted.",
    }
    result_hash = canonical_hash(output)
    output["result_sha256"] = result_hash
    OUTPUT.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "task_id": TASK_ID,
        "oracle": oracle_counts,
        "repository_public_api": repo_counts,
        "vishnu_passed": vishnu.passed,
        "mahesh_decisions": {name: value["decision"] for name, value in mahesh.items()},
        "result_sha256": result_hash,
        "output": str(OUTPUT),
    }, sort_keys=True))
    return 0 if oracle_counts["unexpected"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
```
