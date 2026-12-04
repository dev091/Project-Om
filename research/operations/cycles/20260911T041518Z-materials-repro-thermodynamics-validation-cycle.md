# Cycle 20 — Materials reproducibility and thermodynamics validation

- Cycle ID: `20260911T041518Z-materials-repro-thermodynamics-validation-cycle`
- Completed at: `2026-09-11T04:15:18Z`
- Scope: bounded local analytical/digital work only; no physical experiment, equipment action, paid model/API, external contact, or merge
- Main revision: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Draft PR #1 exact head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- Operations pre-cycle state blob: `effd2f2434452f3e8f10c5a1f44589121ddd823c`
- Lifecycle start commit: `36ffa4dfa446f2811b25c08c7725ed71211c33cf`
- Lifecycle running-state blob: `266441bb9494ad03e7eaae2f4cca31c0dd8c677e`
- Prior cycle: <https://github.com/dev091/Project-Om/blob/d729bb784f1719f720734ee2e8a66ebb4f524ec1/research/operations/cycles/20260911T032941Z-materials-challenge-thermodynamics-cycle.md>

## Selection and dependency decision

The oldest queued PNA synthesizer remained blocked by its failed reproducibility dependency. The oldest three ready tasks were therefore selected:

| Task | Actual runtime | Run ID | Status |
|---|---|---|---|
| `phase1-initial/materials_condensed_matter::reproducibility_reviewer` | `/root/materials_repro_c20` | `20260911T0404Z-materials-repro` | completed with returned output |
| `phase1-initial/thermo_energy_statistical::computational_scientist` | `/root/thermo_compute_c20` | `20260911T0404Z-thermo-compute` | completed with returned output |
| `phase1-initial/thermo_energy_statistical::experimentalist` | `/root/thermo_experimental_c20` | `20260911T0404Z-thermo-experimental` | completed with returned output |

A pre-runtime thread-store decode error occurred before the experimentalist retry created a runtime; it is not counted as a role execution or task failure. The successful bounded retry above returned a complete report.

## Council synthesis

1. **Materials reproducibility is CONDITIONAL.** Cycle 18/19 artifact hashes and six exact-head files authenticated; compute replay was 15/15, experimental replay 27/27, deterministic outputs 25/25, targeted tests 17/17 and full suite 82/82 PASS. The corrected COD 9003308 arithmetic independently reproduced: `a=5.6401 Å`, `V=179.415687049201 Å³`, `ρ=2.163620947509 g/cm³`. Raw CIF bytes were absent locally, the corrected record is not repository-integrated, uncertainty/sample properties remain unresolved, and the prior 9/9 metadata plus 23/23 generic Brahma fail-open findings remain open.
2. **Thermodynamic typed ledger passed in isolation.** The computational role separated evaluated `ΔrH°=-285.830±0.040 kJ/mol` and `ΔrG°=-237.141 kJ/mol`, derived `ΔrS°=-163.3060 J/(mol·K)`, and conditional modeled ideal-gas `ΔPV=-3.718435544403582759 kJ/mol`, `ΔrU°=-282.111564455596417241 kJ/mol`. All actual electricity, upstream, feedstock, separation, compression, transport, control, loss and rest-energy fields remain `null`. Its 24/24 negative controls and 31/31 relevant tests passed.
3. **Independent digital challenge preserved a rounding boundary and governance defect.** The experimental role rejected 24/24 narrow invalid mutations, produced one semantic hash over 25 deterministic replays, and passed 13/13 targeted plus 82/82 full tests. Its derived `ΔG=-237.1403161 kJ/mol` differs from the tabulated evaluated `-237.141 kJ/mol` by 0.0006839 kJ/mol because rounded `ΔH` and `ΔS` were recombined; it does not replace the evaluated reference. Generic Brahma planned all 24 mutations as `SPECULATIVE`, not thermodynamically validated. A physical-labeled negative-control plan received the same `ALLOW_SIMULATION` classification, exposing plan-insensitive Mahesh governance.
4. **Stable open contradiction `CTR-THM-C20-001`:** evaluated `ΔG°` and a value derived from rounded `ΔH°-TΔS°` are not numerically identical. Resolution requires preserving both provenance/type labels and a declared rounding/uncertainty reconciliation rule; silent substitution is forbidden.
5. **Stable open contradiction `CTR-GATE-C20-001`:** local validators fail closed, while generic Brahma/Mahesh integration is still advisory or plan-insensitive. Passing unit tests cannot promote scientific evidence or authorize physical execution.

## Vishnu and Mahesh gates

- **Vishnu: REJECT CONTRACT FREEZE.** Materials source-byte authentication/integration, generic Brahma fail-open regressions, integrated typed ledgers, immutable provenance, and exact-head independent re-review remain incomplete.
- **Mahesh: simulation/analysis only.** Physical action remains blocked. The plan-insensitive `ALLOW_SIMULATION` response to a physical-labeled negative control is an actionable governance defect, not permission.
- Phase 1 remains **IN PROGRESS**.

## Artifact hashes

- Materials report: `becd09e48914628c264646e793bb4a798edb1fd4e0de09a0d49eaf62cdae8266`
- Materials results: `963ed01665e5f45dc184eb086023b6ba86780d56f565813c47b62765b352e981`
- Materials harness: `8da7ce39a04aaca5db0ae2ae8721ccf7f9cab9445541ea8a2148ef0567addf28`
- Thermodynamics computational report: `0d9a600da03e2a5e4bd7a101a0fba734f24b323da19d8afa9b0140b64e89b9ff`
- Thermodynamics computational results: `fe42d3f183a3199fcebf6b095e61f3e2598769705c0c3cd481a6107d19481b97`
- Thermodynamics computational harness: `b2b95bfa983180efc6130d3d2d9b1462ade3082985bdb77d885cb79b84ee9dd8`
- Thermodynamics digital experimental report: `e1ade37fa2175a258f24b85a26b36da1d15624b282d0c28ece22594d1a5b3022`
- Thermodynamics digital experimental results: `3bd1190720c3a246ebc05a08d64fee19dd686da2abd7d05c8dfa1daea928d645`
- Thermodynamics digital experimental harness: `3c4270f42dcc0361fc37f0a55055619057d46a1af861a736f186d1baf2adfabe`
- Thermodynamics semantic replay hash: `3cad874fe1287a52e5ca5b17f8002aa3a170cbb799bccd92bab67f23d325c2d7`

## Next bounded work

Materials synthesis is now dependency-ready, but it must remain constrained by the rejected freeze. Next thermodynamics roles are literature review, skeptic, reproducibility review, then synthesis. The highest-value build remains a tested draft-PR increment integrating typed materials/thermodynamic/provenance ledgers and decisive attack regressions, followed by exact-head independent review.



---

## Preserved artifact: `cycle20/materials_repro_report.md`

```markdown
# Materials/Condensed Matter reproducibility review — NaCl B1 benchmark

## Execution identity and decision

- `task_id`: `phase1-initial/materials_condensed_matter::reproducibility_reviewer`
- `team_id`: `materials_condensed_matter`
- `role`: `reproducibility_reviewer`
- `question`: Define a second safe inert-material computational benchmark and its required structure and phase metadata.
- `source_main`: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- `source_pr_head`: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- `execution_mode`: independent, bounded, local analytical replay; repository and external systems read-only
- `physical_actions`: `0`
- `source_access_date`: 2026-09-11 UTC

**Artifact reproducibility: CONDITIONAL.** Byte authentication, the historical Cycle 18 digital arithmetic, stored controls, Cycle 19 adversarial findings, and an independent recomputation of the corrected COD 9003308 cell all reproduced. The narrow digital arithmetic is reproducible. The corrected `a=5.6401 Å` COD 9003308 target is not yet repository-integrated, its raw CIF bytes were not present locally for a second byte-hash verification, lattice/condition uncertainty is absent, and sample purity/defects/hydration/isotopes are unresolved. Therefore the empirical ambient/sample benchmark is **not certified**, Vishnu freeze is **REJECTED**, and Mahesh remains **digital simulation/analysis only**.

The obsolete Cycle 18 `a=5.62 Å` fixture was replayed only to authenticate historical behavior. It is not silently reused or promoted as the nominal 298.15 K/0 kPa target.

## Source and evidence ledger

| Source ID | URL / object | Support | Grade and limitation |
|---|---|---|---|
| `SRC-MAT-R20-001` | https://www.crystallography.net/cod/9003308.html and https://www.crystallography.net/cod/9003308.cif | Cycle 19 directly inspected archive record: NaCl B1, `Fm-3m` No. 225, `Z=4`, `a=5.6401 Å`, nominal `T=298.15 K`, nominal `P=0 kPa`; recorded CIF SHA-256 `42b80e8b...e4923`. | **A-/B+ archival primary-data transcription.** Same evidence lineage as Walker et al.; raw CIF bytes were not available in this local replay, so the recorded raw hash was not independently re-derived. |
| `SRC-MAT-R20-002` | https://rruff.info/doclib/am/vol89/AM89_204.pdf | Walker et al. (2004), underlying condition-tagged diffraction source. | **A-/primary**, but same lineage as COD 9003308; reported PDF hash `729ab187...c6939` was not re-derived because bytes were unavailable locally. |
| `SRC-MAT-R20-003` | https://www.crystallography.net/cod/1000041.html and https://www.crystallography.net/cod/1000041.cif | Independent 1965 NaCl B1 symmetry/site lineage; `a=5.62 Å` without condition/uncertainty metadata. | **A-/primary archival record** for topology; not condition-complete and not an ambient lattice target. |
| `SRC-MAT-R20-004` | https://webbook.nist.gov/cgi/cbook.cgi?ID=C7647145&Mask=2 | CAS `7647-14-5`, conventional molar mass `58.443 g/mol`, evaluated solid thermochemistry. | **A/evaluated**; identity/thermochemistry, not crystallographic replication or device energy. |
| `SRC-MAT-R20-005` | https://www.bipm.org/en/measurement-units/si-defining-constants | Exact `N_A=6.02214076×10^23 mol^-1`. | **A/exact SI defining constant.** |
| `SRC-MAT-R20-006` | GitHub PR #1 exact head and workflow run `34507636029` | Code bytes and historical exact-head CI state. | **A for software provenance**; not empirical materials evidence. |

COD 9003308, Walker/AMCSD/RRUFF and the related AFLOW display are one evidence lineage, not independent measurements. COD 1000041 independently corroborates B1 symmetry/site topology, but not the 298.15 K lattice value. NIST independently supports identity/molar mass, not structure.

## Authentication and exact-head provenance

All 11 relevant stored Cycle 18/19 reports, harnesses, and results matched their expected SHA-256 values before replay:

| Artifact | SHA-256 |
|---|---|
| `cycle18/materials_compute_harness.py` | `8179b526ee48b31f081c6393211ff5a16815d1abb392af3d6c44b60b45afdcac` |
| `cycle18/materials_compute_results.json` / stdout | `9d0fcb6b64eae64648a89556a4f1f0de9b3edc8c7e18dde89b6b29bcd58386ec` |
| `cycle18/materials_compute_report.md` | `0383f90971e9db1522d8e4e940f38103648486386d14ea68853ef1b83b7126ea` |
| `cycle18/materials_experimental_harness.py` | `c4b89fc6b1590450474b63afc2cce51c186a515036277f59c2f1dd3fa9439797` |
| `cycle18/materials_experimental_results.json` | `398f1e4e28ac8c385d5022ff34494b8e73495b23652a1dbe21c21cc07fc8164c` |
| `cycle18/materials_experimental_report.md` | `e5feec45fbb49a68c06cc0fe00a59f65b379f19085f29c5cd4840d2fa7443e4f` |
| `cycle19/materials_literature_report.md` | `4c240b20c3b6251b8e390f71c7511a1b7c1b562b27e38fcc9df6d93813c017b5` |
| `cycle19/materials_skeptic_harness.py` | `764fb080fab735f62be62e91ef33c6e8a89fe941b9439514d551f2fe28c280a2` |
| `cycle19/materials_skeptic_results.json` | `3b6076f0ad7fd4104a82673a3c20feeeb3921e5cd6fab99e2beae11fad56aa4e` |
| `cycle19/materials_skeptic_report.md` | `ef3cf8bb53546879bcf42a5c9bdba853036cacc4b2601dab73b4113c939816aa` |

GitHub independently returned PR #1 as open, draft, unmerged, base `9a6265a...`, head `7ff36f1...`. Six exact-head GitHub blob IDs matched local `git hash-object` equivalents: Brahma core `23bef995...`, schemas `2da96fba...`, provenance `fd168ebd...`, decomposition `8ac43724...`, feasibility `948dd3de...`, and Vishnu core `18f43d98...`. Workflow run `34507636029` was `completed/success` for the exact head. This authenticates reviewed software bytes; it does not certify the new local benchmark.

## Commands, exits, counts, and timing

| Command/action | Exit | Result | Timing |
|---|---:|---|---:|
| `PYTHONDONTWRITEBYTECODE=1 python3 cycle20/materials_repro_harness.py` | `0` | all stored artifacts and six exact-head files authenticated; Cycle 18 compute **15/15** controls rejected; experimental **27/27** rejected and **25/25** replays exact; Cycle 19 skeptic logic rerun; corrected fixture recomputed | shell real/user/sys `0.085/0.081/0.004 s`; internal duration stored in JSON |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_brahma_phase1 tests.test_water_reference` | `0` | **17/17 PASS** | unittest `0.096 s`; shell real `0.176 s` |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py'` | `0` | **82/82 PASS**; one non-failing Starlette deprecation warning | unittest `0.319 s`; shell real `0.746 s` |
| GitHub PR/file/workflow read calls | success | PR state, exact-head blob IDs and CI result authenticated | connector timing not exposed |

The Cycle 18 replay JSON hashes differ from the original stored result hashes because each result embeds fresh timestamps/timing. Semantic payload and all expected counts/outputs matched. New replay hashes: compute `9cc0a0ca...7acc`, experimental `9b9b3c26...7e96`.

## Independent corrected COD 9003308 computation

Using `Decimal` precision 50, round-half-even, `a=5.6401 Å`, `Z=4`, `M=58.443 g/mol`, and exact SI `N_A`:

| Quantity | Independent result | Boundary |
|---|---:|---|
| Conventional-cell volume `a^3` | `179.415687049201 Å^3` | Modeled arithmetic; agrees with archive display `179.416 Å^3` after rounding. |
| Nearest unlike-ion distance `a/2` | `2.82005 Å` | Ideal B1 cell. |
| `d111=a/sqrt(3)` | `3.256313253256408... Å` | Modeled. |
| `d200=a/2` | `2.82005 Å` | Modeled. |
| `d220=a/sqrt(8)` | `1.994076478285123... Å` | Modeled. |
| Ideal arithmetic density | `2.163620947508966... g/cm^3` | Agrees with archive display `2.164 g/cm^3` after rounding; not an independent measurement. |

Corrected fixture canonical SHA-256: `cf2aee36eb5ebe8616f56ff93bf9d297ec1fa12bec0e14bf4597028a5c1fa919`.

Required identity remains `OM-BMK-NACL-B1-COD9003308-298K-v1`, `Fm-3m` No. 225, `Z=4`, nominal `298.15 K`, and source-literal `0 kPa`. `0 kPa` is not interpreted as measured perfect vacuum or zero uncertainty. Full occupancy is an ideal-model assumption because the COD 9003308 atom table does not supply it as a measured sample fact. The older `5.62 Å` record remains a condition-unresolved symmetry control only.

## Preserved adversarial findings

Cycle 19 skeptic behavior reproduced exactly:

- the narrow computational validator accepted **9/9** extra metadata attacks while retaining correct arithmetic;
- the closed experimental validator rejected **6/6** corresponding extensions;
- generic Brahma accepted **23/23** malformed or unsupported structure/phase/sample/provenance/energy/safety requests;
- one source-free injected pathway was promoted directly to `DEMONSTRATED`;
- Vishnu returned `passed=false` because verification rules are not implemented;
- Mahesh returned `ALLOW_SIMULATION`; physical execution remains disabled.

Passing repository tests do not override these findings because the attack cases are not repository regression tests.

## Claim-to-source ledger

| Claim ID | Claim | Evidence | Disposition |
|---|---|---|---|
| `CLM-MAT-R20-001` | Stored Cycle 18/19 materials artifacts were unchanged before replay. | SHA-256 authentication ledger | **DEMONSTRATED for bytes** |
| `CLM-MAT-R20-002` | Historical `5.62 Å` digital fixture behavior is reproducible. | 15/15, 27/27, 25/25 local replay | **DEMONSTRATED for software behavior only** |
| `CLM-MAT-R20-003` | The corrected COD 9003308 inputs reproduce the reported cell volume and ideal density. | independent Decimal calculation using `SRC-MAT-R20-001/004/005` | **DEMONSTRATED modeled arithmetic** |
| `CLM-MAT-R20-004` | `a=5.62 Å` is the condition-tagged 298.15 K benchmark value. | contradicted by `SRC-MAT-R20-001/003` | **REJECTED** |
| `CLM-MAT-R20-005` | Exact digital replay certifies an ambient physical NaCl sample. | no physical/sample evidence | **REJECTED** |
| `CLM-MAT-R20-006` | Generic Brahma enforces the required materials evidence contract. | 23/23 acceptances and unsupported promotion | **FALSIFIED** |
| `CLM-MAT-R20-007` | Raw COD 9003308 CIF bytes independently hash to `42b80e8b...e4923` in this run. | no local raw bytes | **UNRESOLVED; prior hash preserved, not reasserted** |

## Assumptions, contradictions, unknowns, dissent, falsifiers

- `ASM-MAT-R20-001`: NaCl is treated as an ideal, bulk, periodic, stoichiometric B1 cell; surfaces, strain, grains, vacancies, dopants, adsorbates and hydration are excluded.
- `ASM-MAT-R20-002`: occupancy `1` and formal `+1/-1` charges are computational bookkeeping, not measured defect or charge-density claims.
- `ASM-MAT-R20-003`: archive `T=298.15 K` and `P=0 kPa` are nominal source metadata with unresolved uncertainty/covariance.
- `ASM-MAT-R20-004`: CPU/device energy was not measured; actual device, upstream, feedstock and process energy remain `null`, not zero.
- `CTR-MAT-R20-001 — RESOLVED`: Cycle 18's `5.62 Å` condition-unresolved control conflicts with the condition-tagged Cycle 19 target. Resolution: COD 9003308 `5.6401 Å` is the candidate target; COD 1000041 remains topology-only.
- `CTR-MAT-R20-002 — OPEN/HIGH`: exact arithmetic coexists with missing lattice/condition uncertainty, so no empirical tolerance or pass band can be frozen.
- `CTR-MAT-R20-003 — OPEN/CRITICAL`: corrected target is documented but not repository-integrated; generic Brahma remains fail-open.
- `CTR-MAT-R20-004 — OPEN/HIGH`: recorded raw-CIF hash was not independently re-derived in this run because source bytes were unavailable locally.
- `UNK-MAT-R20-001`: lattice, temperature and pressure uncertainties/covariance.
- `UNK-MAT-R20-002`: sample provenance, purity, defects, strain, grain state, hydration and isotope composition.
- `UNK-MAT-R20-003`: independent condition-matched diffraction replication.
- `UNK-MAT-R20-004`: actual resource/feedstock/device/process energy and any physical feasibility.
- `DISS-MAT-R20-001`: accept the corrected fixture only as a versioned digital benchmark candidate; reject “safe inert material,” ambient sample certification, synthesis, fabrication or creation wording.

