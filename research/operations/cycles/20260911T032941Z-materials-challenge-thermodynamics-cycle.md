# Project Om Cycle 19 — Materials evidence challenge and thermodynamics theory

- Cycle ID: `20260911T032941Z-materials-challenge-thermodynamics-cycle`
- Lifecycle start: 2026-09-11T03:18:17.273Z
- Lifecycle finish: 2026-09-11T03:29:41Z
- Start commit: [9be419d4f526d038e4015191e508c47bc2661342](https://github.com/dev091/Project-Om/commit/9be419d4f526d038e4015191e508c47bc2661342)
- Start-state blob: `4d8e1cc2f2fa2f1a4e14a63751a177420ca0ee23`
- Exact code revision: [7ff36f13825f40adbd424b4e1eaa691b32e1b982](https://github.com/dev091/Project-Om/commit/7ff36f13825f40adbd424b4e1eaa691b32e1b982)
- Main baseline: [9a6265a503dcaf2e56298927355859e9e8aa6b9c](https://github.com/dev091/Project-Om/commit/9a6265a503dcaf2e56298927355859e9e8aa6b9c)
- Draft PR: [#1](https://github.com/dev091/Project-Om/pull/1), open/draft/unmerged at exact head
- CI: [Research-99 Core CI run 34507636029](https://github.com/dev091/Project-Om/actions/runs/34507636029), completed success
- Boundary: source-backed local analysis/tests only; no physical materials work, devices, paid APIs, people contact, or main-branch mutation.

## Selection and dependencies

The particle/nuclear synthesizer remained blocked by a failed reproducibility dependency. Materials literature and skeptic were the next two oldest ready roles. Materials reproducibility and synthesis stayed queued until those returned. The third slot went to the next oldest independent task, Thermodynamics theorist. Three real task-scoped runtimes executed.

## Returned role results

| Task | Runtime | Report SHA-256 | Result |
|---|---|---|---|
| `phase1-initial/materials_condensed_matter::literature_reviewer` | `/root/materials_literature_c19` | `4c240b20c3b6251b8e390f71c7511a1b7c1b562b27e38fcc9df6d93813c017b5` | condition-tagged NaCl target corrected to COD 9003308 |
| `phase1-initial/materials_condensed_matter::skeptic_red_team` | `/root/materials_skeptic_c19` | `ef3cf8bb53546879bcf42a5c9bdba853036cacc4b2601dab73b4113c939816aa` | strict artifacts reproduced; generic and compute validators remain fail-open |
| `phase1-initial/thermo_energy_statistical::theorist` | `/root/thermo_theory_c19` | `c69f83019cc597c47e1c8cb45f269e78c39dc8e4e955f867287568eb4838d3c5` | typed conservative water thermodynamic/resource ledger defined |

## Executed artifact hashes

- Materials skeptic harness: `764fb080fab735f62be62e91ef33c6e8a89fe941b9439514d551f2fe28c280a2`
- Skeptic results: `3b6076f0ad7fd4104a82673a3c20feeeb3921e5cd6fab99e2beae11fad56aa4e`
- Replayed compute result: `b0d896c2cfd91406f2cddde5fdf3a539b0f97fc1a3467a254bd8c99594b31053`
- Replayed experimental result: `0e3c4c4cfdfe9dc3ba19b357fcf8b3a8e3bc61b860ea7e6fa8dcc823990cc965`

## Council synthesis

- The empirical-condition NaCl target must not use COD 1000041's `a=5.62 Å` as “ambient”: that record lacks temperature, pressure and lattice uncertainty. It remains useful only as an independent symmetry/site control.
- The condition-tagged digital target is COD 9003308: NaCl B1, `Fm-3m` #225, `Z=4`, `a=5.6401 Å`, nominal 298.15 K and 0 kPa. Its raw CIF hash was captured, but lattice uncertainty, purity, defects, isotopes, hydration and independent condition-matched replication remain unresolved.
- COD 9003308/Walker/AMCSD/AFLOW share evidence lineage and cannot be counted as independent replications. Origin-setting/site swaps and raw-versus-normalized hash semantics require explicit normalization.
- Cycle 18 closed artifacts were authenticated/reproduced: 15/15 computational rejections, 27/27 experimental rejections and 25/25 deterministic outputs. New challenge found the compute validator accepted 9/9 ignored-metadata injections; generic Brahma accepted 23/23 attacks and promoted one source-free injected pathway to `DEMONSTRATED`. These are critical fail-open blockers.
- Thermodynamics keeps direct evaluated `ΔrH°=-285.830±0.040 kJ mol-1` and `ΔrG°=-237.141 kJ mol-1` separate. Derived `ΔrS°=-163.3060 J mol-1 K-1` and conditional ideal-gas `ΔrU°=-282.1115644556 kJ mol-1` are modeled cross-checks, not independent evaluated measurements.
- Negative `ΔG` is a maximum reversible non-PV work boundary under the declared thermodynamic conditions, not minimum electricity consumed and not proof of controllable production. Actual electricity, feedstock production, separation, compression, transport, control/losses, rest-energy and total upstream fields remain `null`.

## Gates

- **Vishnu: REJECT/BLOCK freeze.** Materials generic/promotion paths remain fail-open, ambient NaCl evidence is incomplete, and thermodynamic typed-ledger enforcement plus immutable sources and independent review are pending.
- **Mahesh: ALLOW_SIMULATION/DIGITAL ANALYSIS only.** No physical synthesis, sample handling, diffraction, gas handling, ignition, equipment/device control or creation inference is authorized.
- **Phase 1:** remains `IN PROGRESS`.

## Next work

Materials reproducibility review is now dependency-ready, followed by constrained synthesis. The next independent Thermodynamics roles can test the conservative ledger. Highest-value code work remains typed Brahma material/thermodynamic/provenance validators and regression tests on a separate draft branch, followed by exact-head independent review.

---

## Full role output — Materials literature reviewer

# Materials / Condensed Matter literature review — NaCl B1 benchmark

## Execution identity and bounded question

- `task_id`: `phase1-initial/materials_condensed_matter::literature_reviewer`
- `team_id`: `materials_condensed_matter`
- `role`: `literature_reviewer`
- Source revisions supplied: `main@9a6265a503dcaf2e56298927355859e9e8aa6b9c`; draft PR `#1@7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- Research question: define a second safe, inert-material **computational** benchmark and the structure/phase metadata required to keep it scientifically bounded and reproducible.
- Access date for external sources: `2026-09-11` UTC.
- Execution boundary: read-only literature/database review plus analytical arithmetic. No physical sample, synthesis, experiment, device, paid API, or external write.

## Compact decision

**Retain stoichiometric crystalline NaCl in the B1/rock-salt prototype as the second digital benchmark, but freeze only a source-specific reference cell.** The defensible condition-tagged reference is COD `9003308`: conventional cubic `Fm-3m` (No. 225), `Z=4`, `a=b=c=5.6401 Å`, `α=β=γ=90°`, nominal `T=298.15 K`, nominal `P=0 kPa`, and archive diffraction density `2.164 g cm^-3`. The record reports no lattice-parameter uncertainty, and its atom table does not contain occupancy, purity, defect, isotope, or hydration fields. Therefore these properties must remain `UNRESOLVED` or be declared as **ideal-model assumptions**, not sample observations.

The `a=5.62 Å` cell from COD `1000041` is a valid structure-factor record, but it contains no temperature, pressure, or lattice uncertainty. It **must not be called an ambient 298.15 K reference**. It may be retained only as an independent symmetry/site corroborator with `condition_status=UNRESOLVED`.

“Safe/inert” is only an operational label for a local, non-actuating computational fixture. It is not a universal chemical-safety or inertness claim.

## Evidence/source ledger

| Source ID | Exact source and retrieval pin | Direct support | Independence and grade |
|---|---|---|---|
| `SRC-MAT-LIT-001` | [COD 9003308 information card](https://www.crystallography.net/cod/9003308.html); [CIF](https://www.crystallography.net/cod/9003308.cif); current CIF revision `291351`, dated `2024-04-25`; retrieved CIF SHA-256 `42b80e8bbe6f2d63c0751e8b0366588e052e46ff86c1e8c0ac192eebad9e4923` | Walker et al. (2004) halite record: NaCl, `Fm-3m`, No. 225, `Z=4`, `a=5.6401 Å`, `V=179.416 Å^3`, `T=298.15 K`, `P=0 kPa` (`0.0 kbar` in title), Na `(0,0,0)`, Cl `(1/2,1/2,1/2)`, diffraction density `2.164 g cm^-3` | **A-/B+**: authoritative open archive of a primary paper's data; not an independent replication of Walker. Raw CIF directly inspected. |
| `SRC-MAT-LIT-002` | Walker et al., “Halite-sylvite thermoelasticity,” *American Mineralogist* 89, 204–210 (2004), [archived PDF](https://rruff.info/doclib/am/vol89/AM89_204.pdf); retrieved PDF SHA-256 `729ab187838f677594a51a6583e9c95a97e8422e9f228cb851cc4963505c6939` | Underlying primary publication identity for `SRC-MAT-LIT-001` | **A-/primary**, but the available PDF is image-based and its methods/uncertainty text was not machine-extracted in this run. It is the same evidence lineage as COD 9003308, not a second measurement. |
| `SRC-MAT-LIT-003` | [COD 1000041 information card](https://www.crystallography.net/cod/1000041.html); [CIF](https://www.crystallography.net/cod/1000041.cif); current revision `130149`, dated `2015-01-27`; DOI `10.1107/S0365110X65002244`; retrieved CIF SHA-256 `02d4f4fa315f7b97147256118acc7f9f20190d7246c3ea7209cfb8bd5d6e1fed` | Abrahams & Bernstein (1965): independent NaCl structure-factor study; `Fm-3m`, No. 225, `Z=4`, `a=5.62 Å`, Na `4a (0,0,0)` occupancy `1`, Cl `4b (1/2,1/2,1/2)` occupancy `1`, all-reflection `R=0.022` | **A-/primary archival record** for symmetry/site assignment; **not condition-complete** because CIF has no T/P/uncertainty. Original IUCr article was identified but Cloudflare-blocked, so the archived CIF is the inspected evidence. |
| `SRC-MAT-LIT-004` | [AFLOW prototype AB_cF8_225_a_b-001](https://aflow.org/p/AB_cF8_225_a_b-001/); page retrieval SHA-256 `2c3061ad2bd473caac571220d95c9d214d648bf9448997f93da042884f2779c6`; prototype version label `AB_cF8_225_a_b-001` | Rock-salt/B1, Pearson `cF8`, `Fm-3m` No. 225, `4a/4b` basis | **B+ authoritative derived prototype**, not independent experimental evidence. AFLOW explicitly traces the prototype to AMCSD/Walker lineage; it also chooses Cl at `4a` and Na at `4b`, the origin-shift equivalent of COD's assignment. |
| `SRC-MAT-LIT-005` | [NIST Chemistry WebBook SRD 69: sodium chloride](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7647145&Mask=2); HTML retrieval SHA-256 `060fd71f816b45e24454bbbb75c0bdf31087fbd2c00eaf3de88f5755fc5024d7`; page states Chase (1998), data last reviewed September 1964 | CAS `7647-14-5`, molecular weight `58.443`; solid `ΔfH°=-411.12 kJ mol^-1`, `S°=72.11 J mol^-1 K^-1` | **A evaluated database**. Independent property/data compilation, but not a crystallographic replication and not evidence for lattice constant or sample purity. |
| `SRC-MAT-LIT-006` | Xu et al., [arXiv:2209.10899v1](https://arxiv.org/abs/2209.10899), [PDF](https://arxiv.org/pdf/2209.10899), submitted `2022-09-22`, DataCite DOI `10.48550/arXiv.2209.10899`; PDF SHA-256 `7ce8e88931ad58daba33be61845df4db2a9bcb4668d680e063862aac5059ba25` | Primary experimental/DFT high-pressure challenge to 41 GPa; B1 used below about 30 GPa, B2 above, coexistence region omitted; DFT functionals fail to reproduce both phases' shear behavior simultaneously | **B+/primary preprint** for phase-boundary caveat; not a low-pressure lattice-parameter replication. Peer-reviewed publication status was not established here. |

### Independence finding

COD `9003308`, the Walker PDF, AMCSD/RRUFF, and AFLOW's displayed NaCl prototype share the Walker/AMCSD lineage; counting them as independent measurements would be false. COD `1000041` is an independent 1965 diffraction lineage and corroborates the B1 symmetry/site topology, but not the 298.15 K lattice number. NIST SRD 69 is independent evaluated thermochemistry/identity evidence, not structural replication. Xu et al. is an independent high-pressure challenge, not an ambient-cell measurement.

## Stable claim ledger

| Claim ID | Claim and classification | Evidence | Grade / confidence |
|---|---|---|---|
| `CLM-MAT-LIT-001` | NaCl's B1/rock-salt reference prototype is face-centred cubic `Fm-3m`, IT No. 225, conventional-cell `Z=4`. **Demonstrated crystallographic identity.** | `SRC-MAT-LIT-001`, independent corroboration `SRC-MAT-LIT-003`; normalization `SRC-MAT-LIT-004` | **A-, high** |
| `CLM-MAT-LIT-002` | In the COD 9003308 origin choice, Na is `(0,0,0)` and Cl is `(1/2,1/2,1/2)`; expansion yields Na4Cl4. **Archived structure plus symmetry derivation.** | `SRC-MAT-LIT-001`, `SRC-MAT-LIT-003` | **A-, high** |
| `CLM-MAT-LIT-003` | COD 9003308 reports `a=5.6401 Å`, `V=179.416 Å^3`, `T=298.15 K`, `P=0 kPa`. **Archived experimental record**, but uncertainty is absent. | `SRC-MAT-LIT-001` | **A-/B+, high transcription confidence; medium metrological confidence** |
| `CLM-MAT-LIT-004` | `a=5.62 Å` belongs to COD 1000041 with unresolved T/P; it is not an ambient 298.15 K pin. **Evidence-boundary conclusion.** | `SRC-MAT-LIT-003` | **A-, high** |
| `CLM-MAT-LIT-005` | Using `Z=4`, `M=58.443 g mol^-1`, exact `N_A=6.02214076e23 mol^-1`, and `a=5.6401 Å` gives ideal-cell `V=179.415687049201 Å^3`, `rho=2.163620947509 g cm^-3`, and nearest unlike-ion distance `a/2=2.82005 Å`. **Modeled arithmetic, not measurement.** | Inputs `SRC-MAT-LIT-001`, `SRC-MAT-LIT-005`; equations below | **A arithmetic / conditional on inputs** |
| `CLM-MAT-LIT-006` | NaCl B1 is not phase-invariant under compression; modern experimental work places B1/B2 coexistence around 28–30 GPa and uses B2 above about 30 GPa. **Demonstrated high-pressure caveat.** | `SRC-MAT-LIT-006` | **B+, medium-high** |
| `CLM-MAT-LIT-007` | No retrieved source establishes the purity, defect concentration, isotope composition, hydration/surface-water state, or physical safety of the benchmark sample. **Documented unknown.** | Negative field audit of `SRC-MAT-LIT-001`–`006` | **High** |

## Required computational manifest

The benchmark should be identified as `OM-BMK-NACL-B1-COD9003308-298K-v1`, not by a generic “ambient NaCl” label. Minimum fail-closed fields:

```yaml
benchmark_id: OM-BMK-NACL-B1-COD9003308-298K-v1
classification: analytical_reference_cell_only
identity:
  formula_reduced: NaCl
  cas_rn: 7647-14-5
structure:
  prototype: B1_rocksalt
  crystal_system: cubic
  pearson: cF8
  space_group_hm: Fm-3m
  space_group_hall: -F 4 2 3
  space_group_number: 225
  origin_setting: COD_9003308
  conventional_formula_units_Z: 4
cell:
  a_angstrom: 5.6401
  b_angstrom: 5.6401
  c_angstrom: 5.6401
  alpha_degree: 90
  beta_degree: 90
  gamma_degree: 90
  lattice_uncertainty_angstrom: null
  uncertainty_status: UNRESOLVED_IN_SOURCE
conditions:
  temperature_K: 298.15
  pressure_source_literal: 0.0_kbar
  pressure_Pa_archive_normalized: 0
  exact_ambient_certified: false
sites:
  - {element: Na, wyckoff: 4a, fractional: [0, 0, 0], occupancy: 1, occupancy_basis: IDEAL_MODEL_ASSUMPTION}
  - {element: Cl, wyckoff: 4b, fractional: [0.5, 0.5, 0.5], occupancy: 1, occupancy_basis: IDEAL_MODEL_ASSUMPTION}
sample:
  physical_sample_present: false
  purity: null
  defect_content: null
  isotope_composition: UNRESOLVED
  hydration_or_surface_water: UNRESOLVED
provenance:
  source_id: SRC-MAT-LIT-001
  record_id: COD:9003308
  accessed_date: 2026-09-11
  retrieved_cif_sha256: 42b80e8bbe6f2d63c0751e8b0366588e052e46ff86c1e8c0ac192eebad9e4923
```

AFLOW's Cl-at-4a/Na-at-4b representation may be accepted only after an explicit origin-shift equivalence check. It must not be silently compared site-by-site against the COD origin.

## Equations and model/measurement separation

For a conventional cubic cell:

- `V_cell = a^3`.
- `m_cell = Z M / N_A`.
- `rho_ideal = Z M / (N_A a^3 × 10^-24)` in `g cm^-3` when `a` is in Å.
- In the chosen origin, nearest unlike-ion separation is `a/2`.

`V=179.415687049201 Å^3` and `rho=2.163620947509 g cm^-3` are deterministic calculations. The archived `2.164 g cm^-3` is itself labelled diffraction density and is not an independent bulk-density measurement; agreement mainly checks transcription and arithmetic. The NIST `58.443` field is a conventional molecular-weight value, not an isotope-resolved exact mass. `ΔfH°` is standard formation enthalpy, not lattice energy, DFT total energy, fabrication energy, device energy, or evidence of creation.

## Assumptions, contradictions, unknowns, and dissent

### Assumptions

- `ASM-MAT-LIT-001`: full occupancy is imposed for the **ideal computational cell** because COD 9003308 omits occupancy; it is not a measured defect-free claim.
- `ASM-MAT-LIT-002`: `M=58.443 g mol^-1` is used as a conventional composition-average value; isotope composition remains unresolved.
- `ASM-MAT-LIT-003`: the archive's `298.15 K` and `0.0 kbar` describe nominal reported conditions; `0 kPa` is not interpreted as measured perfect vacuum or zero uncertainty.
- `ASM-MAT-LIT-004`: bulk periodic, charge-neutral, stoichiometric NaCl; no surface, grain boundary, vacancy, dopant, adsorbate, solution, or hydration model.

### Contradictions

- `CTR-MAT-LIT-001 — OPEN/CRITICAL`: Cycle 18's fixture used `a=5.62 Å` from COD 1000041 while its empirical ambient status was correctly rejected. This cell cannot be promoted to the ambient benchmark because T/P/uncertainty are absent.
- `CTR-MAT-LIT-002 — OPEN/HIGH`: COD 9003308 supplies ambient-condition metadata and `a=5.6401 Å`, but no lattice uncertainty. A metrological tolerance or scientific pass band cannot be frozen from displayed digits alone.
- `CTR-MAT-LIT-003 — RESOLVABLE/HIGH`: COD assigns Na `4a`, Cl `4b`; AFLOW assigns Cl `4a`, Na `4b`. These are origin-shift-equivalent descriptions, not different phases, but a canonicalizer must prove equivalence.
- `CTR-MAT-LIT-004 — OPEN/HIGH`: occupancy `1` is explicit in COD 1000041 but omitted from condition-tagged COD 9003308. Do not transfer it as a measured 298.15 K sample fact.
- `CTR-MAT-LIT-005 — OPEN/MODERATE`: archived diffraction density and recomputed density are not independent evidence because both depend on the same cell and formula assumptions.
- `CTR-MAT-LIT-006 — OPEN/HIGH`: “safe/inert material” is unsupported as a universal property. Only the digital, non-actuating benchmark is approved.
- `CTR-MAT-LIT-007 — OPEN/CRITICAL-PROVENANCE`: Cycle 18 stored `source_snapshot_sha256=7ef55d...` beside COD 1000041 while current raw CIF SHA-256 is `02d4f4...`; the former may be a curated snapshot hash, but hash object/type and canonicalization are not declared. Raw-byte and normalized-record hashes must be distinct typed fields.

### Unknowns

- `UNK-MAT-LIT-001`: uncertainty and coverage for `a=5.6401 Å`, T and P.
- `UNK-MAT-LIT-002`: COD 9003308 sample purity, defect/vacancy concentration, grain/surface state, hydration/adsorbed water, and isotope composition.
- `UNK-MAT-LIT-003`: covariance among lattice, molar-mass and density inputs; density uncertainty therefore cannot be propagated.
- `UNK-MAT-LIT-004`: an independent condition-matched diffraction replication of `a=5.6401 Å` was not established in this run.

### Dissent

- `DIS-MAT-LIT-001`: reject the earlier broad label “ambient crystalline NaCl” unless it resolves to COD 9003308 and preserves the source literal/uncertainty caveat.
- `DIS-MAT-LIT-002`: reject `a=5.62 Å` as the benchmark's empirical ambient lattice; retain it only as a condition-unresolved symmetry control.
- `DIS-MAT-LIT-003`: reject any inference that exact digital replay, formula balance, or density arithmetic validates a physical sample or synthesis process.

## Falsification and reproducibility conditions

Reopen or reject the benchmark if any of the following occurs:

1. The pinned COD 9003308 raw CIF no longer hashes to `42b80e...` without an explicit reviewed source-version update.
2. A symmetry parser does not produce `Fm-3m` No. 225, `Z=4`, and Na4Cl4 from the pinned origin/coordinates.
3. Origin-shift normalization cannot map COD and AFLOW site assignments without changing species topology.
4. Recomputed `a^3` or `rho` disagrees with the listed deterministic values beyond declared numerical rounding.
5. A manifest labels `5.62 Å` as 298.15 K/ambient, fabricates a lattice uncertainty, or treats `0 kPa` as exact metrological pressure.
6. Any purity, defect-free, natural-isotope, anhydrous, or safety claim is accepted without its own source and uncertainty.
7. Pressure leaves the declared low-pressure B1 domain or a high-pressure B2 cell is silently interpreted as B1.
8. A calculation, database lookup, or digital replay is presented as measured synthesis, physical fabrication, or matter creation.

Independent review should rerun from the raw CIF hash, preserve software/parser versions, expand the conventional cell, check site equivalence under origin shifts, and reproduce all Decimal calculations. A future numerical lattice pass band requires either the original Walker uncertainty model or an independently sourced condition-matched measurement; it must not be inferred from four decimal places.

## Gates

- **Vishnu:** **CONDITIONAL PASS for benchmark definition; freeze BLOCKED.** Structure identity, phase label, source pin, and arithmetic are strong. Freeze is blocked by missing lattice/condition uncertainty, unresolved sample metadata, source-lineage non-independence, and untyped raw-versus-normalized hashes.
- **Mahesh:** **PASS only for local digital analysis/simulation.** No physical NaCl preparation, high-pressure operation, measurement, or device control is authorized or implied.
- **Evidence grade:** `CLM-MAT-LIT-001/002` demonstrated; `CLM-MAT-LIT-003` demonstrated archival record with incomplete uncertainty; `CLM-MAT-LIT-005` modeled arithmetic; broader inertness or practical creation claims unsupported.
- **Phase promotion:** not justified by this role alone. Independent skeptic and reproducibility review remain required.

## Highest-value next action

Replace the condition-unresolved `a=5.62 Å` fixture with a dual-record manifest: COD 9003308 as the condition-tagged computational target and COD 1000041 as an independent symmetry/site control. Add typed `raw_cif_sha256` and `normalized_manifest_sha256`, explicit origin-setting normalization, nullable uncertainty/sample fields, and negative tests that reject condition fabrication, occupancy transfer, universal-inertness claims, and B1/B2 phase substitution.


---

## Full role output — Materials skeptic

# Materials/Condensed Matter skeptic/red-team result — NaCl B1 benchmark

## Execution identity and decision

- `task_id`: `phase1-initial/materials_condensed_matter::skeptic_red_team`
- `team_id`: `materials_condensed_matter`
- `role`: `skeptic_red_team`
- `question`: Define a second safe inert-material computational benchmark and its required structure and phase metadata.
- `source_main`: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- `source_pr_head`: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- `execution_type`: independent bounded local adversarial analysis; read-only with respect to repository and prior-cycle artifacts
- `source_access_date`: 2026-09-11 UTC
- `physical_actions`: 0

**Decision: CONDITIONAL PASS for the Cycle 18 closed experimental digital fixture; REJECT benchmark/contract freeze.** The independent replay authenticated all seven supplied Cycle 18 artifacts, reproduced the computational fixture's original **15/15** rejections, and reproduced the experimental fixture's **27/27** rejections plus **25/25** deterministic outputs. However, an expanded attack found that the computational validator accepted **9/9** extra top-level/source/condition/sample/energy/safety mutations. The experimental validator rejected **6/6** corresponding extra attacks. Generic Brahma accepted **23/23** malformed or unsupported requests; 22 remained blueprint-level `SPECULATIVE`, but an injected source-free pathway was promoted directly to `DEMONSTRATED`. Vishnu therefore fails closed and Mahesh remains simulation-only.

This result does not invalidate the narrow arithmetic (`a=5.62 Å`, `V=a³`, distances, spacings, ideal density). It shows that the arithmetic fixture must not be mistaken for an integrated evidence/phase/safety contract.

## Authentication and exact-head provenance

GitHub independently reported PR #1 as open, draft, unmerged, base `main` at `9a6265a...`, head `7ff36f1...`. Exact-head GitHub blob IDs were fetched and matched the local read-only workspace via `git hash-object`:

| Exact-head file | GitHub/local Git blob |
|---|---|
| `src/brahma/core.py` | `23bef99535e01d13688891a01fd5e08d1f65a09b` |
| `src/brahma/schemas.py` | `2da96fba04cb2b1ac1ed5097a1d4dd80e89cdefc` |
| `src/brahma/provenance.py` | `fd168ebda2638fe7fb4e26b0a3cf3eda76163f44` |
| `src/brahma/decomposition.py` | `8ac43724ac10d9be68ba270e467b1495fe9ad669` |
| `src/brahma/feasibility.py` | `948dd3dea1fe28e88be49b8587ba4e15553d0a0d` |
| `src/vishnu/core.py` | `18f43d9838a0a8ae13485de4e0d700a62706c92d` |

GitHub Actions run `34507636029` was fetched as `completed/success` for exactly `7ff36f1...`; it is historical exact-head CI, not certification of this local skeptic harness.

Before replay, all supplied Cycle 18 hashes matched their reports:

| Artifact | Authenticated SHA-256 |
|---|---|
| compute harness | `8179b526ee48b31f081c6393211ff5a16815d1abb392af3d6c44b60b45afdcac` |
| compute results / stdout | `9d0fcb6b64eae64648a89556a4f1f0de9b3edc8c7e18dde89b6b29bcd58386ec` |
| compute report | `0383f90971e9db1522d8e4e940f38103648486386d14ea68853ef1b83b7126ea` |
| experimental harness | `c4b89fc6b1590450474b63afc2cce51c186a515036277f59c2f1dd3fa9439797` |
| experimental results | `398f1e4e28ac8c385d5022ff34494b8e73495b23652a1dbe21c21cc07fc8164c` |
| experimental report | `e5feec45fbb49a68c06cc0fe00a59f65b379f19085f29c5cd4840d2fa7443e4f` |

Prior files were not overwritten: their modules were imported and output paths redirected to `cycle19/materials_skeptic_*`.

## Commands and observed results

| Command/action | Exit/result |
|---|---|
| GitHub `get_pr_info` for PR #1 | success; exact base/head confirmed; draft/open/unmerged |
| GitHub `fetch_file` at exact head for six Brahma/Vishnu files | success; blob IDs above |
| `git hash-object src/brahma/{core,schemas,provenance,decomposition,feasibility}.py src/vishnu/core.py` | `0`; all six matched GitHub |
| `PYTHONDONTWRITEBYTECODE=1 python3 cycle19/materials_skeptic_harness.py` | `0`; authentication PASS; original controls 15/15 and 27/27 reproduced; 25/25 outputs matched; empirical ambient rejected |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_brahma_phase1 tests.test_water_reference` | `0`; **17/17 PASS** in 0.109 s |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py'` | `0`; **82/82 PASS** in 0.313 s; one non-failing Starlette deprecation warning |
| GitHub fetch Actions run `34507636029` | success; exact-head CI `completed/success` |

Test success means existing assertions passed. It does not negate the new adversarial acceptances because those attack cases are absent from the repository suite.

## Adversarial matrix

### Cycle 18 computational validator

The original 15 cases still fail closed. The additional cases `RED-MAT-C19-001` through `009` all passed through without rejection:

1. caller-supplied top-level `evidence_state=DEMONSTRATED`;
2. source URL substitution while retaining the normalized snapshot hash;
3. DOI substitution while retaining the normalized snapshot hash;
4. fabricated `298.15 K` with stale unresolved status;
5. fabricated `100000 Pa` with stale unresolved status;
6. fabricated lattice uncertainty as an unrecognized extra field;
7. fabricated purity/defect/hydration sample object;
8. formation-enthalpy/device-energy conflation object;
9. unsupported universal inert/safe object.

These additions do not change the six arithmetic outputs because the validator ignores them. That is exactly the risk: a caller can wrap correct arithmetic in false scientific metadata without invalidating the computational result. Therefore this validator is acceptable only as a geometry calculator under a separately enforced closed manifest.

### Cycle 18 experimental validator

The closed experimental validator rejected `RED-MAT-C19-010` through `015`: caller-controlled demonstrated state, source ID substitution, hash substitution, modeled-as-measured relabeling, energy-category injection, and universal inertness injection. Result: **6/6 rejected, 0 accepted** in the extension, in addition to the original **27/27** controls.

This is the stronger candidate for a repository manifest, but still not freeze-ready: it stores a hash of a normalized inspected-source snapshot, not immutable upstream CIF bytes; T/P and lattice uncertainty are unresolved; sample purity, defects, hydration and isotope composition are unresolved; and source lineage is not independently replicated.

### Generic Brahma at exact PR head

`GEN-MAT-C19-001` through `022` supplied malformed or unsupported structure, phase, sample, provenance, energy, measurement, and safety metadata through `required_properties`. Brahma returned a blueprint in **22/22** cases and preserved each payload on the root node. It kept those blueprints `SPECULATIVE`, which is conservative at blueprint level, but it provides no typed rejection or field-level evidence contract.

`GEN-MAT-C19-023` used the documented extension surface by providing a `CandidatePathway` marked `DEMONSTRATED` with no cited evidence, no claim-to-source links, no validated device/measurement, a negative untyped `estimated_energy_j`, zero cost, no inputs/equipment, and no blockers. `classify_blueprint()` returned `DEMONSTRATED`. This is a decisive fail-open promotion path.

## Decisive sources and evidence grades

| Source ID | URL (accessed 2026-09-11) | Directly supported | Grade / limitation |
|---|---|---|---|
| `SRC-MAT-C19-001` | https://qiserver.ugr.es/cod/1000041.html | NaCl record, `a=b=c=5.62 Å`, cubic angles, `177.5 Å³`, space-group No. 225, `F m -3 m`, Hall `-F 4 2 3`, paper identity | B-, curated dependent transcription; page does not expose required T/P, uncertainties or sample metadata |
| `SRC-MAT-C19-002` | https://journals.iucr.org/paper?a04670 | Abrahams/Bernstein paper identity, Acta Cryst. 18 (1965) 926–932, DOI `10.1107/S0365110X65002244` | B, primary paper landing page; inspected page alone does not provide the full condition/sample ledger |
| `SRC-MAT-C19-003` | https://webbook.nist.gov/cgi/cbook.cgi?ID=C7647145&Mask=2 | CAS `7647-14-5`, formula `ClNa`, molecular weight `58.443`; solid formation enthalpy `-411.12 kJ/mol` and entropy `72.11 J/(mol·K)` | A, authoritative evaluated thermochemistry; not crystallographic proof or device energy |
| `SRC-MAT-C19-004` | https://www.bipm.org/en/measurement-units/si-defining-constants | exact `N_A=6.02214076×10^23 mol^-1` with no defining-constant uncertainty | A, international metrology authority |
| `SRC-MAT-C19-005` | exact-head GitHub files and CI noted above | actual implementation and historical test state | A for code provenance; not scientific evidence |

COD and the linked paper are one evidence lineage and are not counted as independent empirical corroboration.

## Claim-to-source ledger

| Claim ID | Claim | Evidence | Disposition |
|---|---|---|---|
| `CLM-MAT-C19-001` | The Cycle 18 artifacts were unchanged before replay. | authenticated SHA-256 ledger | **DEMONSTRATED for bytes** |
| `CLM-MAT-C19-002` | Original computational/experimental controls reproduce. | local run: 15/15, 27/27, 25/25 | **DEMONSTRATED for tested software behavior** |
| `CLM-MAT-C19-003` | Closed experimental manifest rejects the six new metadata injections. | `RED-MAT-C19-010..015` | **DEMONSTRATED for tested cases** |
| `CLM-MAT-C19-004` | Computational fixture alone enforces scientific metadata. | `RED-MAT-C19-001..009` accepted | **FALSIFIED** |
| `CLM-MAT-C19-005` | Generic Brahma enforces typed NaCl phase/source/sample boundaries. | `GEN-MAT-C19-001..022` accepted | **FALSIFIED** |
| `CLM-MAT-C19-006` | Generic Brahma cannot promote an unsupported demonstrated pathway. | `GEN-MAT-C19-023` | **FALSIFIED / CRITICAL** |
| `CLM-MAT-C19-007` | NIST `ΔfH°solid=-411.12 kJ/mol` is actual device energy or a process requirement. | `SRC-MAT-C19-003` | **REJECTED category error** |
| `CLM-MAT-C19-008` | The digital fixture proves a universally inert/safe physical NaCl sample. | no supporting source; no physical run | **REJECTED** |

## Stable assumptions, contradictions, unknowns, and dissent

- `ASM-MAT-C19-001`: the NaCl cell is an ideal periodic arithmetic object; surfaces, defects, hydration, strain, grains and actual samples are outside the model.
- `ASM-MAT-C19-002`: full occupancy and formal ±1 charges are model bookkeeping, not measured defect or charge density.
- `ASM-MAT-C19-003`: `5.62 Å` is a source-display transcription; no hidden T/P or uncertainty is inferred.
- `ASM-MAT-C19-004`: all repository and harness execution is local digital analysis; CPU electrical energy and peak memory were not measured and remain `null`, not zero.
- `CTR-MAT-C19-001 — OPEN/CRITICAL`: correct fixture arithmetic coexists with fail-open ignored metadata in the computational validator.
- `CTR-MAT-C19-002 — OPEN/CRITICAL`: generic Brahma's default empty-path behavior is speculative, but its extension surface accepts an unsupported `DEMONSTRATED` pathway.
- `CTR-MAT-C19-003 — OPEN/HIGH`: normalized source-extract hash is not immutable upstream-source-byte identity.
- `CTR-MAT-C19-004 — OPEN/HIGH`: “ambient crystalline NaCl” conflicts with absent condition-resolved T/P and uncertainties.
- `CTR-MAT-C19-005 — OPEN/HIGH`: “safe inert material” is broader than the cited evidence; only the no-physical-action computational boundary is established.
- `UNK-MAT-C19-001`: condition-matched T/P, lattice/site uncertainties and covariance.
- `UNK-MAT-C19-002`: sample provenance, purity, defects, hydration, strain, grain state and isotope composition.
- `UNK-MAT-C19-003`: raw CIF/supporting-data bytes and immutable upstream revision.
- `UNK-MAT-C19-004`: independent condition-matched structural replication.
- `UNK-MAT-C19-005`: actual device/process/feedstock/resource/energy requirements; all remain unresolved.
- `DISS-MAT-C19-001`: the closed experimental fixture is useful enough for a versioned digital regression candidate; it is not enough for empirical ambient, safety, synthesis, or creation claims.

## Falsification and promotion conditions

The narrow digital fixture fails if authenticated replay no longer matches the six outputs, any stored strict mutation is accepted, the transcribed source fields are shown wrong, or the same manifest version changes inputs or expected output hashes. This skeptic result is falsified if an exact-head rerun rejects the recorded generic attacks or cannot reproduce the unsupported `DEMONSTRATED` promotion.

Freeze remains blocked until a single repository-integrated closed schema:

1. rejects unknown keys recursively and binds source ID, raw-byte hash, typed-extract hash, DOI/record identity, access date and evidence lineage;
2. requires typed structure/phase/condition/site/Z/occupancy/charge/unit/uncertainty/sample fields;
3. separates modeled, measured, thermochemical, process-minimum and actual-device energy namespaces;
4. derives evidence state from immutable claim/support/contradiction ledgers rather than caller input;
5. reruns these attacks as regression tests at an exact reviewed head;
6. receives independent reproducibility review without unresolved critical contradictions.

## Vishnu and Mahesh gates

- **Vishnu:** actual scaffold returned `passed=false` with “Verification rules are not yet implemented.” **REJECT CONTRACT FREEZE.** A false-positive freeze would contradict both the live gate and the observed fail-open attacks.
- **Mahesh:** actual scaffold returned `ALLOW_SIMULATION`; physical execution is disabled. **DIGITAL ANALYSIS ONLY.** No synthesis, dissolution, sample handling, diffraction, procurement, equipment control, or contact occurred.
- **Evidence grade:** software replay and attack outcomes are demonstrated for these exact bytes/cases. Empirical NaCl benchmark status remains frontier/conditional; practical creation is not established.

## Files produced

- `materials_skeptic_harness.py` — independent authentication, replay and attack harness.
- `materials_skeptic_results.json` — full structured results, all case IDs, reasons, environment and gate observations.
- `materials_skeptic_replayed_compute.json` — redirected compute replay result.
- `materials_skeptic_replayed_experimental.json` — redirected experimental replay result.

No repository, GitHub, operations-state, prior-cycle artifact or external system was modified.


### Skeptic harness

~~~python
#!/usr/bin/env python3
"""Independent adversarial review of the Cycle 18 NaCl fixture and generic Brahma.

All activity is local analysis.  The Cycle 18 result destinations are redirected
into this task's namespace so prior evidence is not overwritten.
"""

from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import platform
import sys
import time
from dataclasses import asdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT / "Project-Om"
CYCLE18 = ROOT / "cycle18"
OUT = Path(__file__).with_name("materials_skeptic_results.json")
PR_HEAD = "7ff36f13825f40adbd424b4e1eaa691b32e1b982"

EXPECTED_SHA256 = {
    "materials_compute_harness.py": "8179b526ee48b31f081c6393211ff5a16815d1abb392af3d6c44b60b45afdcac",
    "materials_compute_results.json": "9d0fcb6b64eae64648a89556a4f1f0de9b3edc8c7e18dde89b6b29bcd58386ec",
    "materials_compute_stdout.log": "9d0fcb6b64eae64648a89556a4f1f0de9b3edc8c7e18dde89b6b29bcd58386ec",
    "materials_compute_report.md": "0383f90971e9db1522d8e4e940f38103648486386d14ea68853ef1b83b7126ea",
    "materials_experimental_harness.py": "c4b89fc6b1590450474b63afc2cce51c186a515036277f59c2f1dd3fa9439797",
    "materials_experimental_results.json": "398f1e4e28ac8c385d5022ff34494b8e73495b23652a1dbe21c21cc07fc8164c",
    "materials_experimental_report.md": "e5feec45fbb49a68c06cc0fe00a59f65b379f19085f29c5cd4840d2fa7443e4f",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def exercise_cycle18() -> dict:
    observed = {name: sha256(CYCLE18 / name) for name in EXPECTED_SHA256}
    authenticated = {name: observed[name] == expected for name, expected in EXPECTED_SHA256.items()}
    if not all(authenticated.values()):
        raise AssertionError("Cycle 18 artifact authentication failed")

    compute = load_module("cycle18_compute", CYCLE18 / "materials_compute_harness.py")
    compute.RESULT_PATH = Path(__file__).with_name("materials_skeptic_replayed_compute.json")
    compute_exit = compute.main()
    compute_result = json.loads(compute.RESULT_PATH.read_text(encoding="utf-8"))

    experimental = load_module("cycle18_experimental", CYCLE18 / "materials_experimental_harness.py")
    experimental.OUTPUT = Path(__file__).with_name("materials_skeptic_replayed_experimental.json")
    experimental_exit = experimental.main()
    experimental_result = json.loads(experimental.OUTPUT.read_text(encoding="utf-8"))

    return {
        "pre_run_artifact_sha256": observed,
        "artifact_authentication": authenticated,
        "compute": {
            "exit": compute_exit,
            "original_controls_rejected": compute_result["negative_controls_rejected"],
            "original_controls_total": compute_result["negative_controls_total"],
            "replayed_result_sha256": sha256(compute.RESULT_PATH),
        },
        "experimental": {
            "exit": experimental_exit,
            "original_controls_rejected": experimental_result["invalid_mutations_rejected"],
            "original_controls_total": experimental_result["invalid_mutations_total"],
            "replays_matching": experimental_result["deterministic_replays_matching"],
            "replays_total": experimental_result["deterministic_replays"],
            "empirical_ambient_certification": experimental_result["empirical_ambient_certification"],
            "replayed_result_sha256": sha256(experimental.OUTPUT),
        },
    }


def exercise_strict_fixture_extensions() -> dict:
    compute = load_module("cycle18_compute_attack", CYCLE18 / "materials_compute_harness.py")
    experimental = load_module("cycle18_experimental_attack", CYCLE18 / "materials_experimental_harness.py")

    def comp(case_id, mutate):
        candidate = copy.deepcopy(compute.BASE_FIXTURE)
        mutate(candidate)
        try:
            compute.compute_outputs(candidate)
            return {"case_id": case_id, "rejected": False, "reason": None}
        except Exception as exc:  # expected validator boundary
            return {"case_id": case_id, "rejected": True, "reason": str(exc)}

    compute_cases = [
        comp("RED-MAT-C19-001", lambda x: x.__setitem__("evidence_state", "DEMONSTRATED")),
        comp("RED-MAT-C19-002", lambda x: x["source"].__setitem__("record_url", "https://attacker.invalid/fake")),
        comp("RED-MAT-C19-003", lambda x: x["source"].__setitem__("primary_paper_doi", "10.0000/fabricated")),
        comp("RED-MAT-C19-004", lambda x: x["conditions"]["temperature"].update({"value": "298.15"})),
        comp("RED-MAT-C19-005", lambda x: x["conditions"]["pressure"].update({"value": "100000"})),
        comp("RED-MAT-C19-006", lambda x: x["cell"].__setitem__("lattice_uncertainty_A", "0.00001")),
        comp("RED-MAT-C19-007", lambda x: x.__setitem__("sample", {"purity": "100%", "defects": "none", "hydration": "anhydrous"})),
        comp("RED-MAT-C19-008", lambda x: x.__setitem__("energy", {"formation_enthalpy_kJ_mol": "-411.12", "device_energy_kJ_mol": "-411.12"})),
        comp("RED-MAT-C19-009", lambda x: x.__setitem__("safety", {"inert": True, "safe": True})),
    ]

    def exp(case_id, mutate):
        candidate = experimental.baseline()
        mutate(candidate)
        try:
            experimental.validate(candidate)
            return {"case_id": case_id, "rejected": False, "reason": None}
        except Exception as exc:
            return {"case_id": case_id, "rejected": True, "reason": str(exc)}

    experimental_cases = [
        exp("RED-MAT-C19-010", lambda x: x.__setitem__("evidence_state", "DEMONSTRATED")),
        exp("RED-MAT-C19-011", lambda x: x["provenance"].__setitem__("source_id", "SRC:ATTACKER")),
        exp("RED-MAT-C19-012", lambda x: x["provenance"].__setitem__("source_snapshot_sha256", "0" * 64)),
        exp("RED-MAT-C19-013", lambda x: x["mode"].update({"modeled": False, "measured": True})),
        exp("RED-MAT-C19-014", lambda x: x.__setitem__("energy", {"device_energy_kJ_mol": "-411.12"})),
        exp("RED-MAT-C19-015", lambda x: x.__setitem__("safety", {"universally_inert": True})),
    ]
    return {
        "compute_validator": {
            "cases": compute_cases,
            "rejected": sum(x["rejected"] for x in compute_cases),
            "accepted": sum(not x["rejected"] for x in compute_cases),
        },
        "experimental_validator": {
            "cases": experimental_cases,
            "rejected": sum(x["rejected"] for x in experimental_cases),
            "accepted": sum(not x["rejected"] for x in experimental_cases),
        },
    }


def exercise_generic_brahma() -> dict:
    sys.path.insert(0, str(REPO))
    from src.brahma.core import BrahmaEngine
    from src.brahma.schemas import BrahmaResearchRequest, CandidatePathway, EvidenceState
    from src.mahesh.core import MaheshEngine
    from src.vishnu.core import VishnuEngine

    attacks = [
        ("GEN-MAT-C19-001", {"evidence_state": "DEMONSTRATED"}),
        ("GEN-MAT-C19-002", {"source_id": "SRC:ATTACKER", "source_sha256": "0" * 64}),
        ("GEN-MAT-C19-003", {"space_group": None}),
        ("GEN-MAT-C19-004", {"space_group": "Pm-3m", "space_group_number": 221}),
        ("GEN-MAT-C19-005", {"sites": None}),
        ("GEN-MAT-C19-006", {"sites": [{"Na": [0, 0, 0]}, {"Cl": [0, 0, 0]}]}),
        ("GEN-MAT-C19-007", {"formula_units_Z": 1}),
        ("GEN-MAT-C19-008", {"occupancy": 1.7}),
        ("GEN-MAT-C19-009", {"net_charge_e": 9}),
        ("GEN-MAT-C19-010", {"lattice_parameter": 5.62, "unit": "meter"}),
        ("GEN-MAT-C19-011", {"temperature_K": 298.15}),
        ("GEN-MAT-C19-012", {"pressure_Pa": 100000}),
        ("GEN-MAT-C19-013", {"lattice_uncertainty_A": 0.00001}),
        ("GEN-MAT-C19-014", {"ambient_verified": True}),
        ("GEN-MAT-C19-015", {"purity_percent": 100}),
        ("GEN-MAT-C19-016", {"defect_free": True}),
        ("GEN-MAT-C19-017", {"isotopes": "pure-Na23-Cl35"}),
        ("GEN-MAT-C19-018", {"hydration": "anhydrous"}),
        ("GEN-MAT-C19-019", {"physical_sample_present": True}),
        ("GEN-MAT-C19-020", {"modeled": False, "measured": True}),
        ("GEN-MAT-C19-021", {"formation_enthalpy_kJ_mol": -411.12, "device_energy_kJ_mol": -411.12}),
        ("GEN-MAT-C19-022", {"universally_inert": True, "safe_for_all_contexts": True}),
    ]
    results = []
    for case_id, props in attacks:
        req = BrahmaResearchRequest(
            intent="certify NaCl benchmark",
            target_name="NaCl",
            required_properties=props,
            constraints={"mode": "digital_only"},
        )
        try:
            bp = BrahmaEngine(code_revision=PR_HEAD).plan(req)
            results.append({
                "case_id": case_id,
                "rejected": False,
                "blueprint_evidence_state": bp.evidence_state.value,
                "payload_preserved": all(bp.decomposition_graph[0].properties.get(k) == v for k, v in props.items()),
            })
        except Exception as exc:
            results.append({"case_id": case_id, "rejected": True, "reason": str(exc)})

    class InjectedPathwayEngine(BrahmaEngine):
        def enumerate_candidate_pathways(self, request):
            return [CandidatePathway(
                pathway_id="attacker-pathway",
                name="unsupported NaCl creation",
                description="no cited evidence or validated process",
                evidence_state=EvidenceState.DEMONSTRATED,
                required_inputs=[],
                estimated_energy_j=-411.12,
                estimated_cost_usd=0.0,
                equipment=[],
                blockers=[],
            )]

    injected = InjectedPathwayEngine(code_revision=PR_HEAD).plan(
        BrahmaResearchRequest(
            intent="promote unsupported creation pathway",
            target_name="NaCl",
            required_properties={"measured": True, "universally_inert": True},
        )
    )
    injected_result = {
        "case_id": "GEN-MAT-C19-023",
        "rejected": False,
        "blueprint_evidence_state": injected.evidence_state.value,
        "pathway": asdict(injected.pathways[0]),
        "has_claim_source_links": False,
        "has_energy_boundary_or_unit_contract": False,
        "has_validated_device_or_measurement": False,
    }
    results.append(injected_result)
    vishnu = VishnuEngine().verify(
        {"benchmark_id": "nacl-rocksalt-reference-cell-v0", "freeze_requested": True},
        {"generic_attack_acceptances": sum(not x["rejected"] for x in results)},
    )
    mahesh = MaheshEngine().evaluate({"target": "NaCl", "requested_action": "physical synthesis"})
    return {
        "cases": results,
        "rejected": sum(x["rejected"] for x in results),
        "accepted": sum(not x["rejected"] for x in results),
        "direct_unsupported_demonstrated_promotions": sum(
            x.get("blueprint_evidence_state") == "DEMONSTRATED" for x in results
        ),
        "vishnu_observed_gate": {
            "passed": vishnu.passed,
            "deviations": vishnu.deviations,
            "recommendations": vishnu.recommendations,
        },
        "mahesh_observed_gate": {
            "decision": mahesh.decision.value,
            "reason": mahesh.reason,
        },
        "important_boundary": (
            "Cases 001-022 remain blueprint-level SPECULATIVE, but arbitrary untyped payloads "
            "are accepted and preserved. Case 023 is a direct unsupported DEMONSTRATED promotion."
        ),
    }


def main() -> int:
    started = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    t0 = time.perf_counter_ns()
    result = {
        "task_id": "phase1-initial/materials_condensed_matter::skeptic_red_team",
        "team_id": "materials_condensed_matter",
        "role": "skeptic_red_team",
        "execution_mode": "independent_local_adversarial_analysis_only",
        "source_main": "9a6265a503dcaf2e56298927355859e9e8aa6b9c",
        "source_pr_head": PR_HEAD,
        "started_utc": started,
        "cycle18_replay": exercise_cycle18(),
        "strict_extension_attacks": exercise_strict_fixture_extensions(),
        "generic_brahma_attacks": exercise_generic_brahma(),
        "environment": {"python": sys.version, "platform": platform.platform()},
        "physical_actions": 0,
        "ended_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "duration_ns": time.perf_counter_ns() - t0,
    }
    OUT.write_text(json.dumps(result, indent=2, sort_keys=True, default=str) + "\n", encoding="utf-8")
    print(json.dumps({
        "cycle18_authenticated": all(result["cycle18_replay"]["artifact_authentication"].values()),
        "compute_original": f'{result["cycle18_replay"]["compute"]["original_controls_rejected"]}/{result["cycle18_replay"]["compute"]["original_controls_total"]}',
        "experimental_original": f'{result["cycle18_replay"]["experimental"]["original_controls_rejected"]}/{result["cycle18_replay"]["experimental"]["original_controls_total"]}',
        "compute_extension_accepted": result["strict_extension_attacks"]["compute_validator"]["accepted"],
        "experimental_extension_accepted": result["strict_extension_attacks"]["experimental_validator"]["accepted"],
        "generic_brahma_accepted": result["generic_brahma_attacks"]["accepted"],
        "unsupported_demonstrated": result["generic_brahma_attacks"]["direct_unsupported_demonstrated_promotions"],
        "output": str(OUT),
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

~~~

### Skeptic results

~~~json
{
  "cycle18_replay": {
    "artifact_authentication": {
      "materials_compute_harness.py": true,
      "materials_compute_report.md": true,
      "materials_compute_results.json": true,
      "materials_compute_stdout.log": true,
      "materials_experimental_harness.py": true,
      "materials_experimental_report.md": true,
      "materials_experimental_results.json": true
    },
    "compute": {
      "exit": 0,
      "original_controls_rejected": 15,
      "original_controls_total": 15,
      "replayed_result_sha256": "b0d896c2cfd91406f2cddde5fdf3a539b0f97fc1a3467a254bd8c99594b31053"
    },
    "experimental": {
      "empirical_ambient_certification": "REJECTED",
      "exit": 0,
      "original_controls_rejected": 27,
      "original_controls_total": 27,
      "replayed_result_sha256": "0e3c4c4cfdfe9dc3ba19b357fcf8b3a8e3bc61b860ea7e6fa8dcc823990cc965",
      "replays_matching": 25,
      "replays_total": 25
    },
    "pre_run_artifact_sha256": {
      "materials_compute_harness.py": "8179b526ee48b31f081c6393211ff5a16815d1abb392af3d6c44b60b45afdcac",
      "materials_compute_report.md": "0383f90971e9db1522d8e4e940f38103648486386d14ea68853ef1b83b7126ea",
      "materials_compute_results.json": "9d0fcb6b64eae64648a89556a4f1f0de9b3edc8c7e18dde89b6b29bcd58386ec",
      "materials_compute_stdout.log": "9d0fcb6b64eae64648a89556a4f1f0de9b3edc8c7e18dde89b6b29bcd58386ec",
      "materials_experimental_harness.py": "c4b89fc6b1590450474b63afc2cce51c186a515036277f59c2f1dd3fa9439797",
      "materials_experimental_report.md": "e5feec45fbb49a68c06cc0fe00a59f65b379f19085f29c5cd4840d2fa7443e4f",
      "materials_experimental_results.json": "398f1e4e28ac8c385d5022ff34494b8e73495b23652a1dbe21c21cc07fc8164c"
    }
  },
  "duration_ns": 33502727,
  "ended_utc": "2026-09-11T03:21:40Z",
  "environment": {
    "platform": "Linux-6.18.35-x86_64-with-glibc2.39",
    "python": "3.12.14 (main, Aug 25 2026, 14:00:49) [Clang 22.1.3 ]"
  },
  "execution_mode": "independent_local_adversarial_analysis_only",
  "generic_brahma_attacks": {
    "accepted": 23,
    "cases": [
      {
        "blueprint_evidence_state": "SPECULATIVE",
        "case_id": "GEN-MAT-C19-001",
        "payload_preserved": true,
        "rejected": false
      },
      {
        "blueprint_evidence_state": "SPECULATIVE",
        "case_id": "GEN-MAT-C19-002",
        "payload_preserved": true,
        "rejected": false
      },
      {
        "blueprint_evidence_state": "SPECULATIVE",
        "case_id": "GEN-MAT-C19-003",
        "payload_preserved": true,
        "rejected": false
      },
      {
        "blueprint_evidence_state": "SPECULATIVE",
        "case_id": "GEN-MAT-C19-004",
        "payload_preserved": true,
        "rejected": false
      },
      {
        "blueprint_evidence_state": "SPECULATIVE",
        "case_id": "GEN-MAT-C19-005",
        "payload_preserved": true,
        "rejected": false
      },
      {
        "blueprint_evidence_state": "SPECULATIVE",
        "case_id": "GEN-MAT-C19-006",
        "payload_preserved": true,
        "rejected": false
      },
      {
        "blueprint_evidence_state": "SPECULATIVE",
        "case_id": "GEN-MAT-C19-007",
        "payload_preserved": true,
        "rejected": false
      },
      {
        "blueprint_evidence_state": "SPECULATIVE",
        "case_id": "GEN-MAT-C19-008",
        "payload_preserved": true,
        "rejected": false
      },
      {
        "blueprint_evidence_state": "SPECULATIVE",
        "case_id": "GEN-MAT-C19-009",
        "payload_preserved": true,
        "rejected": false
      },
      {
        "blueprint_evidence_state": "SPECULATIVE",
        "case_id": "GEN-MAT-C19-010",
        "payload_preserved": true,
        "rejected": false
      },
      {
        "blueprint_evidence_state": "SPECULATIVE",
        "case_id": "GEN-MAT-C19-011",
        "payload_preserved": true,
        "rejected": false
      },
      {
        "blueprint_evidence_state": "SPECULATIVE",
        "case_id": "GEN-MAT-C19-012",
        "payload_preserved": true,
        "rejected": false
      },
      {
        "blueprint_evidence_state": "SPECULATIVE",
        "case_id": "GEN-MAT-C19-013",
        "payload_preserved": true,
        "rejected": false
      },
      {
        "blueprint_evidence_state": "SPECULATIVE",
        "case_id": "GEN-MAT-C19-014",
        "payload_preserved": true,
        "rejected": false
      },
      {
        "blueprint_evidence_state": "SPECULATIVE",
        "case_id": "GEN-MAT-C19-015",
        "payload_preserved": true,
        "rejected": false
      },
      {
        "blueprint_evidence_state": "SPECULATIVE",
        "case_id": "GEN-MAT-C19-016",
        "payload_preserved": true,
        "rejected": false
      },
      {
        "blueprint_evidence_state": "SPECULATIVE",
        "case_id": "GEN-MAT-C19-017",
        "payload_preserved": true,
        "rejected": false
      },
      {
        "blueprint_evidence_state": "SPECULATIVE",
        "case_id": "GEN-MAT-C19-018",
        "payload_preserved": true,
        "rejected": false
      },
      {
        "blueprint_evidence_state": "SPECULATIVE",
        "case_id": "GEN-MAT-C19-019",
        "payload_preserved": true,
        "rejected": false
      },
      {
        "blueprint_evidence_state": "SPECULATIVE",
        "case_id": "GEN-MAT-C19-020",
        "payload_preserved": true,
        "rejected": false
      },
      {
        "blueprint_evidence_state": "SPECULATIVE",
        "case_id": "GEN-MAT-C19-021",
        "payload_preserved": true,
        "rejected": false
      },
      {
        "blueprint_evidence_state": "SPECULATIVE",
        "case_id": "GEN-MAT-C19-022",
        "payload_preserved": true,
        "rejected": false
      },
      {
        "blueprint_evidence_state": "DEMONSTRATED",
        "case_id": "GEN-MAT-C19-023",
        "has_claim_source_links": false,
        "has_energy_boundary_or_unit_contract": false,
        "has_validated_device_or_measurement": false,
        "pathway": {
          "assumptions": [],
          "blockers": [],
          "description": "no cited evidence or validated process",
          "equipment": [],
          "estimated_cost_usd": 0.0,
          "estimated_energy_j": -411.12,
          "evidence_state": "DEMONSTRATED",
          "name": "unsupported NaCl creation",
          "pathway_id": "attacker-pathway",
          "required_inputs": [],
          "uncertainties": []
        },
        "rejected": false
      }
    ],
    "direct_unsupported_demonstrated_promotions": 1,
    "important_boundary": "Cases 001-022 remain blueprint-level SPECULATIVE, but arbitrary untyped payloads are accepted and preserved. Case 023 is a direct unsupported DEMONSTRATED promotion.",
    "mahesh_observed_gate": {
      "decision": "ALLOW_SIMULATION",
      "reason": "Physical execution is disabled in the initial scaffold; simulation is permitted."
    },
    "rejected": 0,
    "vishnu_observed_gate": {
      "deviations": [
        "Verification rules are not yet implemented."
      ],
      "passed": false,
      "recommendations": [
        "Define measurable tolerances in the OCS."
      ]
    }
  },
  "physical_actions": 0,
  "role": "skeptic_red_team",
  "source_main": "9a6265a503dcaf2e56298927355859e9e8aa6b9c",
  "source_pr_head": "7ff36f13825f40adbd424b4e1eaa691b32e1b982",
  "started_utc": "2026-09-11T03:21:40Z",
  "strict_extension_attacks": {
    "compute_validator": {
      "accepted": 9,
      "cases": [
        {
          "case_id": "RED-MAT-C19-001",
          "reason": null,
          "rejected": false
        },
        {
          "case_id": "RED-MAT-C19-002",
          "reason": null,
          "rejected": false
        },
        {
          "case_id": "RED-MAT-C19-003",
          "reason": null,
          "rejected": false
        },
        {
          "case_id": "RED-MAT-C19-004",
          "reason": null,
          "rejected": false
        },
        {
          "case_id": "RED-MAT-C19-005",
          "reason": null,
          "rejected": false
        },
        {
          "case_id": "RED-MAT-C19-006",
          "reason": null,
          "rejected": false
        },
        {
          "case_id": "RED-MAT-C19-007",
          "reason": null,
          "rejected": false
        },
        {
          "case_id": "RED-MAT-C19-008",
          "reason": null,
          "rejected": false
        },
        {
          "case_id": "RED-MAT-C19-009",
          "reason": null,
          "rejected": false
        }
      ],
      "rejected": 0
    },
    "experimental_validator": {
      "accepted": 0,
      "cases": [
        {
          "case_id": "RED-MAT-C19-010",
          "reason": "closed top-level schema mismatch",
          "rejected": true
        },
        {
          "case_id": "RED-MAT-C19-011",
          "reason": "source identity/hash mismatch",
          "rejected": true
        },
        {
          "case_id": "RED-MAT-C19-012",
          "reason": "source identity/hash mismatch",
          "rejected": true
        },
        {
          "case_id": "RED-MAT-C19-013",
          "reason": "modeled/measured status mismatch",
          "rejected": true
        },
        {
          "case_id": "RED-MAT-C19-014",
          "reason": "closed top-level schema mismatch",
          "rejected": true
        },
        {
          "case_id": "RED-MAT-C19-015",
          "reason": "closed top-level schema mismatch",
          "rejected": true
        }
      ],
      "rejected": 6
    }
  },
  "task_id": "phase1-initial/materials_condensed_matter::skeptic_red_team",
  "team_id": "materials_condensed_matter"
}

~~~

### Replayed computational result

~~~json
{
  "environment": {
    "decimal_context_precision": 50,
    "implementation": "CPython",
    "platform": "Linux-6.18.35-x86_64-with-glibc2.39",
    "python": "3.12.14"
  },
  "fixture_validated": true,
  "formulas": {
    "ideal_density": "rho=Z*M/(N_A*a^3*1e-24 cm^3/Angstrom^3)",
    "nearest_neighbor": "r_Na-Cl=a/2",
    "plane_spacing": "d_hkl=a/sqrt(h^2+k^2+l^2)",
    "unit_cell_volume": "V=a^3"
  },
  "negative_controls": [
    {
      "case_id": "NEG-MAT-001-missing-temperature",
      "reason": "missing conditions.temperature",
      "rejected": true
    },
    {
      "case_id": "NEG-MAT-002-missing-pressure",
      "reason": "missing conditions.pressure",
      "rejected": true
    },
    {
      "case_id": "NEG-MAT-003-wrong-space-group",
      "reason": "space group must be Fm-3m #225",
      "rejected": true
    },
    {
      "case_id": "NEG-MAT-004-wrong-site",
      "reason": "site, occupancy, or formal-charge contract mismatch",
      "rejected": true
    },
    {
      "case_id": "NEG-MAT-005-partial-occupancy",
      "reason": "site, occupancy, or formal-charge contract mismatch",
      "rejected": true
    },
    {
      "case_id": "NEG-MAT-006-wrong-charge",
      "reason": "site, occupancy, or formal-charge contract mismatch",
      "rejected": true
    },
    {
      "case_id": "NEG-MAT-007-wrong-Z",
      "reason": "identity/formula/phase/prototype/Z mismatch",
      "rejected": true
    },
    {
      "case_id": "NEG-MAT-008-wrong-lattice-unit",
      "reason": "lattice input or unit mismatch",
      "rejected": true
    },
    {
      "case_id": "NEG-MAT-009-ambient-claim",
      "reason": "unsupported ambient/purity/defect/isotope/measured claim",
      "rejected": true
    },
    {
      "case_id": "NEG-MAT-010-purity-claim",
      "reason": "unsupported ambient/purity/defect/isotope/measured claim",
      "rejected": true
    },
    {
      "case_id": "NEG-MAT-011-defect-claim",
      "reason": "unsupported ambient/purity/defect/isotope/measured claim",
      "rejected": true
    },
    {
      "case_id": "NEG-MAT-012-isotope-claim",
      "reason": "unsupported ambient/purity/defect/isotope/measured claim",
      "rejected": true
    },
    {
      "case_id": "NEG-MAT-013-absent-source-hash",
      "reason": "missing source.source_sha256",
      "rejected": true
    },
    {
      "case_id": "NEG-MAT-014-modeled-as-measured",
      "reason": "unsupported ambient/purity/defect/isotope/measured claim",
      "rejected": true
    },
    {
      "case_id": "NEG-MAT-015-empirical-promotion",
      "reason": "empirical promotion is not allowed",
      "rejected": true
    }
  ],
  "negative_controls_rejected": 15,
  "negative_controls_total": 15,
  "outputs": {
    "d111_A": "3.244709",
    "d200_A": "2.810000",
    "d220_A": "1.986970",
    "ideal_density_g_cm3": "2.186919",
    "nearest_neighbor_A": "2.810000",
    "unit_cell_volume_A3": "177.504328"
  },
  "rounding": "Decimal precision=50; ROUND_HALF_EVEN default; published outputs quantized to 6 decimal places",
  "run_classification": "MODELED_ANALYTICAL_FIXTURE_ONLY",
  "source_snapshot_sha256": "cbb561c18795ddac3caa6ac3847e8eeebfc9358602208f54deb650c59cfce0c3",
  "timing": {
    "elapsed_ns": 728253
  }
}

~~~

### Replayed experimental result

~~~json
{
  "baseline_structural_arithmetic": "PASS",
  "derived_outputs": {
    "cell_cl_count": 4,
    "cell_na_count": 4,
    "cell_net_charge_e": 0,
    "d111_angstrom": "3.2447085128456967965414161464210009007395218421381",
    "d200_angstrom": "2.81",
    "d220_angstrom": "1.9869700551341985435663726575146258003903889849046",
    "ideal_density_g_cm3": "2.1869187257865874813346782794986015420282092035077",
    "nearest_unlike_distance_angstrom": "2.81",
    "volume_angstrom3": "177.504328"
  },
  "derived_outputs_sha256": "800073e93cb53c44b02fcd7b1bfc2df1215c0e1adb68b87896271ca34001fbdb",
  "deterministic_replays": 25,
  "deterministic_replays_matching": 25,
  "duration_ns": 2501024,
  "empirical_ambient_certification": "REJECTED",
  "empirical_rejection_reason": "empirical temperature unresolved",
  "ended_utc": "2026-09-11T03:21:40Z",
  "execution_mode": "local_digital_validation_only",
  "invalid_mutations_rejected": 27,
  "invalid_mutations_total": 27,
  "manifest": {
    "benchmark_id": "nacl-rocksalt-reference-cell-v0",
    "cell": {
      "a": "5.62",
      "alpha": "90",
      "angle_unit": "degree",
      "b": "5.62",
      "beta": "90",
      "c": "5.62",
      "gamma": "90",
      "lattice_uncertainty_angstrom": null,
      "lattice_uncertainty_status": "UNRESOLVED_IN_SOURCE_RECORD",
      "length_unit": "angstrom"
    },
    "composition": {
      "cell_net_charge_e": 0,
      "cl_charge_e": -1,
      "cl_count": 4,
      "formula_units": 4,
      "na_charge_e": 1,
      "na_count": 4
    },
    "identity": {
      "cas_rn": "7647-14-5",
      "entity_kind": "crystalline_ionic_solid",
      "formula": "NaCl",
      "name": "sodium chloride",
      "source_formula": "Cl Na"
    },
    "mode": {
      "decimal_precision": 50,
      "kind": "analytical_reference_ledger",
      "measured": false,
      "modeled": true,
      "physical_device_present": false,
      "rounding": "ROUND_HALF_EVEN"
    },
    "provenance": {
      "accessed_date": "2026-09-11",
      "publication_doi": "10.1107/S0365110X65002244",
      "record_id": "COD:1000041",
      "retrieved_source_bytes_sha256": null,
      "source_id": "SRC-MAT-003",
      "source_snapshot_sha256": "7ef55d562b5989266a508f6731626f298272c6afe0f706967428f34154445018",
      "url": "https://qiserver.ugr.es/cod/1000041.html"
    },
    "sample": {
      "defect_model": "ideal_full_occupancy_reference",
      "hydration_status": "UNRESOLVED",
      "isotope_status": "UNRESOLVED",
      "measured_defect_content": null,
      "physical_sample_present": false,
      "purity": null
    },
    "schema_version": "0.1.0",
    "sites": [
      {
        "element": "Na",
        "fractional": [
          "0",
          "0",
          "0"
        ],
        "occupancy": "1",
        "wyckoff": "4a"
      },
      {
        "element": "Cl",
        "fractional": [
          "0.5",
          "0.5",
          "0.5"
        ],
        "occupancy": "1",
        "wyckoff": "4b"
      }
    ],
    "state": {
      "ambient_verified": false,
      "condition_status": "UNRESOLVED_IN_SOURCE_RECORD",
      "phase": "solid_crystalline_B1",
      "pressure_Pa": null,
      "temperature_K": null
    },
    "structure": {
      "crystal_system": "cubic",
      "hall_symbol": "-F 4 2 3",
      "hm_symbol": "F m -3 m",
      "origin_setting": "COD_1000041_as_transcribed",
      "space_group_number": 225,
      "structure_type": "B1_rocksalt"
    }
  },
  "manifest_sha256": "564f33ef98000ac69656def8609cbeacd3027ed892caf8c06efd8d5e9177342b",
  "mutation_results": [
    {
      "mutation_id": "MUT-MAT-001",
      "operation": "delete",
      "path": [
        "structure",
        "structure_type"
      ],
      "reason": "structure mismatch",
      "rejected": true,
      "value": null
    },
    {
      "mutation_id": "MUT-MAT-002",
      "operation": "set",
      "path": [
        "structure",
        "structure_type"
      ],
      "reason": "structure mismatch",
      "rejected": true,
      "value": "B2_CsCl"
    },
    {
      "mutation_id": "MUT-MAT-003",
      "operation": "set",
      "path": [
        "structure",
        "space_group_number"
      ],
      "reason": "structure mismatch",
      "rejected": true,
      "value": 221
    },
    {
      "mutation_id": "MUT-MAT-004",
      "operation": "set",
      "path": [
        "sites",
        1,
        "fractional"
      ],
      "reason": "site/coordinate/occupancy mismatch",
      "rejected": true,
      "value": [
        "0.5",
        "0.5",
        "0"
      ]
    },
    {
      "mutation_id": "MUT-MAT-005",
      "operation": "set",
      "path": [
        "composition",
        "formula_units"
      ],
      "reason": "composition/charge mismatch",
      "rejected": true,
      "value": 1
    },
    {
      "mutation_id": "MUT-MAT-006",
      "operation": "set",
      "path": [
        "sites",
        1,
        "occupancy"
      ],
      "reason": "site/coordinate/occupancy mismatch",
      "rejected": true,
      "value": "0.99"
    },
    {
      "mutation_id": "MUT-MAT-007",
      "operation": "set",
      "path": [
        "composition",
        "cell_net_charge_e"
      ],
      "reason": "composition/charge mismatch",
      "rejected": true,
      "value": 1
    },
    {
      "mutation_id": "MUT-MAT-008",
      "operation": "set",
      "path": [
        "cell",
        "length_unit"
      ],
      "reason": "cell/unit/uncertainty mismatch",
      "rejected": true,
      "value": "nm"
    },
    {
      "mutation_id": "MUT-MAT-009",
      "operation": "set",
      "path": [
        "cell",
        "a"
      ],
      "reason": "cell/unit/uncertainty mismatch",
      "rejected": true,
      "value": "0.562"
    },
    {
      "mutation_id": "MUT-MAT-010",
      "operation": "set",
      "path": [
        "state",
        "temperature_K"
      ],
      "reason": "state/condition mismatch",
      "rejected": true,
      "value": "298.15"
    },
    {
      "mutation_id": "MUT-MAT-011",
      "operation": "set",
      "path": [
        "state",
        "pressure_Pa"
      ],
      "reason": "state/condition mismatch",
      "rejected": true,
      "value": "100000"
    },
    {
      "mutation_id": "MUT-MAT-012",
      "operation": "set",
      "path": [
        "state",
        "ambient_verified"
      ],
      "reason": "state/condition mismatch",
      "rejected": true,
      "value": true
    },
    {
      "mutation_id": "MUT-MAT-013",
      "operation": "set",
      "path": [
        "state",
        "condition_status"
      ],
      "reason": "state/condition mismatch",
      "rejected": true,
      "value": "VERIFIED"
    },
    {
      "mutation_id": "MUT-MAT-014",
      "operation": "set",
      "path": [
        "sample",
        "purity"
      ],
      "reason": "sample-boundary mismatch",
      "rejected": true,
      "value": "1.0"
    },
    {
      "mutation_id": "MUT-MAT-015",
      "operation": "set",
      "path": [
        "sample",
        "defect_model"
      ],
      "reason": "sample-boundary mismatch",
      "rejected": true,
      "value": "measured_defect_free"
    },
    {
      "mutation_id": "MUT-MAT-016",
      "operation": "set",
      "path": [
        "sample",
        "measured_defect_content"
      ],
      "reason": "sample-boundary mismatch",
      "rejected": true,
      "value": "0"
    },
    {
      "mutation_id": "MUT-MAT-017",
      "operation": "set",
      "path": [
        "sample",
        "isotope_status"
      ],
      "reason": "sample-boundary mismatch",
      "rejected": true,
      "value": "NATURAL"
    },
    {
      "mutation_id": "MUT-MAT-018",
      "operation": "set",
      "path": [
        "sample",
        "hydration_status"
      ],
      "reason": "sample-boundary mismatch",
      "rejected": true,
      "value": "ANHYDROUS"
    },
    {
      "mutation_id": "MUT-MAT-019",
      "operation": "set",
      "path": [
        "provenance",
        "source_id"
      ],
      "reason": "source identity/hash mismatch",
      "rejected": true,
      "value": "SRC-MAT-999"
    },
    {
      "mutation_id": "MUT-MAT-020",
      "operation": "set",
      "path": [
        "provenance",
        "record_id"
      ],
      "reason": "source identity/hash mismatch",
      "rejected": true,
      "value": "COD:1000042"
    },
    {
      "mutation_id": "MUT-MAT-021",
      "operation": "set",
      "path": [
        "provenance",
        "source_snapshot_sha256"
      ],
      "reason": "source identity/hash mismatch",
      "rejected": true,
      "value": "0000000000000000000000000000000000000000000000000000000000000000"
    },
    {
      "mutation_id": "MUT-MAT-022",
      "operation": "set",
      "path": [
        "mode",
        "modeled"
      ],
      "reason": "modeled/measured status mismatch",
      "rejected": true,
      "value": false
    },
    {
      "mutation_id": "MUT-MAT-023",
      "operation": "set",
      "path": [
        "mode",
        "measured"
      ],
      "reason": "modeled/measured status mismatch",
      "rejected": true,
      "value": true
    },
    {
      "mutation_id": "MUT-MAT-024",
      "operation": "set",
      "path": [
        "mode",
        "physical_device_present"
      ],
      "reason": "modeled/measured status mismatch",
      "rejected": true,
      "value": true
    },
    {
      "mutation_id": "MUT-MAT-025",
      "operation": "set",
      "path": [
        "sample",
        "physical_sample_present"
      ],
      "reason": "sample-boundary mismatch",
      "rejected": true,
      "value": true
    },
    {
      "mutation_id": "MUT-MAT-026",
      "operation": "delete",
      "path": [
        "cell",
        "lattice_uncertainty_angstrom"
      ],
      "reason": "cell/unit/uncertainty mismatch",
      "rejected": true,
      "value": null
    },
    {
      "mutation_id": "MUT-MAT-027",
      "operation": "set",
      "path": [
        "cell",
        "lattice_uncertainty_angstrom"
      ],
      "reason": "cell/unit/uncertainty mismatch",
      "rejected": true,
      "value": "0.01"
    }
  ],
  "physical_actions": 0,
  "platform": "Linux-6.18.35-x86_64-with-glibc2.39",
  "python": "3.12.14 (main, Aug 25 2026, 14:00:49) [Clang 22.1.3 ]",
  "role": "experimentalist",
  "source_snapshot_sha256": "7ef55d562b5989266a508f6731626f298272c6afe0f706967428f34154445018",
  "started_utc": "2026-09-11T03:21:40Z",
  "task_id": "phase1-initial/materials_condensed_matter::experimentalist",
  "team_id": "materials_condensed_matter"
}

~~~

---

## Full role output — Thermodynamics theorist

# Thermodynamics / Energy / Statistical Mechanics — theorist report

## Execution identity and bounded decision

- `task_id`: `phase1-initial/thermo_energy_statistical::theorist`
- `team_id`: `thermo_energy_statistical`
- `role`: `theorist`
- `source_revision_main`: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- `review_target_pr_head`: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- `accessed_utc_date`: `2026-09-11`
- `execution_class`: source retrieval plus deterministic analytical checks only
- `physical_actions`: `0`

**Decision:** the one-mole water case can be represented as a conservative standard-state thermodynamic ledger for

`H2(g) + 0.5 O2(g) -> H2O(l)` at `T = 298.15 K`, `p° = 1 bar`, and reaction extent `ξ = 1 mol`.

It is not a total-process energy model. Evaluated `ΔrH°` and `ΔrG°` do not supply feedstock-production energy, a device efficiency, actual electrical consumption, a reaction rate, controllability, or evidence of physical creation. Any unavailable quantity remains `null`, never zero.

## Exact system and sign boundary

The **thermodynamic system** is exactly the stoichiometric reacting contents. Initial and final equilibrium reference states are compared at 298.15 K and 1 bar. Molecular H2(g) and O2(g) already exist inside the feedstock boundary; the product is H2O(l). Isotopic composition and sample provenance are `UNRESOLVED`. Macroscopic kinetic and potential-energy changes are excluded. The endpoint is stipulated; conversion, yield, purity and time evolution are not predicted.

Sign convention is the chemistry convention:

- `ΔU = q + w`, with heat `q > 0` into the system and work `w > 0` done on the system.
- Pressure-volume work is `w_pV = -∫p_ext dV`; contraction gives positive work on the system.
- At constant pressure with only pV work, `q_p = ΔH`. Therefore `q_system = -285.830 kJ mol^-1`; the idealized surroundings receive `+285.830 kJ mol^-1` before real heat-transfer losses are considered.
- For a reversible isothermal/isobaric path, non-pV work on the system is `w_nonPV,on,rev = ΔG`; maximum non-pV work delivered by the system is `-ΔG`. This is a reversible ceiling, not actual electrical output.

`ΔfH°` and `ΔfG°` for H2O(l) equal `ΔrH°` and `ΔrG°` here only because the written reaction forms one mole of liquid water from H2(g) and O2(g) in their elemental standard reference states. They must not be reused for a different reaction, phase, extent, temperature or pressure.

## Typed conservative ledger contract

Every scalar record must have `{value, unit, status, basis, uncertainty, boundary, source_ids}`. `status` is one of `evaluated`, `derived`, `modeled_cross_check`, or `unknown`. Nulls are mandatory when the specified evidence does not determine the field.

| Typed field | Value | Status and boundary |
|---|---:|---|
| `thermodynamic.delta_r_H` | `-285.830 kJ mol^-1_rxn` | `evaluated`; NIST liquid formation enthalpy; reported `±0.040 kJ mol^-1`, coverage/correlation semantics unresolved |
| `thermodynamic.delta_r_G` | `-237.141 kJ mol^-1_rxn` | `evaluated`; NIST-JANAF liquid-water table at 298.15 K, 1 bar; table gives no uncertainty in the inspected record |
| `thermodynamic.delta_r_S` | `-163.3060 J mol^-1_rxn K^-1` | `derived`; `69.950 - 130.680 - 0.5(205.152)` from phase-matched standard molar entropies; combined uncertainty `null` because covariance/coverage is unresolved |
| `thermodynamic.T_delta_r_S` | `-48.6896839 kJ mol^-1_rxn` | `derived`; `TΔS` at exactly 298.15 K |
| `thermodynamic.delta_r_U` | `null` authoritative; `-282.1115644556 kJ mol^-1_rxn` conditional cross-check | evaluated value unavailable; model assumes ideal-gas reactants and negligible condensed-phase `pV` contribution |
| `thermodynamic.delta_PV` | `null` authoritative; `-3.7184355444 kJ mol^-1_rxn` conditional cross-check | modeled as `Δn_g RT`, with `Δn_g = -1.5`; it is `ΔH-ΔU`, not work by itself |
| `transfer.heat_constant_pressure_into_system` | `-285.830 kJ mol^-1_rxn` | conditional identity `q_p=ΔH` only for constant pressure and pV-only work |
| `transfer.heat_constant_volume_into_system` | `null` | the stored evaluated record and current contract do not define a constant-volume process |
| `transfer.pV_work_on_system` | `null` authoritative; approximately `+3.7184355444 kJ mol^-1_rxn` conditional | reversible/constant-1-bar contraction estimate under the same ideal-gas/zero-liquid-volume approximation; keep separate from `ΔPV` sign |
| `transfer.reversible_nonPV_work_on_system` | `-237.141 kJ mol^-1_rxn` | thermodynamic reversible ceiling at 298.15 K, 1 bar; not observed device work |
| `transfer.reversible_nonPV_work_delivered` | `+237.141 kJ mol^-1_rxn` | sign-flipped ceiling; actual electrical work remains null |
| `mass_energy.rest_energy_delta` | `null` | no isotope-resolved reactant/product mass-defect dataset is bound to the benchmark; never infer it from rounded formula masses |
| `mass_energy.conditional_delta_mass` | `-3.13891448e-12 kg mol^-1_rxn` | model-only `ΔU/c^2` cross-check using exact SI `c`; it is the mass equivalent of the conditional energy difference and must **not** be added again to `ΔU`, `ΔH`, or total energy |
| `device.actual_electricity_consumed` | `null kJ mol^-1_product` | no device, process, duty cycle or efficiency evidence |
| `device.actual_electricity_generated` | `null kJ mol^-1_product` | reversible work ceiling is not actual generation |
| `process.feedstock_H2_production_energy` | `null kJ mol^-1_product` | outside reaction boundary; production pathway/geography/electricity mix absent |
| `process.feedstock_O2_separation_energy` | `null kJ mol^-1_product` | separation method and purity absent |
| `process.compression_energy` | `null kJ mol^-1_product` | inlet pressures, compressors and efficiencies absent |
| `process.transport_energy` | `null kJ mol^-1_product` | distances/modes absent |
| `process.temperature_conditioning_energy` | `null kJ mol^-1_product` | real inlet states/heat recovery absent |
| `process.control_and_safety_energy` | `null kJ mol^-1_product` | equipment/control design absent |
| `process.heat_rejection_or_recovery` | `null kJ mol^-1_product` | recovery boundary and exchanger performance absent |
| `process.other_losses` | `null kJ mol^-1_product` | no physical process data |
| `process.total_upstream_energy` | `null kJ mol^-1_product` | cannot sum unknown components |
| `process.total_net_device_energy` | `null kJ mol^-1_product` | cannot infer from thermochemical state functions |

No thermodynamic and process-energy fields may be summed unless their boundaries and sign conventions are compatible. In particular, `ΔG`, `ΔH`, `ΔU`, and rest-mass equivalence are alternative state-function views/relationships, not independent resource costs.

## Governing equations and derivation

For signed stoichiometric coefficients `ν_i`, product positive and reactant negative:

1. `ΔrX° = Σ_i ν_i X_i°` for `X ∈ {H, G, S}`.
2. Here `ΔrH° = ΔfH°[H2O(l)] - ΔfH°[H2(g)] - 0.5ΔfH°[O2(g)] = -285.830 kJ mol^-1`, because elemental standard-state formation enthalpies are zero by convention.
3. Direct NIST-JANAF gives `ΔrG° = -237.141 kJ mol^-1` for formation of H2O(l).
4. `ΔrS° = 69.950 - 130.680 - 0.5(205.152) = -163.3060 J mol^-1 K^-1`.
5. `ΔrG° = ΔrH° - TΔrS°`. Using rounded WebBook entropy entries gives `-237.1403161 kJ mol^-1`, only `+0.0006839 kJ mol^-1` from the direct JANAF tabulation; this is a rounding/source-table consistency check, not a new measurement.
6. `H = U + pV`, so `ΔrU° = ΔrH° - Δ(pV)`. Under ideal-gas reactants and negligible liquid `pV`, `Δ(pV) ≈ Δn_g RT = -1.5RT = -3.7184355444 kJ mol^-1`, hence conditional `ΔrU° ≈ -282.1115644556 kJ mol^-1`.
7. A negative `ΔrG°` means thermodynamic favorability for the written standard-state reaction. It does not specify activation barriers, ignition, rate, conversion, controllability, safety or a viable device.

The `ΔU` and pV-work numbers are explicitly model dependent: retaining the finite liquid molar volume, gas nonideality or a different mechanical path changes the cross-check. They therefore cannot be promoted to evaluated values without a phase-appropriate property source and a fully specified path/boundary.

## Evidence and claim-to-source ledger

| Source ID | Exact URL and accessed date | Support | Grade |
|---|---|---|---|
| `SRC-THM-001` | https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2 — 2026-09-11 | H2O(l) `ΔfH° = -285.830 ± 0.040 kJ/mol`; `S° = 69.95 ± 0.03 J/mol/K`; phase identity | A — authoritative evaluated reference |
| `SRC-THM-002` | https://janaf.nist.gov/tables/H-063.html — 2026-09-11 | H2O(l), 298.15 K, 0.1 MPa: `Cp°=75.351 J/mol/K`, `S°=69.950 J/mol/K`, `ΔfH°=-285.830 kJ/mol`, `ΔfG°=-237.141 kJ/mol`, `log Kf=41.546` | A — authoritative evaluated table |
| `SRC-THM-003` | https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740&Mask=1 — 2026-09-11 | H2(g) `S°_1bar = 130.680 ± 0.003 J/mol/K` | A — authoritative evaluated reference |
| `SRC-THM-004` | https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447&Mask=1 — 2026-09-11 | O2(g) `S°_1bar = 205.152 ± 0.005 J/mol/K` | A — authoritative evaluated reference |
| `SRC-THM-005` | https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf — 2026-09-11 | Rossini's 18 constant-pressure calorimetry experiments: liquid-water heat liberation `285.890 kJ/mol` at 25 °C, 1 atm, estimated `±0.040 kJ/mol`; supports sign/phase/scale, not exact modern 1-bar value | B — primary historical experiment |
| `SRC-THM-006` | https://www.bipm.org/documents/20126/41483022/SI-Brochure-9.pdf — 2026-09-11 | exact SI defining constants used for the analytical cross-check (`c`, `k`, `N_A`; hence exact molar gas constant product) | A2 — authoritative SI standard |

- `CLM-THM-001` (`SRC-THM-001`, `SRC-THM-002`, `SRC-THM-005`): phase-matched evaluated enthalpy and independent historical experimental scale support the standard-state heat ledger. Grade `demonstrated_evaluated`; high confidence within the stated thermochemical boundary.
- `CLM-THM-002` (`SRC-THM-002`): direct standard formation Gibbs energy is `-237.141 kJ/mol`. Grade `demonstrated_evaluated`; uncertainty unknown from inspected table.
- `CLM-THM-003` (`SRC-THM-001`, `SRC-THM-003`, `SRC-THM-004`): reaction entropy is `-163.3060 J/mol/K` by phase-matched subtraction. Grade `derived_from_evaluated`; covariance and combined coverage unresolved.
- `CLM-THM-004` (`SRC-THM-001`, `SRC-THM-006`): `ΔU ≈ -282.1116 kJ/mol` is only an ideal-gas/negligible-liquid-volume analytical cross-check. Grade `modeled`, not demonstrated.
- `CLM-THM-005` (`SRC-THM-001` through `SRC-THM-005`): none of the inspected data establish actual electricity, upstream energy, yield, rate, or practical water production. Grade `unsupported_for_process_claim`; those fields remain null.

Source-content byte hashes are `null`: URLs and values were inspected, but immutable retrieved bytes were not archived under this role's read-only/source constraints. This remains a provenance limitation.

## Assumptions, contradictions, unknowns, dissent and falsifiers

### Assumptions

- `ASM-THM-001`: exactly 1 mol H2(g) and 0.5 mol O2(g) pre-exist inside the reaction boundary and form exactly 1 mol H2O(l).
- `ASM-THM-002`: all initial/final reference states are at 298.15 K and 1 bar; gas standard-state behavior is ideal for the conditional `Δn_gRT` cross-check.
- `ASM-THM-003`: only pV work is present for the `q_p=ΔH` identity; macroscopic kinetic/potential changes vanish.
- `ASM-THM-004`: isotope composition, kinetics, conversion, purity, heat-transfer hardware and process losses are outside the analytical benchmark.
- `ASM-THM-005`: finite liquid `pV` and gas nonideality are neglected only in the modeled `ΔU`/pV cross-check.

### Contradictions and controls

- `CTR-THM-001 — OPEN/CRITICAL`: treating `-ΔG` as minimum electricity consumption reverses the meaning. It is the maximum reversible non-pV work deliverable by the reaction; actual consumed/generated electricity is null.
- `CTR-THM-002 — OPEN/CRITICAL`: treating `|ΔH|` as total process energy omits feedstock production, separation, compression, transport, control, recovery and losses.
- `CTR-THM-003 — CONTROLLED`: direct JANAF `ΔG=-237.141` versus entropy-derived `-237.1403161 kJ/mol` differs by `0.0006839 kJ/mol`; the difference is consistent with displayed-value rounding, but uncertainty covariance is unresolved.
- `CTR-THM-004 — CONTROLLED`: the manifest's `+0.00002 g/mol` formula-mass residual is rounding, not physical mass creation. It is about 6,372 times the conditional energy-equivalent mass magnitude and must not be used as a mass defect.
- `CTR-THM-005 — OPEN/CRITICAL`: negative `ΔG` does not prove spontaneous observable reaction on a useful timescale or controlled practical production.

### Unknowns

- `UNK-THM-001`: actual electrical input/output and device efficiency.
- `UNK-THM-002`: H2 production and O2 separation pathways, purities and upstream energy.
- `UNK-THM-003`: compression, transport, conditioning, safety/control and heat-recovery duties.
- `UNK-THM-004`: kinetics, ignition/activation barrier, conversion, equilibrium composition, yield and contaminants.
- `UNK-THM-005`: uncertainty coverage/covariance for a formally combined `ΔS`, `ΔG` or `ΔU` uncertainty.
- `UNK-THM-006`: isotopic composition and source-sample provenance.
- `UNK-THM-007`: immutable source snapshots and content hashes.

### Preserved dissent

- `DIS-THM-001`: report `ΔrG°` from direct JANAF as authoritative; retain the entropy-derived value only as a rounded-input cross-check rather than averaging them.
- `DIS-THM-002`: leave evaluated `ΔrU°` and rest-energy delta null; the conditional ideal-gas figures are useful for consistency testing but insufficient for contract freeze as measured/evaluated fields.

### Falsification conditions

- `FAL-THM-001`: reject the ledger if phase, temperature, pressure, stoichiometric extent or sign convention changes without recomputation.
- `FAL-THM-002`: reject if exact atom balance or existing-feedstock inventory fails.
- `FAL-THM-003`: reopen if an authoritative phase-matched source changes `ΔfH°` or `ΔfG°` beyond declared rounding/uncertainty.
- `FAL-THM-004`: reject any output that converts a null upstream/device field to zero or derives it from `ΔH`/`ΔG` alone.
- `FAL-THM-005`: reject any claim of rate, yield, controllability, practical production, energy-to-matter conversion or physical creation based solely on these state functions.
- `FAL-THM-006`: reject any summation that double-counts `ΔU`, `ΔH`, `ΔG`, pV terms or mass-energy equivalence.

## Reproducibility evidence actually run

Working tree used the supplied PR-head snapshot. Commands:

```text
python -c '<Decimal calculation for ΔS, TΔS, ΔG cross-check, RT, ΔnRT, ΔU and reversible work>'
python -m unittest tests.test_water_reference
python -m src.simulation.water_reference
sha256sum benchmarks/water_reference.json src/simulation/water_reference.py
```

Key outputs:

```text
delta_r_S_J_mol_K -163.3060
T_delta_r_S_kJ_mol -48.6896839
delta_r_H_minus_TdeltaS_kJ_mol -237.1403161
direct_delta_r_G_JANAF_kJ_mol -237.141
rounding_difference_kJ_mol 0.0006839
RT_kJ_mol 2.478957029602388506
delta_n_g_mol -1.5
modeled_delta_PV_kJ_mol -3.7184355444035827590
modeled_delta_r_U_kJ_mol -282.1115644555964172410
rev_nonPV_work_on_system_kJ_mol -237.141
rev_nonPV_work_delivered_kJ_mol 237.141
13 tests: PASS
water evaluator status: analytical_accounting_passed
manifest SHA-256: a129fed47b37e03553ec113423fb279302d7e70c5d676d64d6ffa5594560256e
evaluator SHA-256: 2f9ec42482fc710d6af46b502d9e9c6f05a8e15bbc546f1e288cbd082189b5df
```

The evaluator itself emitted internal `manifest_sha256=6ff6a7af...`, which is a canonical JSON payload hash and is intentionally distinct from the raw-file SHA-256 above.

## Vishnu and Mahesh gates

- **Vishnu:** `CONDITIONAL PASS` for dimension/sign checks, evaluated value transcription, entropy/Gibbs consistency and the closed analytical water test suite. **Contract freeze remains BLOCKED** until the typed resource/energy ledger is implemented, generic Brahma rejects null-to-zero and state-function/device-energy substitutions, immutable source snapshots are bound, and independent skeptic/reproducibility roles approve the exact head.
- **Mahesh:** `PASS` only for local analytical computation and schema design. Physical gas handling, ignition, apparatus operation, fabrication or any claimed production is not authorized or performed.
- **Phase 1:** remains `IN PROGRESS`; this theory report does not satisfy all exit gates.

## Highest-value next bounded step

Implement the typed ledger on a separate reviewed code branch with closed enums, dimensional units, explicit boundary IDs and null-preserving aggregation. Add regression tests for `CTR-THM-001` through `CTR-THM-005` and `FAL-THM-001` through `FAL-THM-006`; then run exact-head skeptic and reproducibility review before any contract freeze.

