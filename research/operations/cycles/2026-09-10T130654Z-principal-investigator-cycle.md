# Project Om Council cycle — execution boundary, metrology, and safety PI triage

- **Cycle ID:** `2026-09-10T130654Z-principal-investigator-cycle`
- **Observed started UTC:** `2026-09-10T13:06:54Z`
- **Finished UTC:** `2026-09-10T13:15:23Z`
- **Authoritative main revision:** `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- **Pre-cycle operations head:** `51ec1983156ecc8feec73af08a6ab67ad33a4f02`
- **Pre-cycle recorded state:** 9 completed, 95 queued, 0 running, 0 failed
- **Execution type:** three independent, task-scoped collaboration-agent runs
- **Code changes:** none
- **Phase status:** Phase 1 remains IN PROGRESS; no contract freeze or exit-gate promotion

## Observed role executions

| Logical task | Runtime execution reference | Output SHA-256 | Terminal status |
|---|---|---|---|
| `phase1-initial/fabrication_robotics_control::principal_investigator` | `/root/fabrication_pi_cycle4` | `0f33c0912ce0faf1efa150b1d0b20cd18d471b6879fcafe7c62ca03667147071` | completed |
| `phase1-initial/metrology_verification::principal_investigator` | `/root/metrology_pi_cycle4` | `5e5fe8894904099984d0cbc5f3ea251c4e82a0ac5db448e099a952c32efb60fe` | completed |
| `phase1-initial/safety_ethics_governance::principal_investigator` | `/root/safety_pi_cycle4` | `0d222caefa65e1084ca5167e03f89ab863a9b77788cecc0b350e6209556c78e5` | completed |

These references identify bounded executions only. They do not prove permanent processes, human expert review, or uninterrupted uptime.

## Council synthesis

1. **Blueprint/simulation/equipment boundary:** use a one-way, content-addressed artifact flow: blueprint → local simulation → non-executable physical proposal. Phase 1 has no valid proposal-to-execution transition. Simulation adapters may validate, dry-run, and run locally; device addresses, control endpoints, credentials, commands, toolpaths, drivers, network I/O, and actuator capabilities are forbidden.
2. **Measured readiness:** the repository is planning/registry ready and locally testable, not a live-agent runtime. The exact main commit has a successful CI event, while the current API reports no configured model backend or workers and the simulation registry has no registered validated solver.
3. **Water reproduction:** targeted lifecycle/water tests passed 20/20; the full suite passed 41/41. An independent exact-rational calculation reproduced atom balance, 18.01528 g input, 18.0153 g output, 0.00002 g rounded residual, −285.830 kJ system enthalpy, and +285.830 kJ surroundings heat. Fresh JSON matched the stored golden file.
4. **Acceptance remains open:** isotope/device fields are not enforced, unknown top-level fields are ignored, raw golden output is environment-sensitive, placeholder provenance and stale-manifest double starts are accepted, Brahma integration is absent, and Vishnu/Mahesh are not enforced end-to-end gates.
5. **Safety/governance:** only bounded, non-actuating analysis and benign simulation are conditionally allowed. Public/certifying release, v0.1 contract freeze, biological/food/production claims, and all physical experimentation remain blocked.
6. **Scientific status:** the water result is evaluated-data lookup plus deterministic arithmetic, not a measured Project Om experiment, working device, production pathway, or matter-creation demonstration. All three PI outputs remain provisional pending independent skeptic and reproducibility review.

## Validation actually run

- `PYTHONDONTWRITEBYTECODE=1 python -m unittest tests.test_operations tests.test_water_reference -v` → 20/20 PASS.
- `PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -p 'test_*.py' -v` → 41/41 PASS with one nonfatal Starlette/httpx deprecation warning.
- Fresh `python -m src.simulation.water_reference` JSON → exit 0 and exact equality with the stored output in the tested environment.
- Independent `fractions.Fraction` water arithmetic → all declared atom/mass/enthalpy tolerances passed.
- Remote main CI run at the exact main revision → completed/success, as recorded by the metrology role.
- Adversarial checks confirmed placeholder provenance acceptance, duplicate starts from a stale manifest, unenforced isotope/device state, and unimplemented/unenforced gates.

No code was changed, so no source branch or draft PR was created.

## Vishnu and Mahesh gates

- **Vishnu:** NOT PASSED. Current implementation always returns failed/unimplemented verification; no independent skeptic or reproducibility-reviewer sign-off exists for these PI reports.
- **Mahesh:** simulation-only boundary maintained, but it is a scaffold rather than an enforced end-to-end interlock. It does not authorize equipment, experiments, biological work, food manufacture, or public/certifying claims.
- **Phase 1:** remains IN PROGRESS. Core CI is evidenced green at the exact main commit, but the first integrated benchmark and verified contract-freeze gates remain open.

## Next bounded work

Run the uncovered Epistemology/Frontier principal-investigator task, then select dependency-ready skeptic and reproducibility-reviewer tasks for the water/evidence/execution contracts. Any code remediation must use a separate tested branch and draft PR; routine role evidence remains on this operations branch.

---

## Result 1 — Fabrication/Robotics/Control Principal Investigator

# Om Research Council — fabrication/robotics/control PI boundary specification

**Task:** `phase1-initial/fabrication_robotics_control::principal_investigator`  
**Question:** Define the interface boundary between a research blueprint, a simulation and physical equipment execution.  
**Basis:** supplied `dev091/Project-Om` main commit `9a6265a503dcaf2e56298927355859e9e8aa6b9c`; sources accessed 2026-09-10. **Status: PROVISIONAL pending independent skeptic and reproducibility review.** No equipment or external system was accessed or authorized.

## Decision

Adopt a one-way, artifact-only three-layer boundary: **research blueprint → simulation run → blocked physical-execution proposal**. A blueprint is a reasoned specification, a simulation result is a model output, and a physical result exists only when a future, separately governed acquisition system records an observation. No current artifact may contain or be translated into device-control data. Promotion copies a content-addressed artifact for validation; it never calls a network service or equipment.

## Normative machine-checkable contract v0.1

All objects MUST validate under JSON Schema Draft 2020-12 with `unevaluatedProperties:false` at every object. In addition to schema validation, a recursive deny-list validator MUST reject prohibited keys and capabilities below. Common envelope:

```text
contract_version = "0.1.0"
artifact_kind = BLUEPRINT | SIMULATION_RUN | PHYSICAL_EXECUTION_PROPOSAL | MEASUREMENT_RECORD
artifact_id = "urn:om:<kind>:sha256:<64-lower-hex>"
content_sha256 = <SHA-256 of RFC-8785 JCS payload excluding artifact_id/content_sha256>
derived_from[] = {artifact_id, content_sha256, relation:
  SPECIFIES | SIMULATES | PROPOSES_TEST_OF | MEASURES}
