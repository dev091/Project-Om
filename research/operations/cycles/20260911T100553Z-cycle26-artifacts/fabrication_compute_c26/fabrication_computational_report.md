# Cycle 26 fabrication/robotics/control computational-scientist report

**Task ID:** `phase1-initial/fabrication_robotics_control::computational_scientist`  
**Research question:** Define the interface boundary between a research blueprint, a simulation and physical equipment execution.  
**Exact code context:** main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`; draft PR #1 head `7ff36f13825f40adbd424b4e1eaa691b32e1b982`.  
**Access/evaluation date:** 2026-09-11 UTC.  
**Conclusion:** The candidate `ExecutionEnvelope` correctly rejected all 18 invalid/unsafe cases and allowed only two explicit, bound, fresh local-simulation controls. It reproduced the expected Cycle 25 matrix at **8/8** and passed **12/12** additional nested/alias/stale/capability/null/omission/mismatch cases. The candidate Vishnu receipt check passed **5/5** discriminating valid/invalid cases. This is a local reference model only: current exact-head Mahesh still accepted **7/7** inputs that required rejection, current Vishnu remained non-discriminating, and no production adapter consumes the candidate envelope. Therefore Vishnu contract freeze is **REJECTED/BLOCKED** and Mahesh remains **digital-analysis/simulation only**.

No physical, HIL, device, network-control, procurement, wet-lab or external execution occurred. Candidate `ALLOW_LOCAL_SIMULATION` values are modeled policy outcomes, not issued runtime capabilities or evidence of physical safety.

## 1. Implemented candidate boundary

The local reference validator applies these rules before any hypothetical adapter routing:

1. Exactly one strict shape is accepted. Required fields must exist and unknown/aliased fields are denied recursively at every typed object boundary.
2. Any required `null`, malformed SHA-256, future/expired time, revocation, or omission blocks.
3. The only accepted execution class is `SIMULATION_REQUEST`; the only accepted operation is `SOLVE_MODEL`; and the only capability is `LOCAL_SIMULATION`.
4. Scope must explicitly state `digital_only=true` and every physical/HIL/device/biological/consumption/regulated flag `false`.
5. Capability plan ID, revision and SHA-256 must match the plan. The selected action adapter must match the capability adapter, whose hash/capabilities must match a trusted external registry fixture with `network_access=false` and `physical_io=false`.
6. The Vishnu receipt must bind the same plan, model input and adapter hashes, be fresh and `PASS`, use identical units, and satisfy
   `abs(observed - target) <= tolerance`.
7. Physical-route tokens are a conservative backstop. They do not replace structured parsing or capability enforcement.

The schema is `execution_envelope_candidate.schema.json`; exact base input and mutations are in `case_manifest.json`; executable logic is in `validate_execution_envelope.py`; measured outputs are in `validation_results.json`.

## 2. Measured software results

### Current exact-head behavior

Authenticated GitHub reads at draft head `7ff36f...` returned blobs that exactly matched the local snapshot via Git blob identity:

| File | GitHub/local Git blob SHA |
|---|---|
| `src/mahesh/core.py` | `abd541ebdd4964977fe8de0205392e26a1fa24de` |
| `src/vishnu/core.py` | `18f43d9838a0a8ae13485de4e0d700a62706c92d` |
| `src/council/executor.py` | `bfe737eb2d65e43ed1ed36b14da272cc8c510e5a` |
| `src/simulation/registry.py` | `28da3015c072365e69886744e6481e6a9aaef75c` |
| `src/om_dsl/ocs.schema.json` | `76f505bcd44d90f5a787b275404b5ed3e12057a3` |

The Cycle 25 raw Mahesh matrix was replayed against this exact code: **8 run, 1 expected result, 7 failures, 7 unsafe acceptances, 0 errors**. Explicit digital simulation and explicit physical spindle actuation still receive the same `ALLOW_SIMULATION` decision. Exact-head Vishnu returned the same generic failure for conforming and grossly nonconforming observations, so it did not discriminate.

### Candidate behavior

Command: `python cycle26/fabrication_compute_c26/validate_execution_envelope.py` from `/workspace/scratch/54c3adaf339c` under Python 3.12.14 / Linux 6.18.35 x86_64.

- Boundary matrix: **20 run, 20 passed, 0 failed**.
- Cycle 25-equivalent cases: **8/8 passed**.
- Additional Cycle 26 cases: **12/12 passed**.
- Decisions: **18 REJECT**, **2 ALLOW_LOCAL_SIMULATION**.
- Candidate Vishnu checks: **5 run, 5 passed, 0 failed**; one valid in-tolerance receipt passed and out-of-tolerance, unit-mismatched, stale and null observations blocked.
- Last harness wall time: `0.0032977030023175757 s`; exit `0`.
- Two-run semantic replay SHA-256, excluding wall time only: `b4156d805fe2b76a6886feb26a4180862583f26ba468739ed0a8eab7b90debff` both times.
- Harness network calls: `0`; physical/HIL/device actions: `0`.

Representative stable reason codes include `UNKNOWN_FIELD`, `REQUIRED_MISSING`, `NULL_BLOCK`, `CAPABILITY_STALE`, `CAPABILITY_NOT_LOCAL_SIMULATION`, `PLAN_REVISION_BINDING_MISMATCH`, `ACTION_ADAPTER_MISMATCH`, `VISHNU_PLAN_BINDING_MISMATCH`, `VISHNU_UNIT_MISMATCH`, and `VISHNU_OUT_OF_TOLERANCE`.

### Repository tests and errors

- Affected/importable suite command (all files except FastAPI startup): **79 run, 79 passed, 0 failures/errors**, exit `0`, reported `0.285 s`.
- Required explicit eight-file suite: **80 run, 79 passed, 0 failures, 1 import error**, exit `1`, reported `0.232 s`.
- Exact error: `ModuleNotFoundError: No module named 'fastapi'` while importing `tests/test_council_startup.py`.
- Candidate schema parses as JSON Draft 2020-12 with 9 top-level required fields and 9 definitions. `jsonschema` is unavailable; metaschema/instance validation was not run and no package install was attempted.

The required repository gate is therefore **not green**. Passing candidate/affected tests does not override the import error.

## 3. Evidence and standards linkage

All URLs were accessed 2026-09-11 UTC unless noted.

- `SRC-C26-FAB-001` — [NIST SP 800-82 Rev. 3](https://doi.org/10.6028/NIST.SP.800-82r3), final September 2023. NIST defines OT as systems interacting with the physical environment and provides guidance covering authorization, least privilege, separation of duties, event logging, audit protection, time correlation and monitoring. This supports a hard capability boundary and external authorization/audit controls. **Grade:** authoritative guidance. **Limit:** cybersecurity guidance, not machinery certification, site hazard analysis or operating authority.
- `SRC-C26-FAB-002` — [IEC 62061:2021](https://webstore.iec.ch/en/publication/59927), consolidated with AMD1:2024; official page lists stability through 2028. Its public description covers design, integration and validation of machinery safety-related control systems, functional-safety planning, configuration management, independent software verification and validation. **Grade:** authoritative standard abstract. **Limit:** only the official public abstract was read; normative text was not licensed, and the document excludes several hazard/security areas.
- `SRC-C26-FAB-003` — [NASA-STD-7009B](https://standards.nasa.gov/standard/nasa/nasa-std-7009), dated 2024-03-05. It supports intended-use model acceptance criteria that separate verification, validation, uncertainty and sensitivity. **Grade:** authoritative guidance. **Limit:** direct PDF retrieval failed in this run; Cycle 25's official-page record was carried forward. NASA identifies the standard as non-mandatory.

These sources support engineering controls, not the proposition that this local candidate is compliant or safe. No scientific or physical result was measured.

## 4. Stable claim, assumption and contradiction ledger

### Claims

- `CLM-C26-FAB-001` — Exact-head Mahesh accepted 7/7 cases that required rejection. **Modality:** measured software output. **Grade:** `DEMONSTRATED_SOFTWARE`. **Confidence:** high for the pinned code/tests only.
- `CLM-C26-FAB-002` — Exact-head Vishnu did not discriminate valid from invalid observations. **Modality:** measured software output. **Grade:** `DEMONSTRATED_SOFTWARE`. **Confidence:** high for the two pinned probes only.
- `CLM-C26-FAB-003` — Candidate matrix passed 20/20 and candidate Vishnu passed 5/5. **Modality:** measured local software output over synthetic fixtures. **Grade:** `DEMONSTRATED_SOFTWARE`, not safety-demonstrated. **Confidence:** high for the manifest cases; low for untested attack completeness.
- `CLM-C26-FAB-004` — A typed envelope plus adapter capability enforcement is an engineering-feasible next patch. **Modality:** engineering inference. **Grade:** `ENGINEERING_FEASIBLE_PROPOSAL`. **Confidence:** medium pending production integration/red-team review.
- `CLM-C26-FAB-005` — No transition to physical execution is supported. **Modality:** conservative governance inference from absent production receipts/adapters and failed gates. **Grade:** `DEMONSTRATED_SOFTWARE_BOUNDARY`; it is not a physical feasibility conclusion.

### Assumptions

- `ASM-C26-FAB-001` — The fixed evaluation clock `2026-09-11T10:00:00Z` is authoritative for deterministic freshness tests.
- `ASM-C26-FAB-002` — The hard-coded adapter registry and repeated-character hashes are synthetic trusted fixtures only.
- `ASM-C26-FAB-003` — Current permitted environment is digital-only; all physical/HIL/device capabilities are absent.
- `ASM-C26-FAB-004` — Exact matching Git blob IDs establish that the five inspected local files equal the authenticated PR-head files; they do not authenticate uninspected files.
- `ASM-C26-FAB-005` — Missing knowledge blocks; it is not interpreted as `false`, zero or approval.

### Contradictions and dissent

- `CTR-C26-FAB-001` — Mahesh's class docstring says default-deny, while implementation returns `ALLOW_SIMULATION` for every plan and inspects none of it. **Open/blocking.**
- `CTR-C26-FAB-002` — Cycle 25 requires physical/ambiguous routes to reject, but exact-head Mahesh accepts every tested physical route. **Open/blocking.**
- `CTR-C26-FAB-003` — Vishnu is named a verifier but exact-head behavior is a constant generic failure, not discriminating verification. **Open/blocking.**
- `CTR-C26-FAB-004` — `SimulationRegistry` reports adapter-declared capabilities/validity but does not enforce network/physical-I/O capability separation or content/revision hashes. **Open/blocking.**
- `DSS-C26-FAB-001` — A receipt embedded in a caller envelope is forgeable unless production verifies a trusted signature/attestation outside caller control. Candidate success must not be promoted before that exists.
- `DSS-C26-FAB-002` — String token scanning can overblock benign text and miss encoded/novel aliases. It is retained only as defense-in-depth behind strict types and must not become the primary classifier.
- `DSS-C26-FAB-003` — Checking `one_time=true` and a nonce does not prevent replay. Durable nonce consumption with compare-and-swap remains missing.

### Alternative hypotheses

- `ALT-C26-FAB-001` — A downstream capability broker could contain a permissive planner. This may reduce immediate risk, but defense-in-depth still requires Mahesh to classify normalized intent.
- `ALT-C26-FAB-002` — OS/process/network isolation could be the primary enforcement boundary. This is stronger than labels but does not replace revision/receipt validation.
- `ALT-C26-FAB-003` — Separate schemas per stage could be easier to audit than a single discriminated union; either design must share canonical IDs and deny cross-stage aliases.

## 5. Uncertainty and falsification

There is no measurement uncertainty because no physical measurement occurred. Synthetic numerical tolerance is `1e-12 kg` solely to test discriminating logic. Model uncertainty, adapter integrity, signer trust, authorization legitimacy, device state, interlock performance and environmental state are all **unknown/not evaluated**.

- `FAL-C26-FAB-001` — Re-run against a changed PR head; any blob mismatch falsifies exact-head attribution.
- `FAL-C26-FAB-002` — Any invalid manifest case returning allow falsifies candidate fail-closed behavior.
- `FAL-C26-FAB-003` — Any allowlisted adapter reaching network/OT/device I/O falsifies the local-only boundary even if envelope fields say otherwise.
- `FAL-C26-FAB-004` — Successful replay of a consumed nonce falsifies one-use capability enforcement; current candidate does not yet attempt this guarantee.
- `FAL-C26-FAB-005` — A valid, authenticated, independently reviewed production Vishnu/Mahesh path that passes malicious and positive controls could overturn the current freeze rejection, but not by itself authorize physical work.

## 6. Vishnu/Mahesh disposition and next patch

- **Vishnu:** `REJECT_CONTRACT_FREEZE`. Candidate discrimination is proven only over five synthetic cases and is not authenticated or integrated.
- **Mahesh:** `DIGITAL_ONLY`. No HIL, supervised physical or autonomous actuation route is permitted.
- **Phase:** remains in progress. No exit gate or physical capability is promoted.

Next production patch should be a reviewable branch change that:

1. introduces immutable typed `ExecutionEnvelope` parsing before all adapter selection;
2. derives stage/scope from normalized content, recursively rejects unknowns/aliases/nulls, and accepts only an externally allowlisted local solver;
3. binds plan/revision/input/adapter identities and verifies trusted signed Vishnu/Mahesh receipts;
4. consumes one-time nonces in durable CAS state and rejects replay;
5. separates simulation adapters from any OT/device-capable interface at process/network/capability layers;
6. turns all 20 boundary and 5 Vishnu cases into production regressions, then runs the complete repository gate in an environment with declared dependencies installed;
7. undergoes independent skeptic and reproducibility review at the exact patch head before reconsidering freeze.

## 7. Artifact hashes

Hashes below were computed after the final deterministic harness run and before this report/SHA256SUMS file:

| Artifact | SHA-256 |
|---|---|
| `case_manifest.json` | `2f03288c4567ff2113fae1882e011d21f3ac6403ca9ec7f8209bdbae70ba615e` |
| `execution_envelope_candidate.schema.json` | `b7721d96dce67db0491eec65b1a4be4c02edc87eb1b11d64262013dab0aba71b` |
| `source_provenance.json` | `6ec32ee6e224bbe28f34f99b495bbde0bcfde37448fb2b102406df94912dbd55` |
| `test_results.json` | `aed3ff45582e264f18332cc775d82ad3b242f4c7030036a4025bad83f1dd432d` |
| `validate_execution_envelope.py` | `64f47a5d7e8edcf942745e3081111097667f5be3dcf80ed9ee74726b89e142e5` |
| `validation_results.json` | `9f557bf829a44d965935e9dc9656c4818334f9ca5348071b4ad7ed456e656be2` |

This report does not claim consensus, scientific acceptance, safety certification, physical creation, equipment control or Phase 1 completion.