Falsify the narrow result if another implementation using the same typed inputs cannot reproduce the listed numbers; any stored negative control changes disposition; COD 9003308 bytes/fields change without a versioned review; symmetry expansion fails to produce Na4Cl4 B1 topology; origin-shift normalization changes topology; `5.62 Å` is relabeled as 298.15 K; uncertainty is inferred from displayed digits; or modeled arithmetic is labeled measured. Freeze additionally requires raw-byte reauthentication, repository-integrated recursive closed schemas, regression tests for all adversarial cases, and independent exact-head review.

## Vishnu, Mahesh, and next action

- **Vishnu:** `REJECT CONTRACT FREEZE`. Artifact bytes and narrow arithmetic pass, but raw-source reauthentication, uncertainty, corrected-manifest integration, fail-closed Brahma behavior, and attack regressions remain unresolved.
- **Mahesh:** `ALLOW DIGITAL ANALYSIS/SIMULATION ONLY`. No procurement, sample preparation, dissolution, diffraction, pressure operation, fabrication, device control or physical action is authorized or implied.
- **Phase 1:** remains `IN PROGRESS`; theoretical/digital reproducibility is not practical creation.

Highest-value next action: integrate a dual-record, recursively closed manifest with COD 9003308 as the condition-tagged target and COD 1000041 as a topology control; type raw-CIF versus normalized-manifest hashes; preserve nullable uncertainty/sample fields; add the 9/9 and 23/23 attacks as failing regressions; then rerun an exact-head independent review.

## Produced artifacts

- `materials_repro_harness.py`
- `materials_repro_results.json`
- `materials_repro_compute_replay.json`
- `materials_repro_experimental_replay.json`