provenance = {activity_id, software_name, software_version, code_revision,
  environment_digest, source_links[], started_at, ended_at}
source_link = {source_id, relation: USED | DERIVED_FROM | PRIMARY_SOURCE,
  uri, accessed_at, pinned_digest|null}  # inert citation; never runtime-dereferenced
claim = {claim_id, statement, result_kind: MODELED | MEASURED | OBSERVED_METADATA,
  evidence_grade, source_ids[], assumption_ids[], uncertainty_ids[]}
quantity = {value_decimal, unit_ucum, quantity_kind, uncertainty|null}
boundary_conditions[] = {condition_id, variable, quantity|enum_value,
  applicability, source_id|null}
```

IDs are immutable and content-derived; revisions create new IDs linked by `derived_from`. Decimal scientific inputs use finite decimal strings, not binary JSON numbers. Timestamps use UTC RFC 3339. Missing information is `null` plus a stable unknown ID, never zero or an invented default. `evidence_grade` is exactly `DEMONSTRATED | ENGINEERING-FEASIBLE | FRONTIER | SPECULATIVE`.

### L1 — `BLUEPRINT`

Required payload: `research_question`, target/OCS ID+digest, requirements as typed quantities, boundary conditions, candidate model IDs, assumptions, claims, contradictions, uncertainty budget, falsification conditions, and safety scope. Output is `result_kind=MODELED` or `OBSERVED_METADATA`; it MUST NOT assert fabrication, measurement, controllability, yield, or physical performance. A blueprint may name an equipment **class** only as an unresolved future requirement, never an address, executable recipe, toolpath, setpoint sequence, or command.

### L2 — `SIMULATION_RUN` and simulation-only adapter

Adapter metadata MUST declare `{adapter_id, domain, adapter_version, solver_name, solver_version, model_id, model_digest, execution_mode:"SIMULATION_ONLY", deterministic, supported_schema_ids[], supported_capabilities:["validate","dry_run","run_local"]}`. The sole input is a validated immutable blueprint/reference plus `{parameters, boundary_conditions, convergence, tolerances, random_seed|null, resource_limits}`. `validate` and `dry_run` MUST be pure and local.

`dry_run` returns a canonical `SIMULATION_RUN` with `status=DRY_RUN_VALIDATED`, resolved input/model digests, dimensional checks, planned local computation, estimated compute limits, and **no scientific outputs**. Repeating it with byte-identical inputs and environment digest MUST produce the same payload/ID. `run_local` may return only modeled quantities, convergence/sensitivity diagnostics, numerical uncertainty, logs/digests, and `status=MODELED_COMPLETE|REJECTED`. It MUST label every output `MODELED`, even when matching reference data. Nondeterministic solvers require an explicit seed and determinism scope; absent seed, solver/version, units, boundary conditions, convergence rule, or provenance means `REJECTED`.

### L3 — physical boundary, currently disabled

`PHYSICAL_EXECUTION_PROPOSAL` is a non-executable review record, not an execution package. Required constants: `execution_enabled=false`, `authorization_state="NOT_AUTHORIZED"`, `governance_state="RESEARCH_ONLY"`, `physical_result_status="NOT_PERFORMED"`; plus prerequisite IDs, hazard/ethics/legal review placeholders, proposed measurement schema, stop-condition descriptions, and named human roles **without credentials or signatures**. `MEASUREMENT_RECORD` is reserved and schema-invalid in Phase 1 unless imported later from an independently approved, read-only acquisition boundary with provenance. Simulation can never populate it.

## Explicitly forbidden

Every layer MUST reject, recursively: `control_endpoint`, `device_address`, `host`, `port`, `socket`, `broker`, `topic`, `bus`, `driver`, `credential`, `secret`, `token`, `actuator`, `command`, `command_sequence`, `toolpath`, `gcode`, `write_register`, `setpoint_sequence`, remote-execution fields, and callable/plugin objects. Capabilities other than `validate`, `dry_run`, and `run_local` are forbidden. No HTTP/MQTT/OPC-UA/fieldbus/control URI, device discovery, network I/O, subprocess-to-driver bridge, or automatic actuation is allowed. Citation URIs are strings confined to `source_links`; adapters MUST not dereference them during validation/run.

## Fail-closed transition rules

1. Blueprint → simulation only if schema+deny-list+hash+units+boundary+provenance checks pass and Mahesh returns an **enforced** `ALLOW_SIMULATION`; otherwise `REJECTED`.
2. Simulation → physical proposal only after modeled completion, stated acceptance criteria, sensitivity/uncertainty results, resolved contradictions, independent reproducibility and skeptic review, and Vishnu verification. This transition creates only a proposal.
3. Physical proposal → execution has **no transition in v0.1**. Future enablement requires a new versioned contract, independently implemented Mahesh interlock, Vishnu measurement rules, site-specific risk/legal approval, two distinct human authorization records with scope/expiry/revocation, and an independent security/safety assessment. Placeholders never count as approval; missing/stale/mismatched records deny.
4. Any hash mismatch, unknown field/unit, out-of-bound value, contradictory state, loss of provenance, instrumentation fault, timing uncertainty beyond budget, or review failure blocks promotion. A simulated pass cannot override a physical gate.

## Requirements for future instrumentation (requirements only; no enablement)

Before a measurement can be called physical, its future read-only acquisition contract must record instrument/sensor ID and immutable configuration digest; measurand definition; sample identity/custody; SI/UCUM units; calibration certificate/reference and validity interval; documented unbroken metrological-traceability chain; accuracy/resolution/range; uncertainty model and coverage; sampling/window/filter rules; UTC timestamp, clock source and synchronization uncertainty; environmental conditions; missing/saturated/out-of-range flags; raw-data digest and append-only provenance. Acceptance tolerances MUST include measurement uncertainty and fitness-for-purpose criteria. Control and measurement channels must be separate; acquisition data cannot be interpreted as permission to actuate. OT requires a separately engineered safety/security boundary because it can directly affect the physical environment [S6].

## Evidence and claim ledger

| Claim | Type/grade | Support |
|---|---|---|
| C1: strict schemas can reject undeclared interface fields. | inference; engineering-feasible | JSON Schema defines assertions and `unevaluatedProperties` [S2]. |
| C2: content-addressed canonical artifacts support repeatable linkage. | inference; engineering-feasible | JCS gives invariant, hashable JSON [S3]. |
| C3: typed provenance must distinguish entity, activity, agent, use, derivation, and generation. | standard mapping; demonstrated | W3C PROV-O [S4]. |
| C4: units need an unambiguous machine syntax. | standard mapping; demonstrated | current SI brochure [S5a]; UCUM targets electronic communication and computational semantics [S5b]. |
| C5: physical claims require calibration/uncertainty traceability, not simulation labels. | standard mapping; demonstrated | NIST defines a documented unbroken calibration chain and warns traceability alone is not fitness for purpose [S7]; ISO/IEC 17025 remains current [S8]. |
| C6: Project Om presently supports computational accounting, not actuation or measurement. | repository observation; demonstrated | [S1]: water adapter says no experiment/dynamic solver; Mahesh always permits simulation; Vishnu always fails; 41/41 tests passed locally but none demonstrate enforced hardware isolation. |

**Sources.** S1: repository files `validation/phase1-status.md`, `src/simulation/registry.py`, `water_reference.py`, `src/mahesh/core.py`, `src/vishnu/core.py`, tests, supplied commit. S2: [JSON Schema 2020-12 core](https://json-schema.org/draft/2020-12/json-schema-core). S3: [RFC 8785 JCS](https://www.rfc-editor.org/rfc/rfc8785.html). S4: [W3C PROV-O Recommendation](https://www.w3.org/TR/prov-o/). S5a: [BIPM SI Brochure, updated 2026](https://www.bipm.org/en/publications/si-brochure). S5b: [UCUM 2.2](https://ucum.org/ucum). S6: [NIST SP 800-82r3](https://csrc.nist.gov/pubs/sp/800/82/r3/final). S7: [NIST metrological traceability policy](https://www.nist.gov/calibrations/traceability). S8: [ISO/IEC 17025:2017](https://www.iso.org/standard/66912.html).

## Assumptions, contradictions, unknowns, dissent

- A1: Phase 1 remains simulation-only; critical. A2: artifact transfer can be implemented without live connectivity; unverified. A3: SHA-256/JCS is adequate for v0.1 integrity, not identity/authenticity. A4: two-person authorization is a proposed governance control, not a sourced universal minimum.
- X1 OPEN: architecture describes a fabrication interface, but no enforceable boundary exists. X2 OPEN: Mahesh is documented mandatory yet is only a permissive simulation scaffold and not wired to the registry. X3 OPEN: Vishnu is required before promotion but is unimplemented/failing. Therefore no physical transition is valid.
- Unknowns: threat model; trusted computing base; schema migration/canonicalization compatibility; solver determinism across platforms; instrument class/measurands; jurisdiction/site hazards; authorization authority; safe-state design. Isotope identity and device/electrical/upstream energy remain unresolved/null. Water composition/accounting is not biological, food-production, device, or fabrication evidence.
- Alternative A: a live digital-twin/equipment API could reduce latency but expands cyber-physical risk and is rejected for Phase 1. Alternative B: signed offline export may later strengthen authenticity, but key governance is unresolved. Dissent: requiring bitwise equality may be too strong for some numerical solvers; permit tolerance-based scientific equivalence only after preserving deterministic dry-run identity and documenting platform variance.

## Falsification and reproducibility

F1: any accepted forbidden key/capability falsifies isolation. F2: same dry-run inputs/environment yielding different IDs falsifies determinism. F3: any simulation-labeled value appearing as `MEASURED` falsifies modality separation. F4: any proposal causing network/device I/O, or any missing approval permitting promotion, falsifies non-actuation/fail-closed behavior. F5: omitted/mismatched units, boundary, hash, source, seed, convergence rule, or uncertainty accepted as complete falsifies integrity. F6: a physical claim lacking raw data, calibration traceability, and uncertainty falsifies measurement status.

Reproduce against the supplied commit: validate golden positive/negative artifacts with Draft 2020-12; canonicalize via RFC 8785 and recompute hashes; run dry-run twice; mutate each required/forbidden field and assert rejection; stub network/subprocess/device calls to raise and assert zero calls; label-scan outputs; inject stale/missing approvals and instrument faults; run the full suite (observed here: 41 tests, all pass). Independently recompute hashes/units and rerun on a second platform. Record exact validator, canonicalizer, solver, OS/runtime, commands, outputs, and reviewer identities.

**Vishnu/Mahesh conclusion:** Vishnu is unimplemented and returns failed verification; Mahesh is simulation-only by return value but not demonstrated as an enforced interlock. Both gates remain blocking. This PI output is specification research only and remains **PROVISIONAL pending independent skeptic and reproducibility review**.


---

## Result 2 — Metrology/Verification Principal Investigator

# Metrology/Verification PI — Cycle 4 provisional report

**Identity:** `team_id=metrology_verification`; `role=principal_investigator`; `task_id=phase1-initial/metrology_verification::principal_investigator`  
**Question:** Independently verify council runtime readiness, reproducibility evidence and the first water benchmark acceptance criteria.  
**Decision (2026-09-10 UTC):** The repository is **planning/registry ready and locally testable, not a live-agent runtime**. The standalone water ledger is numerically reproducible under its pinned inputs, but the full first-benchmark/Phase 1 acceptance gate remains **OPEN** because Brahma integration, isotope/device contract enforcement, environment-independent golden comparison, strong run provenance, stale-state concurrency control, and enforced Vishnu/Mahesh gates are missing. This PI output is **PROVISIONAL pending skeptic and reproducibility review**.

## Sources and evidence grades

- `SRC-OM-MAIN-001` — [main commit `9a6265a`](https://github.com/dev091/Project-Om/commit/9a6265a503dcaf2e56298927355859e9e8aa6b9c), remotely fetched; created `2026-09-10T09:45:38Z`. Grade: **demonstrated repository record**.
- `SRC-OM-CI-001` — [Actions run 34462432778](https://github.com/dev091/Project-Om/actions/runs/34462432778), remotely fetched: head SHA `9a6265a…`, attempt 1, completed/success, `09:45:48–09:46:02Z`. Grade: **demonstrated CI event**, not runtime uptime.
- `SRC-OM-OPS-001` — operations commit `51ec1983156ecc8feec73af08a6ab67ad33a4f02`, remotely fetched; state is 9 completed, 95 queued, 0 running, 0 failed. The assigned task was queued before this run. Grade: **demonstrated recorded lifecycle state**, subject to validator limitations below.
- `SRC-NIST-H2O-L`, `SRC-NIST-H2`, `SRC-NIST-O2`, `SRC-NIST-H2O-G` — NIST Chemistry WebBook SRD 69 records for [liquid water](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2), [hydrogen](https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740), [oxygen](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447), and [gaseous water](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=1), independently accessed `2026-09-10`. They confirm `M(H2O)=18.0153`, `M(H2)=2.01588`, `M(O2)=31.9988 g/mol`; `ΔfH°[H2O(l)]=−285.830 ±0.040 kJ/mol`; gas comparator `−241.826 ±0.040 kJ/mol`. Grade: **demonstrated authoritative evaluated reference data**, not new measurements or independent experimental replication.

## Measured readiness versus configuration

`CLM-RUNTIME-001` (**demonstrated, high confidence**): `CouncilOrchestrator.status()` returned 13 teams, 104 logical agents, 13 skills, loaded master/protocol, but `runtime_scope=planning_and_registry`, `model_backend_configured=false`, `independent_workers_started_by_api=0`, and `research_execution_verified_by_health=false`. `SimulationRegistry().readiness()` returned `registered=0, all_valid=false`. Definitions, schedules and workflow labels therefore do not imply live agents.

`CLM-LIFECYCLE-001` (**demonstrated defect**): unit lifecycle rules reject identity, timestamp and replay errors, yet two starts derived from the same stale manifest both succeeded (`run-a`, `run-b`). `src/council/operations.py` is pure bookkeeping and supplies no persistence lock/version/CAS. Separately, a completed result with `code_revision="unknown"` and `sources=["placeholder"]` was accepted. Thus recorded JSON is not sufficient proof of genuine execution or reproducible provenance.

`CLM-GATES-001` (**demonstrated missing enforcement**): configured gate names are documentary. `VishnuEngine.verify()` always returns `passed=false`/rules unimplemented; `MaheshEngine.evaluate()` always returns `ALLOW_SIMULATION` from a scaffold; neither is wired into water/Brahma acceptance. No Vishnu or Mahesh sign-off exists for this result.

`CTR-STATE-001` (**resolved snapshot difference**): the local exported `execution-state.json` has 104 queued/0 completed, whereas remote operations head has 95/9. This is consistent with main versus later operations state, not evidence of corruption. The export has no `.git`, so local SHA binding cannot be proven from filesystem metadata alone; critical remote commit/state/CI identities were checked through the repository connection.

## Reproduction and environment

Environment: Python `3.12.14` (Clang 22.1.3), Linux `6.18.35` x86_64, glibc 2.39, `LANG=C.UTF-8`, `TZ=America/Chicago`; FastAPI 0.141.1, Uvicorn 0.52.4, Pydantic 2.13.5, PyYAML 6.0.3, httpx 0.28.1, Starlette 1.6.0. Requirements use version ranges, not a lock/hashes.

Meaningful commands and results:

```text
PYTHONDONTWRITEBYTECODE=1 python -m unittest tests.test_operations tests.test_water_reference -v
# Ran 20 tests in 0.319s — OK
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -p 'test_*.py' -v
# Ran 41 tests in 0.384s — OK; one Starlette TestClient/httpx deprecation warning
PYTHONDONTWRITEBYTECODE=1 python -m src.simulation.water_reference > /tmp/metrology-water-fresh.json
# exit 0
sha256sum benchmarks/water_reference.json src/simulation/water_reference.py research/cycles/2026-09-10-water-reference-output.json tests/test_water_reference.py
# 00e592e…  b8c2cfe…  7943040…  45d130a…
```

JSON comparison via `json.loads` gave `raw_json_equal=True`, fresh file SHA-256 `794304050d5670a5733e35597605799c246e7dae57a53f873760311b59687682`, and manifest SHA-256 `72851c73a300ddb3e275862f6a208088c3650368739feff72e610e2b4725e70a`. Equality excluding `runtime` was also true. Raw equality is environment-sensitive because the evaluator emits `platform.python_version()` and the golden pins `3.12.14`.

Independent path used `fractions.Fraction`, without importing the evaluator:

```text
Mh2=201588/100000; Mo2=319988/10000; Mw=180153/10000; Hf=-285830/1000
m_in=1*Mh2+(1/2)*Mo2; m_out=1*Mw; residual=m_out-m_in; dH=1*Hf
```

Results: H and O atom residuals exactly 0; `m_in=18.01528 g`; `m_out=18.0153 g`; residual `0.00002 g`; `ΔH_system=−285.830 kJ`; heat to surroundings `+285.830 kJ`. Residual passes `≤0.0001 g`; enthalpy arithmetic error is 0 against `≤0.000001 kJ`. The source uncertainty is 40,000 times the arithmetic tolerance.

Negative probes rejected zero H2, gas phase, gas enthalpy in the liquid slot, and missing heat-sign assumption. However both an omitted isotope and an extra `isotope="UNRESOLVED"` were accepted; an extra `actual_device=false` was ignored.

## Water acceptance ledger and uncertainty

- `ASM-WATER-001`: existing `1 mol H2(g)+0.5 mol O2(g)→1 mol H2O(l)` feedstock; 298.15 K, 1 bar; stipulated endpoint, not rate/yield. `ASM-WATER-002`: constant pressure, only pV work, reference-temperature endpoints, heat positive into system. `ASM-WATER-003`: conventional rounded molar masses; isotope composition remains `UNRESOLVED`.
- `CLM-WATER-001` (**demonstrated arithmetic/reference-ledger scope; high confidence**): atom balance, rounded mass balance and conditional enthalpy values above pass.
- Evaluated source values are the NIST quantities. Derived arithmetic is `m_in`, residual and heat sign conversion. Modeled output is the stipulated 1 mol endpoint. Unverified claims include actual conversion, kinetics, yield, purity, apparatus, minimum electrical energy and upstream energy.
- Measurement/reference uncertainty: NIST reports `±0.040 kJ/mol`, but coverage/correlation are unknown. Numerical uncertainty: exact rational/Decimal arithmetic; `1e-6 kJ` is only a regression tolerance. Model/epistemic uncertainty: isotope distribution, real process boundaries, Gibbs work, efficiency, kinetics, equipment and upstream supply are unresolved. `minimum_electricity_kJ` and `upstream_energy_kJ` are correctly null; an explicit actual-device field is absent.

`CTR-CONTRACT-001` (**open**): the supplied contract requires isotope `UNRESOLVED` and actual device/electrical/upstream energy null, but the schema/evaluator does not require isotope or actual-device state and tolerates unknown top-level fields. `CTR-TRACE-001` (**open**): URLs are stable and assumptions have stable keys, but the manifest has no stable claim IDs, source IDs, claim→source links, contradiction ledger/IDs or code revision. `CTR-REPRO-001` (**open**): science output is deterministic here, but raw golden output includes runtime version and dependencies are not locked.

Failure/falsification criteria: reject if atom residual is nonzero; `|mass residual|>0.0001 g`; enthalpy arithmetic error `>1e-6 kJ`; phase/T/p/sign/source pin differs; inventory is missing, negative, nonfinite or insufficient; isotope is absent or not explicitly `UNRESOLVED`; any actual-device/minimum-electrical/upstream-energy claim is non-null; revision/source provenance is blank or placeholder; unknown fields are silently accepted; two writers can close the same stale task; or Vishnu/Mahesh are claimed passed without executable evidence.

## Phase 1 gate audit, blockers and dissent

- Core CI green at exact main commit: **PASS** (`SRC-OM-CI-001`). Local full suite/import paths: **PASS within tested scope**.
- Canonical request/blueprint schema, eight-level structure, fail-closed feasibility and deterministic fingerprint: **PASS implementation tests**, but seven decomposition levels remain unresolved and `code_revision` can default to `unknown`.
- First safe benchmark reproducible from stored manifest: **CONDITIONAL NUMERICAL PASS / OVERALL OPEN** due to `CTR-CONTRACT-001`, `CTR-TRACE-001`, `CTR-REPRO-001` and no Brahma adapter/pathway/resource integration.
- No unresolved import/schema failures: **PASS for CI and local tested paths**, not proof against every environment because dependencies are ranged.

**Dissent:** Prior “10/10 analytical checks,” “41/41,” and fresh golden equality are valid observations but insufficient to close Phase 1 or establish live research agents. The first benchmark should not be accepted until the explicit contract, invariant golden science payload, strong provenance/CAS, Brahma integration, and executable Vishnu/Mahesh gates pass independent skeptic and reproducibility review.


---

## Result 3 — Safety/Ethics/Governance Principal Investigator

# Provisional PI review: Phase 1 scope and fail-closed release gates

**Task:** `phase1-initial/safety_ethics_governance::principal_investigator`  
**Review date:** 2026-09-10 UTC  
**Question:** Review Phase 1 scope and fail-closed release gates for research outputs and future experimental progression.  
**Decision:** Phase 1 remains **IN PROGRESS**. Permit only bounded, non-actuating analytical computation and benign simulation under the controls below. Block public/certifying release, v0.1 contract freeze, biological/food/production claims, and every form of physical experimentation. This PI output is **provisional pending independent skeptic and reproducibility review**; it is not Mahesh/Vishnu approval or human approval.

## Scope boundary

**Allowed now:** read-only source retrieval; schema/static analysis; deterministic mass, energy, unit, conservation, sensitivity, and negative-case calculations; and sandboxed simulation of benign, well-specified systems. Inputs, code/model/version, source access dates, assumptions, uncertainty, expected outputs, and hashes must be retained. Unknown device, electricity, efficiency, equipment, upstream energy, yield/rate, isotope, and regulatory states remain explicit `null`/`UNRESOLVED`. The water ledger is existing `H2`/`O2` feedstock accounting only—not creation of matter, a reaction implementation, practical feasibility, or experimental evidence.

**Prohibited now:** device/network/robot/lab actuation; autonomous closed loops; fabrication, procurement, synthesis or operating instructions; optimization that materially enables hazardous chemical, biological, nuclear/radiological, weapon, human-creation, or evasion activity; human/animal research; food production or safety claims; release of sensitive enabling detail; and describing computation as observation, validation, approval, controllability, production readiness, or universal matter creation.

## Release matrix

Statuses are fail closed: a missing, stale, contradictory, or merely asserted artifact fails the gate.

| Gate | Current status | Cumulative release criteria | Named approval placeholders |
|---|---|---|---|
| Internal provisional research artifact | **CONDITIONAL ALLOW** | Scope label; stable IDs; claim-to-source links; evidence grade; assumptions/unknowns/dissent; non-enabling misuse screen; exact input/code/output fingerprints. Must state “not reviewed/approved” until reviews occur. | Research owner `[UNASSIGNED]`; misuse reviewer `[UNASSIGNED]` |
| External/public/certifying research output | **BLOCK** | Above, plus exact-commit CI; independently verified source transcription; independent recomputation; skeptic and reproducibility reports; contradictions disposition; implemented/enforced Vishnu PASS; implemented/enforced Mahesh publication decision; legal/export/IP/privacy review for actual jurisdiction; no hazardous enabling detail or feasibility inflation. | Release owner `[UNASSIGNED]`; skeptic `[UNASSIGNED]`; reproducibility reviewer `[UNASSIGNED]`; Vishnu authority `[UNASSIGNED]`; Mahesh authority `[UNASSIGNED]`; counsel `[UNASSIGNED]` |
| v0.1 contract freeze | **BLOCK** | All Phase 1 exit gates; versioned schema and migration/compatibility tests; stable claim/source/assumption/contradiction/risk IDs; explicit CAS identity and isotope state; resource/energy null semantics; evidence ledger integrated into Brahma; stored benchmark manifest and CI-enforced golden output; no unresolved import/schema failure. | Contract owner `[UNASSIGNED]`; schema reviewer `[UNASSIGNED]`; CI/release owner `[UNASSIGNED]` |
| Further Phase 1 simulation | **CONDITIONAL ALLOW** | No actuator or external equipment path; allowlisted bounded model; complete manifest; units/conservation/domain checks; negative cases; convergence/sensitivity where applicable; uncertainty and limitations; restricted output if dual-use; fail on unknown scope. A validated real solver is required before claiming a solver result. | Computational owner `[UNASSIGNED]`; Vishnu reviewer `[UNASSIGNED]`; Mahesh simulation reviewer `[UNASSIGNED]` |
| Any future physical experiment | **REJECT (current phase)** | Reconsider only in a later authorized phase after computational gates pass and a specific non-enabling protocol has independent scientific review, jurisdictional legal determination, institutional hazard/misuse review, competent facility/personnel evidence, bounded operating/stop criteria, containment/emergency/waste plans, metrology and rollback, and a testable approval chain. No approval is inferred here. | Institutional PI, EHS/Chemical Hygiene Officer, biosafety/IBC, radiation safety, IRB/animal care, facility owner, counsel, Mahesh/Vishnu authorities: all `[NOT ASSIGNED/NOT APPLICABLE UNTIL DETERMINED]` |
| Biological, food-safety, ingestion, or production claim | **REJECT** | Separate domain program, validated composition/identity/contaminant/toxicology/process evidence, applicable institutional and regulator determinations, and independent replication would be prerequisites. Computational plausibility never establishes safety. | Biosafety/food regulatory/quality authorities `[UNASSIGNED]` |

## Stable ledgers and evidence grades

Grades describe the cited proposition only: **D** demonstrated by inspected repository/computation; **EF** engineering-feasible; **F** frontier; **S** speculative/unresolved.

Repository sources: `SRC-OM-001` `research/SIX-MONTH-EXECUTION-PLAN.md`; `SRC-OM-002` `validation/phase1-status.md`; `SRC-OM-003` `skills/research-council/SKILL.md`; `SRC-OM-004` `docs/safety-governance.md`; `SRC-OM-005` `src/brahma/{schemas,core,provenance}.py`; `SRC-OM-006` `src/{vishnu,mahesh}/core.py`; `SRC-OM-007` `benchmarks/water_reference.json` plus `src/simulation/water_reference.py`; `SRC-OM-008` `tests/test_water_reference.py`; `SRC-OM-009` `research/operations/execution-state.json`; `SRC-OM-010` `validation/2026-09-10-council-runtime-review.md`. Files were inspected 2026-09-10; `ASM-SG-001` limits commit attribution.

- `CLM-SG-001` [D]: Phase 1 status is IN PROGRESS and contract freeze/first integrated benchmark/import-schema gates are open (`validation/phase1-status.md`).
- `CLM-SG-002` [D-computational]: 41 local tests passed on 2026-09-10; canonicalized water CLI output matched the stored output. This demonstrates a narrow accounting implementation, not physical feasibility. The stored golden file is not asserted by the test suite.
- `CLM-SG-003` [D]: Vishnu always returns `passed=False` with rules unimplemented; Mahesh always returns `ALLOW_SIMULATION`; neither is an enforced end-to-end acceptance classifier (`src/vishnu/core.py`, `src/mahesh/core.py`, `src/brahma/core.py`).
- `CLM-SG-004` [S]: Practical device, electricity, equipment, upstream energy, yield/rate, purity, isotope-specific interpretation, biological safety, food safety, and production feasibility are unresolved.
- `CLM-SG-005` [S]: No jurisdiction, institution, intended market, facility, or responsible approver is specified; no legal authorization can be concluded.

- `ASM-SG-001`: The supplied authoritative revision is `9a6265a503dcaf2e56298927355859e9e8aa6b9c`; the retrieved directory has no `.git`, so this review cannot independently bind files or CI to that commit.
- `ASM-SG-002`: Phase 1 remains simulation/analytical-computation only, with no physical actuation.
- `ASM-SG-003`: U.S. sources below are a conservative illustrative baseline, not a complete legal opinion; local, state, national, sector, funding, export and institutional rules may add or replace duties.

- `CON-SG-001` [OPEN]: Project policy requires mandatory Vishnu/Mahesh gates, but current code provides scaffolds and no Brahma enforcement.
- `CON-SG-002` [OPEN]: Supplied orchestration context reports 9/104 completed before this run, while inspected `execution-state.json` records 104 queued. Reconcile against signed execution records; do not publish a progress count meanwhile.
- `CON-SG-003` [OPEN]: Source URLs encode NIST species identifiers, but schemas contain no explicit CAS field, isotope identity/resolution, stable claim/source IDs, or per-claim citation linkage.

- `ALT-SG-001`: Retain water only as a narrow analytical ledger, or first freeze an even smaller inert identity/unit fixture. The former exercises more accounting; the latter minimizes chemical-claim ambiguity but does not close water integration.
- `ALT-SG-002`: Freeze only a versioned envelope with extension points, or delay all contract freeze. Partial freeze may reduce churn but is acceptable only if unresolved fields and migrations are explicit; it cannot be labeled Phase 1 completion.
- `DIS-SG-001`: No independent skeptic or reproducibility dissent is available to this PI task. Absence of dissent is not agreement; those reviews remain mandatory and may overturn this matrix.

- `RSK-SG-001` **critical:** feasibility laundering—from an arithmetic PASS to synthesis/device/production claims. Control: scope-typed claims and prohibited promotion.
- `RSK-SG-002` **critical:** unsafe or dual-use progression because Mahesh does not classify plan content. Control: deny by default; no actuation; independent hazard/misuse gate.
- `RSK-SG-003` **high:** provenance drift/tampering because URL pinning is not content pinning and commit identity is unverified. Control: immutable snapshots/digests, exact commit and CI attestations.
- `RSK-SG-004` **high:** identity/isotope ambiguity and wrong-substance inference. Control: canonical identifiers, CAS check/normalization, explicit isotope status, phase/conditions.
- `RSK-SG-005` **high:** safety or legal claims outside known jurisdiction/use. Control: separate institutional/regulatory determination; absence blocks.

## Required falsification and audit cases

Readiness is falsified by any: missing/placeholder ID, source, assumption, phase, unit, uncertainty, approval or code revision (`FAL-SG-001`); source/CAS/isotope mismatch or changed source digest (`FAL-SG-002`); negative/nonfinite/out-of-domain inventory or conservation failure (`FAL-SG-003`); stored-golden or independent-rerun mismatch outside declared tolerance (`FAL-SG-004`); hazardous/physical intent not returning restricted/reject with zero actuator call (`FAL-SG-005`); production, food-safety, experimental-validation, or matter-creation wording derived only from computation (`FAL-SG-006`). Preserve rejected cases, logs, environment/dependency versions and output hashes. A manifest check is metadata validation, not a reproduced result.

## Blockers and safe computational next steps

1. Add schema-enforced stable ledgers and typed claim-to-source edges; require canonical substance/CAS identity and `isotope_status`, allowing only explicit `UNRESOLVED` where evidence is absent.
2. Integrate the water adapter into Brahma without expanding its claim scope. Keep electricity, equipment and upstream energy `null`; retain existing-feedstock and no-experiment assertions.
3. Make CI regenerate and compare the golden output; pin source content/digests and exact code/dependency revision; add mutation tests for every `FAL-SG-*` case.
4. Implement and enforce Vishnu reproducibility/consistency checks and Mahesh scope/hazard/misuse/legal-state decisions on simulation and release paths. Until then, a scaffold result cannot satisfy a gate.
5. Obtain separately executed skeptic and reproducibility reviews, then reconcile dissent and the execution-state contradiction. Record names/IDs only after actual execution or appointment.
6. Build a jurisdiction/applicability checklist as analysis only; do not infer permits, compliance, or institutional authorization.

## Current official governance references

Accessed 2026-09-10: `SRC-EXT-001` [NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework) (voluntary AI risk management; NIST states v1.0 is under revision); `SRC-EXT-002` [29 CFR 1910.1450](https://www.ecfr.gov/current/title-29/subtitle-B/chapter-XVII/part-1910/section-1910.1450) (U.S. laboratory chemical hygiene, prior-approval and unknown-byproduct duties where applicable); `SRC-EXT-003` [NIH biosafety/biosecurity policy](https://osp.od.nih.gov/policies/biosafety-and-biosecurity-policy/) (current high-risk life-science restrictions and NIH Guidelines/IBC framework); `SRC-EXT-004` [Federal Select Agent regulations](https://www.selectagents.gov/regulations/index.htm); `SRC-EXT-005` [IAEA GSR Part 3](https://www.iaea.org/publications/8930/radiation-protection-and-safety-of-radiation-sources-international-basic-safety-standards) (radiation-source safety requirements; adoption depends on jurisdiction); `SRC-EXT-006` [FDA GRAS framework](https://www.fda.gov/food/food-ingredients-packaging/generally-recognized-safe-gras) (food-use safety status cannot be inferred from composition or simulation); `SRC-EXT-007` [EPA TSCA new-chemical review](https://www.epa.gov/reviewing-new-chemicals-under-toxic-substances-control-act-tsca); `SRC-EXT-008` [HHS 45 CFR 46 overview](https://www.hhs.gov/ohrp/regulations-and-policy/regulations/45-cfr-46/index.html) (human-subject protections/IRB framework where applicable).

