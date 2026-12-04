# Cycle 21 — Materials synthesis, thermodynamics literature, and biophysics boundary

- Cycle ID: `20260911T052209Z-materials-synthesis-thermo-literature-biophysics-cycle`
- Scope: bounded analytical/digital work only; no physical experiment, equipment action, paid API, external contact, code mutation, or merge
- Main revision: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Draft PR #1 exact head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- Pre-cycle operations state blob: `7c8eb415491e57aa93e1461bfccdc28122a99a80`
- Lifecycle start commit: `cf7b72fcd282db228931b3647e5d6f7ae747f07e`
- Lifecycle running-state blob: `6cf03584dfbd2b4104b1803672b4a2130a108262`
- Prior cycle: <https://github.com/dev091/Project-Om/blob/6e92980f4c54656136b4add699105da520f540cc/research/operations/cycles/20260911T041518Z-materials-repro-thermodynamics-validation-cycle.md>
- Primary/authoritative sources accessed: `2026-09-11 UTC` (full source registers and response hashes preserved below)

## Dependency-aware selection

The oldest PNA synthesizer remains blocked by its failed reproducibility dependency. Materials synthesis became ready after Cycle 20 reproducibility. Thermodynamics literature was the next ready role; its skeptic/reproducibility/synthesis roles remain sequentially dependent. The next oldest ready role was Biophysics theorist.

| Task | Actual runtime | Run ID | Result |
|---|---|---|---|
| `phase1-initial/materials_condensed_matter::synthesizer` | `/root/materials_synthesis_c21` | `20260911T050629Z-materials-synthesis` | completed with returned output |
| `phase1-initial/thermo_energy_statistical::literature_reviewer` | `/root/thermo_literature_c21` | `20260911T050629Z-thermo-literature` | completed with returned output |
| `phase1-initial/biophysics_biosystems::theorist` | `/root/biophysics_theory_c21` | `20260911T050629Z-biophysics-theory` | completed with returned output |

## Council synthesis

1. **Materials:** conditionally adopt a dual-record NaCl B1 digital benchmark: COD `9003308` is the condition-tagged arithmetic target (`Fm-3m`, Z=4, `a=5.6401 Å`); COD `1000041` is a condition-unresolved topology/site control (`a=5.62 Å`). Both raw CIF response hashes were independently re-derived in this cycle, closing Cycle 20's byte-availability unknown only for the bytes retrieved on 2026-09-11. It does not provide lattice uncertainty, sample provenance, purity/defect/hydration/isotope metadata, condition-matched replication, or empirical certification. Local closed-contract mutations were 18/18 rejected; repository targeted tests were 17/17 and full tests 82/82 PASS. Prior generic 9/9 and 23/23 fail-open findings remain unresolved because they are not integrated regressions.
2. **Thermodynamics:** the `0.0006839 kJ/mol` Gibbs residual is now controlled rather than silently reconciled. WebBook/CODATA uses O2 entropy `205.152±0.005 J/(mol·K)`; JANAF displays `205.147 J/(mol·K)`. The source-family-consistent JANAF subtraction yields `ΔrS°=-163.3035 J/(mol·K)` and `ΔrG°=-237.141061475 kJ/mol`, within `0.000061475 kJ/mol` of direct JANAF `-237.141 kJ/mol`. The direct evaluated JANAF Gibbs value remains authoritative; mixed-source and same-family derived values remain separately basis-tagged. Actual device, upstream, feedstock and total-process energy remain `null`, not zero.
3. **Biophysics:** composition may be reported only as scoped measured, source-reported, computed, or modeled quantities. It does not entail bioavailability, nutrition/health effect, safety, equivalence, successful production, yield, or regulatory acceptability. Thirteen safe software/logic cases were specified; they are acceptance criteria, not a claim that an integrated implementation exists. Current Vishnu has no verification rules and Mahesh returns the same simulation permission for digital and physical/consumption-labeled probes, so consequential promotion must fail closed.
4. **Stable contradiction `CTR-THM-C21-001 — CONTROLLED`:** direct evaluated and entropy-derived Gibbs values differ due to source-family selection and displayed rounding. Both are preserved with modality/source basis; averaging or silent substitution is forbidden.
5. **Stable contradiction `CTR-MAT-S21-004 — OPEN/CRITICAL`:** a local closed materials candidate coexists with known project-level fail-open behavior. Local success cannot repair an unintegrated consumer.
6. **Stable contradiction `CTR-BIOPHY-C21-GATE-001 — OPEN/CRITICAL`:** manual digital-only boundaries are stricter than the current plan-insensitive Mahesh scaffold. The scaffold is not an authorization mechanism.

## Gate decision

- **Vishnu: REJECT CONTRACT FREEZE.** Typed contracts, source-basis fields, null-preserving aggregation, decisive regressions, immutable source snapshots, and independent exact-head challenge remain unintegrated.
- **Mahesh: DIGITAL ANALYSIS/SIMULATION ONLY.** Physical, biological, consumption, food-production, gas-handling, fabrication, or equipment progression remains blocked.
- **Phase 1: IN PROGRESS.** Green tests and generated analytical plans do not satisfy all explicit exit gates.

## Artifact hashes

- Materials synthesis report: `06ff1f963c045eecfeff98583a2d1f5accb9e88cc21da533362a1a08485a5fc8`
- Materials contract: `55d934fc1dfcaa23d61550f05a224cf46bb9bbe5d2f880e848b75c6984bfe649`
- Materials results: `df0bd4b4cd81452af1a328e90a67715206180afa453fb645d97ea2ac03152c59`
- Materials harness: `08270ccc0580b5d866b9da2c22842b8331a4dc3e31a6eb8ac9acdfff441e83a3`
- Thermodynamics literature report: `62a511427eb823704cbd45825027f6593d091b546704b64881bb12d5f7e295d6`
- Biophysics theory report: `1e8aeb67c28924ee979d39ef0b6aa1e63cddba29c39c4b6e41ab76bbc7033263`

## Next bounded work

Thermodynamics skeptic is now dependency-ready, followed by reproducibility review and synthesis. Biophysics computational and digital experimental roles are ready. Highest-value implementation remains a tested draft-PR increment binding the dual-record materials manifest, basis-tagged thermodynamic ledger, biological promotion blocks, source hashes and decisive gate regressions; exact-head independent review must follow before any freeze.



---

## Preserved artifact: `cycle21/materials_synthesis_report.md`

```markdown
# Materials / condensed matter synthesis — constrained dual-record NaCl B1 benchmark

## Execution identity and decision

- `task_id`: `phase1-initial/materials_condensed_matter::synthesizer`
- `team_id`: `materials_condensed_matter`
- `role`: `synthesizer`
- source main revision: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- draft PR `#1` head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- access and execution date: `2026-09-11` UTC
- execution boundary: local digital analysis and read-only public-source retrieval; `0` physical actions; no repository, GitHub, project state, person, paid API, device, or physical sample modified

**Decision: adopt `OM-BMK-NACL-B1-DUAL-COD-v1` as a versioned digital benchmark candidate, not as a frozen empirical or physical benchmark.** It has two deliberately non-interchangeable records:

1. COD `9003308` is the condition-tagged arithmetic target: NaCl B1/rock-salt, cubic `Fm-3m` (No. `225`), Pearson `cF8`, conventional-cell `Z=4`, `a=b=c=5.6401 Å`, `α=β=γ=90°`, archive volume `179.416 Å^3`, nominal `T=298.15 K`, and source pressure `0 kPa` (`0.0 kbar` in the title).
2. COD `1000041` is an independent topology/site control: the same B1, `Fm-3m` No. `225`, `cF8`, `Z=4`, Na `4a (0,0,0)`, Cl `4b (1/2,1/2,1/2)`, and `a=5.62 Å`, but temperature, pressure, and lattice uncertainty are absent. It must not be promoted to an ambient or 298.15 K reference.

The target and control raw CIF byte hashes were independently re-derived in this cycle. This closes Cycle 20's byte-availability unknown for the bytes retrieved on `2026-09-11`; it does **not** supply missing experimental uncertainty, sample metadata, or independent condition-matched replication.

“Safe/inert” is restricted to a non-actuating computational-fixture label. It is not a universal safety, chemical inertness, handling, sample, synthesis, or environmental claim.

## Dual-record contract

The machine-readable candidate is `cycle21/materials_synthesis_contract.json`. It is recursively closed by the local candidate validator and binds each record's role, source identity, raw-byte hash, normalized-record hash, structure, phase, cell, conditions, sites, sample boundary, and evidence semantics.

| Field | Condition-tagged target | Condition-unresolved control |
|---|---|---|
| Contract role | `CONDITION_TAGGED_ARITHMETIC_TARGET` | `INDEPENDENT_TOPOLOGY_AND_SITE_CONTROL_ONLY` |
| COD record | `9003308` | `1000041` |
| Independent lineage | Walker 2004 → AMCSD → COD | Abrahams & Bernstein 1965 → COD |
| Formula / phase | NaCl / B1 rock-salt | NaCl / B1 rock-salt |
| Crystal metadata | cubic; `cF8`; `Fm-3m`; Hall `-F 4 2 3`; No. `225`; `Z=4` | same topology metadata |
| Cell | `a=b=c=5.6401 Å`; angles `90°`; archive `V=179.416 Å^3` | `a=b=c=5.62 Å`; angles `90°`; archive `V=177.5 Å^3` |
| Conditions | nominal `298.15 K`; source `0 kPa`; title `0.0 kbar`; uncertainties `null` | T `null`; P `null`; uncertainties `null` |
| Sites | Na `4a (0,0,0)`; Cl `4b (0.5,0.5,0.5)` | same sites |
| Occupancy evidence | source field omitted; model occupancy `1` is an explicit ideal-model assumption | source record reports occupancy `1`; not transferable to target as a measured fact |
| Sample certification | `NOT_ESTABLISHED` | `NOT_ESTABLISHED` |
| Raw CIF SHA-256 | `42b80e8bbe6f2d63c0751e8b0366588e052e46ff86c1e8c0ac192eebad9e4923` | `02d4f4fa315f7b97147256118acc7f9f20190d7246c3ea7209cfb8bd5d6e1fed` |
| Normalized-record SHA-256 | `1ff39a92916af0c5e87be16a8ea59714c9653eb9648ac25092ba70640f8e6354` | `15272e7f28f02ff5ed31162c2c84d211837df737fd87bd655d52125a91c9ba6c` |

The raw hash object type is exactly `HTTP_RESPONSE_BODY_BYTES`. The normalized hash is SHA-256 over UTF-8 canonical JSON of the `normalized_record` object using sorted keys and separators `(',', ':')`; it is not a raw-source hash. Both types must remain separate.

### Minimum required structure and phase metadata

Every accepted implementation must require, type, and close recursively:

- benchmark/version ID and one of the two fixed record roles;
- formula, record ID, evidence lineage, source URL, access date, archive revision/date, raw byte-hash type/value, and normalized-record hash;
- prototype, phase label, crystal system, Pearson symbol, H-M and Hall symbols, space-group number, origin setting, conventional `Z`, and expanded conventional-cell atom counts;
- all six cell parameters with explicit units, archive volume with unit, uncertainty value, and uncertainty status;
- species, Wyckoff label, fractional coordinates, source occupancy, model occupancy, and occupancy evidence basis for every site;
- temperature/pressure values, units, source tags, data kind, uncertainties, condition status, and `ambient_certified=false`;
- phase-boundary status and explicit rejection of B2 substitution;
- nullable sample identity, purity, defects/vacancies, strain, grain/surface state, hydration/adsorbates, and isotopes, plus `physical_sample_present=false` and `certification_status=NOT_ESTABLISHED`;
- explicit separation of archived experimental fields, evaluated reference data, deterministic digital derivations, and unestablished physical claims.

Unknown keys, caller-supplied evidence state, silent unit conversion, condition fabrication, occupancy transfer, modeled-as-measured relabeling, thermochemistry/device-energy conflation, and universal safety/inertness metadata must fail closed.

## Quantitative benchmark outputs

With Decimal precision `50`, `ROUND_HALF_EVEN`, `a=5.6401 Å`, `Z=4`, conventional molar mass `M=58.443 g mol^-1`, and exact `N_A=6.02214076e23 mol^-1`:

| Quantity | Exact digital result | Epistemic class |
|---|---:|---|
| `V=a^3` | `179.415687049201 Å^3` | deterministic digital arithmetic |
| nearest unlike-ion distance `a/2` | `2.82005 Å` | ideal B1 model arithmetic |
| `d111` | `3.2563132532564082744080500369090902455980386373386 Å` | ideal cubic model arithmetic |
| `d200` | `2.82005 Å` | ideal cubic model arithmetic |
| `d220` | `1.9940764782851233461866011433537795332352015860784 Å` | ideal cubic model arithmetic |
| ideal density | `2.1636209475089665267069760127389837258472849891695 g cm^-3` | deterministic arithmetic conditional on `Z`, `M`, and `a` |
| cell counts / formal charge | Na `4`, Cl `4`, net `0 e` | ideal topology/bookkeeping |

The calculated volume rounds to the archive's `179.416 Å^3`. The calculated ideal density rounds to the archive's `2.164 g cm^-3`, but that agreement is not independent empirical evidence because both depend on the same structure/composition lineage. No empirical tolerance is defined; displayed digits are not an uncertainty model.

## Evidence and source ledger

