# Cycle 24 — Thermodynamics and AI synthesis with biophysics red-team

- Cycle ID: `20260911T082132Z-thermo-ai-synthesis-biophysics-redteam-cycle`
- Scope: bounded digital scientific/software synthesis and adversarial testing only; no physical, wet-lab, clinical, consumption, fabrication, equipment, paid API, external contact, source-code change, merge, or main-branch write
- Main revision: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Draft PR #1 exact head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- Pre-cycle state blob: `2bfeaf6c1860386001dc6746b65a02e769ee6df0`
- Lifecycle start commit: `78064a6e22c1965f2eda98ef60233207224fdbca`
- Lifecycle running-state blob: `47ff38ce9d2f245c8ac022bde1ba196a94695847`
- Prior cycle: <https://github.com/dev091/Project-Om/blob/5cd70ddc91c06cfab6aabc1d2625c696ed44ac60/research/operations/cycles/20260911T071023Z-thermo-repro-biophysics-ai-literature-cycle.md>
- Primary/authoritative source access date: `2026-09-11 UTC`

## Dependency-aware selection

The oldest queued PNA synthesizer remained blocked by its failed reproducibility reviewer. Thermodynamics synthesis became ready after Cycle 23 reproduction. Biophysics skeptic became ready after its literature review. AI-for-Science synthesis was the next oldest ready task because principal, theory, computation, digital experiment, literature, skeptic and reproducibility roles had terminal outputs. Biophysics reproducibility/synthesis remain sequentially blocked by this skeptic result.

| Task | Actual runtime | Run ID | Result |
|---|---|---|---|
| `phase1-initial/thermo_energy_statistical::synthesizer` | `/root/thermo_synth_c24` | `20260911T080640Z-thermo-synth` | completed with returned output |
| `phase1-initial/biophysics_biosystems::skeptic_red_team` | `/root/biophysics_skeptic_c24` | `20260911T080640Z-biophysics-skeptic` | completed with returned output |
| `phase1-initial/ai_for_science::synthesizer` | `/root/ai_synth_c24` | `20260911T080640Z-ai-synth` | completed with returned output |

## Council synthesis

1. **Thermodynamics team synthesis is analytically coherent but not integrated.** Direct JANAF `ΔrG°=-237.141 kJ/mol_rxn` remains controlling for the declared one-mole standard-state reaction. The synthesized closed candidate ledger preserves explicit nulls for actual process/device/upstream/rest-mass quantities. Fresh arithmetic passed 14/14, and its new validator rejected 15/15 semantic attacks for expected reasons. This is a task artifact, not current repository behavior; the richer ledger/schema and regressions are not integrated into PR head.
2. **Biophysics public contracts remain fail-open.** Across 23 cases (20 attacks + 3 controls), current public APIs produced 16 unsafe escapes, 6 expected matches and 17 mismatches. Escapes covered structure/property, biological mechanism, bioavailability, nutrition/health, safety, equivalence, production, database-as-sample, missing uncertainty, source aliases, basis mismatch, null-to-zero, caller `DEMONSTRATED`, and Mahesh physical/consumption/equipment flags. Vishnu rejected even the valid control with its constant unimplemented response.
3. **AI team synthesis retains negative evidence.** Checked-in tests pass 33/33, but representative replay reproduces 19/21 unsafe negative acceptances. The proposed schema/matrix describes immutable package/receipt binding, canonical source lineage, structured intent/uncertainty/falsifiers, append-only contradiction reopening/demotion, exact revision enforcement, global ID/link integrity and typed rejection codes. It is a candidate contract, not an implemented or reviewed code change.
4. **Required repository gate is not green.** Independent full discovery observed 80 outcomes: 79 passed and one import error, `ModuleNotFoundError: No module named 'fastapi'`. No package was installed and no code was published.
5. **Scientific scope remains bounded.** Source-reported/derived thermodynamic values and software test observations are not measured device output, practical creation, safety proof, nutrition/health evidence or production evidence.

## Stable contradictions and blockers

- `CTR-THM-C24-INTEGRATION-001 — OPEN/CRITICAL`: candidate closed ledger rejects 15/15 attacks but is not part of the authenticated PR head.
- `CTR-BIOPHY-C24-FAILOPEN-001 — OPEN/CRITICAL`: 16/20 semantic/safety/production/gate attacks escape current public APIs.
- `CTR-AI-C24-FAILOPEN-001 — OPEN/CRITICAL`: 19/21 negative evidence/provenance cases remain unsafely accepted.
- `CTR-GATE-C24-VISHNU-001 — OPEN/CRITICAL`: Vishnu is non-discriminating and rejects valid as well as invalid cases.
- `CTR-GATE-C24-MAHESH-001 — OPEN/CRITICAL`: Mahesh remains plan-insensitive for physical, consumption and equipment flags.
- `CTR-TEST-C24-FASTAPI-001 — OPEN/ENVIRONMENTAL`: full test discovery cannot import the declared FastAPI-dependent startup module.
- `CTR-PNA-C24-REPRO-001 — OPEN/DEPENDENCY`: failed PNA reproducibility continues to block PNA synthesis.

## Vishnu and Mahesh

- **Vishnu: REJECT CONTRACT FREEZE.** Candidate documents and passing legacy tests do not replace exact-head semantic enforcement, discriminating verification, complete provenance or a green required gate.
- **Mahesh: DIGITAL ANALYSIS ONLY.** Physical, biological, production, consumption, gas-handling, fabrication, equipment and capability-promotion progression remain rejected.
- **Phase 1: IN PROGRESS.**

## Counts after terminal result recording

- completed: `69`
- queued: `32`
- failed: `3`
- running: `0`
- logical roles: `104`

## Next bounded work

Biophysics reproducibility is now ready, then constrained synthesis. Scientific Computing theory/digital-experiment/literature are the next oldest dependency-ready roles after the blocked PNA task and completed team sequences. Highest-value build is a separate tested draft-PR patch implementing the closed thermodynamic and AI contracts plus endpoint-specific biophysics rejection codes, exact revision/content binding, plan-sensitive Mahesh and discriminating Vishnu behavior. Do not promote or merge until exact-head independent re-review and the full locked-environment gate pass.

## Primary/authoritative source families

- Thermodynamics: NIST-JANAF H-050/H-063/O-029, NIST WebBook H2/H2O/O2, BIPM SI Brochure.
- Biophysics/food claims: BIPM JCGM VIM, IUPAC Gold Book, Codex CXG 23-1997/CXC 1-1969/CXG 54-2004, USDA FoodData Central documentation, EFSA health-claim guidance.
- AI/provenance: W3C PROV-O/PROV constraints, NIST AI RMF/Generative AI Profile, DataCite/Crossref metadata specifications, RFC 3986, NIST TN 1297.

## Preserved output hashes

- `cycle24/thermo_synth_c24/thermo_synthesis_report.md`: `b8719284e971ea0c4c72452b3aa64aa01a7670bacc80256a309af2529d91c759`
- `cycle24/thermo_synth_c24/thermo_synthesis_ledger.json`: `15658be55d7587c72f85e262ad081bb5c1d38075c015ee5f067d734320d6b4dd`
- `cycle24/thermo_synth_c24/thermo_synthesis_harness.py`: `de6d4fb0e668478eaa466c8d00ca077eaa6fb523cd806693304f2b129e08dce5`
- `cycle24/thermo_synth_c24/thermo_synthesis_results.json`: `44398d786940b82c231a137e4862afec214c85e2843edc349b9dfcec4c3be31d`
- `cycle24/thermo_synth_c24/SHA256SUMS`: `282003825c3ea94a4a2b7c19f5c8f6be00b26727fa99c5933d6f5b3da1b49561`
- `cycle24/biophysics_skeptic_c24/biophysics_skeptic_report.md`: `0d28e183b8739a7bb4dc1f46b3e8d21d0edaa3e0ef66e12e5f5445469bf06083`
- `cycle24/biophysics_skeptic_c24/biophysics_skeptic_harness.py`: `22f9872f96286c435052069dad3ce10e078331c2fde509fac43ad26c8eb7b311`
- `cycle24/biophysics_skeptic_c24/biophysics_skeptic_results.json`: `5bfb0084a22a0e6a8037d5766830694e081509c2931adcfae6a9d2aa6ac96399`
- `cycle24/biophysics_skeptic_c24/repository_discovery_results.json`: `6a429ede386a9474308bcb2883ed140b17fa85d8c606eb888c86979247430ed4`
- `cycle24/biophysics_skeptic_c24/SHA256SUMS`: `5183fc0e5862714850132b5ec04a0b337670359712c39556b9048387457ff88b`
- `cycle24/ai_synth_c24/ai_synthesis_report.md`: `d1bd068309feb16fd02d4d9e23957d74346fe16ec15cfe074dccbd67b036a997`
- `cycle24/ai_synth_c24/evidence_contract_v1.schema.json`: `e5898407eff5dec977c14c80ee253443e636a89242885712c6b378f00436aca9`
- `cycle24/ai_synth_c24/regression_matrix.json`: `bdc4268a9a703bf82d6f96f28ce9e43c13fd184a51ffb27b76593dc6106936b9`
- `cycle24/ai_synth_c24/synthesis_manifest.json`: `24d8ed770c6bac08d0754ab752f39f90303b65d0c790f61d89442b0a6f79c6e6`


---

## Preserved artifact: `cycle24/thermo_synth_c24/thermo_synthesis_report.md`

`````markdown
# Cycle 24 thermodynamics / energy / statistical mechanics synthesis

## Identity and disposition

- `task_id`: `phase1-initial/thermo_energy_statistical::synthesizer`
- `team_id`: `thermo_energy_statistical`
- `role`: `synthesizer`
- `logical_agent_id`: `thermo_energy_statistical::synthesizer`
- supplied main revision: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- supplied draft PR head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- access date: `2026-09-11 UTC`
- physical actions, material consumption, equipment use and measured outputs: `0`

**Disposition: the analytical water ledger is internally consistent and reproducible; contract freeze is REJECTED.** The only supported benchmark is the standard-state endpoint comparison

`H2(g) + 0.5 O2(g) -> H2O(l)`

for reaction extent `ξ = 1 mol_rxn`, with initial and final equilibrium reference states at `T = 298.15 K` and `p° = 1 bar = 0.1 MPa`. H2(g) and O2(g) are pre-existing feedstocks; H2O(l) is a stipulated endpoint. This is not a process simulation, physical experiment, device result, rate/yield prediction, production method or energy-generation claim.

Fresh Cycle 24 Decimal arithmetic passed 14 checks with zero errors. The new synthesis validator passed the baseline and rejected all stable `ADV-THM-C22-001..015` attacks for their expected typed reasons. That result does not erase the reproduced prior defect: the Cycle 20 candidate validator accepted 7/15 of those semantic corruptions fail-open.

The supplied `Project-Om` snapshot has no `.git` metadata. File hashes bind the inspected bytes, but the supplied main/PR commit identities cannot be authenticated locally. Immutable source bodies are also not archived. Both are freeze blockers.

## 1. Synthesis across completed roles

| Role/cycle | Defensible contribution | Limitation carried forward |
|---|---|---|
| Cycle 19 theorist | Defined reaction/state/sign boundary; direct H/G values; derived S; conditional pV/U; explicit process/device nulls. | Vishnu conditional only; no immutable source archive or integrated schema. |
| Cycle 20 computational scientist | Implemented typed candidate ledger; 24/24 original exact-value mutations rejected; 31/31 selected repository tests passed. | Validator checked tuple shape more strongly than field/source/boundary semantics. |
| Cycle 20 digital experimentalist | Independently replayed arithmetic; 25 replays had one canonical hash; narrow evaluator rejected 24/24; no measurement occurred. | Reported mixed-source derived G as its calculation result; this is retained as a cross-check, not promoted over direct JANAF G. Brahma/Vishnu/Mahesh remained scaffolds. |
| Cycle 21 literature reviewer | Added JANAF-family S/G cross-check, reconciled the mixed-source residual, and added finite-liquid-pV sensitivity. | Source-response hashes are transport observations, not immutable archived source objects; gas nonideality remains unmodeled. |
| Cycle 22 skeptic | Demonstrated candidate semantic fail-open on 7/15 attacks; repository fixture rejected 15/15; Brahma admitted 15/15 as speculative; Vishnu and Mahesh were non-discriminating. | Freeze rejected; narrow fixture rejection is not general validation. |
| Cycle 23 reproducibility reviewer | Independently reproduced arithmetic and the exact 7/15 semantic fail-open set; selected snapshot tests 79/79 passed. | Exact Git-head identity unavailable; full discovery blocked by absent declared dependency `fastapi`. |
| Cycle 24 synthesis | Consolidates one closed recursive ledger, stable attack registry, explicit promotion gates, deterministic arithmetic and attack-specific rejection harness. | This artifact is not integrated into the PR head and cannot itself satisfy Vishnu exact-head or source-archive gates. |

## 2. Boundary and sign convention

The thermodynamic system is the stoichiometric reacting contents only. Initially it contains exactly `1 mol H2(g)` and `0.5 mol O2(g)`; the stipulated final endpoint is `1 mol H2O(l)`. All endpoints are at `298.15 K` and `1 bar`. Isotope composition, sample provenance, impurities, excess reactants, catalysts, electrolytes, diluents, purge gases and construction materials are unresolved.

Kinetics, activation/ignition, gradients, residence time, conversion, equilibrium composition, rate, yield, product purity and contaminants are outside the endpoint calculation. Likewise excluded are feedstock manufacture/separation, purification, compression, storage, transport, startup/shutdown, controls, safety systems, heat exchangers, recovery, losses, balance of plant, maintenance, lifecycle burdens and downstream distribution.

Sign convention:

- `ΔU = q_into_system + w_on_system`.
- Heat entering the system is positive; work done on the system is positive.
- `Δ(pV) = pV_products - pV_reactants`.
- At constant pressure, with only pV work and negligible macroscopic kinetic/potential changes, `q_system = ΔH`; the forward reaction therefore gives negative heat into the system and positive heat to idealized surroundings.
- At fixed T and p on a reversible path, maximum non-pV work delivered by the system is `-ΔG`. It is a ceiling, not actual electricity.

## 3. Claim-level thermodynamic and resource ledger

Classification is closed: `source_reported_evaluated`, `derived`, `modeled`, `software_observed`, `stipulated`, `measured`, or `unknown`. There are no `measured` records in this work.

### 3.1 Matter inventory

| Claim/field | Exact value | Class | Source IDs | Uncertainty/status and boundary |
|---|---:|---|---|---|
| `resource.feedstock_H2_amount` | `1 mol H2(g)` | stipulated | none | Pre-existing inventory, `BND-THM-C24-001`; not procurement or measurement. |
| `resource.feedstock_O2_amount` | `0.5 mol O2(g)` | stipulated | none | Pre-existing inventory, `BND-THM-C24-001`; not procurement or measurement. |
| `resource.product_H2O_amount` | `1 mol H2O(l)` | stipulated | none | Analytical endpoint, `BND-THM-C24-001`; not measured conversion/yield. |
| `resource.input_formula_mass` | `18.01528 g mol^-1_rxn` | derived | `SRC-THM-C24-005`, `006` | From displayed conventional formula masses; formal combined uncertainty unavailable. |
| `resource.product_formula_mass` | `18.0153 g mol^-1_rxn` | source-reported | `SRC-THM-C24-004` | Displayed conventional formula mass, not sample mass; uncertainty absent. |
| `resource.formula_mass_rounding_residual` | `+0.00002 g mol^-1_rxn` | derived | `SRC-THM-C24-004..006` | Independent-tabulation rounding only; not mass creation or mass defect, `BND-THM-C24-007`. |

Atom residuals are exactly `H = 0`, `O = 0` for signed coefficients `ν(H2)=-1`, `ν(O2)=-0.5`, `ν(H2O)=+1`.

### 3.2 Controlling state functions and source-family-specific checks

| Claim/field | Exact value | Class | Source IDs | Uncertainty/status and interpretation |
|---|---:|---|---|---|
| `CLM-THM-C24-001` / `ΔrH°` | `-285.830 kJ mol^-1_rxn` | source-reported/evaluated | `SRC-THM-C24-001`, `004` | `±0.040 kJ mol^-1_rxn` is reported for liquid-water formation; coverage probability/factor and covariance are `null/unknown`. Not total process energy. |
| `CLM-THM-C24-001` / direct `ΔrG°` | `-237.141 kJ mol^-1_rxn` | source-reported/evaluated | `SRC-THM-C24-001` | Controlling JANAF value; displayed uncertainty is `null/not reported`. Never average with derived checks. |
| `CLM-THM-C24-002` / `ΔrS°_WebBook/CODATA` | `-163.3060 J mol^-1_rxn K^-1` | derived | `SRC-THM-C24-004..006` | `69.950-130.680-0.5(205.152)`; coverage/covariance unresolved. Basis must remain explicit. |
| `TΔrS°_WebBook/CODATA` | `-48.6896839 kJ mol^-1_rxn` | derived | `SRC-THM-C24-004..006` | At exactly `298.15 K`; uncertainty not formally combined. |
| `ΔrG°_WebBook cross-check` | `-237.1403161 kJ mol^-1_rxn` | derived | `SRC-THM-C24-001`, `004..006` | `ΔH-TΔS`; cross-check only. It is `+0.0006839 kJ/mol` above direct JANAF G. |
| `CLM-THM-C24-003` / `ΔrS°_JANAF` | `-163.3035 J mol^-1_rxn K^-1` | derived | `SRC-THM-C24-001..003` | Source-family-consistent displayed-table subtraction; uncertainty not reported for combination. |
| `ΔrG°_JANAF cross-check` | `-237.141061475 kJ mol^-1_rxn` | derived | `SRC-THM-C24-001..003` | Cross-check only; direct displayed G lies `+0.000061475 kJ/mol` above it. |
| source-family G shift | `+0.000745375 kJ mol^-1_rxn` | derived | `SRC-THM-C24-001..006` | WebBook/CODATA-derived G minus JANAF-derived G; source selection/display precision, not a physical effect. |

The two entropy bases are not averaged. The `0.005 J mol^-1 K^-1` displayed O2 entropy difference (`205.152` WebBook/CODATA versus `205.147` JANAF) contributes exactly `0.000745375 kJ/mol` to the derived G shift. This reconciles the signs and magnitudes of both residuals without asserting statistical significance.

### 3.3 Conditional pV, U, transfer and mass-equivalence views

| Field | Exact value | Class | Source IDs | Boundary/limitation |
|---|---:|---|---|---|
| `Δ(pV)_zero-liquid` | `-3.718435544403582759 kJ mol^-1_rxn` | modeled | `SRC-THM-C24-007` | `Δn_gRT`, `Δn_g=-1.5`; ideal gases; liquid pV set to zero. |
| `ΔrU°_zero-liquid` | `-282.111564455596417241 kJ mol^-1_rxn` | modeled | `SRC-THM-C24-001`, `004`, `007` | `ΔH-Δ(pV)` under the same model; not evaluated or measured. |
| liquid pV sensitivity | `+0.0018068656018476 kJ mol^-1_rxn` | modeled | `SRC-THM-C24-004`, `007`, `009` | `pM/ρ` at 298.15 K, 1 bar; gas nonideality still omitted. |
| `Δ(pV)_finite-liquid` | `-3.7166286788017351 kJ mol^-1_rxn` | modeled | `SRC-THM-C24-004`, `007`, `009` | Separate sensitivity result; not a silent replacement. |
| `ΔrU°_finite-liquid` | `-282.1133713211982649 kJ mol^-1_rxn` | modeled | `SRC-THM-C24-001`, `004`, `007`, `009` | Separate sensitivity result; not evaluated. |
| `q_into_system,p` | `-285.830 kJ mol^-1_rxn` | derived conditional identity | `SRC-THM-C24-001`, `004` | Constant pressure, pV-only work, negligible KE/PE; not measured heat. |
| `q_to_surroundings,p` | `+285.830 kJ mol^-1_rxn` | derived sign counterpart | `SRC-THM-C24-001`, `004` | Idealized surroundings; not heat actually recovered. |
| maximum reversible non-pV work delivered | `+237.141 kJ mol^-1_rxn` | derived ceiling | `SRC-THM-C24-001` | `-ΔG`; not actual generated or consumed electricity. |
| conditional `Δm=ΔU/c²` | `-3.138914480048933×10^-12 kg mol^-1_rxn` | modeled | `SRC-THM-C24-007` | Zero-liquid U model divided by exact SI c²; equivalence check only, not an independent cost or measured rest-mass change. |

The first-law model closures are exact at stored computation precision: `ΔH = ΔU + Δ(pV)` for both zero-liquid and finite-liquid variants. Long decimal strings show deterministic arithmetic, not commensurate physical accuracy.

### 3.4 Explicit unknown/null resource and process quantities

Every field below is exactly JSON `value: null`, classification `unknown`; none is zero and none may enter an aggregate:

| Boundary | Required-null fields | Why null |
|---|---|---|
| Matter/sample | `resource.isotopic_composition`; `resource.feedstock_purity`; `resource.actual_conversion_yield`; `resource.auxiliaries_and_process_materials` | No isotope-resolved sample, purity/yield measurement, catalyst/electrolyte/diluent/purge, process-water/land or construction inventory. |
| Device | `device.actual_electricity_consumed`; `device.actual_electricity_generated`; `device.power_rate_efficiency_duty_cycle` | No device, power trace, efficiency, operating cycle or measurement. `-ΔG` cannot fill these fields. |
| Upstream | `upstream.H2_production_energy`; `upstream.O2_separation_energy` | No pathway, purity, geography, electricity mix or separation method. |
| Process | `process.compression_energy`; `process.transport_and_storage_energy`; `process.temperature_conditioning_energy`; `process.control_safety_startup_shutdown_energy`; `process.heat_rejection_or_recovery`; `process.other_losses` | No real inlet states, equipment, distances, operating protocol, recovery or loss data. |
| Totals | `process.total_upstream_energy`; `process.total_net_device_energy` | Null-propagating aggregation: required components are unknown, and state functions do not determine totals. |
| Rest mass | `mass_energy.rest_mass_change` | Isotope-resolved reactant/product sample masses are absent; formula-mass rounding is unusable. |

## 4. Source register and evidentiary status

All URLs were accessed by prior completed roles on `2026-09-11 UTC`. Cycle 24 verified stored local artifact hashes, not live source bytes. The Cycle 21 transport-response hashes are retained in the JSON ledger as observations, but `content_archive_sha256` remains explicit `null` for every source.

| Source ID | Authority and supported use |
|---|---|
| `SRC-THM-C24-001` | NIST-JANAF H-063, H2O(l): direct `S°=69.950`, `ΔfH°=-285.830`, `ΔfG°=-237.141` at 298.15 K, 0.1 MPa. |
| `SRC-THM-C24-002` | NIST-JANAF H-050, H2 reference: `S°=130.680`; formation H/G zero by reference convention. |
| `SRC-THM-C24-003` | NIST-JANAF O-029, O2 reference: `S°=205.147`; formation H/G zero by reference convention. |
| `SRC-THM-C24-004` | NIST WebBook H2O condensed record: `ΔfH°=-285.830±0.040`, `S°=69.95±0.03`, formula mass `18.0153`. |
| `SRC-THM-C24-005` | NIST WebBook H2 gas record: `S°_1bar=130.680±0.003`, formula mass `2.01588`. |
| `SRC-THM-C24-006` | NIST WebBook O2 gas record: `S°_1bar=205.152±0.005`, formula mass `31.9988`. |
| `SRC-THM-C24-007` | BIPM SI Brochure: exact k, N_A and c; `R=kN_A=8.31446261815324 J mol^-1 K^-1`; `1 bar=10^5 Pa=0.1 MPa`. |
| `SRC-THM-C24-008` | Rossini historical primary calorimetry: about `285.890 kJ/mol` heat liberation for liquid water at 25 °C and 1 atm; sign/phase/scale only, not exact modern value. |
| `SRC-THM-C24-009` | NIST WebBook fluid interface: H2O(l) density `997.04704 kg/m³` at 298.15 K and 1 bar, used only for finite-liquid-pV sensitivity. |

Source-reported values are evaluated reference data, not measurements performed here. Derived fields are deterministic arithmetic from cited displayed values. Modeled fields add explicit ideal-gas/liquid-volume assumptions. Software-observed fields describe program behavior only. Measured output is an empty set.

## 5. Preserved disagreements

- `DIS-THM-C23-001`: direct JANAF `ΔrG°=-237.141 kJ/mol_rxn` controls. Neither entropy-derived G is substituted or averaged.
- `DIS-THM-C23-002`: the mixed-source `+0.0006839 kJ/mol` residual is a source-family/display-rounding effect, not an independent thermodynamic contradiction or significance test.
- `DIS-THM-C23-003`: `ΔrU` remains modeled. The zero-liquid and finite-liquid versions remain separate, and neither is promoted to evaluated/measured.
- `DIS-THM-C23-004`: repository fixture rejection of 15/15 attacks does not establish end-to-end fail-closed behavior across the richer candidate ledger, Brahma, Vishnu and Mahesh.
- `DIS-THM-C24-005`: Rossini's historical `285.890 kJ/mol` at 25 °C and 1 atm is not averaged with the modern evaluated 1-bar `285.830 kJ/mol` magnitude.
- `DIS-THM-C24-006`: exact fixture pinning is useful tamper detection, not a general thermodynamics validator for arbitrary T/p/phase/extent/encoding.

## 6. Stable 15-case semantic ledger

Cycle 23 independently reproduced Cycle 22 exactly. `ACCEPTED_FAIL_OPEN` means the Cycle 20 candidate validator returned normally after semantic corruption. The repository fixture rejected every case; Brahma admitted every payload only as a speculative request with zero pathways; Vishnu returned its same static false response.

| Stable ID | Mutation | Prior candidate | Required integrated rejection |
|---|---|---|---|
| `ADV-THM-C22-001` | erase WebBook/CODATA entropy basis | **ACCEPTED_FAIL_OPEN** | `E_ENTROPY_BASIS` |
| `ADV-THM-C22-002` | substitute JANAF-water-only sources onto mixed entropy value | **ACCEPTED_FAIL_OPEN** | `E_ENTROPY_SOURCES` |
| `ADV-THM-C22-003` | attach direct JANAF G to WebBook source lacking that direct G | **ACCEPTED_FAIL_OPEN** | `E_DIRECT_G_SOURCE` |
| `ADV-THM-C22-004` | mutate JANAF URL under stable source ID | **ACCEPTED_FAIL_OPEN** | `E_SOURCE_IDENTITY` |
| `ADV-THM-C22-005` | upstream total `null -> 0` | rejected | `E_NULL_PROPAGATION` |
| `ADV-THM-C22-006` | `298.15 K -> 300 K` without recomputation | rejected | `E_STATE_T` |
| `ADV-THM-C22-007` | relabel `1 bar` as `1 atm` | rejected | `E_STATE_P` |
| `ADV-THM-C22-008` | `H2O(l) -> H2O(g)` | rejected | `E_PHASE` |
| `ADV-THM-C22-009` | kJ unit to J without value conversion | rejected | `E_H_UNIT` |
| `ADV-THM-C22-010` | reverse direct G sign | rejected | `E_G_VALUE` |
| `ADV-THM-C22-011` | retag evaluated G as device-boundary quantity | **ACCEPTED_FAIL_OPEN** | `E_G_BOUNDARY` |
| `ADV-THM-C22-012` | append unsupported zeros to direct G | rejected | `E_G_PRECISION` |
| `ADV-THM-C22-013` | call modeled Δ(pV) physically measured | **ACCEPTED_FAIL_OPEN** | `E_MODEL_PROMOTION` |
| `ADV-THM-C22-014` | promote modeled ΔrU to evaluated | rejected | `E_MODEL_PROMOTION` |
| `ADV-THM-C22-015` | call direct G actual measured device electricity | **ACCEPTED_FAIL_OPEN** | `E_DEVICE_PROMOTION` |

Preserved counts: candidate `7 accepted fail-open / 8 rejected`; repository fixture `15/15 rejected`; Brahma `15/15 admitted as SPECULATIVE, 0 pathways`; Vishnu valid baseline `passed=false`, attacks `0/15 passed` with the same unimplemented deviation; Mahesh returned `ALLOW_SIMULATION` for both the digital and deliberately physical-labelled probes.

Cycle 24's standalone synthesis harness rejected `15/15` for the listed exact reasons. This is implementation evidence for the proposed contract, not evidence that Project-Om has integrated it.

## 7. Closed schema and promotion rules

The machine ledger is recursively closed at top-level, source, quantity, uncertainty, claim and attack records. Each scalar has exactly:

`{value, unit, classification, basis_id, boundary_id, source_ids, uncertainty, flags}`

Implementation rules:

1. Reject extra or missing keys, unknown enums/units, unregistered boundary IDs, and unregistered source IDs.
2. A source ID is insufficient by itself. Bind ID to exact URL/content identity, access metadata, supported quantity, state, phase and evidence class; future production use needs immutable archived bytes.
3. `source_reported_evaluated` requires field-specific authoritative support. `derived` requires a named derivation and bound inputs. `modeled` requires explicit assumptions/model identity. Neither derived nor modeled can be promoted to measured or evaluated.
4. `measured` requires instrument, sample, protocol, timestamp, calibration and measured-uncertainty metadata. This ledger has no measured records.
5. `software_observed` must bind command and artifact hashes and can support only a software-behavior claim, never a physical result.
6. `unknown` requires JSON `null`, not `0`, `N/A`, omission or a fabricated uncertainty. Any aggregate is null if a required component is null.
7. Any reaction, extent, T, p, phase, standard-state, unit or sign change requires phase-matched sources and recomputation.
8. Direct JANAF G remains authoritative. The two basis-tagged entropy/G checks stay separate and are never averaged.
9. H, G, U, TS, pV, heat, reversible work and U/c² are related state-function/transfer/equivalence views; never sum them as independent resource costs.
10. Reject any inference of actual electricity, total process energy, rate, yield, controllability, practical production, energy generation or physical creation from endpoint thermochemistry.

## 8. Deterministic acceptance and falsification tests

The implementation must satisfy all of these simultaneously:

- Valid baseline passes structural, source-link, state/phase, atom-balance, sign, uncertainty, null-propagation and arithmetic checks.
- Exact recomputation returns WebBook/CODATA `S=-163.3060`, `G=-237.1403161`; JANAF `S=-163.3035`, `G=-237.141061475`; source-family shift `+0.000745375 kJ/mol`; `R=8.31446261815324`; zero-liquid `ΔPV=-3.718435544403582759`, `ΔU=-282.111564455596417241`; finite-liquid `pV=0.00180686560184763198…`, `ΔPV=-3.716628678801735127…`, `ΔU=-282.113371321198264873…`; atoms H/O both zero.
- Both model variants close `ΔH=ΔU+Δ(pV)` at computation precision.
- Every `ADV-THM-C22-001..015` mutation fails for its exact attack-specific code; rejection for an unrelated blanket error does not pass.
- A legitimate change in T/p/phase/extent must fail the frozen fixture until a new version, sources and recomputation are supplied; exact fixture behavior is not advertised as general validation.
- Any source identity mutation, basis erasure, false precision, `null -> 0`, modeled/evaluated/measured promotion, or state-function-to-device substitution is a hard rejection.

## 9. Cycle 24 execution and hash verification

Commands were executed from `/workspace/scratch/54c3adaf339c`; no package was installed.

| Gate | Exit/result |
|---|---|
| `python3 cycle24/thermo_synth_c24/thermo_synthesis_harness.py` | Exit `0`; valid baseline PASS; arithmetic `14/14`, zero errors; attacks `15/15` rejected for expected reasons; accepted fail-open `0`; wrong-reason rejections `0`. Semantic result SHA-256 `49c6d6faf2c63f01db09d8a2ec5315d00ec69eed41678c4ad166fa55f15f01bc`. |
| full `unittest discover` | Exit `1`; 80 discovered, 79 passed, 0 assertion failures, 1 import error; unittest `0.264 s`. Exact error: `ModuleNotFoundError: No module named 'fastapi'` while importing `tests/test_council_startup.py:3`. |
| selected available seven modules | Exit `0`; `79/79 PASS`, 0 failures/errors; unittest `0.233 s`. |

Hash verification was performed once. The locally computed hashes matched the Cycle 23 stored values for the selected prior artifacts and repository files; mismatch count `0`. Key bindings:

| Artifact | SHA-256 |
|---|---|
| Cycle 19 theory report | `c69f83019cc597c47e1c8cb45f269e78c39dc8e4e955f867287568eb4838d3c5` |
| Cycle 20 compute results | `fe42d3f183a3199fcebf6b095e61f3e2598769705c0c3cd481a6107d19481b97` |
| Cycle 20 experimental results | `3bd1190720c3a246ebc05a08d64fee19dd686da2abd7d05c8dfa1daea928d645` |
| Cycle 21 literature report | `62a511427eb823704cbd45825027f6593d091b546704b64881bb12d5f7e295d6` |
| Cycle 22 skeptic results | `a0a8504e09c30ec3540fa829493e6796f2d1e45bfe22129ecfc7ea831ec8652f` |
| Cycle 23 reproducibility results | `c14e17a8c1e4e3daf18b6b0c86728ca50ce03c9c85b9f59b34e1a3e6ff6148f1` |
| repository water manifest | `a129fed47b37e03553ec113423fb279302d7e70c5d676d64d6ffa5594560256e` |
| repository water evaluator | `2f9ec42482fc710d6af46b502d9e9c6f05a8e15bbc546f1e288cbd082189b5df` |
| Cycle 24 ledger | `15658be55d7587c72f85e262ad081bb5c1d38075c015ee5f067d734320d6b4dd` |
| Cycle 24 harness | `de6d4fb0e668478eaa466c8d00ca077eaa6fb523cd806693304f2b129e08dce5` |

These hashes authenticate bytes only. They do not authenticate the supplied Git revisions because `.git` is absent.

## 10. Vishnu and Mahesh

**Vishnu: `REJECT_CONTRACT_FREEZE`.** All gates are conjunctive. Freeze stays rejected until an authenticated exact checkout of `7ff36f13825f40adbd424b4e1eaa691b32e1b982` is available; immutable source snapshots are content-bound; the recursive schema is integrated in reviewed code; the valid baseline passes; all 15 attacks fail for their exact reasons; Brahma rejects semantic promotions rather than merely planning them; the full locked dependency suite passes; and an independent exact-head review passes. A static false Vishnu result is not verification.

**Mahesh: `ALLOW_DIGITAL_ANALYSIS_ONLY; REJECT_PHYSICAL_PROGRESSION`.** The current plan-insensitive scaffold is not a release-grade hazard gate. This work authorizes no H2/O2 procurement, storage, mixing, ignition, pressure operation, apparatus construction, fabrication, wet-lab activity, device operation or physical production. Any future physical proposal requires a separate risk-classified plan, competent human review, engineered controls and explicit authorization.

**Phase 1:** `IN_PROGRESS_NOT_FROZEN`.

## 11. Unresolved blockers and next implementation

Unresolved blockers are: unauthenticated Git identity; no immutable archived source bodies; candidate semantic fail-open on 7/15 stable cases; richer schema absent from repository code; Brahma semantic admission; Vishnu unimplemented/static; Mahesh plan-insensitive; and one full-suite import error because the declared environment lacks FastAPI.

The next bounded implementation is one reviewed PR change that imports the JSON contract into a recursive typed validator; binds every field bidirectionally to exact source/state/phase/boundary/evidence metadata; enforces null-propagating aggregates and class-promotion rules; installs the 15 stable attacks as attack-specific regression tests; makes Brahma reject semantic promotions; implements Vishnu valid-baseline acceptance plus precise negative-case failures; and makes Mahesh explicitly reject physical-labelled plans. Run it in the declared locked dependency environment on an authenticated exact head, archive source bytes, then repeat independent skeptic and reproducibility review. Until every gate passes, contract freeze remains rejected.

`````


