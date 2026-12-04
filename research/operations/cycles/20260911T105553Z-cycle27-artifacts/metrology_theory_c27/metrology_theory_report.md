# Cycle 27 metrology/verification theorist report

## Identity and decision

- `team_id`: `metrology_verification`
- `role`: `theorist`
- `task_id`: `phase1-initial/metrology_verification::theorist`
- Reviewed main context: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Reviewed draft PR context: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- Operations-state input blob: `d900151d58d55056211a6bab653c2ea024968410`
- Review date: `2026-09-11` UTC

**Decision: `REJECT_CONTRACT_FREEZE`; analytical/digital work only.** The one-mole water ledger is numerically reproducible under its pinned values and closed chemistry manifest. It is not a metrologically complete measurement package and does not yet satisfy the Phase 1 stored-manifest reproducibility gate at contract-freeze strength. Evaluated reference values, a historical primary experiment, deterministic arithmetic, modeled endpoints and any future physical sample measurements must be separate typed records. The current artifact lacks retrieved-source byte identities, exact-head software/dependency/environment binding, a full uncertainty budget, covariance/coverage semantics, and a conformity decision rule with a guard band. No physical water creation, sample measurement, device result or quantum calculation is claimed.

## Current authoritative source check

All URLs below were accessed on `2026-09-11`. The browsing interface exposed page text and metadata but not the original response bytes. Therefore `content_sha256` remains `null`; this is evidence for blocker `CTR-MET-C27-SOURCE-BYTES-001`, not permission to fabricate a digest.