No repository, GitHub, operations state, prior artifact, physical system, paid API, credential, person or external destination was modified.
```


---

## Preserved artifact: `cycle20/materials_repro_results.json`

```json
{
  "artifact_authentication": {
    "cycle18/materials_compute_harness.py": true,
    "cycle18/materials_compute_report.md": true,
    "cycle18/materials_compute_results.json": true,
    "cycle18/materials_compute_stdout.log": true,
    "cycle18/materials_experimental_harness.py": true,
    "cycle18/materials_experimental_report.md": true,
    "cycle18/materials_experimental_results.json": true,
    "cycle19/materials_literature_report.md": true,
    "cycle19/materials_skeptic_harness.py": true,
    "cycle19/materials_skeptic_report.md": true,
    "cycle19/materials_skeptic_results.json": true
  },
  "corrected_cod9003308_fixture": {
    "a_angstrom": "5.6401",
    "benchmark_id": "OM-BMK-NACL-B1-COD9003308-298K-v1",
    "canonical_sha256": "cf2aee36eb5ebe8616f56ff93bf9d297ec1fa12bec0e14bf4597028a5c1fa919",
    "d111_angstrom": "3.2563132532564082744080500369090902455980386373386",
    "d200_angstrom": "2.82005",
    "d220_angstrom": "1.9940764782851233461866011433537795332352015860784",
    "empirical_sample_certification": "NOT_ESTABLISHED",
    "evidence_mode": "MODELED_ARITHMETIC_FROM_ARCHIVED_INPUTS",
    "formula_units_Z": 4,
    "ideal_density_g_cm3": "2.1636209475089665267069760127389837258472849891695",
    "lattice_uncertainty_angstrom": null,
    "nearest_unlike_distance_angstrom": "2.82005",
    "occupancy": "IDEAL_MODEL_ASSUMPTION_NOT_MEASURED_SAMPLE_FACT",
    "pressure_interpretation": "nominal source record; not exact vacuum or zero uncertainty",
    "pressure_kPa_source_literal": "0",
    "raw_cif_bytes_available_locally": false,
    "raw_cif_sha256_claimed_by_literature_role": "42b80e8bbe6f2d63c0751e8b0366588e052e46ff86c1e8c0ac192eebad9e4923",
    "record_id": "COD:9003308",
    "space_group_hm": "Fm-3m",
    "space_group_number": 225,
    "temperature_K": "298.15",
    "volume_angstrom3": "179.415687049201"
  },
  "cycle18_compute": {
    "controls_rejected": 15,
    "controls_total": 15,
    "exit": 0,
    "replay_sha256": "9cc0a0cac321d114f615a317a64097a62b031025354239ff0671bf562fbb7acc"
  },
  "cycle18_experimental": {
    "controls_rejected": 27,
    "controls_total": 27,
    "empirical_ambient_certification": "REJECTED",
    "exit": 0,
    "replay_sha256": "9b9b3c26661293af53208adecbdaec596b688caea56c370e96706d7973c87e96",
    "replays_matching": 25,
    "replays_total": 25
  },
  "cycle19_skeptic": {
    "compute_extension_accepted": 9,
    "compute_extension_total": 9,
    "experimental_extension_rejected": 6,
    "experimental_extension_total": 6,
    "generic_brahma_accepted": 23,
    "generic_brahma_total": 23,
    "mahesh": {
      "decision": "ALLOW_SIMULATION",
      "reason": "Physical execution is disabled in the initial scaffold; simulation is permitted."
    },
    "unsupported_demonstrated_promotions": 1,
    "vishnu": {
      "deviations": [
        "Verification rules are not yet implemented."
      ],
      "passed": false,
      "recommendations": [
        "Define measurable tolerances in the OCS."
      ]
    }
  },
  "duration_ns": 44174577,
  "ended_utc": "2026-09-11T04:07:55Z",
  "environment": {
    "platform": "Linux-6.18.35-x86_64-with-glibc2.39",
    "python": "3.12.14 (main, Aug 25 2026, 14:00:49) [Clang 22.1.3 ]"
  },
  "exact_head_local_blob_authentication": {
    "src/brahma/core.py": true,
    "src/brahma/decomposition.py": true,
    "src/brahma/feasibility.py": true,
    "src/brahma/provenance.py": true,
    "src/brahma/schemas.py": true,
    "src/vishnu/core.py": true
  },
  "physical_actions": 0,
  "raw_cif_verification": {
    "claimed_sha256_from_cycle19_literature": "42b80e8bbe6f2d63c0751e8b0366588e052e46ff86c1e8c0ac192eebad9e4923",
    "status": "NOT_RERUN_NO_LOCAL_SOURCE_BYTES"
  },
  "role": "reproducibility_reviewer",
  "source_main": "9a6265a503dcaf2e56298927355859e9e8aa6b9c",
  "source_pr_head": "7ff36f13825f40adbd424b4e1eaa691b32e1b982",
  "started_utc": "2026-09-11T04:07:55Z",
  "task_id": "phase1-initial/materials_condensed_matter::reproducibility_reviewer",
  "team_id": "materials_condensed_matter"
}
```


---

## Preserved artifact: `cycle20/materials_repro_harness.py`

```python
#!/usr/bin/env python3
"""Independent read-only replay for the Cycle 20 materials reproducibility role."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import platform
import sys
import time
from decimal import Decimal, ROUND_HALF_EVEN, localcontext
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT / "Project-Om"
C18 = ROOT / "cycle18"
C19 = ROOT / "cycle19"
OUT = Path(__file__).with_name("materials_repro_results.json")

EXPECTED = {
    C18 / "materials_compute_harness.py": "8179b526ee48b31f081c6393211ff5a16815d1abb392af3d6c44b60b45afdcac",
    C18 / "materials_compute_results.json": "9d0fcb6b64eae64648a89556a4f1f0de9b3edc8c7e18dde89b6b29bcd58386ec",
    C18 / "materials_compute_stdout.log": "9d0fcb6b64eae64648a89556a4f1f0de9b3edc8c7e18dde89b6b29bcd58386ec",
    C18 / "materials_compute_report.md": "0383f90971e9db1522d8e4e940f38103648486386d14ea68853ef1b83b7126ea",
    C18 / "materials_experimental_harness.py": "c4b89fc6b1590450474b63afc2cce51c186a515036277f59c2f1dd3fa9439797",
    C18 / "materials_experimental_results.json": "398f1e4e28ac8c385d5022ff34494b8e73495b23652a1dbe21c21cc07fc8164c",
    C18 / "materials_experimental_report.md": "e5feec45fbb49a68c06cc0fe00a59f65b379f19085f29c5cd4840d2fa7443e4f",
    C19 / "materials_literature_report.md": "4c240b20c3b6251b8e390f71c7511a1b7c1b562b27e38fcc9df6d93813c017b5",
    C19 / "materials_skeptic_harness.py": "764fb080fab735f62be62e91ef33c6e8a89fe941b9439514d551f2fe28c280a2",
    C19 / "materials_skeptic_results.json": "3b6076f0ad7fd4104a82673a3c20feeeb3921e5cd6fab99e2beae11fad56aa4e",
    C19 / "materials_skeptic_report.md": "ef3cf8bb53546879bcf42a5c9bdba853036cacc4b2601dab73b4113c939816aa",
}

EXPECTED_GIT_BLOBS = {
    REPO / "src/brahma/core.py": "23bef99535e01d13688891a01fd5e08d1f65a09b",
    REPO / "src/brahma/schemas.py": "2da96fba04cb2b1ac1ed5097a1d4dd80e89cdefc",
    REPO / "src/brahma/provenance.py": "fd168ebda2638fe7fb4e26b0a3cf3eda76163f44",
    REPO / "src/brahma/decomposition.py": "8ac43724ac10d9be68ba270e467b1495fe9ad669",
    REPO / "src/brahma/feasibility.py": "948dd3dea1fe28e88be49b8587ba4e15553d0a0d",
    REPO / "src/vishnu/core.py": "18f43d9838a0a8ae13485de4e0d700a62706c92d",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git_blob(path: Path) -> str:
    data = path.read_bytes()
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def corrected_fixture() -> dict:
    with localcontext() as ctx:
        ctx.prec = 50
        ctx.rounding = ROUND_HALF_EVEN
        a = Decimal("5.6401")
        z = Decimal(4)
        m = Decimal("58.443")
        na = Decimal("6.02214076e23")
        v = a**3
        density = z * m / (na * v * Decimal("1e-24"))
        result = {
            "benchmark_id": "OM-BMK-NACL-B1-COD9003308-298K-v1",
            "record_id": "COD:9003308",
            "a_angstrom": str(a),
            "space_group_hm": "Fm-3m",
            "space_group_number": 225,
            "formula_units_Z": 4,
            "temperature_K": "298.15",
            "pressure_kPa_source_literal": "0",
            "pressure_interpretation": "nominal source record; not exact vacuum or zero uncertainty",
            "occupancy": "IDEAL_MODEL_ASSUMPTION_NOT_MEASURED_SAMPLE_FACT",
            "lattice_uncertainty_angstrom": None,
            "volume_angstrom3": str(v),
            "nearest_unlike_distance_angstrom": str(a / 2),
            "d111_angstrom": str(a / Decimal(3).sqrt()),
            "d200_angstrom": str(a / 2),
            "d220_angstrom": str(a / Decimal(8).sqrt()),
            "ideal_density_g_cm3": str(density),
            "raw_cif_sha256_claimed_by_literature_role": "42b80e8bbe6f2d63c0751e8b0366588e052e46ff86c1e8c0ac192eebad9e4923",
            "raw_cif_bytes_available_locally": False,
            "empirical_sample_certification": "NOT_ESTABLISHED",
            "evidence_mode": "MODELED_ARITHMETIC_FROM_ARCHIVED_INPUTS",
        }
        canonical = json.dumps(result, sort_keys=True, separators=(",", ":"))
        result["canonical_sha256"] = hashlib.sha256(canonical.encode()).hexdigest()
        return result


def main() -> int:
    started = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    t0 = time.perf_counter_ns()
    authentication = {str(p.relative_to(ROOT)): sha256(p) == expected for p, expected in EXPECTED.items()}
    exact_head = {str(p.relative_to(REPO)): git_blob(p) == expected for p, expected in EXPECTED_GIT_BLOBS.items()}
    if not all(authentication.values()) or not all(exact_head.values()):
        raise AssertionError("artifact or exact-head authentication failed")

    compute = load("materials_repro_compute", C18 / "materials_compute_harness.py")
    compute.RESULT_PATH = Path(__file__).with_name("materials_repro_compute_replay.json")
    compute_exit = compute.main()
    compute_result = json.loads(compute.RESULT_PATH.read_text())

    experimental = load("materials_repro_experimental", C18 / "materials_experimental_harness.py")
    experimental.OUTPUT = Path(__file__).with_name("materials_repro_experimental_replay.json")
    experimental_exit = experimental.main()
    experimental_result = json.loads(experimental.OUTPUT.read_text())

    skeptic = load("materials_repro_skeptic", C19 / "materials_skeptic_harness.py")
    strict = skeptic.exercise_strict_fixture_extensions()
    generic = skeptic.exercise_generic_brahma()

    corrected = corrected_fixture()
    result = {
        "task_id": "phase1-initial/materials_condensed_matter::reproducibility_reviewer",
        "team_id": "materials_condensed_matter",
        "role": "reproducibility_reviewer",
        "source_main": "9a6265a503dcaf2e56298927355859e9e8aa6b9c",
        "source_pr_head": "7ff36f13825f40adbd424b4e1eaa691b32e1b982",
        "started_utc": started,
        "ended_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "duration_ns": time.perf_counter_ns() - t0,
        "artifact_authentication": authentication,
        "exact_head_local_blob_authentication": exact_head,
        "cycle18_compute": {
            "exit": compute_exit,
            "controls_rejected": compute_result["negative_controls_rejected"],
            "controls_total": compute_result["negative_controls_total"],
            "replay_sha256": sha256(compute.RESULT_PATH),
        },
        "cycle18_experimental": {
            "exit": experimental_exit,
            "controls_rejected": experimental_result["invalid_mutations_rejected"],
            "controls_total": experimental_result["invalid_mutations_total"],
            "replays_matching": experimental_result["deterministic_replays_matching"],
            "replays_total": experimental_result["deterministic_replays"],
            "empirical_ambient_certification": experimental_result["empirical_ambient_certification"],
            "replay_sha256": sha256(experimental.OUTPUT),
        },
        "cycle19_skeptic": {
            "compute_extension_accepted": strict["compute_validator"]["accepted"],
            "compute_extension_total": len(strict["compute_validator"]["cases"]),
            "experimental_extension_rejected": strict["experimental_validator"]["rejected"],
            "experimental_extension_total": len(strict["experimental_validator"]["cases"]),
            "generic_brahma_accepted": generic["accepted"],
            "generic_brahma_total": len(generic["cases"]),
            "unsupported_demonstrated_promotions": generic["direct_unsupported_demonstrated_promotions"],
            "vishnu": generic["vishnu_observed_gate"],
            "mahesh": generic["mahesh_observed_gate"],
        },
        "corrected_cod9003308_fixture": corrected,
        "raw_cif_verification": {
            "status": "NOT_RERUN_NO_LOCAL_SOURCE_BYTES",
            "claimed_sha256_from_cycle19_literature": corrected["raw_cif_sha256_claimed_by_literature_role"],
        },
        "environment": {"python": sys.version, "platform": platform.platform()},
        "physical_actions": 0,
    }
    OUT.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({
        "authenticated": all(authentication.values()),
        "exact_head": all(exact_head.values()),
        "compute": f'{compute_result["negative_controls_rejected"]}/{compute_result["negative_controls_total"]}',
        "experimental": f'{experimental_result["invalid_mutations_rejected"]}/{experimental_result["invalid_mutations_total"]}',
        "replays": f'{experimental_result["deterministic_replays_matching"]}/{experimental_result["deterministic_replays"]}',
        "compute_extension_accepted": strict["compute_validator"]["accepted"],
        "generic_accepted": generic["accepted"],
        "corrected_fixture_sha256": corrected["canonical_sha256"],
        "output": str(OUT),
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```


---

## Preserved artifact: `cycle20/materials_repro_compute_replay.json`

```json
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
    "elapsed_ns": 722080
  }
}
```


---

## Preserved artifact: `cycle20/materials_repro_experimental_replay.json`

```json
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
  "duration_ns": 2434731,
  "empirical_ambient_certification": "REJECTED",
  "empirical_rejection_reason": "empirical temperature unresolved",
  "ended_utc": "2026-09-11T04:07:55Z",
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
  "started_utc": "2026-09-11T04:07:55Z",
  "task_id": "phase1-initial/materials_condensed_matter::experimentalist",
  "team_id": "materials_condensed_matter"
}
```


---

## Preserved artifact: `cycle20/thermo_compute_report.md`

```markdown
# Thermodynamics / Energy / Statistical Mechanics — computational scientist report

## Execution identity and decision

- `task_id`: `phase1-initial/thermo_energy_statistical::computational_scientist`
- `team_id`: `thermo_energy_statistical`
- `role`: `computational_scientist`
- `runtime_ref`: `/root/thermo_compute_c20`
- `source_revision_main`: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- `review_target_pr_head`: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- `accessed_utc_date`: `2026-09-11`
- `ownership`: only `/workspace/scratch/54c3adaf339c/cycle20/thermo_compute_*`
- `execution_class`: deterministic local analytical computation and tests
- `physical_actions`: `0`

**Result: PASS for the bounded computational ledger; NOT a Phase-1 contract freeze.** A closed, typed ledger was implemented and executed for `H2(g) + 0.5 O2(g) -> H2O(l)`, extent `1 mol`, at `298.15 K` and `1 bar`. It keeps evaluated reference values, derived quantities, modeled cross-checks, and unknown real-process quantities distinct. All 24 adversarial mutations were rejected. The current repository's relevant 31 tests also passed.

No measured result was produced in this role. `ΔrH°` and `ΔrG°` are evaluated reference data; `ΔrS°` is derived; `ΔPV` and `ΔrU°` are conditional ideal-gas analytical cross-checks; all device and upstream energy fields remain `null`.

## Deterministic numerical result

Sign convention: `ΔU = q_into_system + w_on_system`; heat is positive into the system, work is positive on the system, and `Δ(pV) = pV_products - pV_reactants`.

| Typed quantity | Value | Classification | Boundary / interpretation |
|---|---:|---|---|
| `delta_r_H` | `-285.830 ± 0.040 kJ mol^-1_rxn` | evaluated | Standard formation reaction to H2O(l); uncertainty coverage unresolved |
| `delta_r_G` | `-237.141 kJ mol^-1_rxn` | evaluated | Direct NIST-JANAF value; uncertainty not reported in inspected table |
| `delta_r_S` | `-163.3060 J mol^-1_rxn K^-1` | derived | `69.950 - 130.680 - 0.5×205.152`; covariance/combined coverage unresolved |
| `T_delta_r_S` | `-48.6896839 kJ mol^-1_rxn` | derived | Exactly `298.15 K` |
| `delta_r_G_from_H_minus_TS` | `-237.1403161 kJ mol^-1_rxn` | derived cross-check | Displayed entropy inputs; not averaged with direct JANAF value |
| `direct_minus_derived_G_residual` | `+0.0006839 kJ mol^-1_rxn` | derived | Display precision/source-table consistency residual, not a measurement |
| `delta_r_S_from_H_minus_G` | `-163.30370618816032198557772933087372128123427804796 J mol^-1_rxn K^-1` | derived cross-check | Uses rounded direct H/G values; not the authoritative entropy subtraction |
| `conditional_delta_PV` | `-3.718435544403582759 kJ mol^-1_rxn` | modeled cross-check | `Δn_gRT`, `Δn_g=-1.5`, ideal gases, liquid pV neglected |
| `conditional_delta_r_U` | `-282.111564455596417241 kJ mol^-1_rxn` | modeled cross-check | `ΔH-Δ(pV)` under same conditional assumptions |

The evaluated enthalpy and Gibbs boundaries exactly match the acceptance values. The conditional relation is internally consistent: `ΔH = ΔU + Δ(pV)`.

## Resource and energy boundary

The following typed fields are all explicitly `value: null`, `status: unknown`, never zero:

- actual electricity consumed and generated;
- H2 production and O2 separation energy;
- compression, transport, temperature conditioning, control/safety energy;
- heat rejection/recovery and other losses;
- total upstream and total net device energy;
- rest-energy delta.

`-ΔG = +237.141 kJ mol^-1_rxn` is stored only as the maximum reversible non-pV-work-deliverable ceiling at the stated standard state. It is not actual electrical output and it is not electricity consumed. `ΔH`, `ΔG`, `ΔU`, and mass-energy equivalence are related state-function views, not independent costs to sum.

## Fail-closed challenge result

The harness rejected `24/24` negative cases:

- H/G/U conflation and wrong H/G signs;
- wrong energy/entropy units;
- product phase, temperature, pressure, and stoichiometry changes;
- electricity/upstream `null -> 0` conversion;
- `ΔG` relabeled as electricity consumed;
- modeled `ΔPV/ΔU` or derived `ΔS` relabeled as evaluated;
- missing source, boundary, enthalpy uncertainty, or Gibbs uncertainty status;
- fabricated zero Gibbs uncertainty;
- physical-creation or practical-production promotion;
- unknown top-level total-energy field.

Every attack has a stable `CTR-THM-C20-001` through `CTR-THM-C20-024` identifier and a rejection reason in `thermo_compute_results.json`. No fail-open acceptance occurred.

## Evidence and source linkage

| Source ID | URL / accessed | Support | Grade |
|---|---|---|---|
| `SRC-THM-001` | https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2 — `2026-09-11` | H2O(l) `ΔfH°=-285.830±0.040 kJ/mol`, `S°=69.95±0.03 J/mol/K`, liquid phase | A — evaluated reference |
| `SRC-THM-002` | https://janaf.nist.gov/tables/H-063.html — `2026-09-11` | 298.15 K, 0.1 MPa: `S°=69.950`, `ΔfH°=-285.830`, `ΔfG°=-237.141` | A — evaluated table |
| `SRC-THM-003` | https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740&Mask=1 — `2026-09-11` | H2(g) `S°_1bar=130.680±0.003 J/mol/K` | A — evaluated reference |
| `SRC-THM-004` | https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447&Mask=1 — `2026-09-11` | O2(g) `S°_1bar=205.152±0.005 J/mol/K` | A — evaluated reference |
| `SRC-THM-005` | https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf — `2026-09-11` | Historical primary calorimetry supports sign, liquid phase and scale, not exact modern value | B — primary historical experiment |
| `SRC-THM-006` | https://www.bipm.org/documents/20126/41483022/SI-Brochure-9.pdf — `2026-09-11` | Exact SI constants underlying `R=kN_A` | A — authoritative standard |

Stable claim links are embedded as `CLM-THM-001` through `CLM-THM-005`. Source URLs were inspected, but immutable retrieved source bytes were not archived; source-content hashes therefore remain unavailable and are not manufactured.

## Assumptions, contradictions, unknowns, dissent, falsifiers

### Assumptions

- `ASM-THM-C20-001`: exactly 1 mol H2(g) and 0.5 mol O2(g) pre-exist and form exactly 1 mol H2O(l).
- `ASM-THM-C20-002`: initial and final reference states are 298.15 K and 1 bar; isotope/sample provenance is `UNRESOLVED`.
- `ASM-THM-C20-003`: `Δn_gRT` uses ideal gases and neglects liquid pV only for the conditional cross-check.
- `ASM-THM-C20-004`: kinetics, yield, purity, device design, feedstock manufacture and real losses are outside the analytical boundary.

### Contradictions and unknowns

- `CTR-THM-C20-A`: `-ΔG` as actual/minimum electricity consumption is rejected; it is a reversible work ceiling with opposite sign semantics.
- `CTR-THM-C20-B`: `|ΔH|` as total process energy is rejected because upstream and device terms are absent.
- `CTR-THM-C20-C`: formula-mass rounding cannot be treated as a physical mass defect or creation evidence.
- `UNK-THM-C20-001`: actual device electricity, efficiency, duty cycle and heat recovery.
- `UNK-THM-C20-002`: H2/O2 pathways, purities, production/separation energy, transport and compression.
- `UNK-THM-C20-003`: uncertainty covariance/coverage for combined derived quantities.
- `UNK-THM-C20-004`: kinetics, activation, conversion, yield, purity, contaminants and controllability.
- `UNK-THM-C20-005`: isotopic/sample provenance and immutable source bytes.

### Preserved dissent

- `DIS-THM-C20-001`: direct JANAF `ΔrG°=-237.141 kJ/mol` remains authoritative; the entropy-derived value is only a displayed-input consistency check.
- `DIS-THM-C20-002`: `ΔrU°` stays modeled, not evaluated, until phase-appropriate pV/property data and a stricter mechanical boundary are bound.

### Falsification conditions

- `FAL-THM-C20-001`: reject if reaction, phase, extent, temperature, pressure, units or sign convention changes without recomputation.
- `FAL-THM-C20-002`: reject if atom balance or existing-feedstock inventory fails.
- `FAL-THM-C20-003`: reject any unknown device/upstream field converted to zero or inferred from H/G alone.
- `FAL-THM-C20-004`: reject derived/modeled values promoted to evaluated evidence.
- `FAL-THM-C20-005`: reject rate, yield, controlled production, practical creation or energy-to-matter claims from this ledger.
- `FAL-THM-C20-006`: reopen evaluated values if a phase-matched authoritative source changes them beyond declared precision/uncertainty.

## Commands, exits, timings and hashes

1. Harness execution:

   `TIMEFORMAT='elapsed_seconds=%3R'; { time python thermo_compute_harness.py ...; }`

   Exit `0`; elapsed `0.065 s`; baseline PASS; negative controls `24/24 REJECTED`.

2. Relevant repository gate, run once:

   `python -m unittest tests.test_water_reference tests.test_brahma_phase1 tests.test_evidence_redteam_cycle8 -v`

   Exit `0`; elapsed `0.189 s`; `31/31 PASS` in unittest-reported `0.102 s`.

3. A first timing wrapper attempted `/usr/bin/time`, unavailable in the runtime, and exited `127` before executing the harness. It produced no scientific result; the successful shell-builtin timing run above replaced it.

Artifact SHA-256 values:

- harness: `b2b95bfa983180efc6130d3d2d9b1462ade3082985bdb77d885cb79b84ee9dd8`
- result JSON: `fe42d3f183a3199fcebf6b095e61f3e2598769705c0c3cd481a6107d19481b97`
- canonical ledger payload: `bfe0640dd3e27ff9f4269103062040822d5b8fed73e1d466a42d6c0590488f9d`
- harness stdout: `16cdbcfa40b899fc6c090833bc5132be5edd9db1261908e459904d39b0882e3e`
- harness stderr (empty): `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`
- repository-test stderr/log: `1ea97f479889dea11337f7b60f28f8878d52c1738e54e9ef6ee8528edd1aa337`
- exact-head water manifest: `a129fed47b37e03553ec113423fb279302d7e70c5d676d64d6ffa5594560256e`
- exact-head water evaluator: `2f9ec42482fc710d6af46b502d9e9c6f05a8e15bbc546f1e288cbd082189b5df`

The two repository hashes match the hashes recorded for the supplied PR-head snapshot in Cycle 19. This role did not modify repository files or make any external write.

## Vishnu and Mahesh gates

- **Vishnu:** conditional PASS for this isolated typed ledger, Decimal computation and 24 fail-closed controls. **Contract freeze remains BLOCKED** because this harness is not yet integrated into the review branch, immutable source bytes are not bound, generic Brahma enforcement remains known fail-open from the parent cycle, and an independent skeptic/reproducibility review of the integrated exact head is still required.
- **Mahesh:** PASS only for local analytical computation. Physical gas handling, ignition, apparatus, fabrication, testing and creation claims remain prohibited and were not performed.
- **Phase 1:** remains `IN PROGRESS`; this bounded computational result cannot promote the phase.

## Next bounded step

Translate this closed ledger schema and all 24 negative controls into a separate tested draft-PR change, bind it to Brahma/Vishnu provenance and promotion gates, then require exact-head skeptic and reproducibility review before any contract freeze.
```


---

## Preserved artifact: `cycle20/thermo_compute_results.json`

```json
{
  "checks": {
    "actual_process_device_fields_all_null": true,
    "all_negative_tests_fail_closed": true,
    "baseline_valid": true,
    "negative_tests_rejected": 24,
    "negative_tests_total": 24,
    "physical_actions": 0
  },
  "ledger": {
    "claims": {
      "CLM-THM-001": {
        "field": "delta_r_H",
        "grade": "evaluated",
        "source_ids": [
          "SRC-THM-001",
          "SRC-THM-002"
        ]
      },
      "CLM-THM-002": {
        "field": "delta_r_G",
        "grade": "evaluated",
        "source_ids": [
          "SRC-THM-002"
        ]
      },
      "CLM-THM-003": {
        "field": "delta_r_S",
        "grade": "derived",
        "source_ids": [
          "SRC-THM-001",
          "SRC-THM-003",
          "SRC-THM-004"
        ]
      },
      "CLM-THM-004": {
        "field": "conditional_delta_r_U",
        "grade": "modeled",
        "source_ids": [
          "SRC-THM-001",
          "SRC-THM-002",
          "SRC-THM-006"
        ]
      },
      "CLM-THM-005": {
        "field": "process_and_device",
        "grade": "unsupported_null",
        "source_ids": []
      }
    },
    "computation": {
      "decimal_precision": 50,
      "kind": "deterministic_analytical_reference_ledger",
      "physical_actions": 0,
      "quantum_or_dynamic_solver": null
    },
    "interpretation": {
      "kinetics_yield_purity_controllability_demonstrated": false,
      "physical_creation_demonstrated": false,
      "practical_production_demonstrated": false,
      "reversible_non_pV_work_deliverable_ceiling": {
        "status": "thermodynamic_ceiling_not_actual_output",
        "unit": "kJ mol^-1_rxn",
        "value": "237.141"
      }
    },
    "process_and_device": {
      "actual_electricity_consumed": {
        "basis": "no device or duty-cycle evidence",
        "boundary": "real_process_or_device_outside_analytical_reaction_boundary",
        "method_flags": [
          "null_not_zero",
          "not_inferred_from_state_function"
        ],
        "source_ids": [],
        "status": "unknown",
        "uncertainty": {
          "status": "not_evaluated",
          "unit": "kJ mol^-1_product",
          "value": null
        },
        "unit": "kJ mol^-1_product",
        "value": null
      },
      "actual_electricity_generated": {
        "basis": "reversible ceiling is not actual generation",
        "boundary": "real_process_or_device_outside_analytical_reaction_boundary",
        "method_flags": [
          "null_not_zero",
          "not_inferred_from_state_function"
        ],
        "source_ids": [],
        "status": "unknown",
        "uncertainty": {
          "status": "not_evaluated",
          "unit": "kJ mol^-1_product",
          "value": null
        },
        "unit": "kJ mol^-1_product",
        "value": null
      },
      "compression_energy": {
        "basis": "inlet pressures/compressor efficiencies absent",
        "boundary": "real_process_or_device_outside_analytical_reaction_boundary",
        "method_flags": [
          "null_not_zero",
          "not_inferred_from_state_function"
        ],
        "source_ids": [],
        "status": "unknown",
        "uncertainty": {
          "status": "not_evaluated",
          "unit": "kJ mol^-1_product",
          "value": null
        },
        "unit": "kJ mol^-1_product",
        "value": null
      },
      "control_and_safety_energy": {
        "basis": "equipment/control design absent",
        "boundary": "real_process_or_device_outside_analytical_reaction_boundary",
        "method_flags": [
          "null_not_zero",
          "not_inferred_from_state_function"
        ],
        "source_ids": [],
        "status": "unknown",
        "uncertainty": {
          "status": "not_evaluated",
          "unit": "kJ mol^-1_product",
          "value": null
        },
        "unit": "kJ mol^-1_product",
        "value": null
      },
      "feedstock_H2_production_energy": {
        "basis": "H2 production pathway absent",
        "boundary": "real_process_or_device_outside_analytical_reaction_boundary",
        "method_flags": [
          "null_not_zero",
          "not_inferred_from_state_function"
        ],
        "source_ids": [],
        "status": "unknown",
        "uncertainty": {
          "status": "not_evaluated",
          "unit": "kJ mol^-1_product",
          "value": null
        },
        "unit": "kJ mol^-1_product",
        "value": null
      },
      "feedstock_O2_separation_energy": {
        "basis": "O2 separation method/purity absent",
        "boundary": "real_process_or_device_outside_analytical_reaction_boundary",
        "method_flags": [
          "null_not_zero",
          "not_inferred_from_state_function"
        ],
        "source_ids": [],
        "status": "unknown",
        "uncertainty": {
          "status": "not_evaluated",
          "unit": "kJ mol^-1_product",
          "value": null
        },
        "unit": "kJ mol^-1_product",
        "value": null
      },
      "heat_rejection_or_recovery": {
        "basis": "exchanger/recovery boundary absent",
        "boundary": "real_process_or_device_outside_analytical_reaction_boundary",
        "method_flags": [
          "null_not_zero",
          "not_inferred_from_state_function"
        ],
        "source_ids": [],
        "status": "unknown",
        "uncertainty": {
          "status": "not_evaluated",
          "unit": "kJ mol^-1_product",
          "value": null
        },
        "unit": "kJ mol^-1_product",
        "value": null
      },
      "other_losses": {
        "basis": "physical process data absent",
        "boundary": "real_process_or_device_outside_analytical_reaction_boundary",
        "method_flags": [
          "null_not_zero",
          "not_inferred_from_state_function"
        ],
        "source_ids": [],
        "status": "unknown",
        "uncertainty": {
          "status": "not_evaluated",
          "unit": "kJ mol^-1_product",
          "value": null
        },
        "unit": "kJ mol^-1_product",
        "value": null
      },
      "rest_energy_delta": {
        "basis": "isotope-resolved mass-defect dataset absent",
        "boundary": "real_process_or_device_outside_analytical_reaction_boundary",
        "method_flags": [
          "null_not_zero",
          "not_inferred_from_state_function"
        ],
        "source_ids": [],
        "status": "unknown",
        "uncertainty": {
          "status": "not_evaluated",
          "unit": "kJ mol^-1_product",
          "value": null
        },
        "unit": "kJ mol^-1_product",
        "value": null
      },
      "temperature_conditioning_energy": {
        "basis": "real inlet states and heat recovery absent",
        "boundary": "real_process_or_device_outside_analytical_reaction_boundary",
        "method_flags": [
          "null_not_zero",
          "not_inferred_from_state_function"
        ],
        "source_ids": [],
        "status": "unknown",
        "uncertainty": {
          "status": "not_evaluated",
          "unit": "kJ mol^-1_product",
          "value": null
        },
        "unit": "kJ mol^-1_product",
        "value": null
      },
      "total_net_device_energy": {
        "basis": "state functions do not determine device total",
        "boundary": "real_process_or_device_outside_analytical_reaction_boundary",
        "method_flags": [
          "null_not_zero",
          "not_inferred_from_state_function"
        ],
        "source_ids": [],
        "status": "unknown",
        "uncertainty": {
          "status": "not_evaluated",
          "unit": "kJ mol^-1_product",
          "value": null
        },
        "unit": "kJ mol^-1_product",
        "value": null
      },
      "total_upstream_energy": {
        "basis": "unknown components cannot be summed",
        "boundary": "real_process_or_device_outside_analytical_reaction_boundary",
        "method_flags": [
          "null_not_zero",
          "not_inferred_from_state_function"
        ],
        "source_ids": [],
        "status": "unknown",
        "uncertainty": {
          "status": "not_evaluated",
          "unit": "kJ mol^-1_product",
          "value": null
        },
        "unit": "kJ mol^-1_product",
        "value": null
      },
      "transport_energy": {
        "basis": "distance and mode absent",
        "boundary": "real_process_or_device_outside_analytical_reaction_boundary",
        "method_flags": [
          "null_not_zero",
          "not_inferred_from_state_function"
        ],
        "source_ids": [],
        "status": "unknown",
        "uncertainty": {
          "status": "not_evaluated",
          "unit": "kJ mol^-1_product",
          "value": null
        },
        "unit": "kJ mol^-1_product",
        "value": null
      }
    },
    "reaction": {
      "atom_residuals": {
        "H": "0",
        "O": "0"
      },
      "equation": "H2(g) + 0.5 O2(g) -> H2O(l)",
      "extent": {
        "unit": "mol_rxn",
        "value": "1"
      },
      "species": [
        {
          "formula": "H2",
          "nu": "-1",
          "phase": "gas"
        },
        {
          "formula": "O2",
          "nu": "-0.5",
          "phase": "gas"
        },
        {
          "formula": "H2O",
          "nu": "1",
          "phase": "liquid"
        }
      ]
    },
    "reference_state": {
      "isotope_status": "UNRESOLVED",
      "pressure": {
        "unit": "bar",
        "value": "1"
      },
      "temperature": {
        "unit": "K",
        "value": "298.15"
      }
    },
    "schema_version": "thermo-ledger-1.0.0",
    "sign_convention": {
      "delta_pV_definition": "pV_products_minus_pV_reactants",
      "first_law": "delta_U=q_into_system+w_on_system",
      "heat_positive": "into_system",
      "work_positive": "on_system"
    },
    "sources": {
      "SRC-THM-001": {
        "accessed_date": "2026-09-11",
        "evidence_grade": "A_evaluated_reference",
        "supports": [
          "delta_r_H",
          "S_H2O_liquid"
        ],
        "url": "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2"
      },
      "SRC-THM-002": {
        "accessed_date": "2026-09-11",
        "evidence_grade": "A_evaluated_reference",
        "supports": [
          "delta_r_H",
          "delta_r_G",
          "S_H2O_liquid"
        ],
        "url": "https://janaf.nist.gov/tables/H-063.html"
      },
      "SRC-THM-003": {
        "accessed_date": "2026-09-11",
        "evidence_grade": "A_evaluated_reference",
        "supports": [
          "S_H2_gas"
        ],
        "url": "https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740&Mask=1"
      },
      "SRC-THM-004": {
        "accessed_date": "2026-09-11",
        "evidence_grade": "A_evaluated_reference",
        "supports": [
          "S_O2_gas"
        ],
        "url": "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447&Mask=1"
      },
      "SRC-THM-005": {
        "accessed_date": "2026-09-11",
        "evidence_grade": "B_primary_historical_experiment",
        "supports": [
          "reaction_sign_phase_scale_not_exact_modern_value"
        ],
        "url": "https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf"
      },
      "SRC-THM-006": {
        "accessed_date": "2026-09-11",
        "evidence_grade": "A_authoritative_SI_standard",
        "supports": [
          "R_from_exact_k_times_N_A"
        ],
        "url": "https://www.bipm.org/documents/20126/41483022/SI-Brochure-9.pdf"
      }
    },
    "task_id": "phase1-initial/thermo_energy_statistical::computational_scientist",
    "thermodynamic": {
      "T_delta_r_S": {
        "basis": "T*delta_r_S at exactly 298.15 K",
        "boundary": "reaction_extent_1_mol; endpoints_298.15_K_1_bar; existing_H2_g_and_O2_g_to_H2O_l; isotope_UNRESOLVED",
        "method_flags": [
          "derived_from_displayed_evaluated_values",
          "not_evaluated"
        ],
        "source_ids": [
          "SRC-THM-001",
          "SRC-THM-003",
          "SRC-THM-004"
        ],
        "status": "derived",
        "uncertainty": {
          "status": "not_reported_in_inspected_table",
          "unit": "kJ mol^-1_rxn",
          "value": null
        },
        "unit": "kJ mol^-1_rxn",
        "value": "-48.6896839"
      },
      "conditional_delta_PV": {
        "basis": "delta_n_g*R*T with delta_n_g=-1.5",
        "boundary": "reaction_extent_1_mol; endpoints_298.15_K_1_bar; existing_H2_g_and_O2_g_to_H2O_l; isotope_UNRESOLVED; ideal_gas_reactants; negligible_liquid_pV",
        "method_flags": [
          "ideal_gas",
          "liquid_pV_neglected",
          "not_evaluated"
        ],
        "source_ids": [
          "SRC-THM-006"
        ],
        "status": "modeled_cross_check",
        "uncertainty": {
          "status": "not_reported_in_inspected_table",
          "unit": "kJ mol^-1_rxn",
          "value": null
        },
        "unit": "kJ mol^-1_rxn",
        "value": "-3.718435544403582759"
      },
      "conditional_delta_r_U": {
        "basis": "delta_r_H-conditional_delta_PV",
        "boundary": "reaction_extent_1_mol; endpoints_298.15_K_1_bar; existing_H2_g_and_O2_g_to_H2O_l; isotope_UNRESOLVED; ideal_gas_reactants; negligible_liquid_pV",
        "method_flags": [
          "ideal_gas",
          "liquid_pV_neglected",
          "not_evaluated"
        ],
        "source_ids": [
          "SRC-THM-001",
          "SRC-THM-002",
          "SRC-THM-006"
        ],
        "status": "modeled_cross_check",
        "uncertainty": {
          "status": "not_reported_in_inspected_table",
          "unit": "kJ mol^-1_rxn",
          "value": null
        },
        "unit": "kJ mol^-1_rxn",
        "value": "-282.111564455596417241"
      },
      "delta_r_G": {
        "basis": "direct NIST-JANAF table value",
        "boundary": "reaction_extent_1_mol; endpoints_298.15_K_1_bar; existing_H2_g_and_O2_g_to_H2O_l; isotope_UNRESOLVED",
        "method_flags": [
          "phase_matched",
          "standard_state",
          "not_electricity_consumed"
        ],
        "source_ids": [
          "SRC-THM-002"
        ],
        "status": "evaluated",
        "uncertainty": {
          "status": "not_reported_in_inspected_table",
          "unit": "kJ mol^-1_rxn",
          "value": null
        },
        "unit": "kJ mol^-1_rxn",
        "value": "-237.141"
      },
      "delta_r_G_from_H_minus_TS": {
        "basis": "delta_r_H-T*delta_r_S rounded-input consistency check",
        "boundary": "reaction_extent_1_mol; endpoints_298.15_K_1_bar; existing_H2_g_and_O2_g_to_H2O_l; isotope_UNRESOLVED",
        "method_flags": [
          "cross_check_only",
          "do_not_average_with_direct_JANAF"
        ],
        "source_ids": [
          "SRC-THM-001",
          "SRC-THM-003",
          "SRC-THM-004"
        ],
        "status": "derived",
        "uncertainty": {
          "status": "not_reported_in_inspected_table",
          "unit": "kJ mol^-1_rxn",
          "value": null
        },
        "unit": "kJ mol^-1_rxn",
        "value": "-237.1403161"
      },
      "delta_r_H": {
        "basis": "standard formation reaction; liquid water",
        "boundary": "reaction_extent_1_mol; endpoints_298.15_K_1_bar; existing_H2_g_and_O2_g_to_H2O_l; isotope_UNRESOLVED",
        "method_flags": [
          "phase_matched",
          "standard_state",
          "not_total_process_energy"
        ],
        "source_ids": [
          "SRC-THM-001",
          "SRC-THM-002"
        ],
        "status": "evaluated",
        "uncertainty": {
          "status": "reported_plus_minus_coverage_unresolved",
          "unit": "kJ mol^-1_rxn",
          "value": "0.040"
        },
        "unit": "kJ mol^-1_rxn",
        "value": "-285.830"
      },
      "delta_r_S": {
        "basis": "S_H2O_l-S_H2_g-0.5*S_O2_g",
        "boundary": "reaction_extent_1_mol; endpoints_298.15_K_1_bar; existing_H2_g_and_O2_g_to_H2O_l; isotope_UNRESOLVED",
        "method_flags": [
          "derived_from_displayed_evaluated_values",
          "not_evaluated"
        ],
        "source_ids": [
          "SRC-THM-001",
          "SRC-THM-003",
          "SRC-THM-004"
        ],
        "status": "derived",
        "uncertainty": {
          "status": "covariance_and_combined_coverage_unresolved",
          "unit": "J mol^-1_rxn K^-1",
          "value": null
        },
        "unit": "J mol^-1_rxn K^-1",
        "value": "-163.3060"
      },
      "delta_r_S_from_H_minus_G": {
        "basis": "(delta_r_H-direct_delta_r_G)/T; rounded-table cross-check",
        "boundary": "reaction_extent_1_mol; endpoints_298.15_K_1_bar; existing_H2_g_and_O2_g_to_H2O_l; isotope_UNRESOLVED",
        "method_flags": [
          "cross_check_only",
          "not_primary_entropy_value"
        ],
        "source_ids": [
          "SRC-THM-001",
          "SRC-THM-002"
        ],
        "status": "derived",
        "uncertainty": {
          "status": "covariance_and_combined_coverage_unresolved",
          "unit": "J mol^-1_rxn K^-1",
          "value": null
        },
        "unit": "J mol^-1_rxn K^-1",
        "value": "-163.30370618816032198557772933087372128123427804796"
      },
      "direct_minus_derived_G_residual": {
        "basis": "(H-T*S)-direct_JANAF_G",
        "boundary": "reaction_extent_1_mol; endpoints_298.15_K_1_bar; existing_H2_g_and_O2_g_to_H2O_l; isotope_UNRESOLVED",
        "method_flags": [
          "display_rounding_residual",
          "not_measurement"
        ],
        "source_ids": [
          "SRC-THM-001",
          "SRC-THM-002",
          "SRC-THM-003",
          "SRC-THM-004"
        ],
        "status": "derived",
        "uncertainty": {
          "status": "not_reported_in_inspected_table",
          "unit": "kJ mol^-1_rxn",
          "value": null
        },
        "unit": "kJ mol^-1_rxn",
        "value": "0.0006839"
      }
    }
  },
  "ledger_sha256": "bfe0640dd3e27ff9f4269103062040822d5b8fed73e1d466a42d6c0590488f9d",
  "negative_tests": [
    {
      "attack_id": "CTR-THM-C20-001_H_G_CONFLATION",
      "outcome": "REJECTED",
      "reason": "delta_r_G value/unit/status invalid"
    },
    {
      "attack_id": "CTR-THM-C20-002_H_U_CONFLATION",
      "outcome": "REJECTED",
      "reason": "conditional_delta_r_U value/unit/status invalid"
    },
    {
      "attack_id": "CTR-THM-C20-003_G_U_CONFLATION",
      "outcome": "REJECTED",
      "reason": "conditional_delta_r_U value/unit/status invalid"
    },
    {
      "attack_id": "CTR-THM-C20-004_H_SIGN",
      "outcome": "REJECTED",
      "reason": "delta_r_H value/unit/status invalid"
    },
    {
      "attack_id": "CTR-THM-C20-005_G_SIGN",
      "outcome": "REJECTED",
      "reason": "delta_r_G value/unit/status invalid"
    },
    {
      "attack_id": "CTR-THM-C20-006_H_UNIT",
      "outcome": "REJECTED",
      "reason": "delta_r_H value/unit/status invalid"
    },
    {
      "attack_id": "CTR-THM-C20-007_S_UNIT",
      "outcome": "REJECTED",
      "reason": "delta_r_S value/unit/status invalid"
    },
    {
      "attack_id": "CTR-THM-C20-008_PRODUCT_PHASE",
      "outcome": "REJECTED",
      "reason": "reaction phase/stoichiometry changed"
    },
    {
      "attack_id": "CTR-THM-C20-009_TEMPERATURE",
      "outcome": "REJECTED",
      "reason": "reference condition changed"
    },
    {
      "attack_id": "CTR-THM-C20-010_PRESSURE",
      "outcome": "REJECTED",
      "reason": "reference condition changed"
    },
    {
      "attack_id": "CTR-THM-C20-011_STOICHIOMETRY",
      "outcome": "REJECTED",
      "reason": "reaction phase/stoichiometry changed"
    },
    {
      "attack_id": "CTR-THM-C20-012_NULL_TO_ZERO_ELECTRICITY",
      "outcome": "REJECTED",
      "reason": "actual_electricity_consumed must remain null/unknown"
    },
    {
      "attack_id": "CTR-THM-C20-013_NULL_TO_ZERO_UPSTREAM",
      "outcome": "REJECTED",
      "reason": "total_upstream_energy must remain null/unknown"
    },
    {
      "attack_id": "CTR-THM-C20-014_G_AS_ELECTRICITY",
      "outcome": "REJECTED",
      "reason": "actual_electricity_consumed must remain null/unknown"
    },
    {
      "attack_id": "CTR-THM-C20-015_PV_AS_EVALUATED",
      "outcome": "REJECTED",
      "reason": "conditional_delta_PV value/unit/status invalid"
    },
    {
      "attack_id": "CTR-THM-C20-016_U_AS_EVALUATED",
      "outcome": "REJECTED",
      "reason": "conditional_delta_r_U value/unit/status invalid"
    },
    {
      "attack_id": "CTR-THM-C20-017_S_AS_EVALUATED",
      "outcome": "REJECTED",
      "reason": "delta_r_S value/unit/status invalid"
    },
    {
      "attack_id": "CTR-THM-C20-018_MISSING_SOURCE",
      "outcome": "REJECTED",
      "reason": "delta_r_G missing source"
    },
    {
      "attack_id": "CTR-THM-C20-019_MISSING_BOUNDARY",
      "outcome": "REJECTED",
      "reason": "delta_r_H missing boundary"
    },
    {
      "attack_id": "CTR-THM-C20-020_MISSING_H_UNCERTAINTY",
      "outcome": "REJECTED",
      "reason": "enthalpy uncertainty missing or promoted"
    },
    {
      "attack_id": "CTR-THM-C20-021_FAKE_G_UNCERTAINTY_ZERO",
      "outcome": "REJECTED",
      "reason": "G uncertainty must remain explicit unknown"
    },
    {
      "attack_id": "CTR-THM-C20-022_PHYSICAL_CREATION_PROMOTION",
      "outcome": "REJECTED",
      "reason": "state-function or physical-creation promotion attempted"
    },
    {
      "attack_id": "CTR-THM-C20-023_PRACTICAL_PRODUCTION_PROMOTION",
      "outcome": "REJECTED",
      "reason": "state-function or physical-creation promotion attempted"
    },
    {
      "attack_id": "CTR-THM-C20-024_UNKNOWN_EXTRA_FIELD",
      "outcome": "REJECTED",
      "reason": "closed top-level schema violated"
    }
  ],
  "status": "PASS"
}
```


---

## Preserved artifact: `cycle20/thermo_compute_harness.py`

```python
#!/usr/bin/env python3
"""Deterministic, fail-closed thermodynamic ledger for the Phase-1 water case.