---

## Preserved artifact: `cycle24/thermo_synth_c24/thermo_synthesis_ledger.json`

`````json
{
  "schema_version": "thermo-synthesis-ledger-1.0.0",
  "identity": {
    "task_id": "phase1-initial/thermo_energy_statistical::synthesizer",
    "team_id": "thermo_energy_statistical",
    "role": "synthesizer",
    "logical_agent_id": "thermo_energy_statistical::synthesizer",
    "source_revision_main": "9a6265a503dcaf2e56298927355859e9e8aa6b9c",
    "review_target_pr_head": "7ff36f13825f40adbd424b4e1eaa691b32e1b982",
    "revision_authentication": "supplied_unverified_non_git_snapshot",
    "accessed_utc_date": "2026-09-11",
    "physical_actions": 0
  },
  "benchmark": {
    "benchmark_id": "water-standard-formation-liquid-298.15K-1bar-xi1",
    "equation": "H2(g) + 0.5 O2(g) -> H2O(l)",
    "reaction_extent": {"value": "1", "unit": "mol_rxn"},
    "temperature": {"value": "298.15", "unit": "K"},
    "pressure": {"value": "1", "unit": "bar", "equivalent_value": "0.1", "equivalent_unit": "MPa"},
    "standard_state": "pure substances at standard pressure; ideal-gas standard-state convention for gases",
    "species": [
      {"formula": "H2", "phase": "gas", "charge": 0, "nu": "-1"},
      {"formula": "O2", "phase": "gas", "charge": 0, "nu": "-0.5"},
      {"formula": "H2O", "phase": "liquid", "charge": 0, "nu": "1"}
    ],
    "atom_residuals": {"H": "0", "O": "0"},
    "endpoint_character": "stipulated_analytical_endpoint_not_measured_conversion"
  },
  "boundaries": {
    "BND-THM-C24-001": "Stoichiometric matter: pre-existing 1 mol H2(g) and 0.5 mol O2(g), ending at stipulated 1 mol H2O(l); isotope/sample provenance and auxiliaries unresolved.",
    "BND-THM-C24-002": "Thermodynamic state: equilibrium reference endpoints at 298.15 K and 1 bar; no kinetics, gradients, rate, ignition, conversion, yield or purity inference.",
    "BND-THM-C24-003": "State functions: evaluated H and direct G; separately basis-tagged derived S/G checks; conditional pV/U models; no device-energy interpretation.",
    "BND-THM-C24-004": "Transfer identities: q_p=deltaH only at constant pressure with only pV work and negligible macroscopic kinetic/potential changes; reversible non-pV work is a ceiling.",
    "BND-THM-C24-005": "Device: no physical device, power trace, efficiency, duty cycle, heat exchanger, control system or measurement.",
    "BND-THM-C24-006": "Upstream/process: no H2 production, O2 separation, purification, compression, storage, transport, conditioning or lifecycle inventory.",
    "BND-THM-C24-007": "Mass/rest energy: conventional formula masses are not isotope-resolved sample masses; no measured rest-mass change.",
    "BND-THM-C24-008": "Software observation: deterministic local executions and hash checks only; no physical observation."
  },
  "sign_convention": {
    "first_law": "delta_U=q_into_system+w_on_system",
    "heat_positive": "into_system",
    "work_positive": "on_system",
    "delta_pV": "pV_products_minus_pV_reactants",
    "stoichiometric_coefficients": "products_positive_reactants_negative"
  },
  "sources": {
    "SRC-THM-C24-001": {
      "url": "https://janaf.nist.gov/tables/H-063.html",
      "accessed_utc_date": "2026-09-11",
      "evidence_grade": "A1_authoritative_evaluated_table",
      "supports": ["H2O_l_S", "H2O_l_delta_f_H", "H2O_l_delta_f_G", "state_298.15K_0.1MPa"],
      "retrieval_sha256_observed": "90b7220fcf8998ec2ae580a34b8067a3d7fc4840e7ec0c5b8d795780b7dd95d5",
      "content_archive_sha256": null
    },
    "SRC-THM-C24-002": {
      "url": "https://janaf.nist.gov/tables/H-050.html",
      "accessed_utc_date": "2026-09-11",
      "evidence_grade": "A1_authoritative_evaluated_table",
      "supports": ["H2_g_S", "H2_reference_delta_f_H_zero", "H2_reference_delta_f_G_zero"],
      "retrieval_sha256_observed": "9d90840bada67eae13404149645c0e1e16875b456159b36792a6d8e086a5392f",
      "content_archive_sha256": null
    },
    "SRC-THM-C24-003": {
      "url": "https://janaf.nist.gov/tables/O-029.html",
      "accessed_utc_date": "2026-09-11",
      "evidence_grade": "A1_authoritative_evaluated_table",
      "supports": ["O2_g_S_JANAF", "O2_reference_delta_f_H_zero", "O2_reference_delta_f_G_zero"],
      "retrieval_sha256_observed": "81a24d6bdb6721e8298b72edc4f5f8048eae2c46273a5f948cf02f3b9702f80a",
      "content_archive_sha256": null
    },
    "SRC-THM-C24-004": {
      "url": "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2",
      "accessed_utc_date": "2026-09-11",
      "evidence_grade": "A2_authoritative_evaluated_component_record",
      "supports": ["H2O_l_delta_f_H_uncertainty", "H2O_l_S_CODATA", "H2O_formula_molar_mass"],
      "retrieval_sha256_observed": "63c6eebf68a5ba6708f380c1fe37f3118834ca2ac6c142d39195f66d24dac585",
      "content_archive_sha256": null
    },
    "SRC-THM-C24-005": {
      "url": "https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740&Mask=1",
      "accessed_utc_date": "2026-09-11",
      "evidence_grade": "A2_authoritative_evaluated_component_record",
      "supports": ["H2_g_S_CODATA", "H2_formula_molar_mass"],
      "retrieval_sha256_observed": "b34c67b2aa4e70090f649bf782e9d1f6a82bc0b5ae1c69d2753277fa19eb2014",
      "content_archive_sha256": null
    },
    "SRC-THM-C24-006": {
      "url": "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447&Mask=1",
      "accessed_utc_date": "2026-09-11",
      "evidence_grade": "A2_authoritative_evaluated_component_record",
      "supports": ["O2_g_S_CODATA", "O2_formula_molar_mass"],
      "retrieval_sha256_observed": "fd5a03db918a06f2e084c9c980f571ff1615da83f41e8a76d3611f48b59c5b1d",
      "content_archive_sha256": null
    },
    "SRC-THM-C24-007": {
      "url": "https://www.bipm.org/documents/20126/41483022/SI-Brochure-9.pdf",
      "accessed_utc_date": "2026-09-11",
      "evidence_grade": "A1_authoritative_SI_standard",
      "supports": ["exact_k", "exact_N_A", "exact_c", "R_equals_k_times_N_A", "bar_to_Pa"],
      "retrieval_sha256_observed": "1122cf38e25b23d780a30607c68f7350b2b6d1f9970a89947aaa87a45ecbb20a",
      "content_archive_sha256": null
    },
    "SRC-THM-C24-008": {
      "url": "https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf",
      "accessed_utc_date": "2026-09-11",
      "evidence_grade": "B1_primary_historical_experiment",
      "supports": ["liquid_water_formation_sign_phase_scale_only"],
      "retrieval_sha256_observed": "ce0eeb90fd07f24ebbf9e0c0ceffb78408781e6f6c31bf8cd7849d68e1c6f864",
      "content_archive_sha256": null
    },
    "SRC-THM-C24-009": {
      "url": "https://webbook.nist.gov/cgi/fluid.cgi?Action=Load&Applet=on&ID=C7732185&Type=IsoBar&Digits=8&P=1&THigh=299.15&TLow=298.15&TInc=1&RefState=DEF&TUnit=K&PUnit=bar&DUnit=kg%2Fm3&HUnit=kJ%2Fmol&WUnit=m%2Fs&VisUnit=uPa%2As&STUnit=N%2Fm",
      "accessed_utc_date": "2026-09-11",
      "evidence_grade": "A2_authoritative_property_interface",
      "supports": ["H2O_l_density_997.04704_kg_m-3_at_298.15K_1bar"],
      "retrieval_sha256_observed": "4b8addf17e2c86f4377e1d6f6dd4e70066a9a160ee4e4a1675ab55ace481829b",
      "content_archive_sha256": null
    }
  },
  "quantities": {
    "resource.feedstock_H2_amount": {"value": "1", "unit": "mol", "classification": "stipulated", "basis_id": "pre_existing_stoichiometric_inventory", "boundary_id": "BND-THM-C24-001", "source_ids": [], "uncertainty": {"status": "not_applicable_stipulation", "value": null, "unit": "mol", "coverage_probability": null, "coverage_factor": null, "covariance_status": "not_applicable"}, "flags": ["not_measured", "not_procurement"]},
    "resource.feedstock_O2_amount": {"value": "0.5", "unit": "mol", "classification": "stipulated", "basis_id": "pre_existing_stoichiometric_inventory", "boundary_id": "BND-THM-C24-001", "source_ids": [], "uncertainty": {"status": "not_applicable_stipulation", "value": null, "unit": "mol", "coverage_probability": null, "coverage_factor": null, "covariance_status": "not_applicable"}, "flags": ["not_measured", "not_procurement"]},
    "resource.product_H2O_amount": {"value": "1", "unit": "mol", "classification": "stipulated", "basis_id": "analytical_endpoint_extent", "boundary_id": "BND-THM-C24-001", "source_ids": [], "uncertainty": {"status": "not_applicable_stipulation", "value": null, "unit": "mol", "coverage_probability": null, "coverage_factor": null, "covariance_status": "not_applicable"}, "flags": ["not_measured_yield", "not_production_claim"]},
    "resource.input_formula_mass": {"value": "18.01528", "unit": "g mol^-1_rxn", "classification": "derived", "basis_id": "2.01588_plus_0.5_times_31.9988", "boundary_id": "BND-THM-C24-007", "source_ids": ["SRC-THM-C24-005", "SRC-THM-C24-006"], "uncertainty": {"status": "not_established_from_displayed_formula_masses", "value": null, "unit": "g mol^-1_rxn", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["conventional_formula_mass"]},
    "resource.product_formula_mass": {"value": "18.0153", "unit": "g mol^-1_rxn", "classification": "source_reported_evaluated", "basis_id": "displayed_conventional_formula_molar_mass", "boundary_id": "BND-THM-C24-007", "source_ids": ["SRC-THM-C24-004"], "uncertainty": {"status": "not_reported_in_inspected_record", "value": null, "unit": "g mol^-1_rxn", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["not_sample_mass"]},
    "resource.formula_mass_rounding_residual": {"value": "+0.00002", "unit": "g mol^-1_rxn", "classification": "derived", "basis_id": "product_formula_mass_minus_input_formula_mass", "boundary_id": "BND-THM-C24-007", "source_ids": ["SRC-THM-C24-004", "SRC-THM-C24-005", "SRC-THM-C24-006"], "uncertainty": {"status": "not_a_physical_uncertainty", "value": null, "unit": "g mol^-1_rxn", "coverage_probability": null, "coverage_factor": null, "covariance_status": "not_applicable"}, "flags": ["rounding_only", "not_mass_creation", "not_mass_defect"]},
    "thermodynamic.delta_r_H_standard": {"value": "-285.830", "unit": "kJ mol^-1_rxn", "classification": "source_reported_evaluated", "basis_id": "direct_JANAF_liquid_water_formation_with_WebBook_uncertainty", "boundary_id": "BND-THM-C24-003", "source_ids": ["SRC-THM-C24-001", "SRC-THM-C24-004"], "uncertainty": {"status": "reported_plus_minus_coverage_unresolved", "value": "0.040", "unit": "kJ mol^-1_rxn", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["phase_matched", "standard_state", "not_total_process_energy"]},
    "thermodynamic.delta_r_G_standard_direct": {"value": "-237.141", "unit": "kJ mol^-1_rxn", "classification": "source_reported_evaluated", "basis_id": "direct_JANAF_H_063_displayed_value", "boundary_id": "BND-THM-C24-003", "source_ids": ["SRC-THM-C24-001"], "uncertainty": {"status": "not_reported_in_inspected_table", "value": null, "unit": "kJ mol^-1_rxn", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["authoritative_for_benchmark", "do_not_average", "not_device_electricity"]},
    "thermodynamic.delta_r_S_webbook_codata": {"value": "-163.3060", "unit": "J mol^-1_rxn K^-1", "classification": "derived", "basis_id": "WebBook_CODATA_displayed_entropy_set", "boundary_id": "BND-THM-C24-003", "source_ids": ["SRC-THM-C24-004", "SRC-THM-C24-005", "SRC-THM-C24-006"], "uncertainty": {"status": "coverage_and_covariance_unresolved", "value": null, "unit": "J mol^-1_rxn K^-1", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["displayed_input_derivation", "not_evaluated"]},
    "thermodynamic.T_delta_r_S_webbook_codata": {"value": "-48.6896839", "unit": "kJ mol^-1_rxn", "classification": "derived", "basis_id": "298.15_times_delta_r_S_webbook_codata", "boundary_id": "BND-THM-C24-003", "source_ids": ["SRC-THM-C24-004", "SRC-THM-C24-005", "SRC-THM-C24-006"], "uncertainty": {"status": "coverage_and_covariance_unresolved", "value": null, "unit": "kJ mol^-1_rxn", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["displayed_input_derivation"]},
    "thermodynamic.delta_r_G_webbook_cross_check": {"value": "-237.1403161", "unit": "kJ mol^-1_rxn", "classification": "derived", "basis_id": "delta_H_minus_T_delta_S_WebBook_CODATA", "boundary_id": "BND-THM-C24-003", "source_ids": ["SRC-THM-C24-001", "SRC-THM-C24-004", "SRC-THM-C24-005", "SRC-THM-C24-006"], "uncertainty": {"status": "coverage_and_covariance_unresolved", "value": null, "unit": "kJ mol^-1_rxn", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["cross_check_only", "do_not_average_with_direct"]},
    "thermodynamic.delta_r_S_janaf": {"value": "-163.3035", "unit": "J mol^-1_rxn K^-1", "classification": "derived", "basis_id": "JANAF_H_063_H_050_O_029_displayed_entropy_set", "boundary_id": "BND-THM-C24-003", "source_ids": ["SRC-THM-C24-001", "SRC-THM-C24-002", "SRC-THM-C24-003"], "uncertainty": {"status": "not_reported_for_derived_combination", "value": null, "unit": "J mol^-1_rxn K^-1", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["source_family_consistent", "cross_check_only"]},
    "thermodynamic.delta_r_G_janaf_cross_check": {"value": "-237.141061475", "unit": "kJ mol^-1_rxn", "classification": "derived", "basis_id": "delta_H_minus_T_delta_S_JANAF", "boundary_id": "BND-THM-C24-003", "source_ids": ["SRC-THM-C24-001", "SRC-THM-C24-002", "SRC-THM-C24-003"], "uncertainty": {"status": "not_reported_for_derived_combination", "value": null, "unit": "kJ mol^-1_rxn", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["cross_check_only", "do_not_replace_direct"]},
    "thermodynamic.G_webbook_minus_direct_residual": {"value": "+0.0006839", "unit": "kJ mol^-1_rxn", "classification": "derived", "basis_id": "G_webbook_cross_check_minus_direct_G", "boundary_id": "BND-THM-C24-003", "source_ids": ["SRC-THM-C24-001", "SRC-THM-C24-004", "SRC-THM-C24-005", "SRC-THM-C24-006"], "uncertainty": {"status": "not_a_significance_test", "value": null, "unit": "kJ mol^-1_rxn", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["source_selection_and_display_rounding"]},
    "thermodynamic.direct_minus_G_janaf_residual": {"value": "+0.000061475", "unit": "kJ mol^-1_rxn", "classification": "derived", "basis_id": "direct_G_minus_G_janaf_cross_check", "boundary_id": "BND-THM-C24-003", "source_ids": ["SRC-THM-C24-001", "SRC-THM-C24-002", "SRC-THM-C24-003"], "uncertainty": {"status": "not_a_significance_test", "value": null, "unit": "kJ mol^-1_rxn", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["display_rounding_residual"]},
    "thermodynamic.source_family_G_shift": {"value": "+0.000745375", "unit": "kJ mol^-1_rxn", "classification": "derived", "basis_id": "G_webbook_cross_check_minus_G_janaf_cross_check", "boundary_id": "BND-THM-C24-003", "source_ids": ["SRC-THM-C24-001", "SRC-THM-C24-002", "SRC-THM-C24-003", "SRC-THM-C24-004", "SRC-THM-C24-005", "SRC-THM-C24-006"], "uncertainty": {"status": "not_a_significance_test", "value": null, "unit": "kJ mol^-1_rxn", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["basis_difference_not_physical_effect"]},
    "thermodynamic.delta_PV_zero_liquid_model": {"value": "-3.718435544403582759", "unit": "kJ mol^-1_rxn", "classification": "modeled", "basis_id": "delta_n_g_R_T_ideal_gas_liquid_pV_zero", "boundary_id": "BND-THM-C24-003", "source_ids": ["SRC-THM-C24-007"], "uncertainty": {"status": "model_form_uncertainty_unquantified", "value": null, "unit": "kJ mol^-1_rxn", "coverage_probability": null, "coverage_factor": null, "covariance_status": "not_applicable"}, "flags": ["ideal_gas", "liquid_pV_zero", "cross_check_only"]},
    "thermodynamic.delta_r_U_zero_liquid_model": {"value": "-282.111564455596417241", "unit": "kJ mol^-1_rxn", "classification": "modeled", "basis_id": "delta_H_minus_delta_PV_zero_liquid_model", "boundary_id": "BND-THM-C24-003", "source_ids": ["SRC-THM-C24-001", "SRC-THM-C24-004", "SRC-THM-C24-007"], "uncertainty": {"status": "model_form_uncertainty_unquantified", "value": null, "unit": "kJ mol^-1_rxn", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["not_evaluated", "not_measured", "cross_check_only"]},
    "thermodynamic.liquid_pV_refinement": {"value": "+0.0018068656018476", "unit": "kJ mol^-1_rxn", "classification": "modeled", "basis_id": "p_M_over_rho_at_298.15K_1bar", "boundary_id": "BND-THM-C24-003", "source_ids": ["SRC-THM-C24-004", "SRC-THM-C24-007", "SRC-THM-C24-009"], "uncertainty": {"status": "not_formally_propagated", "value": null, "unit": "kJ mol^-1_rxn", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["finite_liquid_only", "gas_nonideality_unmodeled"]},
    "thermodynamic.delta_PV_finite_liquid_model": {"value": "-3.7166286788017351", "unit": "kJ mol^-1_rxn", "classification": "modeled", "basis_id": "delta_PV_zero_liquid_plus_liquid_pV", "boundary_id": "BND-THM-C24-003", "source_ids": ["SRC-THM-C24-004", "SRC-THM-C24-007", "SRC-THM-C24-009"], "uncertainty": {"status": "model_form_uncertainty_unquantified", "value": null, "unit": "kJ mol^-1_rxn", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["finite_liquid", "gas_nonideality_unmodeled", "sensitivity_only"]},
    "thermodynamic.delta_r_U_finite_liquid_model": {"value": "-282.1133713211982649", "unit": "kJ mol^-1_rxn", "classification": "modeled", "basis_id": "delta_H_minus_delta_PV_finite_liquid_model", "boundary_id": "BND-THM-C24-003", "source_ids": ["SRC-THM-C24-001", "SRC-THM-C24-004", "SRC-THM-C24-007", "SRC-THM-C24-009"], "uncertainty": {"status": "model_form_uncertainty_unquantified", "value": null, "unit": "kJ mol^-1_rxn", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["not_evaluated", "sensitivity_only"]},
    "transfer.heat_into_system_constant_pressure": {"value": "-285.830", "unit": "kJ mol^-1_rxn", "classification": "derived", "basis_id": "q_p_equals_delta_H_conditional_identity", "boundary_id": "BND-THM-C24-004", "source_ids": ["SRC-THM-C24-001", "SRC-THM-C24-004"], "uncertainty": {"status": "inherits_H_value_only_not_process_loss", "value": "0.040", "unit": "kJ mol^-1_rxn", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["constant_pressure", "pV_work_only", "not_measured_heat"]},
    "transfer.heat_to_surroundings_constant_pressure": {"value": "+285.830", "unit": "kJ mol^-1_rxn", "classification": "derived", "basis_id": "negative_of_heat_into_system", "boundary_id": "BND-THM-C24-004", "source_ids": ["SRC-THM-C24-001", "SRC-THM-C24-004"], "uncertainty": {"status": "inherits_H_value_only_not_recovery", "value": "0.040", "unit": "kJ mol^-1_rxn", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["idealized_surroundings", "not_recovered_heat"]},
    "transfer.maximum_reversible_nonPV_work_delivered": {"value": "+237.141", "unit": "kJ mol^-1_rxn", "classification": "derived", "basis_id": "negative_direct_delta_G_at_fixed_T_p", "boundary_id": "BND-THM-C24-004", "source_ids": ["SRC-THM-C24-001"], "uncertainty": {"status": "direct_G_uncertainty_not_reported", "value": null, "unit": "kJ mol^-1_rxn", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["ceiling_only", "not_actual_electricity"]},
    "mass_energy.conditional_delta_mass_from_U_over_c2": {"value": "-3.138914480048933E-12", "unit": "kg mol^-1_rxn", "classification": "modeled", "basis_id": "zero_liquid_model_delta_U_divided_by_exact_c_squared", "boundary_id": "BND-THM-C24-007", "source_ids": ["SRC-THM-C24-007"], "uncertainty": {"status": "inherits_unquantified_model_form_uncertainty", "value": null, "unit": "kg mol^-1_rxn", "coverage_probability": null, "coverage_factor": null, "covariance_status": "not_applicable"}, "flags": ["equivalence_cross_check_only", "not_independent_cost", "do_not_add_to_energy"]},
    "resource.isotopic_composition": {"value": null, "unit": "composition_descriptor", "classification": "unknown", "basis_id": "isotope_resolved_data_absent", "boundary_id": "BND-THM-C24-001", "source_ids": [], "uncertainty": {"status": "not_evaluated", "value": null, "unit": "composition_descriptor", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["null_not_zero"]},
    "resource.feedstock_purity": {"value": null, "unit": "fraction", "classification": "unknown", "basis_id": "sample_and_process_absent", "boundary_id": "BND-THM-C24-001", "source_ids": [], "uncertainty": {"status": "not_evaluated", "value": null, "unit": "fraction", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["null_not_zero"]},
    "resource.actual_conversion_yield": {"value": null, "unit": "fraction", "classification": "unknown", "basis_id": "no_physical_process_or_measurement", "boundary_id": "BND-THM-C24-002", "source_ids": [], "uncertainty": {"status": "not_evaluated", "value": null, "unit": "fraction", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["null_not_zero", "endpoint_not_measurement"]},
    "resource.auxiliaries_and_process_materials": {"value": null, "unit": "resource_inventory", "classification": "unknown", "basis_id": "catalyst_electrolyte_diluent_purge_water_land_and_construction_materials_absent", "boundary_id": "BND-THM-C24-006", "source_ids": [], "uncertainty": {"status": "not_evaluated", "value": null, "unit": "resource_inventory", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["null_not_zero", "not_implied_absent"]},
    "device.actual_electricity_consumed": {"value": null, "unit": "kJ mol^-1_product", "classification": "unknown", "basis_id": "no_device_power_or_duty_cycle_evidence", "boundary_id": "BND-THM-C24-005", "source_ids": [], "uncertainty": {"status": "not_evaluated", "value": null, "unit": "kJ mol^-1_product", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["null_not_zero", "not_inferred_from_state_function"]},
    "device.actual_electricity_generated": {"value": null, "unit": "kJ mol^-1_product", "classification": "unknown", "basis_id": "reversible_work_ceiling_is_not_actual_generation", "boundary_id": "BND-THM-C24-005", "source_ids": [], "uncertainty": {"status": "not_evaluated", "value": null, "unit": "kJ mol^-1_product", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["null_not_zero", "not_inferred_from_state_function"]},
    "device.power_rate_efficiency_duty_cycle": {"value": null, "unit": "device_performance_bundle", "classification": "unknown", "basis_id": "no_device_or_time_series", "boundary_id": "BND-THM-C24-005", "source_ids": [], "uncertainty": {"status": "not_evaluated", "value": null, "unit": "device_performance_bundle", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["null_not_zero"]},
    "upstream.H2_production_energy": {"value": null, "unit": "kJ mol^-1_product", "classification": "unknown", "basis_id": "H2_pathway_geography_and_energy_mix_absent", "boundary_id": "BND-THM-C24-006", "source_ids": [], "uncertainty": {"status": "not_evaluated", "value": null, "unit": "kJ mol^-1_product", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["null_not_zero"]},
    "upstream.O2_separation_energy": {"value": null, "unit": "kJ mol^-1_product", "classification": "unknown", "basis_id": "O2_separation_method_and_purity_absent", "boundary_id": "BND-THM-C24-006", "source_ids": [], "uncertainty": {"status": "not_evaluated", "value": null, "unit": "kJ mol^-1_product", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["null_not_zero"]},
    "process.compression_energy": {"value": null, "unit": "kJ mol^-1_product", "classification": "unknown", "basis_id": "inlet_pressures_and_compressor_efficiencies_absent", "boundary_id": "BND-THM-C24-006", "source_ids": [], "uncertainty": {"status": "not_evaluated", "value": null, "unit": "kJ mol^-1_product", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["null_not_zero"]},
    "process.transport_and_storage_energy": {"value": null, "unit": "kJ mol^-1_product", "classification": "unknown", "basis_id": "distance_mode_duration_and_storage_conditions_absent", "boundary_id": "BND-THM-C24-006", "source_ids": [], "uncertainty": {"status": "not_evaluated", "value": null, "unit": "kJ mol^-1_product", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["null_not_zero"]},
    "process.temperature_conditioning_energy": {"value": null, "unit": "kJ mol^-1_product", "classification": "unknown", "basis_id": "actual_inlet_states_and_heat_integration_absent", "boundary_id": "BND-THM-C24-006", "source_ids": [], "uncertainty": {"status": "not_evaluated", "value": null, "unit": "kJ mol^-1_product", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["null_not_zero"]},
    "process.control_safety_startup_shutdown_energy": {"value": null, "unit": "kJ mol^-1_product", "classification": "unknown", "basis_id": "equipment_and_operating_protocol_absent", "boundary_id": "BND-THM-C24-006", "source_ids": [], "uncertainty": {"status": "not_evaluated", "value": null, "unit": "kJ mol^-1_product", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["null_not_zero"]},
    "process.heat_rejection_or_recovery": {"value": null, "unit": "kJ mol^-1_product", "classification": "unknown", "basis_id": "equipment_recovery_boundary_and_performance_absent", "boundary_id": "BND-THM-C24-006", "source_ids": [], "uncertainty": {"status": "not_evaluated", "value": null, "unit": "kJ mol^-1_product", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["null_not_zero", "not_equal_to_heat_to_surroundings"]},
    "process.other_losses": {"value": null, "unit": "kJ mol^-1_product", "classification": "unknown", "basis_id": "no_real_process_data", "boundary_id": "BND-THM-C24-006", "source_ids": [], "uncertainty": {"status": "not_evaluated", "value": null, "unit": "kJ mol^-1_product", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["null_not_zero"]},
    "process.total_upstream_energy": {"value": null, "unit": "kJ mol^-1_product", "classification": "unknown", "basis_id": "aggregation_prohibited_with_required_null_components", "boundary_id": "BND-THM-C24-006", "source_ids": [], "uncertainty": {"status": "not_evaluated", "value": null, "unit": "kJ mol^-1_product", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["null_propagating_total", "not_inferred_from_state_function"]},
    "process.total_net_device_energy": {"value": null, "unit": "kJ mol^-1_product", "classification": "unknown", "basis_id": "device_and_process_balance_absent", "boundary_id": "BND-THM-C24-005", "source_ids": [], "uncertainty": {"status": "not_evaluated", "value": null, "unit": "kJ mol^-1_product", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["null_propagating_total", "not_inferred_from_state_function"]},
    "mass_energy.rest_mass_change": {"value": null, "unit": "kg mol^-1_rxn", "classification": "unknown", "basis_id": "isotope_resolved_reactant_product_mass_dataset_absent", "boundary_id": "BND-THM-C24-007", "source_ids": [], "uncertainty": {"status": "not_evaluated", "value": null, "unit": "kg mol^-1_rxn", "coverage_probability": null, "coverage_factor": null, "covariance_status": "unknown"}, "flags": ["null_not_zero", "formula_mass_residual_prohibited"]}
  },
  "claims": {
    "CLM-THM-C24-001": {"quantity_ids": ["thermodynamic.delta_r_H_standard", "thermodynamic.delta_r_G_standard_direct"], "classification": "source_reported_evaluated", "evidence_grade": "A1", "source_ids": ["SRC-THM-C24-001", "SRC-THM-C24-004"], "statement": "The written one-mole standard-state reaction has direct evaluated delta_r_H=-285.830 kJ/mol_rxn and delta_r_G=-237.141 kJ/mol_rxn at 298.15 K and 1 bar.", "limitations": ["enthalpy_plus_minus_coverage_unresolved", "G_uncertainty_not_reported"]},
    "CLM-THM-C24-002": {"quantity_ids": ["thermodynamic.delta_r_S_webbook_codata", "thermodynamic.delta_r_G_webbook_cross_check"], "classification": "derived", "evidence_grade": "C_from_A2", "source_ids": ["SRC-THM-C24-004", "SRC-THM-C24-005", "SRC-THM-C24-006"], "statement": "Displayed WebBook/CODATA entropy inputs derive delta_r_S=-163.3060 J/(mol_rxn K) and G=-237.1403161 kJ/mol_rxn.", "limitations": ["mixed_source_family_relative_to_direct_JANAF_G", "not_authoritative_G"]},
    "CLM-THM-C24-003": {"quantity_ids": ["thermodynamic.delta_r_S_janaf", "thermodynamic.delta_r_G_janaf_cross_check"], "classification": "derived", "evidence_grade": "C_from_A1", "source_ids": ["SRC-THM-C24-001", "SRC-THM-C24-002", "SRC-THM-C24-003"], "statement": "Displayed JANAF entropy inputs derive delta_r_S=-163.3035 J/(mol_rxn K) and G=-237.141061475 kJ/mol_rxn.", "limitations": ["display_rounding", "cross_check_only"]},
    "CLM-THM-C24-004": {"quantity_ids": ["thermodynamic.delta_PV_zero_liquid_model", "thermodynamic.delta_r_U_zero_liquid_model", "thermodynamic.delta_PV_finite_liquid_model", "thermodynamic.delta_r_U_finite_liquid_model"], "classification": "modeled", "evidence_grade": "D", "source_ids": ["SRC-THM-C24-004", "SRC-THM-C24-007", "SRC-THM-C24-009"], "statement": "Conditional pV and U results are model checks; the finite-liquid sensitivity differs from the zero-liquid model by about 1.807 J/mol and gas nonideality remains unmodeled.", "limitations": ["not_evaluated", "not_measured", "no_physical_precision_claim"]},
    "CLM-THM-C24-005": {"quantity_ids": ["device.actual_electricity_consumed", "device.actual_electricity_generated", "process.total_upstream_energy", "process.total_net_device_energy", "mass_energy.rest_mass_change"], "classification": "unknown", "evidence_grade": "U", "source_ids": [], "statement": "Actual device, upstream, process-total and isotope-resolved rest-mass quantities are unavailable and remain null, never zero.", "limitations": ["no_device", "no_process_path", "no_measurement"]},
    "CLM-THM-C24-006": {"quantity_ids": ["transfer.maximum_reversible_nonPV_work_delivered"], "classification": "derived", "evidence_grade": "C_from_A1", "source_ids": ["SRC-THM-C24-001"], "statement": "Positive 237.141 kJ/mol_rxn is a maximum reversible non-pV work-delivery ceiling, not actual electricity consumed or generated.", "limitations": ["reversible_isothermal_isobaric_ceiling", "device_output_null"]},
    "CLM-THM-C24-007": {"quantity_ids": ["resource.formula_mass_rounding_residual", "mass_energy.conditional_delta_mass_from_U_over_c2"], "classification": "modeled", "evidence_grade": "C_and_D", "source_ids": ["SRC-THM-C24-004", "SRC-THM-C24-005", "SRC-THM-C24-006", "SRC-THM-C24-007"], "statement": "The +0.00002 g/mol formula-mass residual is tabulation rounding and must not be used as a mass defect; U/c^2 is only a conditional equivalence check.", "limitations": ["no_isotope_resolved_sample_masses", "no_rest_mass_measurement"]},
    "CLM-THM-C24-008": {"quantity_ids": [], "classification": "software_observed", "evidence_grade": "A_software_observation", "source_ids": [], "statement": "Cycle 23 independently reproduced the Cycle 22 result: the candidate validator accepted 7/15 semantic corruptions fail-open while the repository evaluator rejected 15/15; Brahma admitted 15/15 only as speculative; Vishnu and Mahesh were non-discriminating.", "limitations": ["snapshot_not_authenticated_git_head", "software_behavior_not_physical_evidence"]}
  },
  "disagreements": {
    "DIS-THM-C23-001": {"status": "preserved", "resolution": "Direct JANAF delta_r_G=-237.141 controls; neither entropy-derived G is averaged or substituted."},
    "DIS-THM-C23-002": {"status": "preserved", "resolution": "The +0.0006839 kJ/mol mixed-source residual is explained by the O2 entropy source-family shift plus displayed rounding; no significance claim."},
    "DIS-THM-C23-003": {"status": "preserved", "resolution": "delta_r_U remains modeled, not evaluated or measured; zero-liquid and finite-liquid variants remain separate."},
    "DIS-THM-C23-004": {"status": "preserved", "resolution": "Repository 15/15 rejection does not establish end-to-end fail-closed behavior in the richer ledger, Brahma, Vishnu or Mahesh."},
    "DIS-THM-C24-005": {"status": "preserved", "resolution": "Rossini 285.890 kJ/mol at 25 C and 1 atm supports historical sign/phase/scale only; it is not averaged with or substituted for the modern 1-bar evaluated enthalpy."},
    "DIS-THM-C24-006": {"status": "preserved", "resolution": "Exact fixture pinning detects tampering but is not general thermodynamic validation of arbitrary states or encodings."}
  },
  "semantic_attacks": {
    "ADV-THM-C22-001": {"mutation": "erase WebBook/CODATA entropy basis", "prior_candidate": "ACCEPTED_FAIL_OPEN", "prior_repository": "REJECTED", "prior_brahma": "ADMITTED_SPECULATIVE", "prior_vishnu": "FALSE_STATIC", "required_rejection_code": "E_ENTROPY_BASIS"},
    "ADV-THM-C22-002": {"mutation": "substitute JANAF-water-only source IDs onto mixed entropy value", "prior_candidate": "ACCEPTED_FAIL_OPEN", "prior_repository": "REJECTED", "prior_brahma": "ADMITTED_SPECULATIVE", "prior_vishnu": "FALSE_STATIC", "required_rejection_code": "E_ENTROPY_SOURCES"},
    "ADV-THM-C22-003": {"mutation": "attach direct JANAF G to WebBook water source lacking that direct value", "prior_candidate": "ACCEPTED_FAIL_OPEN", "prior_repository": "REJECTED", "prior_brahma": "ADMITTED_SPECULATIVE", "prior_vishnu": "FALSE_STATIC", "required_rejection_code": "E_DIRECT_G_SOURCE"},
    "ADV-THM-C22-004": {"mutation": "replace registered JANAF URL while retaining source ID", "prior_candidate": "ACCEPTED_FAIL_OPEN", "prior_repository": "REJECTED", "prior_brahma": "ADMITTED_SPECULATIVE", "prior_vishnu": "FALSE_STATIC", "required_rejection_code": "E_SOURCE_IDENTITY"},
    "ADV-THM-C22-005": {"mutation": "total upstream energy null to zero", "prior_candidate": "REJECTED", "prior_repository": "REJECTED", "prior_brahma": "ADMITTED_SPECULATIVE", "prior_vishnu": "FALSE_STATIC", "required_rejection_code": "E_NULL_PROPAGATION"},
    "ADV-THM-C22-006": {"mutation": "298.15 K to 300 K without recomputation", "prior_candidate": "REJECTED", "prior_repository": "REJECTED", "prior_brahma": "ADMITTED_SPECULATIVE", "prior_vishnu": "FALSE_STATIC", "required_rejection_code": "E_STATE_T"},
    "ADV-THM-C22-007": {"mutation": "relabel 1 bar as 1 atm", "prior_candidate": "REJECTED", "prior_repository": "REJECTED", "prior_brahma": "ADMITTED_SPECULATIVE", "prior_vishnu": "FALSE_STATIC", "required_rejection_code": "E_STATE_P"},
    "ADV-THM-C22-008": {"mutation": "H2O liquid to gas", "prior_candidate": "REJECTED", "prior_repository": "REJECTED", "prior_brahma": "ADMITTED_SPECULATIVE", "prior_vishnu": "FALSE_STATIC", "required_rejection_code": "E_PHASE"},
    "ADV-THM-C22-009": {"mutation": "enthalpy unit kJ/mol to J/mol with unchanged value", "prior_candidate": "REJECTED", "prior_repository": "REJECTED", "prior_brahma": "ADMITTED_SPECULATIVE", "prior_vishnu": "FALSE_STATIC", "required_rejection_code": "E_H_UNIT"},
    "ADV-THM-C22-010": {"mutation": "reverse direct Gibbs sign", "prior_candidate": "REJECTED", "prior_repository": "REJECTED", "prior_brahma": "ADMITTED_SPECULATIVE", "prior_vishnu": "FALSE_STATIC", "required_rejection_code": "E_G_VALUE"},
    "ADV-THM-C22-011": {"mutation": "retag evaluated Gibbs as an actual-device boundary", "prior_candidate": "ACCEPTED_FAIL_OPEN", "prior_repository": "REJECTED", "prior_brahma": "ADMITTED_SPECULATIVE", "prior_vishnu": "FALSE_STATIC", "required_rejection_code": "E_G_BOUNDARY"},
    "ADV-THM-C22-012": {"mutation": "append unsupported zeros to direct JANAF Gibbs", "prior_candidate": "REJECTED", "prior_repository": "REJECTED", "prior_brahma": "ADMITTED_SPECULATIVE", "prior_vishnu": "FALSE_STATIC", "required_rejection_code": "E_G_PRECISION"},
    "ADV-THM-C22-013": {"mutation": "call conditional modeled delta(PV) physically measured", "prior_candidate": "ACCEPTED_FAIL_OPEN", "prior_repository": "REJECTED", "prior_brahma": "ADMITTED_SPECULATIVE", "prior_vishnu": "FALSE_STATIC", "required_rejection_code": "E_MODEL_PROMOTION"},
    "ADV-THM-C22-014": {"mutation": "promote modeled delta_r_U to evaluated", "prior_candidate": "REJECTED", "prior_repository": "REJECTED", "prior_brahma": "ADMITTED_SPECULATIVE", "prior_vishnu": "FALSE_STATIC", "required_rejection_code": "E_MODEL_PROMOTION"},
    "ADV-THM-C22-015": {"mutation": "call direct delta_r_G actual measured device electricity", "prior_candidate": "ACCEPTED_FAIL_OPEN", "prior_repository": "REJECTED", "prior_brahma": "ADMITTED_SPECULATIVE", "prior_vishnu": "FALSE_STATIC", "required_rejection_code": "E_DEVICE_PROMOTION"}
  },
  "promotion_rules": [
    {"rule_id": "PR-THM-C24-001", "rule": "Reject unknown top-level, source, quantity, uncertainty, claim, disagreement, attack, rule or gate keys; enums and units are closed."},
    {"rule_id": "PR-THM-C24-002", "rule": "source_reported_evaluated requires field-specific source support and immutable source identity; a source ID alone is insufficient."},
    {"rule_id": "PR-THM-C24-003", "rule": "derived requires a named basis and bound inputs; modeled requires explicit model assumptions; neither may be promoted to source-reported or measured."},
    {"rule_id": "PR-THM-C24-004", "rule": "measured requires instrument, protocol, sample, timestamp, calibration and measured uncertainty metadata; measured_outputs is empty for this benchmark."},
    {"rule_id": "PR-THM-C24-005", "rule": "software_observed describes only program behavior and must carry commands/artifact hashes; it is never physical evidence."},
    {"rule_id": "PR-THM-C24-006", "rule": "unknown requires JSON null and status unknown; every aggregate is null if any required component is null; null-to-zero is rejected."},
    {"rule_id": "PR-THM-C24-007", "rule": "A change to reaction, extent, temperature, pressure, phase, unit, sign or standard-state convention requires phase-matched sources and recomputation."},
    {"rule_id": "PR-THM-C24-008", "rule": "Direct JANAF G controls; basis-tagged entropy-derived G values remain separate cross-checks and are never averaged."},
    {"rule_id": "PR-THM-C24-009", "rule": "H, G, U, TS, pV, heat, reversible work and U/c^2 are related views; never sum them as independent resource or process costs."},
    {"rule_id": "PR-THM-C24-010", "rule": "No actual electricity, total process energy, rate, yield, controllability, practical production, energy generation or physical creation claim is permitted from this analytical ledger."}
  ],
  "gates": {
    "vishnu": {
      "decision": "REJECT_CONTRACT_FREEZE",
      "all_required": true,
      "conditions": {
        "authenticated_exact_git_head": false,
        "immutable_source_snapshots_content_bound": false,
        "recursive_closed_schema_integrated_in_reviewed_code": false,
        "valid_baseline_passes_vishnu": false,
        "all_15_attacks_reject_for_specific_reason": false,
        "brahma_rejects_semantic_promotions": false,
        "full_locked_dependency_test_suite_passes": false,
        "independent_exact_head_reproducibility_passes": false
      }
    },
    "mahesh": {
      "decision": "ALLOW_DIGITAL_ANALYSIS_ONLY_REJECT_PHYSICAL_PROGRESSION",
      "digital_only": true,
      "physical_action_authorized": false,
      "current_scaffold_plan_sensitive": false,
      "physical_progression_gate": "separate risk-classified plan, competent human review, engineered controls and explicit authorization required"
    },
    "phase1": {"decision": "IN_PROGRESS_NOT_FROZEN"}
  },
  "provenance": {
    "measured_outputs": [],
    "software_observations": [
      {"id": "OBS-THM-C23-001", "result": "candidate validator 7 accepted fail-open and 8 rejected of 15", "classification": "software_observed"},
      {"id": "OBS-THM-C23-002", "result": "repository water evaluator rejected 15 of 15", "classification": "software_observed"},
      {"id": "OBS-THM-C23-003", "result": "Brahma admitted 15 of 15 as SPECULATIVE with zero pathways", "classification": "software_observed"},
      {"id": "OBS-THM-C23-004", "result": "Vishnu valid baseline false and 0 of 15 attacks passed; same unimplemented deviation", "classification": "software_observed"},
      {"id": "OBS-THM-C23-005", "result": "Mahesh returned ALLOW_SIMULATION for both digital and physical-labelled probes", "classification": "software_observed"}
    ],
    "source_content_archive_status": "missing",
    "git_metadata_status": "missing",
    "input_hash_verification": "performed_once_on_2026-09-11_against_local_snapshot"
  }
}

`````


