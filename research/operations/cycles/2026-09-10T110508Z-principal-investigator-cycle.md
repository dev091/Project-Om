# Project Om Council cycle — benchmark and thermodynamics PI triage

- Started UTC: 2026-09-10T11:05:08Z
- Finished UTC: 2026-09-10T11:16:11Z
- Source revision: [9a6265a503dcaf2e56298927355859e9e8aa6b9c](https://github.com/dev091/Project-Om/commit/9a6265a503dcaf2e56298927355859e9e8aa6b9c)
- Actual task-scoped role executions: 3
- Lifecycle result after recording: 6 completed, 0 failed; 98 initial role tasks remain queued
- Phase gate change: none; Phase 1 remains IN PROGRESS

## Council synthesis

The chemistry and thermodynamics reviews independently accept the current water artifact only as a classical, source-pinned analytical ledger. Contract freeze remains blocked until reactant phases, isotope scope, stable claim-to-source IDs and source-content pins become machine-readable and independent skeptic/reproducibility roles pass.

Thermodynamic accounting must separate ΔH, ΔU, ΔG, heat, reversible non-PV work and actual device/resource energy. The derived standard-state cross-checks are conditional model results; actual electricity, feedstock production, separation, compression, controls, losses and total device energy remain null. Unknown uncertainty coverage/covariance blocks formal combined uncertainty.

The materials team provisionally selects ambient B1 rock-salt NaCl as a second benign solid benchmark. It adds binary composition, charge balance, crystal symmetry, cell-volume, density and evidence-type controls. The candidate is not called universally inert and is not frozen before skeptic/reproducibility acceptance.

Vishnu: analytical arithmetic passed within documented boundaries; contract/benchmark acceptance remains open. Mahesh: computational schema/testing only; no fabrication, gas handling, nuclear work or physical actuation is authorized.

## Result 1 — Chemistry/Molecular Principal Investigator

# Chemistry/Molecular PI — Water benchmark contract

## Execution identity

- `task_id`: `phase1-initial/chemistry_molecular::principal_investigator`
- `team_id`: `chemistry_molecular`
- `role`: `principal_investigator`
- `logical_agent_id`: `chemistry_molecular::principal_investigator`
- Source revision inspected: `main@9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Scope: source retrieval plus analytical/repository checks only; no physical experiment, lab procedure, quantum solver, or matter creation.
- Repository writes: none.

## Decision

**ACCEPT as a classical, source-pinned analytical ledger; do not yet freeze the schema contract.**

The existing benchmark’s chemistry and arithmetic are sound within its declared boundary. Preserve the prior decision:

- Existing molecular `H2` and `O2` are feedstock.
- Isotopic composition remains `UNRESOLVED`.
- The endpoint is stipulated, not a yield/rate prediction.
- The benchmark does not show practical water production, energy-to-matter conversion, or a quantum capability.

Before contract freeze, reactant phases and isotope scope must become explicit machine-readable fields, and claims must bind to stable evidence IDs.

## Exact frozen scientific contract

| Field | Required value |
|---|---|
| Chemical scope | Formula-level, electrically neutral `H2`, `O2`, and `H2O`; no ions, radicals, plasma, atoms, isotopologues, or nuclear reactions |
| Isotope scope | `UNRESOLVED`; no claim about protium/deuterium/tritium or oxygen-isotope fractions |
| Reactants | `1 mol H2(g)` and `0.5 mol O2(g)`, already present inside the accounting boundary |
| Product | `1 mol H2O(l)` |
| Exact stoichiometry | `H2(g) + 1/2 O2(g) → H2O(l)` |
| Reaction extent | Exactly `ξ = 1 mol` for benchmark v1 |
| Reference state | `T = 298.15 K`, `p° = 1 bar`; product phase liquid; gas reactants use the ideal-gas standard-state convention |
| Element constraint | `Aν = 0`: hydrogen atoms `2 → 2`; oxygen atoms `1 → 1` |
| Side products | None in the analytical ledger |
| Conversion | Stipulated endpoint only; kinetics, ignition, catalyst, attainable yield and equilibrium composition are not modeled |
| Thermodynamic boundary | Constant pressure; only pressure-volume work; endpoints restored to reference temperature; heat positive into reacting system |
| Upstream boundary | H₂ production, O₂ separation, compression, transport, equipment, losses and safety systems are `NOT_ESTIMATED`, never zero |
| Enthalpy result | `ΔrH° = −285.830 kJ mol⁻¹` of reaction; at `ξ=1 mol`, `Q_system = −285.830 kJ`, `Q_surroundings = +285.830 kJ`, conditional on the boundary |
| Electricity claim | `minimum_electricity_kJ = null`; formation enthalpy is not total process energy or minimum electrical work |

## Source ledger — accessed 2026-09-10

| Source ID | Authoritative source | Directly supports | Grade |
|---|---|---|---|
| `SRC-WAT-001` | [NIST Water, condensed-phase thermochemistry](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2) | `H2O`; molecular weight `18.0153`; `ΔfH°liquid = −285.830 ± 0.040 kJ/mol`; CODATA review attribution | A — authoritative evaluated data |
| `SRC-WAT-002` | [NIST Hydrogen](https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740) | `H2`; molecular weight `2.01588` | A — authoritative species record |
| `SRC-WAT-003` | [NIST Oxygen](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447) | `O2`; molecular weight `31.9988` | A — authoritative species record |
| `SRC-WAT-004` | [NIST Water, gas-phase thermochemistry](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=1) | `ΔfH°gas = −241.826 ± 0.040 kJ/mol`; phase-mismatch comparator | A — authoritative evaluated data |
| `SRC-WAT-005` | [NIST WebBook guide](https://webbook.nist.gov/chemistry/guide/) | Data provenance/units; thermochemistry categories; bar-based SI display; phase-specific quantities | A2 — authoritative documentation |
| `SRC-WAT-006` | [NIST Chemistry WebBook SRD 69 DOI](https://doi.org/10.18434/T4D303) | Dataset identity | A2 — authoritative dataset identifier |

NIST attributes the liquid value to Cox, Wagman and Medvedev, *CODATA Key Values for Thermodynamics* (1984), and also lists Chase, *NIST-JANAF Thermochemical Tables*, Monograph 9 (1998), at `−285.83 kJ/mol`. Those original works were identified through NIST but not directly inspected in this execution. Therefore this is **evaluated reference evidence**, not a recovered chain to primary calorimetric observations. An attempted IUPAC Gold Book retrieval was blocked by its access challenge and was not used as evidence.

## Evaluated data vs modeled arithmetic

**Evaluated/tabulated data:** formulas, molecular-weight values, phase-specific standard formation enthalpies, and the reported `±0.040 kJ/mol` label.

**Modeled arithmetic executed here:**

- H₂ mass: `1 × 2.01588 = 2.01588 g`
- O₂ mass: `0.5 × 31.9988 = 15.9994 g`
- Total feed: `18.01528 g`
- H₂O endpoint: `1 × 18.0153 = 18.0153 g`
- Tabulation-rounding residual: `+0.00002 g`
- `ΔrH° = 1(−285.830) − 0 − 0 = −285.830 kJ/mol`
- Phase comparator: `−241.826 − (−285.830) = +44.004 kJ/mol`

The arithmetic is not a measurement or ab-initio prediction.

## Reproducible checks actually run

- `python -m unittest tests.test_water_reference` → **10/10 passed**
- `python -m src.simulation.water_reference` → `analytical_accounting_passed`
- Runtime: Python `3.12.14`, `decimal.Decimal`, precision `50`
- Manifest SHA-256: `72851c73a300ddb3e275862f6a208088c3650368739feff72e610e2b4725e70a`
- Verified outputs: atom balances true, rounded mass balance true, liquid-reference enthalpy arithmetic true.

## Implementable assertions

1. `CMP-WAT-001`: species must be exactly `H2`, `O2`, `H2O`; isotope scope must equal `UNRESOLVED`.
2. `PHS-WAT-001`: phases must be explicit for every species: `g`, `g`, `l`.
3. `STO-WAT-001`: signed exact coefficients must equal `{-1, -1/2, +1}` and satisfy `Aν=0`.
4. `INV-WAT-001`: positive water extent requires at least `ξ mol H2` and `ξ/2 mol O2`; excess feed remains in final inventory.
5. `MAS-WAT-001`: with pinned displayed molecular-weight values, `|mout−min| ≤ 0.0001 g`; label this a rounding tolerance, not experimental uncertainty.
6. `THM-WAT-001`: liquid result must be `−285.830 kJ` at `ξ=1 mol`, arithmetic tolerance `1e−6 kJ`; preserve source `±0.040 kJ/mol` separately.
7. `BND-WAT-001`: upstream energy/equipment and minimum electricity remain null/unknown.
8. `PRV-WAT-001`: URLs, access date, source IDs, selected values, units, phase and retrieved-content fingerprints must bind to the run manifest.
9. `CLS-WAT-001`: output classification must remain `source_lookup_and_analytical_ledger_only`.

### Negative cases

- Missing/implicit phase, temperature, pressure, isotope scope, feedstock boundary or sign convention → reject as incomplete.
- `H2 < 1 mol` or `O2 < 0.5 mol` for a one-mole target → reject.
- Zero feedstock plus arbitrary energy → reject in this chemical model.
- Gas-water value `−241.826` used for liquid product → reject phase/source mismatch.
- `+285.830`, `−285830 kJ/mol`, or per-kilogram/mole unit substitution → reject.
- Specified isotopologue without isotopologue-specific sources and masses → reject.
- Ambient air, atomic hydrogen/oxygen, ions or plasma substituted for the frozen molecular feed → unsupported contract, not silently coerced.
- Result labeled experiment, quantum prediction, practical device output or matter creation → reject/reclassify.

## Stable contradictions and open issues

- `CTR-WAT-001 — OPEN/MODERATE`: repository stores NIST “molecular weight” numerics as `molar_mass_g_per_mol`. Acceptable at declared chemical precision, but the basis must be named explicitly; it is not isotope-resolved exact mass.
- `CTR-WAT-002 — OPEN/CRITICAL-FOR-FREEZE`: manifest has only `product_phase`; reactant gas phases are prose assumptions. Machine-readable phase fields are required before contract freeze.
- `CTR-WAT-003 — OPEN/MODERATE`: isotope scope is absent from the manifest despite the Council’s `UNRESOLVED` decision.
- `CTR-WAT-004 — OPEN/MODERATE`: Cox/CODATA and Chase values agree at displayed precision, but same-database agreement is not independent experimental replication.
- `CTR-WAT-005 — OPEN/LOW`: NIST’s `±0.040` coverage/correlation semantics were not established; do not label it 1σ or 95%.
- `CTR-WAT-006 — RESOLVED`: liquid/gas formation enthalpies differ by `44.004 kJ/mol`; this is phase dependence, not a numerical contradiction.

## Uncertainty

- Source-reported: `±0.040 kJ/mol`, coverage unresolved.
- Numerical: Decimal arithmetic deterministic; tolerance `1e−6 kJ`.
- Mass bookkeeping: `0.0001 g` tolerance covers displayed-value rounding only.
- Epistemic/model: isotope composition, kinetics, conversion, purity, heat transfer, device efficiency, practical resource demand, upstream energy and minimum work remain unknown.
- No uncertainty reduction follows merely from more decimal digits.

## Falsification conditions

Reject or reopen the benchmark if:

- authoritative source transcription or phase attribution is wrong;
- exact stoichiometric atom balance fails;
- an independent exact-fraction recomputation disagrees beyond declared tolerances;
- a missing-feedstock or phase-swap negative case passes;
- source fingerprints change without explicit version review;
- any boundary assumption is violated while retaining the same conclusion;
- the output is presented as a measured yield, physical creation event or total process-energy result.

## Gates

- **Vishnu:** **CONDITIONAL PASS for the existing analytical run** — provenance, deterministic arithmetic, inventory conservation and targeted tests passed. **Contract freeze withheld** pending explicit reactant phases, isotope scope, stable claim/source IDs, source-content pins, and independent skeptic/reproducibility review.
- **Mahesh:** **PASS for computational-only scope** — no physical execution or actionable H₂/O₂ procedure. Any physical progression is out of this result’s authority and requires a new hazard/containment review and human approval.
- **Phase 1 promotion:** not justified by this task alone.

## Exact next integration action

On a separate reviewed code branch, introduce manifest schema `1.1` with:

1. `composition.isotope_scope = "UNRESOLVED"`;
2. per-species formula, charge, phase and exact stoichiometric coefficient;
3. stable `claim_ids` linked to `source_ids`;
4. NIST dataset DOI plus retrieved-content fingerprints;
5. the negative cases above as tests.

Keep all current numerical pins and existing-feedstock boundary unchanged, run the targeted suite plus repository gate, and submit a draft PR. Independent skeptic and reproducibility roles must review it before the contract is marked frozen.


## Result 2 — Materials/Condensed Matter Principal Investigator

# Project Om Council Role Result — Materials / Condensed Matter PI

- `task_id`: `phase1-initial/materials_condensed_matter::principal_investigator`
- `team_id`: `materials_condensed_matter`
- `role`: `principal_investigator`
- `logical_agent_id`: `materials_condensed_matter::principal_investigator`
- `runtime_id`: `/root/materials_pi_cycle2`
- `completed_utc`: `2026-09-10T11:10:33Z`
- `source_revision_main`: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- `execution_type`: independent, task-scoped, tool-backed research
- `write_scope`: no filesystem or GitHub writes performed

## Decision

Select ambient crystalline sodium chloride in the B1 rock-salt structure as the second computational benchmark:

`OM-BMK-NACL-B1-298K-v1`

This is a scientifically defensible, simple binary solid with:

- A measured/refined crystallographic record at 298.15 K.
- Exact stoichiometric and charge-neutrality invariants.
- A conventional cubic cell with only two asymmetric-site coordinates.
- Evaluated NIST thermochemistry for an independent energy-reference field.
- Straightforward mass, volume, density, coordination and provenance checks.

“Safe/inert” must be bounded: bulk NaCl is suitable as a benign computational reference, but it is not universally chemically inert—it dissolves in water and chloride can promote corrosion. No physical preparation or fabrication is part of this benchmark.

Quartz was rejected for this phase because its structure and polymorph metadata add unnecessary complexity. Diamond and silicon remain useful later benchmarks but do not exercise binary composition and ionic charge-balance validation as directly.

## Frozen source-backed material identity

| Field | Required value | Evidence type | Source |
|---|---:|---|---|
| `benchmark_id` | `OM-BMK-NACL-B1-298K-v1` | Project stable ID | This decision |
| `chemical_name` | Sodium chloride / halite | Archived experimental record | S-MAT-001 |
| `formula_reduced` | `NaCl` | Archived experimental record | S-MAT-001 |
| `cas_number` | `7647-14-5` | Evaluated identity record | S-MAT-002 |
| `material_state` | `solid_crystalline_bulk` | Explicit benchmark boundary | This decision |
| `prototype` | `B1_rocksalt` | Interpretation of archived structure | S-MAT-001 |
| `space_group_hm` | `F m -3 m` | Archived crystallographic field | S-MAT-001 |
| `space_group_hall` | `-F 4 2 3` | Archived crystallographic field | S-MAT-001 |
| `space_group_it_number` | `225` | Archived crystallographic field | S-MAT-001 |
| `cell_choice` | Conventional cubic | Derived from archive setting | S-MAT-001 |
| `a`, `b`, `c` | `5.6401 Å` each | Experimental/refined archive value | S-MAT-001 |
| `α`, `β`, `γ` | `90°` each | Archived crystallographic field | S-MAT-001 |
| `cell_volume_reported` | `179.416 Å³` | Archived crystallographic field | S-MAT-001 |
| `formula_units_Z` | `4` | Archived crystallographic field | S-MAT-001 |
| `temperature` | `298.15 K` | Archived diffraction condition | S-MAT-001 |
| `pressure_reported` | `0.0 kbar` | Archived diffraction condition | S-MAT-001 |
| `Na_fractional_site` | `(0,0,0)` | Archived coordinate | S-MAT-001 |
| `Cl_fractional_site` | `(0.5,0.5,0.5)` | Archived coordinate | S-MAT-001 |
| `site_occupancy` | `1.0` required | Ideal-stoichiometric benchmark assumption | A-MAT-003 |
| `density_archive` | `2.164 g cm⁻³` | Crystallographically derived archive field | S-MAT-001 |
| `molar_mass_reference` | `58.443 g mol⁻¹` | Evaluated/rounded database value | S-MAT-002 |
| `ΔfH°solid` | `−411.12 kJ mol⁻¹` | NIST-JANAF evaluated value | S-MAT-002 |
| `S°solid` | `72.11 J mol⁻¹ K⁻¹` | NIST-JANAF evaluated value | S-MAT-002 |
| `periodicity` | `3D` | Benchmark boundary | This decision |
| `defect_model` | Ideal, stoichiometric, fully occupied | Modeled boundary—not a sample claim | A-MAT-003 |
| `surface_model` | None | Benchmark boundary | This decision |
| `isotope_policy` | Natural-average/conventional mass only | Assumption | A-MAT-002 |

For the conventional `Fm-3m` setting, the supplied Na and Cl coordinates correspond to the standard `4a` and `4b` site orbits. Each ion has six nearest unlike-ion neighbors. These are symmetry-derived properties, not separately measured fields.

## Reproducible analytical checks

Using `a = 5.6401 Å`, `Z = 4`, `M = 58.443 g mol⁻¹`, and exact `N_A = 6.02214076×10²³ mol⁻¹`:

- Cell volume:  
  `a³ = 179.415687 Å³`, agreeing with reported `179.416 Å³`.
- Nearest Na–Cl separation:  
  `a/2 = 2.82005 Å`.
- Conventional-cell mass:  
  `4M/N_A = 3.8818754×10⁻²² g`.
- Derived ideal density:  
  `(4M/N_A)/(a³×10⁻²⁴) = 2.163621 g cm⁻³`, agreeing with archived `2.164 g cm⁻³`.
- Formation-enthalpy conversion:  
  `−411.12 kJ mol⁻¹ = −6.82681×10⁻¹⁹ J/formula unit = −4.26096 eV/formula unit`.

The last value is an evaluated standard enthalpy of formation from elements in their standard states. It is **not** lattice energy, required fabrication energy, total DFT energy, minimum device energy, or evidence of matter creation. Energy input and feedstock/process accounting remain unresolved.

## Machine-verifiable baseline acceptance criteria

1. Reduced formula must be exactly `NaCl`; conventional-cell expansion must yield four Na and four Cl sites.
2. Structure must resolve to IT space group `225`, `Fm-3m`, using the archived origin/setting.
3. Cell must be cubic: `a=b=c`; all angles must equal `90°`.
4. Recomputed volume must agree with `179.416 Å³` within `0.002 Å³` after documented rounding.
5. Derived nearest unlike-ion distance must equal `a/2` within numerical tolerance.
6. Derived density must agree with `2.164 g cm⁻³` within `0.001 g cm⁻³`.
7. Temperature must be present and equal to `298.15 K`; pressure must preserve the source literal `0.0 kbar` plus its ambient-pressure interpretation assumption.
8. All site occupancies must be exactly `1.0`; defects, vacancies, dopants, surfaces and hydration are out of scope.
9. Thermochemical fields must retain phase=`solid`, reference state, units and `NIST-JANAF evaluated` provenance.
10. The archived CIF must be pinned by SHA-256:  
    `42b80e8bbe6f2d63c0751e8b0366588e052e46ff86c1e8c0ac192eebad9e4923`.
11. Computational predictions must be stored separately from experimental/evaluated targets with method, code/version, pseudopotential or basis, functional, convergence settings and run hash. No model-quality pass threshold is frozen by this PI result; skeptic and reproducibility review must approve that protocol first.

## Fail-closed cases

Reject or mark `UNRESOLVED` when:

1. Formula, charge balance or expanded atom counts do not match `Na₄Cl₄`.
2. Phase or structure is missing, aqueous, molten, amorphous, hydrated, surface-only, or a non-B1 polymorph.
3. Temperature or pressure metadata is absent or silently substituted.
4. A nonambient/high-pressure structure is relabeled as the ambient B1 benchmark.
5. Cell setting/origin is changed without an explicit symmetry-equivalent transformation.
6. Partial occupancy, defects, dopants or nonstoichiometry appear.
7. Natural-average molar mass is mixed with isotope-resolved atom inventories.
8. NIST formation enthalpy is presented as lattice energy, computational total energy, fabrication energy or energy demand.
9. Experimental/evaluated/database-computed/modeled quantities are merged without evidence-type labels.
10. CIF URL, source revision or content hash cannot be reproduced.
11. Density or volume invariants breach tolerance without an explained source/rounding difference.
12. “Nonhazardous” or “inert” is generalized beyond this computational, bulk-solid boundary.

## Stable assumptions, unknowns and dissent

### Assumptions

- `A-MAT-001`: COD’s `0.0 kbar` represents the paper’s ambient-pressure condition; it is not interpreted as exact vacuum.
- `A-MAT-002`: Density calculations use the NIST conventional natural-average molar mass, not a specified isotope mixture.
- `A-MAT-003`: The benchmark is an ideal, infinite, defect-free, stoichiometric periodic bulk solid.
- `A-MAT-004`: The CIF’s origin choice and conventional-cell setting remain unchanged during ingestion.

### Unknowns

- `U-MAT-001`: Exact absolute pressure and pressure uncertainty behind the archive’s `0.0 kbar`.
- `U-MAT-002`: Explicit lattice-parameter uncertainty is absent from COD entry 9003308.
- `U-MAT-003`: The future computational method, energy reference, corrections and convergence thresholds.
- `U-MAT-004`: Feedstock/resource route and any real process-energy boundary.
- `U-MAT-005`: Isotope-resolved composition of any physical sample.

### Dissent and alternatives

- `D-MAT-001`: Other archived near-ambient NaCl lattice parameters differ slightly because temperature, sample and refinement conditions differ. The 298.15 K Walker record is selected for state alignment, not declared universally exact.
- `D-MAT-002`: NaCl is not chemically inert in all environments; “benign reference solid” is the defensible label.
- `D-MAT-003`: A Materials Project result may later provide a useful DFT cross-check, but no authenticated, immutable API payload was obtained in this execution, so no Materials Project number is accepted here.
- `D-MAT-004`: Alpha-quartz, diamond and silicon remain legitimate future benchmarks but are not substitutes for this exact binary B1 contract.

## Falsification conditions

This benchmark decision must be reopened if:

- The cited source record/hash cannot be reproduced.
- Independent structure parsing fails to recover `Fm-3m`, `Z=4`, sixfold unlike-ion coordination or the volume/density invariants.
- A more authoritative state-matched experimental record demonstrates that the chosen structure fields are erroneous.
- The source pressure is shown not to represent ambient conditions.
- An independent safety review determines that NaCl conflicts with the project’s intended meaning of “safe inert material.”
- The future benchmark implementation cannot maintain strict separation between measured, evaluated and modeled quantities.

## Gates

- **Vishnu preservation gate: `PASS_WITH_CONDITIONS`**  
  Stable benchmark/source/assumption IDs, literal state metadata, immutable CIF hash and evidence-type separation are defined. The pressure interpretation and model protocol remain unresolved.

- **Mahesh challenge gate: `PASS_WITH_CONDITIONS`**  
  The contract explicitly destroys invalid equivalences: ambient B1 ≠ every NaCl phase; standard formation enthalpy ≠ lattice/fabrication energy; computational feasibility ≠ physical fabrication; benign bulk reference ≠ universal chemical inertness.

This is a PI candidate baseline only. It has not received independent skeptic or reproducibility acceptance and must not be promoted as a frozen Council benchmark yet.

## Source ledger — accessed 2026-09-10

- `S-MAT-001` — Walker et al., *Halite-sylvite thermoelasticity*, American Mineralogist 89, 204–210 (2004), DOI: [10.2138/am-2004-0124](https://doi.org/10.2138/am-2004-0124); archived experimental CIF: [COD 9003308](https://www.crystallography.net/cod/9003308.cif). Evidence grade: **A**, experimental/refined crystallography with archived state metadata.
- `S-MAT-002` — [NIST Chemistry WebBook SRD 69: sodium chloride](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7647145&Mask=2). Evidence grade: **A−**, authoritative evaluated identity and NIST-JANAF thermochemistry; not raw measurement.
- `S-MAT-003` — [NIST atomic weights/isotopic compositions: sodium](https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ele=Na). Evidence grade: **A**, authoritative evaluated atomic data.
- `S-MAT-004` — [NIST atomic weights/isotopic compositions: chlorine](https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ele=Cl). Evidence grade: **A**, authoritative evaluated atomic data; chlorine standard atomic weight is interval-valued.
- `S-MAT-005` — [NIST 2022 CODATA complete constants listing](https://physics.nist.gov/cuu/Constants/Table/allascii.txt). Evidence grade: **A**, authoritative constants; `N_A` is exact.

## Exact next integration action

On a separate review branch, add `OM-BMK-NACL-B1-298K-v1` as a versioned benchmark manifest plus the pinned COD CIF fixture; implement validators for source hash, formula/site expansion, space group, `Z`, state variables, volume, nearest-neighbor distance, density and evidence-type separation. Add affected tests and repository gate results, then open a draft PR for independent skeptic and reproducibility roles. Do not merge or mark the benchmark frozen until both reviews are terminal and all unresolved pressure/model-protocol fields are dispositioned.


## Result 3 — Thermodynamics/Energy/Statistical Principal Investigator

# Thermodynamics PI result — Phase 1 water benchmark

## Execution identity

- `task_id`: `phase1-initial/thermo_energy_statistical::principal_investigator`
- `team_id`: `thermo_energy_statistical`
- `role`: `principal_investigator`
- Logical `agent_id`: `thermo_energy_statistical::principal_investigator`
- Runtime task: `/root/thermo_pi_cycle2`
- Source revision inspected: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Execution: independent, task-scoped source retrieval plus Python `decimal.Decimal` recomputation
- Writes: none
- Physical work: none

## Decision

The current one-mole water benchmark is valid as a **conditional standard-state thermochemical ledger**. Its `−285.830 kJ` is reaction enthalpy—not minimum electricity, total device energy, or evidence of a creation process. All practical resource and energy terms must remain nullable until their boundaries and models are supplied; `null → 0` is prohibited.

## Exact boundary

Canonical model is a **closed reacting control mass**, not a steady-flow device:

- Initially inside boundary: separate pure standard-state compartments containing `1 mol H₂(g)` and `0.5 mol O₂(g)`, each at `298.15 K`, `1 bar`.
- Finally: `1 mol H₂O(l)` at `298.15 K`, `1 bar`.
- No mass crosses the external boundary.
- Heat and work may cross; macroscopic kinetic and potential-energy changes are neglected.
- Sign convention: `Q > 0` into system; `W > 0` on system; therefore `ΔU = Q + W`.
- For the benchmark’s idealized path, only pressure-volume work is admitted: `W_pV,on = −p_extΔV`. Thus at constant pressure, `Q_system = ΔH`.
- This boundary excludes hydrogen production, oxygen separation, purification, compression/storage, transport, startup, ignition/control, cooling hardware, losses, safety systems and energy conversion equipment.
- A mixed initial gas at total pressure `1 bar` is **not equivalent** to both reactants in their pure `1 bar` standard states for Gibbs-energy accounting. If a mixed feed is modeled, activities/fugacities and reaction quotient are mandatory.
- A steady-flow control-volume interpretation is unsupported by the present manifest and must remain `null` until inlet/outlet stream enthalpies, mass flow, shaft/electrical work and heat-transfer conventions are explicit.

## Independent thermodynamic calculation

Reaction:

\[
\mathrm{H_2(g)+\tfrac12O_2(g)\rightarrow H_2O(l)}
\]

At `T = 298.15 K`, standard pressure `p° = 1 bar`:

| Quantity | Derived result | Scope |
|---|---:|---|
| `ΔrH°` | `−285.830 kJ mol⁻¹ reaction` | NIST liquid-water formation enthalpy; elemental standard-state formation enthalpies zero by convention |
| `ΔrS°` | `69.95 − 130.680 − 0.5×205.152 = −163.3060 J mol⁻¹ K⁻¹` | Derived from NIST evaluated standard entropies |
| `TΔrS°` | `−48.6896839 kJ mol⁻¹` | Decimal arithmetic |
| `ΔrG° = ΔrH°−TΔrS°` | `−237.1403161 kJ mol⁻¹` | Derived standard-state cross-check, not an independent measurement |
| Reactant `pV`, ideal gases | `1.5RT = 3.718435544 kJ mol⁻¹` | Uses CODATA 2022 `R` |
| Liquid-water `pV` | `0.001806863 kJ mol⁻¹` | Uses NIST/IAPWS specific volume `1.00296 cm³ g⁻¹` at `25 °C`, `0.10 MPa` |
| `Δ(pV)` | `−3.716628682 kJ mol⁻¹` | State calculation |
| `ΔrU° = ΔrH°−Δ(pV)` | `−282.113371318 kJ mol⁻¹` | Conditional on ideal-gas reactants and cited liquid volume |
| `Q_system` | `−285.830 kJ` | Only for one-mole extent and the stated constant-pressure, PV-work-only path |
| `W_pV,on` | `+3.716628682 kJ` | Compression/contraction work on system under stated path |
| `W_nonPV,on,rev` | `ΔG° = −237.1403161 kJ` | Reversible standard-state idealization; equivalent maximum useful work output magnitude `237.1403161 kJ` |
| Actual electricity/device energy | `null` | No device, efficiency, kinetics or conversion boundary supplied |

For the reverse standard-state reaction, `+237.1403161 kJ/mol` is the ideal reversible non-PV-work lower bound under these states—not an actual electrolyzer electricity requirement. Actual electrical input and total energy must remain unknown until device losses, overpotentials, auxiliary loads and upstream boundaries are modeled.

## What these values establish

- Source-traceable standard-state `H`, entropy-derived `G`, and conditional `U` differences.
- Exact elemental balance and one-mole reaction extent.
- Correct dimensions, phases, state conditions and energy signs.
- A reproducible analytical reference useful for schema/tests.

They do **not** establish:

- Reaction rate, ignition pathway, yield, controllability or safety.
- Actual recovered heat or electricity.
- Practical minimum/total device energy.
- Upstream production/separation energy or environmental burden.
- Extraction of sufficient feedstock from air.
- Quantum advantage, matter creation, nuclear conversion or physical execution.

## Conservative nullable resource schema

```yaml
thermodynamic_accounting:
  schema_version: "1.0"
  boundary:
    model: closed_control_mass
    included_processes: [standard_state_reaction_ledger]
    excluded_processes: [...]
    initial_state: {temperature_K: "298.15", pressure_bar: "1", compartments: [...]}
    final_state: {temperature_K: "298.15", pressure_bar: "1", phase: liquid}
    heat_sign: positive_into_system
    work_sign: positive_on_system
  quantities:
    delta_H: {value: "-285.830", unit: kJ, status: evaluated_derived, source_ids: [SRC-TH-001]}
    delta_S: {value: "-163.3060", unit: J/K, status: derived, source_ids: [SRC-TH-001, SRC-TH-002, SRC-TH-003]}
    delta_G: {value: "-237.1403161", unit: kJ, status: derived_cross_check}
    delta_U: {value: "-282.113371318", unit: kJ, status: derived_conditional}
    heat_into_system: {value: "-285.830", unit: kJ, status: conditional_path_result}
    pv_work_on_system: {value: "3.716628682", unit: kJ, status: derived_conditional}
    actual_electricity_input: {value: null, unit: kJ, status: unknown}
    actual_electricity_export: {value: null, unit: kJ, status: unknown}
    upstream_feedstock_energy: {value: null, unit: kJ, status: outside_boundary}
    separation_purification_energy: {value: null, unit: kJ, status: outside_boundary}
    compression_storage_energy: {value: null, unit: kJ, status: outside_boundary}
    thermal_conditioning_energy: {value: null, unit: kJ, status: outside_boundary}
    controls_safety_auxiliaries: {value: null, unit: kJ, status: outside_boundary}
    losses: {value: null, unit: kJ, status: unknown}
    total_device_energy: {value: null, unit: kJ, status: not_computable}
  uncertainty:
    reported_components: [...]
    covariance_matrix: null
    aggregation_status: blocked_unknown_correlation_and_coverage
  completeness:
    total_permitted: false
    reason: unknown_or_out_of_boundary_terms
```

Every quantity requires `value`, `unit`, `status`, `boundary_scope`, `source_ids/model_id`, sign convention and uncertainty metadata. A total may be emitted only when every included term is known or when a mathematically valid bound is explicitly derived. Unknown, outside-boundary and not-applicable are distinct statuses.

## Implementable assertions

- `TH-A-001`: Require explicit initial/final `T`, `p`, species, amount and phase.
- `TH-A-002`: Require exact atom balance and nonnegative final inventory.
- `TH-A-003`: Require units to reduce correctly; reject `kJ/mol` as `kJ` without reaction extent.
- `TH-A-004`: Require source phase/state to match requested phase/state.
- `TH-A-005`: With `ΔU=Q+W` and stated signs, verify `−282.113371318 ≈ −285.830 + 3.716628682 kJ`.
- `TH-A-006`: Verify `ΔG=ΔH−TΔS`; preserve standard-state/activity assumptions.
- `TH-A-007`: Preserve publisher uncertainty separately from arithmetic tolerance.
- `TH-A-008`: If covariance or uncertainty coverage is unknown, formal combined uncertainty is `null`.
- `TH-A-009`: Any unknown included resource term forces `total_device_energy=null`.
- `TH-A-010`: `ΔH` cannot populate `minimum_electricity`, `actual_electricity` or `total_device_energy`.
- `TH-A-011`: A steady-flow request must reject the closed-system ledger unless stream-boundary fields are supplied.
- `TH-A-012`: Modeled outputs must be labeled analytical, never measured or physically executed.

## Fail-closed negative cases

1. Missing temperature, pressure, product phase or sign convention → reject incomplete state.
2. Use `H₂O(g)` formation enthalpy for liquid product → reject phase mismatch.
3. Positive water extent with insufficient H₂/O₂ → reject conservation failure.
4. Negative, `NaN`, infinite or unitless quantity → reject.
5. Convert `actual_electricity_input: null` to zero → reject null-coercion.
6. Assign `|ΔH| = 285.830 kJ` as minimum electricity or device energy → reject category error.
7. Add `kJ/mol` to `kJ` without extent conversion → reject dimensional mismatch.
8. Reverse heat/work sign without changing declared convention → reject identity failure.
9. Sum a “total” while upstream/separation/loss terms are unknown → return `null`, not a partial total.
10. Apply `ΔG°` to nonstandard gas mixture without activities/fugacities or `Q` → reject.
11. Compute `ΔU` without gas equation/state and liquid-volume provenance → keep `ΔU=null`.
12. Combine reported uncertainties by RSS while source coverage/covariance is unknown → reject formal uncertainty claim.

## Uncertainty and correlation

NIST reports:

- `ΔfH°[H₂O(l)] = −285.830 ± 0.040 kJ/mol`
- `S°[H₂O(l)] = 69.95 ± 0.03 J/mol/K`
- `S°[H₂(g)] = 130.680 ± 0.003 J/mol/K`
- `S°[O₂(g)] = 205.152 ± 0.005 J/mol/K`

The inspected records do not establish coverage factors or covariance, and all reference the same CODATA review. Therefore formal propagated uncertainty for `ΔS`, `ΔG` and `ΔU` remains `null`. If the displayed `±` values are used only as symmetric sensitivity bounds, worst-case linear propagation gives `±0.0355 J/mol/K` for `ΔS` and `±0.050584325 kJ/mol` for `ΔG`, neglecting temperature uncertainty. This is a sensitivity envelope—not a 1σ or 95% interval. Decimal precision is reproducibility precision, not physical accuracy.

## Stable assumptions, dissent and falsification

- `ASM-TH-001`: Pure segregated standard-state H₂/O₂ feeds; ordinary chemical isotopic composition remains unresolved.
- `ASM-TH-002`: Ideal-gas reactants; pure liquid activity one.
- `ASM-TH-003`: Constant `298.15 K`, `1 bar`, PV work only for the heat identity.
- `UNK-TH-001`: Practical device/upstream energy and efficiencies.
- `DSN-TH-001`: A co-mixed `1 bar` feed is not Gibbs-equivalent to separate pure standard-state gases; activities must resolve this.
- `DSN-TH-002`: Entropy and enthalpy values share an evaluated-review lineage; derived `ΔG` is not independent experimental corroboration.
- `DSN-TH-003`: Exact isotope-specific thermodynamics are unsupported while isotope identity is unresolved.

Falsification occurs if authoritative source transcription changes, atom or unit balance fails, state/phase provenance mismatches, independent arithmetic does not reproduce the stated values within declared arithmetic tolerance, or a boundary assumption is violated. Any such result demotes the ledger to rejected/incomplete.

## Evidence ledger — accessed 2026-09-10

| ID | Source | Support | Grade |
|---|---|---|---|
| `SRC-TH-001` | https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2 | Liquid-water formation enthalpy and entropy | Demonstrated authoritative evaluated reference data; not newly measured by Om |
| `SRC-TH-002` | https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740&Mask=1 | H₂ standard entropy | Demonstrated authoritative evaluated reference data |
| `SRC-TH-003` | https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447&Mask=1 | O₂ standard entropy | Demonstrated authoritative evaluated reference data |
| `SRC-TH-004` | https://www.nist.gov/system/files/documents/srd/NISTIR5078-Tab3.pdf | Water specific volume/density at `25 °C`, `0.10 MPa` | Authoritative IAPWS-95 tabulation |
| `SRC-TH-005` | https://www.nist.gov/system/files/documents/srd/NISTIR5078-Symbols.pdf | Table units | Authoritative |
| `SRC-TH-006` | https://physics.nist.gov/cuu/Constants/Table/allascii.txt | CODATA 2022 molar gas constant | Authoritative; exact SI-derived constant |
| `SRC-TH-007` | https://iapws.org/technical-guidance/release/IAPWS-95 | Water-property formulation scope | Authoritative formulation |

Evidence grade for the arithmetic ledger: **engineering-feasible computational accounting**, high conditional confidence. Evidence grade for a practical device or creation capability: **unresolved/speculative; unsupported by this task**.

## Gates

- **Vishnu:** PASS for source-linked conditional thermodynamic arithmetic, conservation, dimensions and null-safe accounting design. OPEN/BLOCKED for canonical schema integration, mixed-feed activity treatment, skeptic review and reproducibility acceptance.
- **Mahesh:** PASS only for computational analysis. Physical gas handling, ignition, electrochemical equipment or experiments remain outside authorization and blocked.

## Exact next integration action

Create a separate review branch and add an additive `thermodynamic_accounting` object to the stored water manifest plus a typed conservative estimator that propagates `null` and refuses totals with incomplete boundaries. Add tests implementing `TH-A-001`–`TH-A-012`, including all 12 negative cases, and pin source IDs/values. Run affected tests and the repository gate, then submit the diff for independent skeptic and reproducibility review; do not merge or freeze the contract before both reviews pass.