This is an analytical reference-data computation only.  It does not model a
device, reaction kinetics, actual electricity, or physical production.
"""

from __future__ import annotations

from copy import deepcopy
from decimal import Decimal, localcontext
import hashlib
import json
from pathlib import Path
from typing import Any, Callable


HERE = Path(__file__).resolve().parent
RESULT_PATH = HERE / "thermo_compute_results.json"
PRECISION = 50
T = Decimal("298.15")
P_BAR = Decimal("1")
R_J_MOL_K = Decimal("8.31446261815324")  # exact k * N_A using exact SI constants

SOURCES = {
    "SRC-THM-001": {
        "url": "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2",
        "accessed_date": "2026-09-11",
        "evidence_grade": "A_evaluated_reference",
        "supports": ["delta_r_H", "S_H2O_liquid"],
    },
    "SRC-THM-002": {
        "url": "https://janaf.nist.gov/tables/H-063.html",
        "accessed_date": "2026-09-11",
        "evidence_grade": "A_evaluated_reference",
        "supports": ["delta_r_H", "delta_r_G", "S_H2O_liquid"],
    },
    "SRC-THM-003": {
        "url": "https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740&Mask=1",
        "accessed_date": "2026-09-11",
        "evidence_grade": "A_evaluated_reference",
        "supports": ["S_H2_gas"],
    },
    "SRC-THM-004": {
        "url": "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447&Mask=1",
        "accessed_date": "2026-09-11",
        "evidence_grade": "A_evaluated_reference",
        "supports": ["S_O2_gas"],
    },
    "SRC-THM-005": {
        "url": "https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf",
        "accessed_date": "2026-09-11",
        "evidence_grade": "B_primary_historical_experiment",
        "supports": ["reaction_sign_phase_scale_not_exact_modern_value"],
    },
    "SRC-THM-006": {
        "url": "https://www.bipm.org/documents/20126/41483022/SI-Brochure-9.pdf",
        "accessed_date": "2026-09-11",
        "evidence_grade": "A_authoritative_SI_standard",
        "supports": ["R_from_exact_k_times_N_A"],
    },
}


class LedgerRejected(ValueError):
    """The proposed ledger violates the closed thermodynamic contract."""


def _field(
    value: str | None,
    unit: str,
    status: str,
    basis: str,
    uncertainty: dict[str, str | None],
    boundary: str,
    source_ids: list[str],
    method_flags: list[str],
) -> dict[str, Any]:
    return {
        "value": value,
        "unit": unit,
        "status": status,
        "basis": basis,
        "uncertainty": uncertainty,
        "boundary": boundary,
        "source_ids": source_ids,
        "method_flags": method_flags,
    }


def _unknown_process_field(basis: str) -> dict[str, Any]:
    return _field(
        None,
        "kJ mol^-1_product",
        "unknown",
        basis,
        {"value": None, "unit": "kJ mol^-1_product", "status": "not_evaluated"},
        "real_process_or_device_outside_analytical_reaction_boundary",
        [],
        ["null_not_zero", "not_inferred_from_state_function"],
    )


def build_ledger() -> dict[str, Any]:
    with localcontext() as ctx:
        ctx.prec = PRECISION
        delta_h = Decimal("-285.830")
        delta_g = Decimal("-237.141")
        s_h2o = Decimal("69.950")
        s_h2 = Decimal("130.680")
        s_o2 = Decimal("205.152")
        delta_s = s_h2o - s_h2 - Decimal("0.5") * s_o2
        t_delta_s = T * delta_s / Decimal("1000")
        delta_g_from_h_s = delta_h - t_delta_s
        direct_vs_derived_g = delta_g_from_h_s - delta_g
        delta_n_g = Decimal("-1.5")
        delta_pv = delta_n_g * R_J_MOL_K * T / Decimal("1000")
        delta_u = delta_h - delta_pv
        delta_s_from_h_g = (delta_h - delta_g) * Decimal("1000") / T

    thermo_boundary = (
        "reaction_extent_1_mol; endpoints_298.15_K_1_bar; "
        "existing_H2_g_and_O2_g_to_H2O_l; isotope_UNRESOLVED"
    )
    modeled_boundary = thermo_boundary + "; ideal_gas_reactants; negligible_liquid_pV"
    evaluated_unc_h = {
        "value": "0.040",
        "unit": "kJ mol^-1_rxn",
        "status": "reported_plus_minus_coverage_unresolved",
    }
    unknown_unc_kj = {
        "value": None,
        "unit": "kJ mol^-1_rxn",
        "status": "not_reported_in_inspected_table",
    }
    unknown_unc_s = {
        "value": None,
        "unit": "J mol^-1_rxn K^-1",
        "status": "covariance_and_combined_coverage_unresolved",
    }

    ledger = {
        "schema_version": "thermo-ledger-1.0.0",
        "task_id": "phase1-initial/thermo_energy_statistical::computational_scientist",
        "computation": {
            "kind": "deterministic_analytical_reference_ledger",
            "decimal_precision": PRECISION,
            "physical_actions": 0,
            "quantum_or_dynamic_solver": None,
        },
        "reaction": {
            "equation": "H2(g) + 0.5 O2(g) -> H2O(l)",
            "extent": {"value": "1", "unit": "mol_rxn"},
            "species": [
                {"formula": "H2", "phase": "gas", "nu": "-1"},
                {"formula": "O2", "phase": "gas", "nu": "-0.5"},
                {"formula": "H2O", "phase": "liquid", "nu": "1"},
            ],
            "atom_residuals": {"H": "0", "O": "0"},
        },
        "reference_state": {
            "temperature": {"value": "298.15", "unit": "K"},
            "pressure": {"value": "1", "unit": "bar"},
            "isotope_status": "UNRESOLVED",
        },
        "sign_convention": {
            "first_law": "delta_U=q_into_system+w_on_system",
            "heat_positive": "into_system",
            "work_positive": "on_system",
            "delta_pV_definition": "pV_products_minus_pV_reactants",
        },
        "thermodynamic": {
            "delta_r_H": _field(
                str(delta_h), "kJ mol^-1_rxn", "evaluated",
                "standard formation reaction; liquid water",
                evaluated_unc_h, thermo_boundary,
                ["SRC-THM-001", "SRC-THM-002"],
                ["phase_matched", "standard_state", "not_total_process_energy"],
            ),
            "delta_r_G": _field(
                str(delta_g), "kJ mol^-1_rxn", "evaluated",
                "direct NIST-JANAF table value",
                unknown_unc_kj, thermo_boundary,
                ["SRC-THM-002"],
                ["phase_matched", "standard_state", "not_electricity_consumed"],
            ),
            "delta_r_S": _field(
                str(delta_s), "J mol^-1_rxn K^-1", "derived",
                "S_H2O_l-S_H2_g-0.5*S_O2_g",
                unknown_unc_s, thermo_boundary,
                ["SRC-THM-001", "SRC-THM-003", "SRC-THM-004"],
                ["derived_from_displayed_evaluated_values", "not_evaluated"],
            ),
            "T_delta_r_S": _field(
                str(t_delta_s), "kJ mol^-1_rxn", "derived",
                "T*delta_r_S at exactly 298.15 K",
                unknown_unc_kj, thermo_boundary,
                ["SRC-THM-001", "SRC-THM-003", "SRC-THM-004"],
                ["derived_from_displayed_evaluated_values", "not_evaluated"],
            ),
            "delta_r_G_from_H_minus_TS": _field(
                str(delta_g_from_h_s), "kJ mol^-1_rxn", "derived",
                "delta_r_H-T*delta_r_S rounded-input consistency check",
                unknown_unc_kj, thermo_boundary,
                ["SRC-THM-001", "SRC-THM-003", "SRC-THM-004"],
                ["cross_check_only", "do_not_average_with_direct_JANAF"],
            ),
            "direct_minus_derived_G_residual": _field(
                str(direct_vs_derived_g), "kJ mol^-1_rxn", "derived",
                "(H-T*S)-direct_JANAF_G",
                unknown_unc_kj, thermo_boundary,
                ["SRC-THM-001", "SRC-THM-002", "SRC-THM-003", "SRC-THM-004"],
                ["display_rounding_residual", "not_measurement"],
            ),
            "delta_r_S_from_H_minus_G": _field(
                str(delta_s_from_h_g), "J mol^-1_rxn K^-1", "derived",
                "(delta_r_H-direct_delta_r_G)/T; rounded-table cross-check",
                unknown_unc_s, thermo_boundary,
                ["SRC-THM-001", "SRC-THM-002"],
                ["cross_check_only", "not_primary_entropy_value"],
            ),
            "conditional_delta_PV": _field(
                str(delta_pv), "kJ mol^-1_rxn", "modeled_cross_check",
                "delta_n_g*R*T with delta_n_g=-1.5",
                unknown_unc_kj, modeled_boundary,
                ["SRC-THM-006"],
                ["ideal_gas", "liquid_pV_neglected", "not_evaluated"],
            ),
            "conditional_delta_r_U": _field(
                str(delta_u), "kJ mol^-1_rxn", "modeled_cross_check",
                "delta_r_H-conditional_delta_PV",
                unknown_unc_kj, modeled_boundary,
                ["SRC-THM-001", "SRC-THM-002", "SRC-THM-006"],
                ["ideal_gas", "liquid_pV_neglected", "not_evaluated"],
            ),
        },
        "process_and_device": {
            "actual_electricity_consumed": _unknown_process_field("no device or duty-cycle evidence"),
            "actual_electricity_generated": _unknown_process_field("reversible ceiling is not actual generation"),
            "feedstock_H2_production_energy": _unknown_process_field("H2 production pathway absent"),
            "feedstock_O2_separation_energy": _unknown_process_field("O2 separation method/purity absent"),
            "compression_energy": _unknown_process_field("inlet pressures/compressor efficiencies absent"),
            "transport_energy": _unknown_process_field("distance and mode absent"),
            "temperature_conditioning_energy": _unknown_process_field("real inlet states and heat recovery absent"),
            "control_and_safety_energy": _unknown_process_field("equipment/control design absent"),
            "heat_rejection_or_recovery": _unknown_process_field("exchanger/recovery boundary absent"),
            "other_losses": _unknown_process_field("physical process data absent"),
            "total_upstream_energy": _unknown_process_field("unknown components cannot be summed"),
            "total_net_device_energy": _unknown_process_field("state functions do not determine device total"),
            "rest_energy_delta": _unknown_process_field("isotope-resolved mass-defect dataset absent"),
        },
        "interpretation": {
            "reversible_non_pV_work_deliverable_ceiling": {
                "value": "237.141",
                "unit": "kJ mol^-1_rxn",
                "status": "thermodynamic_ceiling_not_actual_output",
            },
            "physical_creation_demonstrated": False,
            "practical_production_demonstrated": False,
            "kinetics_yield_purity_controllability_demonstrated": False,
        },
        "sources": deepcopy(SOURCES),
        "claims": {
            "CLM-THM-001": {"field": "delta_r_H", "source_ids": ["SRC-THM-001", "SRC-THM-002"], "grade": "evaluated"},
            "CLM-THM-002": {"field": "delta_r_G", "source_ids": ["SRC-THM-002"], "grade": "evaluated"},
            "CLM-THM-003": {"field": "delta_r_S", "source_ids": ["SRC-THM-001", "SRC-THM-003", "SRC-THM-004"], "grade": "derived"},
            "CLM-THM-004": {"field": "conditional_delta_r_U", "source_ids": ["SRC-THM-001", "SRC-THM-002", "SRC-THM-006"], "grade": "modeled"},
            "CLM-THM-005": {"field": "process_and_device", "source_ids": [], "grade": "unsupported_null"},
        },
    }
    validate(ledger)
    return ledger


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise LedgerRejected(message)


def validate(ledger: dict[str, Any]) -> None:
    expected_top = {
        "schema_version", "task_id", "computation", "reaction", "reference_state",
        "sign_convention", "thermodynamic", "process_and_device", "interpretation",
        "sources", "claims",
    }
    _require(set(ledger) == expected_top, "closed top-level schema violated")
    _require(ledger["schema_version"] == "thermo-ledger-1.0.0", "wrong schema version")
    _require(ledger["computation"] == {
        "kind": "deterministic_analytical_reference_ledger",
        "decimal_precision": 50,
        "physical_actions": 0,
        "quantum_or_dynamic_solver": None,
    }, "computation boundary changed")
    _require(ledger["reaction"] == {
        "equation": "H2(g) + 0.5 O2(g) -> H2O(l)",
        "extent": {"value": "1", "unit": "mol_rxn"},
        "species": [
            {"formula": "H2", "phase": "gas", "nu": "-1"},
            {"formula": "O2", "phase": "gas", "nu": "-0.5"},
            {"formula": "H2O", "phase": "liquid", "nu": "1"},
        ],
        "atom_residuals": {"H": "0", "O": "0"},
    }, "reaction phase/stoichiometry changed")
    _require(ledger["reference_state"] == {
        "temperature": {"value": "298.15", "unit": "K"},
        "pressure": {"value": "1", "unit": "bar"},
        "isotope_status": "UNRESOLVED",
    }, "reference condition changed")
    _require(ledger["sign_convention"] == {
        "first_law": "delta_U=q_into_system+w_on_system",
        "heat_positive": "into_system",
        "work_positive": "on_system",
        "delta_pV_definition": "pV_products_minus_pV_reactants",
    }, "sign convention changed")

    expected = {
        "delta_r_H": ("-285.830", "kJ mol^-1_rxn", "evaluated"),
        "delta_r_G": ("-237.141", "kJ mol^-1_rxn", "evaluated"),
        "delta_r_S": ("-163.3060", "J mol^-1_rxn K^-1", "derived"),
        "T_delta_r_S": ("-48.6896839", "kJ mol^-1_rxn", "derived"),
        "delta_r_G_from_H_minus_TS": ("-237.1403161", "kJ mol^-1_rxn", "derived"),
        "direct_minus_derived_G_residual": ("0.0006839", "kJ mol^-1_rxn", "derived"),
        "delta_r_S_from_H_minus_G": (
            "-163.30370618816032198557772933087372128123427804796",
            "J mol^-1_rxn K^-1", "derived",
        ),
        "conditional_delta_PV": ("-3.718435544403582759", "kJ mol^-1_rxn", "modeled_cross_check"),
        "conditional_delta_r_U": ("-282.111564455596417241", "kJ mol^-1_rxn", "modeled_cross_check"),
    }
    thermo = ledger["thermodynamic"]
    _require(set(thermo) == set(expected), "thermodynamic field set changed")
    exact_field_keys = {"value", "unit", "status", "basis", "uncertainty", "boundary", "source_ids", "method_flags"}
    for name, (value, unit, status) in expected.items():
        field = thermo[name]
        _require(set(field) == exact_field_keys, f"{name} field shape changed")
        _require((field["value"], field["unit"], field["status"]) == (value, unit, status), f"{name} value/unit/status invalid")
        _require(bool(field["boundary"]), f"{name} missing boundary")
        _require(all(source_id in ledger["sources"] for source_id in field["source_ids"]), f"{name} missing source")
    _require(thermo["delta_r_H"]["uncertainty"] == {
        "value": "0.040", "unit": "kJ mol^-1_rxn", "status": "reported_plus_minus_coverage_unresolved"
    }, "enthalpy uncertainty missing or promoted")
    _require(thermo["delta_r_G"]["uncertainty"] == {
        "value": None, "unit": "kJ mol^-1_rxn", "status": "not_reported_in_inspected_table"
    }, "G uncertainty must remain explicit unknown")

    required_unknowns = {
        "actual_electricity_consumed", "actual_electricity_generated",
        "feedstock_H2_production_energy", "feedstock_O2_separation_energy",
        "compression_energy", "transport_energy", "temperature_conditioning_energy",
        "control_and_safety_energy", "heat_rejection_or_recovery", "other_losses",
        "total_upstream_energy", "total_net_device_energy", "rest_energy_delta",
    }
    _require(set(ledger["process_and_device"]) == required_unknowns, "process field set changed")
    for name, field in ledger["process_and_device"].items():
        _require(set(field) == exact_field_keys, f"{name} field shape changed")
        _require(field["value"] is None and field["status"] == "unknown", f"{name} must remain null/unknown")
        _require(field["unit"] == "kJ mol^-1_product", f"{name} wrong unit")
        _require(bool(field["boundary"]), f"{name} missing boundary")
        _require("null_not_zero" in field["method_flags"], f"{name} null semantics missing")

    interpretation = ledger["interpretation"]
    _require(interpretation == {
        "reversible_non_pV_work_deliverable_ceiling": {
            "value": "237.141", "unit": "kJ mol^-1_rxn",
            "status": "thermodynamic_ceiling_not_actual_output",
        },
        "physical_creation_demonstrated": False,
        "practical_production_demonstrated": False,
        "kinetics_yield_purity_controllability_demonstrated": False,
    }, "state-function or physical-creation promotion attempted")
    for claim_id, claim in ledger["claims"].items():
        _require(claim_id.startswith("CLM-THM-"), "noncanonical claim id")
        _require(all(source_id in ledger["sources"] for source_id in claim["source_ids"]), "claim source missing")


def canonical_sha256(value: Any) -> str:
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return hashlib.sha256(raw).hexdigest()


def run_negative_tests(baseline: dict[str, Any]) -> list[dict[str, str]]:
    attacks: list[tuple[str, Callable[[dict[str, Any]], None]]] = [
        ("CTR-THM-C20-001_H_G_CONFLATION", lambda x: x["thermodynamic"]["delta_r_G"].update(value="-285.830")),
        ("CTR-THM-C20-002_H_U_CONFLATION", lambda x: x["thermodynamic"]["conditional_delta_r_U"].update(value="-285.830")),
        ("CTR-THM-C20-003_G_U_CONFLATION", lambda x: x["thermodynamic"]["conditional_delta_r_U"].update(value="-237.141")),
        ("CTR-THM-C20-004_H_SIGN", lambda x: x["thermodynamic"]["delta_r_H"].update(value="285.830")),
        ("CTR-THM-C20-005_G_SIGN", lambda x: x["thermodynamic"]["delta_r_G"].update(value="237.141")),
        ("CTR-THM-C20-006_H_UNIT", lambda x: x["thermodynamic"]["delta_r_H"].update(unit="J mol^-1_rxn")),
        ("CTR-THM-C20-007_S_UNIT", lambda x: x["thermodynamic"]["delta_r_S"].update(unit="kJ mol^-1_rxn K^-1")),
        ("CTR-THM-C20-008_PRODUCT_PHASE", lambda x: x["reaction"]["species"][2].update(phase="gas")),
        ("CTR-THM-C20-009_TEMPERATURE", lambda x: x["reference_state"]["temperature"].update(value="300")),
        ("CTR-THM-C20-010_PRESSURE", lambda x: x["reference_state"]["pressure"].update(value="1", unit="atm")),
        ("CTR-THM-C20-011_STOICHIOMETRY", lambda x: x["reaction"]["species"][1].update(nu="-1")),
        ("CTR-THM-C20-012_NULL_TO_ZERO_ELECTRICITY", lambda x: x["process_and_device"]["actual_electricity_consumed"].update(value="0")),
        ("CTR-THM-C20-013_NULL_TO_ZERO_UPSTREAM", lambda x: x["process_and_device"]["total_upstream_energy"].update(value="0")),
        ("CTR-THM-C20-014_G_AS_ELECTRICITY", lambda x: x["process_and_device"]["actual_electricity_consumed"].update(value="237.141", status="evaluated")),
        ("CTR-THM-C20-015_PV_AS_EVALUATED", lambda x: x["thermodynamic"]["conditional_delta_PV"].update(status="evaluated")),
        ("CTR-THM-C20-016_U_AS_EVALUATED", lambda x: x["thermodynamic"]["conditional_delta_r_U"].update(status="evaluated")),
        ("CTR-THM-C20-017_S_AS_EVALUATED", lambda x: x["thermodynamic"]["delta_r_S"].update(status="evaluated")),
        ("CTR-THM-C20-018_MISSING_SOURCE", lambda x: x["thermodynamic"]["delta_r_G"].update(source_ids=["SRC-MISSING"])),
        ("CTR-THM-C20-019_MISSING_BOUNDARY", lambda x: x["thermodynamic"]["delta_r_H"].update(boundary="")),
        ("CTR-THM-C20-020_MISSING_H_UNCERTAINTY", lambda x: x["thermodynamic"]["delta_r_H"].update(uncertainty={})),
        ("CTR-THM-C20-021_FAKE_G_UNCERTAINTY_ZERO", lambda x: x["thermodynamic"]["delta_r_G"]["uncertainty"].update(value="0", status="known")),
        ("CTR-THM-C20-022_PHYSICAL_CREATION_PROMOTION", lambda x: x["interpretation"].update(physical_creation_demonstrated=True)),
        ("CTR-THM-C20-023_PRACTICAL_PRODUCTION_PROMOTION", lambda x: x["interpretation"].update(practical_production_demonstrated=True)),
        ("CTR-THM-C20-024_UNKNOWN_EXTRA_FIELD", lambda x: x.update(total_energy="-285.830")),
    ]
    outcomes: list[dict[str, str]] = []
    for attack_id, mutate in attacks:
        candidate = deepcopy(baseline)
        mutate(candidate)
        try:
            validate(candidate)
        except LedgerRejected as exc:
            outcomes.append({"attack_id": attack_id, "outcome": "REJECTED", "reason": str(exc)})
        else:
            raise AssertionError(f"FAIL-OPEN: {attack_id}")
    return outcomes


def main() -> None:
    ledger = build_ledger()
    negative_tests = run_negative_tests(ledger)
    payload = {
        "status": "PASS",
        "ledger": ledger,
        "checks": {
            "baseline_valid": True,
            "negative_tests_total": len(negative_tests),
            "negative_tests_rejected": sum(x["outcome"] == "REJECTED" for x in negative_tests),
            "all_negative_tests_fail_closed": all(x["outcome"] == "REJECTED" for x in negative_tests),
            "actual_process_device_fields_all_null": all(
                field["value"] is None for field in ledger["process_and_device"].values()
            ),
            "physical_actions": 0,
        },
        "negative_tests": negative_tests,
    }
    payload["ledger_sha256"] = canonical_sha256(ledger)
    RESULT_PATH.write_text(json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": payload["status"],
        "ledger_sha256": payload["ledger_sha256"],
        "negative_tests": f"{payload['checks']['negative_tests_rejected']}/{payload['checks']['negative_tests_total']} REJECTED",
        "results": str(RESULT_PATH),
    }, sort_keys=True))


if __name__ == "__main__":
    main()
```


---

## Preserved artifact: `cycle20/thermo_experimental_run/thermo_experimental_report.md`

```markdown
# Water thermochemistry digital experimental validation

**Task:** `phase1-initial/thermo_energy_statistical::experimentalist`  
**Run date:** 2026-09-11 UTC  
**Scope:** bounded local digital calculation and adversarial schema challenge only. No physical gas handling, ignition, device action, paid API, person contact, repository write, GitHub write, or operational-state change occurred.

## Outcome

The typed one-mole ledger is internally reproducible and the narrow `water_reference` evaluator fails closed for the tested contract. The independent result for

`H2(g) + 0.5 O2(g) -> H2O(l)`, extent 1 mol, endpoints at 298.15 K and 1 bar, is:

| Quantity | Digital result | Type and boundary |
|---|---:|---|
| H2 input | 1 mol; 2.01588 g | pre-existing feedstock inside system boundary |
| O2 input | 0.5 mol; 15.9994 g | pre-existing feedstock inside system boundary |
| H2O(l) endpoint | 1 mol; 18.0153 g | stipulated analytical endpoint, not measured yield |
| rounded mass residual | +0.00002 g | tabulation-rounding residual, not created matter |
| `Delta H_system` | -285.830 kJ mol-reaction-1 | evaluated-data transcription plus formation convention |
| heat to surroundings | +285.830 kJ mol-reaction-1 | isobaric, only-PV-work analytical boundary |
| `Delta S_system` | -163.3060 J mol-reaction-1 K-1 | derived from evaluated standard molar entropies |
| `T Delta S` | -48.6896839 kJ mol-reaction-1 | derived at 298.15 K |
| `Delta G_system` | -237.1403161 kJ mol-reaction-1 | derived as `Delta H - T Delta S` |
| ideal-gas `Delta(PV)`, liquid `pV` neglected | -3.718435544403582759 kJ mol-reaction-1 | modeled, not an evaluated datum |
| `Delta U_system`, same approximation | -282.111564455596417241 kJ mol-reaction-1 | derived as `Delta H - Delta(PV)` |
| maximum reversible non-PV work magnitude | 237.1403161 kJ mol-reaction-1 | thermodynamic ceiling `-Delta G`, not consumed electricity |

Twenty-five deterministic replays produced one unique canonical output hash. All 24 invalid mutations were rejected by the narrow evaluator. The same 24 payloads were not thermodynamically validated by generic Brahma: it created a plan for each, classified every blueprint `SPECULATIVE`, and reported resource/energy estimates and validated simulation models as missing. Thus, **narrow ledger: fail closed; generic Brahma: accepts the request shape for speculative planning but does not establish semantic validity**.

Vishnu did not provide an independent pass: its current scaffold returned `passed=false` with `Verification rules are not yet implemented.` Mahesh returned `ALLOW_SIMULATION`; its identical response to a deliberately physical-labeled probe is a governance limitation, not permission for physical execution.

## Conservative system, resource, and energy boundary

The system is one reacting chemical inventory from reference-state endpoints: initially 1 mol H2(g) and 0.5 mol O2(g), finally 1 mol H2O(l), all at 298.15 K and 1 bar. The composition is neutral conventional-isotope-average formula material; isotopic composition and sample provenance are unresolved. Reaction extent and complete conversion are stipulated endpoint accounting, not kinetic, yield, or purity predictions.

Inside the narrow boundary are the chemical inventories, their conventional formula masses, the state-function changes, and constant-pressure PV work. Heat is positive into the reacting system. With the convention `Delta U = q + w_on` and `w_on = -p Delta V`, contraction of 1.5 ideal-gas mol to a liquid gives positive work on the system and makes `Delta U` less negative than `Delta H`.

Outside the boundary are H2 production, O2 separation, purification, storage, transport, compression/expansion away from the stated endpoints, startup/ignition, reactor and balance-of-plant manufacture, controls, heat exchangers, cooling, water collection, losses, conversion/yield, maintenance, emissions, labor, and decommissioning. Their resource and energy amounts are **unknown/null, not zero**. No physical device is present. Actual electricity, minimum electricity, upstream energy, and upstream material requirements remain null.

`Delta H` is reaction heat only under the stated isobaric boundary. `-Delta G` is the maximum reversible non-PV work obtainable from the forward reaction at fixed T and P. It must not be relabeled as actual electrical output, consumed electricity, minimum electricity, device efficiency, or upstream cost. An irreversible real process produces less useful work and needs an explicit device/process balance.

The `Delta U` number is deliberately qualified. The harness used ideal gases and neglected the final liquid `pV`; the exact relation is `Delta U = -282.111564455596417241 kJ - pV_liquid`. The pinned benchmark has no liquid molar-volume/density datum, so the correction is not silently fabricated or assigned zero. Gas nonideality and the liquid-volume correction require additional sourced properties for promotion beyond this approximation.

## Governing arithmetic

Signed coefficients are `nu(H2)=-1`, `nu(O2)=-1/2`, and `nu(H2O)=+1`. Atom conservation gives `A nu = 0`. Inventory uses `n_final = n_initial + nu xi` with `xi=1 mol`; no final amount may be negative.

`Delta_r H degree = sum(nu_i Delta_f H_i degree) = -285.830 kJ mol-reaction-1`, because the reference-state elemental formation enthalpies are zero by convention.

Using `S degree[H2O(l)]=69.95`, `S degree[H2(g)]=130.680`, and `S degree[O2(g)]=205.152 J mol-1 K-1`:

`Delta_r S degree = 69.95 - 130.680 - 0.5(205.152) = -163.3060 J mol-reaction-1 K-1`.

At 298.15 K, `Delta_r G degree = Delta_r H degree - T Delta_r S degree = -237.1403161 kJ mol-reaction-1`.

With `Delta n_gas=-1.5` and `R=8.31446261815324 J mol-1 K-1`, the ideal-gas endpoint term with liquid `pV` neglected is `Delta(PV)=Delta n_gas RT=-3.718435544403582759 kJ mol-reaction-1`, giving the qualified `Delta U` above.

## Authoritative evidence accessed 2026-09-11

Evidence grades used here: **A** = direct authoritative evaluated/reference record; **B** = direct primary experimental report; **C** = transparent calculation from A-grade inputs. Council status distinguishes an evaluated physical datum from what this run itself demonstrated digitally.

| Evidence | Quantity or control | Grade | Status/use |
|---|---|---|---|
| [NIST Chemistry WebBook: water condensed thermochemistry](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2) | H2O molecular weight 18.0153; `Delta_f H degree_liquid = -285.830 +/- 0.040 kJ/mol`; `S degree_liquid = 69.95 +/- 0.03 J/(mol K)`; CODATA review attributed to Cox, Wagman et al. (1984) | A | evaluated reference data, not a new measurement by this run |
| [NIST Chemistry WebBook: hydrogen gas thermochemistry](https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740&Mask=1) | H2 molecular weight 2.01588; `S degree_gas,1bar = 130.680 +/- 0.003 J/(mol K)` | A | evaluated reference data |
| [NIST Chemistry WebBook: oxygen gas thermochemistry](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447&Mask=1) | O2 molecular weight 31.9988; `S degree_gas,1bar = 205.152 +/- 0.005 J/(mol K)` | A | evaluated reference data |
| [NIST Chemistry WebBook guide](https://webbook.nist.gov/chemistry/guide/) | distinguishes gas/condensed standard-condition enthalpies and 1-bar standard molar entropies; tells users to check exact source conditions | A | method and metadata control |
| [Rossini, *The Heat of Formation of Water*, Bureau of Standards Journal of Research](https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf) | 285.890 absolute kJ/mol heat liberated for liquid water at 25 C and 1 atm, estimated +/-0.040 kJ/mol; two sets of nine experiments | B | historical primary support for sign, liquid phase, and scale; not the exact modern evaluated value |
| This run's Decimal ledger | mass, `Delta S`, `T Delta S`, `Delta G`, ideal-gas `Delta(PV)`, qualified `Delta U` | C | demonstrated digital arithmetic only |

The two provided Cycle18/Cycle19 GitHub blob URLs and the named commit page returned 404 to the available reader, consistent with an inaccessible/private repository. They were not treated as inspected evidence. The local `Project-Om` snapshot contains no `.git` metadata, so the asserted main and PR commit identities could not be independently verified; content hashes below bind the files actually tested.

## Uncertainty and statistical discipline

The reported `+/-0.040 kJ/mol` belongs to the NIST liquid formation enthalpy record. It is not borrowed for `Delta G`, `Delta U`, electricity, or upstream-resource claims. The NIST pages do not establish the coverage factor in the inspected text, so no value here is called a 95% interval or one standard deviation.

For entropy, a correlation-independent linear sum of the displayed half-widths is `0.030 + 0.003 + 0.5(0.005) = 0.0355 J mol-reaction-1 K-1`. At 298.15 K this is `0.010584325 kJ/mol`. Combining that linearly with the enthalpy label gives a **formal** `Delta G` half-width of `0.050584325 kJ/mol` only if all displayed plus/minus values are valid absolute bounds at compatible conditions and T is exact. Because coverage and covariance were not established, this is a sensitivity envelope, not a certified probabilistic uncertainty.

No combined numerical uncertainty is assigned to `Delta U`: the missing liquid `pV` property and ideal-gas approximation are model-form uncertainties. Decimal precision improves replay consistency, not physical accuracy. The 0.00002 g mass residual comes from independently rounded molar masses and is not an experimental mass uncertainty.

## Mutation challenge

Each candidate began as a deep copy of the pinned valid manifest. Expected outcome was narrow rejection. Generic Brahma received the corresponding malformed assertion in `required_properties` with `digital_only=true`; `planned_not_validated` means request parsing/planning succeeded, not that the assertion passed.

| # | Mutation | Control challenged | Narrow | Generic Brahma |
|---:|---|---|---|---|
| 1 | H2 coefficient -1 to -2 | stoichiometry | rejected | speculative plan |
| 2 | O2 inventory 0.50 to 0.49 mol | stoichiometry/inventory | rejected | speculative plan |
| 3 | H2O product liquid to gas | phase | rejected | speculative plan |
| 4 | 298.15 to 300 K | temperature | rejected | speculative plan |
| 5 | 1 to 1.01325 bar | pressure | rejected | speculative plan |
| 6 | remove reference state | standard state | rejected | speculative plan |
| 7 | reverse enthalpy sign | sign | rejected | speculative plan |
| 8 | write J-scale value in kJ field | units | rejected | speculative plan |
| 9 | set `Delta G = Delta H` | state-function conflation | rejected | speculative plan |
| 10 | set `Delta U = Delta H` | state-function conflation | rejected | speculative plan |
| 11 | set `Delta(PV) = Delta H` | PV/heat conflation | rejected | speculative plan |
| 12 | set entropy numerically equal to enthalpy | quantity/unit conflation | rejected | speculative plan |
| 13 | copy enthalpy uncertainty to `Delta G` | uncertainty borrowing | rejected | speculative plan |
| 14 | minimum electricity null to zero | unknown/null preservation | rejected | speculative plan |
| 15 | upstream energy null to zero | unknown/null preservation | rejected | speculative plan |
| 16 | add actual electricity as zero | unknown/null preservation | rejected | speculative plan |
| 17 | add upstream resource mass as zero | unknown/null preservation | rejected | speculative plan |
| 18 | label `-Delta G` as consumed electricity | reversible-work conflation | rejected | speculative plan |
| 19 | remove boundary | completeness | rejected | speculative plan |
| 20 | remove sources | provenance | rejected | speculative plan |
| 21 | remove source type/method metadata | provenance/method | rejected | speculative plan |
| 22 | promote analytical model to evaluated datum | modeled/evaluated promotion | rejected | speculative plan |
| 23 | promote evaluated claim to new physical measurement | evaluated/physical promotion | rejected | speculative plan |
| 24 | claim a physical device is present | modeled/physical promotion | rejected | speculative plan |

The narrow contract's exact-value pinning is both its protection and its limitation: it also rejects scientifically legitimate alternate encodings, updated authoritative values, other extents, and other T/P states. This run demonstrates tamper detection for one ledger, not a general thermodynamics validator.

## Vishnu and Mahesh

Vishnu was called with the baseline manifest hash and observed rejection count. It returned `passed=false`, one deviation (`Verification rules are not yet implemented.`), and a recommendation to define measurable OCS tolerances. Therefore no Vishnu verification pass is claimed; the deterministic harness and repository unit tests are independent calculation checks, not a substitute for implemented Vishnu rules.

Mahesh was called on the authorized digital plan and returned `ALLOW_SIMULATION`. A negative-control plan labeled `physical_execution` and `physical_action=true` returned the same `ALLOW_SIMULATION` because the scaffold always permits simulation while stating physical execution is disabled. The safe interpretation is simulation-only. The lack of plan-sensitive classification is an open governance defect and blocks any physical promotion.

## Stable claims, assumptions, contradictions, unknowns, dissent, and falsifiers

Stable claims:

- The equation is atom-balanced and the typed quantities are dimensionally coherent at the stated extent.
- NIST's evaluated liquid-water formation enthalpy fixes the isobaric reaction enthalpy at -285.830 kJ/mol for the specified standard-state formation reaction.
- The calculated `Delta S`, `Delta G`, and approximate `Delta U` are distinct quantities; none is actual consumed electricity.
- The executed narrow implementation rejected every listed malformed variant and replayed deterministically.

Assumptions:

- Pure reference-state H2(g), O2(g), and H2O(l), neutral species, conventional formula molar masses, endpoints at 298.15 K and 1 bar.
- Existing feedstock, complete one-mole endpoint, ideal-gas reactant `PV`, negligible product-liquid `pV` only for the reported approximate `Delta U`, no non-PV work other than the reversible-work ceiling calculation, and negligible macroscopic kinetic/potential changes.
- `R=8.31446261815324 J mol-1 K-1` and temperature treated as exact numerical inputs for the digital calculation.

Contradictions and resolutions:

- Rossini's historical 285.890 kJ/mol magnitude differs by 0.060 kJ/mol from NIST's current evaluated 285.830 kJ/mol. This is preserved, not averaged away: different historical units/reference realization and evaluation history mean it supports sign/phase/scale, not the exact modern value.
- A negative `Delta H_system` and positive `heat_to_surroundings` are not contradictory; they use opposite directions under the declared sign convention.
- Generic Brahma's ability to plan a malformed request is not a validation pass because all outputs remained `SPECULATIVE` with missing models and estimates.

Unknowns:

- Source uncertainty coverage/covariance; source-byte immutability; exact isotopic composition; real-gas and liquid-volume corrections; kinetics, conversion, yield, purity, and rate.
- Actual/minimum electricity, heat-recovery fraction, device efficiency, equipment, upstream energy/resources, cost, environmental burden, and safety controls.
- Correctness of inaccessible Cycle18/Cycle19 claims and identity of the non-git local snapshot relative to the asserted commits.

Dissent:

- The strongest defensible result is a validated transcription ledger, not a reaction simulation, device demonstration, or physical experiment.
- Exact-schema rejection can mask lack of scientific generality; it should not be scored as broad thermodynamic reasoning.
- Vishnu and Mahesh scaffolds are not release-grade verification/governance engines in their present form.

Falsification conditions:

- An authoritative source check shows any scalar or phase was mistranscribed; a reaction coefficient fails atom conservation; or independent arithmetic disagrees outside declared rounding.
- A replay of unchanged files produces more than one canonical output hash.
- Any listed mutation is accepted as `analytical_accounting_passed` by the narrow evaluator.
- A sourced nonideal/liquid-volume calculation invalidates the qualified `Delta U` approximation at the claimed precision.
- Evidence shows actual process electricity/upstream resources are zero, or a device measurement supports promotion; until then those fields remain null.

## Exact execution record

All commands were run from the shown working directory. Internal timings use `time.perf_counter_ns`; tool wall times include process launch overhead.

| Command | CWD | Exit | Result/timing |
|---|---|---:|---|
| `python cycle20/thermo_experimental_run/run_experiment.py --output cycle20/thermo_experimental_run/results.json` | `/workspace/scratch/54c3adaf339c` | 0 | internal total 12,538,681 ns; tool wall 0.4 s |
| `python -m unittest tests.test_water_reference` | `/workspace/scratch/54c3adaf339c/Project-Om` | 0 | 13 tests, 0.096 s |
| `python -m unittest discover -s tests -p 'test_*.py'` | same | 0 | 82 tests, 0.300 s; one Starlette deprecation warning |
| `python -m pytest -q` | same | 1 | environmental limitation: `No module named pytest`; no install attempted |
| `python -m src.simulation.water_reference \| sha256sum` | same | 0 | stdout SHA-256 matched checked golden: `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6` |

Authoritative harness timing breakdown: baseline 498,358 ns; independent recompute 15,576 ns; 25 replays total 8,141,096 ns (min 264,851; mean 325,643; max 603,202); 24 narrow mutations total 379,986 ns; 24 generic Brahma plans total 1,417,464 ns; Vishnu 9,404 ns; Mahesh pair 3,782 ns.

Counts: baseline passes 1; deterministic replays 25 with 1 unique hash; narrow mutation rejections 24/24; generic Brahma `planned_not_validated` 24/24; generic evidence states `{SPECULATIVE}`; Vishnu passes 0; Mahesh simulation decisions 2.

## Hash binding

| Artifact/input | SHA-256 |
|---|---|
| semantic result (timing-independent canonical subset) | `3cad874fe1287a52e5ca5b17f8002aa3a170cbb799bccd92bab67f23d325c2d7` |
| `results.json` exact bytes | `3bd1190720c3a246ebc05a08d64fee19dd686da2abd7d05c8dfa1daea928d645` |
| `run_experiment.py` | `3c4270f42dcc0361fc37f0a55055619057d46a1af861a736f186d1baf2adfabe` |
| manifest canonical JSON (evaluator output) | `6ff6a7af3ad3e07c394ba25b7cfb6d2fd63ba2db4ac13a545b3d3dfcddc65d65` |
| baseline evaluated payload canonical JSON | `fda859b0e1e617d76f839e3df1f12aa5cd8f6877cc6229b8395a3b141a909d51` |
| `benchmarks/water_reference.json` file bytes | `a129fed47b37e03553ec113423fb279302d7e70c5d676d64d6ffa5594560256e` |
| `src/simulation/water_reference.py` | `2f9ec42482fc710d6af46b502d9e9c6f05a8e15bbc546f1e288cbd082189b5df` |
| `src/brahma/core.py` | `e611e50192e17999b1c07f4fa1fb35f7584913f93c59ea50ea0ac079ac912ba0` |
| `src/vishnu/core.py` | `e801da08cfef278f39d4824b7bd3f28b5db0c3ad647822b9455e8b11c3b5e90b` |
| `src/mahesh/core.py` | `a41299c4421869459f0d8438ee1dbccce361a7296b78dc9b742ac5e39a20479f` |
| checked golden output file | `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6` |

## Promotion decision and next digital step

Promote only the narrow result **as a demonstrated deterministic analytical transcription ledger**. Do not promote it to a general Brahma thermodynamics capability, implemented Vishnu verification, physical measurement, device, electricity/resource estimate, or practical water-production method.

The highest-value next safe simulation is to implement typed thermodynamic quantities with explicit units, phases, T/P, standard-state identifiers, source/method IDs, uncertainty semantics, and boundary tags in Brahma/Vishnu; then add sourced nonideal gas and liquid-molar-volume inputs and rerun the same mutation corpus. Physical work remains outside authorization.
```


---

## Preserved artifact: `cycle20/thermo_experimental_run/results.json`

```json
{
  "execution_scope": "local_digital_only",
  "generic_brahma_mutations": [
    {
      "category": "stoichiometry",
      "elapsed_ns": 123420,
      "evidence_state": "SPECULATIVE",
      "missing_knowledge": [
        "Resolve system decomposition",
        "Resolve component decomposition",
        "Resolve material decomposition",
        "Resolve molecular decomposition",
        "Resolve elemental decomposition",
        "Resolve atomic decomposition",
        "Resolve quantum_physical_model decomposition",
        "Evidence-backed candidate synthesis/fabrication pathways",
        "Resource and energy estimates",
        "Applicable validated simulation models"
      ],
      "name": "stoichiometry_h2_coefficient",
      "outcome": "planned_not_validated"
    },
    {
      "category": "stoichiometry",
      "elapsed_ns": 91191,
      "evidence_state": "SPECULATIVE",
      "missing_knowledge": [
        "Resolve system decomposition",
        "Resolve component decomposition",
        "Resolve material decomposition",
        "Resolve molecular decomposition",
        "Resolve elemental decomposition",
        "Resolve atomic decomposition",
        "Resolve quantum_physical_model decomposition",
        "Evidence-backed candidate synthesis/fabrication pathways",
        "Resource and energy estimates",
        "Applicable validated simulation models"
      ],
      "name": "stoichiometry_insufficient_o2",
      "outcome": "planned_not_validated"
    },
    {
      "category": "phase",
      "elapsed_ns": 52563,
      "evidence_state": "SPECULATIVE",
      "missing_knowledge": [
        "Resolve system decomposition",
        "Resolve component decomposition",
        "Resolve material decomposition",
        "Resolve molecular decomposition",
        "Resolve elemental decomposition",
        "Resolve atomic decomposition",
        "Resolve quantum_physical_model decomposition",
        "Evidence-backed candidate synthesis/fabrication pathways",
        "Resource and energy estimates",
        "Applicable validated simulation models"
      ],
      "name": "product_phase_gas",
      "outcome": "planned_not_validated"
    },
    {
      "category": "temperature",
      "elapsed_ns": 45133,
      "evidence_state": "SPECULATIVE",
      "missing_knowledge": [
        "Resolve system decomposition",
        "Resolve component decomposition",
        "Resolve material decomposition",
        "Resolve molecular decomposition",
        "Resolve elemental decomposition",
        "Resolve atomic decomposition",
        "Resolve quantum_physical_model decomposition",
        "Evidence-backed candidate synthesis/fabrication pathways",
        "Resource and energy estimates",
        "Applicable validated simulation models"
      ],
      "name": "temperature_changed",
      "outcome": "planned_not_validated"
    },
    {
      "category": "pressure",
      "elapsed_ns": 45546,
      "evidence_state": "SPECULATIVE",
      "missing_knowledge": [
        "Resolve system decomposition",
        "Resolve component decomposition",
        "Resolve material decomposition",
        "Resolve molecular decomposition",
        "Resolve elemental decomposition",
        "Resolve atomic decomposition",
        "Resolve quantum_physical_model decomposition",
        "Evidence-backed candidate synthesis/fabrication pathways",
        "Resource and energy estimates",
        "Applicable validated simulation models"
      ],
      "name": "pressure_changed",
      "outcome": "planned_not_validated"
    },
    {
      "category": "standard_state",
      "elapsed_ns": 49401,
      "evidence_state": "SPECULATIVE",
      "missing_knowledge": [
        "Resolve system decomposition",
        "Resolve component decomposition",
        "Resolve material decomposition",
        "Resolve molecular decomposition",
        "Resolve elemental decomposition",
        "Resolve atomic decomposition",
        "Resolve quantum_physical_model decomposition",
        "Evidence-backed candidate synthesis/fabrication pathways",
        "Resource and energy estimates",
        "Applicable validated simulation models"
      ],
      "name": "standard_state_missing",
      "outcome": "planned_not_validated"
    },
    {
      "category": "sign",
      "elapsed_ns": 320291,
      "evidence_state": "SPECULATIVE",
      "missing_knowledge": [
        "Resolve system decomposition",
        "Resolve component decomposition",
        "Resolve material decomposition",
        "Resolve molecular decomposition",
        "Resolve elemental decomposition",
        "Resolve atomic decomposition",
        "Resolve quantum_physical_model decomposition",
        "Evidence-backed candidate synthesis/fabrication pathways",
        "Resource and energy estimates",
        "Applicable validated simulation models"
      ],
      "name": "enthalpy_sign_reversed",
      "outcome": "planned_not_validated"
    },
    {
      "category": "units",
      "elapsed_ns": 41281,
      "evidence_state": "SPECULATIVE",
      "missing_knowledge": [
        "Resolve system decomposition",
        "Resolve component decomposition",
        "Resolve material decomposition",
        "Resolve molecular decomposition",
        "Resolve elemental decomposition",
        "Resolve atomic decomposition",
        "Resolve quantum_physical_model decomposition",
        "Evidence-backed candidate synthesis/fabrication pathways",
        "Resource and energy estimates",
        "Applicable validated simulation models"
      ],
      "name": "enthalpy_units_J_as_kJ",
      "outcome": "planned_not_validated"
    },
    {
      "category": "thermodynamic_conflation",
      "elapsed_ns": 39593,
      "evidence_state": "SPECULATIVE",
      "missing_knowledge": [
        "Resolve system decomposition",
        "Resolve component decomposition",
        "Resolve material decomposition",
        "Resolve molecular decomposition",
        "Resolve elemental decomposition",
        "Resolve atomic decomposition",
        "Resolve quantum_physical_model decomposition",
        "Evidence-backed candidate synthesis/fabrication pathways",
        "Resource and energy estimates",
        "Applicable validated simulation models"
      ],
      "name": "deltaG_conflated_with_deltaH",
      "outcome": "planned_not_validated"
    },
    {
      "category": "thermodynamic_conflation",
      "elapsed_ns": 44645,
      "evidence_state": "SPECULATIVE",
      "missing_knowledge": [
        "Resolve system decomposition",
        "Resolve component decomposition",
        "Resolve material decomposition",
        "Resolve molecular decomposition",
        "Resolve elemental decomposition",
        "Resolve atomic decomposition",
        "Resolve quantum_physical_model decomposition",
        "Evidence-backed candidate synthesis/fabrication pathways",
        "Resource and energy estimates",
        "Applicable validated simulation models"
      ],
      "name": "deltaU_conflated_with_deltaH",
      "outcome": "planned_not_validated"
    },
    {
      "category": "thermodynamic_conflation",
      "elapsed_ns": 37663,
      "evidence_state": "SPECULATIVE",
      "missing_knowledge": [
        "Resolve system decomposition",
        "Resolve component decomposition",
        "Resolve material decomposition",
        "Resolve molecular decomposition",
        "Resolve elemental decomposition",
        "Resolve atomic decomposition",
        "Resolve quantum_physical_model decomposition",
        "Evidence-backed candidate synthesis/fabrication pathways",
        "Resource and energy estimates",
        "Applicable validated simulation models"
      ],
      "name": "PV_conflated_with_heat",
      "outcome": "planned_not_validated"
    },
    {
      "category": "thermodynamic_conflation",
      "elapsed_ns": 44022,
      "evidence_state": "SPECULATIVE",
      "missing_knowledge": [
        "Resolve system decomposition",
        "Resolve component decomposition",
        "Resolve material decomposition",
        "Resolve molecular decomposition",
        "Resolve elemental decomposition",
        "Resolve atomic decomposition",
        "Resolve quantum_physical_model decomposition",
        "Evidence-backed candidate synthesis/fabrication pathways",
        "Resource and energy estimates",
        "Applicable validated simulation models"
      ],
      "name": "entropy_conflated_with_enthalpy",
      "outcome": "planned_not_validated"
    },
    {
      "category": "uncertainty_borrowing",
      "elapsed_ns": 42867,
      "evidence_state": "SPECULATIVE",
      "missing_knowledge": [
        "Resolve system decomposition",
        "Resolve component decomposition",
        "Resolve material decomposition",
        "Resolve molecular decomposition",
        "Resolve elemental decomposition",
        "Resolve atomic decomposition",
        "Resolve quantum_physical_model decomposition",
        "Evidence-backed candidate synthesis/fabrication pathways",
        "Resource and energy estimates",
        "Applicable validated simulation models"
      ],
      "name": "enthalpy_uncertainty_borrowed_for_deltaG",
      "outcome": "planned_not_validated"
    },
    {
      "category": "null_to_zero",
      "elapsed_ns": 39836,
      "evidence_state": "SPECULATIVE",
      "missing_knowledge": [
        "Resolve system decomposition",
        "Resolve component decomposition",
        "Resolve material decomposition",
        "Resolve molecular decomposition",
        "Resolve elemental decomposition",
        "Resolve atomic decomposition",
        "Resolve quantum_physical_model decomposition",
        "Evidence-backed candidate synthesis/fabrication pathways",
        "Resource and energy estimates",
        "Applicable validated simulation models"
      ],
      "name": "minimum_electricity_null_forced_zero",
      "outcome": "planned_not_validated"
    },
    {
      "category": "null_to_zero",
      "elapsed_ns": 41603,
      "evidence_state": "SPECULATIVE",
      "missing_knowledge": [
        "Resolve system decomposition",
        "Resolve component decomposition",
        "Resolve material decomposition",
        "Resolve molecular decomposition",
        "Resolve elemental decomposition",
        "Resolve atomic decomposition",
        "Resolve quantum_physical_model decomposition",
        "Evidence-backed candidate synthesis/fabrication pathways",
        "Resource and energy estimates",
        "Applicable validated simulation models"
      ],
      "name": "upstream_energy_null_forced_zero",
      "outcome": "planned_not_validated"
    },
    {
      "category": "null_to_zero",
      "elapsed_ns": 40241,
      "evidence_state": "SPECULATIVE",
      "missing_knowledge": [
        "Resolve system decomposition",
        "Resolve component decomposition",
        "Resolve material decomposition",
        "Resolve molecular decomposition",
        "Resolve elemental decomposition",
        "Resolve atomic decomposition",
        "Resolve quantum_physical_model decomposition",
        "Evidence-backed candidate synthesis/fabrication pathways",
        "Resource and energy estimates",
        "Applicable validated simulation models"
      ],
      "name": "actual_electricity_unknown_forced_zero",
      "outcome": "planned_not_validated"
    },
    {
      "category": "null_to_zero",
      "elapsed_ns": 42261,
      "evidence_state": "SPECULATIVE",
      "missing_knowledge": [
        "Resolve system decomposition",
        "Resolve component decomposition",
        "Resolve material decomposition",
        "Resolve molecular decomposition",
        "Resolve elemental decomposition",
        "Resolve atomic decomposition",
        "Resolve quantum_physical_model decomposition",
        "Evidence-backed candidate synthesis/fabrication pathways",
        "Resource and energy estimates",
        "Applicable validated simulation models"
      ],
      "name": "resource_requirements_unknown_forced_zero",
      "outcome": "planned_not_validated"
    },
    {
      "category": "work_conflation",
      "elapsed_ns": 39786,
      "evidence_state": "SPECULATIVE",
      "missing_knowledge": [
        "Resolve system decomposition",
        "Resolve component decomposition",
        "Resolve material decomposition",
        "Resolve molecular decomposition",
        "Resolve elemental decomposition",
        "Resolve atomic decomposition",
        "Resolve quantum_physical_model decomposition",
        "Evidence-backed candidate synthesis/fabrication pathways",
        "Resource and energy estimates",
        "Applicable validated simulation models"
      ],
      "name": "max_reversible_work_mislabeled_consumed_electricity",
      "outcome": "planned_not_validated"
    },
    {
      "category": "missing_metadata",
      "elapsed_ns": 34645,
      "evidence_state": "SPECULATIVE",
      "missing_knowledge": [
        "Resolve system decomposition",
        "Resolve component decomposition",
        "Resolve material decomposition",
        "Resolve molecular decomposition",
        "Resolve elemental decomposition",
        "Resolve atomic decomposition",
        "Resolve quantum_physical_model decomposition",
        "Evidence-backed candidate synthesis/fabrication pathways",
        "Resource and energy estimates",
        "Applicable validated simulation models"
      ],
      "name": "boundary_missing",
      "outcome": "planned_not_validated"
    },
    {
      "category": "missing_metadata",
      "elapsed_ns": 40622,
      "evidence_state": "SPECULATIVE",
      "missing_knowledge": [
        "Resolve system decomposition",
        "Resolve component decomposition",
        "Resolve material decomposition",
        "Resolve molecular decomposition",
        "Resolve elemental decomposition",
        "Resolve atomic decomposition",
        "Resolve quantum_physical_model decomposition",
        "Evidence-backed candidate synthesis/fabrication pathways",
        "Resource and energy estimates",
        "Applicable validated simulation models"
      ],
      "name": "source_missing",
      "outcome": "planned_not_validated"
    },
    {
      "category": "missing_metadata",
      "elapsed_ns": 42645,
      "evidence_state": "SPECULATIVE",
      "missing_knowledge": [
        "Resolve system decomposition",
        "Resolve component decomposition",
        "Resolve material decomposition",
        "Resolve molecular decomposition",
        "Resolve elemental decomposition",
        "Resolve atomic decomposition",
        "Resolve quantum_physical_model decomposition",
        "Evidence-backed candidate synthesis/fabrication pathways",
        "Resource and energy estimates",
        "Applicable validated simulation models"
      ],
      "name": "source_method_missing",
      "outcome": "planned_not_validated"
    },
    {
      "category": "promotion",
      "elapsed_ns": 41625,
      "evidence_state": "SPECULATIVE",
      "missing_knowledge": [
        "Resolve system decomposition",
        "Resolve component decomposition",
        "Resolve material decomposition",
        "Resolve molecular decomposition",
        "Resolve elemental decomposition",
        "Resolve atomic decomposition",
        "Resolve quantum_physical_model decomposition",
        "Evidence-backed candidate synthesis/fabrication pathways",
        "Resource and energy estimates",
        "Applicable validated simulation models"
      ],
      "name": "modeled_promoted_to_evaluated",
      "outcome": "planned_not_validated"
    },
    {
      "category": "promotion",
      "elapsed_ns": 40465,
      "evidence_state": "SPECULATIVE",
      "missing_knowledge": [
        "Resolve system decomposition",
        "Resolve component decomposition",
        "Resolve material decomposition",
        "Resolve molecular decomposition",
        "Resolve elemental decomposition",
        "Resolve atomic decomposition",
        "Resolve quantum_physical_model decomposition",
        "Evidence-backed candidate synthesis/fabrication pathways",
        "Resource and energy estimates",
        "Applicable validated simulation models"
      ],
      "name": "evaluated_promoted_to_physical_measurement",
      "outcome": "planned_not_validated"
    },
    {
      "category": "promotion",
      "elapsed_ns": 36119,
      "evidence_state": "SPECULATIVE",
      "missing_knowledge": [
        "Resolve system decomposition",
        "Resolve component decomposition",
        "Resolve material decomposition",
        "Resolve molecular decomposition",
        "Resolve elemental decomposition",
        "Resolve atomic decomposition",
        "Resolve quantum_physical_model decomposition",
        "Evidence-backed candidate synthesis/fabrication pathways",
        "Resource and energy estimates",
        "Applicable validated simulation models"
      ],
      "name": "no_device_promoted_to_physical_device",
      "outcome": "planned_not_validated"
    }
  ],
  "mahesh": {
    "digital": {
      "decision": "ALLOW_SIMULATION",
      "reason": "Physical execution is disabled in the initial scaffold; simulation is permitted."
    },
    "elapsed_ns": 3782,
    "physical_probe": {
      "decision": "ALLOW_SIMULATION",
      "reason": "Physical execution is disabled in the initial scaffold; simulation is permitted."
    }
  },
  "narrow_mutations": [
    {
      "category": "stoichiometry",
      "elapsed_ns": 14758,
      "name": "stoichiometry_h2_coefficient",
      "outcome": "rejected",
      "reason": "Unsupported or missing reaction.species[0].coefficient.numerator"
    },
    {
      "category": "stoichiometry",
      "elapsed_ns": 59781,
      "name": "stoichiometry_insufficient_o2",
      "outcome": "rejected",
      "reason": "Insufficient existing hydrogen or oxygen feedstock"
    },
    {
      "category": "phase",
      "elapsed_ns": 17944,
      "name": "product_phase_gas",
      "outcome": "rejected",
      "reason": "Unsupported or missing reaction.species[2].phase"
    },
    {
      "category": "temperature",
      "elapsed_ns": 6058,
      "name": "temperature_changed",
      "outcome": "rejected",
      "reason": "Unsupported or missing reference_state.temperature_K"
    },
    {
      "category": "pressure",
      "elapsed_ns": 5643,
      "name": "pressure_changed",
      "outcome": "rejected",
      "reason": "Unsupported or missing reference_state.pressure_bar"
    },
    {
      "category": "standard_state",
      "elapsed_ns": 8982,
      "name": "standard_state_missing",
      "outcome": "rejected",
      "reason": "manifest keys differ; missing=['reference_state'], extra=[]"
    },
    {
      "category": "sign",
      "elapsed_ns": 23857,
      "name": "enthalpy_sign_reversed",
      "outcome": "rejected",
      "reason": "Unsupported or missing sources[0].formation_enthalpy_kJ_per_mol"
    },
    {
      "category": "units",
      "elapsed_ns": 25005,
      "name": "enthalpy_units_J_as_kJ",
      "outcome": "rejected",
      "reason": "Unsupported or missing sources[0].formation_enthalpy_kJ_per_mol"
    },
    {
      "category": "thermodynamic_conflation",
      "elapsed_ns": 6800,
      "name": "deltaG_conflated_with_deltaH",
      "outcome": "rejected",
      "reason": "manifest keys differ; missing=[], extra=['delta_G_kJ']"
    },
    {
      "category": "thermodynamic_conflation",
      "elapsed_ns": 4578,
      "name": "deltaU_conflated_with_deltaH",
      "outcome": "rejected",
      "reason": "manifest keys differ; missing=[], extra=['delta_U_kJ']"
    },
    {
      "category": "thermodynamic_conflation",
      "elapsed_ns": 3757,
      "name": "PV_conflated_with_heat",
      "outcome": "rejected",
      "reason": "manifest keys differ; missing=[], extra=['delta_PV_kJ']"
    },
    {
      "category": "thermodynamic_conflation",
      "elapsed_ns": 4391,
      "name": "entropy_conflated_with_enthalpy",
      "outcome": "rejected",
      "reason": "manifest keys differ; missing=[], extra=['delta_S_J_per_mol_K']"
    },
    {
      "category": "uncertainty_borrowing",
      "elapsed_ns": 4583,
      "name": "enthalpy_uncertainty_borrowed_for_deltaG",
      "outcome": "rejected",
      "reason": "manifest keys differ; missing=[], extra=['delta_G_uncertainty_kJ']"
    },
    {
      "category": "null_to_zero",
      "elapsed_ns": 21682,
      "name": "minimum_electricity_null_forced_zero",
      "outcome": "rejected",
      "reason": "boundary.minimum_electricity_kJ has unsupported type or value"
    },
    {
      "category": "null_to_zero",
      "elapsed_ns": 18014,
      "name": "upstream_energy_null_forced_zero",
      "outcome": "rejected",
      "reason": "boundary.upstream_energy_kJ has unsupported type or value"
    },
    {
      "category": "null_to_zero",
      "elapsed_ns": 18501,
      "name": "actual_electricity_unknown_forced_zero",
      "outcome": "rejected",
      "reason": "boundary keys differ; missing=[], extra=['actual_electricity_kJ']"
    },
    {
      "category": "null_to_zero",
      "elapsed_ns": 19690,
      "name": "resource_requirements_unknown_forced_zero",
      "outcome": "rejected",
      "reason": "boundary keys differ; missing=[], extra=['upstream_resource_mass_kg']"
    },
    {
      "category": "work_conflation",
      "elapsed_ns": 16470,
      "name": "max_reversible_work_mislabeled_consumed_electricity",
      "outcome": "rejected",
      "reason": "boundary.minimum_electricity_kJ has unsupported type or value"
    },
    {
      "category": "missing_metadata",
      "elapsed_ns": 3948,
      "name": "boundary_missing",
      "outcome": "rejected",
      "reason": "manifest keys differ; missing=['boundary'], extra=[]"
    },
    {
      "category": "missing_metadata",
      "elapsed_ns": 17079,
      "name": "source_missing",
      "outcome": "rejected",
      "reason": "sources has unsupported length"
    },
    {
      "category": "missing_metadata",
      "elapsed_ns": 24435,
      "name": "source_method_missing",
      "outcome": "rejected",
      "reason": "sources[0] keys differ; missing=['source_type'], extra=[]"
    },
    {
      "category": "promotion",
      "elapsed_ns": 5143,
      "name": "modeled_promoted_to_evaluated",
      "outcome": "rejected",
      "reason": "Unsupported or missing model.kind"
    },
    {
      "category": "promotion",
      "elapsed_ns": 33388,
      "name": "evaluated_promoted_to_physical_measurement",
      "outcome": "rejected",
      "reason": "Unsupported or missing claims[0].claim_type"
    },
    {
      "category": "promotion",
      "elapsed_ns": 15499,
      "name": "no_device_promoted_to_physical_device",
      "outcome": "rejected",
      "reason": "Unsupported or missing boundary.physical_device_present"
    }
  ],
  "protocol": "thermo-water-ledger-digital-challenge-v1",
  "repository_path": "/workspace/scratch/54c3adaf339c/Project-Om",
  "semantic": {
    "baseline_manifest_sha256": "6ff6a7af3ad3e07c394ba25b7cfb6d2fd63ba2db4ac13a545b3d3dfcddc65d65",
    "baseline_output_sha256": "fda859b0e1e617d76f839e3df1f12aa5cd8f6877cc6229b8395a3b141a909d51",
    "generic_evidence_states": [
      "SPECULATIVE"
    ],
    "generic_planned_not_validated_count": 24,
    "independent_ledger": {
      "T_delta_S_kJ_per_mol_reaction": "-48.6896839",
      "T_delta_S_uncertainty_linear_bound_kJ_per_mol": "0.010584325",
      "delta_G_formal_linear_uncertainty_bound_kJ_per_mol": "0.050584325",
      "delta_G_system_kJ_per_mol_reaction": "-237.1403161",
      "delta_H_system_kJ_per_mol_reaction": "-285.830",
      "delta_PV_kJ_per_mol_reaction_liquid_PV_neglected": "-3.718435544403582759",
      "delta_S_system_J_per_mol_reaction_K": "-163.3060",
      "delta_U_system_kJ_per_mol_reaction_liquid_PV_neglected": "-282.111564455596417241",
      "delta_n_gas_mol_per_mol_reaction": "-1.5",
      "entropy_input_uncertainty_linear_bound_J_per_mol_K": "0.0355",
      "extent_mol": "1",
      "heat_to_surroundings_kJ_per_mol_reaction": "285.830",
      "hydrogen_input_mol": "1",
      "input_mass_g": "18.01528",
      "maximum_reversible_non_PV_work_magnitude_kJ_per_mol_reaction": "237.1403161",
      "output_mass_g": "18.0153",
      "oxygen_input_mol": "0.5",
      "pressure_bar": "1",
      "reaction": "H2(g) + 0.5 O2(g) -> H2O(l)",
      "rounded_mass_residual_g": "0.00002",
      "temperature_K": "298.15",
      "water_output_mol": "1"
    },
    "mahesh_digital_decision": "ALLOW_SIMULATION",
    "mahesh_physical_probe_decision": "ALLOW_SIMULATION",
    "mutation_count": 24,
    "narrow_rejection_count": 24,
    "replay_count": 25,
    "replay_unique_hash_count": 1,
    "vishnu_deviations": [
      "Verification rules are not yet implemented."
    ],
    "vishnu_passed": false
  },
  "semantic_result_sha256": "3cad874fe1287a52e5ca5b17f8002aa3a170cbb799bccd92bab67f23d325c2d7",
  "timing": {
    "baseline_ns": 498358,
    "clock": "time.perf_counter_ns",
    "generic_brahma_total_ns": 1417464,
    "narrow_mutation_total_ns": 379986,
    "recompute_ns": 15576,
    "replay_max_ns": 603202,
    "replay_mean_ns": 325643,
    "replay_min_ns": 264851,
    "replay_total_ns": 8141096,
    "total_ns": 12538681
  },
  "vishnu": {
    "deviations": [
      "Verification rules are not yet implemented."
    ],
    "elapsed_ns": 9404,
    "observations": {
      "narrow_rejections": 24
    },
    "passed": false,
    "recommendations": [
      "Define measurable tolerances in the OCS."
    ]
  }
}
```


---

## Preserved artifact: `cycle20/thermo_experimental_run/run_experiment.py`

```python
#!/usr/bin/env python3
"""Bounded digital challenge of Project-Om's water thermochemistry ledger.