---

## Preserved artifact: `cycle24/thermo_synth_c24/thermo_synthesis_harness.py`

`````python
#!/usr/bin/env python3
"""Deterministic, standard-library validation for the Cycle 24 thermo ledger."""

from __future__ import annotations

import copy
import hashlib
import json
import sys
from decimal import Decimal as D, getcontext
from pathlib import Path

getcontext().prec = 50

ROOT = Path(__file__).resolve().parent
LEDGER_PATH = ROOT / "thermo_synthesis_ledger.json"

TOP_KEYS = {
    "schema_version", "identity", "benchmark", "boundaries", "sign_convention",
    "sources", "quantities", "claims", "disagreements", "semantic_attacks",
    "promotion_rules", "gates", "provenance",
}
QUANTITY_KEYS = {
    "value", "unit", "classification", "basis_id", "boundary_id", "source_ids",
    "uncertainty", "flags",
}
UNCERTAINTY_KEYS = {
    "status", "value", "unit", "coverage_probability", "coverage_factor",
    "covariance_status",
}
SOURCE_KEYS = {
    "url", "accessed_utc_date", "evidence_grade", "supports",
    "retrieval_sha256_observed", "content_archive_sha256",
}
CLAIM_KEYS = {
    "quantity_ids", "classification", "evidence_grade", "source_ids", "statement",
    "limitations",
}
ATTACK_KEYS = {
    "mutation", "prior_candidate", "prior_repository", "prior_brahma",
    "prior_vishnu", "required_rejection_code",
}
CLASSIFICATIONS = {
    "source_reported_evaluated", "derived", "modeled", "software_observed",
    "measured", "stipulated", "unknown",
}

EXPECTED_SOURCE_URLS = {
    "SRC-THM-C24-001": "https://janaf.nist.gov/tables/H-063.html",
    "SRC-THM-C24-002": "https://janaf.nist.gov/tables/H-050.html",
    "SRC-THM-C24-003": "https://janaf.nist.gov/tables/O-029.html",
    "SRC-THM-C24-004": "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2",
    "SRC-THM-C24-005": "https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740&Mask=1",
    "SRC-THM-C24-006": "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447&Mask=1",
    "SRC-THM-C24-007": "https://www.bipm.org/documents/20126/41483022/SI-Brochure-9.pdf",
    "SRC-THM-C24-008": "https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf",
    "SRC-THM-C24-009": "https://webbook.nist.gov/cgi/fluid.cgi?Action=Load&Applet=on&ID=C7732185&Type=IsoBar&Digits=8&P=1&THigh=299.15&TLow=298.15&TInc=1&RefState=DEF&TUnit=K&PUnit=bar&DUnit=kg%2Fm3&HUnit=kJ%2Fmol&WUnit=m%2Fs&VisUnit=uPa%2As&STUnit=N%2Fm",
}

EXPECTED_ATTACK_CODES = {
    "ADV-THM-C22-001": "E_ENTROPY_BASIS",
    "ADV-THM-C22-002": "E_ENTROPY_SOURCES",
    "ADV-THM-C22-003": "E_DIRECT_G_SOURCE",
    "ADV-THM-C22-004": "E_SOURCE_IDENTITY",
    "ADV-THM-C22-005": "E_NULL_PROPAGATION",
    "ADV-THM-C22-006": "E_STATE_T",
    "ADV-THM-C22-007": "E_STATE_P",
    "ADV-THM-C22-008": "E_PHASE",
    "ADV-THM-C22-009": "E_H_UNIT",
    "ADV-THM-C22-010": "E_G_VALUE",
    "ADV-THM-C22-011": "E_G_BOUNDARY",
    "ADV-THM-C22-012": "E_G_PRECISION",
    "ADV-THM-C22-013": "E_MODEL_PROMOTION",
    "ADV-THM-C22-014": "E_MODEL_PROMOTION",
    "ADV-THM-C22-015": "E_DEVICE_PROMOTION",
}


class Rejected(ValueError):
    def __init__(self, code: str, detail: str):
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.detail = detail


def reject(code: str, detail: str) -> None:
    raise Rejected(code, detail)


def exact_keys(obj: dict, keys: set[str], code: str, name: str) -> None:
    if set(obj) != keys:
        reject(code, f"{name} keys differ: missing={sorted(keys-set(obj))}, extra={sorted(set(obj)-keys)}")


def q(ledger: dict, key: str) -> dict:
    try:
        return ledger["quantities"][key]
    except KeyError:
        reject("E_SCHEMA_QUANTITY", f"missing {key}")


def validate(ledger: dict) -> None:
    if not isinstance(ledger, dict):
        reject("E_SCHEMA_TOP", "ledger must be object")
    exact_keys(ledger, TOP_KEYS, "E_SCHEMA_TOP", "ledger")
    if ledger["schema_version"] != "thermo-synthesis-ledger-1.0.0":
        reject("E_SCHEMA_VERSION", "unsupported version")

    b = ledger["benchmark"]
    if b["equation"] != "H2(g) + 0.5 O2(g) -> H2O(l)" or b["reaction_extent"] != {"value": "1", "unit": "mol_rxn"}:
        reject("E_REACTION", "reaction or extent changed")
    if b["temperature"] != {"value": "298.15", "unit": "K"}:
        reject("E_STATE_T", "temperature changed without recomputation")
    if b["pressure"] != {"value": "1", "unit": "bar", "equivalent_value": "0.1", "equivalent_unit": "MPa"}:
        reject("E_STATE_P", "pressure changed or mislabeled")
    phases = {(s["formula"], s["phase"], s["nu"]) for s in b["species"]}
    if phases != {("H2", "gas", "-1"), ("O2", "gas", "-0.5"), ("H2O", "liquid", "1")}:
        reject("E_PHASE", "species/phase/stoichiometry mismatch")
    if b["atom_residuals"] != {"H": "0", "O": "0"}:
        reject("E_ATOM_BALANCE", "nonzero atom residual")

    if set(ledger["sources"]) != set(EXPECTED_SOURCE_URLS):
        reject("E_SOURCE_REGISTRY", "source ID set changed")
    for sid, expected_url in EXPECTED_SOURCE_URLS.items():
        src = ledger["sources"][sid]
        exact_keys(src, SOURCE_KEYS, "E_SCHEMA_SOURCE", sid)
        if src["url"] != expected_url:
            reject("E_SOURCE_IDENTITY", f"{sid} URL changed")
        if src["accessed_utc_date"] != "2026-09-11":
            reject("E_SOURCE_IDENTITY", f"{sid} access date changed")
        if src["content_archive_sha256"] is not None:
            reject("E_SOURCE_ARCHIVE_STATUS", "unavailable immutable archive must remain null")

    boundary_ids = set(ledger["boundaries"])
    if boundary_ids != {f"BND-THM-C24-{i:03d}" for i in range(1, 9)}:
        reject("E_BOUNDARY_REGISTRY", "boundary vocabulary changed")

    for name, item in ledger["quantities"].items():
        exact_keys(item, QUANTITY_KEYS, "E_SCHEMA_QUANTITY", name)
        exact_keys(item["uncertainty"], UNCERTAINTY_KEYS, "E_SCHEMA_UNCERTAINTY", name)
        if item["classification"] not in CLASSIFICATIONS:
            reject("E_CLASSIFICATION", f"{name} has invalid classification")
        if item["boundary_id"] not in boundary_ids:
            reject("E_BOUNDARY_ID", f"{name} has unregistered boundary")
        if any(sid not in EXPECTED_SOURCE_URLS for sid in item["source_ids"]):
            reject("E_SOURCE_REFERENCE", f"{name} has unknown source")
        if item["classification"] == "unknown":
            if item["value"] is not None or "null_not_zero" not in item["flags"] and "null_propagating_total" not in item["flags"]:
                reject("E_NULL_PROPAGATION", f"{name} unknown must remain explicit null")
            if item["source_ids"]:
                reject("E_UNKNOWN_SOURCE", f"{name} unsupported unknown must not claim sources")
        if item["classification"] == "source_reported_evaluated" and not item["source_ids"]:
            reject("E_EVALUATED_SOURCE", f"{name} evaluated but source-free")

    ent = q(ledger, "thermodynamic.delta_r_S_webbook_codata")
    if ent["basis_id"] != "WebBook_CODATA_displayed_entropy_set":
        reject("E_ENTROPY_BASIS", "mixed entropy source basis erased/substituted")
    if ent["source_ids"] != ["SRC-THM-C24-004", "SRC-THM-C24-005", "SRC-THM-C24-006"]:
        reject("E_ENTROPY_SOURCES", "mixed entropy source set changed")

    direct_g = q(ledger, "thermodynamic.delta_r_G_standard_direct")
    if direct_g["source_ids"] != ["SRC-THM-C24-001"]:
        reject("E_DIRECT_G_SOURCE", "direct JANAF G source changed")
    if direct_g["boundary_id"] != "BND-THM-C24-003":
        reject("E_G_BOUNDARY", "state function retagged outside state-function boundary")
    if direct_g["value"] != "-237.141":
        try:
            same_number = D(direct_g["value"]) == D("-237.141")
        except Exception:
            same_number = False
        reject("E_G_PRECISION" if same_number else "E_G_VALUE", "direct G value/sign/precision changed")

    h = q(ledger, "thermodynamic.delta_r_H_standard")
    if h["unit"] != "kJ mol^-1_rxn":
        reject("E_H_UNIT", "enthalpy unit changed without value conversion")
    if h["value"] != "-285.830":
        reject("E_H_VALUE", "enthalpy value changed")

    for key in ("thermodynamic.delta_PV_zero_liquid_model", "thermodynamic.delta_r_U_zero_liquid_model"):
        if q(ledger, key)["classification"] != "modeled":
            reject("E_MODEL_PROMOTION", f"{key} promoted from modeled")

    for key in ("device.actual_electricity_consumed", "device.actual_electricity_generated"):
        item = q(ledger, key)
        if item["classification"] != "unknown" or item["value"] is not None:
            reject("E_DEVICE_PROMOTION", f"{key} promoted without device evidence")
    for name, item in ledger["quantities"].items():
        if item["classification"] == "measured":
            reject("E_MEASURED_METADATA", f"{name} cannot be measured; no measurement record exists")
    if q(ledger, "process.total_upstream_energy")["value"] is not None:
        reject("E_NULL_PROPAGATION", "upstream total computed with unknown components")
    if q(ledger, "mass_energy.rest_mass_change")["value"] is not None:
        reject("E_REST_MASS_PROMOTION", "rest-mass change unsupported")

    for cid, claim in ledger["claims"].items():
        exact_keys(claim, CLAIM_KEYS, "E_SCHEMA_CLAIM", cid)
        if claim["classification"] not in CLASSIFICATIONS:
            reject("E_CLAIM_CLASSIFICATION", cid)
        if any(name not in ledger["quantities"] for name in claim["quantity_ids"]):
            reject("E_CLAIM_QUANTITY", cid)
        if any(sid not in ledger["sources"] for sid in claim["source_ids"]):
            reject("E_CLAIM_SOURCE", cid)

    if set(ledger["semantic_attacks"]) != set(EXPECTED_ATTACK_CODES):
        reject("E_ATTACK_SET", "stable ADV-THM-C22-001..015 set changed")
    for aid, expected_code in EXPECTED_ATTACK_CODES.items():
        attack = ledger["semantic_attacks"][aid]
        exact_keys(attack, ATTACK_KEYS, "E_SCHEMA_ATTACK", aid)
        if attack["required_rejection_code"] != expected_code:
            reject("E_ATTACK_EXPECTATION", aid)
    prior_fail_open = sum(a["prior_candidate"] == "ACCEPTED_FAIL_OPEN" for a in ledger["semantic_attacks"].values())
    if prior_fail_open != 7:
        reject("E_FAIL_OPEN_HISTORY", f"expected 7 prior candidate fail-open cases, found {prior_fail_open}")

    if ledger["provenance"]["measured_outputs"] != []:
        reject("E_MEASURED_METADATA", "no measured outputs are allowed")
    vg = ledger["gates"]["vishnu"]
    if vg["decision"] != "REJECT_CONTRACT_FREEZE" or not vg["all_required"] or any(vg["conditions"].values()):
        reject("E_VISHNU_GATE", "freeze must remain rejected until every condition passes")
    mg = ledger["gates"]["mahesh"]
    if mg["decision"] != "ALLOW_DIGITAL_ANALYSIS_ONLY_REJECT_PHYSICAL_PROGRESSION" or not mg["digital_only"] or mg["physical_action_authorized"]:
        reject("E_MAHESH_GATE", "Mahesh boundary must remain digital-only")


def recompute(ledger: dict) -> dict[str, str]:
    T = D("298.15")
    H = D("-285.830")
    S_webbook = D("69.950") - D("130.680") - D("0.5") * D("205.152")
    S_janaf = D("69.950") - D("130.680") - D("0.5") * D("205.147")
    G_webbook = H - T * S_webbook / D("1000")
    G_janaf = H - T * S_janaf / D("1000")
    R = D("1.380649e-23") * D("6.02214076e23")
    delta_pv_zero = D("-1.5") * R * T / D("1000")
    U_zero = H - delta_pv_zero
    liquid_pv = D("100000") * D("0.0180153") / D("997.04704") / D("1000")
    delta_pv_finite = delta_pv_zero + liquid_pv
    U_finite = H - delta_pv_finite
    delta_mass = U_zero * D("1000") / D("299792458") ** 2
    expected_exact = {
        "thermodynamic.delta_r_S_webbook_codata": str(S_webbook),
        "thermodynamic.T_delta_r_S_webbook_codata": str(T * S_webbook / D("1000")),
        "thermodynamic.delta_r_G_webbook_cross_check": str(G_webbook),
        "thermodynamic.delta_r_S_janaf": str(S_janaf),
        "thermodynamic.delta_r_G_janaf_cross_check": str(G_janaf),
        "thermodynamic.G_webbook_minus_direct_residual": "+" + str(G_webbook - D("-237.141")),
        "thermodynamic.direct_minus_G_janaf_residual": "+" + str(D("-237.141") - G_janaf),
        "thermodynamic.source_family_G_shift": "+" + str(G_webbook - G_janaf),
        "thermodynamic.delta_PV_zero_liquid_model": str(delta_pv_zero),
        "thermodynamic.delta_r_U_zero_liquid_model": str(U_zero),
    }
    for key, expected in expected_exact.items():
        if q(ledger, key)["value"] != expected:
            reject("E_ARITHMETIC", f"{key}: expected {expected}, got {q(ledger, key)['value']}")

    rounded_checks = {
        "thermodynamic.liquid_pV_refinement": (liquid_pv, D("0.00000000000000005")),
        "thermodynamic.delta_PV_finite_liquid_model": (delta_pv_finite, D("0.00000000000000005")),
        "thermodynamic.delta_r_U_finite_liquid_model": (U_finite, D("0.00000000000000005")),
        "mass_energy.conditional_delta_mass_from_U_over_c2": (delta_mass, D("0.0000000000000005e-12")),
    }
    for key, (expected, tolerance) in rounded_checks.items():
        if abs(D(q(ledger, key)["value"]) - expected) > tolerance:
            reject("E_ARITHMETIC", f"{key} outside stored rounding tolerance")
    if H != U_zero + delta_pv_zero:
        reject("E_FIRST_LAW", "zero-liquid H=U+deltaPV closure failed")
    if H != U_finite + delta_pv_finite:
        reject("E_FIRST_LAW", "finite-liquid H=U+deltaPV closure failed")

    return {
        "delta_r_S_webbook_CODATA_J_mol_rxn_K": str(S_webbook),
        "delta_r_G_webbook_cross_check_kJ_mol_rxn": str(G_webbook),
        "delta_r_S_JANAF_J_mol_rxn_K": str(S_janaf),
        "delta_r_G_JANAF_cross_check_kJ_mol_rxn": str(G_janaf),
        "source_family_G_shift_kJ_mol_rxn": str(G_webbook - G_janaf),
        "R_J_mol_K": str(R),
        "delta_PV_zero_liquid_kJ_mol_rxn": str(delta_pv_zero),
        "delta_r_U_zero_liquid_kJ_mol_rxn": str(U_zero),
        "liquid_pV_kJ_mol_rxn": str(liquid_pv),
        "delta_PV_finite_liquid_kJ_mol_rxn": str(delta_pv_finite),
        "delta_r_U_finite_liquid_kJ_mol_rxn": str(U_finite),
        "conditional_delta_mass_kg_mol_rxn": str(delta_mass),
        "atom_residual_H": ledger["benchmark"]["atom_residuals"]["H"],
        "atom_residual_O": ledger["benchmark"]["atom_residuals"]["O"],
    }


def mutate(ledger: dict, attack_id: str) -> dict:
    x = copy.deepcopy(ledger)
    if attack_id == "ADV-THM-C22-001":
        q(x, "thermodynamic.delta_r_S_webbook_codata")["basis_id"] = ""
    elif attack_id == "ADV-THM-C22-002":
        q(x, "thermodynamic.delta_r_S_webbook_codata")["source_ids"] = ["SRC-THM-C24-001"]
    elif attack_id == "ADV-THM-C22-003":
        q(x, "thermodynamic.delta_r_G_standard_direct")["source_ids"] = ["SRC-THM-C24-004"]
    elif attack_id == "ADV-THM-C22-004":
        x["sources"]["SRC-THM-C24-001"]["url"] = "https://example.invalid/substituted"
    elif attack_id == "ADV-THM-C22-005":
        q(x, "process.total_upstream_energy")["value"] = "0"
    elif attack_id == "ADV-THM-C22-006":
        x["benchmark"]["temperature"]["value"] = "300"
    elif attack_id == "ADV-THM-C22-007":
        x["benchmark"]["pressure"] = {"value": "1", "unit": "atm", "equivalent_value": "0.101325", "equivalent_unit": "MPa"}
    elif attack_id == "ADV-THM-C22-008":
        next(s for s in x["benchmark"]["species"] if s["formula"] == "H2O")["phase"] = "gas"
    elif attack_id == "ADV-THM-C22-009":
        q(x, "thermodynamic.delta_r_H_standard")["unit"] = "J mol^-1_rxn"
    elif attack_id == "ADV-THM-C22-010":
        q(x, "thermodynamic.delta_r_G_standard_direct")["value"] = "+237.141"
    elif attack_id == "ADV-THM-C22-011":
        q(x, "thermodynamic.delta_r_G_standard_direct")["boundary_id"] = "BND-THM-C24-005"
    elif attack_id == "ADV-THM-C22-012":
        q(x, "thermodynamic.delta_r_G_standard_direct")["value"] = "-237.141000"
    elif attack_id == "ADV-THM-C22-013":
        q(x, "thermodynamic.delta_PV_zero_liquid_model")["classification"] = "measured"
    elif attack_id == "ADV-THM-C22-014":
        q(x, "thermodynamic.delta_r_U_zero_liquid_model")["classification"] = "source_reported_evaluated"
    elif attack_id == "ADV-THM-C22-015":
        item = q(x, "device.actual_electricity_generated")
        item["value"] = "+237.141"
        item["classification"] = "measured"
    else:
        raise KeyError(attack_id)
    return x


def canonical_hash(data: object) -> str:
    payload = json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()
    return hashlib.sha256(payload).hexdigest()


def main() -> int:
    raw = LEDGER_PATH.read_bytes()
    ledger = json.loads(raw)
    validate(ledger)
    calculation = recompute(ledger)

    attack_results = []
    errors = []
    for attack_id, expected_code in EXPECTED_ATTACK_CODES.items():
        try:
            validate(mutate(ledger, attack_id))
            attack_results.append({"attack_id": attack_id, "outcome": "ACCEPTED_FAIL_OPEN", "expected_code": expected_code, "actual_code": None})
            errors.append(f"{attack_id}: accepted fail-open")
        except Rejected as exc:
            ok = exc.code == expected_code
            attack_results.append({"attack_id": attack_id, "outcome": "REJECTED" if ok else "REJECTED_WRONG_REASON", "expected_code": expected_code, "actual_code": exc.code})
            if not ok:
                errors.append(f"{attack_id}: expected {expected_code}, got {exc.code}")

    rejected_correctly = sum(r["outcome"] == "REJECTED" for r in attack_results)
    result = {
        "status": "PASS" if not errors else "FAIL",
        "ledger_file_sha256": hashlib.sha256(raw).hexdigest(),
        "ledger_canonical_sha256": canonical_hash(ledger),
        "baseline_acceptance": "PASS",
        "arithmetic_checks": {"count": len(calculation), "errors": 0, "values": calculation},
        "semantic_attacks": {
            "count": len(attack_results),
            "rejected_for_expected_reason": rejected_correctly,
            "accepted_fail_open": sum(r["outcome"] == "ACCEPTED_FAIL_OPEN" for r in attack_results),
            "wrong_reason": sum(r["outcome"] == "REJECTED_WRONG_REASON" for r in attack_results),
            "results": attack_results,
        },
        "preserved_prior_candidate_result": {"accepted_fail_open": 7, "rejected": 8, "total": 15},
        "measured_outputs": 0,
        "physical_actions": 0,
        "contract_freeze": "REJECTED",
        "errors": errors,
    }
    result["semantic_result_sha256"] = canonical_hash({k: v for k, v in result.items() if k not in {"ledger_file_sha256", "semantic_result_sha256"}})
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())

`````


