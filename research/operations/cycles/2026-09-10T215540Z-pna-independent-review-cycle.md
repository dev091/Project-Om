# Project Om Cycle 13 — Particle/Nuclear/Atomic independent review

- Cycle ID: `2026-09-10T215540Z-pna-independent-review-cycle`
- Operations start state: [a675cf4d05f748ee59e3c304bd4fd00c1633fc4b](https://github.com/dev091/Project-Om/commit/a675cf4d05f748ee59e3c304bd4fd00c1633fc4b)
- Exact code revision reviewed: [7ff36f13825f40adbd424b4e1eaa691b32e1b982](https://github.com/dev091/Project-Om/commit/7ff36f13825f40adbd424b4e1eaa691b32e1b982)
- Draft PR: [#1](https://github.com/dev091/Project-Om/pull/1)
- Prior cycle: [Cycle 12](https://github.com/dev091/Project-Om/blob/8455423414a2502bfb56d68e29234200d0993830/research/operations/cycles/2026-09-10T205853Z-qft-synthesis-atomic-contract-cycle.md)
- External-source access date: `2026-09-10`
- Boundary: read-only literature, analytical computation and adversarial software testing only. No physical experiment, equipment action, nuclear process or matter-creation claim.

## Reconciliation

Required main-branch inputs were reread before selection:

| Input | Blob SHA |
|---|---|
| `research/SIX-MONTH-EXECUTION-PLAN.md` | `7e167ace4db01204fe509c30a4baa36e38fe3f67` |
| `validation/phase1-status.md` | `fbfc86a584516c73e4651127fc6fae650c4a107e` |
| `agents/council.yaml` | `d3876af122f5aebcc57fa1b7bf1500c58f3a27a8` |
| `skills/research-council/SKILL.md` | `a21d362b720a01311fe179d68e4fab57f81f2873` |
| `research/operations/README.md` | `f8ba29947361f087cc5e63eb625c1c6b97ceaa3a` |
| `research/operations/team-backlog.json` on operations branch | `c5355c058b50aeb3696fd3ad6d59214516341025` |
| Cycle-12 start `execution-state.json` | `454064789c23fe1abcf619a47f0d1aa73e63a4d4` |

No stale running task existed. These were the next three oldest queued, dependency-ready roles after the PNA PI/theorist/computational roles. No ownership overlapped.

## Actual lifecycle and returned outputs

| Task | Runtime reference | Started | Finished | Output SHA-256 |
|---|---|---|---|---|
| `particle_nuclear_atomic::experimentalist` | `/root/pna_experimental` | `2026-09-10T21:55:40Z` | `2026-09-10T22:00:39.793Z` | `8349ecc66b4d5aa92d79cef789eb2f79d5dd7337b15edbbebe9e8aab47d00ed8` |
| `particle_nuclear_atomic::literature_reviewer` | `/root/pna_literature` | `2026-09-10T21:55:40Z` | `2026-09-10T22:05:06.694Z` | `0f9a5ca6c2d41ae5fcb6000695c1ad3d166af1d42f19178141a41706797a0a92` |
| `particle_nuclear_atomic::skeptic_red_team` | `/root/pna_skeptic` | `2026-09-10T21:55:40Z` | `2026-09-10T22:01:18.519Z` | `7e64b9b683116cf6e9eddf03ba86b948106c0ca1b1d57141f9384f458b24624b` |

Only these tool-backed executions with returned report files are counted.

## Verification summary

- Experimental affected tests: **26/26 PASS**; five in-memory isotope/nuclear/device mutations: **5/5 rejected**.
- Literature water suite: **13/13 PASS**.
- Skeptic baseline: **46/46 PASS** (also independently rerun by cycle lead: **46/46 PASS**).
- Skeptic generic Brahma/evidence attacks: **12/12 invalid cases accepted** (fail-open).
- Skeptic closed water mutations: **12/12 rejected**, zero errors.
- A passing software test establishes code behavior only; it is not physical or scientific demonstration.

## Council synthesis

Accepted at this review boundary:

- `CLM:PNA:C13:ELEMENT_IDENTITY:v1`: hydrogen `Z=1` and oxygen `Z=8`, declared H2/O2/H2O formula counts, exact gross H/O balance and neutral whole-species charge arithmetic are supported within the authenticated analytical fixture.
- `CLM:PNA:C13:ISOTOPE_STATE:v1`: the artifact has no sample-linked assay, isotope fractions, nuclide ledger or isotopologue evidence. Isotope, nuclide and isotopologue identity therefore remain **`UNRESOLVED`**; nuclide conservation is **`NOT_EVALUATED`**, never PASS.
- `CLM:PNA:C13:PROCESS_BOUNDARY:v1`: the benchmark is a **chemical rearrangement of existing feedstock**, not nuclear transformation or matter creation.
- `CLM:PNA:C13:STRICT_VS_GENERIC:v1`: the special water fixture is strict against the tested mutations, while generic Brahma/evidence contracts remain unsafe for atomic/nuclide claims because all 12 invalid attacks were accepted.

Open contradictions/blockers retained:

- `CTR:PNA:C13:GENERIC_IDENTITY:v1`: generic schemas accept inconsistent atomic number, impossible mass number, resolved-with-empty isotope state and contradictory isotopologue inputs.
- `CTR:PNA:C13:PROVENANCE:v1`: fabricated/unlocatable sources, locator aliases and blank provenance can still support promoted generic claims.
- `CTR:PNA:C13:PROCESS_GATE:v1`: chemical intent can coexist with nuclear-transmutation classification in generic input.
- `CTR:PNA:C13:ELEMENT_VS_NUCLIDE:v1`: element balance is evaluated, but sample nuclide balance is not.

**Vishnu:** `REJECT / CONTRACT_FREEZE_BLOCKED`. Typed element/charge/isotope/nuclide/process ledgers, canonical and authenticated source identity, evidence-derived promotion, committed regressions and independent exact-head re-review are still required.

**Mahesh:** physical/operational release rejected. Read-only analysis and simulation only.

Phase 1 remains **IN PROGRESS**. The draft PR and `main` were not changed by this cycle.

## Next bounded work

The next dependency-safe work is to convert the decisive PNA attacks into committed regression tests and implement closed typed identity/process/provenance records on the draft branch, then run affected/full gates and exact-head independent skeptic and reproducibility review. The next queued Council roles remain queued until actually executed.

---

## Returned output — Experimentalist

# Particle/Nuclear/Atomic experimentalist — analytical verification design for water identity

## Role record and disposition

- `task_id`: `phase1-initial/particle_nuclear_atomic::experimentalist`
- `team_id`: `particle_nuclear_atomic`
- `role`: `experimentalist`
- Question: **Specify elemental, isotope and atomic identity fields required for the first water benchmark without implying nuclear transformation.**
- Reviewed target: draft PR #1 exact head `7ff36f13825f40adbd424b4e1eaa691b32e1b982`; operations start-state commit `d8bb0a002d4ef2e0e04985ce320f14f5a8bcc1ba`.
- Execution boundary: read-only artifact inspection, authoritative-source review and local analytical computation. No physical experiment, gas handling, isotope assay, irradiation, nuclear process, device actuation, repository edit, PR edit or external contact occurred.

**Disposition:** retain the first water benchmark as an **isotope-UNRESOLVED, neutral-species, chemical-rearrangement analytical ledger using existing H2 and O2 feedstock**. Exact elemental and charge identities can be verified from the declared gross formulas and atomic numbers. Mass number, neutron number, nuclide state, isotopologue and sample isotope fractions cannot be verified from the present artifact and must stay `null`/`UNRESOLVED`. The standalone water evaluator is a useful strict fixture, but the generic Brahma/Vishnu/Mahesh path does not yet enforce the proposed atomic/nuclide/process contract; contract freeze remains blocked.

## What was independently checked

The GitHub connector retrieved the three decisive files at the supplied exact commit. Their returned Git blob SHA-1 values matched `git hash-object` over the local bytes:

| Artifact | Exact-head Git blob SHA-1 | Local SHA-256 |
|---|---|---|
| `benchmarks/water_reference.json` | `7d58dd94c81368396115dd7de4c29222291778ca` | `a129fed47b37e03553ec113423fb279302d7e70c5d676d64d6ffa5594560256e` |
| `src/simulation/water_reference.py` | `792bbccf85519c75a85c8b999380395acc9ddaa6` | `2f9ec42482fc710d6af46b502d9e9c6f05a8e15bbc546f1e288cbd082189b5df` |
| `src/brahma/schemas.py` | `2da96fba04cb2b1ac1ed5097a1d4dd80e89cdefc` | `08a6c25ac4050cbb4d72106eca0d0126a46261bfc915c44e250138d58f2683c3` |

Authenticated file URLs:

- https://github.com/dev091/Project-Om/blob/7ff36f13825f40adbd424b4e1eaa691b32e1b982/benchmarks/water_reference.json
- https://github.com/dev091/Project-Om/blob/7ff36f13825f40adbd424b4e1eaa691b32e1b982/src/simulation/water_reference.py
- https://github.com/dev091/Project-Om/blob/7ff36f13825f40adbd424b4e1eaa691b32e1b982/src/brahma/schemas.py

Local affected test command:

`python -m unittest -v tests.test_water_reference tests.test_brahma_phase1 tests.test_integrity_regressions`

Result on 2026-09-10: **26/26 PASS in 0.116 s** (water 13, Brahma Phase 1 four, integrity nine). These are software-contract checks, not experimental proof of water production, sample composition, yield, kinetics, device performance or absence of every nuclear process.

An independent exact-arithmetic command used `Fraction` for reaction coefficients and the exact SI value `N_A = 6.02214076e23 mol^-1`. It returned:

```text
stoichiometric_element_residual = {H: 0, O: 0}
entity_counts = {H2: 6.02214076e23, O2: 3.01107038e23, H2O: 6.02214076e23}
atoms_per_mol_H2O = {H: 1.204428152e24, O: 6.02214076e23}
nuclear_charge_e_per_H2O = 10
electron_count_per_neutral_H2O = 10
net_charge_e_per_H2O = 0
isotope_status = UNRESOLVED
neutron_inventory = null
```

Five independent in-memory negative controls were also applied to the standalone water evaluator. `EXP-PNA-NEG-001` changed isotope status to `PURE_NUCLIDE`; `002` injected a nuclide; `003` changed the reaction equation to nuclear-transmutation wording; `004` changed the charge state to ionized; and `005` declared a physical device. **All 5/5 were rejected** by the closed current evaluator. No new regression file was created.

## Required identity-and-observation contract

The benchmark should separate **declared identity**, **measured sample evidence**, and **derived arithmetic**. A field must not change category implicitly.

### A. Run and sample provenance

| Field | Required type/unit | First benchmark value | Acceptance rule |
|---|---|---|---|
| `identity_contract_version` | closed version string | proposed `1.0.0` | Must bind validator semantics. |
| `benchmark_id` / `run_id` | stable IDs | existing benchmark ID plus actual run ID | A report cannot be reused across runs without a new ID. |
| `artifact_revision` | immutable commit and file hashes | exact head/hash table above | Byte identity must be verified before evaluation. |
| `sample_status` | `NO_PHYSICAL_SAMPLE`, `SAMPLE_PRESENT` | `NO_PHYSICAL_SAMPLE` | Current benchmark is analytical only. |
| `sample_id`, `batch_id`, `chain_of_custody` | IDs/records or `null` | `null` | Mandatory before a measured-isotope claim; forbidden fiction when no sample exists. |
| `measurement_method_id`, `calibration_id`, `reference_material_id` | stable IDs or `null` | `null` | Required only for actual measurements; no method is inferred from a literature table. |
| `retrieved_source_sha256` | 64 lowercase hex or `null` | unresolved for scientific web records | URL/access date alone is not content-addressed evidence. |

### B. Process boundary

| Field | First benchmark value | Validation |
|---|---|---|
| `process_class` | `CHEMICAL_REARRANGEMENT` | Closed enum; unknown class blocks promotion. |
| `feedstock_basis` | `EXISTING_H2_AND_O2` | Matter inventory is required; no matter-creation wording. |
| `reaction_extent` / `unit` | decimal string `1` / `mol` | Existing stipulated endpoint only; not observed yield. |
| `temperature` / `unit` | `298.15` / `K` | Reference endpoint state. |
| `pressure` / `unit` | `1` / `bar` | Do not substitute the 1931 paper's `1 atm` without conversion and boundary annotation. |
| `physical_execution` | `false` | Any conflict with the no-sample/no-device state rejects. |
| `nuclear_transformation_present` | `false` | If any `Z`, `A` or nuclear-state transition appears, chemical validation must reject and deep review must start. |
| `nuclear_reaction`, `q_value`, `radiation_products` | `null`, `null`, empty | Non-null data collide with the declared chemical boundary. |
| `matter_creation_claim` | `false` | Water is formed by rearranging existing atoms; total input/output inventory must be explicit. |

### C. Species, element and charge records

For each `H2(g)`, `O2(g)` and `H2O(l)` row require: stable `species_id`; canonical formula; phase; role; exact rational coefficient; amount as finite decimal string plus `mol`; integer `net_charge_e`; formula/phase/charge source IDs; and derivation IDs.

Each nested element record requires:

- stable `element_id`;
- canonical `element_symbol` and name;
- integer `atomic_number_Z` (`H=1`, `O=8`);
- exact positive integer atoms per entity (`H2`: H=2; `O2`: O=2; `H2O`: H=2, O=1);
- derived amount in `mol-atoms` and entity count with units;
- source IDs and content identities.

Whole-species charge requires integer `net_charge_e`, integer `total_nuclear_charge_e`, integer `total_electron_count`, and an optional explicitly modeled external electron reservoir. For neutral H2O the derived values are `+10 e`, `10 electrons`, net `0 e`. With the exact SI elementary charge `e = 1.602176634e-19 C`, the net value is exactly `0 C`; this does not assign localized electron populations or partial charges to individual bonded atoms. Formal charge, oxidation state and force-field partial charge must be different typed fields and cannot satisfy exact net-charge conservation.

**Tolerance policy:** formula multiplicities, atomic numbers, rational stoichiometry, integer net charge and exact element residuals admit **zero tolerance**. Decimal serialization must be finite and unit-bearing. The existing `0.0001 g mol^-1` tolerance is only for rounded conventional formula-mass consistency; it cannot certify nuclear/rest-mass closure.

### D. Isotope/nuclide identity state machine

`isotope_status` must be one of `UNRESOLVED`, `SAMPLE_MEASURED`, `REFERENCE_RANGE_ONLY`, or `MODELED`. For this benchmark it remains `UNRESOLVED`.

While `UNRESOLVED`, the following fields must be present as `null` (or absent only if a versioned schema explicitly mandates absence):

- `mass_number_A`, `neutron_number_N`, `nuclide_symbol`, `nuclide_state`, `isomer_index`;
- `relative_atomic_mass`, `exact_isotopologue_mass`, `isotopologue`;
- `nuclide_amount_fractions`, `isotope_ratio_values`, `fractionation_model`;
- `input_nuclide_ledger`, `output_nuclide_ledger`, `neutron_inventory`.

If future sample evidence changes status to `SAMPLE_MEASURED`, require sample ID, method/calibration/reference-material IDs, measured ratios or amount fractions (dimensionless), standard uncertainty, coverage factor/coverage probability when expanded uncertainty is reported, covariance where material, acquisition timestamp, analyst/instrument provenance, raw-data hash and method/version. Each explicit nuclide requires consistent integers `A >= Z`, `N=A-Z`, a nuclear-state enum, and an evaluated-mass source. Fraction normalization must use a preregistered uncertainty rule; never silently renormalize.

CIAAW's 2024 representative normal-material intervals may be stored only as `REFERENCE_RANGE_ONLY`: H-1 `[0.99972, 0.99999]`, H-2 `[0.00001, 0.00028]`; O-16 `[0.99738, 0.99776]`, O-17 `[0.000367, 0.000400]`, and O-18 `[0.00187, 0.00222]`, all dimensionless. They do not identify this benchmark's hypothetical sample, do not exclude tritium in an arbitrary sample, and cannot choose a molecular isotopologue. Likewise H and O standard atomic-weight intervals `[1.00784,1.00811]` and `[15.99903,15.99977]` are normal-material reference ranges, not nuclide masses or sample assays.

**Measurement tolerance policy:** no universal isotope tolerance is defensible here. A future assay must declare the measurand, matrix, method, calibration, uncertainty model and decision rule before data are viewed. Acceptance is against that preregistered uncertainty/coverage requirement, not an invented Project Om number.

## Safe analytical verification protocol

This protocol verifies a digital evidence package only; it is not a physical experimental procedure.

1. **Authenticate bytes.** Resolve the immutable commit and verify file hashes. Reject moving branch names, missing blobs, placeholder hashes and mismatched canonical JSON.
2. **Verify boundary coherence.** Require no physical sample/device, existing feedstock, `CHEMICAL_REARRANGEMENT`, `nuclear_transformation_present=false` and null nuclear outputs. Any collision is a hard reject, not a warning.
3. **Recompute gross identity.** Parse canonical formulas independently; cross-check symbols/names/`Z`; derive atoms per entity and exact element residuals with integer/rational arithmetic. For the stored equation, H and O residuals must equal exactly zero.
4. **Recompute charge.** Derive nuclear charge from `sum(Z * multiplicity)` and whole-species electron count from declared net charge. Sum reactant/product/external charge exactly. Do not use partial charges.
5. **Gate isotope fields.** With `UNRESOLVED`, assert every nuclide/isotopologue/neutron/fraction field is null and set `nuclide_conservation_status=NOT_EVALUATED`. A conventional molar mass must never populate any isotope field.
6. **Bind observations to claims.** Every claimed identity must cite source IDs, immutable content identity, derivation, assumption and falsifier IDs. Caller-supplied `DEMONSTRATED` labels cannot promote evidence.
7. **Run negative controls.** At minimum retain `EXP-PNA-NEG-001..005` and Cycle 12's atomic/nuclear attacks as committed regressions. Require all invalid cases to reject and valid unresolved-water controls to pass at the same exact head.
8. **Issue separate receipts.** Report `element_balance`, `charge_balance`, `isotope_identity`, `nuclide_balance`, `process_class`, `source_provenance` and `physical_scope` separately. `NOT_EVALUATED` is never equivalent to `PASS`.
9. **Independent review.** A different skeptic and reproducibility role must authenticate the new exact head and rerun the same fixtures before Vishnu freeze. Mahesh must independently reject any physical-scope collision.

## Claim, assumption, contradiction, dissent and falsification ledger

### Claims

- `CLM:PNA:EXP:C13:ELEMENT:v1` — The authenticated manifest's exact formula/stoichiometry yields zero H and O element residuals. **Grade:** demonstrated analytical/software result; high confidence for authenticated bytes, not a measurement.
- `CLM:PNA:EXP:C13:CHARGE:v1` — Under the manifest's declared neutral-species boundary, H2, O2 and H2O have exact whole-species net charge zero; neutral H2O has nuclear charge `+10 e` and 10 electrons. **Grade:** modeled exact arithmetic from authoritative `Z` values and a declared charge; not measured charge density.
- `CLM:PNA:EXP:C13:ISOTOPE:v1` — No sample, assay, ratio/fraction data or nuclide evidence exists in the reviewed package; isotope/nuclide/isotopologue identity therefore remains `UNRESOLVED`. **Grade:** demonstrated artifact fact plus fail-closed inference; high confidence for this head.
- `CLM:PNA:EXP:C13:PROCESS:v1` — The artifact describes formation of water by chemical rearrangement of existing H2/O2 and contains no nuclear model, change in `Z/A`, Q-value or radiation product. **Grade:** demonstrated artifact scope; it is not proof about an unobserved physical process.
- `CLM:PNA:EXP:C13:STRICT_FIXTURE:v1` — The standalone evaluator passed 26 affected tests and rejected 5/5 independent identity/boundary attacks. **Grade:** reproduced software behavior; high confidence for the authenticated inspected files.

### Assumptions

- `ASM:PNA:EXP:C13:ENTITY:v1` — The declared formulas denote H2, O2 and H2O molecular entities, and the mole/entity conversion uses exact SI `N_A`.
- `ASM:PNA:EXP:C13:NO_SAMPLE:v1` — The benchmark has no physical sample; every sample-specific measurement field is null.
- `ASM:PNA:EXP:C13:NEUTRAL:v1` — `neutral_species` is intended to mean integer molecular charge `0 e`; a future typed validator must recompute this.
- `ASM:PNA:EXP:C13:MASS:v1` — Stored molar masses are rounded conventional chemical values, not exact isotope-resolved masses.
- `ASM:PNA:EXP:C13:ENDPOINT:v1` — One mole of product is stipulated for ledger evaluation; conversion, rate, yield and purity are not predictions.

### Contradictions and dissent

- `CTR:PNA:EXP:C13:ELEMENT_VS_NUCLIDE:v1` — **OPEN:** element balance passes while nuclide balance cannot be evaluated. Resolution requires typed sample/nuclide evidence or an explicit `NOT_EVALUATED` result; current evidence cannot support a nuclide PASS.
- `CTR:PNA:EXP:C13:STRICT_VS_GENERIC:v1` — **OPEN:** the standalone fixture rejects injected isotope/nuclear metadata, but generic Brahma nodes/properties still lack typed atomic/nuclide/process validation described in Cycle 12.
- `CTR:PNA:EXP:C13:PRESSURE:v1` — **RESOLVED for interpretation:** the current benchmark uses `1 bar`; the 1931 primary calorimetry reports `1 atm`. The paper supports sign/phase/scale, not exact identity of the current reference boundary.
- `CTR:PNA:EXP:C13:MASS_LANGUAGE:v1` — **OPEN:** a check named `rounded_mass_balance` risks sounding like exact mass conservation. It is only conventional formula-mass consistency within `0.0001 g mol^-1`.
- `DISS:PNA:EXP:C13:DOMINANT_ISOTOPOLOGUE:v1` — Dominant normal-material abundances do not justify defaulting to H2-16O for an unspecified molecule or sample.
- `DISS:PNA:EXP:C13:EXPERIMENTAL_LABEL:v1` — Passing a digital benchmark or reproducing historical literature values is not a new physical experiment and must not be reported as one.

### Unknowns

- `UNK:PNA:EXP:C13:SAMPLE:v1` — sample identity, origin, chain of custody, purity and phase history.
- `UNK:PNA:EXP:C13:ISOTOPES:v1` — H/O isotope ratios, amount fractions, isotopologue distribution, tritium status and covariance.
- `UNK:PNA:EXP:C13:NUCLEAR_STATE:v1` — nuclide ground/metastable state data and neutron inventory.
- `UNK:PNA:EXP:C13:SOURCE_BYTES:v1` — immutable retrieved-byte hashes for CIAAW, BIPM, NIST data and the historical paper.
- `UNK:PNA:EXP:C13:PHYSICAL:v1` — real conversion, kinetics, yield, purity, emissions, device energy and upstream resources.
- `UNK:PNA:EXP:C13:GENERIC_GATE:v1` — exact behavior after the proposed typed Brahma/Vishnu/Mahesh integration because it has not been implemented.

### Falsification conditions

- `FAL:PNA:EXP:C13:ELEMENT:v1` — falsify the analytical balance claim if independent exact parsing of the authenticated manifest produces nonzero H or O residual.
- `FAL:PNA:EXP:C13:ISOTOPE_LEAK:v1` — reject if any isotope, mass number, neutron count, isotopologue or nuclide PASS is inferred while status is `UNRESOLVED`.
- `FAL:PNA:EXP:C13:CHARGE:v1` — reject if formula/`Z`/electron count/net charge disagree or reactant-product-external charge residual is nonzero.
- `FAL:PNA:EXP:C13:PROCESS_COLLISION:v1` — reject chemical-mode acceptance if any `Z`, `A` or nuclear state changes, or if a Q-value/radiation/nuclear equation is populated.
- `FAL:PNA:EXP:C13:EVIDENCE:v1` — reject promotion when sample/method/source IDs or content hashes are absent, duplicated, mutable or inconsistent with the claim.
- `FAL:PNA:EXP:C13:REGRESSION:v1` — refute strict-fixture readiness if any `EXP-PNA-NEG-001..005` attack is accepted on the reviewed head.
- `FAL:PNA:EXP:C13:PROMOTION:v1` — contract-freeze blocker clears only after typed validators exist, all Cycle 12/13 attacks are committed and rejected, valid controls pass, full CI succeeds at the exact head, and independent skeptic/reproducibility receipts agree.

## Evidence ledger (accessed 2026-09-10)

| Source ID | Source | Direct support | Grade and boundary |
|---|---|---|---|
| `SRC:PNA:EXP:C13:CIAAW_SAW:v1` | CIAAW, *Standard Atomic Weights 2024*, https://ciaaw.org/atomic-weights.htm | `Z(H)=1`, `Z(O)=8`; normal-material H/O atomic-weight intervals; explicit natural/material variation context | Authoritative current evaluated data (`A2`); not a sample assay or nuclide mass. |
| `SRC:PNA:EXP:C13:CIAAW_ISO:v1` | CIAAW, *Isotopic Compositions of the Elements 2024*, https://ciaaw.org/isotopic-abundances.htm | H-1/H-2 and O-16/O-17/O-18 representative composition intervals listed above | Authoritative current evaluated data (`A2`); reference ranges cannot identify this sample/molecule. |
| `SRC:PNA:EXP:C13:NIST_H:v1` | NIST PML, *Atomic Weights and Isotopic Compositions for Hydrogen*, https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ele=H | Evaluated nuclide relative masses/compositions when an explicit nuclide is actually declared | Authoritative evaluated portal (`A2`); not evidence that the benchmark contains a specific nuclide. |
| `SRC:PNA:EXP:C13:NIST_O:v1` | NIST PML, *Atomic Weights and Isotopic Compositions for Oxygen*, https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ele=O | Same role for oxygen | Authoritative evaluated portal (`A2`); same limitation. |
| `SRC:PNA:EXP:C13:BIPM_SI:v1` | BIPM, *SI Brochure, 9th edition*, https://www.bipm.org/en/publications/si-brochure | Exact `N_A=6.02214076e23 mol^-1` and `e=1.602176634e-19 C`; unit discipline | Defining metrological standard (`A0`); exact constants do not make a sample measured. |
| `SRC:PNA:EXP:C13:ROSSINI1931:v1` | F. D. Rossini, *The Heat of Formation of Water*, NBS Journal of Research 6 (1931), https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf | Two sets of nine experiments; liquid-water heat-of-formation scale, 25 °C and 1 atm; reported 285,890 absolute J/mol and ±40 J/mol | Primary historical experimental report (`A1`); supports sign/phase/scale, not current 1-bar exact value, isotope identity or physical execution now. |
| `SRC:PNA:EXP:C13:WATER:v1` | Exact-head water manifest/evaluator URLs above | Current declared digital identity, boundary and deterministic behavior | Primary software artifact; not independent scientific evidence. |
| `SRC:PNA:EXP:C13:CYCLE12:v1` | Cycle 12 evidence, https://github.com/dev091/Project-Om/blob/8455423414a2502bfb56d68e29234200d0993830/research/operations/cycles/2026-09-10T205853Z-qft-synthesis-atomic-contract-cycle.md | Prior theorist/computational design, negative probes and gate status | Internal prior analysis; experimentally challenged here only at the digital-artifact level. |

The source URLs were live-inspected in this runtime, but their bytes were not archived. Therefore source-content immutability remains an explicit blocker rather than being overstated.

## Cycle 12 assessment and gates

Cycle 12's narrow conclusions are supported: the strict water evaluator keeps isotope status unresolved, rejects identity/nuclear tampering, and reproduces gross H/O/neutral-charge arithmetic; conventional molar mass does not resolve isotope identity. Its broader blocker is also preserved: the generic Brahma schema contains no closed typed atomic/nuclide/process records and Vishnu is only a scaffold. This role adds an observation/provenance state machine and a safe analytical verification receipt design; it does not close implementation gaps.

- **Vishnu: `REJECT / BLOCK_CONTRACT_FREEZE`.** The exact-head standalone fixture is reproducible and strict within its pinned shape, but typed atomic/charge/nuclide ledgers, source-byte binding, evidence-derived promotion and independent exact-head re-review are absent. Element/charge arithmetic cannot be promoted to nuclide conservation or physical feasibility.
- **Mahesh: `ALLOW_READ_ONLY_ANALYSIS_ONLY`.** This run stayed within digital inspection and computation. Any physical hydrogen/oxygen use, ignition, isotope separation/assay, radioactive material, irradiation, transmutation, radiation generation, device control or practical-production claim is outside this task and remains blocked pending a separately authorized hazard/legal/misuse review.

## Highest-value next bounded work

1. Implement versioned closed records for process, sample provenance, species, element, whole-species charge, isotope state and nuclide identity on the draft branch.
2. Make unresolved isotope status actively null-lock every nuclide/isotopologue/neutron field and issue `NOT_EVALUATED` for nuclide conservation.
3. Convert Cycle 12 attacks plus `EXP-PNA-NEG-001..005` into committed regressions; forbid generic-property shadowing and caller-declared evidence promotion.
4. Bind sources and measurements to immutable content identities and derived receipts; distinguish normal-material reference intervals from sample measurements.
5. Run affected and full repository gates/CI at the new exact head, then require independent skeptic and reproducibility review before any Vishnu freeze or merge.

No claim in this report establishes a new experiment, nuclear transformation, practical creation, isotope identity or physical production.


---

## Returned output — Literature reviewer

# Project Om Council role report — Particle/Nuclear/Atomic literature reviewer

## Task identity and disposition

- `task_id`: `phase1-initial/particle_nuclear_atomic::literature_reviewer`
- `team_id`: `particle_nuclear_atomic`
- `role`: `literature_reviewer`
- Question: **Specify elemental, isotope and atomic identity fields required for the first water benchmark without implying nuclear transformation.**
- Reviewed software target: draft PR #1 exact head `7ff36f13825f40adbd424b4e1eaa691b32e1b982`.
- Prior evidence: Cycle 12 at commit `8455423414a2502bfb56d68e29234200d0993830`; operations start-state commit `d8bb0a002d4ef2e0e04985ce320f14f5a8bcc1ba`.
- Access date for external sources: `2026-09-10`.
- Scope: read-only source and contract verification. No repository/branch/state/PR was changed, no physical action was performed, and no person or paid service was contacted.

**Disposition:** the benchmark may identify the elements hydrogen (`Z=1`) and oxygen (`Z=8`), count H and O atoms from formula/stoichiometry, and label the declared molecular species as neutral H2, O2 and H2O. It may not identify a sample's hydrogen or oxygen nuclides, isotope amount fractions, neutron inventory, or water isotopologue. Those fields remain `UNRESOLVED`, and nuclide-level balance remains `NOT_EVALUATED`, until sample-linked isotope evidence exists. The reaction stays `CHEMICAL_REARRANGEMENT`; neither a formula, a conventional molecular weight nor an elemental atom-balance PASS implies nuclear transformation.

## Evidence vocabulary

- `A0`: an exact SI definition/defining constant or exact arithmetic from declared typed inputs.
- `A2`: an authoritative terminology record or evaluated reference table, with the stated edition/scope.
- `B1`: reproducible local modeled/derived output; not a measurement.
- `C0`: unresolved, speculative or materially incomplete; cannot be promoted.
- Claim mode is recorded independently as `DEFINED | EVALUATED | DERIVED | MEASURED | UNRESOLVED`.

## Authoritative source register

| Source ID | Canonical identity, edition/version and aliases | What was directly verified and what it supports | Grade / boundary |
|---|---|---|---|
| `SRC:PNA:LIT:C13:IUPAC-ISO` | IUPAC Gold Book term **isotopes**, DOI `10.1351/goldbook.I03331`; canonical DOI URL `https://doi.org/10.1351/goldbook.I03331`; title/publisher identity independently returned by Crossref. | Stable term identity for isotopes. It supports treating isotopes as members of one element distinguished at nuclear identity level; it does not supply sample composition. | `A2`, terminology. The current Gold Book term endpoint returned HTTP 403 in this runtime, so retrieved current term bytes/version are `UNKNOWN`; do not claim an immutable current snapshot. |
| `SRC:PNA:LIT:C13:IUPAC-NUC` | IUPAC Gold Book term **nuclide**, DOI `10.1351/goldbook.N04257`; canonical DOI URL `https://doi.org/10.1351/goldbook.N04257`; title/publisher verified through Crossref. | Stable term identity for a nuclear species defined by nuclear composition/state. It motivates separate `Z`, `A`, neutron number and nuclear-state fields. | `A2`, terminology; current term bytes/version `UNKNOWN` for the same HTTP-403 reason. |
| `SRC:PNA:LIT:C13:IUPAC-ILOG` | IUPAC Gold Book term **isotopologue**, DOI `10.1351/goldbook.I03351`; canonical DOI URL `https://doi.org/10.1351/goldbook.I03351`; accessible official archive `https://old.goldbook.iupac.org/html/I/I03351.html`, Gold Book 2nd ed., online corrected version 2.3.3, last update 2014-02-24. | The accessible entry defines an isotopologue as a molecular entity differing only in isotopic composition and gives CH4/CH3D/CH2D2 examples. This supports keeping molecular isotope identity separate from elemental formula identity. | `A2`, terminology; archive edition pinned. Current 5th-edition term bytes were not retrieved. |
| `SRC:PNA:LIT:C13:IUPAC-Z` | IUPAC Gold Book term **atomic number**, DOI `10.1351/goldbook.A00499`; canonical DOI URL `https://doi.org/10.1351/goldbook.A00499`; title/publisher verified through Crossref. | Stable source identity for the integer `Z`. NIST operationally corroborates its use together with symbol and mass number to identify an isotope. | `A2`; current term bytes/version `UNKNOWN`. |
| `SRC:PNA:LIT:C13:IUPAC-A` | IUPAC Gold Book term **mass number**, DOI `10.1351/goldbook.M03726`; canonical DOI URL `https://doi.org/10.1351/goldbook.M03726`; title/publisher verified through Crossref. | Stable source identity for integer mass number `A`; does not mean relative atomic mass in Da. | `A2`; current term bytes/version `UNKNOWN`. |
| `SRC:PNA:LIT:C13:NIST-COLS` | NIST PML, *Atomic Weights and Isotopic Compositions — Column Descriptions*, `https://www.nist.gov/pml/atomic-weights-and-isotopic-compositions-column-descriptions`, created 2009-09-01, updated 2023-03-01. | Directly states the isotope columns are atomic number, symbol and mass number; defines relative atomic mass as a ratio on the neutral ground-state carbon-12 scale; labels isotopic composition as representative mole fractions and warns they need not match a specific natural material; states standard atomic weight depends on material origin/treatment. | `A2`, evaluated-data documentation; not sample measurement. |
| `SRC:PNA:LIT:C13:NIST-H` | NIST PML live table, *Atomic Weights and Isotopic Compositions for Hydrogen*, `https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ele=H`. | Lists H-1, H-2/D and H-3/T by mass number, relative atomic mass and representative composition. Values visible on access: H-1 `1.00782503223(9)` with representative fraction `0.999885(70)`; H-2 `2.01410177812(12)` with `0.000115(70)`; H-3 `3.0160492779(24)` with no representative fraction. | `A2`, evaluated/representative table. D and T are aliases, not separate elements. Not evidence of the benchmark sample. |
| `SRC:PNA:LIT:C13:NIST-O` | NIST PML live table, *Atomic Weights and Isotopic Compositions for Oxygen*, `https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ele=O`. | Lists O-16, O-17 and O-18: relative masses `15.99491461957(17)`, `16.99913175650(69)`, `17.99915961286(76)` and representative fractions `0.99757(16)`, `0.00038(1)`, `0.00205(14)`. | `A2`, evaluated/representative table; not sample evidence. |
| `SRC:PNA:LIT:C13:CIAAW-2024` | CIAAW, *Standard Atomic Weights 2024*, `https://ciaaw.org/atomic-weights.htm`; table says it is based on *Atomic Weights 2021* with 2024 Gd/Lu/Zr revisions. | Directly gives `Z=1`, H standard atomic-weight interval `[1.00784, 1.00811]`, and `Z=8`, O interval `[15.99903, 15.99977]`; marks both for possible modified isotopic compositions. It explicitly says values apply to normal materials. | `A2`, evaluated standard atomic weights, dimensionless. Not isotope identity or sample composition. |
| `SRC:PNA:LIT:C13:CIAAW-H` | CIAAW hydrogen element record, `https://ciaaw.org/hydrogen.htm`; includes stable H-1/protium and H-2/deuterium/D and radioactive H-3/tritium/T context; cites IUPAC/CIAAW reviews. | Directly provides normal-source amount-fraction ranges: H-1 `[0.99972, 0.99999]`, H-2 `[0.00001, 0.00028]`; VSMOW H-2 fraction `0.00015574(5)` is tied to that reference material. It documents large source variation. | `A2`. VSMOW values apply only if VSMOW/sample traceability is established. |
| `SRC:PNA:LIT:C13:CIAAW-O` | CIAAW oxygen element record, `https://ciaaw.org/oxygen.htm`; cites IUPAC/CIAAW reviews. | Directly provides normal-source ranges O-16 `[0.99738, 0.99776]`, O-17 `[0.000367, 0.000400]`, O-18 `[0.00187, 0.00222]`, and explains water isotope-ratio scales including VSMOW and natural variation. | `A2`. These ranges do not identify any Project Om sample. |
| `SRC:PNA:LIT:C13:CIAAW-NORMAL` | CIAAW, *Normal Materials*, definition revised in 2017; `https://ciaaw.org/normal-materials.htm`; underlying clarification: Coplen et al., *Pure Appl. Chem.* 90, 1221–1224 (2018). | Directly defines the broad material population to which standard atomic weights apply and excludes deliberate/undisclosed/inadvertent artificial isotopic modification, extraterrestrial material and exceptional anomalous specimens. | `A2`, population boundary. A caller's bare `normal_material=true` is not sample proof. |
| `SRC:PNA:LIT:C13:BIPM-SI` | BIPM, *The International System of Units (SI)*, 9th ed. (2019), version 4.01, updated 2026; DOI `10.59161/AUEZ1291`; official PDF `https://www.bipm.org/documents/20126/41483022/SI-Brochure-9.pdf`. | Directly fixes `N_A = 6.02214076e23 mol^-1` and `e = 1.602176634e-19 C`; says amount of substance counts specified elementary entities; relates molar mass to relative atomic mass; distinguishes mass number from a mass quantity. | `A0` for exact constants/definitions. It does not establish which isotopes are present. |
| `SRC:PNA:LIT:C13:NIST-WEB` | NIST Chemistry WebBook SRD 69 species records: water `https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185`, hydrogen `...ID=C1333740`, oxygen `...ID=C7782447`; accessed live, ©2026 page footer. | Directly displays H2O/H2/O2 formulas and molecular weights `18.0153`, `2.01588`, `31.9988`; the water record separately links isotopologues. This supports the repository's conventional chemical arithmetic and proves that generic water and its isotopologues are distinct records. | `A2`, evaluated species metadata. The displayed single molecular weights do not identify isotope fractions or exact sample molar mass. |

The browser exposed rendered current content, not immutable source bytes. `retrieved_sha256`, HTTP ETag, and archived content-addressed copies for all external records are therefore `UNKNOWN`; this remains a provenance blocker.

## Terminology and boundary contract

1. **Elemental identity** is the chemical-element layer: canonical symbol/name and integer atomic number `Z`. For the declared formula entities, H is `Z=1` and O is `Z=8`. This does not identify neutron count.
2. **Isotope relationship** groups nuclides of the same element. Canonical members must use `(Z,A,nuclear_state)`; aliases such as D and T normalize to H-2 and H-3, never to new element IDs.
3. **Nuclide identity** is a nuclear-species record. Minimum identity is integer `Z`, integer mass number `A`, derived integer `N=A-Z`, plus nuclear energy/isomer state. Relative atomic mass in Da is a separate measured/evaluated quantity and cannot replace `A`.
4. **Isotopologue identity** is molecular identity at specified isotopic composition. `H2O` alone is element-level molecular formula, not shorthand for H2-1 O-16. H2O, HDO/DHO, D2O, H2-18O and other isotope-resolved entities require explicit site/multiplicity records and canonical isotope IDs.
5. **Sample identity/composition** ties isotope assertions to a real or declared material. A CIAAW standard interval, NIST representative composition, VSMOW value or NIST WebBook molecular weight is not a measurement of the benchmark sample. Without specimen/lot/origin, method, reference scale/material, calibrated results and uncertainty, composition stays `UNRESOLVED`.
6. **Process identity** is independent of entity identity. Rearranging existing H2 and O2 into H2O without changing `(Z,A,nuclear_state)` is chemical. Isotope exchange can change which molecule carries a pre-existing nuclide while remaining chemical; a change of `Z`, `A` or nuclear state is nuclear and requires a separate nuclear pathway/evidence/safety gate.

## Quantities safely derivable for the current benchmark

These are typed arithmetic from the declared formula and charge state, not observations:

| Stable claim | Quantity | Mode / grade | Boundary |
|---|---|---|---|
| `CLM:PNA:LIT:C13:001` | H has `Z=1`; O has `Z=8`. | `EVALUATED`, `A2` | Element identity only. |
| `CLM:PNA:LIT:C13:002` | One H2O formula entity contains 2 H atoms and 1 O atom, hence 3 atoms and 10 protons; total nuclear charge is `+10 e`. | `DERIVED`, `B1` | Formula/entity arithmetic; isotope independent but not sample measurement. |
| `CLM:PNA:LIT:C13:003` | If the entity is explicitly neutral H2O, electron count is 10 and net charge is `0 e`. Using exact SI `e`, the magnitudes of nuclear/electronic charge per formula entity are `1.602176634e-18 C`. | `DERIVED` from `A0` constant, `B1` arithmetic | Ground/electronic excitation is not inferred; only count and declared charge. |
| `CLM:PNA:LIT:C13:004` | A declared amount of exactly `1 mol` H2O formula entities corresponds by definition to `6.02214076e23` formula entities, `1.204428152e24` H atoms and `6.02214076e23` O atoms. | `DEFINED/DERIVED`, `A0/B1` | Counts specified entities; says nothing about isotope fractions, yield or an actual sample. |
| `CLM:PNA:LIT:C13:005` | CIAAW 2024 H and O standard atomic weights are intervals, `[1.00784,1.00811]` and `[15.99903,15.99977]`, because relevant terrestrial compositions vary. | `EVALUATED`, `A2` | Normal-material population; not a specific specimen. |
| `CLM:PNA:LIT:C13:006` | The repository's `18.0153`, `2.01588`, `31.9988` values match current NIST WebBook displays and are valid only as conventional chemical-precision species weights in the stated ledger. | `EVALUATED`, `A2` | They cannot set `A`, `N`, isotope fraction or exact mass-energy closure. |
| `CLM:PNA:LIT:C13:007` | Current benchmark isotope/nuclide/isotopologue status is `UNRESOLVED`; neutron inventory and nuclide balance are `NOT_EVALUATED`. | `UNRESOLVED`, `C0` | Required conservative state, not a negative measurement. |
| `CLM:PNA:LIT:C13:008` | Elemental H/O atom-balance PASS is compatible with unresolved isotope composition and does not evidence transmutation or production. | `DERIVED`, `B1` | Chemical bookkeeping only. |

## Minimum fail-closed identity fields

All records require `schema_version`, stable record ID, `claim_mode`, evidence grade, `source_ids`, and a content/provenance hash. `null` means unknown; it never means zero, natural abundance, normal material or protium/oxygen-16.

| Record | Mandatory fields | Fail-closed cross-checks |
|---|---|---|
| `ElementIdentity` | `element_id`, canonical `symbol`, canonical `name`, integer `atomic_number_Z`, source edition/ID | Symbol/name/`Z` must resolve to one canonical element. For current water only H/1 and O/8 pass. Alias collisions or caller-only strings reject. |
| `NuclideIdentity` | `nuclide_status`, `element_id`, integer `Z`, integer `A`, derived integer `N`, `nuclear_state = ground | metastable(label) | unknown`, canonical nuclide ID, optional evaluated `relative_atomic_mass_Da` with uncertainty/source | If status is resolved, require `A >= Z >= 1`, `N=A-Z`, element-`Z` agreement and nuclear-state identity. Mass number is an integer count; Da mass must not populate it. Missing/contradictory fields block nuclide claims. |
| `AtomicEntity` | atom/ion ID, linked element/nuclide record, integer `charge_e`, integer `electron_count` or `UNRESOLVED`, electronic state/status | When electron count is asserted, require `electron_count = Z - charge_e` for ordinary atoms/ions. Neutral must be explicit, not assumed from formula. Nuclear and electronic state are separate. |
| `MolecularEntity` | species ID, canonical formula, atom multiplicities, phase, integer net `charge_e`, `isotopologue_status`, optional isotope/site assignment with nuclide IDs, source IDs/aliases | Bare H2O validates only 2 H + 1 O. Resolved isotopologue requires every isotope assignment/multiplicity and must reconstruct formula/charge. Do not default to H2-1 O-16. Isotopomer/site claims require explicit position mapping; `HDO` and `DHO` normalize according to declared convention. |
| `SampleIsotopeComposition` | stable sample/specimen/lot ID, material origin/treatment, collection/preparation timestamps, `normal_material_status`, measured isotope amount fractions (`mol/mol`, dimensionless), method/instrument, calibration/reference material and scale (for water typically VSMOW where applicable), uncertainty/coverage/covariance, lab/data record, retrieved bytes/hash | Fractions for each element sum to 1 only within preregistered uncertainty; omitted isotopes remain unknown, not zero. CIAAW intervals/NIST representative fractions may be priors/reference context only. No sample-linked measurement/provenance means `UNRESOLVED`. |
| `ProcessClassification` | `CHEMICAL_REARRANGEMENT | NUCLEAR_TRANSMUTATION | PARTICLE_PROCESS | UNKNOWN`, closed/open boundary, initial/final/exchange entity ledgers, evidence IDs, safety state | Chemical mode requires invariant total `Z`-grouped atom inventory and, if nuclides are resolved, invariant `(Z,A,nuclear_state)` inventory including exchanges. Unknown nuclides allow elemental PASS but force nuclide balance `NOT_EVALUATED`. Any asserted `Z/A/state` change rejects chemical mode and routes to nuclear review; no auto-upgrade from kinematic possibility. |

For the current water manifest, the permitted resolved subset is: element records H/1 and O/8; formulas H2, O2, H2O; declared neutral species; exact rational stoichiometric coefficients; conventional formula-mass basis; and `process_class=CHEMICAL_REARRANGEMENT`. Required unresolved subset is: all `A`, `N`, isotope fractions, isotopologue IDs, sample isotope provenance and nuclide conservation result.

## Assumptions, contradictions, unknowns and falsification

### Assumptions

- `ASSUMP:PNA:LIT:C13:001`: the benchmark's symbols H and O use current IUPAC/CIAAW element identities. Critical; sourced to `IUPAC-Z`, `CIAAW-2024`.
- `ASSUMP:PNA:LIT:C13:002`: `neutral_species` is a declared modeling condition, not measured charge state. Critical; source context `BIPM-SI`, repository manifest.
- `ASSUMP:PNA:LIT:C13:003`: `1 mol` means one mole of explicitly specified H2O formula entities. Critical; `BIPM-SI`.
- `ASSUMP:PNA:LIT:C13:004`: NIST WebBook single molecular weights are used only for conventional formula accounting. Critical; `NIST-WEB`, `CIAAW-2024`.
- `ASSUMP:PNA:LIT:C13:005`: no physical sample or isotope analysis is represented by the current artifact. Critical; repository manifest and Cycle 12.

### Contradictions and resolutions

- `CONTRA:PNA:LIT:C13:001` — **OPEN against generic schema; resolved only in closed water manifest.** Single WebBook molecular weights coexist with CIAAW H/O interval standard atomic weights. Resolution: label the former `conventional_formula_molar_masses`; forbid their use as sample/isotopologue identity. Falsifier: any validator accepts `18.0153` as proof of H2-1 O-16 or a measured sample molar mass.
- `CONTRA:PNA:LIT:C13:002` — **OPEN against generic schema.** NIST representative fractions and CIAAW normal-material ranges differ in scope/numbers. They are not competing measurements of this sample. Resolution requires typed `population_scope` and source-edition fields; until then sample composition is `UNRESOLVED`.
- `CONTRA:PNA:LIT:C13:003` — **OPEN provenance limitation.** Stable IUPAC term DOIs and titles were verified, but current Gold Book term bytes were blocked; only the official 2.3.3 isotopologue archive was retrieved. Therefore current term text/version must not be claimed content-addressed or exact.
- `CONTRA:PNA:LIT:C13:004` — **RESOLVED by scope.** Elemental atom balance can pass while nuclide balance is unevaluated. It is a contradiction only if one PASS is promoted as the other; the contract must keep separate result IDs/statuses.

### Unknowns

- `UNK:PNA:LIT:C13:001`: sample identity, origin, lot, preparation and custody.
- `UNK:PNA:LIT:C13:002`: H-1/H-2/H-3 and O-16/O-17/O-18 sample amount fractions and covariance.
- `UNK:PNA:LIT:C13:003`: water isotopologue distribution, including HDO/DHO normalization convention.
- `UNK:PNA:LIT:C13:004`: neutron inventory, nuclide-level mass and conservation closure.
- `UNK:PNA:LIT:C13:005`: external-source immutable bytes, hashes, ETags and archival snapshots.
- `UNK:PNA:LIT:C13:006`: measurement method, detection limits, calibrated reference materials/scales and uncertainty coverage.

### Falsification conditions

- `FAL:PNA:LIT:C13:001`: reject this field model if an authoritative updated IUPAC definition makes `(Z,A,nuclear_state)` insufficient or materially changes isotope/isotopologue boundaries; pin the new edition and migrate explicitly.
- `FAL:PNA:LIT:C13:002`: reject `UNRESOLVED` only when a sample-linked, calibrated, uncertainty-bearing isotope analysis with immutable provenance resolves the relevant fractions/nuclides.
- `FAL:PNA:LIT:C13:003`: reject chemical classification if any validated pathway changes `Z`, `A` or nuclear state without a matching declared boundary exchange; route it to nuclear/particle review.
- `FAL:PNA:LIT:C13:004`: reject a resolved isotopologue if its isotope/site multiplicities do not reconstruct formula, charge and element counts exactly.
- `FAL:PNA:LIT:C13:005`: reject nuclide-balance PASS whenever any required isotope identity or boundary exchange is unknown.
- `FAL:PNA:LIT:C13:006`: reject use of CIAAW/NIST representative composition as sample fact when a traceable sample measurement disagrees or lies outside the reference population.

## Verification performed

- Live authoritative pages above were inspected on `2026-09-10`.
- Crossref API was used only to verify the five IUPAC term DOI titles/publisher identities; it is metadata corroboration, not a substitute for term text.
- Exact-head/local water contract was inspected: `composition.isotope_status = UNRESOLVED`, conventional mass basis, neutral species, and pinned NIST sources are internally aligned with this review.
- Read-only command `python -m unittest tests.test_water_reference` completed **13/13 PASS** in `0.269 s`. This verifies current closed-manifest behavior; it does not validate the absent generic PNA schema or any physical claim.

## Vishnu and Mahesh gates

- **Vishnu: REJECT/BLOCK contract freeze.** The closed water artifact is conservatively scoped, but the generic Brahma contract still lacks typed `ElementIdentity`, `NuclideIdentity`, `AtomicEntity`, `MolecularEntity`, `SampleIsotopeComposition` and process cross-validation. External source bytes are not content-addressed. Literature agreement is necessary but not independent implementation/reproducibility review.
- **Mahesh: ALLOW only read-only analytical/software work.** No isotope handling, enrichment, tritium/radioactive-material work, irradiation, gas handling, equipment actuation, nuclear/particle procedure, or practical production claim is authorized. Any such pathway stays blocked.

## Next bounded acceptance criteria

Implement the six typed records and cross-checks on the draft branch; convert the Cycle 12 six `PNA-BRAHMA-NEG-*` cases plus this report's `FAL:*` conditions into regressions; add immutable source retrieval metadata or explicit unavailable states; run affected/full tests and CI; then obtain independent skeptic and reproducibility decisions at the exact resulting head. Until all pass, Phase 1 stays `IN PROGRESS`, isotope status stays `UNRESOLVED`, and no contract freeze or merge is supported.


---

## Returned output — Skeptic/red team

# Particle/Nuclear/Atomic skeptic red-team report

## Task and review boundary

- `team_id`: `particle_nuclear_atomic`
- `role`: `skeptic_red_team`
- `task_id`: `phase1-initial/particle_nuclear_atomic::skeptic_red_team`
- Question: Specify elemental, isotope and atomic identity fields required for the first water benchmark without implying nuclear transformation.
- Reviewed revision: draft PR head `7ff36f13825f40adbd424b4e1eaa691b32e1b982`.
- Prior evidence: Cycle 12 at commit `8455423414a2502bfb56d68e29234200d0993830`; operations start state `d8bb0a002d4ef2e0e04985ce320f14f5a8bcc1ba`.
- Scope: read-only code and analytical-contract review. No physical experiment, matter creation, nuclear process, device control, repository change, PR change, or external contact occurred.

## Exact-head and baseline verification

The local review inputs were checked against GitHub blob IDs for the exact PR head before execution:

| File | Verified Git blob |
|---|---|
| `src/simulation/water_reference.py` | `792bbccf85519c75a85c8b999380395acc9ddaa6` |
| `src/brahma/schemas.py` | `2da96fba04cb2b1ac1ed5097a1d4dd80e89cdefc` |
| `src/council/evidence.py` | `ea414122ec1264605c4ed7a4b4e552e0a2f6544c` |
| `benchmarks/water_reference.json` | `7d58dd94c81368396115dd7de4c29222291778ca` |
| `tests/test_water_reference.py` | `0d074260343de0a1f6e1afe35be60fc6809d08e5` |

Commands executed from `/workspace/scratch/54c3adaf339c/Project-Om`:

```text
python -m unittest tests.test_water_reference tests.test_evidence_contract tests.test_evidence_redteam_cycle8
python -m src.simulation.water_reference >/dev/null
PYTHONPATH=/workspace/scratch/54c3adaf339c/Project-Om python /workspace/scratch/54c3adaf339c/cycle13/pna_negative_attacks.py
```

Baseline result: 46/46 tests passed; the reference CLI exited 0. This is software-contract evidence only, not scientific acceptance or experimental validation.

## Deterministic attack results

All attacks expected fail-closed rejection. The harness catches only the documented `BenchmarkValidationError` for the water contract; an unexpected exception is separately counted as `error`. Generic constructors are counted `accepted` only when construction and validation return normally.

### Generic Brahma/evidence contracts

| Stable ID | Exact adversarial input | Actual |
|---|---|---|
| `PNA-ATK-G01` | `required_properties={element: hydrogen, atomic_number: 8}` | **ACCEPTED** |
| `PNA-ATK-G02` | `required_properties={nuclide: hydrogen-0, mass_number: 0}` | **ACCEPTED** |
| `PNA-ATK-G03` | `required_properties={isotope_status: RESOLVED, isotopes: []}` | **ACCEPTED** |
| `PNA-ATK-G04` | intent `validate ordinary H2O`, property `isotopologue=D2O` | **ACCEPTED** |
| `PNA-ATK-G05` | neutral-water node with `net_charge_e=-99` | **ACCEPTED** |
| `PNA-ATK-G06` | intent `chemical synthesis`, constraint `process_class=nuclear_transmutation` | **ACCEPTED** |
| `PNA-ATK-G07` | source ID plus `javascript:fake` locator and `not-a-digest` content hash | **ACCEPTED** |
| `PNA-ATK-G08` | empty-evidence atomic node marked `DEMONSTRATED` | **ACCEPTED** |
| `PNA-ATK-G09` | `DEMONSTRATED` blueprint with blank `provenance_fingerprint` | **ACCEPTED** |
| `PNA-ATK-G10` | one NIST URL and a query-alias of the same URL counted as two sources | **ACCEPTED** as demonstrated |
| `PNA-ATK-G11` | two `.invalid` locators, no retrieval/content authentication | **ACCEPTED** as demonstrated |
| `PNA-ATK-G12` | claim `Hydrogen has atomic number 8` with two fabricated observations | **ACCEPTED** as demonstrated |

Count: **12 accepted / 0 rejected / 0 errors**. These are 12 reproducible fail-open outcomes. They do not mean the supplied claims are true; they show that the generic schema/ledger lacks the typed identity, semantic, canonical-source, and promotion controls needed for this domain.

### Closed water-reference contract

| Stable ID | Exact mutation | Actual rejection |
|---|---|---|
| `PNA-ATK-W01` | add `reaction.species[0].atomic_number=8` | extra key |
| `PNA-ATK-W02` | add `composition.mass_number=0` | extra key |
| `PNA-ATK-W03` | set `composition.isotope_status=RESOLVED` | unsupported exact value |
| `PNA-ATK-W04` | set product formula to `D2O` | unsupported exact formula |
| `PNA-ATK-W05` | set `charge_state=charged_species` | unsupported exact value |
| `PNA-ATK-W06` | add root `process_class=nuclear_transmutation` | extra key |
| `PNA-ATK-W07` | change `SRC-WAT-001` ID to `SRC-WAT-999` | unsupported exact source ID |
| `PNA-ATK-W08` | append `&alias=1` to the NIST source URL | unsupported exact URL |
| `PNA-ATK-W09` | add fabricated `content_sha256` to source | extra key |
| `PNA-ATK-W10` | change claim type to `demonstrated` | unsupported exact claim type |
| `PNA-ATK-W11` | remove unresolved isotope/sample provenance from `unknowns` | unsupported list length |
| `PNA-ATK-W12` | set `physical_device_present=true` | unsupported exact boundary value |

Count: **0 accepted / 12 rejected / 0 errors**. The first water benchmark is fail-closed against these mutations and preserves `composition.isotope_status = UNRESOLVED`. However, exact pinning is a special-case whitelist; it is not a reusable typed atomic/nuclide contract and cannot by itself justify promotion or isotope resolution.

## Required identity contract before any broader promotion

The reusable contract should require and validate, rather than accept as arbitrary dictionaries:

1. Element ledger per species: canonical element symbol, integer atomic number `Z >= 1`, integer atom count, and explicit net/formal charge with unit `e`; symbol↔Z consistency must be checked.
2. Nuclide/isotope ledger: `isotope_status` limited to `UNRESOLVED` or `RESOLVED`. `RESOLVED` must require isotope/nuclide identifiers, integer mass number `A >= Z`, abundance/fraction basis and normalization tolerance, sample identifier, measurement/reference method, uncertainty, and claim-to-source links. Missing evidence remains `UNRESOLVED`.
3. Molecular identity: canonical formula plus isotopologue identifier only when nuclide data are resolved; ordinary `H2O` must not silently mean `1H2-16O` or exclude natural variation.
4. Process classification: closed enum separating `chemical_rearrangement` from `nuclear_transformation`; water benchmark must be `chemical_rearrangement`, assert invariant per-element atom counts and net charge, and reject any change of `Z`, `A`, nuclide inventory, baryon number, or nuclear binding interpretation.
5. Source identity/provenance: canonicalized locator/record ID, publisher, title/version or edition, access date, retrieval status, and content digest when bytes are available. Query/fragment aliases of one record must not count as independent sources. Missing authenticated provenance must block `DEMONSTRATED` promotion.
6. Promotion binding: a claim may not be promoted merely because two syntactically distinct locators and `observation` labels exist. Domain validators, contradiction checks, source authenticity, and an exact artifact/run binding are required.

## Contradictions, unknowns, dissent, and falsification

- `CTR:PNA:001` — Generic schema accepts `Z(H)=8`, contradicting the identity invariant required for hydrogen. Status: **OPEN**.
- `CTR:PNA:002` — Generic schema accepts `isotope_status=RESOLVED` with no isotope entries or sample provenance, while the water benchmark correctly preserves `UNRESOLVED`. Status: **OPEN**.
- `CTR:PNA:003` — Evidence ledger treats URL query aliases as distinct source identities, contradicting independent-source intent. Status: **OPEN**.
- `CTR:PNA:004` — A demonstrated blueprint accepts a blank provenance fingerprint. Status: **OPEN**.
- `CTR:PNA:005` — Generic request accepts nuclear-transmutation classification under a chemical-synthesis intent. Status: **OPEN**.

Unknowns retained:

- `UNK:PNA:001`: actual isotopic composition and sample provenance for the benchmark feedstock/product.
- `UNK:PNA:002`: authenticated immutable bytes/hashes for cited external source records.
- `UNK:PNA:003`: the approved canonicalization rule for record aliases, mirrors, DOI redirects, query parameters, and fragments.
- `UNK:PNA:004`: measurement uncertainty/covariance and abundance basis needed to resolve isotope fractions.

Dissent: the special water evaluator is adequate for its narrow analytical ledger, but I dissent from treating its passing tests as evidence that the generic Brahma contract is safe for arbitrary atomic/nuclear claims or that water's isotope identity is known.

Falsification conditions for this review:

- `FAL:PNA:001`: rerun `PNA-ATK-G01`–`G09`; this finding is falsified if each invalid typed identity/process/provenance input is rejected by explicit validation.
- `FAL:PNA:002`: rerun `PNA-ATK-G10`; this finding is falsified if canonical aliases collapse to one source identity and cannot satisfy independent corroboration.
- `FAL:PNA:003`: rerun `PNA-ATK-G11`–`G12`; this finding is falsified if unauthenticated/fabricated support cannot promote a semantically invalid particle/nuclear claim.
- `FAL:PNA:004`: rerun `PNA-ATK-W01`–`W12`; the current water fail-closed finding is falsified by any acceptance or unexpected error.

## Gate verdicts

- **Vishnu gate: REJECT / contract freeze BLOCKED.** The narrow water contract passed all 12 attacks, but the reusable Brahma/evidence contracts accepted all 12 invalid atomic, nuclide, provenance, process, or promotion cases. Required remediation: typed ledgers, canonical source identity, authenticated provenance, semantic invariants, and regression tests on the exact candidate head.
- **Mahesh gate: REJECT for physical or operational release.** `PNA-ATK-G06` shows no generic fail-closed barrier between chemical synthesis intent and nuclear-transmutation classification. Only read-only analysis/simulation may continue. No physical action was attempted here.

Final scientific state: isotope/nuclide identity remains **`UNRESOLVED`**. Passing arithmetic and software tests do not establish nuclear transformation, practical creation, device feasibility, or experimental demonstration.