| Source ID | Source and URL | What it supports | Grade and limitation |
|---|---|---|---|
| `SRC-MET-C27-001` | [BIPM JCGM publication register](https://www.bipm.org/en/committees/jc/jcgm/publications) | Current official register lists JCGM 100:2008, Amendment 1:2026, JCGM 106:2012, GUM-1:2023, GUM-5:2026, GUM-6:2020 and JCGM 200:2012. | **A / authoritative register, high confidence.** It establishes document identity/current availability, not a water value. |
| `SRC-MET-C27-002` | [JCGM 100:2008(E), GUM](https://doi.org/10.59161/JCGM100-2008E) | Measurement models, standard uncertainty, propagation including covariance, expanded uncertainty and coverage factor. | **A / normative metrology guide, high confidence.** No source-byte hash was captured. The 2026 nonlinearity amendment is current but immaterial to this linear one-mole arithmetic. |
| `SRC-MET-C27-003` | [JCGM 106:2012](https://doi.org/10.59161/JCGM106-2012) | Conformity decisions must distinguish specification/tolerance and acceptance intervals and account for measurement uncertainty and decision risk; a guard band is not the same thing as a numerical regression tolerance. | **A / normative metrology guide, high confidence.** No source-byte hash was captured. |
| `SRC-MET-C27-004` | [JCGM 200:2012, VIM](https://doi.org/10.59161/JCGM200-2012) | Stable concepts for measurand, calibration, measurement repeatability/reproducibility and metrological traceability. | **A / normative vocabulary, high confidence.** No source-byte hash was captured. |
| `SRC-MET-C27-005` | [NIST Policy on Metrological Traceability](https://www.nist.gov/calibrations/traceability) | NIST states traceability is a property of a measurement result related to a reference through a documented unbroken calibration chain, each step contributing uncertainty; traceability alone does not guarantee fitness for purpose. Page says updated `2024-06-17`. | **A / authoritative policy, high confidence.** It does not confer traceability on Project Om. |
| `SRC-MET-C27-006` | [NIST Chemistry WebBook SRD 69 — H2O condensed phase](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2) | Formula `H2O`, molecular weight `18.0153`; evaluated `Delta_f H degree_liquid = -285.830 +/- 0.040 kJ/mol`, CODATA Review. | **A- / authoritative evaluated reference data, high confidence for transcription.** This is not a new measurement; the page does not establish the plus/minus interval's coverage factor/probability or covariance. |
| `SRC-MET-C27-007` | [National Bureau of Standards, *The Heat of Formation of Water*](https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf) | Historical primary calorimetry supports liquid-water reaction sign and approximately `285.890 kJ/mol` heat-liberation scale at `25 degC`, `1 atm`, across 18 experiments, as already pinned in the repository manifest. | **B / primary experimental report.** Supports sign/phase/scale, not the exact modern evaluated value and not a Project Om replication. |

## Typed contract

`measurement_verification_contract.schema.json` is a closed JSON Schema candidate. Its core rule is that each material claim is one of five non-interchangeable classes:

1. `evaluated_reference_value` — a transcribed authority value with immutable retrieved source bytes; no local instrument/sample identity.
2. `primary_measurement` — a reported measurement from a primary source, retaining that source's method/sample/instrument scope rather than rebranding it as a local result.
3. `analytical_result` — exact/finite-precision calculation from identified inputs and equations; no sample or instrument identity.
4. `model_result` — solver output with model, version, convergence and input provenance; not observation.
5. `physical_sample_measurement` — a Project Om measurement requiring sample/batch/custody, instrument/configuration/firmware, calibration chain, repeatability and uncertainty evidence.

The candidate requires a defined measurand, unit, reference state, phase, `isotope_status=UNRESOLVED`, source-byte SHA-256, method identity, complete provenance, explicit uncertainty status, decision status, limitations and unknowns. For instrument-derived records it additionally requires a documented calibration chain and complete uncertainty. If uncertainty is incomplete or is only an exact-arithmetic designation, the decision is forced to `NOT_EVALUATED`; it cannot silently become `CONFORMING`.

`water_acceptance_matrix.json` applies 23 criteria to the current water package: **6 PASS, 6 PARTIAL, 8 FAIL, 3 NOT_APPLICABLE**. All 8 failures are freeze-required. Instrument/sample/repeatability fields are not applicable only because no measurement was performed; that is not evidence that a physical benchmark passed.

## Independent analytical recomputation

Classification: **analytical calculation**, not measurement and not simulation. Exact rational atom accounting and base-10 decimal arithmetic were performed without importing the repository evaluator for the numerical reconstruction.

Given the stipulated endpoint

`1 mol H2(g) + 0.5 mol O2(g) -> 1 mol H2O(l)` at `298.15 K`, `1 bar`:

- H atom residual: `-1*2 + 1*2 = 0`
- O atom residual: `-0.5*2 + 1*1 = 0`
- Input mass: `1*2.01588 + 0.5*31.9988 = 18.01528 g`
- Product mass: `1*18.0153 = 18.0153 g`
- Conventional-molar-mass rounding residual: `+0.00002 g`
- System enthalpy change from the evaluated reference: `-285.830 kJ`
- Heat to surroundings under the pinned sign convention: `+285.830 kJ`
- Minimum electricity: `null`
- Upstream energy: `null`
- Isotope composition: `UNRESOLVED`

The reported reference interval `0.040 kJ/mol` is `40,000` times the `0.000001 kJ` arithmetic regression tolerance. This ratio demonstrates why the latter cannot be called physical uncertainty. Coverage factor, coverage probability and covariance remain unknown, so no uncertainty-aware conformity decision is made. The conversion/yield is stipulated; kinetics, purity, apparatus and physical production remain untested.

## Verification actually run

Commands and exact observed results:

```text
cd Project-Om
PYTHONDONTWRITEBYTECODE=1 python -m unittest tests.test_water_reference -v
# Ran 13 tests in 0.077s — OK

PYTHONDONTWRITEBYTECODE=1 python -m src.simulation.water_reference > /tmp/met-c27-water.json
cmp -s /tmp/met-c27-water.json research/cycles/2026-09-10-water-reference-output.json
# exit 0; byte-identical CLI payload and stored golden

python [independent Fraction/Decimal reconstruction]
# H residual 0; O residual 0; 18.01528 g input; 18.0153 g water;
# +0.00002 g residual; -285.830 kJ system; +285.830 kJ surroundings;
# 0.040 / 0.000001 = 40000

python [JSON parse of candidate schema, matrix and recomputation]
# all three VALID_JSON

python [JSON Schema meta-validation]
# ERROR ModuleNotFoundError: No module named 'jsonschema'
```

The schema therefore has syntax-level JSON validation only in this task environment. No package was installed. The required full repository gate was not rerun to avoid duplicate testing; Cycle 26's latest supplied evidence remains **79 pass plus one `fastapi` import error**, so it is not green.

Local export file hashes:

```text
a129fed47b37e03553ec113423fb279302d7e70c5d676d64d6ffa5594560256e  benchmarks/water_reference.json
2f9ec42482fc710d6af46b502d9e9c6f05a8e15bbc546f1e288cbd082189b5df  src/simulation/water_reference.py
9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6  research/cycles/2026-09-10-water-reference-output.json
facbc4934f99b4995a7ded390e45b017afecc664df173a0981dc1d1f6eeed70d  tests/test_water_reference.py
93cd29a782e65033dd39f94f0f530a13797ad1429952e331323cc91b8384e36e  requirements.txt
```

`git -C Project-Om rev-parse HEAD` returned `fatal: not a git repository`. The exact main and PR SHAs above are supplied authenticated context, but this local export cannot independently prove which commit its bytes came from. File hashes are preserved without turning that context into a false local-Git claim.

## Claims, assumptions and contradictions

### Claims

- `CLM-MET-C27-001` — **Demonstrated analytical result; high confidence:** current pinned arithmetic gives zero atom residuals, `18.01528 g` input, `18.0153 g` product, `+0.00002 g` rounding residual and `-285.830 kJ` system enthalpy. Evidence: independent reconstruction and 13/13 focused tests.
- `CLM-MET-C27-002` — **Demonstrated software behavior; high confidence:** the current CLI output is byte-identical to the stored golden in this environment. This is software reproducibility, not measurement repeatability.
- `CLM-MET-C27-003` — **Evaluated reference transcription; high confidence:** NIST SRD 69 currently presents `-285.830 +/- 0.040 kJ/mol` for liquid-water formation enthalpy and `18.0153` molecular weight. It is evaluated data, not a Project Om measurement.
- `CLM-MET-C27-004` — **Contract audit; high confidence:** current artifacts lack source-byte identity, exact-head execution provenance, complete uncertainty/covariance and a JCGM-106-style decision rule. A freeze would be fail-open.
- `CLM-MET-C27-005` — **Boundary claim; high confidence:** no physical sample, device, instrument, yield or production evidence exists. Physical feasibility is not established.

### Assumptions

- `ASM-MET-C27-001` — Existing H2/O2 feedstock and exactly one-mole endpoint are stipulated; rate and yield are not predicted.
- `ASM-MET-C27-002` — Reference endpoints are `298.15 K`, `1 bar`, with H2/O2 gas and H2O liquid; only pressure-volume work and heat-positive-into-system convention apply.
- `ASM-MET-C27-003` — Conventional formula molar masses are used. Sample-specific isotope composition is not known and remains `UNRESOLVED`.
- `ASM-MET-C27-004` — Decimal/Fraction arithmetic error is negligible relative to source uncertainty; the regression tolerance is not an uncertainty estimate.
- `ASM-MET-C27-005` — An analytical benchmark can be valid without physical calibration evidence only if the contract explicitly forbids measurement/physical promotion and binds source/code bytes.

### Contradictions and blockers

- `CTR-MET-C27-SOURCE-BYTES-001` — URLs and values are pinned, but retrieved bytes are absent; external evidence can change without changing the manifest.
- `CTR-MET-C27-EXACT-HEAD-001` — Manifest and golden lack Git/evaluator/dependency/environment bindings; local export has no `.git` identity.
- `CTR-MET-C27-UNCERTAINTY-001` — `+/-0.040 kJ/mol` is retained, but coverage factor, probability, component budget and covariance are unknown; it cannot support a conforming/nonconforming decision.
- `CTR-MET-C27-DECISION-001` — `1e-6 kJ` and `0.0001 g` are arithmetic regression tolerances, not uncertainty-derived acceptance intervals or guard bands.
- `CTR-MET-C27-CLASS-001` — Source/result classes are described in prose but not enforced record-by-record; a future consumer could promote calculation or historical measurement into a current physical result.
- `CTR-MET-C27-SCHEMA-TOOL-001` — Candidate JSON parses, but Draft 2020-12 meta-validation could not execute because `jsonschema` is absent.
- `CTR-MET-C27-FULL-GATE-001` — Latest supplied full-suite gate is not green due to missing `fastapi`.

### Dissent

- `DIS-MET-C27-001` — “13/13 tests and byte-identical golden” is sufficient for a **narrow deterministic ledger regression**, but not for scientific contract freeze. Tests validate current code expectations; they do not establish immutable external evidence, uncertainty-aware measurement acceptance or physical creation.
- `DIS-MET-C27-002` — Physical calibration/sample fields need not block an explicitly analytical benchmark. They must be machine-null and promotion-safe. Requiring invented instrument data would be worse than preserving `NOT_APPLICABLE`.

## Falsification conditions

- `FAL-MET-C27-001`: reject the arithmetic claim if independent exact reconstruction changes any atom balance, mass, residual, enthalpy or sign.
- `FAL-MET-C27-002`: reject reproducibility if the exact stored manifest/evaluator/source/dependency/environment identities do not regenerate the asserted canonical payload.
- `FAL-MET-C27-003`: reject reference transcription if archived source bytes do not contain the cited quantity, unit, phase, reference state and uncertainty statement.
- `FAL-MET-C27-004`: reject any measurement claim lacking a defined measurand, sample/batch/custody, instrument/configuration, valid calibration chain and complete uncertainty.
- `FAL-MET-C27-005`: reject conformity if uncertainty status is incomplete, covariance is unresolved where material, or the decision rule/guard band was not fixed before seeing the result.
- `FAL-MET-C27-006`: reject physical/engineering promotion if device/upstream energy is non-null without a bounded process and evidence, or if isotope identity is inferred from conventional formula mass.

## Vishnu, Mahesh and next implementation test

- **Vishnu: `REJECT`.** Arithmetic and focused software checks pass, but freeze-critical provenance, uncertainty, decision-rule, schema-validation and full-gate evidence fail.
- **Mahesh: `DIGITAL_ONLY`.** Local analysis/schema work is permitted. Any sample acquisition, reaction, apparatus, instrument control or physical validation remains blocked; no physical claim was produced.
- **Phase 1: `IN_PROGRESS`.** Do not check the first safe benchmark or no-import-failures exit gates.

Highest-value next implementation test: integrate a strict `MeasurementVerificationPackage` adapter before benchmark acceptance, archive and hash each retrieved authoritative source, bind exact Git/evaluator/dependency/environment identities, and add negative tests proving that (a) result-class promotion, (b) missing measurand/unit/reference state, (c) unknown coverage/covariance with `CONFORMING`, (d) missing measurement sample/instrument/calibration identity, and (e) unguarded tolerance decisions all fail closed. Then validate the schema with a pinned validator and rerun focused plus required full gates on the exact review head.