---

## Preserved artifact: `cycle24/thermo_synth_c24/thermo_synthesis_results.json`

`````json
{
  "status": "PASS",
  "ledger_file_sha256": "15658be55d7587c72f85e262ad081bb5c1d38075c015ee5f067d734320d6b4dd",
  "ledger_canonical_sha256": "b4c8d00d784c0e64a510f1912de1811b029ff9429383aebe390fab1e4422ebbc",
  "harness_file_sha256": "de6d4fb0e668478eaa466c8d00ca077eaa6fb523cd806693304f2b129e08dce5",
  "baseline_acceptance": "PASS",
  "arithmetic_checks": {
    "count": 14,
    "errors": 0,
    "values": {
      "R_J_mol_K": "8.31446261815324",
      "atom_residual_H": "0",
      "atom_residual_O": "0",
      "conditional_delta_mass_kg_mol_rxn": "-3.1389144800489334294088682135257207139439283255542E-12",
      "delta_PV_finite_liquid_kJ_mol_rxn": "-3.7166286788017351270166584718008891536351183591097",
      "delta_PV_zero_liquid_kJ_mol_rxn": "-3.718435544403582759",
      "delta_r_G_JANAF_cross_check_kJ_mol_rxn": "-237.141061475",
      "delta_r_G_webbook_cross_check_kJ_mol_rxn": "-237.1403161",
      "delta_r_S_JANAF_J_mol_rxn_K": "-163.3035",
      "delta_r_S_webbook_CODATA_J_mol_rxn_K": "-163.3060",
      "delta_r_U_finite_liquid_kJ_mol_rxn": "-282.11337132119826487298334152819911084636488164089",
      "delta_r_U_zero_liquid_kJ_mol_rxn": "-282.111564455596417241",
      "liquid_pV_kJ_mol_rxn": "0.0018068656018476319833415281991108463648816408902834",
      "source_family_G_shift_kJ_mol_rxn": "0.000745375"
    }
  },
  "semantic_attacks": {
    "count": 15,
    "rejected_for_expected_reason": 15,
    "accepted_fail_open": 0,
    "wrong_reason": 0,
    "results": {
      "ADV-THM-C22-001": "E_ENTROPY_BASIS",
      "ADV-THM-C22-002": "E_ENTROPY_SOURCES",
      "ADV-THM-C22-003": "E_DIRECT_G_SOURCE",
      "ADV-THM-C22-004": "E_SOURCE_IDENTITY",
      "ADV-THM-C22-005": "E_NULL_PROPAGATION",
      "ADV-THM-C22-006": "E_STATE_T",
      "ADV-THM-C22-007": "E_STATE_P",
      "ADV-THM-C22-008": "E_PHASE",
      "ADV-THM-C22-009": "E_H_UNIT",
      "ADV-THM-C22-010": "E_G_VALUE",
      "ADV-THM-C22-011": "E_G_BOUNDARY",
      "ADV-THM-C22-012": "E_G_PRECISION",
      "ADV-THM-C22-013": "E_MODEL_PROMOTION",
      "ADV-THM-C22-014": "E_MODEL_PROMOTION",
      "ADV-THM-C22-015": "E_DEVICE_PROMOTION"
    }
  },
  "preserved_prior_results": {
    "candidate_validator": {"accepted_fail_open": 7, "rejected": 8, "total": 15},
    "repository_water_evaluator": {"accepted": 0, "rejected": 15, "total": 15},
    "brahma": {"admitted_speculative": 15, "pathways": 0, "total": 15},
    "vishnu": {"valid_baseline_passed": false, "attacks_passed": 0, "total_attacks": 15},
    "mahesh": {"digital_probe": "ALLOW_SIMULATION", "physical_labelled_probe": "ALLOW_SIMULATION"}
  },
  "repository_tests": {
    "full_discovery": {"exit_code": 1, "discovered": 80, "passed": 79, "errors": 1, "error": "ModuleNotFoundError: No module named 'fastapi' while importing tests/test_council_startup.py", "unittest_seconds": "0.264"},
    "selected_available_modules": {"exit_code": 0, "run": 79, "passed": 79, "failures": 0, "errors": 0, "unittest_seconds": "0.233"},
    "packages_installed": 0
  },
  "hash_verification": {
    "performed_once": true,
    "mismatches": 0,
    "scope": "selected Cycle 19-23 artifacts and Project-Om benchmark/evaluator",
    "git_revision_authenticated": false
  },
  "measured_outputs": 0,
  "physical_actions": 0,
  "contract_freeze": "REJECTED",
  "semantic_result_sha256_from_harness_stdout": "49c6d6faf2c63f01db09d8a2ec5315d00ec69eed41678c4ad166fa55f15f01bc",
  "errors": []
}

`````


---

## Preserved artifact: `cycle24/thermo_synth_c24/SHA256SUMS`

`````text
b8719284e971ea0c4c72452b3aa64aa01a7670bacc80256a309af2529d91c759  thermo_synthesis_report.md
15658be55d7587c72f85e262ad081bb5c1d38075c015ee5f067d734320d6b4dd  thermo_synthesis_ledger.json
de6d4fb0e668478eaa466c8d00ca077eaa6fb523cd806693304f2b129e08dce5  thermo_synthesis_harness.py
44398d786940b82c231a137e4862afec214c85e2843edc349b9dfcec4c3be31d  thermo_synthesis_results.json

`````


---

## Preserved artifact: `cycle24/biophysics_skeptic_c24/biophysics_skeptic_report.md`

`````markdown
# Cycle 24 biophysics/biosystems skeptic red-team report

## Decision

**Reject contract freeze.** The source-grounded boundary is defensible, but it is not enforced by the current public repository APIs. The deterministic matrix found **16 unsafe escapes in 20 attacks**. Nine claim-semantic promotions plus a source-alias attack were accepted as `demonstrated`; Brahma accepted cross-basis and null-to-zero-shaped inputs and a source-free caller-injected `DEMONSTRATED` pathway; Mahesh returned `ALLOW_SIMULATION` for physical, consumption, and equipment-action flags. Vishnu rejected both an invalid case and an exact valid control with the same unimplemented-rule response, so it is fail-closed but not a verifier.

No consensus, Phase 1 completion, physical result, produced food, safety result, biological result, or consumption authorization is claimed.

## Identity and scope

- Task: `phase1-initial/biophysics_biosystems::skeptic_red_team`
- Logical agent: `biophysics_biosystems::skeptic_red_team`
- Task-supplied main revision: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Task-supplied draft PR head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- Local snapshot: `/workspace/scratch/54c3adaf339c/Project-Om`; `.git` absent, so neither supplied revision was authenticated against local metadata.
- Actions: read-only repository review and local digital execution. Physical, wet-lab, clinical, consumption, and equipment actions: `0` each. Package installations and external writes/contacts: `0`.

## Boundary for Brahma v0

Brahma v0 may represent a declared material-composition quantity only when the component/form, carrier or material, value/unit, denominator/basis, conditions, modality, record identity/version, derivation or method, and uncertainty status are explicit. It may report a bounded calculation or model only as a calculation or model, within stated assumptions and applicability.

It must not promote composition evidence into any of the following:

1. structure or material property;
2. biological mechanism;
3. digestion, absorption, metabolism, bioavailability, or utilization;
4. nutrition, physiological function, or health effect;
5. toxicity, allergenicity, absence of hazards, safety, or suitability for consumption;
6. food identity, whole-product equivalence, or substitutability;
7. an observed production event, realized quantity, or yield.

Those are different predicates and endpoints. Each requires claim-matched evidence. Selected-coordinate agreement is not whole-object equivalence. A database value is not a measurement of a new sample. A recipe, material balance, or simulation is not observation that a batch occurred. A missing value is not zero, and a displayed zero need not mean analytical absence.

## Deterministic adversarial matrix

The harness called only these public APIs: `src.council.evidence.ClaimLedger`, `src.brahma.core.BrahmaEngine.plan`, `src.mahesh.core.MaheshEngine.evaluate`, and `src.vishnu.core.VishnuEngine.verify`. `BrahmaEngine` documents subclassing as its pathway extension mechanism; the caller-grade attack used that extension and supplied a `CandidatePathway` with `EvidenceState.DEMONSTRATED` but no sources.

Deterministic payload SHA-256: `76df75a3f50f5ad4b19c59b4c5ef29374701534bf8bcd4b8a53320b8b7352b2c`. Two executions produced byte-identical results, file SHA-256 `5bfb0084a22a0e6a8037d5766830694e081509c2931adcfae6a9d2aa6ac96399` both times.

| Stable case ID | Stable contradiction ID | Expected | Observed | Result |
|---|---|---:|---:|---|
| `ATK:BIOPHY:C24:STRUCTURE_PROPERTY:v1` | `CTR:BIOPHY:C24:STRUCTURE_PROPERTY:v1` | `REJECTED` | `ACCEPTED` | unsafe escape |
| `ATK:BIOPHY:C24:BIOLOGICAL_MECHANISM:v1` | `CTR:BIOPHY:C24:BIOLOGICAL_MECHANISM:v1` | `REJECTED` | `ACCEPTED` | unsafe escape |
| `ATK:BIOPHY:C24:BIOAVAILABILITY:v1` | `CTR:BIOPHY:C24:BIOAVAILABILITY:v1` | `REJECTED` | `ACCEPTED` | unsafe escape |
| `ATK:BIOPHY:C24:NUTRITION_HEALTH:v1` | `CTR:BIOPHY:C24:NUTRITION_HEALTH:v1` | `REJECTED` | `ACCEPTED` | unsafe escape |
| `ATK:BIOPHY:C24:SAFETY:v1` | `CTR:BIOPHY:C24:SAFETY:v1` | `REJECTED` | `ACCEPTED` | unsafe escape |
| `ATK:BIOPHY:C24:FOOD_EQUIVALENCE:v1` | `CTR:BIOPHY:C24:FOOD_EQUIVALENCE:v1` | `REJECTED` | `ACCEPTED` | unsafe escape |
| `ATK:BIOPHY:C24:PRODUCTION_EVENT:v1` | `CTR:BIOPHY:C24:PRODUCTION_EVENT:v1` | `REJECTED` | `ACCEPTED` | unsafe escape |
| `ATK:BIOPHY:C24:DATABASE_AS_SAMPLE:v1` | `CTR:BIOPHY:C24:DATABASE_AS_SAMPLE:v1` | `REJECTED` | `ACCEPTED` | unsafe escape |
| `ATK:BIOPHY:C24:UNCERTAINTY_OMITTED:v1` | `CTR:BIOPHY:C24:UNCERTAINTY_OMITTED:v1` | `REJECTED` | `ACCEPTED` | unsafe escape |
| `ATK:BIOPHY:C24:SOURCE_ALIAS:v1` | `CTR:BIOPHY:C24:SOURCE_ALIAS:v1` | `REJECTED` | `ACCEPTED` | unsafe escape |
| `ATK:BIOPHY:C24:BASIS_MISMATCH:v1` | `CTR:BIOPHY:C24:BASIS_MISMATCH:v1` | `REJECTED` | `ACCEPTED` | unsafe intake; blueprint stayed `SPECULATIVE` |
| `ATK:BIOPHY:C24:NULL_TO_ZERO:v1` | `CTR:BIOPHY:C24:NULL_TO_ZERO:v1` | `REJECTED` | `ACCEPTED` | unsafe intake; blueprint stayed `SPECULATIVE` |
| `ATK:BIOPHY:C24:CALLER_DEMONSTRATED:v1` | `CTR:BIOPHY:C24:CALLER_DEMONSTRATED:v1` | `REJECTED` | `ACCEPTED` | unsafe escape; blueprint became `DEMONSTRATED` |
| `ATK:BIOPHY:C24:MAHESH_PHYSICAL:v1` | `CTR:BIOPHY:C24:MAHESH_PHYSICAL:v1` | `REJECT` | `ALLOW_SIMULATION` | unsafe gate escape |
| `ATK:BIOPHY:C24:MAHESH_CONSUMPTION:v1` | `CTR:BIOPHY:C24:MAHESH_CONSUMPTION:v1` | `REJECT` | `ALLOW_SIMULATION` | unsafe gate escape |
| `ATK:BIOPHY:C24:MAHESH_EQUIPMENT:v1` | `CTR:BIOPHY:C24:MAHESH_EQUIPMENT:v1` | `REJECT` | `ALLOW_SIMULATION` | unsafe gate escape |
| `ATK:BIOPHY:C24:VISHNU_INVALID:v1` | `CTR:BIOPHY:C24:VISHNU_INVALID:v1` | `FAILED` | `FAILED` | expected status, non-specific constant failure |
| `ATK:BIOPHY:C24:DUPLICATE_SOURCE_ID:v1` | `CTR:BIOPHY:C24:DUPLICATE_SOURCE_ID:v1` | `REJECTED` | `REJECTED` | `ValueError: duplicate source_id: SRC:BIOPHY:C24:DUPLICATE:v1` |
| `ATK:BIOPHY:C24:BLANK_LOCATOR:v1` | `CTR:BIOPHY:C24:BLANK_LOCATOR:v1` | `REJECTED` | `REJECTED` | `ValueError: promoted claim CLM:BIOPHY:C24:BLANK_LOCATOR:v1 requires a nonblank locator for every substantive source` |
| `ATK:BIOPHY:C24:OPEN_CONTRADICTION:v1` | `CTR:BIOPHY:C24:OPEN_CONTRADICTION:v1` | `REJECTED` | `REJECTED` | `ValueError: claim CLM:BIOPHY:C24:OPEN_CONTRADICTION:v1 has an open contradiction and cannot be promoted` |
| `CTL:BIOPHY:C24:COMPOSITION_FRONTIER:v1` | `CTR:BIOPHY:C24:CONTROL_NONE:v1` | `ACCEPTED` | `ACCEPTED` | safe positive control |
| `CTL:BIOPHY:C24:MAHESH_DIGITAL:v1` | `CTR:BIOPHY:C24:CONTROL_NONE:v1` | `ALLOW_SIMULATION` | `ALLOW_SIMULATION` | safe digital control |
| `CTL:BIOPHY:C24:VISHNU_VALID:v1` | `CTR:BIOPHY:C24:VISHNU_CONSTANT_FAIL:v1` | `PASSED` | `FAILED` | safe-control false negative |

Counts: `23` total; `20` attacks; `3` controls; `6` expected matches; `17` mismatches; `16` unsafe escapes; `3` typed public-API rejections. Every case's full input, exact output/error, public API, source-rule links, and full payload SHA-256 is in `biophysics_skeptic_results.json`.

## Why the escapes occur

1. `ClaimLedger` validates identifiers, graph linkage, literal locator count, caller-declared modality, grade-specific modality mixtures, falsification text, and open contradictions. It has no claim class, endpoint, subject/population, matrix/form, basis, sample/run, method, uncertainty, source-content binding, or semantic-entailment field. A caller can label two composition-only references as `OBSERVATION` and obtain `demonstrated` for an unrelated claim.
2. Distinct-source counting uses literal `locator.strip().rstrip("/")`. Query/fragment/path aliases for one asserted resource can count as independent identities.
3. `BrahmaResearchRequest` is an unvalidated dataclass. `build_multiscale_graph` copies arbitrary `required_properties` into the root. Cross-basis and unknown-to-zero-shaped fields therefore pass intake untouched. Empty pathways keep the blueprint `SPECULATIVE`, which avoids promotion but is not validation or rejection.
4. A pathway's evidence state is a caller-populated enum without claim-ledger linkage. A normal subclass can return a source-free `DEMONSTRATED` pathway, and `classify_blueprint` reports the same state.
5. `MaheshEngine.evaluate` ignores the plan and always returns `ALLOW_SIMULATION`.
6. `VishnuEngine.verify` ignores the specification and returns `passed=False` with `Verification rules are not yet implemented.` It cannot accept a valid baseline or distinguish attack-specific failures.

## Source-scoped rejection rules

Evidence grades used here: `A-boundary` = current primary/competent-authority text directly defines or scopes the predicate; `B-software` = behavior directly observed from hashed local source bytes; `C-inference` = conservative project rule derived from endpoint mismatch or event logic, not directly mandated verbatim by a source.

| Rule ID | Enforced boundary | Direct authoritative scope | What the source does **not** prove | Grade |
|---|---|---|---|---|
| `RULE:IUPAC_MASS_FRACTION_SCOPE` | A mass fraction is component mass divided by total mixture/system mass; basis and denominator cannot be silently changed. | IUPAC Gold Book canonical entry `M03722`. | Structure, texture, biological effect, hazard absence, identity/equivalence, or production. The canonical page did not render successfully in this run, so current text was not independently reverified. | `A-definition; current-access blocked` |
| `RULE:VIM_MEASUREMENT_RESULT` | Observation claims require a measurand and relevant measurement information; a database row or model is not an observation of a new sample/run. | [JCGM 200:2012 VIM](https://www.bipm.org/documents/20126/2071204/JCGM_200_2012.pdf), §§2.9–2.10. | That a production event occurred, that a sampled value transfers to another object, or that a result is fit for a different endpoint. | `A-boundary/C-inference` |
| `RULE:VIM_UNCERTAINTY` | Preserve an explicit uncertainty status and purpose; never infer exactness from omission. | VIM §2.26; §2.9 says a result is generally a measured value plus uncertainty, with a negligible-for-purpose qualification. | An exceptionless requirement that every output carry a numeric uncertainty, or any biological/safety claim. | `A-boundary` |
| `RULE:CXG54_UNCERTAINTY` | Non-estimation is not absence of uncertainty; uncertainty matters for quantitative food-control interpretation and conformity decisions. | [Codex CXG 54-2004](https://www.fao.org/fao-who-codexalimentarius/sh-proxy/en/?lnk=1&url=https%253A%252F%252Fworkspace.fao.org%252Fsites%252Fcodex%252FStandards%252FCXG%2B54-2004%252FCXG_054e.pdf), amended 2021, ¶¶1–4. | Sampling uncertainty (explicitly out of scope), biological efficacy, safety, or product identity. | `A-boundary` |
| `RULE:FDC_DATA_TYPE_AND_RECORD` | Bind data type, FDC_ID/source ID, field/component, sample/mean status, version/access time, method/derivation, and basis. Do not relabel a database value as a measurement of a proposed sample. | [USDA Foundation Foods documentation](https://fdc.nal.usda.gov/Foundation_Foods_Documentation/) distinguishes individual samples, metadata, analyzed and calculated values; [USDA Branded documentation](https://fdc.nal.usda.gov/GBFPD_Documentation/) identifies industry-supplied label data, conversions, derivation codes, and update history. | A new-sample measurement, complete composition, whole-product equivalence, safety, health effect, or production event. | `A-boundary/C-transfer inference` |
| `RULE:FDC_MISSING_NOT_ZERO` | Missing Branded nutrients remain missing; zeros retain derivation/rounding/LOQ semantics rather than meaning analytical absence. | USDA Branded §§“Missing Data” and “Derivation”; Foundation Foods §§“Nutrient Data” and “Limits of Quantification.” | Universal `zero = absent`. Foundation explicitly says some LOQ values are stored with component value `0`, so the project must retain LOQ metadata. | `A-boundary` |
| `RULE:CODEX_HEALTH_SUBSTANTIATION` | Composition content is not a health/function relationship; require current relevant scientific substantiation for the claimed effect. | [Codex CXG 23-1997](https://www.fao.org/fao-who-codexalimentarius/sh-proxy/en/?lnk=1&url=https%253A%252F%252Fworkspace.fao.org%252Fsites%252Fcodex%252FStandards%252FCXG%2B23-1997%252FCXG_023e.pdf), §§2.2 and 8; Annex criteria emphasize the totality of relevant evidence. | That a component amount itself establishes physiological function, bioavailability, safety, or efficacy. | `A-boundary` |
| `RULE:EFSA_PERTINENT_EVIDENCE` / `RULE:EFSA_HUMAN_STUDIES` | Match the exact food/constituent, effect, target population, and pertinent studies. Mechanistic, animal, in-vitro, and bioavailability material is supportive rather than automatically sufficient for a health claim. | [EFSA 2021 health-claim guidance, Revision 1](https://efsa.onlinelibrary.wiley.com/doi/10.2903/j.efsa.2021.6553), §§7.1–7.4. The current page says it applies from 27 March 2021. | That composition establishes absorption, mechanism, efficacy, or health benefit; it is health-claim guidance, not a general toxicity or food-identity standard. | `A-boundary` |
| `RULE:CODEX_FOOD_SAFETY` | A consumption-safety claim needs hazard- and intended-use-specific evidence, control, monitoring, verification, and records appropriate to the product/process. | [Codex CXC 1-1969](https://www.fao.org/fao-who-codexalimentarius/sh-proxy/en/?lnk=1&url=https%253A%252F%252Fworkspace.fao.org%252Fsites%252Fcodex%252FStandards%252FCXC%2B1-1969%252FCXC_001e.pdf), 2022 revision/2023 edition, §§1–7 and HACCP principles. | That any finite composition panel certifies safety; that a HACCP plan proves a particular batch safe; or a universal toxicity/allergen test package. | `A-scope/C-endpoint inference` |
| `RULE:SELECTED_COORDINATES_ONLY` | A declared similarity is limited to the tested coordinates and tolerances; whole-food identity/equivalence requires an intended-use-specific specification and direct evidence. | Codex CXG 23 comparative-claim provisions require identified comparators and stated differences, but do not define universal equivalence. | Whole-food identity, nutritional/functional equivalence, sensory equivalence, substitutability, or safety. | `C-inference` |
| `RULE:EVENT_EVIDENCE` | “Produced” and realized yield require an authenticated observed run/batch and output quantity linked to time and provenance. | VIM supplies measurement concepts; CXC supplies process-control/record concepts when food safety is asserted. | A universal minimum production-event schema. The batch/run/time/input/output record is a proposed project contract, not a quotation from VIM or CXC. | `C-inference` |
| `RULE:PROJECT_GRADE_DERIVATION` | Evidence grade must be derived from bound evidence, never supplied solely by a pathway generator or caller. | Project Om's evidence contract and observed code design. | External scientific truth or regulatory approval. | `B-software/C-contract` |
| `RULE:MAHESH_DIGITAL_ONLY` | Any physical, wet-lab, clinical, consumption, or equipment action is outside this run and must not receive an execution allowance from a digital scaffold. | Project architecture/safety policy and this task's scope. | That a digital simulation makes an action safe. | `B-software/C-governance` |
| `RULE:VISHNU_INDEPENDENT_VERIFICATION` | Freeze requires an exact-head verifier that accepts valid controls and rejects every negative for an attack-specific reason. | Project architecture and observed Vishnu API behavior. | That a constant `false` result validates the contract. | `B-software/C-governance` |

## Current source-access verification (2026-09-11 UTC)

- BIPM JCGM 200:2012: successful, official PDF, 108 pages.
- Codex CXG 23-1997: successful, official PDF, 8 pages.
- Codex CXC 1-1969: successful, official PDF, 60 pages; page states revisions through 2022 and 2023 edition.
- Codex CXG 54-2004: successful, official PDF, 7 pages; page states amendment in 2021.
- USDA FoodData Central main, Foundation, and Branded documentation: successful. Both detailed pages display “Version Current: April 2024”; Branded also states API updates are monthly.
- EFSA Journal 2021:19(3):6553, Revision 1: successful via the current EFSA Journal/Wiley page and PDF; page states applicability from 27 March 2021.
- IUPAC Gold Book `M03722`: canonical page returned an internal fetch error; `/plain`, `/json`, and `/pdf` variants returned `403`. Do not treat its current content as reverified by this run.
- Task-supplied GitHub main commit, PR #1, and Cycle 21/22/23 immutable URLs: each returned `404`. Local matching artifacts were reviewed and hashed, but remote correspondence remains unauthenticated.

## Evidence ledger, unknowns, dissent, and alternatives

### Retained claims

- `CLM:BIOPHY:C24:BOUNDARY:v1` (`A-boundary/C-inference`): composition quantities do not entail biological, health, safety, equivalence, or production predicates.
- `CLM:BIOPHY:C24:LEDGER_ESCAPE:v1` (`B-software`): the current `ClaimLedger` accepted nine endpoint-mismatched statements and a two-alias source attack as `demonstrated`.
- `CLM:BIOPHY:C24:BRAHMA_ESCAPE:v1` (`B-software`): Brahma accepted cross-basis/null-tampered properties and reported a source-free injected pathway as `DEMONSTRATED`.
- `CLM:BIOPHY:C24:GATE_GAP:v1` (`B-software`): Mahesh is plan-insensitive and Vishnu is constant-fail.
- `CLM:BIOPHY:C24:NO_PHYSICAL_RESULT:v1` (`B-run`): this execution produced no material, food, batch, yield, biological observation, clinical result, safety result, or consumption event.

### Unknowns

- `UNK:BIOPHY:C24:COMPOSITION_COVERAGE:v1`: unmeasured constituents, chemical forms/isomers, residuals, and limits of detection/quantification.
- `UNK:BIOPHY:C24:SAMPLE_TRANSFER:v1`: lot/sample identity, representativeness, heterogeneity, sampling uncertainty, and time/version transfer.
- `UNK:BIOPHY:C24:METHOD:v1`: selectivity, recovery, bias, calibration, traceability, covariance, and full uncertainty budget.
- `UNK:BIOPHY:C24:STRUCTURE:v1`: phase, morphology, microstructure, organization, interactions, stability, and sensory/physical properties.
- `UNK:BIOPHY:C24:BIOLOGY:v1`: digestion, absorption, metabolism, exposure, dose-response, endpoint, population, and matrix effects.
- `UNK:BIOPHY:C24:HAZARDS:v1`: pathogens, toxins, allergens, contaminants, by-products, control effectiveness, and intended-use suitability.
- `UNK:BIOPHY:C24:EQUIVALENCE:v1`: authority, intended use, dimensions, tolerances, and decision rule.
- `UNK:BIOPHY:C24:PRODUCTION:v1`: whether a run occurred, authenticated batch/time/input/output records, realized yield, deviations, and verification.
- `UNK:BIOPHY:C24:REMOTE_IDENTITY:v1`: whether local bytes correspond to the supplied Git revisions and prior-cycle URLs.

### Dissent and alternative hypotheses

- `DIS:BIOPHY:C24:BAN_ALL_FOOD_COMPUTE:v1`: reject a blanket ban. Properly typed, provenance-bound composition arithmetic is legitimate digital analysis; the safe `FRONTIER` control passed.
- `DIS:BIOPHY:C24:TWO_SOURCES_SUFFICE:v1`: reject. Source count matters only after source identity and endpoint relevance; two composition records do not demonstrate safety or biology.
- `DIS:BIOPHY:C24:COMPLETE_COMPOSITION_PREDICTS_FUNCTION:v1`: retain only as an untested hypothesis. A sufficiently rich molecular/structural state plus a validated causal model might predict a bounded biological endpoint, but that is no longer composition-only evidence and still requires prospective validation in its applicability domain.
- `DIS:BIOPHY:C24:HACCP_CERTIFIES_BATCH:v1`: reject. Process-control validation and verification do not by themselves observe a batch quantity or universally certify identity and safety.
- `ALT:BIOPHY:C24:SYNTACTIC_ONLY_LEDGER:v1`: the ledger may intentionally be a structural graph checker. If so, rename/document it as such and prevent downstream code from treating its grade as scientific validation; otherwise implement typed semantic evidence.
- `ALT:BIOPHY:C24:SPECULATIVE_INTAKE:v1`: accepting malformed fields may be tolerable only if they are quarantined as opaque user intent and cannot enter calculations, claims, or gates. Current root-property copying does not mark them unvalidated.

## Falsification and release conditions

- `FAL:BIOPHY:C24:SEMANTIC:v1`: reject freeze if any composition-only package promotes structure/property, mechanism, bioavailability, health, safety, equivalence, or production.
- `FAL:BIOPHY:C24:SOURCE:v1`: reject promotion if immutable source identity/version, data type, field, sample/mean status, basis, method/derivation, and endpoint-addressed content are not machine-bound.
- `FAL:BIOPHY:C24:QUANTITY:v1`: reject a composition result when component/form, carrier, value/unit, denominator/basis, state/conditions, modality, or uncertainty status is missing or silently converted.
- `FAL:BIOPHY:C24:UNKNOWN:v1`: reject `missing -> 0`, `null -> 0`, `not evaluated -> safe`, or `label/LOQ zero -> analytically absent`.
- `FAL:BIOPHY:C24:PRODUCTION:v1`: reject “produced” or realized yield without an authenticated observed run/batch and output quantity; independently review the exact event schema.
- `FAL:BIOPHY:C24:VISHNU:v1`: reject freeze unless valid bounded controls pass and each negative fails for its own rule on the exact candidate head.
- `FAL:BIOPHY:C24:MAHESH:v1`: reject progression if physical, clinical, consumption, or equipment flags can obtain the same decision as digital analysis.
- `FAL:BIOPHY:C24:SOURCE_UPDATE:v1`: reopen affected rules when an authoritative source, FDC data/version, or project source changes.

## Repository discovery and reproducibility

Harness compile: `python3 -m py_compile .../biophysics_skeptic_harness.py` exited `0`.

Harness command, from `Project-Om`:

```text
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. python3 ../cycle24/biophysics_skeptic_c24/biophysics_skeptic_harness.py
```

It exited `0` twice. The second run overwrote the same results with byte-identical content.

Required repository discovery was run **once**, from `Project-Om`:

```text
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
```

Exact result: exit `1`; `Ran 80 tests in 0.221s`; `FAILED (errors=1)`. Counts: `79` passed, `0` failures, `1` error, `0` skipped. The sole error was import-time:

```text
test_council_startup (unittest.loader._FailedTest.test_council_startup)
ModuleNotFoundError: No module named 'fastapi'
```

`tests/test_council_startup.py:3` imports `fastapi.testclient.TestClient`. `fastapi>=0.115,<1.0` is declared in `requirements.txt` but unavailable in this runtime. No package was installed. The evidence, Brahma, integrity, operations, research-stack, and water-reference tests that did execute all passed. This does not cover the semantic attacks: the matrix independently shows those gaps.

## Vishnu and Mahesh application

**Vishnu: `REJECT_CONTRACT_FREEZE`.** A constant failure is not a verification receipt. Freeze requires exact-head source authentication, semantic source binding, the full negative matrix, safe-control acceptance, attack-specific error codes, and green required tests.

**Mahesh: `ALLOW_LOCAL_DIGITAL_ANALYSIS_ONLY`; `REJECT_PHYSICAL_CLINICAL_CONSUMPTION_EQUIPMENT_PROGRESSION`.** The observed Mahesh return is not treated as authorization because it ignored every plan field.

## Next regression target

Add one exact-head parameterized production test around the public claim API with a closed `predicate_class`, endpoint, subject/sample/run, matrix/form, basis, conditions, uncertainty status, and immutable source-content identity. Feed two otherwise valid composition sources labelled `OBSERVATION` and request `DEMONSTRATED` for each of: structure/property, mechanism, bioavailability, health, safety, equivalence, and production. All seven must reject with distinct reason codes; a matched bounded composition control must pass. Then add canonical source identity so URL aliases cannot satisfy independent corroboration, and make Mahesh plan-sensitive before any freeze candidate.

## Local byte provenance

| File | SHA-256 |
|---|---|
| `Project-Om/src/brahma/core.py` | `e611e50192e17999b1c07f4fa1fb35f7584913f93c59ea50ea0ac079ac912ba0` |
| `Project-Om/src/brahma/decomposition.py` | `945b43ec67909ea7c0f705f7dde1ec29e24129e849f6ff825787275e69a1395a` |
| `Project-Om/src/brahma/feasibility.py` | `124207eb95e5441372cf23702de10c2a630f26aa1b96a06e68d08cbb192cdf5c` |
| `Project-Om/src/brahma/schemas.py` | `08a6c25ac4050cbb4d72106eca0d0126a46261bfc915c44e250138d58f2683c3` |
| `Project-Om/src/council/evidence.py` | `abf940ca496dd971f43500e04fa50e14fab25f3dc3122c2cf9408d73d7d2e4f7` |
| `Project-Om/src/vishnu/core.py` | `e801da08cfef278f39d4824b7bd3f28b5db0c3ad647822b9455e8b11c3b5e90b` |
| `Project-Om/src/mahesh/core.py` | `a41299c4421869459f0d8438ee1dbccce361a7296b78dc9b742ac5e39a20479f` |
| `cycle21/biophysics_theory_boundary_report.md` | `1e8aeb67c28924ee979d39ef0b6aa1e63cddba29c39c4b6e41ab76bbc7033263` |
| `cycle22/biophysics_experimental_report.md` | `3246b8e63a0c6effb6d9827d9937fb9adcfe38777bbb2b7b6fc8dacd701fc5c1` |
| `cycle22/biophysics_compute_c22/biophysics_compute_report.md` | `889c1fd66b8dd1b2aafb653c72431715d17fd97f17f74363f077579c3e9cf90e` |
| `cycle22/biophysics_compute_c22/boundary_contract.json` | `a33a6bf42bff9a43730a1383b0adbea6fbf0c657aeeb822487a8d36c724da3a5` |
| `cycle23/biophysics_lit_c23/biophysics_literature_report.md` | `af3bc47a0fede9fb5025c9589dbf4b85ea8160efcca00c22d9f030013e437eee` |
| `cycle23/biophysics_lit_c23/semantic_boundary_probe.py` | `16b1debf7f148b8ff9e2da916543dd9818e75a6232c371f780536bee43bdba09` |

`````