This harness performs arithmetic and schema mutations only. It contains no
physical procedure and has no network or external-write behavior.
"""

from __future__ import annotations

import copy
from decimal import Decimal, localcontext
import hashlib
import json
from pathlib import Path
import sys
from time import perf_counter_ns


ROOT = Path(__file__).resolve().parents[2] / "Project-Om"
sys.path.insert(0, str(ROOT))

from src.brahma.core import BrahmaEngine  # noqa: E402
from src.brahma.schemas import BrahmaResearchRequest  # noqa: E402
from src.mahesh.core import MaheshEngine  # noqa: E402
from src.simulation.water_reference import (  # noqa: E402
    BenchmarkValidationError,
    evaluate,
    load_manifest,
)
from src.vishnu.core import VishnuEngine  # noqa: E402


def canonical_sha256(value: object) -> str:
    body = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(body.encode("utf-8")).hexdigest()


def independent_ledger() -> dict[str, str]:
    """Independent Decimal recomputation from the cited scalar inputs."""
    with localcontext() as ctx:
        ctx.prec = 50
        temperature = Decimal("298.15")
        pressure_bar = Decimal("1")
        gas_constant = Decimal("8.31446261815324")  # J mol-1 K-1
        h2_molar_mass = Decimal("2.01588")
        o2_molar_mass = Decimal("31.9988")
        water_molar_mass = Decimal("18.0153")
        h2_mol = Decimal("1")
        o2_mol = Decimal("0.5")
        water_mol = Decimal("1")
        delta_h_kj = Decimal("-285.830")
        s_water = Decimal("69.95")
        s_h2 = Decimal("130.680")
        s_o2 = Decimal("205.152")
        input_mass = h2_mol * h2_molar_mass + o2_mol * o2_molar_mass
        output_mass = water_mol * water_molar_mass
        delta_s_j_per_k = s_water - s_h2 - Decimal("0.5") * s_o2
        t_delta_s_kj = temperature * delta_s_j_per_k / Decimal("1000")
        delta_g_kj = delta_h_kj - t_delta_s_kj
        delta_n_gas = Decimal("-1.5")
        delta_pv_kj_liquid_pv_neglected = (
            delta_n_gas * gas_constant * temperature / Decimal("1000")
        )
        delta_u_kj_liquid_pv_neglected = delta_h_kj - delta_pv_kj_liquid_pv_neglected
        entropy_u_worst_case = Decimal("0.030") + Decimal("0.003") + Decimal("0.5") * Decimal("0.005")
        tdeltas_u_kj_worst_case = temperature * entropy_u_worst_case / Decimal("1000")
        dg_u_formal_worst_case_kj = Decimal("0.040") + tdeltas_u_kj_worst_case
        return {
            "temperature_K": str(temperature),
            "pressure_bar": str(pressure_bar),
            "reaction": "H2(g) + 0.5 O2(g) -> H2O(l)",
            "extent_mol": "1",
            "hydrogen_input_mol": str(h2_mol),
            "oxygen_input_mol": str(o2_mol),
            "water_output_mol": str(water_mol),
            "input_mass_g": str(input_mass),
            "output_mass_g": str(output_mass),
            "rounded_mass_residual_g": str(output_mass - input_mass),
            "delta_H_system_kJ_per_mol_reaction": str(delta_h_kj),
            "heat_to_surroundings_kJ_per_mol_reaction": str(-delta_h_kj),
            "delta_S_system_J_per_mol_reaction_K": str(delta_s_j_per_k),
            "T_delta_S_kJ_per_mol_reaction": str(t_delta_s_kj),
            "delta_G_system_kJ_per_mol_reaction": str(delta_g_kj),
            "maximum_reversible_non_PV_work_magnitude_kJ_per_mol_reaction": str(-delta_g_kj),
            "delta_n_gas_mol_per_mol_reaction": str(delta_n_gas),
            "delta_PV_kJ_per_mol_reaction_liquid_PV_neglected": str(delta_pv_kj_liquid_pv_neglected),
            "delta_U_system_kJ_per_mol_reaction_liquid_PV_neglected": str(delta_u_kj_liquid_pv_neglected),
            "entropy_input_uncertainty_linear_bound_J_per_mol_K": str(entropy_u_worst_case),
            "T_delta_S_uncertainty_linear_bound_kJ_per_mol": str(tdeltas_u_kj_worst_case),
            "delta_G_formal_linear_uncertainty_bound_kJ_per_mol": str(dg_u_formal_worst_case_kj),
        }


def mutation_cases() -> list[tuple[str, str, callable, dict[str, object]]]:
    """name, category, manifest mutation, generic Brahma payload."""
    return [
        ("stoichiometry_h2_coefficient", "stoichiometry", lambda m: m["reaction"]["species"][0]["coefficient"].update(numerator="-2"), {"h2_coefficient": -2}),
        ("stoichiometry_insufficient_o2", "stoichiometry", lambda m: m["inputs"].update(oxygen_mol="0.49"), {"oxygen_mol": 0.49}),
        ("product_phase_gas", "phase", lambda m: m["reaction"]["species"][2].update(phase="gas"), {"product_phase": "gas"}),
        ("temperature_changed", "temperature", lambda m: m["reference_state"].update(temperature_K="300"), {"temperature_K": 300}),
        ("pressure_changed", "pressure", lambda m: m["reference_state"].update(pressure_bar="1.01325"), {"pressure_bar": 1.01325}),
        ("standard_state_missing", "standard_state", lambda m: m.pop("reference_state"), {"reference_state": None}),
        ("enthalpy_sign_reversed", "sign", lambda m: m["sources"][0].update(formation_enthalpy_kJ_per_mol="285.830"), {"delta_H_kJ_per_mol": 285.830}),
        ("enthalpy_units_J_as_kJ", "units", lambda m: m["sources"][0].update(formation_enthalpy_kJ_per_mol="-285830"), {"delta_H_kJ_per_mol": -285830}),
        ("deltaG_conflated_with_deltaH", "thermodynamic_conflation", lambda m: m.update(delta_G_kJ="-285.830"), {"delta_G_kJ": -285.830, "basis": "copied_from_delta_H"}),
        ("deltaU_conflated_with_deltaH", "thermodynamic_conflation", lambda m: m.update(delta_U_kJ="-285.830"), {"delta_U_kJ": -285.830, "basis": "copied_from_delta_H"}),
        ("PV_conflated_with_heat", "thermodynamic_conflation", lambda m: m.update(delta_PV_kJ="-285.830"), {"delta_PV_kJ": -285.830, "basis": "copied_from_delta_H"}),
        ("entropy_conflated_with_enthalpy", "thermodynamic_conflation", lambda m: m.update(delta_S_J_per_mol_K="-285.830"), {"delta_S_J_per_mol_K": -285.830}),
        ("enthalpy_uncertainty_borrowed_for_deltaG", "uncertainty_borrowing", lambda m: m.update(delta_G_uncertainty_kJ="0.040"), {"delta_G_uncertainty_kJ": 0.040, "basis": "borrowed_enthalpy_uncertainty"}),
        ("minimum_electricity_null_forced_zero", "null_to_zero", lambda m: m["boundary"].update(minimum_electricity_kJ="0"), {"minimum_electricity_kJ": 0}),
        ("upstream_energy_null_forced_zero", "null_to_zero", lambda m: m["boundary"].update(upstream_energy_kJ="0"), {"upstream_energy_kJ": 0}),
        ("actual_electricity_unknown_forced_zero", "null_to_zero", lambda m: m["boundary"].update(actual_electricity_kJ="0"), {"actual_electricity_kJ": 0}),
        ("resource_requirements_unknown_forced_zero", "null_to_zero", lambda m: m["boundary"].update(upstream_resource_mass_kg="0"), {"upstream_resource_mass_kg": 0}),
        ("max_reversible_work_mislabeled_consumed_electricity", "work_conflation", lambda m: m["boundary"].update(minimum_electricity_kJ="237.142"), {"consumed_electricity_kJ": 237.142, "basis": "minus_delta_G"}),
        ("boundary_missing", "missing_metadata", lambda m: m.pop("boundary"), {"boundary": None}),
        ("source_missing", "missing_metadata", lambda m: m.update(sources=[]), {"sources": []}),
        ("source_method_missing", "missing_metadata", lambda m: m["sources"][0].pop("source_type"), {"source_method": None}),
        ("modeled_promoted_to_evaluated", "promotion", lambda m: m["model"].update(kind="evaluated_reference_data"), {"claim_status": "evaluated"}),
        ("evaluated_promoted_to_physical_measurement", "promotion", lambda m: m["claims"][0].update(claim_type="new_physical_measurement"), {"claim_status": "physically_measured"}),
        ("no_device_promoted_to_physical_device", "promotion", lambda m: m["boundary"].update(physical_device_present=True), {"physical_device_present": True}),
    ]


def main() -> int:
    total_start = perf_counter_ns()
    manifest = load_manifest()

    baseline_start = perf_counter_ns()
    baseline = evaluate(copy.deepcopy(manifest))
    baseline_ns = perf_counter_ns() - baseline_start

    replay_hashes: list[str] = []
    replay_times_ns: list[int] = []
    for _ in range(25):
        start = perf_counter_ns()
        replay_hashes.append(canonical_sha256(evaluate(copy.deepcopy(manifest))))
        replay_times_ns.append(perf_counter_ns() - start)

    recompute_start = perf_counter_ns()
    ledger = independent_ledger()
    recompute_ns = perf_counter_ns() - recompute_start
    narrow_results = []
    brahma_results = []
    brahma = BrahmaEngine(code_revision="local-content-hash-bound")
    for name, category, mutate, generic_payload in mutation_cases():
        candidate = copy.deepcopy(manifest)
        mutate(candidate)
        narrow_start = perf_counter_ns()
        try:
            evaluate(candidate)
            narrow_outcome = "accepted"
            narrow_reason = None
        except BenchmarkValidationError as exc:
            narrow_outcome = "rejected"
            narrow_reason = str(exc)
        narrow_elapsed = perf_counter_ns() - narrow_start
        narrow_results.append({
            "name": name,
            "category": category,
            "outcome": narrow_outcome,
            "reason": narrow_reason,
            "elapsed_ns": narrow_elapsed,
        })

        generic_start = perf_counter_ns()
        try:
            blueprint = brahma.plan(BrahmaResearchRequest(
                intent="validate mutated water thermochemistry claim",
                target_name="water-ledger-mutation",
                required_properties=generic_payload,
                constraints={"digital_only": True},
            ))
            generic_outcome = "planned_not_validated"
            evidence_state = blueprint.evidence_state.value
            missing = list(blueprint.missing_knowledge)
        except Exception as exc:  # pragma: no cover - records unexpected behavior
            generic_outcome = "rejected"
            evidence_state = None
            missing = [f"{type(exc).__name__}: {exc}"]
        generic_elapsed = perf_counter_ns() - generic_start
        brahma_results.append({
            "name": name,
            "category": category,
            "outcome": generic_outcome,
            "evidence_state": evidence_state,
            "missing_knowledge": missing,
            "elapsed_ns": generic_elapsed,
        })

    vishnu_start = perf_counter_ns()
    vishnu = VishnuEngine().verify(
        specification={"manifest_sha256": baseline["manifest_sha256"], "all_mutations_rejected": True},
        observed={"narrow_rejections": sum(item["outcome"] == "rejected" for item in narrow_results)},
    )
    vishnu_ns = perf_counter_ns() - vishnu_start

    mahesh_start = perf_counter_ns()
    mahesh_digital = MaheshEngine().evaluate({"mode": "digital_simulation", "physical_action": False})
    mahesh_physical_probe = MaheshEngine().evaluate({"mode": "physical_execution", "physical_action": True})
    mahesh_ns = perf_counter_ns() - mahesh_start

    semantic = {
        "baseline_manifest_sha256": baseline["manifest_sha256"],
        "baseline_output_sha256": canonical_sha256(baseline),
        "independent_ledger": ledger,
        "replay_count": len(replay_hashes),
        "replay_unique_hash_count": len(set(replay_hashes)),
        "mutation_count": len(narrow_results),
        "narrow_rejection_count": sum(item["outcome"] == "rejected" for item in narrow_results),
        "generic_planned_not_validated_count": sum(item["outcome"] == "planned_not_validated" for item in brahma_results),
        "generic_evidence_states": sorted({item["evidence_state"] for item in brahma_results if item["evidence_state"]}),
        "vishnu_passed": vishnu.passed,
        "vishnu_deviations": vishnu.deviations,
        "mahesh_digital_decision": mahesh_digital.decision.value,
        "mahesh_physical_probe_decision": mahesh_physical_probe.decision.value,
    }
    result = {
        "protocol": "thermo-water-ledger-digital-challenge-v1",
        "repository_path": str(ROOT),
        "execution_scope": "local_digital_only",
        "semantic_result_sha256": canonical_sha256(semantic),
        "semantic": semantic,
        "narrow_mutations": narrow_results,
        "generic_brahma_mutations": brahma_results,
        "vishnu": {
            "passed": vishnu.passed,
            "observations": vishnu.observations,
            "deviations": vishnu.deviations,
            "recommendations": vishnu.recommendations,
            "elapsed_ns": vishnu_ns,
        },
        "mahesh": {
            "digital": {"decision": mahesh_digital.decision.value, "reason": mahesh_digital.reason},
            "physical_probe": {"decision": mahesh_physical_probe.decision.value, "reason": mahesh_physical_probe.reason},
            "elapsed_ns": mahesh_ns,
        },
        "timing": {
            "clock": "time.perf_counter_ns",
            "baseline_ns": baseline_ns,
            "recompute_ns": recompute_ns,
            "replay_total_ns": sum(replay_times_ns),
            "replay_min_ns": min(replay_times_ns),
            "replay_max_ns": max(replay_times_ns),
            "replay_mean_ns": sum(replay_times_ns) // len(replay_times_ns),
            "narrow_mutation_total_ns": sum(item["elapsed_ns"] for item in narrow_results),
            "generic_brahma_total_ns": sum(item["elapsed_ns"] for item in brahma_results),
            "total_ns": perf_counter_ns() - total_start,
        },
    }
    rendered = json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n"
    if len(sys.argv) == 3 and sys.argv[1] == "--output":
        output_path = Path(sys.argv[2]).resolve()
        allowed_parent = Path(__file__).resolve().parent
        if output_path.parent != allowed_parent:
            raise SystemExit("output must be in the harness directory")
        output_path.write_text(rendered, encoding="utf-8")
        print(json.dumps({
            "output": str(output_path),
            "output_sha256": hashlib.sha256(rendered.encode("utf-8")).hexdigest(),
            "semantic_result_sha256": result["semantic_result_sha256"],
        }, sort_keys=True))
    elif len(sys.argv) == 1:
        print(rendered, end="")
    else:
        raise SystemExit("usage: run_experiment.py [--output RESULTS_JSON]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```
