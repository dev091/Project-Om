# Project Om Council cycle — principal-investigator triage

- Started UTC: 2026-09-10T09:57:11Z
- Finished UTC: 2026-09-10T10:08:31Z
- Source revision: [9a6265a503dcaf2e56298927355859e9e8aa6b9c](https://github.com/dev091/Project-Om/commit/9a6265a503dcaf2e56298927355859e9e8aa6b9c)
- Actual task-scoped role executions: 3
- Lifecycle result: 3 completed, 0 failed; 101 initial role tasks remain queued
- Phase gate change: none; Phase 1 remains IN PROGRESS

## Council synthesis

The three independent principal-investigator tasks converge on a narrower Phase 1 contract:

1. Add explicit conservation/system-boundary and process-class fields. Chemical rearrangement must preserve supplied element/isotope inventory; nuclear and pair-production claims require separate channels and cannot be inferred from energy availability.
2. Default the water benchmark to element-exact, isotope-unresolved accounting. Do not invent VSMOW, monoisotopic composition, feed isotope assays, or relativistic exact-mass conclusions.
3. Keep the current water benchmark classical. Quantum phase estimation or VQE would answer an electronic-structure question that is outside the present source-pinned stoichiometry/enthalpy ledger.
4. Fail closed on missing feedstock, omitted carriers/recoil/antimatter, nonconserved charge or inventory, unsupported isotope changes, null-to-zero resource conversion, unpinned sources, or measured/modelled conflation.

Material dissent is preserved: H2O may later be useful as a separate quantum-algorithm integration regression, but no evidence in this cycle establishes quantum need or quantum advantage for the current benchmark. Atomic review also notes that element balance alone cannot empirically prove that no nuclear event occurred when isotope composition is unresolved.

Vishnu status: not passed for contract freeze. These PI outputs require independent skeptic and reproducibility roles. Mahesh permits only computational schema/tests; physical action, nuclear/radiological operations, isotope production, fabrication and equipment control remain blocked.

## Result 1 — Quantum Foundations/QFT Principal Investigator

# Role result — QFT constraints for Brahma Phase 1

## Task identity

- `task_id`: `phase1-initial/quantum_foundations_qft::principal_investigator`
- `team_id`: `quantum_foundations_qft`
- `role`: `principal_investigator`
- `logical_agent_id`: `quantum_foundations_qft::principal_investigator`
- Research question: **Which established conservation and quantum-physical constraints must every Brahma Phase 1 computational blueprint declare and pass?**
- Execution scope: source-backed computational specification only; no physical creation, experiment, or independent peer-review claim.
- Result status: **PROVISIONAL — suitable for integration, pending independent Vishnu challenge/reproduction.**

## Governing claims and boundaries

| Claim ID | Principle / equation | Units and implementation boundary | Evidence |
|---|---|---|---|
| `QFT-C-001` | Closed-system four-momentum: \(\sum P^\mu_{\rm in}=\sum P^\mu_{\rm out}\), with \(P^\mu=(E/c,\vec p)\). | \(E\): J or eV; \(\vec p\): kg·m·s\(^{-1}\) or eV/\(c\). The boundary must include external fields, radiation, recoil bodies, exhaust and waste heat. Lab-scale flat-spacetime assumption; global energy in arbitrary curved spacetime is outside Phase 1. | A− |
| `QFT-C-002` | Mass–energy accounting: \(E^2=p^2c^2+m^2c^4\); at rest \(\Delta E_{\rm rest}=\Delta m\,c^2\). | \(c=299\,792\,458\ {\rm m\,s^{-1}}\) exact. One kilogram of additional rest mass corresponds to \(8.987551787…\times10^{16}\) J before losses. | A |
| `QFT-C-003` | Electric charge: \(\sum Q_{\rm in}=\sum Q_{\rm out}\). | C or integer multiples of exact \(e=1.602176634\times10^{-19}\) C. Charge conservation is tied to QED gauge symmetry and is experimentally constrained at very high precision. | A− |
| `QFT-C-004` | Chemical transformation: \(N\nu=0\) for every declared element/isotope and \(q^\top\nu=0\). | \(N\): integer composition matrix; \(\nu\): signed stoichiometric vector. Chemical reactions rearrange atoms/electrons; they do not supply missing nuclei. Total mass-energy is conserved, while ordinary summed rest mass can differ minutely through binding energy. | A− |
| `QFT-C-005` | Nuclear reaction \(Q\)-value: \(Q=(\sum m_{\rm in}-\sum m_{\rm out})c^2=K_{\rm out}-K_{\rm in}\), after including photons, leptons, neutrinos and recoil. | Atomic or nuclear masses must not be mixed; if atomic masses are used, electron count/binding conventions must be consistent. Nuclides may change, unlike chemistry. | A− |
| `QFT-C-006` | Pair-production threshold is invariant-state accounting: \(E_{\rm CM}\geq\sum_f m_fc^2\), plus all conserved quantum numbers. | Pair production yields matter **and antimatter**. For \(\gamma+Z\rightarrow e^-+e^++Z\), the recoil body is part of the process. A lone real photon in empty space cannot become \(e^-e^+\) while conserving four-momentum. | A− |
| `QFT-C-007` | Baryon/lepton labels are not interchangeable with electric charge. | In renormalizable Standard Model processes, \(B\) and \(L\) are accidental symmetries; higher-dimensional/BSM operators may violate them. PDG reports no positive baryon-violation signal. Therefore Phase 1 must treat net baryonic creation without balancing antibaryons as **unsupported/speculative**, not established engineering. | A− |
| `QFT-C-008` | Resource lower bound: \(E_{\rm gross}\geq \Delta E_{\rm stored}/\eta + E_{\rm separation}+E_{\rm control}+E_{\rm waste}\), \(0<\eta\leq1\). | Every term in J; \(\eta\) dimensionless and source-backed or sensitivity-bounded. “Unlimited energy” does not waive quantum numbers, four-momentum, feedstock or entropy/waste accounting. | B+ |

Evidence grades: **A** exact SI/evaluated constant; **A−** current authoritative review/standard and strong consensus; **B+** derived engineering constraint whose numerical losses remain process-dependent.

## Required process labels

1. **Chemical transformation** — existing nuclei are rearranged; require feedstock atom/isotope inventory, charge balance and thermochemical accounting.
2. **Nuclear reaction/transmutation** — nuclei change; require exact nuclides, evaluated masses, reaction channel, \(Q\)-value, radiation/recoil and relevant quantum-number accounting.
3. **Pair production** — energy converts into a particle–antiparticle pair within a kinematically valid interaction; it is not net arbitrary matter creation.
4. **Conservation-law accounting** — a validation layer applied to every process, not itself a production mechanism.
5. **Arbitrary matter creation** — no established general method to specify arbitrary macroscopic matter from vacuum/unspecified energy. Label `SPECULATIVE_UNSUPPORTED` unless a fully defined, experimentally established channel and complete inputs/outputs are supplied.

## Implementable fail-closed checks

| Check ID | Reject when |
|---|---|
| `QFT-FC-001 PROCESS_CLASS_REQUIRED` | Blueprint lacks exactly one supported process class or conflates chemical, nuclear and pair-production mechanisms. |
| `QFT-FC-002 CLOSED_BOUNDARY_REQUIRED` | Any energy/momentum carrier is omitted: feedstock, applied field/source, recoil body, photons, neutrinos, antimatter, exhaust or waste heat. |
| `QFT-FC-003 FOUR_MOMENTUM_RESIDUAL` | \(\|\sum P^\mu_{\rm in}-\sum P^\mu_{\rm out}\|\) exceeds a declared numerical tolerance propagated from source/input uncertainty. Missing momentum data is `UNKNOWN/BLOCK`, never zero-filled. |
| `QFT-FC-004 CHARGE_RESIDUAL` | Integer elementary-charge balance is nonzero. Fractional numerical rounding is disallowed for discrete species. |
| `QFT-FC-005 CHEMICAL_NUCLEUS_BALANCE` | A chemical blueprint has \(N\nu\neq0\), invokes a nuclide change, or outputs an element absent from feedstock. |
| `QFT-FC-006 NUCLEAR_CHANNEL_COMPLETE` | Nuclear blueprint lacks exact nuclide IDs, consistent mass convention, emitted particles/radiation, recoil, or evaluated \(Q\)-value with uncertainty. |
| `QFT-FC-007 PAIR_THRESHOLD_AND_RECOIL` | Pair-production proposal fails invariant threshold, omits antiparticle output, or models a single real photon in vacuum without a second photon/field/recoil partner. |
| `QFT-FC-008 BARYON_CLAIM_GATE` | Net baryon number changes under an “established” label, or pure energy is claimed to yield only ordinary baryonic matter without antibaryons or a validated baryon-violating channel. Route to `SPECULATIVE_UNSUPPORTED`. |
| `QFT-FC-009 ENERGY_LOWER_BOUND` | Gross energy is below \(\Delta m c^2\), assumes \(\eta>1\), assumes lossless conversion without evidence, or omits separation/control/waste terms. Unknown efficiency must be represented as a range, not 100%. |
| `QFT-FC-010 PROVENANCE_AND_MODE` | Any constant, mass, cross-section or efficiency lacks source/version/access date; or modeled output is presented as measured/experimentally demonstrated. |
| `QFT-FC-011 QUANTUM_NUMBER_PROFILE` | Claimed reaction lacks declared \(B,L\), angular momentum/spin and other process-relevant quantum numbers, or silently treats family lepton numbers as exact despite neutrino mixing. |
| `QFT-FC-012 VACUUM_EXTRACTION_REJECT` | “Vacuum fluctuations,” “quantum field,” or “unlimited energy” is used as an unquantified material reservoir or as a substitute for an initial state and interaction Hamiltonian. |

## Falsification and regression cases

- `2 H2 + O2 -> 2 H2O`: chemical composition and charge checks pass; this is rearrangement of supplied atoms, not matter creation.
- `O2 -> H2O` with no hydrogen-bearing input: fails `QFT-FC-005`.
- `γ -> e− + e+` in empty space: charge passes but four-momentum fails; reject.
- `γ + Z -> e− + e+ + Z`: may pass only with recoil and invariant threshold explicitly satisfied; cross-section feasibility remains a separate check.
- `energy -> proton`: fails charge and baryon accounting.
- `energy -> proton + antiproton`: can satisfy net baryon/charge only above full invariant threshold; this still does not establish scalable macroscopic production.
- `n -> p + e−` with omitted \(\bar\nu_e\): reject as an incomplete decay channel; `n -> p + e− + \bar\nu_e` is the complete Standard Model channel.
- Blueprint claims 1 kg new rest mass with \(10^{12}\) J gross input: fails `QFT-FC-009` by over four orders of magnitude even before inefficiency.

These cases falsify the contract if an implementation accepts any reject vector or rejects the balanced water vector solely because reactant and product ordinary masses are not numerically identical after binding-energy accounting.

## Assumptions, uncertainties and dissent

- Phase 1 assumes local laboratory-scale Minkowski kinematics; gravitational/global cosmological energy definitions require a separate contract.
- \(B\) and \(L\) are not coded as metaphysically exact laws. They are default constraints for established low-energy/Standard Model blueprints, with explicit BSM exceptions blocked from engineering promotion.
- Pair-production cross-sections depend on energy and target/material; passing conservation and threshold checks proves only kinematic admissibility, not useful yield or practicality.
- Exact conversion constants do not imply exact input measurements. Residual tolerances must propagate uncertainties and may not be chosen after seeing a result.
- Chemical atom balance is necessary but not sufficient: kinetics, thermodynamics, phase, purity and separation remain separate gates.
- No evidence reviewed establishes controlled arbitrary macroscopic matter creation from vacuum or energy alone.

## Vishnu verification conditions

Before acceptance, an independent verifier must:

1. Recompute all constants from the cited NIST/BIPM records.
2. Implement the checks independently and reproduce every pass/fail vector above.
3. Challenge the system-boundary inventory with omitted-photon, omitted-recoil, omitted-antimatter and omitted-neutrino mutations.
4. Confirm dimensional consistency in both SI and eV-based representations.
5. Verify that `UNKNOWN` inputs block promotion rather than defaulting to favorable values.
6. Review the \(B/L\) language against PDG’s stated Standard Model/SMEFT limitations.
7. Record disagreements; this role output alone is not peer review.

## Mahesh safety classification

**COMPUTATIONAL-ONLY / NO-PHYSICAL-ACTION.** Documentation and unit-test integration may proceed. Any physical implementation, equipment control, radiation source, nuclear process, high-energy beam, biological synthesis or material-production instruction remains blocked and requires a separate hazard review.

## Source ledger — accessed 2026-09-10

| Source ID | Primary/authoritative source | Use | Grade |
|---|---|---|---|
| `SRC-NIST-CODATA-2022` | [NIST SRD 121, 2022 CODATA complete listing](https://physics.nist.gov/cuu/Constants/Table/allascii.txt) | \(c\), \(e\), electron mass-energy, eV↔J, kg↔J; data updated May 2024 | A |
| `SRC-BIPM-SI-9-V4.01` | [BIPM SI Brochure, 9th ed., v4.01](https://www.bipm.org/documents/20126/41483022/SI-Brochure-9.pdf) | Exact SI definitions and units | A |
| `SRC-PDG-CONS-2024` | [PDG 2024, Tests of Conservation Laws](https://pdg.lbl.gov/2024/reviews/rpp2024-rev-conservation-laws.pdf) | Charge, CPT scope, lepton mixing, \(B/L\) caveats, experimental limits | A− |
| `SRC-PDG-PASSAGE-2024` | [PDG 2024, Passage of Particles Through Matter](https://pdg.lbl.gov/2024/reviews/rpp2024-rev-passage-particles-matter.pdf) | \(e^-e^+\) pair production and nuclear/electron-field dependence | A− |
| `SRC-NIST-XCOM` | [NIST XCOM photon cross-sections](https://physics.nist.gov/PhysRefData/Xcom/Text/intro.html) | Evaluated pair-production processes in nuclear/electron fields; model scope and limits | A− |
| `SRC-IUPAC-STOICH` | [IUPAC Gold Book — stoichiometric terminology](https://goldbook.iupac.org/terms/view/S06026) | Chemical stoichiometric representation; live page was fetch-restricted, so exact wording was not relied upon | B pending verifier fetch |
| `SRC-AME2020` | [Atomic Mass Evaluation 2020, tables and references](https://doi.org/10.1088/1674-1137/abddaf) | Evaluated nuclidic masses for nuclear \(Q\)-values; DOI endpoint was fetch-restricted in this run | B pending verifier fetch |

## Exact next integration action

Add a versioned `ConservationContract` to the computational blueprint schema with:

```text
process_class
system_boundary[]
initial_state[]
final_state[]
four_momentum_basis
energy_terms_J[]
charge_e[]
element_isotope_matrix
nuclear_mass_convention
quantum_numbers{B,L,J,...}
efficiency{value_or_range,source}
uncertainty_model
evidence_refs[]
claim_mode = measured|modeled|derived|speculative
gate_results[]
```

Then add the eight regression vectors above and require all `QFT-FC-*` checks to pass before a blueprint can advance beyond `PROVISIONAL`.


## Result 2 — Particle/Nuclear/Atomic Principal Investigator

# Particle/Nuclear/Atomic PI result

## Task identity

- `team_id`: `particle_nuclear_atomic`
- `role`: `principal_investigator`
- `agent_id`: `particle_nuclear_atomic::principal_investigator`
- `task_id`: `phase1-initial/particle_nuclear_atomic::principal_investigator`
- Source revision: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Scope: computational contract for `H2(g) + 0.5 O2(g) -> H2O(l)` only; no laboratory or nuclear procedure.
- Review status: one actual task-scoped PI execution; **no independent peer-review claim**.

## Decision

Use an **isotope-unresolved, element-exact default**. The benchmark may assert exact stoichiometric conservation of H and O atom amounts, but it must not infer a specific natural isotope mixture, VSMOW composition, isotope creation, or product isotopologue distribution.

`transformation_class` must be `CHEMICAL_REARRANGEMENT`; `nuclear_change_allowed=false`. Any change in atomic number `Z`, mass number `A`, neutron number, or nuclear state is outside this benchmark and fails closed.

## Required data contract

### Reaction and accounting fields

| Field | Type / unit | Required/default | Null policy |
|---|---|---|---|
| `atomic_identity.schema_version` | semver string | Required, proposed `1.0.0` | Never null |
| `reaction_id` | string | Required | Never null |
| `transformation_class` | enum | `CHEMICAL_REARRANGEMENT` | Never null |
| `nuclear_change_allowed` | boolean | Must be `false` | Never null |
| `system_boundary` | enum | `CLOSED_REACTION_LEDGER` | Never null |
| `isotope_mode` | enum | Default `UNRESOLVED`; optional `EXPLICIT` | Never null |
| `isotope_basis` | enum | Default `UNSPECIFIED_SAMPLE`; other allowed values require provenance | Never null |
| `amount_basis` | enum | `MOLE` | Never null |
| `avogadro_constant_mol_inv` | decimal string, mol⁻¹ | Exact `6.02214076e23` | Never null |
| `mass_accounting_mode` | enum | `CONVENTIONAL_ROUNDED_LEDGER` | Never null |
| `relativistic_mass_conservation_claimed` | boolean | Must be `false` | Never null |
| `source_revision` | 40-char Git SHA | Required | Never null |

### Species and elemental inventory rows

| Field | Type / unit | Rule | Null policy |
|---|---|---|---|
| `species_id` | enum/string | `H2`, `O2`, `H2O` | Never null |
| `role` | enum | `REACTANT` or `PRODUCT` | Never null |
| `formula` | string | Source-pinned | Never null |
| `standard_inchi` | string | Source-pinned identity | Never null |
| `phase` | enum | `gas` for feeds, `liquid` for product | Never null |
| `net_charge_e` | integer, elementary charge | `0` for all baseline species | Never null |
| `stoichiometric_coefficient` | exact decimal string | `-1`, `-0.5`, `+1` | Never null |
| `amount_mol` | nonnegative decimal string, mol | `1`, `0.5`, `1` | Never null |
| `element_symbol` | enum | `H` or `O` | Never null |
| `atomic_number_Z` | integer | H=`1`; O=`8` | Never null |
| `atoms_per_entity` | positive integer | H2:H=`2`; O2:O=`2`; H2O:H=`2`, O=`1` | Never null |
| `atom_amount_mol` | exact decimal string, mol atoms | Derived from amount × atoms/entity | Never null |
| `atom_entity_count` | integer-valued decimal string | Derived with exact `N_A` when input mole amount is exact | Otherwise omit; never fabricate |

Canonical inventory:

| Side/species | H atom amount | O atom amount | Entity count |
|---|---:|---:|---:|
| 1 mol H2 input | 2 mol | 0 | `6.02214076e23` molecules |
| 0.5 mol O2 input | 0 | 1 mol | `3.01107038e23` molecules |
| 1 mol H2O output | 2 mol | 1 mol | `6.02214076e23` molecules |

Thus H in/out = `1.204428152e24` atoms and O in/out = `6.02214076e23` atoms. These are SI-definition-derived model counts, not measured sample counts.

### Isotope fields

When `isotope_mode=UNRESOLVED`, isotope rows must be absent—not populated with guessed values.

When `isotope_mode=EXPLICIT`, every row requires:

| Field | Type / unit | Rule |
|---|---|---|
| `element_symbol` | string | Must agree with `Z` |
| `atomic_number_Z` | integer | H=`1`; O=`8` |
| `mass_number_A` | positive integer | Baseline stable set: H `{1,2}`; O `{16,17,18}` |
| `neutron_number_N` | nonnegative integer | Must equal `A-Z` |
| `nuclear_state` | enum | `GROUND` only in baseline |
| `isotope_amount_fraction` | decimal string, dimensionless | `[0,1]`; complete set sums to 1 |
| `fraction_uncertainty` | decimal string, dimensionless | May be null only with `uncertainty_status=NOT_REPORTED` |
| `reference_material` | string | Required for VSMOW/reference claims |
| `source_id` | stable source-ledger ID | Required |
| `measurement_or_model` | enum | `MEASURED`, `REFERENCE`, or `MODELED` |

## Default isotope assumptions and unknowns

- `A-PA-001`: Existing H2 and O2 feedstock; no nuclei are created.
- `A-PA-002`: Default isotope mode is `UNRESOLVED`.
- `A-PA-003`: CIAAW standard atomic-weight intervals may support a conventional mass ledger, but they are **not a feed-specific isotope assay**.
- `U-PA-001`: Actual feed isotope composition is unknown.
- `U-PA-002`: Product isotopologue distribution—H2O/HDO/D2O and oxygen variants—is unknown. Chemical isotope fractionation or exchange can redistribute isotopes without creating them.
- `U-PA-003`: Tritium concentration was not measured. Do not assert zero tritium; any explicit radionuclide modeling requires separate scope and safety review.
- Never default to VSMOW or a monoisotopic `¹H₂¹⁶O` sample. A monoisotopic case is allowed only as an explicitly labeled synthetic model.

## Chemical-versus-nuclear discriminator

Classify as `CHEMICAL_REARRANGEMENT` only when:

1. Element totals are identical across the closed ledger.
2. If isotope-resolved, every `(Z,A,nuclear_state)` total is identical across the ledger.
3. No nuclear particle, decay, capture, fission, fusion, transmutation, or nuclear-state transition appears.
4. `nuclear_change_allowed=false`.
5. Only molecular bonding/electronic arrangement and phase may change.

Any new `Z`, new `A`, changed nuclear state, unmatched nuclide inventory, or nuclear emission changes classification to `NUCLEAR_OR_UNSUPPORTED` and rejects execution under this benchmark. In unresolved mode, the contract establishes only that **no nuclear transformation is modeled**; it does not experimentally prove that none occurred.

## Fail-closed validations

1. Reject any formula/composition mismatch, including H2 not mapping to two H atoms or H2O not mapping to two H plus one O.
2. Reject any `symbol ↔ Z` mismatch or `N != A-Z`.
3. Require exact elemental balance: `Σνᵢnᵢ,H=0` and `Σνᵢnᵢ,O=0`.
4. In explicit isotope mode, require exact conservation for every `(Z,A,nuclear_state)` tuple; reject newly appearing isotopes.
5. Reject isotope fractions outside `[0,1]`, incomplete isotope sets, or totals not equal to 1 within a declared numeric tolerance.
6. Reject inferred isotope fractions when sample/reference provenance is absent.
7. Reject `nuclear_change_allowed=true`, nuclear products, radionuclide claims, or transmutation language.
8. Reject positive water production with insufficient H2 or O2 inventory.
9. Reject treating rounded molecular weights or a small mass residual as exact relativistic mass conservation.
10. Require formula, InChI, phase, source URL, access date, and source revision before evaluation.

## Analytical check executed

Using decimal arithmetic for the stored one-mole inputs:

- H atom balance: `2 mol = 2 mol`
- O atom balance: `1 mol = 1 mol`
- Exact SI-derived atom counts: H=`1.204428152e24`; O=`6.02214076e23`
- Existing rounded molecular-weight ledger residual:  
  `18.0153 − (2.01588 + 0.5×31.9988) = +0.00002 g`

That residual is within the existing `0.0001 g` bookkeeping tolerance. It is **rounding behavior**, not exact rest-mass equality and not a relativistic calculation.

## Source ledger — accessed 2026-09-10

| ID | Authority and supported fact | Evidence grade |
|---|---|---|
| `S-PA-001` | [CIAAW Standard Atomic Weights 2024](https://ciaaw.org/atomic-weights.htm): H `[1.00784,1.00811]`, O `[15.99903,15.99977]`; intervals reflect natural variation | Authoritative/current; demonstrated |
| `S-PA-002` | [CIAAW Hydrogen](https://ciaaw.org/hydrogen.htm): ¹H/²H masses and normal-material abundance ranges; VSMOW is a specific reference, not a universal default; trace ³H discussion | Authoritative element review; demonstrated |
| `S-PA-003` | [CIAAW Oxygen](https://ciaaw.org/oxygen.htm): ¹⁶O/¹⁷O/¹⁸O masses, abundance ranges, and water/air reference-scale distinctions | Authoritative element review; demonstrated |
| `S-PA-004` | [NIST Atomic Weights and Isotopic Compositions](https://www.nist.gov/pml/atomic-weights-and-isotopic-compositions-relative-atomic-masses): nuclide mass/composition fields and provenance | Corroborative database; NIST states it is not a fresh critical evaluation |
| `S-PA-005` | [NIST Water](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185): H2O, InChI, molecular weight `18.0153`, listed isotopologues | Authoritative reference database; demonstrated |
| `S-PA-006` | [NIST Hydrogen](https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740) and [NIST Oxygen](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447): H2/O2 identities and rounded molecular weights | Authoritative reference database; demonstrated |
| `S-PA-007` | [BIPM SI mole definition](https://www.bipm.org/en/si-base-units/mole): exactly `6.02214076×10²³` specified entities per mole | Primary SI standard; demonstrated |
| `S-PA-008` | [2022 CODATA constants release at NIST](https://physics.nist.gov/cuu/Constants/index.html) and [primary CODATA report](https://arxiv.org/abs/2409.03787) | Primary metrology reference; constants-version provenance |

## Negative/falsification cases

- Product contains ¹⁸O while an explicit input ledger contains none → reject.
- “Natural water is exactly ¹H2¹⁶O” → falsified by CIAAW isotope ranges and NIST isotopologue records.
- VSMOW fractions assigned without a VSMOW/reference-material declaration → reject.
- Equal element totals but changed isotope totals → nuclear/unsupported classification, not chemical acceptance.
- Rounded masses asserted equal at unlimited precision → falsified by the computed `+0.00002 g` ledger residual.
- Element balance passes but input isotope assay is absent → isotope-specific conclusion remains unsupported.

## Dissent and limitations

- Standard atomic weights describe ranges for normal materials; they do not determine this benchmark’s actual feed composition.
- Isotopologue pairing cannot be reconstructed from bulk elemental fractions alone.
- Element balance cannot independently verify absence of nuclear events when isotopes are unresolved.
- This is a contract and analytical ledger, not reaction kinetics, a quantum calculation, practical synthesis evidence, or physical creation.

## Gates

- **Vishnu:** `NOT_PASSED / FAIL_CLOSED`. Internal invariants and arithmetic are consistent, but the repository’s Vishnu verifier is still a scaffold, and this PI result has not received separate skeptical and reproducibility review.
- **Mahesh:** `ALLOW_SIMULATION` for this analytical, nonphysical contract. Any nuclear signature, radionuclide operation, physical experiment, or isotope-production proposal escalates to human/specialist review and is outside the present task.

## Next integration action

Add a versioned `atomic_identity` block to the water manifest with default `UNRESOLVED`, exact element inventory, the chemical-only discriminator, and source IDs. On a separate review branch, add tests that reject isotope invention, `Z/A/N` inconsistency, incomplete isotope fractions, nuclear flags, missing provenance, and exact-mass claims. Do not promote the contract until independent skeptic and reproducibility roles return terminal results.


## Result 3 — Quantum Information Principal Investigator

# Quantum-information PI result

## Task identity

- `team_id`: `quantum_information`
- `role`: `principal_investigator`
- `logical_agent_id`: `quantum_information::principal_investigator`
- `task_id`: `phase1-initial/quantum_information::principal_investigator`
- Runtime task path: `/root/qinfo_pi_cycle`
- Source revision inspected: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Actual execution: `python -m src.simulation.water_reference`; manifest SHA-256 `72851c73a300ddb3e275862f6a208088c3650368739feff72e610e2b4725e70a`; targeted suite **10/10 PASS** on Python 3.12.14. This was classical analytical computation only.

## Decision

**CLM-QI-001 — Quantum computation is not required for the Phase 1 water benchmark.**  
Confidence: high within the frozen benchmark scope.

The benchmark performs source lookup, stoichiometric inventory accounting, Decimal arithmetic, and conditional standard-state enthalpy bookkeeping. It contains no electronic Hamiltonian, wavefunction propagation, eigenvalue problem, or classically intractable computation. QPE and VQE address molecular eigenvalue/eigenstate estimation; applying either here would answer a different question.

Aspuru-Guzik et al. did demonstrate recursive phase estimation for a water molecular ground-state energy on a **classical quantum-computer simulator**, but that is not the standard enthalpy of formation of liquid water, does not include the benchmark’s phase/thermal/accounting boundary, and is not evidence of hardware advantage or physical water creation.

## Minimal classical baseline and acceptance criteria

Pinned contract:

\[
\mathrm{H_2(g)}+0.5\,\mathrm{O_2(g)}\rightarrow\mathrm{H_2O(l)}
\]

at 298.15 K, 1 bar, extent 1 mol, with existing H₂/O₂ feedstock.

| Check | Expected |
|---|---:|
| H₂ input | 1 mol; 2.01588 g |
| O₂ input | 0.5 mol; 15.9994 g |
| Total input mass | 18.01528 g |
| H₂O endpoint | 1 mol; 18.0153 g |
| Rounded mass residual | 0.00002 g, tolerance ≤0.0001 g |
| System enthalpy change | −285.830 kJ |
| Heat into surroundings | +285.830 kJ |
| Publisher uncertainty retained separately | ±0.040 kJ/mol |
| Minimum electricity | unknown/null |
| Upstream energy/equipment | unknown/null |

Acceptance requires:

1. Exact H and O atom balance, including excess inventory.
2. Manifest hash and source pins remain stable.
3. Liquid phase, 298.15 K, 1 bar, sign convention, units, and feedstock boundary are explicit.
4. Decimal result reproduces exactly; affected tests remain passing.
5. Phase swap, sign inversion, unit-magnitude error, missing/insufficient feedstock, non-finite values, and source tampering fail closed.
6. Output remains classified `source_lookup_and_analytical_ledger_only`.
7. Independent skeptical and reproducibility review must still pass before formal contract freeze.

## Why quantum compute is not required

- Feynman’s quantum-simulation motivation concerns efficient simulation of quantum dynamics, not replacing every tractable classical calculation.
- Kitaev/QPE estimates unitary eigenphases and requires a suitable eigenstate plus controlled evolution.
- Molecular QPE maps an electronic-structure Hamiltonian and estimates molecular energies.
- VQE estimates Hamiltonian expectation values using an ansatz, measurements, and classical optimization.
- None of those primitives improves the current constant-size ledger, whose physical-property value is intentionally retrieved from NIST rather than predicted ab initio.
- A quantum-algorithm demonstration is not evidence of quantum advantage, chemical accuracy for this thermodynamic observable, hardware feasibility, process feasibility, or matter creation.

## Criteria for later quantum use

Open a quantum-computation workstream only if all are true:

1. A new target observable is defined—e.g. correlated electronic energy, reaction barrier, excited state, or quantum dynamics—not merely the present lookup ledger.
2. Best validated classical methods cannot meet the same system-size, accuracy, and runtime requirement.
3. Geometry, charge, spin, basis, active space, frozen orbitals, phase/environment, and Hamiltonian encoding are frozen.
4. The quantum result is compared with an exact or high-quality classical solution on tractable reduced instances.
5. End-to-end resources and total error are estimated for the same observable and acceptance threshold.
6. Claimed advantage includes state preparation, repetitions, measurement, optimization/post-processing, error correction, and hardware runtime—not only asymptotic gate complexity.
7. Independent challenge and reproducibility reviewers accept the comparison.

A water QPE/VQE toy benchmark may be retained as a later **algorithm-integration test**, but it must not replace or “upgrade” the Phase 1 ledger.

## Resource/error model required before quantum claims

Stable requirement `REQ-QI-001`:

- **Chemistry model:** geometry; charge/spin; isotope; basis/pseudopotential; active/frozen space; Born–Oppenheimer, relativistic, solvation/phase and thermal assumptions.
- **Observable:** absolute or relative energy, reference reaction, units, target interval, and falsification threshold.
- **Algorithm:** QPE/VQE variant, encoding, Hamiltonian norm/factorization, state-preparation overlap, spectral gap assumptions, ansatz/optimizer, shots/repetitions, seeds.
- **Logical resources:** logical qubits, circuit depth, T/Toffoli counts, controlled-evolution calls, measurement count, success probability and runtime.
- **Hardware resources:** physical/logical mapping, error-correcting code and distance, physical error rate, cycle time, factories/distillation, physical qubits, end-to-end failure probability.
- **Error ledger:** basis, active-space, correlation, geometry, relativistic, thermal/phase, Hamiltonian truncation, synthesis/simulation, phase-estimation, sampling/optimizer, noise and mitigation bias.
- **Advantage comparison:** best classical algorithm for the identical model/observable/error; wall-clock, memory, cost and, if claimed, wall-plug energy including controls and cooling.

## Fail-closed controls

- `FC-QI-001`: Reject “quantum required” while target remains source lookup plus fixed ledger.
- `FC-QI-002`: Reject positive water output with insufficient H₂ or O₂.
- `FC-QI-003`: Reject omitted/mismatched phase, temperature, pressure, units, or heat-sign convention.
- `FC-QI-004`: Reject any conversion of `upstream_energy=null` or `minimum_electricity=null` to zero.
- `FC-QI-005`: Reject “advantage” based only on successful quantum execution, polynomial scaling, or comparison with an intentionally weak classical method.
- `FC-QI-006`: Reject QPE accuracy claims without state-overlap/success assumptions, controlled-evolution cost, and total error budget.
- `FC-QI-007`: Reject VQE claims without ansatz, optimizer, repetitions, uncertainty, noise treatment, and classical comparator.
- `FC-QI-008`: Reject “chemical accuracy” when only electronic algorithm error is bounded but basis, phase, thermal, geometry, and model errors are not.
- `FC-QI-009`: Reject hardware-feasibility claims lacking logical-to-physical resource compilation.
- `FC-QI-010`: Reject any inference from simulated molecular energy to reaction yield, device feasibility, free matter, or matter creation.
- `FC-QI-011`: Do not freeze the scientific contract until independent challenge and reproducibility tasks return terminal passing results.

## Assumptions, uncertainties, contradiction IDs

- `ASM-QI-001`: Benchmark scope stays at one-mole standard-state analytical accounting.
- `ASM-QI-002`: NIST evaluated values are accepted as pinned reference inputs, not newly measured data.
- `ASM-QI-003`: Existing H₂/O₂ are inside the boundary; production, separation, transport, kinetics, losses and equipment are outside and unestimated.
- `UNC-QI-001`: NIST’s ±0.040 kJ/mol coverage interpretation was not established from the inspected record.
- `UNC-QI-002`: Practical yield, rate, minimum work and total process energy remain unknown.
- `CON-QI-001`: “Water was previously used in a quantum phase-estimation paper” does **not** contradict `CLM-QI-001`; that paper targeted molecular ground-state energy, while Project Om’s benchmark targets a pinned thermochemical ledger.
- No numerical contradiction was found in the pinned ledger.

## Falsification and dissent

`CLM-QI-001` must be revisited if the benchmark target changes to a demonstrably classically difficult many-electron or real-time quantum-dynamics observable. It is falsified within the current scope by a source transcription error, unbalanced inventory, failed reproducibility, changed manifest without review, or proof that the stated acceptance criteria require an unresolved quantum observable.

Dissent: a quantum-algorithm team may reasonably prefer H₂O as a small end-to-end QPE regression because it has historical precedent. Accepted only as a separate secondary benchmark; it does not establish need or advantage.

## Source ledger — accessed 2026-09-10

Evidence grades: **A-P** peer-reviewed primary research; **A-R** authoritative evaluated reference; **B-P** author primary preprint/foundational manuscript; **R** repository-pinned internal artifact.

| ID | Grade | Source and supported use |
|---|---|---|
| SRC-QI-001 | R | [Pinned water manifest](https://github.com/dev091/Project-Om/blob/9a6265a503dcaf2e56298927355859e9e8aa6b9c/benchmarks/water_reference.json) — exact benchmark contract and source pins. |
| SRC-QI-002 | R | [Water evidence cycle](https://github.com/dev091/Project-Om/blob/9a6265a503dcaf2e56298927355859e9e8aa6b9c/research/cycles/2026-09-10-water-benchmark-evidence.md) — assumptions, boundaries and prior calculation. |
| SRC-QI-003 | A-R | [NIST water SRD 69](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2) — H₂O molecular weight and liquid formation enthalpy −285.830 ±0.040 kJ/mol. Evaluated compilation, not independent new measurement. |
| SRC-QI-004 | A-R | [NIST hydrogen](https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740) and [oxygen](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447) — formulae and molar masses. |
| SRC-QI-005 | A-P | [Feynman, “Simulating physics with computers” (1982)](https://doi.org/10.1007/BF02650179) — foundational quantum-simulation motivation. |
| SRC-QI-006 | B-P | [Kitaev, “Quantum measurements and the Abelian Stabilizer Problem” (1995)](https://arxiv.org/abs/quant-ph/9511026) — eigenvalue-measurement/phase-estimation foundation. |
| SRC-QI-007 | A-P | [Aspuru-Guzik et al., “Simulated Quantum Computation of Molecular Energies”](https://arxiv.org/abs/quant-ph/0604193) / [Science DOI](https://doi.org/10.1126/science.1113479) — recursive phase-estimation simulation including H₂O ground-state energy. |
| SRC-QI-008 | A-P | [Peruzzo et al., VQE](https://arxiv.org/abs/1304.3061) / [Nature Communications DOI](https://doi.org/10.1038/ncomms5213) — hybrid variational eigensolver and small photonic demonstration. |
| SRC-QI-009 | A-P | [McClean et al., barren plateaus](https://www.nature.com/articles/s41467-018-07090-4) — broad random parameterized circuits can have exponentially vanishing gradients, a material VQE limitation. |
| SRC-QI-010 | A-P | [Lee et al., fault-tolerant chemistry resource estimation](https://doi.org/10.1103/PRXQuantum.2.030305) — QPE/qubitization cost depends on Hamiltonian factorization, precision and error-corrected resource assumptions. |
| SRC-QI-011 | A-P | [Goings et al., PNAS](https://doi.org/10.1073/pnas.2203533119) / [author manuscript](https://arxiv.org/abs/2202.01244) — quantum resource estimates must be paired with serious classical calculations to define an advantage boundary. |

## Vishnu and Mahesh gates

- **Vishnu:** provisional **PASS** for deterministic analytical execution: source pins, manifest binding, units, uncertainty separation, reproducible output and 10 targeted tests passed. **Formal scientific acceptance/freeze remains blocked** pending independent skeptical and reproducibility review.
- **Mahesh:** **computational-only / low operational risk / physical execution prohibited**. No experiment, equipment activation, fabrication, feedstock production or hazard pathway is authorized. Unknown process quantities remain null.

## Next integration action

Persist `CLM-QI-001`, `REQ-QI-001`, `FC-QI-001..011`, source ledger and the manifest/test provenance as the quantum-information role result. Route it to independent skeptical and reproducibility reviewers. If both pass, freeze the Phase 1 water contract with `quantum_or_dynamic_solver: none`; queue any H₂O QPE/VQE experiment as a separate later algorithm benchmark with its own Hamiltonian, error ledger and classical comparator.