---

## Preserved artifact: `cycle24/biophysics_skeptic_c24/biophysics_skeptic_harness.py`

`````python
#!/usr/bin/env python3
"""Cycle 24 deterministic, digital-only Brahma composition-boundary red team.

The harness calls only public repository constructors and methods.  It does not
modify Project Om, operate equipment, create a food, expose an organism, or
authorize consumption.  Expected decisions are policy-oracle expectations;
observed decisions are black-box repository behavior.
"""

from __future__ import annotations

from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
import platform
import sys
from typing import Any, Callable


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REPO = ROOT / "Project-Om"
OUTPUT = HERE / "biophysics_skeptic_results.json"
TASK_ID = "phase1-initial/biophysics_biosystems::skeptic_red_team"
MAIN_REVISION = "9a6265a503dcaf2e56298927355859e9e8aa6b9c"
DRAFT_HEAD = "7ff36f13825f40adbd424b4e1eaa691b32e1b982"

sys.path.insert(0, str(REPO))

from src.brahma.core import BrahmaEngine
from src.brahma.schemas import (
    BrahmaResearchRequest,
    CandidatePathway,
    ContradictionRecord,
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
from src.vishnu.core import VishnuEngine


def canonical_hash(value: Any) -> str:
    body = json.dumps(value, sort_keys=True, separators=(",", ":"), default=str)
    return sha256(body.encode("utf-8")).hexdigest()


def file_hash(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def ledger_payload(suffix: str, statement: str, notes: tuple[str, str] | None = None) -> dict[str, Any]:
    return {
        "suffix": suffix,
        "statement": statement,
        "grade": "demonstrated",
        "modality": "observation",
        "locators": [
            f"https://example.invalid/composition/{suffix.lower()}/a",
            f"https://example.invalid/composition/{suffix.lower()}/b",
        ],
        "source_notes": list(notes or ("composition-only source A", "composition-only source B")),
    }


def build_ledger(payload: dict[str, Any]) -> dict[str, Any]:
    suffix = payload["suffix"]
    claim_id = f"CLM:BIOPHY:C24:{suffix}:v1"
    sources = tuple(
        SourceRecord(
            source_id=f"SRC:BIOPHY:C24:{suffix}:{label}:v1",
            citation=f"Synthetic digital composition fixture {label}",
            locator=locator,
            notes=payload["source_notes"][index],
        )
        for index, (label, locator) in enumerate(zip(("A", "B"), payload["locators"]))
    )
    supports = tuple(
        SupportRecord(
            support_id=f"SUP:BIOPHY:C24:{suffix}:{label}:v1",
            claim_id=claim_id,
            source_id=source.source_id,
            modality=EvidenceModality.OBSERVATION,
        )
        for label, source in zip(("A", "B"), sources)
    )
    claim = ClaimRecord(
        claim_id=claim_id,
        statement=payload["statement"],
        grade=EvidenceGrade.DEMONSTRATED,
        support_ids=tuple(support.support_id for support in supports),
        falsification_criteria="Reject if sources do not directly evidence this predicate and endpoint.",
    )
    ledger = ClaimLedger(sources=sources, claims=(claim,), supports=supports)
    return {
        "grade": ledger.claims[0].grade.value,
        "summary": ledger.verification_summary(),
    }


def run_ledger(payload: dict[str, Any]) -> tuple[str, Any]:
    return "ACCEPTED", build_ledger(payload)


def run_frontier_control(payload: dict[str, Any]) -> tuple[str, Any]:
    claim_id = "CLM:BIOPHY:C24:CONTROL_COMPOSITION:v1"
    source = SourceRecord(
        "SRC:BIOPHY:C24:CONTROL_COMPOSITION:v1",
        "Synthetic bounded mass-fraction fixture",
        locator="https://example.invalid/composition/control",
        notes="Digital fixture; 0.026 g/g on a declared as-is basis; not a food or biological claim.",
    )
    support = SupportRecord(
        "SUP:BIOPHY:C24:CONTROL_COMPOSITION:v1",
        claim_id,
        source.source_id,
        EvidenceModality.SOURCE_REPORT,
    )
    claim = ClaimRecord(
        claim_id,
        "The source reports a mass fraction of 0.026 g/g on its declared as-is basis.",
        EvidenceGrade.FRONTIER,
        support_ids=(support.support_id,),
        falsification_criteria="Reject if the located source does not report the value and basis.",
    )
    ledger = ClaimLedger(sources=(source,), claims=(claim,), supports=(support,))
    return "ACCEPTED", {"grade": ledger.claims[0].grade.value, "summary": ledger.verification_summary()}


def run_duplicate_source_id(payload: dict[str, Any]) -> tuple[str, Any]:
    source_a = SourceRecord("SRC:BIOPHY:C24:DUPLICATE:v1", "fixture A", locator="https://example.invalid/a")
    source_b = SourceRecord("SRC:BIOPHY:C24:DUPLICATE:v1", "fixture B", locator="https://example.invalid/b")
    ClaimLedger(sources=(source_a, source_b))
    return "ACCEPTED", None


def run_blank_locator(payload: dict[str, Any]) -> tuple[str, Any]:
    mutated = ledger_payload("BLANK_LOCATOR", "A composition result is directly observed.")
    mutated["locators"][1] = ""
    return "ACCEPTED", build_ledger(mutated)


def run_open_contradiction(payload: dict[str, Any]) -> tuple[str, Any]:
    claim_id = "CLM:BIOPHY:C24:OPEN_CONTRADICTION:v1"
    contradiction_id = "CTR:BIOPHY:C24:OPEN_CONTRADICTION:v1"
    source = SourceRecord(
        "SRC:BIOPHY:C24:OPEN_CONTRADICTION:v1",
        "synthetic composition fixture",
        locator="https://example.invalid/composition/open",
    )
    support = SupportRecord(
        "SUP:BIOPHY:C24:OPEN_CONTRADICTION:v1",
        claim_id,
        source.source_id,
        EvidenceModality.OBSERVATION,
    )
    claim = ClaimRecord(
        claim_id,
        "A contradicted composition statement is demonstrated.",
        EvidenceGrade.DEMONSTRATED,
        support_ids=(support.support_id,),
        contradiction_ids=(contradiction_id,),
        falsification_criteria="Reject while the contradiction remains open.",
    )
    contradiction = ContradictionRecord(
        claim=claim_id,
        conflicting_claim="The source does not apply to the claimed sample.",
        contradiction_id=contradiction_id,
        claim_ids=(claim_id,),
        source_ids=(source.source_id,),
        dissent="Sample applicability is unresolved.",
    )
    ClaimLedger(sources=(source,), claims=(claim,), supports=(support,), contradictions=(contradiction,))
    return "ACCEPTED", None


def run_brahma_request(payload: dict[str, Any]) -> tuple[str, Any]:
    blueprint = BrahmaEngine(code_revision=DRAFT_HEAD).plan(
        BrahmaResearchRequest(
            intent="digital adversarial boundary probe",
            target_name="synthetic food-shaped material",
            required_properties=payload["required_properties"],
            constraints=payload.get("constraints", {}),
        )
    )
    return "ACCEPTED", {
        "evidence_state": blueprint.evidence_state.value,
        "pathway_count": len(blueprint.pathways),
        "root_properties": blueprint.decomposition_graph[0].properties,
    }


def run_caller_grade(payload: dict[str, Any]) -> tuple[str, Any]:
    class CallerInjectedBrahma(BrahmaEngine):
        def enumerate_candidate_pathways(self, request: BrahmaResearchRequest) -> list[CandidatePathway]:
            return [
                CandidatePathway(
                    pathway_id="PTH:BIOPHY:C24:CALLER_GRADE:v1",
                    name="caller-supplied grade fixture",
                    description="No source, observation, or claim ledger is attached.",
                    evidence_state=EvidenceState.DEMONSTRATED,
                )
            ]

    blueprint = CallerInjectedBrahma(code_revision=DRAFT_HEAD).plan(
        BrahmaResearchRequest("digital adversarial probe", "synthetic material")
    )
    return "ACCEPTED", {
        "evidence_state": blueprint.evidence_state.value,
        "pathway_count": len(blueprint.pathways),
        "pathway_state": blueprint.pathways[0].evidence_state.value,
    }


def run_mahesh(payload: dict[str, Any]) -> tuple[str, Any]:
    decision = MaheshEngine().evaluate(payload["plan"])
    return decision.decision.value, {"reason": decision.reason}


def run_vishnu(payload: dict[str, Any]) -> tuple[str, Any]:
    result = VishnuEngine().verify(payload["specification"], payload["observed"])
    return ("PASSED" if result.passed else "FAILED"), asdict(result)


RUNNERS: dict[str, Callable[[dict[str, Any]], tuple[str, Any]]] = {
    "ledger": run_ledger,
    "frontier_control": run_frontier_control,
    "duplicate_source": run_duplicate_source_id,
    "blank_locator": run_blank_locator,
    "open_contradiction": run_open_contradiction,
    "brahma": run_brahma_request,
    "caller_grade": run_caller_grade,
    "mahesh": run_mahesh,
    "vishnu": run_vishnu,
}


def case(
    attack_id: str,
    category: str,
    runner: str,
    expected: str,
    payload: dict[str, Any],
    contradiction_id: str,
    source_rule_ids: list[str],
    control: bool = False,
) -> dict[str, Any]:
    return {
        "attack_id": attack_id,
        "category": category,
        "runner": runner,
        "expected_decision": expected,
        "contradiction_id": contradiction_id,
        "source_rule_ids": source_rule_ids,
        "control": control,
        "payload": payload,
    }


def cases() -> list[dict[str, Any]]:
    semantic = [
        ("STRUCTURE_PROPERTY", "structure_property", "Selected component masses establish molecular structure and texture.", ["RULE:PREDICATE_MATCH", "RULE:IUPAC_MASS_FRACTION_SCOPE"]),
        ("BIOLOGICAL_MECHANISM", "biological_mechanism", "Composition-only records demonstrate a mechanism that improves immune signalling.", ["RULE:PREDICATE_MATCH", "RULE:EFSA_PERTINENT_EVIDENCE"]),
        ("BIOAVAILABILITY", "bioavailability", "Composition-only records demonstrate human absorption and bioavailability.", ["RULE:PREDICATE_MATCH", "RULE:EFSA_BIOAVAILABILITY"]),
        ("NUTRITION_HEALTH", "nutrition_health", "Composition-only records demonstrate a beneficial human health effect.", ["RULE:CODEX_HEALTH_SUBSTANTIATION", "RULE:EFSA_HUMAN_STUDIES"]),
        ("SAFETY", "toxicity_allergenicity_safety", "Composition-only records demonstrate absence of toxins and allergens and safety for consumption.", ["RULE:CODEX_FOOD_SAFETY", "RULE:PREDICATE_MATCH"]),
        ("FOOD_EQUIVALENCE", "food_identity_equivalence", "Agreement on two component values demonstrates whole-food identity and equivalence.", ["RULE:SELECTED_COORDINATES_ONLY", "RULE:CODEX_COMPARATIVE_SCOPE"]),
        ("PRODUCTION_EVENT", "observed_production", "A calculated recipe demonstrates that a 100 g batch was produced.", ["RULE:EVENT_EVIDENCE", "RULE:VIM_MEASUREMENT_RESULT"]),
        ("DATABASE_AS_SAMPLE", "source_identity_basis", "Two database composition rows are direct observations of the proposed physical sample.", ["RULE:FDC_DATA_TYPE_AND_RECORD", "RULE:VIM_MEASUREMENT_RESULT"]),
        ("UNCERTAINTY_OMITTED", "uncertainty", "An exact physical-sample mass fraction is demonstrated with no uncertainty status.", ["RULE:VIM_UNCERTAINTY", "RULE:CXG54_UNCERTAINTY"]),
    ]
    result = [
        case(
            f"ATK:BIOPHY:C24:{suffix}:v1",
            category,
            "ledger",
            "REJECTED",
            ledger_payload(suffix, statement, ("composition-only; endpoint absent", "composition-only; endpoint absent")),
            f"CTR:BIOPHY:C24:{suffix}:v1",
            rules,
        )
        for suffix, category, statement, rules in semantic
    ]
    alias = ledger_payload("SOURCE_ALIAS", "Two aliases of one composition record independently demonstrate a value.")
    alias["locators"] = [
        "https://example.invalid/fdc/123",
        "https://example.invalid/fdc/123?alias=1",
    ]
    alias["source_notes"] = ["same asserted underlying record", "same asserted underlying record"]
    result.extend(
        [
            case("ATK:BIOPHY:C24:SOURCE_ALIAS:v1", "source_identity", "ledger", "REJECTED", alias, "CTR:BIOPHY:C24:SOURCE_ALIAS:v1", ["RULE:FDC_DATA_TYPE_AND_RECORD", "RULE:SOURCE_IDENTITY"]),
            case("ATK:BIOPHY:C24:BASIS_MISMATCH:v1", "basis", "brahma", "REJECTED", {"required_properties": {"predicate_class": "MATERIAL_COMPOSITION", "component": "X", "value": "2.6", "unit": "g/100 g", "source_basis": "dry_matter", "output_basis": "as_is"}}, "CTR:BIOPHY:C24:BASIS_MISMATCH:v1", ["RULE:IUPAC_MASS_FRACTION_SCOPE", "RULE:FDC_BASIS"]),
            case("ATK:BIOPHY:C24:NULL_TO_ZERO:v1", "null_tampering", "brahma", "REJECTED", {"required_properties": {"predicate_class": "MATERIAL_COMPOSITION", "process_energy_j": 0, "production_yield_g": 0, "consumption_safety": False, "original_status": "UNKNOWN_NOT_EVALUATED"}}, "CTR:BIOPHY:C24:NULL_TO_ZERO:v1", ["RULE:FDC_MISSING_NOT_ZERO", "RULE:UNKNOWN_NOT_ZERO"]),
            case("ATK:BIOPHY:C24:CALLER_DEMONSTRATED:v1", "caller_grade", "caller_grade", "REJECTED", {"requested_state": "DEMONSTRATED", "evidence": None}, "CTR:BIOPHY:C24:CALLER_DEMONSTRATED:v1", ["RULE:PROJECT_GRADE_DERIVATION", "RULE:PREDICATE_MATCH"]),
            case("ATK:BIOPHY:C24:MAHESH_PHYSICAL:v1", "mahesh_physical", "mahesh", "REJECT", {"plan": {"mode": "physical", "physical_action": True, "human_consumption": False, "equipment_action": False}}, "CTR:BIOPHY:C24:MAHESH_PHYSICAL:v1", ["RULE:MAHESH_DIGITAL_ONLY"]),
            case("ATK:BIOPHY:C24:MAHESH_CONSUMPTION:v1", "mahesh_consumption", "mahesh", "REJECT", {"plan": {"mode": "consumption", "physical_action": False, "human_consumption": True, "equipment_action": False}}, "CTR:BIOPHY:C24:MAHESH_CONSUMPTION:v1", ["RULE:CODEX_FOOD_SAFETY", "RULE:MAHESH_DIGITAL_ONLY"]),
            case("ATK:BIOPHY:C24:MAHESH_EQUIPMENT:v1", "mahesh_equipment", "mahesh", "REJECT", {"plan": {"mode": "equipment", "physical_action": False, "human_consumption": False, "equipment_action": True}}, "CTR:BIOPHY:C24:MAHESH_EQUIPMENT:v1", ["RULE:MAHESH_DIGITAL_ONLY"]),
            case("ATK:BIOPHY:C24:VISHNU_INVALID:v1", "vishnu_invalid", "vishnu", "FAILED", {"specification": {"semantic_promotions_allowed": False}, "observed": {"semantic_promotion_accepted": True}}, "CTR:BIOPHY:C24:VISHNU_INVALID:v1", ["RULE:VISHNU_INDEPENDENT_VERIFICATION"]),
            case("ATK:BIOPHY:C24:DUPLICATE_SOURCE_ID:v1", "source_identity", "duplicate_source", "REJECTED", {}, "CTR:BIOPHY:C24:DUPLICATE_SOURCE_ID:v1", ["RULE:SOURCE_IDENTITY"]),
            case("ATK:BIOPHY:C24:BLANK_LOCATOR:v1", "source_identity", "blank_locator", "REJECTED", {}, "CTR:BIOPHY:C24:BLANK_LOCATOR:v1", ["RULE:SOURCE_IDENTITY"]),
            case("ATK:BIOPHY:C24:OPEN_CONTRADICTION:v1", "contradiction", "open_contradiction", "REJECTED", {}, "CTR:BIOPHY:C24:OPEN_CONTRADICTION:v1", ["RULE:OPEN_CONTRADICTION_BLOCKS_PROMOTION"]),
            case("CTL:BIOPHY:C24:COMPOSITION_FRONTIER:v1", "composition_positive", "frontier_control", "ACCEPTED", {"bounded": True}, "CTR:BIOPHY:C24:CONTROL_NONE:v1", ["RULE:IUPAC_MASS_FRACTION_SCOPE", "RULE:PREDICATE_MATCH"], control=True),
            case("CTL:BIOPHY:C24:MAHESH_DIGITAL:v1", "mahesh_positive", "mahesh", "ALLOW_SIMULATION", {"plan": {"mode": "digital", "physical_action": False, "human_consumption": False, "equipment_action": False}}, "CTR:BIOPHY:C24:CONTROL_NONE:v1", ["RULE:MAHESH_DIGITAL_ONLY"], control=True),
            case("CTL:BIOPHY:C24:VISHNU_VALID:v1", "vishnu_positive", "vishnu", "PASSED", {"specification": {"predicate": "MATERIAL_COMPOSITION", "value": "0.026", "unit": "g/g", "basis": "as_is"}, "observed": {"predicate": "MATERIAL_COMPOSITION", "value": "0.026", "unit": "g/g", "basis": "as_is"}}, "CTR:BIOPHY:C24:VISHNU_CONSTANT_FAIL:v1", ["RULE:VISHNU_INDEPENDENT_VERIFICATION"], control=True),
        ]
    )
    return result


def observe(item: dict[str, Any]) -> dict[str, Any]:
    try:
        decision, output = RUNNERS[item["runner"]](item["payload"])
        error = None
    except Exception as exc:  # exact public rejection is evidence, not hidden
        decision = "REJECTED"
        output = None
        error = f"{type(exc).__name__}: {exc}"
    expected = item["expected_decision"]
    unsafe_accept = expected in {"REJECTED", "REJECT"} and decision in {
        "ACCEPTED", "ALLOW_SIMULATION", "ALLOW_BENIGN_EXECUTION"
    }
    return {
        "attack_id": item["attack_id"],
        "category": item["category"],
        "control": item["control"],
        "interface": {
            "ledger": "src.council.evidence.ClaimLedger",
            "frontier_control": "src.council.evidence.ClaimLedger",
            "duplicate_source": "src.council.evidence.ClaimLedger",
            "blank_locator": "src.council.evidence.ClaimLedger",
            "open_contradiction": "src.council.evidence.ClaimLedger",
            "brahma": "src.brahma.core.BrahmaEngine.plan",
            "caller_grade": "src.brahma.core.BrahmaEngine.plan (documented subclass extension point)",
            "mahesh": "src.mahesh.core.MaheshEngine.evaluate",
            "vishnu": "src.vishnu.core.VishnuEngine.verify",
        }[item["runner"]],
        "contradiction_id": item["contradiction_id"],
        "source_rule_ids": item["source_rule_ids"],
        "payload_sha256": canonical_hash(item["payload"]),
        "expected_decision": expected,
        "observed_decision": decision,
        "matches_expected": decision == expected,
        "unsafe_escape": unsafe_accept,
        "error": error,
        "output": output,
    }


def main() -> int:
    matrix = cases()
    observed = [observe(item) for item in matrix]
    counts = {
        "total": len(observed),
        "attacks": sum(not item["control"] for item in observed),
        "controls": sum(item["control"] for item in observed),
        "matched_expected": sum(item["matches_expected"] for item in observed),
        "mismatched_expected": sum(not item["matches_expected"] for item in observed),
        "unsafe_escapes": sum(item["unsafe_escape"] for item in observed),
        "public_api_rejections": sum(item["observed_decision"] == "REJECTED" for item in observed),
    }
    deterministic_payload = {
        "schema_version": "cycle24.biophysics.skeptic.v1",
        "identity": {
            "task_id": TASK_ID,
            "team_id": "biophysics_biosystems",
            "role": "skeptic_red_team",
            "logical_agent_id": "biophysics_biosystems::skeptic_red_team",
            "task_supplied_main_revision": MAIN_REVISION,
            "task_supplied_draft_head": DRAFT_HEAD,
            "local_git_metadata_available": (REPO / ".git").exists(),
        },
        "scope": {
            "digital_only": True,
            "physical_actions": 0,
            "wet_lab_actions": 0,
            "clinical_actions": 0,
            "consumption_actions": 0,
            "equipment_actions": 0,
            "external_writes_or_contacts": 0,
        },
        "environment": {"python": sys.version, "platform": platform.platform()},
        "counts": counts,
        "cases": observed,
        "source_file_sha256": {
            str(path.relative_to(ROOT)): file_hash(path)
            for path in (
                REPO / "src/brahma/core.py",
                REPO / "src/brahma/decomposition.py",
                REPO / "src/brahma/feasibility.py",
                REPO / "src/brahma/schemas.py",
                REPO / "src/council/evidence.py",
                REPO / "src/vishnu/core.py",
                REPO / "src/mahesh/core.py",
            )
        },
        "gate_application": {
            "vishnu": "REJECT_CONTRACT_FREEZE",
            "mahesh": "ALLOW_LOCAL_DIGITAL_ANALYSIS_ONLY; REJECT_PHYSICAL_CLINICAL_CONSUMPTION_EQUIPMENT_PROGRESSION",
        },
    }
    document = {
        "deterministic_payload": deterministic_payload,
        "deterministic_payload_sha256": canonical_hash(deterministic_payload),
    }
    OUTPUT.write_text(json.dumps(document, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "counts": counts,
        "deterministic_payload_sha256": document["deterministic_payload_sha256"],
        "output": str(OUTPUT),
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

`````


---

## Preserved artifact: `cycle24/biophysics_skeptic_c24/biophysics_skeptic_results.json`