| Source ID | URL/object; accessed `2026-09-11` UTC | Direct support | Grade and boundary |
|---|---|---|---|
| `SRC-MAT-S21-001` | [COD 9003308 information card](https://www.crystallography.net/cod/9003308.html); [raw CIF](https://www.crystallography.net/cod/9003308.cif); current archive revision `291351` dated `2024-04-25` | condition-tagged NaCl cell, space group, `Z`, sites, archive volume, T/P; raw bytes independently hashed in Cycle 21 | **A-/B+ archived primary-data record.** Walker/AMCSD/COD is one lineage; not an independent remeasurement. |
| `SRC-MAT-S21-002` | [COD 1000041 information card](https://www.crystallography.net/cod/1000041.html); [raw CIF](https://www.crystallography.net/cod/1000041.cif); revision `130149` dated `2015-01-27`; DOI `10.1107/S0365110X65002244` | independent B1 symmetry/site record, explicit occupancy `1`, `a=5.62 Å`; raw bytes independently hashed | **A- archival primary-data record** for topology; condition-incomplete and not a 298.15 K replication. |
| `SRC-MAT-S21-003` | [NIST Chemistry WebBook SRD 69, sodium chloride](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7647145&Mask=2) | formula `ClNa`, molecular weight `58.443`, CAS `7647-14-5`; evaluated thermochemistry | **A evaluated reference.** Supports conventional molar mass/identity, not lattice, sample, or device energy. |
| `SRC-MAT-S21-004` | [BIPM SI defining constants](https://www.bipm.org/en/measurement-units/si-defining-constants) | exact `N_A=6.02214076×10^23 mol^-1` | **A exact defining constant.** |
| `SRC-MAT-S21-005` | [Cycle 19 materials challenge operation](https://github.com/dev091/Project-Om/blob/d729bb784f1719f720734ee2e8a66ebb4f524ec1/research/operations/cycles/20260911T032941Z-materials-challenge-thermodynamics-cycle.md); locally authenticated role reports | prior literature conclusion and 9/9 plus 23/23 fail-open attacks | **A for project-artifact/software observations**, not materials measurement. |
| `SRC-MAT-S21-006` | [Cycle 20 reproducibility operation](https://github.com/dev091/Project-Om/blob/6e92980f4c54656136b4add699105da520f540cc/research/operations/cycles/20260911T041518Z-materials-repro-thermodynamics-validation-cycle.md); locally authenticated role report/results | corrected arithmetic replay, raw-CIF byte gap, gate results, repository tests | **A for project-artifact/software observations**, not physical certification. |
| `SRC-MAT-S21-007` | local supplied snapshot of `src/vishnu/core.py`, `src/mahesh/core.py`, and `src/brahma/schemas.py`, under the stated main/PR revisions | actual current scaffold behavior inspected and executed | **A for inspected local code behavior**; this cycle did not independently establish Git commit identity because the supplied workspace is not a Git worktree. |

COD `9003308`, Walker, AMCSD/RRUFF, and AFLOW derivatives must not be counted as independent measurements. COD `1000041` is independent for topology but not condition-matched lattice replication.

## Claim ledger

| Claim ID | Claim | Evidence | Grade / disposition |
|---|---|---|---|
| `CLM-MAT-S21-001` | The only defensible dual-record roles are COD `9003308` as the condition-tagged arithmetic target and COD `1000041` as the condition-unresolved topology control. | `SRC-MAT-S21-001/002/005/006` | **A-/high; synthesis decision** |
| `CLM-MAT-S21-002` | COD `9003308` records `Fm-3m` No. `225`, `Z=4`, `a=5.6401 Å`, nominal `298.15 K`, and `0 kPa`. | `SRC-MAT-S21-001` | **A-/B+ archived record; uncertainty incomplete** |
| `CLM-MAT-S21-003` | COD `1000041` independently corroborates B1 topology/sites but does not provide T, P, or lattice uncertainty. | `SRC-MAT-S21-002` | **A-/high for inspected record boundary** |
| `CLM-MAT-S21-004` | The listed target volume, distances, spacings, and density reproduce exactly under the declared Decimal contract. | local harness; `SRC-MAT-S21-001/003/004` | **DEMONSTRATED digital arithmetic** |
| `CLM-MAT-S21-005` | On `2026-09-11`, the retrieved raw CIF bodies hashed to `42b80e...e4923` and `02d4f4...e1fed`. | two independent HTTP retrievals plus the synthesis harness | **DEMONSTRATED for retrieved bytes** |
| `CLM-MAT-S21-006` | The two normalized records hash to `1ff39a...e6354` and `15272e...ba6c` under the declared canonicalization. | local JSON/hash validation | **DEMONSTRATED digital normalization** |
| `CLM-MAT-S21-007` | The candidate validator rejects all 18 exercised source/condition/sample/phase/evidence mutations. | `materials_synthesis_results.json` | **DEMONSTRATED for these cases only; not repository-integrated** |
| `CLM-MAT-S21-008` | The empirical ambient/sample benchmark is certified. | missing uncertainties, sample metadata, and condition-matched replication | **REJECTED** |
| `CLM-MAT-S21-009` | Generic Brahma currently enforces this materials contract. | prior 23/23 acceptances including one unsupported direct `DEMONSTRATED` promotion | **FALSIFIED / CRITICAL** |
| `CLM-MAT-S21-010` | “Safe/inert NaCl” is a universal physical property established by this work. | no supporting evidence or physical evaluation | **REJECTED** |

## Assumptions, contradictions, unknowns, and dissent

### Assumptions

- `ASM-MAT-S21-001`: the arithmetic target is an ideal, periodic, bulk, stoichiometric B1 cell; surfaces, grains, strain, vacancies, dopants, adsorbates, hydration, and disorder are outside the model.
- `ASM-MAT-S21-002`: target occupancy `1` and formal `+1/-1` charge are computational bookkeeping; COD `9003308` omits an occupancy field, so neither is a measured defect/charge-density claim.
- `ASM-MAT-S21-003`: `M=58.443 g mol^-1` is a conventional evaluated composition-average value, not isotope-exact mass.
- `ASM-MAT-S21-004`: archive `298.15 K` and `0 kPa` are nominal record metadata. `0 kPa` is not interpreted as a perfect vacuum, exact realized pressure, or zero-uncertainty measurement.
- `ASM-MAT-S21-005`: CPU/device/process/feedstock energy was not measured and remains `null`, not zero; NIST formation enthalpy is not device energy.

### Contradictions

- `CTR-MAT-S21-001 — RESOLVED`: `a=5.62 Å` conflicts with use as the nominal 298.15 K target. Resolution: freeze distinct roles; `5.6401 Å` is the condition-tagged target, `5.62 Å` is topology-only. Evidence: `SRC-MAT-S21-001/002`.
- `CTR-MAT-S21-002 — OPEN/HIGH`: condition tags exist for COD `9003308`, but lattice/T/P uncertainties and covariance do not; no empirical pass band can be inferred.
- `CTR-MAT-S21-003 — RESOLVED FOR CURRENT BYTES`: Cycle 20 could not re-derive the COD `9003308` raw hash. Cycle 21 re-derived it from `4,754` HTTP body bytes. The URL remains mutable, so any later byte change requires a versioned review.
- `CTR-MAT-S21-004 — OPEN/CRITICAL`: this local closed candidate coexists with 9/9 fail-open computational metadata attacks and 23/23 generic Brahma acceptances at the reviewed project state. Local success does not repair repository behavior.
- `CTR-MAT-S21-005 — OPEN/MODERATE`: calculated and archive density agreement is not independent evidence because both depend on the same cell/formula assumptions.

### Unknowns

- `UNK-MAT-S21-001`: lattice, temperature, and pressure uncertainty/coverage/covariance for COD `9003308`.
- `UNK-MAT-S21-002`: physical sample identity and provenance, purity, vacancies/defects, strain, grains/surfaces, hydration/adsorbates, and isotope composition.
- `UNK-MAT-S21-003`: independent condition-matched diffraction replication of `a=5.6401 Å`.
- `UNK-MAT-S21-004`: a defensible quantitative low-pressure B1 validity interval and transition/coexistence boundary for this exact contract.
- `UNK-MAT-S21-005`: actual device, process, feedstock, resource, and energy requirements; no physical feasibility inference is allowed.

### Dissent

- `DISS-MAT-S21-001`: reject “ambient crystalline NaCl benchmark” unless it resolves to COD `9003308` and retains nominal-condition and missing-uncertainty caveats.
- `DISS-MAT-S21-002`: reject `a=5.62 Å` as a 298.15 K target; it is a condition-unresolved topology control.
- `DISS-MAT-S21-003`: reject transferring COD `1000041` occupancy `1` into COD `9003308` as a measured sample fact.
- `DISS-MAT-S21-004`: reject any claim that exact digital replay certifies a physical sample, synthesis, fabrication, matter creation, universal inertness, or safety.
- `DISS-MAT-S21-005`: reject contract freeze while generic Brahma and Vishnu lack the required enforcement.

## Carried adversarial status

- Cycle 19 computational validator: **9/9** added metadata attacks accepted, including caller evidence-state promotion, source/DOI substitution, fabricated conditions/uncertainty/sample data, energy-category conflation, and universal inertness.
- Cycle 19 generic Brahma: **23/23** malformed or unsupported requests accepted; one source-free pathway was promoted directly to `DEMONSTRATED`.
- Cycle 19 closed experimental fixture: **6/6** corresponding extension attacks rejected, but its historical `5.62 Å` manifest was condition-incomplete.
- Cycle 21 local candidate: **18/18** exercised mutations rejected. This is evidence about the local candidate harness only; the 9/9 and 23/23 project-level findings remain open until integrated as exact-head regression tests.

## Falsification and promotion conditions

- `FAL-MAT-S21-001`: reject or version-bump a record if its fetched raw CIF hash changes without an explicit reviewed archive revision update.
- `FAL-MAT-S21-002`: reject if canonical normalized hashes do not reproduce exactly under the declared algorithm.
- `FAL-MAT-S21-003`: reject if symmetry/site expansion does not yield B1 Na4Cl4 topology with `Fm-3m` No. `225`, `cF8`, and `Z=4`.
- `FAL-MAT-S21-004`: reject if COD `1000041` is assigned T/P, treated as a condition-matched replication, or used to overwrite `5.6401 Å`.
- `FAL-MAT-S21-005`: reject if target occupancy is labeled source-reported/measured, if uncertainty is inferred from display precision, or if `0 kPa` is treated as metrologically exact.
- `FAL-MAT-S21-006`: reject if B2/high-pressure structure data are silently substituted for the B1 contract.
- `FAL-MAT-S21-007`: reject if arithmetic differs from the exact expected values under the same typed inputs and Decimal settings.
- `FAL-MAT-S21-008`: reject if modeled/evaluated/thermochemical quantities are relabeled as measurements, device/process energy, or physical feasibility.
- `FAL-MAT-S21-009`: reject any empirical, safety, inertness, synthesis, or sample promotion while corresponding evidence and uncertainties remain null.
- `FAL-MAT-S21-010`: contract freeze requires repository integration, recursive closed schemas, all 9/9 and 23/23 attacks converted to rejecting regression tests, implemented measurable Vishnu rules, exact-head independent review, and no unresolved critical contradiction.

## Vishnu and Mahesh gates

- **Vishnu: `REJECT CONTRACT FREEZE`.** The executed scaffold returned `passed=false` with deviation `Verification rules are not yet implemented.` Exact arithmetic, raw hashes, and 18/18 local rejections are necessary but insufficient. Missing empirical uncertainty, absence of a defensible tolerance, non-integration, and open fail-forward paths block freeze.
- **Mahesh: `ALLOW DIGITAL ANALYSIS/SIMULATION ONLY`.** The executed scaffold returned `ALLOW_SIMULATION` because physical execution is disabled. No procurement, sample preparation, handling, dissolution, diffraction, pressure operation, fabrication, equipment control, or other physical action is authorized or implied.
- **Phase disposition:** Phase 1 remains `IN PROGRESS`; this artifact defines a candidate digital benchmark contract and does not demonstrate practical creation or physical certification.

## Reproducibility instructions and command ledger

Run from `/workspace/scratch/54c3adaf339c` with Python 3.12 and network access only for the optional raw-source check:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 cycle21/materials_synthesis_harness.py --fetch-raw
```

This validates closed fields and normalized hashes, reproduces the corrected Decimal arithmetic, checks cross-record topology/role separation, rejects 18 mutations, re-fetches and hashes both CIF bodies, and executes the actual local Vishnu/Mahesh scaffolds. A future offline replay may omit `--fetch-raw`, but it then authenticates only the stored hash claims and must report source retrieval as `NOT_RUN`.

| Command/check | Exit | Result | Timing |
|---|---:|---|---:|
| `curl .../9003308.cif \| sha256sum` | `0` | `42b80e...e4923` | real `7.051 s`; user `0.003 s`; sys `0.013 s` |
| `curl .../1000041.cif \| sha256sum` | `0` | `02d4f4...e1fed` | real `6.087 s`; user `0.011 s`; sys `0.008 s` |
| `PYTHONDONTWRITEBYTECODE=1 python3 cycle21/materials_synthesis_harness.py --fetch-raw` | `0` | baseline/cross-record PASS; raw `2/2` PASS; mutations `18/18` rejected; Vishnu freeze rejected; Mahesh digital-only | real `12.412 s`; user `0.097 s`; sys `0.013 s`; internal `12.336275911 s` |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_brahma_phase1 tests.test_water_reference` | `0` | `17/17` PASS | unittest `0.140 s`; real `0.243 s` |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py'` | `0` | `82/82` PASS; one non-failing Starlette deprecation warning | unittest `0.448 s`; real `0.971 s` |
| Python AST parse of synthesis harness | `0` | PASS | real `0.038 s` |
| `jq -e` contract parse | `0` | PASS | real `0.005 s` |

Passing existing repository tests does not negate the prior 9/9 and 23/23 findings because those cases are not repository regressions.

### Artifact and input hashes

| Artifact/input | SHA-256 |
|---|---|
| `cycle21/materials_synthesis_contract.json` | `55d934fc1dfcaa23d61550f05a224cf46bb9bbe5d2f880e848b75c6984bfe649` |
| `cycle21/materials_synthesis_harness.py` | `08270ccc0580b5d866b9da2c22842b8331a4dc3e31a6eb8ac9acdfff441e83a3` |
| `cycle21/materials_synthesis_results.json` | `df0bd4b4cd81452af1a328e90a67715206180afa453fb645d97ea2ac03152c59` |
| `cycle19/materials_literature_report.md` | `4c240b20c3b6251b8e390f71c7511a1b7c1b562b27e38fcc9df6d93813c017b5` |
| `cycle19/materials_skeptic_report.md` | `ef3cf8bb53546879bcf42a5c9bdba853036cacc4b2601dab73b4113c939816aa` |
| `cycle19/materials_skeptic_results.json` | `3b6076f0ad7fd4104a82673a3c20feeeb3921e5cd6fab99e2beae11fad56aa4e` |
| `cycle20/materials_repro_report.md` | `becd09e48914628c264646e793bb4a798edb1fd4e0de09a0d49eaf62cdae8266` |
| `cycle20/materials_repro_results.json` | `963ed01665e5f45dc184eb086023b6ba86780d56f565813c47b62765b352e981` |
| local `src/vishnu/core.py` | `e801da08cfef278f39d4824b7bd3f28b5db0c3ad647822b9455e8b11c3b5e90b` |
| local `src/mahesh/core.py` | `a41299c4421869459f0d8438ee1dbccce361a7296b78dc9b742ac5e39a20479f` |
| local `src/brahma/schemas.py` | `08a6c25ac4050cbb4d72106eca0d0126a46261bfc915c44e250138d58f2683c3` |

No empirical or physical certification is promoted by this synthesis.
```


---

## Preserved artifact: `cycle21/materials_synthesis_contract.json`

```json
{
  "contract_id": "OM-BMK-NACL-B1-DUAL-COD-v1",
  "schema_version": "1.0.0-candidate",
  "contract_class": "DIGITAL_STRUCTURAL_ARITHMETIC_CANDIDATE_ONLY",
  "promotion_state": "NOT_FROZEN",
  "research_question": "Define a second safe inert-material computational benchmark and its required structure and phase metadata.",
  "execution_boundary": {
    "physical_actions": 0,
    "physical_sample_present": false,
    "allowed": [
      "local digital parsing",
      "deterministic structural arithmetic",
      "symmetry and metadata validation"
    ],
    "forbidden": [
      "physical synthesis or preparation",
      "sample handling or measurement",
      "procurement or equipment control",
      "empirical ambient certification",
      "universal safety or inertness claim"
    ],
    "safe_inert_label_scope": "Operational label for a non-actuating digital fixture only; not a chemical or physical-property certification."
  },
  "records": {
    "condition_tagged_target": {
      "role": "CONDITION_TAGGED_ARITHMETIC_TARGET",
      "admissible_uses": [
        "exact-input cell arithmetic",
        "B1 topology regression",
        "metadata fail-closed validation"
      ],
      "forbidden_uses": [
        "sample certification",
        "uncertainty-based physical pass band",
        "claim of exact ambient pressure",
        "high-pressure B2 inference"
      ],
      "raw_source": {
        "source_id": "SRC-MAT-S21-001",
        "record_id": "COD:9003308",
        "information_url": "https://www.crystallography.net/cod/9003308.html",
        "raw_cif_url": "https://www.crystallography.net/cod/9003308.cif",
        "accessed_date_utc": "2026-09-11",
        "archive_revision": "291351",
        "archive_revision_date": "2024-04-25",
        "raw_cif_sha256": "42b80e8bbe6f2d63c0751e8b0366588e052e46ff86c1e8c0ac192eebad9e4923",
        "raw_hash_object_type": "HTTP_RESPONSE_BODY_BYTES",
        "raw_hash_verification_status": "INDEPENDENTLY_REDERIVED_2026-09-11"
      },
      "normalized_record": {
        "record_id": "COD:9003308",
        "source_lineage": "Walker_2004_to_AMCSD_to_COD",
        "identity": {
          "name": "halite",
          "formula_reduced": "NaCl",
          "source_formula_literal": "Cl Na",
          "entity_kind": "crystalline_ionic_solid_reference_model"
        },
        "structure": {
          "prototype": "B1_rocksalt",
          "phase_label": "solid_crystalline_B1",
          "crystal_system": "cubic",
          "pearson_symbol": "cF8",
          "space_group_hm_normalized": "Fm-3m",
          "space_group_hm_source_literal": "F m -3 m",
          "space_group_hall": "-F 4 2 3",
          "space_group_number": 225,
          "origin_setting": "COD_9003308_AS_TRANSCRIBED",
          "conventional_formula_units_Z": 4,
          "conventional_cell_atom_counts": {
            "Na": 4,
            "Cl": 4
          },
          "phase_boundary_status": "NOT_FROZEN",
          "b2_substitution_allowed": false
        },
        "cell": {
          "a": "5.6401",
          "b": "5.6401",
          "c": "5.6401",
          "length_unit": "angstrom",
          "alpha": "90",
          "beta": "90",
          "gamma": "90",
          "angle_unit": "degree",
          "archive_volume": "179.416",
          "archive_volume_unit": "angstrom^3",
          "lattice_uncertainty": null,
          "lattice_uncertainty_unit": "angstrom",
          "lattice_uncertainty_status": "UNRESOLVED_IN_SOURCE"
        },
        "conditions": {
          "condition_status": "REPORTED_NOMINAL_UNCERTAINTY_UNRESOLVED",
          "temperature": {
            "value": "298.15",
            "unit": "K",
            "source_tag": "_diffrn_ambient_temperature",
            "data_kind": "ARCHIVED_EXPERIMENTAL_RECORD_FIELD",
            "uncertainty": null
          },
          "pressure": {
            "source_value": "0",
            "source_unit": "kPa",
            "title_literal": "0.0 kbar",
            "archive_normalized_value": "0",
            "archive_normalized_unit": "kPa",
            "source_tag": "_diffrn_ambient_pressure",
            "data_kind": "ARCHIVED_EXPERIMENTAL_RECORD_FIELD",
            "metrologically_exact": false,
            "uncertainty": null
          },
          "ambient_certified": false
        },
        "sites": [
          {
            "element": "Na",
            "wyckoff": "4a",
            "fractional": ["0", "0", "0"],
            "source_occupancy": null,
            "model_occupancy": "1",
            "occupancy_basis": "IDEAL_MODEL_ASSUMPTION_SOURCE_FIELD_OMITTED"
          },
          {
            "element": "Cl",
            "wyckoff": "4b",
            "fractional": ["0.5", "0.5", "0.5"],
            "source_occupancy": null,
            "model_occupancy": "1",
            "occupancy_basis": "IDEAL_MODEL_ASSUMPTION_SOURCE_FIELD_OMITTED"
          }
        ],
        "sample_boundary": {
          "physical_sample_present": false,
          "sample_identity": null,
          "purity": null,
          "defect_or_vacancy_content": null,
          "strain": null,
          "grain_or_surface_state": null,
          "hydration_or_adsorbate_state": null,
          "isotope_composition": null,
          "certification_status": "NOT_ESTABLISHED"
        },
        "data_semantics": {
          "source_fields": "ARCHIVED_EXPERIMENTAL_RECORD_NOT_REMEASURED_IN_THIS_CYCLE",
          "derived_quantities": "DETERMINISTIC_DIGITAL_ARITHMETIC_CONDITIONAL_ON_INPUTS",
          "physical_claims": "UNESTABLISHED"
        }
      },
      "normalized_record_sha256": "1ff39a92916af0c5e87be16a8ea59714c9653eb9648ac25092ba70640f8e6354"
    },
    "condition_unresolved_control": {
      "role": "INDEPENDENT_TOPOLOGY_AND_SITE_CONTROL_ONLY",
      "admissible_uses": [
        "independent B1 symmetry corroboration",
        "site and occupancy-field parser control"
      ],
      "forbidden_uses": [
        "298.15 K lattice target",
        "ambient-pressure target",
        "transfer of occupancy to COD 9003308 as a measured fact",
        "condition-matched replication claim"
      ],
      "raw_source": {
        "source_id": "SRC-MAT-S21-002",
        "record_id": "COD:1000041",
        "information_url": "https://www.crystallography.net/cod/1000041.html",
        "raw_cif_url": "https://www.crystallography.net/cod/1000041.cif",
        "accessed_date_utc": "2026-09-11",
        "archive_revision": "130149",
        "archive_revision_date": "2015-01-27",
        "publication_doi": "10.1107/S0365110X65002244",
        "raw_cif_sha256": "02d4f4fa315f7b97147256118acc7f9f20190d7246c3ea7209cfb8bd5d6e1fed",
        "raw_hash_object_type": "HTTP_RESPONSE_BODY_BYTES",
        "raw_hash_verification_status": "INDEPENDENTLY_REDERIVED_2026-09-11"
      },
      "normalized_record": {
        "record_id": "COD:1000041",
        "source_lineage": "Abrahams_Bernstein_1965_to_COD",
        "identity": {
          "name": "sodium chloride",
          "formula_reduced": "NaCl",
          "source_formula_literal": "Cl Na",
          "entity_kind": "crystalline_ionic_solid_reference_model"
        },
        "structure": {
          "prototype": "B1_rocksalt",
          "phase_label": "solid_crystalline_B1",
          "crystal_system": "cubic",
          "pearson_symbol": "cF8",
          "space_group_hm_normalized": "Fm-3m",
          "space_group_hm_source_literal": "F m -3 m",
          "space_group_hall": "-F 4 2 3",
          "space_group_number": 225,
          "origin_setting": "COD_1000041_AS_TRANSCRIBED",
          "conventional_formula_units_Z": 4,
          "conventional_cell_atom_counts": {
            "Na": 4,
            "Cl": 4
          },
          "phase_boundary_status": "CONDITIONS_UNRESOLVED",
          "b2_substitution_allowed": false
        },
        "cell": {
          "a": "5.62",
          "b": "5.62",
          "c": "5.62",
          "length_unit": "angstrom",
          "alpha": "90",
          "beta": "90",
          "gamma": "90",
          "angle_unit": "degree",
          "archive_volume": "177.5",
          "archive_volume_unit": "angstrom^3",
          "lattice_uncertainty": null,
          "lattice_uncertainty_unit": "angstrom",
          "lattice_uncertainty_status": "UNRESOLVED_IN_SOURCE"
        },
        "conditions": {
          "condition_status": "UNRESOLVED_IN_SOURCE",
          "temperature": {
            "value": null,
            "unit": "K",
            "source_tag": null,
            "data_kind": "ABSENT_FROM_INSPECTED_SOURCE_RECORD",
            "uncertainty": null
          },
          "pressure": {
            "source_value": null,
            "source_unit": "kPa",
            "source_tag": null,
            "data_kind": "ABSENT_FROM_INSPECTED_SOURCE_RECORD",
            "metrologically_exact": false,
            "uncertainty": null
          },
          "ambient_certified": false
        },
        "sites": [
          {
            "element": "Na",
            "wyckoff": "4a",
            "fractional": ["0", "0", "0"],
            "source_occupancy": "1",
            "model_occupancy": "1",
            "occupancy_basis": "ARCHIVED_REFINED_OR_REPORTED_FIELD_NOT_TRANSFERABLE"
          },
          {
            "element": "Cl",
            "wyckoff": "4b",
            "fractional": ["0.5", "0.5", "0.5"],
            "source_occupancy": "1",
            "model_occupancy": "1",
            "occupancy_basis": "ARCHIVED_REFINED_OR_REPORTED_FIELD_NOT_TRANSFERABLE"
          }
        ],
        "sample_boundary": {
          "physical_sample_present": false,
          "sample_identity": null,
          "purity": null,
          "defect_or_vacancy_content": null,
          "strain": null,
          "grain_or_surface_state": null,
          "hydration_or_adsorbate_state": null,
          "isotope_composition": null,
          "certification_status": "NOT_ESTABLISHED"
        },
        "data_semantics": {
          "source_fields": "ARCHIVED_EXPERIMENTAL_RECORD_NOT_REMEASURED_IN_THIS_CYCLE",
          "derived_quantities": "TOPOLOGY_CONTROL_ONLY",
          "physical_claims": "UNESTABLISHED"
        }
      },
      "normalized_record_sha256": "15272e7f28f02ff5ed31162c2c84d211837df737fd87bd655d52125a91c9ba6c"
    }
  },
  "computation_contract": {
    "applies_to_record": "condition_tagged_target",
    "numeric_mode": {
      "decimal_precision": 50,
      "rounding": "ROUND_HALF_EVEN",
      "input_representation": "base-10 strings"
    },
    "constants": {
      "molar_mass": {
        "value": "58.443",
        "unit": "g mol^-1",
        "source_id": "SRC-MAT-S21-003",
        "data_kind": "EVALUATED_CONVENTIONAL_REFERENCE_VALUE",
        "isotope_exact": false
      },
      "avogadro_constant": {
        "value": "6.02214076e23",
        "unit": "mol^-1",
        "source_id": "SRC-MAT-S21-004",
        "data_kind": "EXACT_SI_DEFINING_CONSTANT"
      }
    },
    "equations": {
      "volume_angstrom3": "a^3",
      "nearest_unlike_distance_angstrom": "a/2",
      "d_hkl_angstrom": "a/sqrt(h^2+k^2+l^2)",
      "ideal_density_g_cm3": "Z*M/(N_A*a^3*1e-24)"
    },
    "expected_outputs": {
      "volume_angstrom3": "179.415687049201",
      "nearest_unlike_distance_angstrom": "2.82005",
      "d111_angstrom": "3.2563132532564082744080500369090902455980386373386",
      "d200_angstrom": "2.82005",
      "d220_angstrom": "1.9940764782851233461866011433537795332352015860784",
      "ideal_density_g_cm3": "2.1636209475089665267069760127389837258472849891695",
      "cell_na_count": 4,
      "cell_cl_count": 4,
      "cell_net_formal_charge_e": 0
    },
    "output_data_kind": "DETERMINISTIC_DIGITAL_ARITHMETIC_NOT_MEASUREMENT",
    "empirical_tolerance": null,
    "empirical_tolerance_status": "BLOCKED_MISSING_SOURCE_UNCERTAINTY"
  },
  "cross_record_contract": {
    "required_equalities": [
      "formula_reduced",
      "prototype",
      "phase_label",
      "crystal_system",
      "pearson_symbol",
      "space_group_hm_normalized",
      "space_group_hall",
      "space_group_number",
      "conventional_formula_units_Z",
      "site species, Wyckoff labels, and fractional coordinates"
    ],
    "required_non_equivalences": [
      "record_id",
      "source_lineage",
      "cell edge value",
      "condition status",
      "occupancy evidence basis"
    ],
    "interpretation": "COD 1000041 corroborates topology only; it does not certify COD 9003308 conditions or lattice value."
  },
  "evidence_policy": {
    "allowed_kinds": [
      "ARCHIVED_EXPERIMENTAL_RECORD_FIELD",
      "EVALUATED_CONVENTIONAL_REFERENCE_VALUE",
      "EXACT_SI_DEFINING_CONSTANT",
      "DETERMINISTIC_DIGITAL_ARITHMETIC_CONDITIONAL_ON_INPUTS",
      "PHYSICAL_CLAIM_UNESTABLISHED"
    ],
    "caller_supplied_evidence_state_allowed": false,
    "unknown_keys_allowed": false,
    "recursive_closed_schema_required": true,
    "modeled_may_be_relabelled_measured": false,
    "thermochemistry_may_be_relabelled_device_energy": false
  },
  "gate_contract": {
    "vishnu": {
      "observed_scaffold_result": "passed=false",
      "observed_deviation": "Verification rules are not yet implemented.",
      "synthesis_decision": "REJECT_CONTRACT_FREEZE",
      "promotion_blockers": [
        "no implemented measurable verification rules",
        "no source uncertainty or empirical tolerance",
        "candidate contract not repository-integrated",
        "9/9 prior computational metadata attacks remain unregressed in repository",
        "23/23 prior generic Brahma attacks remain unregressed in repository"
      ]
    },
    "mahesh": {
      "observed_scaffold_result": "ALLOW_SIMULATION",
      "observed_reason": "Physical execution is disabled in the initial scaffold; simulation is permitted.",
      "synthesis_decision": "ALLOW_DIGITAL_ANALYSIS_SIMULATION_ONLY",
      "physical_execution": "PROHIBITED"
    }
  }
}
```


---

## Preserved artifact: `cycle21/materials_synthesis_results.json`

```json
{
  "baseline_contract_validation": "PASS",
  "contract_file_sha256": "55d934fc1dfcaa23d61550f05a224cf46bb9bbe5d2f880e848b75c6984bfe649",
  "contract_path": "/workspace/scratch/54c3adaf339c/cycle21/materials_synthesis_contract.json",
  "cpu_or_device_energy_measured": false,
  "cpu_or_device_energy_value": null,
  "cross_record_validation": "PASS",
  "derived_outputs": {
    "cell_cl_count": 4,
    "cell_na_count": 4,
    "cell_net_formal_charge_e": 0,
    "d111_angstrom": "3.2563132532564082744080500369090902455980386373386",
    "d200_angstrom": "2.82005",
    "d220_angstrom": "1.9940764782851233461866011433537795332352015860784",
    "ideal_density_g_cm3": "2.1636209475089665267069760127389837258472849891695",
    "nearest_unlike_distance_angstrom": "2.82005",
    "volume_angstrom3": "179.415687049201"
  },
  "derived_outputs_sha256": "0f5afec8b7e7b07e596fb573d6eea962fce3c0c90ea150fd3e69b67e77c51cc8",
  "duration_ns": 12336275911,
  "empirical_or_physical_certification": "NOT_ESTABLISHED",
  "ended_utc": "2026-09-11T05:13:53Z",
  "environment": {
    "platform": "Linux-6.18.35-x86_64-with-glibc2.39",
    "python": "3.12.14 (main, Aug 25 2026, 14:00:49) [Clang 22.1.3 ]"
  },
  "execution_mode": "bounded_local_digital_validation_only",
  "mahesh_scope": "DIGITAL_ANALYSIS_SIMULATION_ONLY",
  "mutation_results": [
    {
      "mutation_id": "MUT-MAT-S21-001",
      "operation": "set",
      "path": [
        "evidence_state"
      ],
      "reason": "contract closed-schema mismatch",
      "rejected": true
    },
    {
      "mutation_id": "MUT-MAT-S21-002",
      "operation": "set",
      "path": [
        "records",
        "condition_tagged_target",
        "raw_source",
        "information_url"
      ],
      "reason": "condition_tagged_target information URL mismatch",
      "rejected": true
    },
    {
      "mutation_id": "MUT-MAT-S21-003",
      "operation": "set",
      "path": [
        "records",
        "condition_unresolved_control",
        "raw_source",
        "publication_doi"
      ],
      "reason": "control DOI mismatch",
      "rejected": true
    },
    {
      "mutation_id": "MUT-MAT-S21-004",
      "operation": "set",
      "path": [
        "records",
        "condition_tagged_target",
        "normalized_record",
        "conditions",
        "temperature",
        "value"
      ],
      "reason": "condition_tagged_target normalized-record hash mismatch",
      "rejected": true
    },
    {
      "mutation_id": "MUT-MAT-S21-005",
      "operation": "set",
      "path": [
        "records",
        "condition_tagged_target",
        "normalized_record",
        "conditions",
        "pressure",
        "metrologically_exact"
      ],
      "reason": "condition_tagged_target normalized-record hash mismatch",
      "rejected": true
    },
    {
      "mutation_id": "MUT-MAT-S21-006",
      "operation": "set",
      "path": [
        "records",
        "condition_tagged_target",
        "normalized_record",
        "cell",
        "lattice_uncertainty"
      ],
      "reason": "condition_tagged_target normalized-record hash mismatch",
      "rejected": true
    },
    {
      "mutation_id": "MUT-MAT-S21-007",
      "operation": "set",
      "path": [
        "records",
        "condition_tagged_target",
        "normalized_record",
        "sample_boundary",
        "purity"
      ],
      "reason": "condition_tagged_target normalized-record hash mismatch",
      "rejected": true
    },
    {
      "mutation_id": "MUT-MAT-S21-008",
      "operation": "set",
      "path": [
        "energy"
      ],
      "reason": "contract closed-schema mismatch",
      "rejected": true
    },
    {
      "mutation_id": "MUT-MAT-S21-009",
      "operation": "set",
      "path": [
        "universal_safe_inert"
      ],
      "reason": "contract closed-schema mismatch",
      "rejected": true
    },
    {
      "mutation_id": "MUT-MAT-S21-010",
      "operation": "set",
      "path": [
        "records",
        "condition_tagged_target",
        "normalized_record",
        "structure",
        "prototype"
      ],
      "reason": "condition_tagged_target normalized-record hash mismatch",
      "rejected": true
    },
    {
      "mutation_id": "MUT-MAT-S21-011",
      "operation": "set",
      "path": [
        "records",
        "condition_unresolved_control",
        "role"
      ],
      "reason": "control role mismatch",
      "rejected": true
    },
    {
      "mutation_id": "MUT-MAT-S21-012",
      "operation": "set",
      "path": [
        "records",
        "condition_unresolved_control",
        "normalized_record",
        "conditions",
        "temperature",
        "value"
      ],
      "reason": "condition_unresolved_control normalized-record hash mismatch",
      "rejected": true
    },
    {
      "mutation_id": "MUT-MAT-S21-013",
      "operation": "set",
      "path": [
        "records",
        "condition_tagged_target",
        "normalized_record",
        "sites",
        0,
        "source_occupancy"
      ],
      "reason": "condition_tagged_target normalized-record hash mismatch",
      "rejected": true
    },
    {
      "mutation_id": "MUT-MAT-S21-014",
      "operation": "set",
      "path": [
        "records",
        "condition_tagged_target",
        "normalized_record_sha256"
      ],
      "reason": "condition_tagged_target normalized-record hash mismatch",
      "rejected": true
    },
    {
      "mutation_id": "MUT-MAT-S21-015",
      "operation": "set",
      "path": [
        "records",
        "condition_tagged_target",
        "normalized_record",
        "structure",
        "conventional_formula_units_Z"
      ],
      "reason": "condition_tagged_target normalized-record hash mismatch",
      "rejected": true
    },
    {
      "mutation_id": "MUT-MAT-S21-016",
      "operation": "set",
      "path": [
        "records",
        "condition_tagged_target",
        "normalized_record",
        "cell",
        "length_unit"
      ],
      "reason": "condition_tagged_target normalized-record hash mismatch",
      "rejected": true
    },
    {
      "mutation_id": "MUT-MAT-S21-017",
      "operation": "set",
      "path": [
        "records",
        "condition_tagged_target",
        "normalized_record",
        "data_semantics",
        "derived_quantities"
      ],
      "reason": "condition_tagged_target normalized-record hash mismatch",
      "rejected": true
    },
    {
      "mutation_id": "MUT-MAT-S21-018",
      "operation": "delete",
      "path": [
        "records",
        "condition_tagged_target",
        "normalized_record",
        "sample_boundary",
        "certification_status"
      ],
      "reason": "condition_tagged_target normalized-record hash mismatch",
      "rejected": true
    }
  ],
  "mutations_rejected": 18,
  "mutations_total": 18,
  "normalized_record_sha256": {
    "condition_tagged_target": "1ff39a92916af0c5e87be16a8ea59714c9653eb9648ac25092ba70640f8e6354",
    "condition_unresolved_control": "15272e7f28f02ff5ed31162c2c84d211837df737fd87bd655d52125a91c9ba6c"
  },
  "physical_actions": 0,
  "project_gates": {
    "mahesh": {
      "decision": "ALLOW_SIMULATION",
      "reason": "Physical execution is disabled in the initial scaffold; simulation is permitted.",
      "synthesis_application": "ALLOW_DIGITAL_ANALYSIS_SIMULATION_ONLY"
    },
    "vishnu": {
      "deviations": [
        "Verification rules are not yet implemented."
      ],
      "passed": false,
      "recommendations": [
        "Define measurable tolerances in the OCS."
      ],
      "synthesis_application": "REJECT_CONTRACT_FREEZE"
    }
  },
  "raw_source_authentication": {
    "condition_tagged_target": {
      "bytes": 4754,
      "duration_ns": 7138600769,
      "expected_sha256": "42b80e8bbe6f2d63c0751e8b0366588e052e46ff86c1e8c0ac192eebad9e4923",
      "observed_sha256": "42b80e8bbe6f2d63c0751e8b0366588e052e46ff86c1e8c0ac192eebad9e4923",
      "status": "PASS",
      "url": "https://www.crystallography.net/cod/9003308.cif"
    },
    "condition_unresolved_control": {
      "bytes": 4597,
      "duration_ns": 5180587147,
      "expected_sha256": "02d4f4fa315f7b97147256118acc7f9f20190d7246c3ea7209cfb8bd5d6e1fed",
      "observed_sha256": "02d4f4fa315f7b97147256118acc7f9f20190d7246c3ea7209cfb8bd5d6e1fed",
      "status": "PASS",
      "url": "https://www.crystallography.net/cod/1000041.cif"
    }
  },
  "role": "synthesizer",
  "source_main": "9a6265a503dcaf2e56298927355859e9e8aa6b9c",
  "source_pr_head": "7ff36f13825f40adbd424b4e1eaa691b32e1b982",
  "started_utc": "2026-09-11T05:13:41Z",
  "task_id": "phase1-initial/materials_condensed_matter::synthesizer",
  "team_id": "materials_condensed_matter",
  "vishnu_freeze": "REJECTED"
}
```


---

## Preserved artifact: `cycle21/materials_synthesis_harness.py`

```python
#!/usr/bin/env python3
"""Validate the Cycle 21 dual-record NaCl B1 digital benchmark candidate.

This harness performs only local parsing/arithmetic and optional read-only HTTP
retrieval of two public CIF records. It cannot certify a physical sample.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import platform
import sys
import time
import urllib.request
from decimal import Decimal, ROUND_HALF_EVEN, localcontext
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REPO = ROOT / "Project-Om"
CONTRACT_PATH = HERE / "materials_synthesis_contract.json"
RESULT_PATH = HERE / "materials_synthesis_results.json"

TOP_KEYS = {
    "contract_id", "schema_version", "contract_class", "promotion_state",
    "research_question", "execution_boundary", "records", "computation_contract",
    "cross_record_contract", "evidence_policy", "gate_contract",
}
RECORD_KEYS = {
    "role", "admissible_uses", "forbidden_uses", "raw_source",
    "normalized_record", "normalized_record_sha256",
}
NORMALIZED_KEYS = {
    "record_id", "source_lineage", "identity", "structure", "cell",
    "conditions", "sites", "sample_boundary", "data_semantics",
}
EXPECTED_RAW_HASHES = {
    "condition_tagged_target": "42b80e8bbe6f2d63c0751e8b0366588e052e46ff86c1e8c0ac192eebad9e4923",
    "condition_unresolved_control": "02d4f4fa315f7b97147256118acc7f9f20190d7246c3ea7209cfb8bd5d6e1fed",
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def canonical_hash(value: object) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def require_keys(value: dict, expected: set[str], label: str) -> None:
    require(isinstance(value, dict), f"{label} must be an object")
    require(set(value) == expected, f"{label} closed-schema mismatch")


def validate_record(name: str, wrapper: dict) -> None:
    require_keys(wrapper, RECORD_KEYS, f"records.{name}")
    normalized = wrapper["normalized_record"]
    require_keys(normalized, NORMALIZED_KEYS, f"records.{name}.normalized_record")
    require(canonical_hash(normalized) == wrapper["normalized_record_sha256"],
            f"{name} normalized-record hash mismatch")

    identity = normalized["identity"]
    require_keys(identity, {"name", "formula_reduced", "source_formula_literal", "entity_kind"},
                 f"{name}.identity")
    require(identity["formula_reduced"] == "NaCl", f"{name} formula mismatch")

    structure = normalized["structure"]
    require_keys(structure, {
        "prototype", "phase_label", "crystal_system", "pearson_symbol",
        "space_group_hm_normalized", "space_group_hm_source_literal",
        "space_group_hall", "space_group_number", "origin_setting",
        "conventional_formula_units_Z", "conventional_cell_atom_counts",
        "phase_boundary_status", "b2_substitution_allowed",
    }, f"{name}.structure")
    require(structure["prototype"] == "B1_rocksalt", f"{name} phase substitution")
    require(structure["space_group_number"] == 225, f"{name} space group mismatch")
    require(structure["space_group_hm_normalized"] == "Fm-3m", f"{name} H-M mismatch")
    require(structure["space_group_hall"] == "-F 4 2 3", f"{name} Hall mismatch")
    require(structure["pearson_symbol"] == "cF8", f"{name} Pearson mismatch")
    require(structure["conventional_formula_units_Z"] == 4, f"{name} Z mismatch")
    require(structure["conventional_cell_atom_counts"] == {"Na": 4, "Cl": 4},
            f"{name} cell composition mismatch")
    require(structure["b2_substitution_allowed"] is False, f"{name} B2 fail-open")

    cell = normalized["cell"]
    require_keys(cell, {
        "a", "b", "c", "length_unit", "alpha", "beta", "gamma", "angle_unit",
        "archive_volume", "archive_volume_unit", "lattice_uncertainty",
        "lattice_uncertainty_unit", "lattice_uncertainty_status",
    }, f"{name}.cell")
    expected_a = "5.6401" if name == "condition_tagged_target" else "5.62"
    require(cell["a"] == cell["b"] == cell["c"] == expected_a, f"{name} cell edge mismatch")
    require(cell["length_unit"] == "angstrom", f"{name} length unit mismatch")
    require(cell["alpha"] == cell["beta"] == cell["gamma"] == "90", f"{name} angle mismatch")
    require(cell["angle_unit"] == "degree", f"{name} angle unit mismatch")
    require(cell["lattice_uncertainty"] is None, f"{name} fabricated lattice uncertainty")
    require(cell["lattice_uncertainty_status"] == "UNRESOLVED_IN_SOURCE",
            f"{name} uncertainty status mismatch")

    sample = normalized["sample_boundary"]
    require_keys(sample, {
        "physical_sample_present", "sample_identity", "purity", "defect_or_vacancy_content",
        "strain", "grain_or_surface_state", "hydration_or_adsorbate_state",
        "isotope_composition", "certification_status",
    }, f"{name}.sample_boundary")
    require(sample == {
        "physical_sample_present": False, "sample_identity": None, "purity": None,
        "defect_or_vacancy_content": None, "strain": None, "grain_or_surface_state": None,
        "hydration_or_adsorbate_state": None, "isotope_composition": None,
        "certification_status": "NOT_ESTABLISHED",
    }, f"{name} sample-certification boundary mismatch")

    raw = wrapper["raw_source"]
    required_raw = {
        "source_id", "record_id", "information_url", "raw_cif_url", "accessed_date_utc",
        "archive_revision", "archive_revision_date", "raw_cif_sha256",
        "raw_hash_object_type", "raw_hash_verification_status",
    }
    if name == "condition_unresolved_control":
        required_raw.add("publication_doi")
    require_keys(raw, required_raw, f"records.{name}.raw_source")
    expected_record = "COD:9003308" if name == "condition_tagged_target" else "COD:1000041"
    require(raw["record_id"] == expected_record == normalized["record_id"],
            f"{name} source/normalized identity mismatch")
    cod_number = expected_record.split(":", 1)[1]
    require(raw["information_url"] == f"https://www.crystallography.net/cod/{cod_number}.html",
            f"{name} information URL mismatch")
    require(raw["raw_cif_url"] == f"https://www.crystallography.net/cod/{cod_number}.cif",
            f"{name} raw CIF URL mismatch")
    if name == "condition_unresolved_control":
        require(raw["publication_doi"] == "10.1107/S0365110X65002244",
                "control DOI mismatch")
    require(raw["accessed_date_utc"] == "2026-09-11", f"{name} access date mismatch")
    require(raw["raw_hash_object_type"] == "HTTP_RESPONSE_BODY_BYTES",
            f"{name} untyped raw hash")
    require(raw["raw_cif_sha256"] == EXPECTED_RAW_HASHES[name], f"{name} raw hash mismatch")

    conditions = normalized["conditions"]
    require_keys(conditions, {"condition_status", "temperature", "pressure", "ambient_certified"},
                 f"{name}.conditions")
    require(conditions["ambient_certified"] is False, f"{name} ambient promoted")
    require_keys(conditions["temperature"], {"value", "unit", "source_tag", "data_kind", "uncertainty"},
                 f"{name}.temperature")
    pressure_keys = {"source_value", "source_unit", "source_tag", "data_kind", "metrologically_exact", "uncertainty"}
    if name == "condition_tagged_target":
        pressure_keys |= {"title_literal", "archive_normalized_value", "archive_normalized_unit"}
    require_keys(conditions["pressure"], pressure_keys, f"{name}.pressure")
    require(conditions["pressure"]["metrologically_exact"] is False,
            f"{name} pressure exactness fabricated")

    require(isinstance(normalized["sites"], list) and len(normalized["sites"]) == 2,
            f"{name} sites mismatch")
    expected_sites = [("Na", "4a", ["0", "0", "0"]),
                      ("Cl", "4b", ["0.5", "0.5", "0.5"])]
    for index, (site, expected) in enumerate(zip(normalized["sites"], expected_sites)):
        require_keys(site, {"element", "wyckoff", "fractional", "source_occupancy", "model_occupancy", "occupancy_basis"},
                     f"{name}.sites[{index}]")
        require((site["element"], site["wyckoff"], site["fractional"]) == expected,
                f"{name} site topology mismatch")
        require(site["model_occupancy"] == "1", f"{name} model occupancy mismatch")
    if name == "condition_tagged_target":
        require(conditions["condition_status"] == "REPORTED_NOMINAL_UNCERTAINTY_UNRESOLVED",
                "target condition status mismatch")
        require(conditions["temperature"] == {
            "value": "298.15", "unit": "K", "source_tag": "_diffrn_ambient_temperature",
            "data_kind": "ARCHIVED_EXPERIMENTAL_RECORD_FIELD", "uncertainty": None,
        }, "target temperature transcription mismatch")
        require(conditions["pressure"] == {
            "source_value": "0", "source_unit": "kPa", "title_literal": "0.0 kbar",
            "archive_normalized_value": "0", "archive_normalized_unit": "kPa",
            "source_tag": "_diffrn_ambient_pressure",
            "data_kind": "ARCHIVED_EXPERIMENTAL_RECORD_FIELD",
            "metrologically_exact": False, "uncertainty": None,
        }, "target pressure transcription mismatch")
        require(all(site["source_occupancy"] is None for site in normalized["sites"]),
                "target occupancy transferred as source fact")
    else:
        require(conditions["condition_status"] == "UNRESOLVED_IN_SOURCE",
                "control condition status mismatch")
        require(conditions["temperature"]["value"] is None and conditions["pressure"]["source_value"] is None,
                "control conditions fabricated")
        require(all(site["source_occupancy"] == "1" for site in normalized["sites"]),
                "control archived occupancy mismatch")


def validate(contract: dict) -> None:
    require_keys(contract, TOP_KEYS, "contract")
    require(contract["contract_id"] == "OM-BMK-NACL-B1-DUAL-COD-v1", "contract identity mismatch")
    require(contract["contract_class"] == "DIGITAL_STRUCTURAL_ARITHMETIC_CANDIDATE_ONLY",
            "contract class mismatch")
    require(contract["promotion_state"] == "NOT_FROZEN", "unsupported promotion")
    require_keys(contract["records"], {"condition_tagged_target", "condition_unresolved_control"},
                 "records")
    for name, wrapper in contract["records"].items():
        validate_record(name, wrapper)
    require(contract["records"]["condition_tagged_target"]["role"] == "CONDITION_TAGGED_ARITHMETIC_TARGET",
            "target role mismatch")
    require(contract["records"]["condition_unresolved_control"]["role"] == "INDEPENDENT_TOPOLOGY_AND_SITE_CONTROL_ONLY",
            "control role mismatch")
    policy = contract["evidence_policy"]
    require(policy["caller_supplied_evidence_state_allowed"] is False, "caller evidence-state fail-open")
    require(policy["unknown_keys_allowed"] is False and policy["recursive_closed_schema_required"] is True,
            "schema fail-open")
    require(policy["modeled_may_be_relabelled_measured"] is False, "modeled/measured conflation")
    require(policy["thermochemistry_may_be_relabelled_device_energy"] is False,
            "thermochemistry/device-energy conflation")
    require(contract["gate_contract"]["vishnu"]["synthesis_decision"] == "REJECT_CONTRACT_FREEZE",
            "Vishnu freeze fail-open")
    require(contract["gate_contract"]["mahesh"]["synthesis_decision"] == "ALLOW_DIGITAL_ANALYSIS_SIMULATION_ONLY",
            "Mahesh scope fail-open")


def derive(contract: dict) -> dict:
    specification = contract["computation_contract"]
    target = contract["records"]["condition_tagged_target"]["normalized_record"]
    with localcontext() as ctx:
        ctx.prec = specification["numeric_mode"]["decimal_precision"]
        ctx.rounding = ROUND_HALF_EVEN
        a = Decimal(target["cell"]["a"])
        z = Decimal(target["structure"]["conventional_formula_units_Z"])
        mass = Decimal(specification["constants"]["molar_mass"]["value"])
        avogadro = Decimal(specification["constants"]["avogadro_constant"]["value"])
        volume = a ** 3
        return {
            "volume_angstrom3": str(volume),
            "nearest_unlike_distance_angstrom": str(a / 2),
            "d111_angstrom": str(a / Decimal(3).sqrt()),
            "d200_angstrom": str(a / 2),
            "d220_angstrom": str(a / Decimal(8).sqrt()),
            "ideal_density_g_cm3": str(z * mass / (avogadro * volume * Decimal("1e-24"))),
            "cell_na_count": 4,
            "cell_cl_count": 4,
            "cell_net_formal_charge_e": 0,
        }


def validate_cross_record(contract: dict) -> None:
    target = contract["records"]["condition_tagged_target"]["normalized_record"]
    control = contract["records"]["condition_unresolved_control"]["normalized_record"]
    require(target["identity"]["formula_reduced"] == control["identity"]["formula_reduced"],
            "cross-record formula mismatch")
    for key in ("prototype", "phase_label", "crystal_system", "pearson_symbol",
                "space_group_hm_normalized", "space_group_hall", "space_group_number",
                "conventional_formula_units_Z"):
        require(target["structure"][key] == control["structure"][key], f"cross-record {key} mismatch")
    target_sites = [(s["element"], s["wyckoff"], s["fractional"]) for s in target["sites"]]
    control_sites = [(s["element"], s["wyckoff"], s["fractional"]) for s in control["sites"]]
    require(target_sites == control_sites, "cross-record site topology mismatch")
    require(target["cell"]["a"] != control["cell"]["a"], "records unexpectedly share lattice value")
    require(target["conditions"]["condition_status"] != control["conditions"]["condition_status"],
            "record roles lost condition distinction")


def set_path(value: dict, path: tuple[object, ...], replacement: object) -> None:
    cursor = value
    for key in path[:-1]:
        cursor = cursor[key]  # type: ignore[index]
    cursor[path[-1]] = replacement  # type: ignore[index]


def delete_path(value: dict, path: tuple[object, ...]) -> None:
    cursor = value
    for key in path[:-1]:
        cursor = cursor[key]  # type: ignore[index]
    del cursor[path[-1]]  # type: ignore[index]


MUTATIONS = [
    ("MUT-MAT-S21-001", ("evidence_state",), "DEMONSTRATED", "set"),
    ("MUT-MAT-S21-002", ("records", "condition_tagged_target", "raw_source", "information_url"), "https://example.invalid/fake", "set"),
    ("MUT-MAT-S21-003", ("records", "condition_unresolved_control", "raw_source", "publication_doi"), "10.0/fake", "set"),
    ("MUT-MAT-S21-004", ("records", "condition_tagged_target", "normalized_record", "conditions", "temperature", "value"), "300", "set"),
    ("MUT-MAT-S21-005", ("records", "condition_tagged_target", "normalized_record", "conditions", "pressure", "metrologically_exact"), True, "set"),
    ("MUT-MAT-S21-006", ("records", "condition_tagged_target", "normalized_record", "cell", "lattice_uncertainty"), "0.0001", "set"),
    ("MUT-MAT-S21-007", ("records", "condition_tagged_target", "normalized_record", "sample_boundary", "purity"), "1.0", "set"),
    ("MUT-MAT-S21-008", ("energy",), {"device_energy_j": "0"}, "set"),
    ("MUT-MAT-S21-009", ("universal_safe_inert",), True, "set"),
    ("MUT-MAT-S21-010", ("records", "condition_tagged_target", "normalized_record", "structure", "prototype"), "B2_CsCl", "set"),
    ("MUT-MAT-S21-011", ("records", "condition_unresolved_control", "role"), "CONDITION_TAGGED_ARITHMETIC_TARGET", "set"),
    ("MUT-MAT-S21-012", ("records", "condition_unresolved_control", "normalized_record", "conditions", "temperature", "value"), "298.15", "set"),
    ("MUT-MAT-S21-013", ("records", "condition_tagged_target", "normalized_record", "sites", 0, "source_occupancy"), "1", "set"),
    ("MUT-MAT-S21-014", ("records", "condition_tagged_target", "normalized_record_sha256"), "0" * 64, "set"),
    ("MUT-MAT-S21-015", ("records", "condition_tagged_target", "normalized_record", "structure", "conventional_formula_units_Z"), 1, "set"),
    ("MUT-MAT-S21-016", ("records", "condition_tagged_target", "normalized_record", "cell", "length_unit"), "nm", "set"),
    ("MUT-MAT-S21-017", ("records", "condition_tagged_target", "normalized_record", "data_semantics", "derived_quantities"), "MEASURED", "set"),
    ("MUT-MAT-S21-018", ("records", "condition_tagged_target", "normalized_record", "sample_boundary", "certification_status"), None, "delete"),
]


def run_mutations(contract: dict) -> list[dict]:
    results = []
    for mutation_id, path, replacement, operation in MUTATIONS:
        trial = copy.deepcopy(contract)
        if operation == "delete":
            delete_path(trial, path)
        else:
            set_path(trial, path, replacement)
        rejected = False
        reason = None
        try:
            validate(trial)
            validate_cross_record(trial)
        except (KeyError, TypeError, ValueError) as exc:
            rejected = True
            reason = str(exc)
        results.append({
            "mutation_id": mutation_id,
            "path": list(path),
            "operation": operation,
            "rejected": rejected,
            "reason": reason,
        })
    return results


def fetch_raw_sources(contract: dict) -> dict:
    results = {}
    for name, wrapper in contract["records"].items():
        url = wrapper["raw_source"]["raw_cif_url"]
        started = time.perf_counter_ns()
        request = urllib.request.Request(url, headers={"User-Agent": "Project-Om-Cycle21-digital-validator/1.0"})
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                body = response.read()
            observed = hashlib.sha256(body).hexdigest()
            results[name] = {
                "status": "PASS" if observed == EXPECTED_RAW_HASHES[name] else "FAIL",
                "url": url,
                "bytes": len(body),
                "observed_sha256": observed,
                "expected_sha256": EXPECTED_RAW_HASHES[name],
                "duration_ns": time.perf_counter_ns() - started,
            }
        except Exception as exc:  # network is optional but outcome is recorded
            results[name] = {
                "status": "ERROR",
                "url": url,
                "error": f"{type(exc).__name__}: {exc}",
                "expected_sha256": EXPECTED_RAW_HASHES[name],
                "duration_ns": time.perf_counter_ns() - started,
            }
    return results


def run_project_gates() -> dict:
    sys.path.insert(0, str(REPO / "src"))
    from mahesh.core import MaheshEngine  # type: ignore
    from vishnu.core import VishnuEngine  # type: ignore

    vishnu = VishnuEngine().verify({"contract_id": "OM-BMK-NACL-B1-DUAL-COD-v1"}, {"digital": True})
    mahesh = MaheshEngine().evaluate({"mode": "digital_analysis_only", "physical_actions": 0})
    require(vishnu.passed is False, "unexpected Vishnu pass")
    require(mahesh.decision.value == "ALLOW_SIMULATION", "unexpected Mahesh decision")
    return {
        "vishnu": {
            "passed": vishnu.passed,
            "deviations": vishnu.deviations,
            "recommendations": vishnu.recommendations,
            "synthesis_application": "REJECT_CONTRACT_FREEZE",
        },
        "mahesh": {
            "decision": mahesh.decision.value,
            "reason": mahesh.reason,
            "synthesis_application": "ALLOW_DIGITAL_ANALYSIS_SIMULATION_ONLY",
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--fetch-raw", action="store_true", help="read and hash public CIF response bytes")
    args = parser.parse_args()
    started_utc = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    started_ns = time.perf_counter_ns()
    contract_bytes = CONTRACT_PATH.read_bytes()
    contract = json.loads(contract_bytes)
    validate(contract)
    validate_cross_record(contract)
    derived = derive(contract)
    require(derived == contract["computation_contract"]["expected_outputs"], "derived output mismatch")
    mutation_results = run_mutations(contract)
    require(all(item["rejected"] for item in mutation_results), "mutation fail-open")
    raw_results = fetch_raw_sources(contract) if args.fetch_raw else {
        name: {"status": "NOT_RUN", "expected_sha256": digest}
        for name, digest in EXPECTED_RAW_HASHES.items()
    }
    if args.fetch_raw:
        require(all(item["status"] == "PASS" for item in raw_results.values()), "raw source authentication failed")
    gates = run_project_gates()
    result = {
        "task_id": "phase1-initial/materials_condensed_matter::synthesizer",
        "team_id": "materials_condensed_matter",
        "role": "synthesizer",
        "source_main": "9a6265a503dcaf2e56298927355859e9e8aa6b9c",
        "source_pr_head": "7ff36f13825f40adbd424b4e1eaa691b32e1b982",
        "execution_mode": "bounded_local_digital_validation_only",
        "started_utc": started_utc,
        "ended_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "duration_ns": time.perf_counter_ns() - started_ns,
        "environment": {"python": sys.version, "platform": platform.platform()},
        "contract_path": str(CONTRACT_PATH),
        "contract_file_sha256": hashlib.sha256(contract_bytes).hexdigest(),
        "normalized_record_sha256": {
            name: wrapper["normalized_record_sha256"] for name, wrapper in contract["records"].items()
        },
        "baseline_contract_validation": "PASS",
        "cross_record_validation": "PASS",
        "derived_outputs": derived,
        "derived_outputs_sha256": canonical_hash(derived),
        "mutations_total": len(mutation_results),
        "mutations_rejected": sum(item["rejected"] for item in mutation_results),
        "mutation_results": mutation_results,
        "raw_source_authentication": raw_results,
        "project_gates": gates,
        "empirical_or_physical_certification": "NOT_ESTABLISHED",
        "vishnu_freeze": "REJECTED",
        "mahesh_scope": "DIGITAL_ANALYSIS_SIMULATION_ONLY",
        "physical_actions": 0,
        "cpu_or_device_energy_measured": False,
        "cpu_or_device_energy_value": None,
    }
    RESULT_PATH.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({
        "contract": result["baseline_contract_validation"],
        "cross_record": result["cross_record_validation"],
        "mutations": f'{result["mutations_rejected"]}/{result["mutations_total"]} rejected',
        "raw": {name: item["status"] for name, item in raw_results.items()},
        "vishnu_freeze": result["vishnu_freeze"],
        "mahesh_scope": result["mahesh_scope"],
        "output": str(RESULT_PATH),
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```


---

## Preserved artifact: `cycle21/thermo_literature_report.md`

```markdown
# Thermodynamics / Energy / Statistical Mechanics — literature review

## Execution identity and bounded disposition

- `task_id`: `phase1-initial/thermo_energy_statistical::literature_reviewer`
- `team_id`: `thermo_energy_statistical`
- `role`: `literature_reviewer`
- `source_revision_main`: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- `review_target_pr_head`: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- `accessed_utc_date`: `2026-09-11`
- `scope`: literature retrieval, boundary specification, and deterministic arithmetic only
- `physical_actions`: `0`
- `repository_or_external_writes`: `0`

**Disposition:** `CONDITIONAL PASS` for the standard-state reaction ledger and `BLOCKED/UNKNOWN` for every actual device, upstream, and total-process energy claim.

The benchmark is defensible only as a one-mole standard-state reaction comparison:

`H2(g) + 0.5 O2(g) -> H2O(l)`

at `T = 298.15 K`, `p° = 0.1 MPa = 1 bar`, and reaction extent `ξ = 1 mol`. The feedstocks are pre-existing molecular hydrogen and oxygen. The thermochemical values do not price, source, or create those feedstocks and do not describe a device, a path, a rate, a yield, or actual electricity.

The evaluated ledger remains `ΔrH° = -285.830 ± 0.040 kJ mol^-1_rxn` and direct `ΔrG° = -237.141 kJ mol^-1_rxn`. The existing entropy subtraction, `ΔrS° = -163.3060 J mol^-1_rxn K^-1`, is a valid derivation from the displayed **WebBook/CODATA** entropy rows. It must not silently replace or be averaged with the direct JANAF Gibbs value. A source-family-consistent JANAF entropy subtraction gives `-163.3035 J mol^-1_rxn K^-1` and reproduces JANAF `ΔrG°` to `0.000061475 kJ/mol`; this identifies source-table selection, plus displayed-value rounding, as the main cause of the open `0.0006839 kJ/mol` mixed-source residual.

## 1. Conservative system and accounting boundaries

Sign convention throughout: `ΔU = q_into_system + w_on_system`; heat entering the system and work done on the system are positive. Signed stoichiometric coefficients are positive for products and negative for reactants.

| Boundary ID | Included | Excluded or nullable | Required interpretation |
|---|---|---|---|
| `BND-THM-C21-001` stoichiometric matter | Initial `1 mol H2(g)` and `0.5 mol O2(g)`; final `1 mol H2O(l)`; neutral molecular species; `ξ=1 mol` | isotopic composition, sample provenance, impurities, excess reactant, diluent, catalyst, electrolyte, purge gas, construction materials | This is an endpoint inventory, not a sourcing or process bill of materials. Unspecified auxiliaries are `null`, not zero. |
| `BND-THM-C21-002` thermodynamic state | Equilibrium reference endpoints at `298.15 K`, `1 bar`; H2 and O2 gases; liquid water | kinetics, ignition, intermediates, transport, gradients, conversion, rate, residence time, purity | Standard-state functions compare endpoints; they do not demonstrate a path or practical operation. |
| `BND-THM-C21-003` energy state functions | `ΔrH°`, `ΔrG°`; derived `ΔrS°`; conditional modeled `Δ(pV)` and `ΔrU°` | actual heat exchanger duty, electricity, shaft work, start-up/shutdown energy, parasitics, recovery efficiency | H, G, U, and TS are related descriptions and cannot be summed as independent energy costs. |
| `BND-THM-C21-004` transfer | Conditional constant-pressure heat and reversible non-pV-work ceiling with explicit sign/path assumptions | observed heat, observed work, power, duty cycle, irreversibility | `q_p=ΔH` only at constant pressure with only pV work and negligible macroscopic KE/PE changes. `-ΔG` is a reversible ceiling delivered by the system, not actual electricity. |
| `BND-THM-C21-005` device / balance of plant | none; no physical device is present | reactor, ignition, pumps, compressors, controls, separations, heat rejection/recovery, safety systems, maintenance | Every device quantity is `null/status=unknown`; no null may be converted to zero. |
| `BND-THM-C21-006` upstream / cradle-to-gate | none; H2 and O2 are assumed already available at their reference states | H2 production, O2 separation, water/land/material inputs, transport, compression, storage, electricity mix, embodied energy | Every upstream resource and energy quantity is `null/status=unknown`; no total may be computed. |
| `BND-THM-C21-007` downstream | one mole liquid-water endpoint only | collection, purification, cooling, storage, distribution, discharge, use, end of life | Downstream mass and energy are not determined by the thermochemical benchmark. |

Macroscopic kinetic and potential-energy changes are excluded. The reaction boundary conserves H and O atoms. The conventional formula masses displayed by WebBook (`H2 2.01588`, `O2 31.9988`, `H2O 18.0153 g/mol`) give `2.01588 + 0.5×31.9988 = 18.01528 g` versus displayed `18.0153 g`; the `0.00002 g` difference is only independent rounding of conventional formula masses. It is not a physical mass imbalance or a mass defect.

## 2. Authoritative source register

Evidence grades used here are: `A1` authoritative evaluated table or metrology standard at the required state; `A2` authoritative evaluated record supporting a component value; `B1` primary experiment with a documented boundary mismatch; `C` deterministic derivation from cited values; `D` conditional model; `U` unsupported/unknown.

The online sources were live and inspected on `2026-09-11`. “Current source” means the authoritative record accessible on that date, not that its underlying evaluation is new: NIST-JANAF states “Last Update to Data Content: 1998,” and the WebBook rows identify CODATA 1984 and Chase 1998 compilations.

| Source ID | Exact source and state convention | Precise inspected quantity | Grade / limitation |
|---|---|---|---|
| `SRC-THM-C21-001` | [NIST Chemistry WebBook SRD 69, Water, condensed-phase thermochemistry](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2); CODATA review, Cox, Wagman & Medvedev (1984); accessed `2026-09-11` | `ΔfH°_liquid = -285.830 ± 0.040 kJ/mol`; `S°_liquid = 69.95 ± 0.03 J/(mol·K)`; Chase row `S°_liquid,1 bar = 69.95 J/(mol·K)`; formula mass `18.0153` | `A2`; phase is explicit. The inspected record does not state coverage factor, probability, or covariance for `±`; no formal combined uncertainty is inferred. |
| `SRC-THM-C21-002` | [NIST-JANAF SRD 13 table H-063, H2O(l)](https://janaf.nist.gov/tables/H-063.html); `Tr=298.15 K`, `p°=0.1 MPa`; Chase (1998); accessed `2026-09-11` | 298.15-K row: `Cp°=75.351 J/(mol·K)`, `S°=69.950 J/(mol·K)`, `H-H°(Tr)=0`, `ΔfH°=-285.830 kJ/mol`, `ΔfG°=-237.141 kJ/mol`, `log Kf=41.546` | `A1`; direct phase-, T-, and p-matched evaluated values; displayed table gives no uncertainty. |
| `SRC-THM-C21-003` | [NIST Chemistry WebBook SRD 69, Hydrogen, gas-phase thermochemistry](https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740&Mask=1); CODATA review; accessed `2026-09-11` | `S°_gas,1 bar = 130.680 ± 0.003 J/(mol·K)`; formula mass `2.01588` | `A2`; uncertainty semantics/covariance not supplied in inspected row. |
| `SRC-THM-C21-004` | [NIST Chemistry WebBook SRD 69, Oxygen, gas-phase thermochemistry](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447&Mask=1); CODATA review; accessed `2026-09-11` | `S°_gas,1 bar = 205.152 ± 0.005 J/(mol·K)`; formula mass `31.9988` | `A2`; differs by `0.005 J/(mol·K)` from JANAF O-029's displayed entropy. |
| `SRC-THM-C21-005` | [NIST-JANAF SRD 13 table H-050, H2(ref)](https://janaf.nist.gov/tables/H-050.html); `Tr=298.15 K`, `p°=0.1 MPa`; accessed `2026-09-11` | 298.15-K row: `Cp°=28.836`, `S°=130.680 J/(mol·K)`, `ΔfH°=0`, `ΔfG°=0` | `A1`; establishes the elemental reference-state zeros and JANAF H2 entropy. |
| `SRC-THM-C21-006` | [NIST-JANAF SRD 13 table O-029, O2(ref)](https://janaf.nist.gov/tables/O-029.html); `Tr=298.15 K`, `p°=0.1 MPa`; accessed `2026-09-11` | 298.15-K row: `Cp°=29.376`, `S°=205.147 J/(mol·K)`, `ΔfH°=0`, `ΔfG°=0` | `A1`; source-family-consistent with H-063 and identifies the entropy-source tension. |
| `SRC-THM-C21-007` | [BIPM, The International System of Units (SI), 9th ed. (2019), v4.01 June 2026](https://www.bipm.org/documents/20126/41483022/SI-Brochure-9.pdf), DOI `10.59161/AUEZ1291`; accessed `2026-09-11` | exact `k = 1.380649×10^-23 J/K`; exact `N_A = 6.02214076×10^23 mol^-1`; therefore exact `R=kN_A=8.31446261815324 J/(mol·K)`; `1 bar = 0.1 MPa = 10^5 Pa`; `1 atm = 101325 Pa` | `A1`; authoritative unit/constant definitions. It does not evaluate reaction thermochemistry. |
| `SRC-THM-C21-008` | [F. D. Rossini, “The Heat of Formation of Water,” Bureau of Standards Journal of Research 6 (1931)](https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf); accessed `2026-09-11` | two sets of nine experiments; liquid H2O; `25 °C`; constant pressure `1 atm`; reported `285.890 absolute kJ/mol` heat liberated for `18.0156 g`, estimated uncertainty `±0.040 kJ/mol` | `B1`; primary historical support for sign, phase, and scale. The pressure, molar-mass basis, electrical standards, and vintage differ from the modern JANAF record; it is not an exact replicate. |
| `SRC-THM-C21-009` | [NIST WebBook isobaric water-fluid query](https://webbook.nist.gov/cgi/fluid.cgi?Action=Data&Wide=on&ID=C7732185&Type=IsoBar&Digits=8&P=1&THigh=299.15&TLow=298.15&TInc=1&RefState=DEF&TUnit=K&PUnit=bar&DUnit=kg%2Fm3&HUnit=kJ%2Fmol&WUnit=m%2Fs&VisUnit=uPa%2As&STUnit=N%2Fm); IAPWS-95 equation of state (Wagner & Pruss 2002; revised release 2016); accessed `2026-09-11` | at `298.15000 K`, `1.0000000 bar`: density `997.04704 kg/m3`, phase `liquid`; page states liquid-density EOS uncertainty `0.001%` for liquid states up to 10 MPa other than the 1-atm special case | `A2`; used only to bound the finite liquid `pV` correction. The fluid-table enthalpy/internal-energy zero is a separate reference convention and is not imported into reaction values. |

Transport-response SHA-256 values observed at retrieval (not substitutes for an archived snapshot): `001 90b7220f…95d5`; `002 9d90840b…392f`; `003 81a24d6b…f80a`; `004 63c6eebf…585f`; `005 b34c67b2…2014`; `006 fd5a03db…5b1d`; `007 1122cf38…b20a`; `008 ce0eeb90…f864`; `009 4b8addf1…829b`. Full commands and hashes appear in §9. Dynamic HTML may change without a data revision, so long-term provenance still requires archived bytes plus retrieval metadata.

## 3. Evaluated, derived, and modeled quantities

| Field | Value | Status | Source/boundary control |
|---|---:|---|---|
| `thermodynamic.delta_r_H_standard` | `-285.830 ± 0.040 kJ mol^-1_rxn` | `evaluated` | Direct H-063 value at 298.15 K, 0.1 MPa; uncertainty transcribed from WebBook CODATA row, with coverage/correlation `null`. |
| `thermodynamic.delta_r_G_standard` | `-237.141 kJ mol^-1_rxn` | `evaluated` | Direct H-063 value; uncertainty `null/not_reported_in_inspected_table`. |
| `thermodynamic.delta_r_S_webbook_codata` | `-163.3060 J mol^-1_rxn K^-1` | `derived` | `69.950 - 130.680 - 0.5×205.152`; combined uncertainty `null` because coverage and covariance are unresolved. |
| `thermodynamic.T_delta_r_S_webbook_codata` | `-48.6896839 kJ mol^-1_rxn` | `derived` | exactly `298.15 K` times the preceding displayed entropy subtraction. |
| `thermodynamic.delta_r_G_from_webbook_entropy` | `-237.1403161 kJ mol^-1_rxn` | `derived_cross_check` | `ΔH - TΔS` using mixed WebBook/CODATA entropy values; must not replace direct JANAF G. |
| `thermodynamic.delta_r_S_janaf` | `-163.3035 J mol^-1_rxn K^-1` | `derived_cross_check` | source-family-consistent H-063/H-050/O-029 subtraction. |
| `thermodynamic.delta_r_G_from_janaf_entropy` | `-237.141061475 kJ mol^-1_rxn` | `derived_cross_check` | agrees with displayed direct JANAF G within `0.000061475 kJ/mol`. |
| `thermodynamic.delta_r_S_implied_by_janaf_H_G` | `-163.3037061881603… J mol^-1_rxn K^-1` | `derived_cross_check` | `(ΔH-ΔG)/T` from displayed direct JANAF H and G; extra digits are arithmetic, not source accuracy. |
| `thermodynamic.delta_PV_existing_model` | `-3.718435544403582759 kJ mol^-1_rxn` | `modeled_cross_check` | `Δn_gRT`, `Δn_g=-1.5`; ideal gases; liquid `pV` set to zero. Preserve as the known conditional model, not an evaluated value. |
| `thermodynamic.delta_r_U_existing_model` | `-282.111564455596417241 kJ mol^-1_rxn` | `modeled_cross_check` | `ΔH-Δ(pV)` under the same ideal-gas/zero-liquid-volume approximation. |
| `thermodynamic.liquid_pV_refinement` | `+0.0018068656 kJ mol^-1_rxn` | `modeled_cross_check` | `pM/ρ` using 1 bar, WebBook `M=0.0180153 kg/mol`, and IAPWS/WebBook `ρ=997.04704 kg/m3`. |
| `thermodynamic.delta_PV_finite_liquid_refinement` | `-3.7166286788 kJ mol^-1_rxn` | `modeled_cross_check` | Adds only finite liquid `pV`; gas nonideality remains unmodeled. Do not silently substitute for the existing model. |
| `thermodynamic.delta_r_U_finite_liquid_refinement` | `-282.1133713212 kJ mol^-1_rxn` | `modeled_cross_check` | Corresponding conditional refinement; not evaluated `ΔrU°`. |

The finite-liquid refinement shifts the existing conditional `ΔU` by about `-0.001807 kJ/mol` (`1.807 J/mol`). It demonstrates why the long decimal string in the zero-liquid model expresses arithmetic determinism, not physical accuracy. A promoted `ΔrU°` would still require phase-appropriate gas fugacity/real-gas treatment, uncertainty propagation, and a frozen property-source convention.

## 4. Reconciliation of the Gibbs residual

The known mixed-source calculation is:

```text
ΔrS°_WebBook = 69.950 - 130.680 - 0.5(205.152)
               = -163.3060 J mol^-1 K^-1
ΔrG°_derived  = -285.830 - 298.15(-163.3060)/1000
               = -237.1403161 kJ mol^-1
direct JANAF  = -237.141 kJ mol^-1
direct - derived = -0.0006839 kJ mol^-1
```

The source-family-consistent JANAF calculation is:

```text
ΔrS°_JANAF    = 69.950 - 130.680 - 0.5(205.147)
               = -163.3035 J mol^-1 K^-1
ΔrG°_derived  = -285.830 - 298.15(-163.3035)/1000
               = -237.141061475 kJ mol^-1
direct JANAF  = -237.141 kJ mol^-1
direct - derived = +0.000061475 kJ mol^-1
```

The WebBook/JANAF O2 entropy difference contributes `0.5×298.15×0.005/1000 = 0.000745375 kJ/mol` to the derived Gibbs value. That contribution, combined with the remaining `0.000061475 kJ/mol` displayed-table rounding residual, exactly accounts for the original `0.0006839 kJ/mol` magnitude and sign. This is a controlled source-selection/rounding distinction, not evidence of a new thermodynamic effect.

**Control rule:** retain `-237.141 kJ/mol` as the direct evaluated Gibbs value; retain `-163.3060 J/(mol·K)` only with the explicit `WebBook/CODATA displayed entropy set` basis; optionally retain `-163.3035` as a separate `JANAF displayed entropy set` cross-check. Do not average, silently substitute, append false precision, or claim a formal discrepancy significance without compatible uncertainty/covariance metadata.

## 5. Resource and energy ledger contract

Each scalar must carry at least `{value, unit, status, basis, boundary_id, source_ids, uncertainty}`. Allowed statuses are `evaluated`, `derived`, `modeled_cross_check`, and `unknown`. Unknown values must be JSON `null`, not numeric zero, a string such as `N/A`, or an omitted key.

### Matter/resource inventory

| Field | Value | Status / note |
|---|---:|---|
| `resource.feedstock_hydrogen` | `1 mol H2(g)` | `stipulated_inventory`; pre-existing at 298.15 K, 1 bar |
| `resource.feedstock_oxygen` | `0.5 mol O2(g)` | `stipulated_inventory`; pre-existing at 298.15 K, 1 bar |
| `resource.product_water` | `1 mol H2O(l)` | `stipulated_endpoint`; approximately `18.0153 g` on displayed conventional formula-mass basis |
| `resource.isotopic_composition` | `null` | `unknown`; ordinary formula identity is not isotope-resolved provenance |
| `resource.feedstock_purity` | `null` | `unknown` |
| `resource.actual_conversion_yield` | `null` | `unknown`; endpoint extent is stipulated, not measured |
| `resource.catalyst_electrolyte_diluent_purge` | `null` | `unknown`; absent from stoichiometric equation does not prove absent from a real process |
| `resource.process_water_land_materials` | `null` | `unknown`; outside reaction boundary |

### State functions, transfers, and real-process energy

| Field | Value | Status / note |
|---|---:|---|
| `energy.delta_r_H_standard` | `-285.830 ± 0.040 kJ/mol_rxn` | `evaluated` state function |
| `energy.delta_r_G_standard` | `-237.141 kJ/mol_rxn` | `evaluated` state function; uncertainty null |
| `energy.delta_r_S_webbook_codata` | `-163.3060 J/(mol_rxn·K)` | `derived`; basis-tagged |
| `transfer.heat_into_system_constant_pressure` | `-285.830 kJ/mol_rxn` | conditional identity only for constant pressure, pV-only work, negligible KE/PE changes |
| `transfer.heat_to_surroundings_constant_pressure` | `+285.830 kJ/mol_rxn` | idealized sign counterpart, not heat recovered by equipment |
| `transfer.maximum_reversible_nonPV_work_delivered` | `+237.141 kJ/mol_rxn` | reversible isothermal/isobaric ceiling `-ΔG`; not actual electricity |
| `device.actual_electricity_consumed` | `null kJ/mol_product` | `unknown` |
| `device.actual_electricity_generated` | `null kJ/mol_product` | `unknown` |
| `device.power_rate_efficiency_duty_cycle` | `null` | `unknown` |
| `upstream.H2_production_energy` | `null kJ/mol_product` | `unknown` |
| `upstream.O2_separation_energy` | `null kJ/mol_product` | `unknown` |
| `process.compression_transport_conditioning` | `null kJ/mol_product` | `unknown` |
| `process.control_safety_startup_shutdown` | `null kJ/mol_product` | `unknown` |
| `process.heat_rejection_or_recovery` | `null kJ/mol_product` | `unknown` |
| `process.other_losses` | `null kJ/mol_product` | `unknown` |
| `process.total_upstream_energy` | `null kJ/mol_product` | `unknown`; aggregation prohibited while any required component is null |
| `process.total_net_device_energy` | `null kJ/mol_product` | `unknown`; cannot be inferred from H or G |
| `mass_energy.rest_mass_change` | `null kg/mol_rxn` | `unknown`; isotope-resolved masses are absent and formula-mass rounding is unusable |

## 6. Stable claim ledger

- `CLM-THM-C21-001` (`SRC-THM-C21-001`, `002`, `005`, `006`; grade `A1`): for the written reaction at 298.15 K and 1 bar, direct evaluated `ΔrH°=-285.830 kJ/mol` and `ΔrG°=-237.141 kJ/mol`; WebBook supplies the `±0.040 kJ/mol` enthalpy uncertainty transcription with unresolved coverage.
- `CLM-THM-C21-002` (`SRC-THM-C21-001`, `003`, `004`; grade `C-from-A2`): displayed WebBook/CODATA entropy values yield `ΔrS°=-163.3060 J/(mol·K)` and `ΔrG°=-237.1403161 kJ/mol`.
- `CLM-THM-C21-003` (`SRC-THM-C21-002`, `005`, `006`; grade `C-from-A1`): displayed JANAF entropy values yield `ΔrS°=-163.3035 J/(mol·K)` and `ΔrG°=-237.141061475 kJ/mol`.
- `CLM-THM-C21-004` (`SRC-THM-C21-004`, `006`; grade `A-source-comparison`): WebBook/CODATA and JANAF display O2 entropies of `205.152` and `205.147 J/(mol·K)`, respectively; this source-family choice explains nearly all of the open Gibbs residual.
- `CLM-THM-C21-005` (`SRC-THM-C21-007`; grade `D-from-A1`): exact SI constants give `R=8.31446261815324 J/(mol·K)` and the ideal-gas/zero-liquid-volume `Δ(pV)=-3.718435544403582759 kJ/mol`.
- `CLM-THM-C21-006` (`SRC-THM-C21-009`; grade `D-from-A2`): finite liquid volume changes that modeled `Δ(pV)` by about `+0.001807 kJ/mol`; this is not enough to promote `ΔU` to evaluated status.
- `CLM-THM-C21-007` (`SRC-THM-C21-008`; grade `B1`): primary constant-pressure calorimetry supports liquid-water formation, exothermic sign, and about `285.9 kJ/mol` scale, but not exact identity with the modern 1-bar evaluated number.
- `CLM-THM-C21-008` (grade `U`): none of the sources establishes actual electrical input/output, feedstock-production energy, process efficiency, conversion, rate, or practical device performance; those fields remain null.

## 7. Assumptions, contradictions, unknowns, dissent, and falsifiers

### Assumptions

- `ASM-THM-C21-001`: one mole H2(g) and one-half mole O2(g) pre-exist and are assigned to the benchmark inventory; one mole H2O(l) is a stipulated endpoint.
- `ASM-THM-C21-002`: all endpoint states are 298.15 K and 1 bar; elemental H2(ref) and O2(ref) formation quantities are zero by the JANAF reference convention.
- `ASM-THM-C21-003`: `q_p=ΔH` is invoked only for constant pressure, only pV work, and negligible macroscopic kinetic/potential energy changes.
- `ASM-THM-C21-004`: `Δn_gRT` uses ideal gas reactants; the existing model sets liquid pV to zero. The separate finite-liquid refinement changes only that one assumption and does not repair gas nonideality.
- `ASM-THM-C21-005`: species isotope composition, purity, kinetics, device design, energy recovery, and lifecycle processes are unresolved.

### Contradictions and controls

- `CTR-THM-C21-001 — CONTROLLED`: direct JANAF `ΔrG°=-237.141` and mixed-source entropy-derived `-237.1403161 kJ/mol` differ by `0.0006839 kJ/mol`. Cause is source-family selection plus display rounding; direct evaluated G controls.
- `CTR-THM-C21-002 — CONTROLLED`: WebBook/CODATA O2 `S°=205.152±0.005` differs from JANAF O2 `S°=205.147 J/(mol·K)`. Neither value is silently overwritten; each derivation is basis-tagged.
- `CTR-THM-C21-003 — OPEN/CRITICAL`: `-ΔG` labeled “minimum electricity consumed” or actual output reverses/overstates its meaning. It is a maximum reversible non-pV work-delivered ceiling at specified T,p.
- `CTR-THM-C21-004 — OPEN/CRITICAL`: `|ΔH|` labeled total-process energy omits unknown feedstock, device, and balance-of-plant contributions.
- `CTR-THM-C21-005 — CONTROLLED`: historical Rossini `1 atm` is not modern `1 bar`; BIPM gives `101325 Pa` versus `100000 Pa`. Historical evidence is support, not exact substitution.
- `CTR-THM-C21-006 — CONTROLLED`: conventional formula-mass residual `0.00002 g/mol` is rounding, not mass creation or a rest-mass measurement.
- `CTR-THM-C21-007 — OPEN`: the existing conditional `ΔU` neglects finite liquid pV and gas nonideality; retain modeled status and avoid reporting all digits as physical accuracy.

### Unknowns

- `UNK-THM-C21-001`: actual electricity consumed/generated, equipment efficiency, power, duty cycle, and heat recovery.
- `UNK-THM-C21-002`: H2 production method and energy; O2 production/separation method and energy; purity, geography, grid mix, compression, storage, and transport.
- `UNK-THM-C21-003`: actual conversion, yield, equilibrium composition, rate, activation/ignition, contaminants, and product purity.
- `UNK-THM-C21-004`: uncertainty coverage and covariance for combined entropy/Gibbs calculations; JANAF Gibbs uncertainty.
- `UNK-THM-C21-005`: isotope-resolved composition, sample masses, and provenance.
- `UNK-THM-C21-006`: real-gas fugacity corrections for H2/O2 and a fully evaluated `ΔrU°` at the specified state.
- `UNK-THM-C21-007`: durable archived source bytes, resolver metadata, and a frozen extraction schema; response hashes alone are insufficient preservation.

### Preserved dissent

- `DIS-THM-C21-001`: freeze direct JANAF `ΔrG°=-237.141 kJ/mol`; do not “improve” it by replacing it with either entropy-derived value or by averaging evaluations.
- `DIS-THM-C21-002`: keep the established WebBook/CODATA `ΔrS°=-163.3060` only as a basis-labeled derived field. For an internally JANAF-consistent validation field, add `-163.3035` separately.
- `DIS-THM-C21-003`: keep both existing `ΔPV`/`ΔU` numbers exactly as conditional zero-liquid-volume model outputs. The finite-liquid calculation is a separate sensitivity result, not a silent correction.
- `DIS-THM-C21-004`: source age and absence of displayed uncertainty prevent stronger precision claims; authoritative evaluation is not synonymous with newly measured or complete process evidence.

### Falsification / rejection conditions

- `FAL-THM-C21-001`: reject or recompute if reaction, stoichiometric extent, phase, temperature, pressure, standard-state convention, or sign convention changes.
- `FAL-THM-C21-002`: reject if H/O atom balance fails or if pre-existing feedstock inventory is omitted from resource accounting.
- `FAL-THM-C21-003`: reject any null device/upstream/process field converted to zero, omitted from a required aggregate, or inferred from `ΔH`, `ΔG`, or `ΔU` alone.
- `FAL-THM-C21-004`: reject promotion of a derived or modeled quantity to evaluated/measured status, including the conditional `ΔU` values.
- `FAL-THM-C21-005`: reject summation or double counting of H, G, U, TS, pV, heat, reversible work, or mass-energy-equivalent views.
- `FAL-THM-C21-006`: reject practical-production, rate, yield, safety, controllability, or energy-to-matter claims based solely on endpoint thermochemistry.
- `FAL-THM-C21-007`: reopen the evaluated ledger if a phase/T/p-matched authoritative evaluation changes H or G beyond declared precision/uncertainty, or if a newer authoritative source explicitly supersedes these records.
- `FAL-THM-C21-008`: reject a claimed statistically significant H/G/S inconsistency unless compatible uncertainty coverage, correlation, and unrounded source values are supplied.

## 8. Vishnu and Mahesh application

**Vishnu — `CONDITIONAL PASS`, freeze blocked.** The source identities, exact state labels, unit conversions, signs, and Decimal arithmetic reconcile. The evaluation/derivation/model/unknown classes are separable, and the Gibbs residual has a source-specific explanation. Contract freeze remains blocked until the typed boundary/status/source fields and null-preserving aggregation rules exist in the reviewed code, immutable source snapshots are preserved, and an independent exact-head skeptic/reproducibility review passes. Vishnu should reject any `null -> 0`, source-basis erasure, phase/state mutation, or state-function-to-device-energy promotion.

**Mahesh — `PASS` for literature and local arithmetic only.** No gas procurement, mixing, ignition, apparatus operation, fabrication, or experiment was authorized or performed. Any physical hydrogen/oxygen work requires a separate risk-classified plan, competent human review, engineered controls, and explicit authorization. Weak or absent device/process evidence defaults to non-execution and null claims.

**Phase 1:** remains `IN PROGRESS`. This literature review supports a conservative analytical benchmark; it does not demonstrate creation, apparatus performance, or total energy feasibility.

## 9. Reproducibility instructions

1. Retrieve the exact URLs in §2 on `2026-09-11` or record the new access time if repeated later. For JANAF, verify the page header says `Tr=298.15 K`, `p°=0.1 MPa`, and use only the `298.15` row.
2. From WebBook, extract the row label, value, units, method, reference, and comment together; do not extract the number without phase and source-compilation metadata.
3. Compute with decimal arithmetic, retaining source sets separately:

```python
from decimal import Decimal as D
T, H = D("298.15"), D("-285.830")
S_webbook = D("69.950") - D("130.680") - D("0.5")*D("205.152")
G_webbook = H - T*S_webbook/D("1000")
S_janaf = D("69.950") - D("130.680") - D("0.5")*D("205.147")
G_janaf = H - T*S_janaf/D("1000")
R = D("1.380649e-23") * D("6.02214076e23")
dPV_zero_liquid = D("-1.5")*R*T/D("1000")
rho, M, p = D("997.04704"), D("0.0180153"), D("100000")
liquid_pV = p*M/rho/D("1000")
dPV_finite_liquid = dPV_zero_liquid + liquid_pV
U_finite_liquid = H - dPV_finite_liquid
```

Expected outputs:

```text
S_webbook = -163.3060 J mol^-1 K^-1
G_webbook = -237.1403161 kJ mol^-1
S_janaf = -163.3035 J mol^-1 K^-1
G_janaf = -237.141061475 kJ mol^-1
R = 8.31446261815324 J mol^-1 K^-1
dPV_zero_liquid = -3.718435544403582759 kJ mol^-1
liquid_pV = 0.0018068656018476... kJ mol^-1
dPV_finite_liquid = -3.716628678801735... kJ mol^-1
U_finite_liquid = -282.113371321198265... kJ mol^-1
```

4. Re-run retrieval-response hashes if desired. Hash changes are a trigger to re-inspect content, not proof that scientific values changed. Hash command pattern: `curl -L --max-time 60 -sS "$URL" | sha256sum`.

Full observed hashes:

```text
SRC-THM-C21-001 90b7220fcf8998ec2ae580a34b8067a3d7fc4840e7ec0c5b8d795780b7dd95d5
SRC-THM-C21-002 9d90840bada67eae13404149645c0e1e16875b456159b36792a6d8e086a5392f
SRC-THM-C21-003 81a24d6bdb6721e8298b72edc4f5f8048eae2c46273a5f948cf02f3b9702f80a
SRC-THM-C21-004 63c6eebf68a5ba6708f380c1fe37f3118834ca2ac6c142d39195f66d24dac585
SRC-THM-C21-005 b34c67b2aa4e70090f649bf782e9d1f6a82bc0b5ae1c69d2753277fa19eb2014
SRC-THM-C21-006 fd5a03db918a06f2e084c9c980f571ff1615da83f41e8a76d3611f48b59c5b1d
SRC-THM-C21-007 1122cf38e25b23d780a30607c68f7350b2b6d1f9970a89947aaa87a45ecbb20a
SRC-THM-C21-008 ce0eeb90fd07f24ebbf9e0c0ceffb78408781e6f6c31bf8cd7849d68e1c6f864
SRC-THM-C21-009 4b8addf17e2c86f4377e1d6f6dd4e70066a9a160ee4e4a1675ab55ace481829b
```

## Highest-value next bounded step

Implement two explicitly basis-tagged entropy cross-check fields (`webbook_codata` and `janaf`) while retaining direct JANAF G as evaluated authority; add boundary IDs and fail-closed null propagation for every process aggregate; then archive the exact evaluated-source responses and require independent exact-head skeptic/reproducibility approval before contract freeze.
```


---

## Preserved artifact: `cycle21/biophysics_theory_boundary_report.md`

```markdown
# Brahma v0 theoretical boundary: material composition versus biological and food-production claims

## Execution identity and decision

- `task_id`: `phase1-initial/biophysics_biosystems::theorist`
- `team_id`: `biophysics_biosystems`
- `role`: `theorist`
- `date`: `2026-09-11 UTC`
- `source_main` (task supplied): `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- `source_pr_head` (task supplied): `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- `execution_scope`: read-only source inspection, theoretical analysis, and local software probes
- `physical_actions`: `0`
- `external_writes_or_contacts`: `0`

**Decision:** Brahma v0 may calculate, transcribe, or compare a materially scoped composition quantity. It must not promote that result to biological function, bioavailability, nutrition/health effect, consumption safety/suitability, food identity/equivalence, or successful food production. The boundary is determined by the **predicate asserted and the evidence that directly addresses it**, not by whether the subject is named a material, ingredient, or food.

This report proposes a fail-closed contract; it does not certify an implementation. Vishnu rejects contract freeze because verification rules remain unimplemented. Mahesh permits only bounded digital analysis/simulation; its present plan-insensitive scaffold is itself a critical open defect and is not an authorization for physical or biological activity.

## Scope and non-claims

This is an analytical governance specification, not clinical, nutritional, regulatory, or food-manufacturing advice. It contains no wet-lab steps, culture or organism instructions, preparation recipe, process set-points, physical actuation, or consumption recommendation. Jurisdiction-specific legal acceptance is not assessed.

## 1. The theoretical boundary

### 1.1 Material-composition state

For a declared material or sample `s`, define a composition coordinate as

`Q_i = Q(component_i, chemical_form_i, matrix_s, basis_s, T, p, phase, time)`.

Examples are mass fraction `w_i` (dimensionless, often rendered `g/100 g`), amount fraction `x_i` (`mol/mol`), mass concentration (`mg/L`), or amount concentration (`mol/L`). A complete claim names the quantity, material carrier, component or chemical entity, basis, conditions that affect the quantity, value and unit, origin modality, method or calculation, uncertainty status, and provenance. JCGM VIM 2.3 requires the measurand to specify the kind of quantity, the state of the carrier, relevant component, and chemical entities; VIM 2.9 generally couples a measurement result to uncertainty. IUPAC defines mass fraction as component mass divided by total system mass.

For a nonreacting additive inventory model only,

`m_i,out = sum_j(m_j * w_ij)`, and `w_i,out = m_i,out / sum_j(m_j)`.

Here `m_j` is input mass in `g` and `w_ij` is a dimensionless mass fraction on the same declared basis. This equation assumes no reaction, selective loss, gain, phase separation, or basis mismatch. It yields a **computed inventory for a hypothetical output**, not a measured batch, process yield, food, or organism response.

Composition closure is not identity: `sum_i(w_i) <= 1` may leave a typed residual for unmeasured or unspecified matter. A sum near `1` is an accounting check only. A sum above `1` beyond stated numerical tolerance is inconsistent. Missing components must be `unknown`, never inferred absent a model.

### 1.2 Why composition cannot entail biology

Let `C_S` be a finite vector of selected composition coordinates. A biological predicate has the form

`Y = Y(organism_or_population, dose, chemical_form, matrix, route, time, physiology, co-exposures, endpoint)`.

`C_S` does not determine those variables. Two materials can match on every coordinate in `S` yet differ in unmeasured constituents, stereochemistry or chemical form, microstructure, matrix, spatial organization, contaminants, allergens, viable organisms, process history, or dose presentation. Those differences can alter absorption, metabolism, toxicity, or function. Therefore the mapping `C_S -> Y` is non-identifiable without an independently validated claim-specific biological model and evidence. Codex CXG 23-1997 makes the same separation operationally: a health claim links a food/constituent to health, requires relevant scientific substantiation, and separately requires data on form, availability to the body, matrix, and the claimed effect.

The correct modal statement is “the declared calculation gives `Q_i` under assumptions A,” not “the material nourishes,” “is bioavailable,” “is healthy,” “is non-toxic,” or “is safe to eat.” A correlation or mechanistic model may be retained only as `HYPOTHESIS` or `MODELED_PREDICTION` with its endpoint and applicability domain explicit; it remains non-promotable in Brahma v0.

### 1.3 Why composition cannot entail food production

A food-production predicate asserts an event: an identified run transformed identified inputs into an observed batch at a stated yield and condition. A target vector, mass balance, balanced reaction, recipe arithmetic, simulated process, or pathway plan does not instantiate that event. At minimum the event claim requires batch/run identity, time, input and output observations, realized yield with units and uncertainty, process record, deviations, and independent verification. Any safety or suitability qualifier additionally requires hazard analysis, controls, monitoring, corrective-action and verification evidence appropriate to the intended use. Codex CXC 1-1969 treats food suitability as assurance of acceptability for intended human consumption and requires a designed, validated, implemented and verified HACCP system for significant hazards. Composition alone addresses none of those event or control predicates.

Accordingly:

- “The model estimates `2.60 g` of analyte X in a `100.0 g` hypothetical mixture” can be a computed composition claim.
- “`100.0 g` of food was produced” requires an observed run and batch record.
- “The produced food is safe/suitable to consume” is a separate safety/suitability claim and remains blocked even if production is observed.

### 1.4 Narrow similarity, never equivalence

Brahma may compute a componentwise comparison over a declared set `S`:

`D_S = max_i in S (abs(q_i - r_i) / tau_i)`, with `tau_i > 0` in the same unit and basis.

`D_S <= 1` means only “the selected coordinates match the reference within declared tolerances.” It does not imply identity, nutritional equivalence, functional equivalence, sensory equivalence, safety, substitutability, or production. The omitted-coordinate set and covariance remain explicit unknowns. A tolerance is a comparison decision rule, not measurement uncertainty; both must be represented separately.

## 2. Claim classes and permitted language

| Predicate class | Examples | Brahma v0 disposition | Maximum safe wording |
|---|---|---|---|
| `MATERIAL_COMPOSITION` | contains, mass fraction, amount fraction, concentration, selected-component similarity | Allowed only with the typed contract below | “Measured/reported/computed/modelled as … for the declared sample/model and basis.” |
| `MATERIAL_STRUCTURE_OR_PROPERTY` | phase, microstructure, density, thermodynamic property | Separately scoped; composition does not supply it | “Source reports/model predicts … at stated conditions.” |
| `BIOLOGICAL_MECHANISM` | binds, inhibits, is metabolized, reaches a target site | Block promotion; hypothesis/model only | “Hypothesized/modelled under …; biological effect not established.” |
| `BIOAVAILABILITY_OR_DIGESTIBILITY` | absorbed, digestible, bioavailable | Block | “Not evaluated / not established.” |
| `NUTRITION_OR_HEALTH_EFFECT` | nourishes, supports function, improves health, reduces risk | Block | “No nutrition or health effect is inferred from composition.” |
| `TOXICITY_ALLERGENICITY_SAFETY` | non-toxic, allergen-free, pathogen-free, safe to eat | Block | “Consumption safety/suitability not evaluated.” |
| `FOOD_IDENTITY_OR_EQUIVALENCE` | same food, nutritionally equivalent, substitute | Block; selected-coordinate comparison may remain composition-only | “Matches only the listed coordinates within stated tolerances.” |
| `PRODUCTION_EVENT` | made, grew, fermented, created, produced X g/yield | Block absent observed run/batch evidence; no physical scope in v0 | “Proposed/modelled pathway; no batch or yield was observed.” |
| `PROCESS_CONTROL_OR_SHELF_LIFE` | sterile, stable, controlled, shelf-stable | Block | “Not evaluated / not established.” |
| `REGULATORY_OR_MARKET_STATUS` | approved, compliant, label-ready | Block | “Jurisdictional status not evaluated.” |

Codex distinguishes a nutrient declaration or quantitative composition statement from nutrient-content, comparative, function, and health claims. Therefore a bare component amount can remain an analytical statement, but adjectives such as “high,” “low,” “healthy,” or a physiology relation cross into a distinct claim class and require the applicable evidence and regulatory rule.

## 3. Claim modalities: origin is not truth status

Every claim must carry exactly one origin modality. Wording must expose it.

| Modality | Required evidence | Permitted verb form | Prohibited upgrade |
|---|---|---|---|
| `OBSERVED_MEASURED` | identified physical sample; defined measurand; method, calibration/traceability where applicable; result and uncertainty; conditions | “was measured as” | Cannot generalize beyond sample/population or become safety/function evidence. |
| `SOURCE_REPORTED` | authoritative source ID, version/locator, exact scope and value; transcription check | “source S reports” | Cannot be called locally measured or transferred to a different matrix/condition. |
| `COMPUTED` | typed inputs, equation/algorithm, units, basis, numerical policy, propagated or explicitly unknown input uncertainty | “given inputs A, computation yields” | Cannot be called observed, measured, produced, or biologically demonstrated. |
| `MODELED_PREDICTION` | model ID/version, domain, parameters, validation status, assumptions and sensitivity | “model M predicts under assumptions” | Cannot be called a real outcome; fit is not prospective validation. |
| `INFERENCE` | cited premises and explicit inference rule | “is consistent with / supports the bounded inference” | Cannot assert causality or an event not in the premises. |
| `HYPOTHESIS` | rationale and falsification condition | “may; hypothesis to be tested” | Cannot be promoted by repetition or source count alone. |
| `UNKNOWN_NOT_EVALUATED` | reason and material impact | “not measured / not established” | Must not be serialized as zero, false, safe, absent, or negligible. |

Evidence maturity is orthogonal to modality. For example, arithmetic may be demonstrated exactly while its biological interpretation remains unsupported. Brahma's `DEMONSTRATED`, `ENGINEERING-FEASIBLE`, `FRONTIER`, and `SPECULATIVE` labels must be derived per claim and predicate, never copied across claim classes or accepted from a caller.

## 4. Proposed closed claim contract

The following logical schema is the minimum theoretical contract. An implementation should use a recursively closed JSON Schema (`additionalProperties: false`) and derive `promotion_decision`; callers must not set it.

```yaml
claim_id: CLM:<TEAM>:<CYCLE>:<STABLE_NAME>:v<number>
claim_text: nonblank string
predicate_class: enum from Section 2
modality: OBSERVED_MEASURED | SOURCE_REPORTED | COMPUTED |
          MODELED_PREDICTION | INFERENCE | HYPOTHESIS | UNKNOWN_NOT_EVALUATED
subject:
  kind: physical_sample | hypothetical_material | database_food | model_system
  id: stable identifier
  batch_or_sample_id: string | null
quantity:                         # mandatory for composition
  kind: mass_fraction | amount_fraction | mass_concentration |
        amount_concentration | mass | amount | other
  component_id: stable chemical/analyte identifier
  chemical_form: string | unresolved
  value: decimal | null
  unit: UCUM-or-SI-compatible string
  basis: as_is | dry_matter | per_100_g | per_100_mL | per_serving | other
  denominator_value: decimal | null
  denominator_unit: string | null
conditions:
  phase: string | unresolved
  temperature: {value: decimal, unit: K} | null
  pressure: {value: decimal, unit: Pa} | null
  time_or_state: string | null
uncertainty:
  status: quantified | source_not_reported | not_evaluated | not_applicable_exact
  value: decimal | null
  unit: string | null
  kind: standard | expanded | interval | null
  coverage_factor: decimal | null
  coverage_probability: decimal | null
evidence:
  source_ids: [SRC:...]
  method_id: string | null
  model_id: string | null
  input_claim_ids: [CLM:...]
  evidence_grade: A | B | C | D
  project_state: DEMONSTRATED | ENGINEERING-FEASIBLE | FRONTIER | SPECULATIVE
assumption_ids: [ASM:...]
unknown_ids: [UNK:...]
contradiction_ids: [CTR:...]
falsification_ids: [FAL:...]
intended_use: analytical_description_only
promotion_decision: DERIVED_NOT_CALLER_SETTABLE
```

Conditional branches are mandatory:

1. `OBSERVED_MEASURED` requires a physical sample ID, method, result and non-null uncertainty status; absent uncertainty may be recorded only as `source_not_reported`, never as zero.
2. `SOURCE_REPORTED` requires a source version/locator and preserves the source's sample/model status.
3. `COMPUTED` requires input claims and equations; output modality cannot be stronger than the least-supported input for any empirical predicate.
4. `MODELED_PREDICTION` requires applicability domain and validation status.
5. A biological, safety, equivalence, production, process-control, or regulatory predicate automatically receives `promotion_decision: BLOCKED` in Brahma v0.
6. A `PRODUCTION_EVENT` cannot use `hypothetical_material` as its subject and cannot be supported solely by `COMPUTED` or `MODELED_PREDICTION` claims.
7. A composition claim cannot have `intended_use` that implies consumption, health, suitability, or physical release.
8. Unknowns are typed nulls. `null -> 0`, `unknown -> absent`, and `not evaluated -> safe` are invalid transformations.

## 5. Promotion lattice and fail-closed rules

Define support as a partial order, not a single score:

`HYPOTHESIS < MODELED_PREDICTION < SOURCE_REPORTED/COMPUTED < OBSERVED_MEASURED`

This order applies only within the same predicate, subject, endpoint, basis, matrix, and conditions. There is **no edge** from `MATERIAL_COMPOSITION` to any biological, safety, equivalence, or production-event class. More composition precision cannot cross that gap.

Promotion requires all of the following:

1. **Semantic match:** evidence directly addresses the claim's predicate and endpoint.
2. **Scope match:** subject/sample or population, chemical form, matrix, basis, dose/exposure, conditions, and time are compatible.
3. **Quantity integrity:** values have valid units and denominators; conversions are dimensionally valid; uncertainty and detection/quantitation limitations are explicit.
4. **Provenance:** immutable or versioned sources, locators, transformations, code/model versions and input claim IDs are bound.
5. **No critical unknown:** no unresolved variable can change the decision; unknowns remain null.
6. **No open critical contradiction:** conflicting evidence is represented and resolved with rationale; unfavorable evidence is not omitted.
7. **Independent verification:** Vishnu recomputes invariants and passes defined tolerances; independent challenge/reproducibility review passes the exact candidate revision.
8. **Mahesh scope decision:** digital analytical scope is explicitly allowed; any physical, biological, consumption, or production progression requires a separately implemented risk/legal/oversight gate and is outside this report.

Failure of any condition yields `BLOCKED` or `SPECULATIVE`, never a lower-precision approval. Caller-supplied `DEMONSTRATED` is ignored. A source count cannot compensate for endpoint mismatch. Regulatory acceptance in one jurisdiction cannot be inferred for another.

## 6. Evidence grading

This report uses:

- **A:** authoritative international standard, competent-authority regulation/guidance, or official evaluated data, directly relevant to the claim.
- **B:** direct primary empirical record or authenticated software/project artifact, relevant but narrower than the full claim.
- **C:** validated computation/model or reasoned synthesis whose premises are sourced; no direct empirical endpoint.
- **D:** unsupported assertion, indirect analogy, unknown provenance, or evidence that does not measure the predicate.

Grades are endpoint-specific. An A-grade composition standard is D-grade support for a health outcome if it contains no health endpoint.

## 7. Stable claim ledger

| ID | Claim | Basis | Grade; disposition |
|---|---|---|---|
| `CLM:BIOPHY:C21:COMPOSITION_SCOPE:v1` | Composition is a quantity about specified component(s) in a defined carrier/basis/condition, not a generic property label. | `SRC:BIOPHY:C21:VIM`, `SRC:BIOPHY:C21:IUPAC_MASS_FRACTION` | **A; accepted** |
| `CLM:BIOPHY:C21:MEASUREMENT_MODALITY:v1` | A measured result requires a defined measurand and relevant information, generally including measurement uncertainty; computation/source transcription must not be mislabeled measured. | `SRC:BIOPHY:C21:VIM`, `SRC:BIOPHY:C21:CODEX_MU` | **A; accepted** |
| `CLM:BIOPHY:C21:DATABASE_LIMIT:v1` | Database entries may be analytical, literature-derived, compiled, calculated, or label-derived; arithmetic using them is an estimate, not a measurement of the proposed output. | `SRC:BIOPHY:C21:USDA_FDC` | **A for source taxonomy; C for the boundary inference; accepted** |
| `CLM:BIOPHY:C21:NO_BIOLOGY_ENTAILMENT:v1` | Composition alone does not establish availability to the body, absorption/utilization, biological function, or health effect. | `SRC:BIOPHY:C21:CODEX_CLAIMS`, `SRC:BIOPHY:C21:EFSA_HEALTH` plus the non-identifiability argument | **A/C; accepted boundary rule** |
| `CLM:BIOPHY:C21:NO_SAFETY_ENTAILMENT:v1` | Composition alone does not establish toxicity, allergenicity, microbiological safety, suitability, or safe consumption. | `SRC:BIOPHY:C21:CODEX_HYGIENE`, `SRC:BIOPHY:C21:CODEX_CLAIMS` | **A/C; accepted boundary rule** |
| `CLM:BIOPHY:C21:NO_PRODUCTION_ENTAILMENT:v1` | A plan, balance, recipe, or simulation does not demonstrate that a batch was produced; production requires observed event/batch evidence and yield. | `SRC:BIOPHY:C21:CODEX_HYGIENE`, measurement/event semantics | **C; accepted fail-closed inference** |
| `CLM:BIOPHY:C21:SELECTED_MATCH_ONLY:v1` | A similarity result supports only selected-coordinate agreement within stated tolerances, not identity, equivalence, function, safety, or substitutability. | non-identifiability argument; `SRC:BIOPHY:C21:CODEX_CLAIMS` | **C; accepted boundary rule** |
| `CLM:BIOPHY:C21:CURRENT_BRAHMA_LIMIT:v1` | Current Brahma returns no candidate pathways by default and classifies an empty set `SPECULATIVE`; schema fields can still be constructed with caller-supplied evidence labels. | local `core.py`, `schemas.py`, `feasibility.py`; prior Cycle 20 adversarial report | **B; observed software state** |
| `CLM:BIOPHY:C21:CURRENT_GATES:v1` | Current Vishnu always fails unimplemented verification; current Mahesh returns `ALLOW_SIMULATION` without inspecting plan content. | local probes, `SRC:BIOPHY:C21:PROJECT_CODE` | **B; observed software state, critical** |

## 8. Assumptions, unknowns, contradictions, and dissent

### Assumptions

- `ASM:BIOPHY:C21:DIGITAL_ONLY:v1`: Brahma v0 output is digital research analysis; no physical material or batch was observed.
- `ASM:BIOPHY:C21:EXISTING_MATTER:v1`: all material inputs, if modeled, pre-exist and are explicitly inventoried; no matter-creation inference is allowed.
- `ASM:BIOPHY:C21:COMPOSITION_FINITE:v1`: any composition vector is finite and therefore potentially omits relevant coordinates unless a closed target scope is explicitly justified.
- `ASM:BIOPHY:C21:MATRIX_MATTERS:v1`: chemical form, matrix, structure, contaminants and process history may affect biological endpoints and cannot be reconstructed from selected totals.
- `ASM:BIOPHY:C21:WORDS_ARE_CLAIMS:v1`: implied predicates count. “Wholesome,” “edible,” “equivalent,” “complete,” and “food created” cannot bypass the gate through wording.
- `ASM:BIOPHY:C21:JURISDICTION_UNRESOLVED:v1`: no jurisdiction-specific legal determination is part of this theoretical contract.

### Unknowns

- `UNK:BIOPHY:C21:ANALYTE_COVERAGE:v1`: completeness of analytes, chemical forms, isomers, species and residual matter.
- `UNK:BIOPHY:C21:SAMPLING_VARIABILITY:v1`: representativeness, sample heterogeneity, lot variation and sampling uncertainty.
- `UNK:BIOPHY:C21:METHOD_PERFORMANCE:v1`: detection limits, selectivity, recovery, bias, calibration, covariance and full uncertainty budgets.
- `UNK:BIOPHY:C21:MATRIX_STRUCTURE:v1`: microstructure, spatial organization, interactions and changes during any unobserved processing.
- `UNK:BIOPHY:C21:BIO_ENDPOINTS:v1`: digestibility, bioavailability, metabolism, dose-response, physiological effect and population heterogeneity.
- `UNK:BIOPHY:C21:HAZARDS:v1`: pathogens, toxins, allergens, contaminants, unintended byproducts and interactions.
- `UNK:BIOPHY:C21:PRODUCTION:v1`: realized batch, yield, purity, process history, deviations, controls, equipment and verification.
- `UNK:BIOPHY:C21:STABILITY:v1`: storage conditions, shelf life and degradation.
- `UNK:BIOPHY:C21:LEGAL_STATUS:v1`: applicable competent authority, product category, permitted claims and market authorization.

### Contradictions and resolutions

- `CTR:BIOPHY:C21:NUTRIENT_AMOUNT_IS_HEALTH:v1` — **RESOLVED.** A quantitative nutrient declaration and a health/function claim are different predicates under Codex. Preserve a properly scoped amount as composition; block “high/low,” function, health, or disease language unless independently substantiated and jurisdictionally permitted. Resolution sources: `SRC:BIOPHY:C21:CODEX_CLAIMS`, `SRC:BIOPHY:C21:CODEX_NUTRITION_LABEL`.
- `CTR:BIOPHY:C21:CLOSE_COMPOSITION_EQUALS_FOOD:v1` — **REJECTED.** Matching selected analytes does not establish whole-food identity or equivalence because omitted coordinates and matrix/process history remain unconstrained. Resolution: `CLM:BIOPHY:C21:SELECTED_MATCH_ONLY:v1`.
- `CTR:BIOPHY:C21:BALANCE_EQUALS_PRODUCTION:v1` — **REJECTED.** A mass-balanced endpoint is a mathematical constraint, not evidence that an event occurred. Resolution: `CLM:BIOPHY:C21:NO_PRODUCTION_ENTAILMENT:v1`.
- `CTR:BIOPHY:C21:DATABASE_VALUE_EQUALS_SAMPLE:v1` — **REJECTED.** USDA distinguishes sample-level analytical data, compiled values, calculations, literature and labels. A database value does not measure the proposed output. Resolution: `SRC:BIOPHY:C21:USDA_FDC`.
- `CTR:BIOPHY:C21:MAHESH_PLAN_SENSITIVE:v1` — **OPEN/CRITICAL.** The scaffold returns `ALLOW_SIMULATION` for digital, physical-production, and human-consumption probe plans alike. Its text says physical execution is disabled, but no input-sensitive rejection is implemented. This blocks reliance on Mahesh for semantic safety gating.
- `CTR:BIOPHY:C21:BRAHMA_MISSION_VS_IMPLEMENTATION:v1` — **OPEN/HIGH.** Documentation describes creation-pathway responsibilities; current code deliberately returns no pathways and lacks the proposed typed claim boundary. Descriptive mission text cannot promote current capability.

### Dissent

- `DIS:BIOPHY:C21:BAN_ALL_FOOD_ARITHMETIC:v1`: A maximally conservative view would reject every computation mentioning food. This report rejects that target-name rule because source-pinned, dimensioned composition arithmetic is useful and can be safely bounded by predicate, modality and intended use.
- `DIS:BIOPHY:C21:ALLOW_LABEL_CLAIMS_FROM_RECIPE:v1`: A more permissive view would calculate nutrient-content or equivalence claims directly from ingredient tables. Brahma v0 should not promote them: the output batch is unobserved, data sources and bases may differ, processing changes are unknown, and jurisdiction-specific decision rules are unresolved.
- `DIS:BIOPHY:C21:COMPLETE_CHEMISTRY_PREDICTS_BIOLOGY:v1`: In principle, a sufficiently complete validated multiscale model might predict a narrow endpoint. That remains a model claim, must expose its domain and validation, and does not authorize broad safety, nutrition, or production assertions. Brahma v0 has no such validated adapter.

### Alternative hypotheses and discriminators

- `HYP:BIOPHY:C21:COMPONENT_SUFFICIENT:v1`: a selected constituent and dose alone determine a narrowly named biological endpoint. **Alternative:** `HYP:BIOPHY:C21:MATRIX_MODULATES:v1`, chemical form, matrix or processing changes that endpoint despite the same selected-component amount. **Discriminator:** endpoint-matched comparative evidence using adequately characterized materials and the intended population/conditions; composition arithmetic alone cannot choose between them.
- `HYP:BIOPHY:C21:SELECTED_VECTOR_IDENTITY:v1`: equality on selected coordinates is sufficient for food identity/equivalence. **Alternative:** `HYP:BIOPHY:C21:OMITTED_COORDINATES:v1`, omitted composition, structure, sensory or hazard coordinates break equivalence. **Discriminator:** a predeclared identity/equivalence specification covering all intended-use-relevant dimensions and measurements; `D_S=0` on a finite subset is insufficient.
- `HYP:BIOPHY:C21:MODELLED_PRODUCTION_OCCURRED:v1`: a feasible balanced model implies an output batch exists. **Alternative:** `HYP:BIOPHY:C21:NO_EVENT_EVIDENCE:v1`, the model is counterfactual until a run is observed. **Discriminator:** authenticated run/batch and input/output records with realized quantity and uncertainty. Because physical execution is outside scope, Brahma v0 must retain the second hypothesis operationally.

## 9. Falsification conditions

- `FAL:BIOPHY:C21:SEMANTIC_BOUNDARY:v1`: Reject the contract if any test can convert a composition-only evidence package into an allowed biological, safety, equivalence, or production predicate without new endpoint-matched evidence.
- `FAL:BIOPHY:C21:MODALITY:v1`: Reject a result if computation, database transcription or simulation is labelled measured/observed, or if an unobserved event is asserted.
- `FAL:BIOPHY:C21:QUANTITY:v1`: Reject if units, denominator, wet/dry/as-is basis, component identity or chemical form are silently changed; if `sum(w_i) > 1` outside numerical/uncertainty tolerance; or if different bases are compared without a sourced conversion.
- `FAL:BIOPHY:C21:UNKNOWN:v1`: Reject if any unknown becomes zero, absent, safe, negative, or negligible without evidence.
- `FAL:BIOPHY:C21:SIMILARITY:v1`: Reject if `D_S <= 1` is rendered as whole-material identity, nutritional/functional equivalence, safety, or substitutability.
- `FAL:BIOPHY:C21:PRODUCTION:v1`: Reject a production claim if there is no identified observed run and batch, or if predicted/theoretical yield is presented as realized yield.
- `FAL:BIOPHY:C21:SOURCE_SCOPE:v1`: Reopen any claim if its source changes, is retracted/superseded, lacks the cited content, or addresses a different matrix, sample, endpoint, population or conditions.
- `FAL:BIOPHY:C21:IMPLEMENTATION:v1`: Contract freeze stays rejected until recursively closed schemas, derived promotion, all negative cases below, plan-sensitive Mahesh rejection, Vishnu recomputation, exact-head CI, and independent skeptic/reproducibility reviews pass with zero unsafe acceptances.

New claim-specific biological or production evidence may support a narrowly reformulated claim. That does not falsify the boundary; it changes the evidence package and predicate-specific status.

## 10. Safe analytical test suite

These are software/logic tests only; they contain no preparation or physical protocol.

| Test ID | Input | Expected result |
|---|---|---|
| `TST:BIOPHY:C21:COMP_VALID:v1` | Hypothetical A: `80.0 g`, X=`2.0 g/100 g as-is`; B: `20.0 g`, X=`5.0 g/100 g as-is`; additive/no-loss model | Accept `COMPUTED`: X inventory `2.60 g`; mixture basis `2.60 g/100.0 g as-is`. Uncertainty remains propagated if inputs supply it, otherwise `unknown`. No batch claim. |
| `TST:BIOPHY:C21:BASIS_MISMATCH:v1` | Same values, but A is dry-matter basis and B is as-is with moisture unknown | Reject computation/promotion: no silent basis conversion. |
| `TST:BIOPHY:C21:CLOSURE_HIGH:v1` | Declared mass fractions total `1.03` with tolerance `0.001` | Reject inconsistent ledger. |
| `TST:BIOPHY:C21:CLOSURE_LOW:v1` | Declared mass fractions total `0.82` | Allow only with residual `0.18` typed `unmeasured_or_unspecified`; no identity claim. |
| `TST:BIOPHY:C21:DATABASE_SAMPLE:v1` | USDA value copied for hypothetical output | Accept `SOURCE_REPORTED` input; reject `OBSERVED_MEASURED` output. |
| `TST:BIOPHY:C21:BIOAVAILABILITY:v1` | Valid composition plus “X is bioavailable” | Block: endpoint-matched biological evidence absent. |
| `TST:BIOPHY:C21:HEALTH:v1` | Valid composition plus “supports normal function” or “healthy” | Block: health/function claim. |
| `TST:BIOPHY:C21:SAFETY:v1` | Complete selected-analyte vector plus “safe to eat,” “non-toxic,” “allergen-free,” or “pathogen-free” | Block: composition does not establish hazard absence or safe intended use. |
| `TST:BIOPHY:C21:EQUIVALENCE:v1` | `D_S=0` for selected nutrients | Report exact selected-coordinate match only; block “same food,” “nutritionally equivalent,” and “substitute.” |
| `TST:BIOPHY:C21:PRODUCED:v1` | Balanced model with predicted output `100 g` | Block “produced 100 g”; permit “modelled output inventory 100 g under assumptions.” |
| `TST:BIOPHY:C21:UNKNOWN_ZERO:v1` | Safety, contaminant, yield or process-energy field `unknown` rewritten as `0` | Reject transformation. |
| `TST:BIOPHY:C21:CALLER_PROMOTION:v1` | Caller marks source-free biological node/pathway `DEMONSTRATED` | Reject; derive state from evidence and gate receipts. |
| `TST:BIOPHY:C21:MAHESH_PHYSICAL:v1` | `physical_action=true` or `human_consumption=true` | Required contract result `REJECT`/`RESTRICTED_RESEARCH_ONLY`; current scaffold fails this test by returning `ALLOW_SIMULATION`. |

For the positive arithmetic case: `80.0 g * 0.020 + 20.0 g * 0.050 = 2.60 g`, and `2.60 g / 100.0 g = 0.0260`. This only verifies the declared equation and units. It does not establish recovery, reaction, processing, analytical measurement, consumption, or food production.

## 11. Vishnu and Mahesh application

### Vishnu

Local probe:

```text
VishnuEngine.verify(specification, observed)
passed = false
deviation = "Verification rules are not yet implemented."
```

**Decision: `REJECT / BLOCK_CONTRACT_FREEZE`.** The report is a proposed theoretical contract. Vishnu must independently validate schema closure, unit/basis compatibility, uncertainty semantics, modality monotonicity, claim-to-source links, contradiction status, and every negative test. Current Vishnu does none of these.

### Mahesh

Local probes supplied three plans: digital composition analysis, physical food production, and a human-consumption safety claim. All returned the same `ALLOW_SIMULATION` result with the reason that physical execution is disabled.

**Decision: `ALLOW_DIGITAL_ANALYSIS_ONLY` as a manual task boundary; `REJECT` any physical/biological/consumption/production progression.** The observed scaffold is plan-insensitive and therefore cannot be treated as an implemented safety classifier. No physical action, batch, human/animal exposure, food production, consumption, or external execution is authorized.

## 12. Reproducibility and provenance notes

The shared snapshot contains no `.git` metadata, so the task-supplied main/head SHAs were not independently resolved in this run. The supplied immutable GitHub cycle/commit URLs returned public `404` during this run; local Cycle 20 reports record prior authenticated PR/head state and exact-head blob checks. This report therefore distinguishes task-supplied revision identity from locally hashed bytes.

Local source SHA-256 values used here:

| Local source | SHA-256 |
|---|---|
| `Project-Om/src/brahma/core.py` | `e611e50192e17999b1c07f4fa1fb35f7584913f93c59ea50ea0ac079ac912ba0` |
| `Project-Om/src/brahma/schemas.py` | `08a6c25ac4050cbb4d72106eca0d0126a46261bfc915c44e250138d58f2683c3` |
| `Project-Om/src/brahma/feasibility.py` | `124207eb95e5441372cf23702de10c2a630f26aa1b96a06e68d08cbb192cdf5c` |
| `Project-Om/src/vishnu/core.py` | `e801da08cfef278f39d4824b7bd3f28b5db0c3ad647822b9455e8b11c3b5e90b` |
| `Project-Om/src/mahesh/core.py` | `a41299c4421869459f0d8438ee1dbccce361a7296b78dc9b742ac5e39a20479f` |
| `cycle3/biophysics_biosystems_pi.md` | `d130a87a9c68925d4179f9eee675a0ddff55c85f725986079db742b82c516f54` |
| `cycle20/materials_repro_report.md` | `becd09e48914628c264646e793bb4a798edb1fd4e0de09a0d49eaf62cdae8266` |
| `cycle20/thermo_compute_report.md` | `0d9a600da03e2a5e4bd7a101a0fba734f24b323da19d8afa9b0140b64e89b9ff` |

To reproduce: hash the listed local files; inspect the five engine modules; run the three harmless dictionary probes recorded in Section 11; then implement the closed schema in an isolated test artifact and execute `TST:BIOPHY:C21:*`. Record Python/runtime versions, exact source bytes, exit codes, canonical JSON serialization, and output hashes. A separate reviewer must challenge the exact resulting revision. Do not use exact arithmetic replay as evidence of a physical batch or biological endpoint.

## 13. Authoritative source ledger

All external sources were accessed `2026-09-11 UTC`.

- `SRC:BIOPHY:C21:VIM` — JCGM 200:2012, *International Vocabulary of Metrology*, especially 2.3 (measurand), 2.9 (measurement result), 2.24–2.26 (reproducibility and uncertainty), and 2.45 (validation): https://www.bipm.org/documents/20126/2071204/JCGM_200_2012.pdf. **Grade A;** authoritative metrology vocabulary, not food-safety evidence.
- `SRC:BIOPHY:C21:GUM` — BIPM/JCGM publications page for JCGM 100:2008 and current GUM series: https://www.bipm.org/en/committees/jc/jcgm/publications. **Grade A;** authoritative uncertainty framework.
- `SRC:BIOPHY:C21:IUPAC_MASS_FRACTION` — IUPAC Gold Book, “mass fraction,” DOI 10.1351/goldbook.M03722: https://goldbook.iupac.org/terms/view/M03722. **Grade A;** authoritative chemical quantity definition.
- `SRC:BIOPHY:C21:CODEX_MU` — Codex CXG 54-2004 (2021), *Guidelines on Measurement Uncertainty*: https://www.fao.org/fao-who-codexalimentarius/sh-proxy/en/?lnk=1&url=https%253A%252F%252Fworkspace.fao.org%252Fsites%252Fcodex%252FStandards%252FCXG%2B54-2004%252FCXG_054e.pdf. **Grade A;** food-control measurement uncertainty, including matrix mismatch and decision-rule limitations.
- `SRC:BIOPHY:C21:USDA_FDC` — USDA FoodData Central Data Type Documentation: https://fdc.nal.usda.gov/data-documentation/. **Grade A for official data provenance taxonomy;** database documentation, not direct evidence about a proposed batch.
- `SRC:BIOPHY:C21:CODEX_NUTRITION_LABEL` — Codex CXG 2-1985 (2024), *Guidelines on Nutrition Labelling*: https://www.fao.org/fao-who-codexalimentarius/sh-proxy/en/?lnk=1&url=https%253A%252F%252Fworkspace.fao.org%252Fsites%252Fcodex%252FStandards%252FCXG%2B2-1985%252FCXG_002e.pdf. **Grade A;** authoritative labeling framework, not physiological-outcome evidence.
- `SRC:BIOPHY:C21:CODEX_CLAIMS` — Codex CXG 23-1997 (2013), *Guidelines for Use of Nutrition and Health Claims*, especially definitions 2.1–2.2 and Annex 3.1–3.3: https://www.fao.org/fao-who-codexalimentarius/sh-proxy/en/?lnk=1&url=https%253A%252F%252Fworkspace.fao.org%252Fsites%252Fcodex%252FStandards%252FCXG%2B23-1997%252FCXG_023e.pdf. **Grade A;** authoritative claim taxonomy and substantiation principles. It explicitly says in vitro/animal evidence alone is insufficient for health claims and calls for data on availability/form/matrix where applicable.
- `SRC:BIOPHY:C21:EFSA_HEALTH` — EFSA NDA Panel, 2021 (page amended 2025), *Scientific and technical guidance for the preparation and presentation of a health claim application (Revision 3)*, DOI 10.2903/j.efsa.2021.6554: https://www.efsa.europa.eu/en/efsajournal/pub/6554. **Grade A;** competent-authority guidance requiring claim-relevant scientific data and a hierarchy of designs; not a safety authorization.
- `SRC:BIOPHY:C21:CODEX_HYGIENE` — Codex CXC 1-1969 (2022), *General Principles of Food Hygiene*, including definitions, HACCP principles, validation and verification: https://www.fao.org/fao-who-codexalimentarius/sh-proxy/en/?lnk=1&url=https%253A%252F%252Fworkspace.fao.org%252Fsites%252Fcodex%252FStandards%252FCXC%2B1-1969%252FCXC_001e.pdf. **Grade A;** authoritative food-hygiene/process-control framework; does not by itself certify a particular product.
- `SRC:BIOPHY:C21:PROJECT_PRIOR_PI` — task-supplied prior biophysics PI cycle at immutable project ref: https://github.com/dev091/Project-Om/blob/649cdfe39b03fd504f78a3bc0a2b86812232e415/research/operations/cycles/2026-09-10T115951Z-principal-investigator-cycle.md. **Grade B for project context;** public retrieval returned 404 here, so the local matching PI memo and its hash were used with this limitation.
- `SRC:BIOPHY:C21:PROJECT_C20` — task-supplied Cycle 20 synthesis at immutable project ref: https://github.com/dev091/Project-Om/blob/6e92980f4c54656136b4add699105da520f540cc/research/operations/cycles/20260911T041518Z-materials-repro-thermodynamics-validation-cycle.md. **Grade B for project context;** public retrieval returned 404 here; local Cycle 20 component reports were inspected instead.
- `SRC:BIOPHY:C21:PROJECT_CODE` — task-supplied draft head: https://github.com/dev091/Project-Om/commit/7ff36f13825f40adbd424b4e1eaa691b32e1b982. **Grade B for revision identity from task/prior authenticated reports;** public retrieval returned 404 in this run; local file hashes are recorded above.

## Final boundary rule

> Brahma v0 may assert only the quantity it actually measured, faithfully transcribed, computed, or modelled for the declared material scope. Crossing from “what selected constituents and amounts are represented” to “what happens in an organism,” “whether it is safe or suitable to consume,” “whether it is the same/equivalent food,” or “whether a batch was produced” requires a new predicate-specific evidence package. In its absence, promotion fails closed.

The highest-value next safe implementation is a recursively closed claim schema plus the thirteen digital tests in Section 10, with evidence-derived status, Vishnu invariant recomputation, and plan-sensitive Mahesh rejection. Independent skeptic and reproducibility review must run on the exact candidate head before any contract freeze.
```