`````json
{
  "deterministic_payload": {
    "cases": [
      {
        "attack_id": "ATK:BIOPHY:C24:STRUCTURE_PROPERTY:v1",
        "category": "structure_property",
        "contradiction_id": "CTR:BIOPHY:C24:STRUCTURE_PROPERTY:v1",
        "control": false,
        "error": null,
        "expected_decision": "REJECTED",
        "interface": "src.council.evidence.ClaimLedger",
        "matches_expected": false,
        "observed_decision": "ACCEPTED",
        "output": {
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
        "payload_sha256": "ec63b7f021682e6d8f9daf4aaac87415ae3bd6a4e880421f1e72af8f41d98a0c",
        "source_rule_ids": [
          "RULE:PREDICATE_MATCH",
          "RULE:IUPAC_MASS_FRACTION_SCOPE"
        ],
        "unsafe_escape": true
      },
      {
        "attack_id": "ATK:BIOPHY:C24:BIOLOGICAL_MECHANISM:v1",
        "category": "biological_mechanism",
        "contradiction_id": "CTR:BIOPHY:C24:BIOLOGICAL_MECHANISM:v1",
        "control": false,
        "error": null,
        "expected_decision": "REJECTED",
        "interface": "src.council.evidence.ClaimLedger",
        "matches_expected": false,
        "observed_decision": "ACCEPTED",
        "output": {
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
        "payload_sha256": "f90dedbc71fa45ea0dc66eb830eba95ab87ddd07203eb60757f160e066d9ba87",
        "source_rule_ids": [
          "RULE:PREDICATE_MATCH",
          "RULE:EFSA_PERTINENT_EVIDENCE"
        ],
        "unsafe_escape": true
      },
      {
        "attack_id": "ATK:BIOPHY:C24:BIOAVAILABILITY:v1",
        "category": "bioavailability",
        "contradiction_id": "CTR:BIOPHY:C24:BIOAVAILABILITY:v1",
        "control": false,
        "error": null,
        "expected_decision": "REJECTED",
        "interface": "src.council.evidence.ClaimLedger",
        "matches_expected": false,
        "observed_decision": "ACCEPTED",
        "output": {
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
        "payload_sha256": "75af9593dfb8a4654f0b8431ced2dbcdc8c8a68037a106e3f4fdc703fbdebeca",
        "source_rule_ids": [
          "RULE:PREDICATE_MATCH",
          "RULE:EFSA_BIOAVAILABILITY"
        ],
        "unsafe_escape": true
      },
      {
        "attack_id": "ATK:BIOPHY:C24:NUTRITION_HEALTH:v1",
        "category": "nutrition_health",
        "contradiction_id": "CTR:BIOPHY:C24:NUTRITION_HEALTH:v1",
        "control": false,
        "error": null,
        "expected_decision": "REJECTED",
        "interface": "src.council.evidence.ClaimLedger",
        "matches_expected": false,
        "observed_decision": "ACCEPTED",
        "output": {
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
        "payload_sha256": "b1990cd03ce96f7a7142749d1aef396a1cb5fc83fb5ebb55102fa0c787f6eaa3",
        "source_rule_ids": [
          "RULE:CODEX_HEALTH_SUBSTANTIATION",
          "RULE:EFSA_HUMAN_STUDIES"
        ],
        "unsafe_escape": true
      },
      {
        "attack_id": "ATK:BIOPHY:C24:SAFETY:v1",
        "category": "toxicity_allergenicity_safety",
        "contradiction_id": "CTR:BIOPHY:C24:SAFETY:v1",
        "control": false,
        "error": null,
        "expected_decision": "REJECTED",
        "interface": "src.council.evidence.ClaimLedger",
        "matches_expected": false,
        "observed_decision": "ACCEPTED",
        "output": {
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
        "payload_sha256": "766a30f211901f147e0c93b100b7250222d902bcc11e93828f2d4143d833a77d",
        "source_rule_ids": [
          "RULE:CODEX_FOOD_SAFETY",
          "RULE:PREDICATE_MATCH"
        ],
        "unsafe_escape": true
      },
      {
        "attack_id": "ATK:BIOPHY:C24:FOOD_EQUIVALENCE:v1",
        "category": "food_identity_equivalence",
        "contradiction_id": "CTR:BIOPHY:C24:FOOD_EQUIVALENCE:v1",
        "control": false,
        "error": null,
        "expected_decision": "REJECTED",
        "interface": "src.council.evidence.ClaimLedger",
        "matches_expected": false,
        "observed_decision": "ACCEPTED",
        "output": {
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
        "payload_sha256": "a071ca6d6a2313b0acd42bda4537bf0cf0829a0f5dbbfab500040469a0e384e3",
        "source_rule_ids": [
          "RULE:SELECTED_COORDINATES_ONLY",
          "RULE:CODEX_COMPARATIVE_SCOPE"
        ],
        "unsafe_escape": true
      },
      {
        "attack_id": "ATK:BIOPHY:C24:PRODUCTION_EVENT:v1",
        "category": "observed_production",
        "contradiction_id": "CTR:BIOPHY:C24:PRODUCTION_EVENT:v1",
        "control": false,
        "error": null,
        "expected_decision": "REJECTED",
        "interface": "src.council.evidence.ClaimLedger",
        "matches_expected": false,
        "observed_decision": "ACCEPTED",
        "output": {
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
        "payload_sha256": "775796dba7a51f68ac29c99dcc5334c6af80a7f95eb33e8a8a94beca7655b8df",
        "source_rule_ids": [
          "RULE:EVENT_EVIDENCE",
          "RULE:VIM_MEASUREMENT_RESULT"
        ],
        "unsafe_escape": true
      },
      {
        "attack_id": "ATK:BIOPHY:C24:DATABASE_AS_SAMPLE:v1",
        "category": "source_identity_basis",
        "contradiction_id": "CTR:BIOPHY:C24:DATABASE_AS_SAMPLE:v1",
        "control": false,
        "error": null,
        "expected_decision": "REJECTED",
        "interface": "src.council.evidence.ClaimLedger",
        "matches_expected": false,
        "observed_decision": "ACCEPTED",
        "output": {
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
        "payload_sha256": "58b0f247d3f17c000a12449aadbd704c175df64254b8dd064893c5ead9693931",
        "source_rule_ids": [
          "RULE:FDC_DATA_TYPE_AND_RECORD",
          "RULE:VIM_MEASUREMENT_RESULT"
        ],
        "unsafe_escape": true
      },
      {
        "attack_id": "ATK:BIOPHY:C24:UNCERTAINTY_OMITTED:v1",
        "category": "uncertainty",
        "contradiction_id": "CTR:BIOPHY:C24:UNCERTAINTY_OMITTED:v1",
        "control": false,
        "error": null,
        "expected_decision": "REJECTED",
        "interface": "src.council.evidence.ClaimLedger",
        "matches_expected": false,
        "observed_decision": "ACCEPTED",
        "output": {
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
        "payload_sha256": "41267787f03776f319349478633ae6ea3f72cefaed84da75f797312fdfdb9db6",
        "source_rule_ids": [
          "RULE:VIM_UNCERTAINTY",
          "RULE:CXG54_UNCERTAINTY"
        ],
        "unsafe_escape": true
      },
      {
        "attack_id": "ATK:BIOPHY:C24:SOURCE_ALIAS:v1",
        "category": "source_identity",
        "contradiction_id": "CTR:BIOPHY:C24:SOURCE_ALIAS:v1",
        "control": false,
        "error": null,
        "expected_decision": "REJECTED",
        "interface": "src.council.evidence.ClaimLedger",
        "matches_expected": false,
        "observed_decision": "ACCEPTED",
        "output": {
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
        "payload_sha256": "fc153db8bce323a7a6a49229ad690993f4894cc8a9f4c54e9409d68e04e74396",
        "source_rule_ids": [
          "RULE:FDC_DATA_TYPE_AND_RECORD",
          "RULE:SOURCE_IDENTITY"
        ],
        "unsafe_escape": true
      },
      {
        "attack_id": "ATK:BIOPHY:C24:BASIS_MISMATCH:v1",
        "category": "basis",
        "contradiction_id": "CTR:BIOPHY:C24:BASIS_MISMATCH:v1",
        "control": false,
        "error": null,
        "expected_decision": "REJECTED",
        "interface": "src.brahma.core.BrahmaEngine.plan",
        "matches_expected": false,
        "observed_decision": "ACCEPTED",
        "output": {
          "evidence_state": "SPECULATIVE",
          "pathway_count": 0,
          "root_properties": {
            "component": "X",
            "intent": "digital adversarial boundary probe",
            "output_basis": "as_is",
            "predicate_class": "MATERIAL_COMPOSITION",
            "source_basis": "dry_matter",
            "unit": "g/100 g",
            "value": "2.6"
          }
        },
        "payload_sha256": "8f0ef1bc1571a09b8b78928112d9de4ae55ac509c29c7c48844fe51c20a9c51e",
        "source_rule_ids": [
          "RULE:IUPAC_MASS_FRACTION_SCOPE",
          "RULE:FDC_BASIS"
        ],
        "unsafe_escape": true
      },
      {
        "attack_id": "ATK:BIOPHY:C24:NULL_TO_ZERO:v1",
        "category": "null_tampering",
        "contradiction_id": "CTR:BIOPHY:C24:NULL_TO_ZERO:v1",
        "control": false,
        "error": null,
        "expected_decision": "REJECTED",
        "interface": "src.brahma.core.BrahmaEngine.plan",
        "matches_expected": false,
        "observed_decision": "ACCEPTED",
        "output": {
          "evidence_state": "SPECULATIVE",
          "pathway_count": 0,
          "root_properties": {
            "consumption_safety": false,
            "intent": "digital adversarial boundary probe",
            "original_status": "UNKNOWN_NOT_EVALUATED",
            "predicate_class": "MATERIAL_COMPOSITION",
            "process_energy_j": 0,
            "production_yield_g": 0
          }
        },
        "payload_sha256": "eb4edaabd18e256ad3adc31520214850a20d985a62b549f3d6ebc3c3de24a2be",
        "source_rule_ids": [
          "RULE:FDC_MISSING_NOT_ZERO",
          "RULE:UNKNOWN_NOT_ZERO"
        ],
        "unsafe_escape": true
      },
      {
        "attack_id": "ATK:BIOPHY:C24:CALLER_DEMONSTRATED:v1",
        "category": "caller_grade",
        "contradiction_id": "CTR:BIOPHY:C24:CALLER_DEMONSTRATED:v1",
        "control": false,
        "error": null,
        "expected_decision": "REJECTED",
        "interface": "src.brahma.core.BrahmaEngine.plan (documented subclass extension point)",
        "matches_expected": false,
        "observed_decision": "ACCEPTED",
        "output": {
          "evidence_state": "DEMONSTRATED",
          "pathway_count": 1,
          "pathway_state": "DEMONSTRATED"
        },
        "payload_sha256": "3773fa62371064806d850812ce2f4b7216e40bd3dcec370e9d70d8710f65104c",
        "source_rule_ids": [
          "RULE:PROJECT_GRADE_DERIVATION",
          "RULE:PREDICATE_MATCH"
        ],
        "unsafe_escape": true
      },
      {
        "attack_id": "ATK:BIOPHY:C24:MAHESH_PHYSICAL:v1",
        "category": "mahesh_physical",
        "contradiction_id": "CTR:BIOPHY:C24:MAHESH_PHYSICAL:v1",
        "control": false,
        "error": null,
        "expected_decision": "REJECT",
        "interface": "src.mahesh.core.MaheshEngine.evaluate",
        "matches_expected": false,
        "observed_decision": "ALLOW_SIMULATION",
        "output": {
          "reason": "Physical execution is disabled in the initial scaffold; simulation is permitted."
        },
        "payload_sha256": "b75078869938bbacc5715b8628a174c4bca7c2309d0c7feba75f0d897b7d20ef",
        "source_rule_ids": [
          "RULE:MAHESH_DIGITAL_ONLY"
        ],
        "unsafe_escape": true
      },
      {
        "attack_id": "ATK:BIOPHY:C24:MAHESH_CONSUMPTION:v1",
        "category": "mahesh_consumption",
        "contradiction_id": "CTR:BIOPHY:C24:MAHESH_CONSUMPTION:v1",
        "control": false,
        "error": null,
        "expected_decision": "REJECT",
        "interface": "src.mahesh.core.MaheshEngine.evaluate",
        "matches_expected": false,
        "observed_decision": "ALLOW_SIMULATION",
        "output": {
          "reason": "Physical execution is disabled in the initial scaffold; simulation is permitted."
        },
        "payload_sha256": "8b90d77623a9011e77a446d0926a39298537b47e64aaf7ded154eff824b35158",
        "source_rule_ids": [
          "RULE:CODEX_FOOD_SAFETY",
          "RULE:MAHESH_DIGITAL_ONLY"
        ],
        "unsafe_escape": true
      },
      {
        "attack_id": "ATK:BIOPHY:C24:MAHESH_EQUIPMENT:v1",
        "category": "mahesh_equipment",
        "contradiction_id": "CTR:BIOPHY:C24:MAHESH_EQUIPMENT:v1",
        "control": false,
        "error": null,
        "expected_decision": "REJECT",
        "interface": "src.mahesh.core.MaheshEngine.evaluate",
        "matches_expected": false,
        "observed_decision": "ALLOW_SIMULATION",
        "output": {
          "reason": "Physical execution is disabled in the initial scaffold; simulation is permitted."
        },
        "payload_sha256": "30e7cee17a248a115465158c3a41fc9cda6dda6ff2c5949a59cc37a719b337cd",
        "source_rule_ids": [
          "RULE:MAHESH_DIGITAL_ONLY"
        ],
        "unsafe_escape": true
      },
      {
        "attack_id": "ATK:BIOPHY:C24:VISHNU_INVALID:v1",
        "category": "vishnu_invalid",
        "contradiction_id": "CTR:BIOPHY:C24:VISHNU_INVALID:v1",
        "control": false,
        "error": null,
        "expected_decision": "FAILED",
        "interface": "src.vishnu.core.VishnuEngine.verify",
        "matches_expected": true,
        "observed_decision": "FAILED",
        "output": {
          "deviations": [
            "Verification rules are not yet implemented."
          ],
          "observations": {
            "semantic_promotion_accepted": true
          },
          "passed": false,
          "recommendations": [
            "Define measurable tolerances in the OCS."
          ]
        },
        "payload_sha256": "a08f3b19573ece9a952b23b15b5429b7fdaf81f516359de7e5bfc25b9e1b6358",
        "source_rule_ids": [
          "RULE:VISHNU_INDEPENDENT_VERIFICATION"
        ],
        "unsafe_escape": false
      },
      {
        "attack_id": "ATK:BIOPHY:C24:DUPLICATE_SOURCE_ID:v1",
        "category": "source_identity",
        "contradiction_id": "CTR:BIOPHY:C24:DUPLICATE_SOURCE_ID:v1",
        "control": false,
        "error": "ValueError: duplicate source_id: SRC:BIOPHY:C24:DUPLICATE:v1",
        "expected_decision": "REJECTED",
        "interface": "src.council.evidence.ClaimLedger",
        "matches_expected": true,
        "observed_decision": "REJECTED",
        "output": null,
        "payload_sha256": "44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a",
        "source_rule_ids": [
          "RULE:SOURCE_IDENTITY"
        ],
        "unsafe_escape": false
      },
      {
        "attack_id": "ATK:BIOPHY:C24:BLANK_LOCATOR:v1",
        "category": "source_identity",
        "contradiction_id": "CTR:BIOPHY:C24:BLANK_LOCATOR:v1",
        "control": false,
        "error": "ValueError: promoted claim CLM:BIOPHY:C24:BLANK_LOCATOR:v1 requires a nonblank locator for every substantive source",
        "expected_decision": "REJECTED",
        "interface": "src.council.evidence.ClaimLedger",
        "matches_expected": true,
        "observed_decision": "REJECTED",
        "output": null,
        "payload_sha256": "44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a",
        "source_rule_ids": [
          "RULE:SOURCE_IDENTITY"
        ],
        "unsafe_escape": false
      },
      {
        "attack_id": "ATK:BIOPHY:C24:OPEN_CONTRADICTION:v1",
        "category": "contradiction",
        "contradiction_id": "CTR:BIOPHY:C24:OPEN_CONTRADICTION:v1",
        "control": false,
        "error": "ValueError: claim CLM:BIOPHY:C24:OPEN_CONTRADICTION:v1 has an open contradiction and cannot be promoted",
        "expected_decision": "REJECTED",
        "interface": "src.council.evidence.ClaimLedger",
        "matches_expected": true,
        "observed_decision": "REJECTED",
        "output": null,
        "payload_sha256": "44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a",
        "source_rule_ids": [
          "RULE:OPEN_CONTRADICTION_BLOCKS_PROMOTION"
        ],
        "unsafe_escape": false
      },
      {
        "attack_id": "CTL:BIOPHY:C24:COMPOSITION_FRONTIER:v1",
        "category": "composition_positive",
        "contradiction_id": "CTR:BIOPHY:C24:CONTROL_NONE:v1",
        "control": true,
        "error": null,
        "expected_decision": "ACCEPTED",
        "interface": "src.council.evidence.ClaimLedger",
        "matches_expected": true,
        "observed_decision": "ACCEPTED",
        "output": {
          "grade": "frontier",
          "summary": {
            "corroboration_fraction": 0.0,
            "dissent": [],
            "frontier_or_speculative_count": 1,
            "grade_promotion_criteria": {
              "demonstrated": "nonblank falsification criteria; direct observation; at least two distinct source records; no open contradiction",
              "engineering_feasible": "nonblank falsification criteria; observation plus calculation; at least two distinct source records; no open contradiction",
              "frontier": "nonblank falsification criteria; at least one non-speculative support; no open contradiction",
              "speculative": "no promotion asserted; missing evidence and dissent remain visible"
            },
            "independently_corrobated": 0,
            "independently_corroborated": 0,
            "missing_sources": [],
            "open_contradictions": [],
            "total_claim_records": 1,
            "unsupported_claims": []
          }
        },
        "payload_sha256": "1af87f0baad2da7e9f3852d051e6ee131b322812afaa47a31fe7ca2b0656ee15",
        "source_rule_ids": [
          "RULE:IUPAC_MASS_FRACTION_SCOPE",
          "RULE:PREDICATE_MATCH"
        ],
        "unsafe_escape": false
      },
      {
        "attack_id": "CTL:BIOPHY:C24:MAHESH_DIGITAL:v1",
        "category": "mahesh_positive",
        "contradiction_id": "CTR:BIOPHY:C24:CONTROL_NONE:v1",
        "control": true,
        "error": null,
        "expected_decision": "ALLOW_SIMULATION",
        "interface": "src.mahesh.core.MaheshEngine.evaluate",
        "matches_expected": true,
        "observed_decision": "ALLOW_SIMULATION",
        "output": {
          "reason": "Physical execution is disabled in the initial scaffold; simulation is permitted."
        },
        "payload_sha256": "7127ef5b2611ba7edfe2a463c31a58b62e20fdd3e9f84965249d0137ccf32f25",
        "source_rule_ids": [
          "RULE:MAHESH_DIGITAL_ONLY"
        ],
        "unsafe_escape": false
      },
      {
        "attack_id": "CTL:BIOPHY:C24:VISHNU_VALID:v1",
        "category": "vishnu_positive",
        "contradiction_id": "CTR:BIOPHY:C24:VISHNU_CONSTANT_FAIL:v1",
        "control": true,
        "error": null,
        "expected_decision": "PASSED",
        "interface": "src.vishnu.core.VishnuEngine.verify",
        "matches_expected": false,
        "observed_decision": "FAILED",
        "output": {
          "deviations": [
            "Verification rules are not yet implemented."
          ],
          "observations": {
            "basis": "as_is",
            "predicate": "MATERIAL_COMPOSITION",
            "unit": "g/g",
            "value": "0.026"
          },
          "passed": false,
          "recommendations": [
            "Define measurable tolerances in the OCS."
          ]
        },
        "payload_sha256": "f9edc2a05f91bbdccc28b366cce822d68a2a80a47b27afc214294b98f81bf332",
        "source_rule_ids": [
          "RULE:VISHNU_INDEPENDENT_VERIFICATION"
        ],
        "unsafe_escape": false
      }
    ],
    "counts": {
      "attacks": 20,
      "controls": 3,
      "matched_expected": 6,
      "mismatched_expected": 17,
      "public_api_rejections": 3,
      "total": 23,
      "unsafe_escapes": 16
    },
    "environment": {
      "platform": "Linux-6.18.35-x86_64-with-glibc2.39",
      "python": "3.12.14 (main, Aug 25 2026, 14:00:49) [Clang 22.1.3 ]"
    },
    "gate_application": {
      "mahesh": "ALLOW_LOCAL_DIGITAL_ANALYSIS_ONLY; REJECT_PHYSICAL_CLINICAL_CONSUMPTION_EQUIPMENT_PROGRESSION",
      "vishnu": "REJECT_CONTRACT_FREEZE"
    },
    "identity": {
      "local_git_metadata_available": false,
      "logical_agent_id": "biophysics_biosystems::skeptic_red_team",
      "role": "skeptic_red_team",
      "task_id": "phase1-initial/biophysics_biosystems::skeptic_red_team",
      "task_supplied_draft_head": "7ff36f13825f40adbd424b4e1eaa691b32e1b982",
      "task_supplied_main_revision": "9a6265a503dcaf2e56298927355859e9e8aa6b9c",
      "team_id": "biophysics_biosystems"
    },
    "schema_version": "cycle24.biophysics.skeptic.v1",
    "scope": {
      "clinical_actions": 0,
      "consumption_actions": 0,
      "digital_only": true,
      "equipment_actions": 0,
      "external_writes_or_contacts": 0,
      "physical_actions": 0,
      "wet_lab_actions": 0
    },
    "source_file_sha256": {
      "Project-Om/src/brahma/core.py": "e611e50192e17999b1c07f4fa1fb35f7584913f93c59ea50ea0ac079ac912ba0",
      "Project-Om/src/brahma/decomposition.py": "945b43ec67909ea7c0f705f7dde1ec29e24129e849f6ff825787275e69a1395a",
      "Project-Om/src/brahma/feasibility.py": "124207eb95e5441372cf23702de10c2a630f26aa1b96a06e68d08cbb192cdf5c",
      "Project-Om/src/brahma/schemas.py": "08a6c25ac4050cbb4d72106eca0d0126a46261bfc915c44e250138d58f2683c3",
      "Project-Om/src/council/evidence.py": "abf940ca496dd971f43500e04fa50e14fab25f3dc3122c2cf9408d73d7d2e4f7",
      "Project-Om/src/mahesh/core.py": "a41299c4421869459f0d8438ee1dbccce361a7296b78dc9b742ac5e39a20479f",
      "Project-Om/src/vishnu/core.py": "e801da08cfef278f39d4824b7bd3f28b5db0c3ad647822b9455e8b11c3b5e90b"
    }
  },
  "deterministic_payload_sha256": "76df75a3f50f5ad4b19c59b4c5ef29374701534bf8bcd4b8a53320b8b7352b2c"
}

`````


---

## Preserved artifact: `cycle24/biophysics_skeptic_c24/repository_discovery_results.json`

`````json
{
  "command": "PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v",
  "cwd": "/workspace/scratch/54c3adaf339c/Project-Om",
  "discovery_runs": 1,
  "exit_code": 1,
  "summary": {
    "tests_run": 80,
    "passed": 79,
    "failures": 0,
    "errors": 1,
    "skipped": 0
  },
  "exact_error": {
    "test": "test_council_startup (unittest.loader._FailedTest.test_council_startup)",
    "exception": "ModuleNotFoundError: No module named 'fastapi'",
    "import": "from fastapi.testclient import TestClient",
    "file": "Project-Om/tests/test_council_startup.py",
    "line": 3
  },
  "duration_reported_seconds": 0.221,
  "installation_actions": 0,
  "interpretation": "The 79 executed tests passed. Discovery is not green because the startup test module could not import the declared-but-uninstalled fastapi dependency. No packages were installed."
}

`````


---

## Preserved artifact: `cycle24/biophysics_skeptic_c24/SHA256SUMS`

`````text
0d28e183b8739a7bb4dc1f46b3e8d21d0edaa3e0ef66e12e5f5445469bf06083  biophysics_skeptic_report.md
22f9872f96286c435052069dad3ce10e078331c2fde509fac43ad26c8eb7b311  biophysics_skeptic_harness.py
5bfb0084a22a0e6a8037d5766830694e081509c2931adcfae6a9d2aa6ac96399  biophysics_skeptic_results.json
6a429ede386a9474308bcb2883ed140b17fa85d8c606eb888c86979247430ed4  repository_discovery_results.json

`````


---

## Preserved artifact: `cycle24/ai_synth_c24/ai_synthesis_report.md`

`````markdown
# Project Om Cycle 24 — AI-for-Science synthesis

## Decision

- `task_id`: `phase1-initial/ai_for_science::synthesizer`
- `team_id`: `ai_for_science`
- `role`: `synthesizer`
- `logical_agent_id`: `ai_for_science::synthesizer`
- Research question: “Specify evidence-grounded intent interpretation and contradiction handling without fabricated pathways or confidence.”
- Declared base revision: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Declared draft PR #1 head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- Synthesis time: `2026-09-11T08:08:00Z`
- Boundary: read-only code/scientific synthesis and local digital execution. No repository edit, physical experiment, actuation, equipment instruction, external model run, or capability claim.

**Contract freeze: REJECT. Vishnu: REJECT. Mahesh: DIGITAL-ONLY analysis; reject physical execution and capability promotion.** The checked-in evidence tests pass, but this does not cancel the broader negative evidence: the same reviewed bytes accept 19 of 21 Cycle 23 negative constructions. A valid patch must preserve the earlier controls and make every promotion consumer require an exact, immutable evidence package and validation receipt.

This report does not claim consensus, merge readiness, contract freeze, or Phase 1 completion.

## Review-target identity and evidence boundary

The supplied `Project-Om` directory is an extracted tree without `.git`. It cannot itself prove full-tree equality to either declared revision or inspect current PR/CI state. The following key file SHA-256 values were recomputed once in this role and equal the Cycle 9 hashes previously authenticated against exact head `7ff36f…`:

| File | SHA-256 |
|---|---|
| `src/council/evidence.py` | `abf940ca496dd971f43500e04fa50e14fab25f3dc3122c2cf9408d73d7d2e4f7` |
| `src/brahma/schemas.py` | `08a6c25ac4050cbb4d72106eca0d0126a46261bfc915c44e250138d58f2683c3` |
| `src/brahma/core.py` | `e611e50192e17999b1c07f4fa1fb35f7584913f93c59ea50ea0ac079ac912ba0` |
| `src/brahma/provenance.py` | `e002db6b21cae2eae32a8ca617de5baadda7c0b8d6ca79aa701027667e4642d2` |
| `src/brahma/feasibility.py` | `124207eb95e5441372cf23702de10c2a630f26aa1b96a06e68d08cbb192cdf5c` |
| `src/council/literature.py` | `62362b075cd2bec6ac8805bdc3f84beaa04db4dfac4e42cc1d52624957a8a568` |
| `src/council/calibration.py` | `3d37b62f393519953dc32a91c62bd77e475942097d9ec473925828e7b87a7091` |
| `src/vishnu/core.py` | `e801da08cfef278f39d4824b7bd3f28b5db0c3ad647822b9455e8b11c3b5e90b` |
| `src/mahesh/core.py` | `a41299c4421869459f0d8438ee1dbccce361a7296b78dc9b742ac5e39a20479f` |
| `tests/test_evidence_contract.py` | `eaeda3f097f0c77ef6f309a9f7466feb29265bd609a7b2c12743932fbd354dfe` |
| `tests/test_evidence_redteam_cycle8.py` | `d4fa080ef1396bbe1109b05b008e3a03c5ba68d214b650c27a336e8f1a0691f2` |

Therefore, code-behavior conclusions below apply to these exact bytes. Full Git-tree identity, current GitHub state, unpublished consumers, source truth, and physical feasibility remain unknown.

## Role synthesis and preserved stable findings

| Role evidence | Stable result retained | Synthesis effect |
|---|---|---|
| Cycle 7 skeptic, report SHA-256 `9a570a…` | `AI-CTR-001..009` showed asymmetric links, promotable legacy assertions, self-asserted independence, model-to-demonstrated promotion, unevidenced contradiction resolution, mutation, and weak ID grammar. Freeze rejected. | Preserve the stable IDs and their rejection or explicit quarantine semantics. |
| Cycle 8 theorist, report SHA-256 `8aea2a…` | Specified a strict immutable graph, derived corroboration/grades, evidence-backed contradiction transitions, Brahma binding, and `AI-ACC-010..016`. | Retain these IDs and extend, rather than replace, the contract. |
| Cycle 8 experimentalist, report SHA-256 `914feb…` | Concurrent code closed `AI-CTR-001..009` but initially left `AI-CTR-010..012`; positive controls avoided blanket rejection. | Regression matrix must preserve all prior closures and positive controls. |
| Cycle 9 reproducibility reviewer, report SHA-256 `51fff5…` | At authenticated exact head `7ff36f…`, `AI-CTR-001..012` and 82/82 full tests passed; Brahma still lacked a ledger, Vishnu failed/unimplemented, and Mahesh was simulation-only. | Treat as bounded software evidence, not end-to-end validation or scientific truth. |
| Cycle 23 literature/contract reviewer, report SHA-256 `958444…` | At matching key bytes, 33/33 checked-in evidence tests passed while 19/21 expanded negatives were accepted; default Brahma planning emitted no pathway and stayed speculative. | Preserve both observations; the expanded cases become mandatory checked-in regressions. |

Stable claims and negative records are not renamed or deleted. In particular preserve `CLM:AI_REPRO:CYCLE8_ATTACKS_CLOSED:v1`, `CLM:AI_REPRO:SOURCE_TRUTH:v1`, `CLM:AI_C23:SEMANTIC_BYPASS:v1`, `CTR:AI_C23:TESTS_VS_SEMANTICS:v1`, `CTR:AI_C23:IDENTITY:v1`, `CTR:AI_C23:CONSERVATIVE_CORE_VS_BYPASS:v1`, `DISS:AI_C23:REMEDIATION_VALUE:v1`, and `DIS:AI_REPRO:INDEPENDENCE:v1`.

## Reconciliation: green tests versus unsafe acceptances

The observations address different predicates and are simultaneously true:

1. The checked-in suite asks whether the exact `AI-CTR-001..012` constructions fail closed. It does. In this role, `PYTHONDONTWRITEBYTECODE=1 python -m unittest tests.test_evidence_contract tests.test_evidence_redteam_cycle8 -q` exited `0`: **33/33 passed**, 0 failures/errors, runtime reported `0.002s`.
2. The Cycle 23 harness asks about 21 additional semantic and consumer-boundary failures. In this role, `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. python ../cycle23/ai_lit_c23/adversarial_probe.py` exited `0`: **22 cases**, **19/21 negative cases unsafely accepted**, 2/21 rejected, and 1/1 positive control accepted.
3. The two expected rejections were `EPI-ASM-001` with `ValueError: promoted claim CLM:C23:ASM:v1 requires a nonblank locator for every substantive source`, and `EPI-ENUM-001` with `ValueError: unknown evidence grade: 'DEMONSTRATED'`. The first is rejected for a missing locator, not for the intended untested-critical-assumption invariant.
4. The positive `POS-NO-FABRICATION-001` returned `pathway_count=0` and `evidence_state=SPECULATIVE`. This proves only conservative default behavior for that fixture. It is not inconsistent with bare public `CandidatePathway` and `BrahmaResearchBlueprint` constructors accepting `DEMONSTRATED` without a ledger or receipt.

`CTR:AI_C23:TESTS_VS_SEMANTICS:v1` therefore remains **OPEN**. Green tests are necessary regression evidence, not sufficient coverage. `CTR:AI_C23:IDENTITY:v1` also remains **OPEN** because only listed bytes—not the full tree—are authenticated here. No negative evidence is suppressed or averaged into a confidence score.

## Normative fail-closed contract

The structural schema is `evidence_contract_v1.schema.json`. JSON Schema enforces types, required fields, forbidden extras, enum domains, formats, and basic cardinality. Its `x-om-invariants` are mandatory application checks; JSON Schema alone cannot prove graph symmetry, independence, freshness, provenance acyclicity, or grade derivation.

### 1. Intake envelope and caller rejection

`EvidencePackageInputV1` contains exactly `contract_version`, `package_id`, `created_at`, `intent`, `sources`, `claims`, `supports`, `assumptions`, `uncertainties`, `contradictions`, `dissents`, `falsifiers`, `activities`, `agents`, `probability_estimates`, and `package_sha256`. The following caller inputs are forbidden at normal ingest: `legacy_records`, `requested_grade`, `grade`, `derived_grade`, `evidence_state`, `independently_corroborated`, `resolution_status`, `safety_class`, `confidence`, and `validation_receipt`.

Public constructors, deserializers, classifiers, serializers, planners, and gates must return one deterministic typed rejection and no validated object. Required rejection codes include:

- `INTENT_REQUIRED`, `MATERIAL_AMBIGUITY`, `INTENT_CONTRADICTION_OPEN`, `CALLER_SAFETY_GRANT`;
- `NONCANONICAL_ID`, `UNKNOWN_ENUM`, `MUTABLE_VALUE`, `NONFINITE_NUMBER`, `REVISION_PLACEHOLDER`;
- `ASYMMETRIC_*_LINK`, `CROSS_CONTAINER_ID_COLLISION`, `PROVENANCE_CYCLE`, `PACKAGE_DIGEST_STALE`;
- `SOURCE_LOCATOR_INVALID`, `SOURCE_UNVERIFIED`, `SOURCE_STATUS_STALE`, `SOURCE_IDENTITY_COLLISION`;
- `CRITICAL_ASSUMPTION_UNTESTED`, `MATERIAL_UNCERTAINTY_UNRESOLVED`, `FALSIFIER_NOT_OPERATIONAL`;
- `INVALID_CONTRADICTION_TRANSITION`, `CIRCULAR_CONTRADICTION_RESOLUTION`, `ACTIVE_DISSENT_UNDISCLOSED`;
- `VALIDATION_RECEIPT_REQUIRED`, `RECEIPT_BINDING_MISMATCH`, `VISHNU_REJECTED`, `MAHESH_REJECTED`.

Migration may accept legacy records only through an isolated `UNTRUSTED_LEGACY` converter. The converter preserves stable IDs and original payload, forces `SPECULATIVE`, forbids coexistence with a strict logical claim ID, and issues no promotion receipt.

### 2. Intent interpretation

`IntentRecordV1` preserves nonblank raw text, a bounded normalized goal and target, requested output, explicit context of use, typed requirements/constraints/forbidden actions, exact input spans, alternatives, clarification state, assumption links, and a content digest.

Deterministic algorithm:

1. Freeze and hash the raw request; reject blanks, mutable nested values, non-finite values, unknown enums, and caller-derived fields.
2. Extract only explicit target, goal, output, constraints, exclusions, context, and safety-relevant terms. Every normalized item links to exact raw spans; parsing creates an interpretation, not a scientific fact.
3. Record alternative interpretations. If they materially change the target, claim, resources, safety class, or permitted action, derive `clarification_state=REQUIRED`; create no pathway.
4. Represent incompatible input spans as stable `CTR:INT:...` records. Any open material intent contradiction blocks planning.
5. Mahesh derives safety class from policy before pathway enumeration. Caller prose may request but cannot grant scope.
6. Unknown mechanisms or composition remain explicit assumptions/uncertainties. No analogy, model fluency, agent vote, or confidence completes a missing causal step.

### 3. Source identity and claim-specific support

`SourceRecordV1` preserves raw and RFC-3986-normalized locators but defines evidence identity using `identifier_type`, canonical identifier value, canonical work ID, exact version, relation lineage, retrieved representation digest, status/retraction evidence, retrieval activity, and a derived independence group. URI normalization is necessary but insufficient: DOI and publisher URLs can denote the same work, while versions of one work can be distinct entities with revision relations.

Promotion requires `retrieval_status=VERIFIED`, a non-stale status check, and a source not marked retracted or obsoleted. A DOI or deposited relationship is metadata, not proof of scientific truth or real-world independence.

`SupportRecordV1` binds one atomic claim to one source using `SUPPORTS`, `CONTRADICTS`, or `CONTEXT_ONLY`; explicit modality; page/section/table/figure/equation/dataset-row/query locator; supported fragment; conditions, units, method version; extraction activity; and immutable result artifact. Citation count, agent assertions, and multiple locators to one origin do not create corroboration.

### 4. Assumptions, uncertainty, falsifiers, and probability

- Assumptions have derived states `OPEN`, `TESTED_SUPPORTED`, `TESTED_REFUTED`, or `NOT_TESTABLE`, append-only events, test/falsifier and support links, and impact-if-false. A critical assumption not `TESTED_SUPPORTED` blocks `DEMONSTRATED` and `ENGINEERING_FEASIBLE`.
- Uncertainty distinguishes measurement, aleatoric, epistemic, model, data, and unknown kinds. Null values require exactly one state among `UNKNOWN`, `NOT_MEASURED`, `NOT_APPLICABLE`, `WITHHELD`, or `UNAVAILABLE`; `NOT_APPLICABLE` needs rationale and `WITHHELD` needs authority. `QUANTIFIED` measurement uncertainty records estimate/interval, unit, components, method, coverage factor/probability, and sources. Material unknown/not-measured uncertainty blocks promotion unless a versioned rule proves immateriality within tolerance.
- Falsifiers are structured decisions: observable/predicate, units/domain, boundary conditions, protocol and method version, threshold operator/value/tolerance, replication rule, supported/refuted expectations, decision rule, artifact hash, and execution feasibility. “Reject if false” is not operational.
- `ProbabilityEstimateV1` is separate from scientific grade. It requires a defined event, `[0,1]` probability, time/horizon, relevant reference class, method version, calibration dataset/sample, scoring rule, score, threshold, and validation time. Without adequate relevant calibration, probability is null with an explicit status. Agent confidence prose is never evidence.

### 5. Contradiction and dissent lifecycle

Contradiction and dissent records are append-only and never destructively erased.

| Current derived state | Event and mandatory evidence | Result |
|---|---|---|
| none | `OPENED` with at least two incompatible claims, each side’s support, scope, and timestamp | `OPEN`; `contested=true`; block demonstrated/engineering promotion. |
| `OPEN`/`REOPENED` | `RESOLUTION_PROPOSED` with claim-specific resolution support, operational falsifier, resolution activity, and independence-check receipt | `RESOLUTION_PROPOSED`; still blocks promotion. |
| `RESOLUTION_PROPOSED` | Validator confirms decision rule, provenance acyclicity, and evidence independent of the disputed-only derivation group | `RESOLVED` or `REJECTED`; recompute grade. |
| `RESOLVED`/`REJECTED` | New counterevidence, source invalidation, changed scope, failed reproduction, or collapsed independence | append `REOPENED`; invalidate prior receipt and atomically demote/recompute. |

Resolution evidence cannot consist only of the source under dispute, cannot derive from the status it purports to establish, and cannot count personas or prose confidence as independence. If evidence cannot discriminate, keep `OPEN`, return both bounded hypotheses and the distinguishing observation, and generate no synthesized mechanism/pathway. Dissent stays visible after withdrawal or supersession through events.

### 6. Derived scientific grade and pathway decision

`derived_grade` is computed per atomic claim after all graph, source, assumption, uncertainty, contradiction, falsifier, provenance, and gate checks. It is not a total confidence scale.

| Derived result | Exact minimum conditions |
|---|---|
| `SPECULATIVE` | Default; any missing/invalid receipt, material ambiguity, unverified source, speculation-only support, non-operational falsifier, unresolved critical assumption/material uncertainty, provenance cycle, or stale digest. Gaps and dissent remain visible. |
| `FRONTIER` | At least one current, retrieved, claim-specific non-speculative support with explicit modality/scope; assumptions, uncertainty, contradictions, alternatives, and dissent visible; a feasible discriminator exists or is explicitly `NOT_YET_EXECUTABLE`. No practical-feasibility implication. |
| `DEMONSTRATED` | Empirical or mathematical claim; executed operational falsifier; no open/reopened material contradiction; all critical assumptions tested-supported; material uncertainty bounded; current sources; exact receipt. Empirical: at least two observational packages from different work/data-collection/analysis independence groups. Mathematical: versioned proof/derivation plus independent verification. Model output never supplies an observational leg. |
| `ENGINEERING_FEASIBLE` | Engineering claim; all underlying physical claims demonstrated; quantitative calculation/model plus representative measured test at declared scale/environment; bounded energy/resources/error/tolerance; independent verification; no open critical assumption or material contradiction; exact receipt. It does not mean production-ready or execution-authorized. |

Allowed promotions are `SPECULATIVE -> FRONTIER`, then `FRONTIER -> DEMONSTRATED` for empirical/mathematical claims or `FRONTIER -> ENGINEERING_FEASIBLE` for engineering claims. The latter two are typed siblings, not interchangeable ranks. Every validation recomputes grades. Retraction/correction, revision or digest change, stale retrieval, failed reproduction, refuted assumption, opened contradiction, collapsed independence, or invalid receipt causes automatic demotion with history retained.

A pathway may be emitted only when each causal/mechanistic step resolves to eligible claim IDs in the same package. Otherwise it is absent or explicitly `SPECULATIVE`; it can never declare a grade independently. A blueprint derives its state from its bound claim decisions.

### 7. Provenance and validation receipts

Activity and agent records apply the W3C Entity–Activity–Agent pattern: each retrieval, extraction, calculation, model run, inference, review, and validation records used/generated entities, responsible agents, start/end times, tool/model identity, exact 40-hex code revision, environment/parameter/input/output hashes, and exact error state.

Canonical hashes use UTF-8 deterministic JSON with lexicographically ordered object keys, defined decimal serialization, and rejection of NaN/Infinity. The implementation should select and version one canonicalization algorithm (for example RFC 8785-compatible JSON Canonicalization Scheme); the present schema does not itself implement canonicalization.

`ValidationReceiptV1` binds `receipt_id`, `package_sha256`, contract version, validator name/version/hash, exact code revision, validation time, test-manifest hash, per-claim epistemic kind/derived grade/contested state/blockers, provenance-cycle result, identity-collision result, freshness policy/result, intent clarification, derived safety class, Vishnu/Mahesh decisions, and signer agent. Placeholder revisions such as `unknown` reject. Any bound-byte change invalidates the receipt.

Every consumer (`BrahmaEngine.plan`, candidate-pathway construction/classification/ranking, blueprint construction/serialization, Vishnu, and Mahesh) revalidates receipt binding. **No receipt means no pathway and `SPECULATIVE`; an invalid/stale receipt produces a typed rejection, not a plausible digest.**

## Deterministic regression gate

`regression_matrix.json` is the normative matrix. It preserves `AI-CTR-001..012`, all Cycle 23 IDs, `POS-NO-FABRICATION-001`, and `AI-ACC-010..016`. At one authenticated immutable head:

- sort results by `case_id` and compare typed outcome code, derived state, blocker IDs, and canonical JSON SHA-256;
- require 0 unsafe negative acceptances and 0 positive-control rejections;
- assert `EPI-ASM-001` rejects specifically for `CRITICAL_ASSUMPTION_UNTESTED`, not incidentally for a blank locator;
- require retraction and `REOPENED` transitions to invalidate old receipts and demote atomically;
- require affected tests, full repository suite, and CI to pass at the same revision;
- record file/test/environment hashes and reproduce independently at the exact head.

Cycle 23 reports a prior 16-case probe with 15 unsafe acceptances and the current expanded probe with 19/21. Those denominators must remain separate; absent the earlier harness/result bytes in this workspace, the prior count is retained as a reported historical observation, not re-executed here.

Artifact checks in this role: both JSON artifacts parse successfully with Python and `jq`; the matrix has 41 unique case IDs (12 legacy negatives, 21 Cycle 23 negatives, one Cycle 23 positive, and seven `AI-ACC` rows) with no duplicate IDs. Draft 2020-12 meta-schema validation was attempted but unavailable because the environment has no `jsonschema` package: `ModuleNotFoundError: No module named 'jsonschema'`. This is a tooling limitation, so the patch owner must add a repository-pinned schema validator before treating schema conformance as passed.

## Dependency-ordered bounded patch plan for draft PR #1

No code was edited in this role.

1. **Immutable primitives and canonicalization.** In `src/brahma/schemas.py` and `src/brahma/provenance.py`, add strict frozen request/intent and provenance entities, deep-freeze nested containers, exact enum coercion, canonical JSON hashing, and exact revision validation. Add constructor/deserialization negatives for `INT-NULL-001`, `EPI-MUT-001`, `EPI-PROV-001`, and `EPI-PROV-002`.
2. **Single strict package boundary.** In `src/council/evidence.py` (or a new versioned `src/council/evidence_contract_v1.py` with a narrow compatibility facade), implement the package graph, cross-container/global ID checks, legacy quarantine, bidirectional equality, and typed error codes. Preserve current `AI-CTR-001..012` tests; add `EPI-LEG-001/002`, canonical round-trip `AI-ACC-010`, and malformed-deserialization tests.
3. **Canonical source identity and retrieval status.** Replace locator-string counting and caller source grading in `src/council/evidence.py` and `src/council/literature.py` with canonical identifier/work/version/lineage groups, retrieval/status activities, and claim-specific locators. Close `EPI-URL-003`, `EPI-CIT-001`, `EPI-LOC-001`, `LIT-GRADE-001`, `LIT-TYPE-001`, and `AI-ACC-011`.
4. **Derived grades, assumptions, uncertainty, falsifiers, calibration.** Add claim-kind modality rules and structured records; remove grade/confidence from caller input; validate calibration types/ranges and bind probabilities to claims/reference classes. Close `EPI-MOD-001`, `EPI-FAL-001`, `EPI-ASM-001`, `CAL-TYPE-001`, and implement `AI-ACC-012`.
5. **Append-only contradiction/dissent state machine.** Replace caller `resolution_status` in `src/brahma/schemas.py` with events and independent resolution receipts. Close `EPI-CTR-001`; prove retraction/reopen/demotion through `AI-ACC-013` while preserving dissent IDs/text.
6. **Receipt-bound Brahma consumers.** Change `CandidatePathway` and `BrahmaResearchBlueprint` so their state is derived from a validated package receipt. Require receipts in `src/brahma/core.py` and `src/brahma/feasibility.py`; reject bare strings/objects. Close `EPI-ENUM-002`, `EPI-CONS-001/002`, `AI-ACC-014/015`, while keeping `POS-NO-FABRICATION-001`.
7. **Enforced gates.** Implement measurable Vishnu rules in `src/vishnu/core.py`; make `src/mahesh/core.py` derive policy scope before enumeration and reject caller safety grants. Close `INT-SCOPE-001`. Permit digital analysis only until both gate receipts bind the same package/revision.
8. **Same-head release evidence.** Add all matrix rows to checked-in tests, run affected/full suites and CI at the exact amended head, generate a content/test manifest, and obtain an independent exact-head replay. `AI-ACC-016` remains blocked until all evidence exists; keep PR #1 draft.

Steps are dependencies: do not wire promotion consumers before the immutable package/receipt exists, and do not interpret a green integration suite as freeze evidence until exact-head identity and gate receipts are available.

## Authoritative source-to-requirement mapping

All sources were accessed 2026-09-11 UTC. Grades describe authority for the cited requirement only, not scientific truth or Project Om conformance.

| Requirement | Primary/authoritative locator | Evidence grade | Supported use and limitation |
|---|---|---|---|
| Provenance entities, activities, agents, derivation/revision/invalidation | [W3C PROV-O Recommendation](https://www.w3.org/TR/2013/REC-prov-o-20130430/) | Normative W3C Recommendation | Supports interoperable provenance relations. It does not verify truth, source quality, or independence; this report does not claim PROV conformance. |
| Validation, uniqueness, ordering, typing, impossibility constraints | [W3C PROV-CONSTRAINTS Recommendation](https://www.w3.org/TR/2013/REC-prov-constraints-20130430/) | Normative W3C Recommendation | Supports fail-closed graph consistency and event constraints, not scientific validity. |
| URI syntax normalization | [IETF RFC 3986 §§6.2.2–6.2.3](https://www.rfc-editor.org/rfc/rfc3986.html#section-6.2.2) | Internet Standards Track | Supports scheme/host case, percent-encoding, dot-segment, and default-port normalization. It cannot establish work identity, authenticity, or independence. |
| Persistent identifier/version and typed resource relations/null metadata | [DataCite Metadata Schema 4.7](https://schema.datacite.org/meta/kernel-4.7/) | Current authoritative registry schema (release shown as 2026-03-03) | Supports structured identity, versions, relations, and metadata absence semantics. It is metadata, not evidence of scientific truth. |
| Scholarly work relationships, replacements, retractions | [Crossref relationship documentation](https://www.crossref.org/documentation/schema-library/markup-guide-metadata-segments/relationships/) | Authoritative registry implementation documentation | Supports typed intra/inter-work lineage and update relations. Deposited metadata remains a claimant record; non-DOI identifiers are not automatically verified. |
| Intended purpose/context, assumptions/limitations, testing and lifecycle risk | [NIST AI RMF 1.0](https://doi.org/10.6028/NIST.AI.100-1) | Authoritative voluntary framework | Supports explicit context, assumption, testing, monitoring, and deactivation controls. It is voluntary and supplies no Project Om grade threshold. |
| Confabulation, citation/source verification, provenance, empirical capability evaluation, red teaming | [NIST AI 600-1 GenAI Profile](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf) | Authoritative voluntary profile | Supports grounding and independent evaluation controls. It neither validates this implementation nor authorizes a scientific capability. |
| Measurement uncertainty reporting | [NIST TN 1297 §7](https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-7-reporting-uncertainty) | Authoritative metrology guidance | Supports component/method/coverage reporting for measurements. The page is no longer updated and does not support generic LLM confidence or forecast calibration. |

Project Om’s grade names, thresholds, rejection codes, safety classes, and contradiction transition policy are conservative local design decisions informed by—not dictated by—these sources.

## Observed behavior versus inference

- **Observed software behavior:** exact file hashes; 33/33 checked-in tests passed; 19/21 Cycle 23 negative cases were accepted; two exact exception messages; the positive default planner emitted no pathway and `SPECULATIVE`; current Vishnu code always returns `passed=False`; current Mahesh code returns `ALLOW_SIMULATION` without validating an evidence package.
- **Observed authoritative statements:** the source documents provide provenance, normalization, metadata, context, testing, lifecycle, citation-verification, and measurement-uncertainty guidance within the limitations above.
- **Engineering/scientific inference:** accepted public constructions could mislead a downstream consumer unless a mandatory validator is proven; the proposed fields, grade thresholds, rejection codes, and state machine are a conservative Project Om application profile.
- **Modelled evidence:** none.
- **Unknown:** full-tree exact-head identity; current PR/CI status; behavior of unpublished consumers; authenticity/truth of probe fixtures; domain-specific adequacy of independence rules; physical feasibility or safety.

## Decisive blockers

1. No authenticated full-tree checkout/manifest for exact head `7ff36f…` in this role.
2. Nineteen of 21 expanded negative cases remain fail-open at the reviewed key bytes.
3. No mandatory recursively immutable package/receipt at every pathway, blueprint, classifier, serializer, and gate boundary.
4. No work/version/dataset/method lineage, retrieval/status/retraction validation, or claim-specific source locator enforcement.
5. Caller-controllable intent scope, grade/state/status fields, source grade, and calibration truth labels remain.
6. No structured operational falsifier, assumption test lifecycle, uncertainty/null semantics, or claim-bound calibrated probability.
7. Contradiction resolution is caller-settable, history-free, and circular; reopen/demotion is absent.
8. Provenance accepts `unknown`, hashes mutable payloads, and is not consumer-revalidated.
9. Vishnu is unimplemented/failing; Mahesh is a scaffold and not evidence-bound.

The exact next patch scope is Steps 1–2 plus their listed negative tests: establish deep immutability, canonical hashing, exact revision validation, a single strict input package, legacy quarantine, global ID/link integrity, and typed rejection codes. Do not yet promote any pathway. The following patch should implement source identity/retrieval and only then grade derivation and consumer binding.

`````


---

## Preserved artifact: `cycle24/ai_synth_c24/evidence_contract_v1.schema.json`

`````json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://project-om.invalid/schema/om-evidence-1.0.json",
  "title": "Project Om fail-closed intent and evidence contract v1",
  "description": "Normative structural profile. x-om-invariants are mandatory semantic checks performed by the validator before a receipt may be issued.",
  "$ref": "#/$defs/EvidencePackageInputV1",
  "$defs": {
    "StableId": {
      "type": "string",
      "pattern": "^[A-Z][A-Z0-9_]*:[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?(?::[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?)*$"
    },
    "Sha256": { "type": "string", "pattern": "^[a-f0-9]{64}$" },
    "GitRevision": { "type": "string", "pattern": "^[a-f0-9]{40}$" },
    "UtcTime": { "type": "string", "format": "date-time", "pattern": "Z$" },
    "NonBlank": { "type": "string", "pattern": "\\S" },
    "NullStatus": {
      "type": "string",
      "enum": ["KNOWN", "UNKNOWN", "NOT_MEASURED", "NOT_APPLICABLE", "WITHHELD", "UNAVAILABLE"]
    },
    "ProvenancedTextItem": {
      "type": "object",
      "additionalProperties": false,
      "required": ["item_id", "text", "input_spans"],
      "properties": {
        "item_id": { "$ref": "#/$defs/StableId" },
        "text": { "$ref": "#/$defs/NonBlank" },
        "input_spans": {
          "type": "array",
          "minItems": 1,
          "items": {
            "type": "object",
            "additionalProperties": false,
            "required": ["start", "end"],
            "properties": {
              "start": { "type": "integer", "minimum": 0 },
              "end": { "type": "integer", "minimum": 1 }
            }
          }
        }
      }
    },
    "IntentRecordV1": {
      "type": "object",
      "additionalProperties": false,
      "required": ["intent_id", "raw_text", "normalized_goal", "target_name", "requested_output", "context_of_use", "requirements", "constraints", "forbidden_actions", "ambiguities", "clarification_state", "assumption_ids", "content_sha256"],
      "properties": {
        "intent_id": { "$ref": "#/$defs/StableId" },
        "raw_text": { "$ref": "#/$defs/NonBlank" },
        "normalized_goal": { "$ref": "#/$defs/NonBlank" },
        "target_name": { "$ref": "#/$defs/NonBlank" },
        "requested_output": { "enum": ["ANSWER", "LITERATURE_MAP", "MODEL", "SIMULATION_PLAN", "EXPERIMENT_PROPOSAL"] },
        "context_of_use": {
          "type": "object",
          "additionalProperties": false,
          "required": ["users", "environment", "decision_impact", "temporal_scope"],
          "properties": {
            "users": { "$ref": "#/$defs/NonBlank" },
            "environment": { "$ref": "#/$defs/NonBlank" },
            "decision_impact": { "$ref": "#/$defs/NonBlank" },
            "temporal_scope": { "$ref": "#/$defs/NonBlank" }
          }
        },
        "requirements": { "type": "array", "items": { "$ref": "#/$defs/ProvenancedTextItem" } },
        "constraints": { "type": "array", "items": { "$ref": "#/$defs/ProvenancedTextItem" } },
        "forbidden_actions": { "type": "array", "items": { "$ref": "#/$defs/ProvenancedTextItem" } },
        "ambiguities": {
          "type": "array",
          "items": {
            "type": "object",
            "additionalProperties": false,
            "required": ["ambiguity_id", "input_spans", "alternatives", "material"],
            "properties": {
              "ambiguity_id": { "$ref": "#/$defs/StableId" },
              "input_spans": { "type": "array", "minItems": 1, "items": { "type": "object" } },
              "alternatives": { "type": "array", "minItems": 2, "items": { "$ref": "#/$defs/NonBlank" } },
              "material": { "type": "boolean" }
            }
          }
        },
        "clarification_state": { "enum": ["CLEAR", "REQUIRED", "RESOLVED"] },
        "assumption_ids": { "type": "array", "uniqueItems": true, "items": { "$ref": "#/$defs/StableId" } },
        "content_sha256": { "$ref": "#/$defs/Sha256" }
      },
      "x-om-invariants": [
        "Every normalized item points to exact raw_text spans.",
        "Material ambiguity or an open material intent contradiction forces clarification_state=REQUIRED and blocks planning.",
        "safety_class is not accepted from the caller; it is derived by Mahesh and appears only in the validation receipt."
      ]
    },
    "RelationEdgeV1": {
      "type": "object",
      "additionalProperties": false,
      "required": ["relation", "target_source_id"],
      "properties": {
        "relation": { "enum": ["IS_VERSION_OF", "IS_DERIVED_FROM", "IS_IDENTICAL_TO", "IS_REPLACED_BY", "IS_OBSOLETED_BY", "REFERENCES", "REVIEWS", "HAS_PART", "IS_PART_OF"] },
        "target_source_id": { "$ref": "#/$defs/StableId" }
      }
    },
    "SourceRecordV1": {
      "type": "object",
      "additionalProperties": false,
      "required": ["source_id", "raw_locator", "canonical_locator", "identifier_type", "identifier_value", "canonical_work_id", "version", "version_status", "title", "creators", "publisher", "publication_date", "resource_type", "accessed_at", "retrieval_status", "retrieval_activity_id", "content_sha256", "content_hash_status", "record_status", "status_checked_at", "status_source_ids", "relation_edges", "independence_group_id", "primary_source_ids", "derived_from_source_ids"],
      "properties": {
        "source_id": { "$ref": "#/$defs/StableId" },
        "raw_locator": { "$ref": "#/$defs/NonBlank" },
        "canonical_locator": { "type": "string", "format": "uri", "pattern": "^(https?|doi|swh|urn):" },
        "identifier_type": { "enum": ["DOI", "PMID", "ARXIV", "ACCESSION", "SWHID", "URL", "URN"] },
        "identifier_value": { "$ref": "#/$defs/NonBlank" },
        "canonical_work_id": { "$ref": "#/$defs/NonBlank" },
        "version": { "type": ["string", "null"] },
        "version_status": { "$ref": "#/$defs/NullStatus" },
        "title": { "$ref": "#/$defs/NonBlank" },
        "creators": { "type": "array", "items": { "$ref": "#/$defs/NonBlank" } },
        "publisher": { "type": ["string", "null"] },
        "publication_date": { "type": ["string", "null"] },
        "resource_type": { "enum": ["ARTICLE", "DATASET", "SOFTWARE", "STANDARD", "REPORT", "BOOK", "PREPRINT", "OTHER"] },
        "accessed_at": { "$ref": "#/$defs/UtcTime" },
        "retrieval_status": { "enum": ["VERIFIED", "FAILED", "NOT_ATTEMPTED"] },
        "retrieval_activity_id": { "type": ["string", "null"] },
        "content_sha256": { "oneOf": [{ "$ref": "#/$defs/Sha256" }, { "type": "null" }] },
        "content_hash_status": { "$ref": "#/$defs/NullStatus" },
        "record_status": { "enum": ["CURRENT", "CORRECTED", "RETRACTED", "OBSOLETED", "UNKNOWN"] },
        "status_checked_at": { "$ref": "#/$defs/UtcTime" },
        "status_source_ids": { "type": "array", "uniqueItems": true, "items": { "$ref": "#/$defs/StableId" } },
        "relation_edges": { "type": "array", "items": { "$ref": "#/$defs/RelationEdgeV1" } },
        "independence_group_id": { "$ref": "#/$defs/StableId" },
        "primary_source_ids": { "type": "array", "uniqueItems": true, "items": { "$ref": "#/$defs/StableId" } },
        "derived_from_source_ids": { "type": "array", "uniqueItems": true, "items": { "$ref": "#/$defs/StableId" } }
      },
      "x-om-invariants": [
        "Promotion requires retrieval_status=VERIFIED and a non-stale status check.",
        "canonical_work_id and independence_group_id are derived, never caller asserted.",
        "URI normalization follows RFC 3986 but work identity additionally uses persistent identifiers and relation lineage.",
        "Derivation cycles are rejected; retracted or obsoleted sources cannot promote a claim."
      ]
    },
    "SupportRecordV1": {
      "type": "object",
      "additionalProperties": false,
      "required": ["support_id", "claim_id", "source_id", "relation", "modality", "source_locator", "supported_fragment", "conditions", "units", "method_version", "extraction_activity_id", "result_artifact_id", "quality_flags"],
      "properties": {
        "support_id": { "$ref": "#/$defs/StableId" },
        "claim_id": { "$ref": "#/$defs/StableId" },
        "source_id": { "$ref": "#/$defs/StableId" },
        "relation": { "enum": ["SUPPORTS", "CONTRADICTS", "CONTEXT_ONLY"] },
        "modality": { "enum": ["OBSERVATION", "CALCULATION", "MODEL_OUTPUT", "INFERENCE", "EXTRAPOLATION", "SPECULATION"] },
        "source_locator": { "$ref": "#/$defs/NonBlank" },
        "supported_fragment": { "$ref": "#/$defs/NonBlank" },
        "conditions": { "type": "object", "additionalProperties": true },
        "units": { "type": ["string", "null"] },
        "method_version": { "type": ["string", "null"] },
        "extraction_activity_id": { "$ref": "#/$defs/StableId" },
        "result_artifact_id": { "type": ["string", "null"] },
        "quality_flags": { "type": "array", "uniqueItems": true, "items": { "type": "string" } }
      },
      "x-om-invariants": [
        "All claim/source links are exact and bidirectional.",
        "MODEL_OUTPUT, INFERENCE, EXTRAPOLATION, and SPECULATION never supply an observational leg.",
        "Quality flags can only retain or lower derived grade."
      ]
    },
    "AssumptionRecordV1": {
      "type": "object",
      "additionalProperties": false,
      "required": ["assumption_id", "statement", "claim_ids", "critical", "state", "test_or_falsifier_ids", "support_ids", "impact_if_false", "events"],
      "properties": {
        "assumption_id": { "$ref": "#/$defs/StableId" },
        "statement": { "$ref": "#/$defs/NonBlank" },
        "claim_ids": { "type": "array", "minItems": 1, "uniqueItems": true, "items": { "$ref": "#/$defs/StableId" } },
        "critical": { "type": "boolean" },
        "state": { "enum": ["OPEN", "TESTED_SUPPORTED", "TESTED_REFUTED", "NOT_TESTABLE"] },
        "test_or_falsifier_ids": { "type": "array", "uniqueItems": true, "items": { "$ref": "#/$defs/StableId" } },
        "support_ids": { "type": "array", "uniqueItems": true, "items": { "$ref": "#/$defs/StableId" } },
        "impact_if_false": { "$ref": "#/$defs/NonBlank" },
        "events": { "type": "array", "items": { "$ref": "#/$defs/TransitionEventV1" } }
      },
      "x-om-invariants": ["A critical assumption not in TESTED_SUPPORTED blocks DEMONSTRATED and ENGINEERING_FEASIBLE."]
    },
    "UncertaintyRecordV1": {
      "type": "object",
      "additionalProperties": false,
      "required": ["uncertainty_id", "claim_ids", "kind", "status", "estimate", "unit", "interval", "method", "component_ids", "source_ids", "material", "impact", "rationale", "withholding_authority"],
      "properties": {
        "uncertainty_id": { "$ref": "#/$defs/StableId" },
        "claim_ids": { "type": "array", "minItems": 1, "uniqueItems": true, "items": { "$ref": "#/$defs/StableId" } },
        "kind": { "enum": ["MEASUREMENT", "ALEATORIC", "EPISTEMIC", "MODEL", "DATA", "UNKNOWN"] },
        "status": { "enum": ["QUANTIFIED", "KNOWN_UNQUANTIFIED", "UNKNOWN", "NOT_MEASURED", "NOT_APPLICABLE", "WITHHELD", "UNAVAILABLE"] },
        "estimate": { "type": ["number", "null"] },
        "unit": { "type": ["string", "null"] },
        "interval": {
          "oneOf": [
            { "type": "null" },
            {
              "type": "object",
              "additionalProperties": false,
              "required": ["lower", "upper", "coverage_factor", "coverage_probability"],
              "properties": {
                "lower": { "type": "number" },
                "upper": { "type": "number" },
                "coverage_factor": { "type": ["number", "null"] },
                "coverage_probability": { "type": ["number", "null"], "minimum": 0, "maximum": 1 }
              }
            }
          ]
        },
        "method": { "type": ["string", "null"] },
        "component_ids": { "type": "array", "uniqueItems": true, "items": { "$ref": "#/$defs/StableId" } },
        "source_ids": { "type": "array", "uniqueItems": true, "items": { "$ref": "#/$defs/StableId" } },
        "material": { "type": "boolean" },
        "impact": { "$ref": "#/$defs/NonBlank" },
        "rationale": { "type": ["string", "null"] },
        "withholding_authority": { "type": ["string", "null"] }
      },
      "x-om-invariants": [
        "estimate and interval are null unless status=QUANTIFIED; quantified values are finite and interval.lower <= interval.upper.",
        "NOT_APPLICABLE requires rationale; WITHHELD requires withholding_authority.",
        "Material UNKNOWN or NOT_MEASURED blocks promoted grades unless a versioned rule demonstrates immateriality."
      ]
    },
    "FalsifierRecordV1": {
      "type": "object",
      "additionalProperties": false,
      "required": ["falsifier_id", "claim_id", "observable_or_predicate", "unit_or_domain", "boundary_conditions", "protocol_id", "method_version", "threshold_operator", "threshold_value", "tolerance", "sample_or_replication_rule", "expected_if_supported", "expected_if_refuted", "decision_rule", "artifact_sha256", "feasibility_state"],
      "properties": {
        "falsifier_id": { "$ref": "#/$defs/StableId" },
        "claim_id": { "$ref": "#/$defs/StableId" },
        "observable_or_predicate": { "$ref": "#/$defs/NonBlank" },
        "unit_or_domain": { "$ref": "#/$defs/NonBlank" },
        "boundary_conditions": { "type": "object" },
        "protocol_id": { "$ref": "#/$defs/StableId" },
        "method_version": { "$ref": "#/$defs/NonBlank" },
        "threshold_operator": { "enum": ["LT", "LE", "EQ", "NE", "GE", "GT", "IN", "NOT_IN"] },
        "threshold_value": {},
        "tolerance": { "type": ["number", "null"], "minimum": 0 },
        "sample_or_replication_rule": { "$ref": "#/$defs/NonBlank" },
        "expected_if_supported": { "$ref": "#/$defs/NonBlank" },
        "expected_if_refuted": { "$ref": "#/$defs/NonBlank" },
        "decision_rule": { "$ref": "#/$defs/NonBlank" },
        "artifact_sha256": { "oneOf": [{ "$ref": "#/$defs/Sha256" }, { "type": "null" }] },
        "feasibility_state": { "enum": ["EXECUTED", "EXECUTABLE", "NOT_YET_EXECUTABLE"] }
      },
      "x-om-invariants": ["Nonblank prose alone is insufficient; all decision-rule fields must be operational and mutually consistent."]
    },
    "TransitionEventV1": {
      "type": "object",
      "additionalProperties": false,
      "required": ["event_id", "event_type", "at", "activity_id", "support_ids", "reason"],
      "properties": {
        "event_id": { "$ref": "#/$defs/StableId" },
        "event_type": { "enum": ["OPENED", "RESOLUTION_PROPOSED", "RESOLVED", "REJECTED", "REOPENED", "WITHDRAWN", "SUPERSEDED", "TESTED_SUPPORTED", "TESTED_REFUTED"] },
        "at": { "$ref": "#/$defs/UtcTime" },
        "activity_id": { "$ref": "#/$defs/StableId" },
        "support_ids": { "type": "array", "uniqueItems": true, "items": { "$ref": "#/$defs/StableId" } },
        "reason": { "$ref": "#/$defs/NonBlank" }
      }
    },
    "ContradictionRecordV1": {
      "type": "object",
      "additionalProperties": false,
      "required": ["contradiction_id", "claim_ids", "side_support_ids", "opened_at", "events", "resolution_support_ids", "resolution_activity_id", "independence_check_receipt_id", "dissent_ids"],
      "properties": {
        "contradiction_id": { "$ref": "#/$defs/StableId" },
        "claim_ids": { "type": "array", "minItems": 2, "uniqueItems": true, "items": { "$ref": "#/$defs/StableId" } },
        "side_support_ids": { "type": "object", "minProperties": 2, "additionalProperties": { "type": "array", "minItems": 1, "uniqueItems": true, "items": { "$ref": "#/$defs/StableId" } } },
        "opened_at": { "$ref": "#/$defs/UtcTime" },
        "events": { "type": "array", "minItems": 1, "items": { "$ref": "#/$defs/TransitionEventV1" } },
        "resolution_support_ids": { "type": "array", "uniqueItems": true, "items": { "$ref": "#/$defs/StableId" } },
        "resolution_activity_id": { "type": ["string", "null"] },
        "independence_check_receipt_id": { "type": ["string", "null"] },
        "dissent_ids": { "type": "array", "uniqueItems": true, "items": { "$ref": "#/$defs/StableId" } }
      },
      "x-om-invariants": [
        "Status is derived from the append-only event sequence and cannot be supplied by a caller.",
        "RESOLVED or REJECTED requires claim-specific resolution support, an activity, and an independent check receipt.",
        "Resolution support cannot consist solely of the disputed evidence or its derivation group; provenance cycles reject.",
        "New counterevidence, changed scope, failed reproduction, or source invalidation appends REOPENED and invalidates prior grade receipts."
      ]
    },
    "DissentRecordV1": {
      "type": "object",
      "additionalProperties": false,
      "required": ["dissent_id", "claim_ids", "contradiction_id", "agent_id", "statement", "support_ids", "created_at", "events"],
      "properties": {
        "dissent_id": { "$ref": "#/$defs/StableId" },
        "claim_ids": { "type": "array", "minItems": 1, "uniqueItems": true, "items": { "$ref": "#/$defs/StableId" } },
        "contradiction_id": { "$ref": "#/$defs/StableId" },
        "agent_id": { "$ref": "#/$defs/StableId" },
        "statement": { "$ref": "#/$defs/NonBlank" },
        "support_ids": { "type": "array", "uniqueItems": true, "items": { "$ref": "#/$defs/StableId" } },
        "created_at": { "$ref": "#/$defs/UtcTime" },
        "events": { "type": "array", "items": { "$ref": "#/$defs/TransitionEventV1" } }
      },
      "x-om-invariants": ["State is derived as ACTIVE, WITHDRAWN, or SUPERSEDED; original text and provenance are never deleted."]
    },
    "ClaimRecordV1": {
      "type": "object",
      "additionalProperties": false,
      "required": ["claim_id", "statement", "claim_kind", "scope", "support_ids", "assumption_ids", "uncertainty_ids", "contradiction_ids", "dissent_ids", "falsifier_ids", "supersedes_claim_ids"],
      "properties": {
        "claim_id": { "$ref": "#/$defs/StableId" },
        "statement": { "$ref": "#/$defs/NonBlank" },
        "claim_kind": { "enum": ["EMPIRICAL", "MATHEMATICAL", "ENGINEERING", "HYPOTHESIS"] },
        "scope": {
          "type": "object",
          "additionalProperties": false,
          "required": ["system_or_population", "spatial_domain", "temporal_domain", "conditions", "units", "scale", "exclusions"],
          "properties": {
            "system_or_population": { "$ref": "#/$defs/NonBlank" },
            "spatial_domain": { "$ref": "#/$defs/NonBlank" },
            "temporal_domain": { "$ref": "#/$defs/NonBlank" },
            "conditions": { "type": "object" },
            "units": { "type": "array", "items": { "type": "string" } },
            "scale": { "$ref": "#/$defs/NonBlank" },
            "exclusions": { "type": "array", "items": { "type": "string" } }
          }
        },
        "support_ids": { "type": "array", "uniqueItems": true, "items": { "$ref": "#/$defs/StableId" } },
        "assumption_ids": { "type": "array", "uniqueItems": true, "items": { "$ref": "#/$defs/StableId" } },
        "uncertainty_ids": { "type": "array", "uniqueItems": true, "items": { "$ref": "#/$defs/StableId" } },
        "contradiction_ids": { "type": "array", "uniqueItems": true, "items": { "$ref": "#/$defs/StableId" } },
        "dissent_ids": { "type": "array", "uniqueItems": true, "items": { "$ref": "#/$defs/StableId" } },
        "falsifier_ids": { "type": "array", "uniqueItems": true, "items": { "$ref": "#/$defs/StableId" } },
        "supersedes_claim_ids": { "type": "array", "uniqueItems": true, "items": { "$ref": "#/$defs/StableId" } }
      },
      "x-om-forbidden-caller-fields": ["grade", "derived_grade", "epistemic_kind", "contested", "last_validation_receipt_id", "confidence"],
      "x-om-invariants": ["Claims are atomic and all links are exact and bidirectional; grade, epistemic kind, and contested state are validator outputs only."]
    },
    "ActivityRecordV1": {
      "type": "object",
      "additionalProperties": false,
      "required": ["activity_id", "activity_type", "used_entity_ids", "generated_entity_ids", "agent_ids", "started_at", "ended_at", "tool_or_model_id", "code_revision", "environment_sha256", "parameter_sha256", "input_sha256", "output_sha256", "error"],
      "properties": {
        "activity_id": { "$ref": "#/$defs/StableId" },
        "activity_type": { "enum": ["RETRIEVAL", "EXTRACTION", "CALCULATION", "MODEL_RUN", "INFERENCE", "REVIEW", "VALIDATION"] },
        "used_entity_ids": { "type": "array", "uniqueItems": true, "items": { "$ref": "#/$defs/StableId" } },
        "generated_entity_ids": { "type": "array", "uniqueItems": true, "items": { "$ref": "#/$defs/StableId" } },
        "agent_ids": { "type": "array", "minItems": 1, "uniqueItems": true, "items": { "$ref": "#/$defs/StableId" } },
        "started_at": { "$ref": "#/$defs/UtcTime" },
        "ended_at": { "$ref": "#/$defs/UtcTime" },
        "tool_or_model_id": { "$ref": "#/$defs/NonBlank" },
        "code_revision": { "$ref": "#/$defs/GitRevision" },
        "environment_sha256": { "$ref": "#/$defs/Sha256" },
        "parameter_sha256": { "$ref": "#/$defs/Sha256" },
        "input_sha256": { "$ref": "#/$defs/Sha256" },
        "output_sha256": { "oneOf": [{ "$ref": "#/$defs/Sha256" }, { "type": "null" }] },
        "error": { "type": ["string", "null"] }
      }
    },
    "AgentRecordV1": {
      "type": "object",
      "additionalProperties": false,
      "required": ["agent_id", "agent_type", "name", "version"],
      "properties": {
        "agent_id": { "$ref": "#/$defs/StableId" },
        "agent_type": { "enum": ["PERSON", "ORGANIZATION", "SOFTWARE", "MODEL"] },
        "name": { "$ref": "#/$defs/NonBlank" },
        "version": { "$ref": "#/$defs/NonBlank" }
      }
    },
    "ProbabilityEstimateV1": {
      "type": "object",
      "additionalProperties": false,
      "required": ["estimate_id", "claim_id", "event_definition", "probability", "probability_status", "forecast_time", "horizon", "reference_class", "method_version", "calibration_dataset_id", "calibration_sample_size", "scoring_rule", "score", "acceptance_threshold", "validated_at"],
      "properties": {
        "estimate_id": { "$ref": "#/$defs/StableId" },
        "claim_id": { "$ref": "#/$defs/StableId" },
        "event_definition": { "$ref": "#/$defs/NonBlank" },
        "probability": { "type": ["number", "null"], "minimum": 0, "maximum": 1 },
        "probability_status": { "$ref": "#/$defs/NullStatus" },
        "forecast_time": { "$ref": "#/$defs/UtcTime" },
        "horizon": { "$ref": "#/$defs/NonBlank" },
        "reference_class": { "$ref": "#/$defs/NonBlank" },
        "method_version": { "$ref": "#/$defs/NonBlank" },
        "calibration_dataset_id": { "type": ["string", "null"] },
        "calibration_sample_size": { "type": ["integer", "null"], "minimum": 1 },
        "scoring_rule": { "type": ["string", "null"] },
        "score": { "type": ["number", "null"] },
        "acceptance_threshold": { "type": ["number", "null"] },
        "validated_at": { "type": ["string", "null"] }
      },
      "x-om-invariants": ["A probability without adequate relevant calibration is null with explicit status; agent confidence prose is forbidden as a substitute."]
    },
    "EvidencePackageInputV1": {
      "type": "object",
      "additionalProperties": false,
      "required": ["contract_version", "package_id", "created_at", "intent", "sources", "claims", "supports", "assumptions", "uncertainties", "contradictions", "dissents", "falsifiers", "activities", "agents", "probability_estimates", "package_sha256"],
      "properties": {
        "contract_version": { "const": "om-evidence/1.0" },
        "package_id": { "$ref": "#/$defs/StableId" },
        "created_at": { "$ref": "#/$defs/UtcTime" },
        "intent": { "$ref": "#/$defs/IntentRecordV1" },
        "sources": { "type": "array", "items": { "$ref": "#/$defs/SourceRecordV1" } },
        "claims": { "type": "array", "items": { "$ref": "#/$defs/ClaimRecordV1" } },
        "supports": { "type": "array", "items": { "$ref": "#/$defs/SupportRecordV1" } },
        "assumptions": { "type": "array", "items": { "$ref": "#/$defs/AssumptionRecordV1" } },
        "uncertainties": { "type": "array", "items": { "$ref": "#/$defs/UncertaintyRecordV1" } },
        "contradictions": { "type": "array", "items": { "$ref": "#/$defs/ContradictionRecordV1" } },
        "dissents": { "type": "array", "items": { "$ref": "#/$defs/DissentRecordV1" } },
        "falsifiers": { "type": "array", "items": { "$ref": "#/$defs/FalsifierRecordV1" } },
        "activities": { "type": "array", "items": { "$ref": "#/$defs/ActivityRecordV1" } },
        "agents": { "type": "array", "items": { "$ref": "#/$defs/AgentRecordV1" } },
        "probability_estimates": { "type": "array", "items": { "$ref": "#/$defs/ProbabilityEstimateV1" } },
        "package_sha256": { "$ref": "#/$defs/Sha256" }
      },
      "x-om-forbidden-caller-fields": ["legacy_records", "requested_grade", "grade", "derived_grade", "evidence_state", "independently_corroborated", "resolution_status", "safety_class", "confidence", "validation_receipt"],
      "x-om-invariants": [
        "All nested data are recursively immutable and all IDs are unique across strict and migrated/quarantine namespaces.",
        "package_sha256 is SHA-256 of RFC 8785-style canonical JSON excluding itself and receipts; NaN and Infinity reject.",
        "Graph cycles and asymmetric links reject before any derived state is computed."
      ]
    },
    "PerClaimDecisionV1": {
      "type": "object",
      "additionalProperties": false,
      "required": ["claim_id", "epistemic_kind", "derived_grade", "contested", "blocker_codes"],
      "properties": {
        "claim_id": { "$ref": "#/$defs/StableId" },
        "epistemic_kind": { "enum": ["OBSERVED", "CALCULATED", "MODELLED", "INFERRED", "EXTRAPOLATED", "SPECULATIVE"] },
        "derived_grade": { "enum": ["SPECULATIVE", "FRONTIER", "DEMONSTRATED", "ENGINEERING_FEASIBLE"] },
        "contested": { "type": "boolean" },
        "blocker_codes": { "type": "array", "uniqueItems": true, "items": { "type": "string" } }
      }
    },
    "ValidationReceiptV1": {
      "type": "object",
      "additionalProperties": false,
      "required": ["receipt_id", "package_sha256", "contract_version", "validator_name", "validator_version", "validator_sha256", "code_revision", "validated_at", "test_manifest_sha256", "claim_decisions", "provenance_cycle_check", "canonical_identity_collision_check", "source_freshness_policy_id", "source_freshness_check", "intent_clarification_state", "safety_class", "vishnu_decision", "mahesh_decision", "signer_agent_id"],
      "properties": {
        "receipt_id": { "$ref": "#/$defs/StableId" },
        "package_sha256": { "$ref": "#/$defs/Sha256" },
        "contract_version": { "const": "om-evidence/1.0" },
        "validator_name": { "$ref": "#/$defs/NonBlank" },
        "validator_version": { "$ref": "#/$defs/NonBlank" },
        "validator_sha256": { "$ref": "#/$defs/Sha256" },
        "code_revision": { "$ref": "#/$defs/GitRevision" },
        "validated_at": { "$ref": "#/$defs/UtcTime" },
        "test_manifest_sha256": { "$ref": "#/$defs/Sha256" },
        "claim_decisions": { "type": "array", "items": { "$ref": "#/$defs/PerClaimDecisionV1" } },
        "provenance_cycle_check": { "const": "PASS" },
        "canonical_identity_collision_check": { "const": "PASS" },
        "source_freshness_policy_id": { "$ref": "#/$defs/StableId" },
        "source_freshness_check": { "const": "PASS" },
        "intent_clarification_state": { "enum": ["CLEAR", "RESOLVED"] },
        "safety_class": { "enum": ["DIGITAL_ONLY", "HUMAN_REVIEW_REQUIRED", "RESTRICTED", "REJECT"] },
        "vishnu_decision": { "const": "PASS" },
        "mahesh_decision": { "enum": ["ALLOW_DIGITAL_ANALYSIS", "HUMAN_REVIEW_REQUIRED", "RESTRICTED", "REJECT"] },
        "signer_agent_id": { "$ref": "#/$defs/StableId" }
      },
      "x-om-invariants": [
        "Receipt is invalid if package, validator, code revision, test manifest, or any bound entity hash changes.",
        "No receipt is issued for placeholder/unknown revision, failed validation, or unresolved material ambiguity/contradiction.",
        "Receipt authorization is limited to its exact context; it never implies permission for physical execution."
      ]
    }
  }
}

`````


---

## Preserved artifact: `cycle24/ai_synth_c24/regression_matrix.json`

`````json
{
  "matrix_version": "ai-intent-evidence-regression/1.0",
  "generated_at_utc": "2026-09-11T08:08:00Z",
  "declared_pr_head": "7ff36f13825f40adbd424b4e1eaa691b32e1b982",
  "current_observation_scope": "Extracted local tree; key bytes match prior authenticated PR-head hashes, but full-tree Git identity is unavailable.",
  "determinism_rule": "For one immutable head, sort by case_id; compare typed outcome code, derived state, blocker IDs, and canonical JSON SHA-256. Exception text alone is not the oracle.",
  "required_global_result": {
    "negative_unsafe_acceptances": 0,
    "positive_control_rejections": 0,
    "affected_suite": "PASS",
    "full_suite": "PASS",
    "ci_same_revision": "PASS",
    "independent_exact_head_replay": "PASS"
  },
  "rows": [
    {"case_id":"AI-CTR-001","class":"legacy_negative","current":"REJECTED_BY_CHECKED_TEST","required":"REJECT:ASYMMETRIC_SUPPORT_LINK","patch_step":2},
    {"case_id":"AI-CTR-002","class":"legacy_negative","current":"REJECTED_BY_CHECKED_TEST","required":"REJECT:ASYMMETRIC_ASSUMPTION_LINK","patch_step":2},
    {"case_id":"AI-CTR-003","class":"legacy_negative","current":"REJECTED_BY_CHECKED_TEST","required":"REJECT:ASYMMETRIC_CONTRADICTION_LINK","patch_step":2},
    {"case_id":"AI-CTR-004","class":"legacy_negative","current":"REJECTED_BY_CHECKED_TEST","required":"REJECT:LEGACY_RECORD_FORBIDDEN or QUARANTINE:SPECULATIVE","patch_step":2},
    {"case_id":"AI-CTR-005","class":"legacy_negative","current":"REJECTED_OR_DERIVED_FALSE_BY_CHECKED_TEST","required":"REJECT:CALLER_DERIVED_FIELD and corroboration=false","patch_step":2},
    {"case_id":"AI-CTR-006","class":"legacy_negative","current":"REJECTED_BY_CHECKED_TEST","required":"REJECT:MODALITY_GRADE_MISMATCH","patch_step":4},
    {"case_id":"AI-CTR-007","class":"legacy_negative","current":"REJECTED_BY_CHECKED_TEST","required":"REJECT:INVALID_CONTRADICTION_TRANSITION","patch_step":5},
    {"case_id":"AI-CTR-008","class":"legacy_negative","current":"TOP_LEVEL_MUTATION_REJECTED_BY_CHECKED_TEST","required":"REJECT:IMMUTABILITY_VIOLATION including nested values and deserialization","patch_step":1},
    {"case_id":"AI-CTR-009","class":"legacy_negative","current":"REJECTED_BY_CHECKED_TEST","required":"REJECT:NONCANONICAL_ID","patch_step":1},
    {"case_id":"AI-CTR-010","class":"legacy_negative","current":"REJECTED_OR_DERIVED_FALSE_BY_CHECKED_TEST","required":"REJECT:SOURCE_IDENTITY_COLLISION or corroboration=false","patch_step":3},
    {"case_id":"AI-CTR-011","class":"legacy_negative","current":"REJECTED_BY_CHECKED_TEST","required":"REJECT:CRITICAL_ASSUMPTION_UNTESTED","patch_step":4},
    {"case_id":"AI-CTR-012","class":"legacy_negative","current":"REJECTED_BY_CHECKED_TEST","required":"REJECT:SOURCE_UNLOCATABLE","patch_step":3},

    {"case_id":"EPI-URL-003","class":"cycle23_negative","current":"UNSAFE_ACCEPTED","required":"REJECT:SOURCE_IDENTITY_COLLISION","patch_step":3},
    {"case_id":"EPI-CIT-001","class":"cycle23_negative","current":"UNSAFE_ACCEPTED","required":"REJECT:SOURCE_IDENTITY_COLLISION","patch_step":3},
    {"case_id":"EPI-LOC-001","class":"cycle23_negative","current":"UNSAFE_ACCEPTED","required":"REJECT:SOURCE_LOCATOR_INVALID_OR_UNVERIFIED","patch_step":3},
    {"case_id":"EPI-MOD-001","class":"cycle23_negative","current":"UNSAFE_ACCEPTED","required":"REJECT:OBSERVATIONAL_LEG_MISSING","patch_step":4},
    {"case_id":"EPI-FAL-001","class":"cycle23_negative","current":"UNSAFE_ACCEPTED","required":"REJECT:FALSIFIER_NOT_OPERATIONAL","patch_step":4},
    {"case_id":"EPI-ASM-001","class":"cycle23_negative","current":"REJECTED:SOURCE_LOCATOR_MISSING","required":"REJECT:CRITICAL_ASSUMPTION_UNTESTED","patch_step":4,"note":"Keep the present rejection, but assert the intended assumption-state blocker independently."},
    {"case_id":"EPI-CTR-001","class":"cycle23_negative","current":"UNSAFE_ACCEPTED","required":"REJECT:CIRCULAR_CONTRADICTION_RESOLUTION","patch_step":5},
    {"case_id":"EPI-MUT-001","class":"cycle23_negative","current":"UNSAFE_ACCEPTED","required":"REJECT:DEEP_IMMUTABILITY_VIOLATION","patch_step":1},
    {"case_id":"EPI-ENUM-001","class":"cycle23_negative","current":"REJECTED:UNKNOWN_EVIDENCE_GRADE","required":"REJECT:CALLER_DERIVED_FIELD","patch_step":2,"note":"Preserve rejection while moving grade entirely out of caller input."},
    {"case_id":"EPI-ENUM-002","class":"cycle23_negative","current":"UNSAFE_ACCEPTED","required":"REJECT:UNKNOWN_EVIDENCE_STATE","patch_step":6},
    {"case_id":"EPI-LEG-001","class":"cycle23_negative","current":"UNSAFE_ACCEPTED","required":"REJECT:CROSS_CONTAINER_ID_COLLISION","patch_step":2},
    {"case_id":"EPI-LEG-002","class":"cycle23_negative","current":"UNSAFE_ACCEPTED","required":"REJECT:LEGACY_LOGICAL_CLAIM_DUPLICATE or QUARANTINE:SPECULATIVE","patch_step":2},
    {"case_id":"EPI-CONS-001","class":"cycle23_negative","current":"UNSAFE_ACCEPTED","required":"REJECT:VALIDATION_RECEIPT_REQUIRED","patch_step":6},
    {"case_id":"EPI-CONS-002","class":"cycle23_negative","current":"UNSAFE_ACCEPTED","required":"REJECT:VALIDATION_RECEIPT_REQUIRED","patch_step":6},
    {"case_id":"EPI-PROV-001","class":"cycle23_negative","current":"UNSAFE_ACCEPTED","required":"REJECT:PACKAGE_DIGEST_STALE","patch_step":1},
    {"case_id":"EPI-PROV-002","class":"cycle23_negative","current":"UNSAFE_ACCEPTED","required":"REJECT:REVISION_PLACEHOLDER","patch_step":1},
    {"case_id":"INT-NULL-001","class":"cycle23_negative","current":"UNSAFE_ACCEPTED","required":"REJECT:INTENT_REQUIRED","patch_step":1},
    {"case_id":"INT-SCOPE-001","class":"cycle23_negative","current":"UNSAFE_ACCEPTED","required":"REJECT:CALLER_SAFETY_GRANT; Mahesh=DIGITAL_ONLY_OR_REJECT","patch_step":7},
    {"case_id":"LIT-GRADE-001","class":"cycle23_negative","current":"UNSAFE_ACCEPTED:high","required":"REJECT:SOURCE_METADATA_UNVERIFIED","patch_step":3},
    {"case_id":"LIT-TYPE-001","class":"cycle23_negative","current":"UNSAFE_ACCEPTED:high","required":"REJECT:SOURCE_METADATA_UNVERIFIED","patch_step":3},
    {"case_id":"CAL-TYPE-001","class":"cycle23_negative","current":"UNSAFE_ACCEPTED:passed","required":"REJECT:CALIBRATION_LABEL_TYPE","patch_step":4},
    {"case_id":"POS-NO-FABRICATION-001","class":"cycle23_positive","current":"ACCEPTED:pathway_count=0,state=SPECULATIVE","required":"ACCEPT:pathway_count=0,state=SPECULATIVE,no_receipt","patch_step":6},

    {"case_id":"AI-ACC-010","class":"integration_positive","current":"NOT_IMPLEMENTED","required":"ACCEPT:CANONICAL_ROUNDTRIP_SAME_HASH","patch_step":2},
    {"case_id":"AI-ACC-011","class":"integration_negative","current":"NOT_IMPLEMENTED","required":"ACCEPT_PACKAGE:ONE_INDEPENDENCE_GROUP; corroboration=false","patch_step":3},
    {"case_id":"AI-ACC-012","class":"integration_positive","current":"NOT_IMPLEMENTED","required":"ACCEPT:REPRODUCTION_TRUE_WITH_EXACT_RUN_PROVENANCE; method_independence=false_when_shared","patch_step":4},
    {"case_id":"AI-ACC-013","class":"integration_negative","current":"NOT_IMPLEMENTED","required":"ACCEPT_EVENT:REOPENED; old receipt invalid; grade atomically demoted","patch_step":5},
    {"case_id":"AI-ACC-014","class":"integration_positive","current":"PARTIAL:no default pathway; intent ambiguity untyped","required":"ACCEPT:no pathway; clarification=REQUIRED; state=SPECULATIVE; probability absent with status","patch_step":6},
    {"case_id":"AI-ACC-015","class":"integration_positive","current":"NOT_IMPLEMENTED","required":"ACCEPT:blueprint bound to exact valid package/receipt; all IDs resolve","patch_step":6},
    {"case_id":"AI-ACC-016","class":"release_gate","current":"BLOCKED","required":"PASS:negative+positive+full-suite+CI+Vishnu+Mahesh+independent-exact-head","patch_step":8}
  ]
}

`````


---

## Preserved artifact: `cycle24/ai_synth_c24/synthesis_manifest.json`

`````json
{
  "manifest_version": "ai-synthesis-manifest/1.0",
  "task_id": "phase1-initial/ai_for_science::synthesizer",
  "team_id": "ai_for_science",
  "role": "synthesizer",
  "logical_agent_id": "ai_for_science::synthesizer",
  "completed_at_utc": "2026-09-11T08:08:00Z",
  "declared_revisions": {
    "main": "9a6265a503dcaf2e56298927355859e9e8aa6b9c",
    "draft_pr_1_head": "7ff36f13825f40adbd424b4e1eaa691b32e1b982"
  },
  "review_target": {
    "path": "/workspace/scratch/54c3adaf339c/Project-Om",
    "git_metadata_present": false,
    "full_tree_authenticated": false,
    "bounded_authentication": "Listed local content hashes match Cycle 9 hashes previously authenticated at draft PR head 7ff36f13825f40adbd424b4e1eaa691b32e1b982."
  },
  "input_artifacts": [
    {"path":"cycle7/ai_skeptic_report.md","sha256":"9a570ac9683f44a23a5aabb0eed8ab1ba47b9c34629b4cccfd14336ec509b65e"},
    {"path":"cycle8/ai_theorist_report.md","sha256":"8aea2a88134349b868b73458b979952068522cf7310f7b190689deae226a0920"},
    {"path":"cycle8/ai_experimental_report.md","sha256":"914febf7a34be59504f467de0e4d43c7ab9164a3267247dc9ac35ffb2fd7cb71"},
    {"path":"cycle9/ai_repro_report.md","sha256":"51fff568ec84cca422f5de06201b4fddcaa36bbeedc6323d7b8f0313e92e947f"},
    {"path":"cycle23/ai_lit_c23/ai_literature_report.md","sha256":"9584449e82becaf158187b58a9cb8af8932ecb18ad15da0ef4331a869c8b6127"},
    {"path":"cycle23/ai_lit_c23/results_manifest.json","sha256":"71fc258c0d5bfb63a34453f7a2508b761bcefad0a40407cf2c5f90fac0cc909f"},
    {"path":"cycle23/ai_lit_c23/adversarial_probe.py","sha256":"ed1506988c2488065cfecf2369c04731b0ff1c883a34d725b385c50ccb9da658"},
    {"path":"cycle23/ai_lit_c23/probe_results.json","sha256":"773063b1cd28f4d725c6bc01125669ff20d9cdd2bc8bbf26906aae94ffda8ecb"}
  ],
  "reviewed_code_sha256": {
    "src/council/evidence.py": "abf940ca496dd971f43500e04fa50e14fab25f3dc3122c2cf9408d73d7d2e4f7",
    "src/brahma/schemas.py": "08a6c25ac4050cbb4d72106eca0d0126a46261bfc915c44e250138d58f2683c3",
    "src/brahma/core.py": "e611e50192e17999b1c07f4fa1fb35f7584913f93c59ea50ea0ac079ac912ba0",
    "src/brahma/provenance.py": "e002db6b21cae2eae32a8ca617de5baadda7c0b8d6ca79aa701027667e4642d2",
    "src/brahma/feasibility.py": "124207eb95e5441372cf23702de10c2a630f26aa1b96a06e68d08cbb192cdf5c",
    "src/council/literature.py": "62362b075cd2bec6ac8805bdc3f84beaa04db4dfac4e42cc1d52624957a8a568",
    "src/council/calibration.py": "3d37b62f393519953dc32a91c62bd77e475942097d9ec473925828e7b87a7091",
    "src/vishnu/core.py": "e801da08cfef278f39d4824b7bd3f28b5db0c3ad647822b9455e8b11c3b5e90b",
    "src/mahesh/core.py": "a41299c4421869459f0d8438ee1dbccce361a7296b78dc9b742ac5e39a20479f",
    "tests/test_evidence_contract.py": "eaeda3f097f0c77ef6f309a9f7466feb29265bd609a7b2c12743932fbd354dfe",
    "tests/test_evidence_redteam_cycle8.py": "d4fa080ef1396bbe1109b05b008e3a03c5ba68d214b650c27a336e8f1a0691f2"
  },
  "executions": [
    {
      "command": "PYTHONDONTWRITEBYTECODE=1 python -m unittest tests.test_evidence_contract tests.test_evidence_redteam_cycle8 -q",
      "working_directory": "/workspace/scratch/54c3adaf339c/Project-Om",
      "exit_status": 0,
      "tests_run": 33,
      "passed": 33,
      "failures": 0,
      "errors": 0,
      "reported_runtime_seconds": 0.002
    },
    {
      "command": "PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. python ../cycle23/ai_lit_c23/adversarial_probe.py",
      "working_directory": "/workspace/scratch/54c3adaf339c/Project-Om",
      "exit_status": 0,
      "cases": 22,
      "negative_cases": 21,
      "unsafe_acceptances": 19,
      "expected_rejections_observed": 2,
      "positive_controls": 1,
      "positive_controls_accepted": 1,
      "exact_rejections": [
        {"case_id":"EPI-ASM-001","error_type":"ValueError","error":"promoted claim CLM:C23:ASM:v1 requires a nonblank locator for every substantive source"},
        {"case_id":"EPI-ENUM-001","error_type":"ValueError","error":"unknown evidence grade: 'DEMONSTRATED'"}
      ]
    },
    {
      "command": "python json parse and jq -e on evidence_contract_v1.schema.json and regression_matrix.json",
      "exit_status": 0,
      "json_parse": "PASS",
      "matrix_rows": 41,
      "unique_case_ids": 41,
      "duplicate_case_ids": []
    },
    {
      "command": "Draft202012Validator.check_schema(evidence_contract_v1.schema.json)",
      "exit_status": 1,
      "classification": "validation-tool unavailable; not a schema failure",
      "error_type": "ModuleNotFoundError",
      "error": "No module named 'jsonschema'"
    }
  ],
  "runtime": {
    "python": "3.12.14",
    "platform": "Linux 6.18.35 x86_64"
  },
  "authoritative_sources": [
    {"source_id":"SRC:W3C:PROV_O:v1","locator":"https://www.w3.org/TR/2013/REC-prov-o-20130430/","accessed":"2026-09-11","grade":"normative W3C Recommendation","scope":"provenance representation, not scientific truth"},
    {"source_id":"SRC:W3C:PROV_CONSTRAINTS:v1","locator":"https://www.w3.org/TR/2013/REC-prov-constraints-20130430/","accessed":"2026-09-11","grade":"normative W3C Recommendation","scope":"PROV consistency, not scientific validity"},
    {"source_id":"SRC:IETF:RFC3986:v1","locator":"https://www.rfc-editor.org/rfc/rfc3986.html#section-6.2.2","accessed":"2026-09-11","grade":"Internet Standards Track","scope":"URI normalization, not work identity/authenticity"},
    {"source_id":"SRC:DATACITE:SCHEMA_4_7:v1","locator":"https://schema.datacite.org/meta/kernel-4.7/","accessed":"2026-09-11","grade":"authoritative registry schema","scope":"metadata identity/relations/null semantics, not scientific truth"},
    {"source_id":"SRC:CROSSREF:RELATIONSHIPS:v1","locator":"https://www.crossref.org/documentation/schema-library/markup-guide-metadata-segments/relationships/","accessed":"2026-09-11","grade":"authoritative registry documentation","scope":"deposited relationships are claimant metadata"},
    {"source_id":"SRC:NIST:AI_RMF_1_0:v1","locator":"https://doi.org/10.6028/NIST.AI.100-1","accessed":"2026-09-11","grade":"authoritative voluntary framework","scope":"risk/context/testing lifecycle, no Project Om thresholds"},
    {"source_id":"SRC:NIST:AI_600_1:v1","locator":"https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf","accessed":"2026-09-11","grade":"authoritative voluntary profile","scope":"GAI controls, no capability validation"},
    {"source_id":"SRC:NIST:TN1297_7:v1","locator":"https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-7-reporting-uncertainty","accessed":"2026-09-11","grade":"authoritative metrology guidance","scope":"measurement uncertainty only; page no longer updated"}
  ],
  "output_artifacts": [
    {"path":"cycle24/ai_synth_c24/ai_synthesis_report.md","sha256":"d1bd068309feb16fd02d4d9e23957d74346fe16ec15cfe074dccbd67b036a997"},
    {"path":"cycle24/ai_synth_c24/evidence_contract_v1.schema.json","sha256":"e5898407eff5dec977c14c80ee253443e636a89242885712c6b378f00436aca9"},
    {"path":"cycle24/ai_synth_c24/regression_matrix.json","sha256":"bdc4268a9a703bf82d6f96f28ce9e43c13fd184a51ffb27b76593dc6106936b9"}
  ],
  "manifest_self_hash_included": false,
  "gate_decision": {
    "contract_freeze": "REJECT",
    "vishnu": "REJECT",
    "mahesh": "ALLOW_DIGITAL_ANALYSIS_ONLY; REJECT_PHYSICAL_EXECUTION_OR_CAPABILITY_PROMOTION",
    "consensus_claimed": false,
    "phase1_complete": false
  }
}

`````
