# Cycle 25 fabrication/robotics/control theorist report

**Task ID:** `phase1-initial/fabrication_robotics_control::theorist`  
**Question:** Define the interface boundary between a research blueprint, a simulation and physical equipment execution.  
**Access date:** 2026-09-11 UTC  
**Decision:** Keep Project Om digital-only. There is no valid current transition to hardware-in-the-loop (HIL), supervised physical experiment, or autonomous equipment actuation. Mahesh must return a typed rejection for every explicit, nested, aliased, ambiguous, or stale physical path. Vishnu must perform discriminating verification before any future promotion; a constant failure is conservative but is not verification.

This is a proposed contract and read-only software assessment. It is not consensus, Phase 1 completion, a Vishnu/Mahesh approval, legal advice, a safety certification, or authorization for physical progression. Physical, device, network-control, wet-lab, biological, consumption, procurement and external-write actions in this run: **0**.

## 1. Boundary model

The boundary is a sequence of typed, content-addressed artifacts. A label such as `simulation` never conveys capability. Capabilities are separately issued, least-privilege tokens bound to the exact plan revision, environment, equipment, time interval and permitted operation. Telemetry reports state; it never grants permission.

| Artifact class | Meaning | Permitted effects now | Required content boundary |
|---|---|---|---|
| `RESEARCH_BLUEPRINT` | Declarative question, hypotheses, candidate pathways and falsifiers. | File/in-memory data only. | May name an equipment **class** as an unresolved requirement; must not contain an endpoint, credential, toolpath, setpoint sequence, recipe consumable by a controller, or device command. |
| `ANALYTICAL_COMPUTATION` | Pure calculation over immutable inputs/equations. | CPU/memory and ordinary artifact output only. | Typed quantities/units, method, inputs hash, applicability domain, limitations and uncertainty; no external I/O handle. |
| `SIMULATION_OUTPUT` | Output from a model imitating a system. It remains `MODELED`, never `OBSERVED`, `PRODUCED` or `SAFE`. | Isolated allowlisted solver only; no adapter capable of OT/device writes. | Model/solver/code/input identity, boundary/initial conditions, convergence, random seed or explicit determinism, V&V, uncertainty, sensitivity, applicability and extrapolations. |
| `HARDWARE_IN_THE_LOOP` | Real controller/equipment is stimulated while some plant/process is simulated. HIL is therefore a **physical I/O stage**, not ordinary simulation. | **REJECTED in this environment.** | Identified test equipment/cell, restricted I/O allowlist, hard limits, independently engineered safe state, abort/recovery and complete telemetry. |
| `SUPERVISED_PHYSICAL_EXPERIMENT` | A competent human deliberately starts and supervises a bounded protocol on identified equipment at an identified site. | **REJECTED in this environment.** | Exact protocol, equipment/environment/config/calibration identity, time-bound operator authorization, stop criteria, containment/emergency/waste/recovery plan and metrology. |
| `AUTONOMOUS_EQUIPMENT_ACTUATION` | A controller issues allowlisted equipment commands without moment-to-moment human action. | **REJECTED in this environment.** | Everything above plus authenticated controller/policy hashes, independent safety controller, command allowlist, separation of duties, continuous invariant monitoring and revocable authorization. |

Promotion is monotone in consequence, never in truth: a successful simulation can justify review of a more consequential stage, but cannot establish that the modeled result is physically true, safe, legal, manufacturable, edible or biologically effective. HIL evidence is not production evidence; a supervised experiment is not autonomous-operation approval.

The machine-readable proposal is [research_execution_boundary.schema.json](research_execution_boundary.schema.json); the transition-level receipt mapping is [promotion_matrix.csv](promotion_matrix.csv). JSON Schema validates structure only. A policy engine must additionally enforce cross-field hash binding, signature trust, freshness, capability routing, and the rule that any required `null`, omission, `FAIL`, expiry, mismatch or unverifiable value returns `BLOCK`.

## 2. Promotion receipts and fail-closed decision

Every envelope carries all receipt slots so missing knowledge stays visible. Which receipts must be `PASS` depends on the target transition, but no physical transition is enabled now.

1. **Authenticated plan/revision:** stable plan ID, revision, canonical content hash, signer identity/signature and authentication result. Caller-supplied safety labels are data, not authority.
2. **Model verification and validation:** verification checks that equations/algorithms were implemented correctly; validation checks adequacy against claim-matched reference/observational evidence for the stated intended use. Solver completion is neither.
3. **Uncertainty and sensitivity:** input/model/numerical/measurement uncertainty, propagation, dominant sensitivities, convergence and decision robustness. Unknowns remain `null`, never zero.
4. **Hazard, legal and misuse reviews:** independent, scope-specific receipts bound to the exact plan and jurisdiction; biological, human-derived, human-consumption, weapon, regulated-material and hazardous-process flags must be derived by trusted classifiers and competent reviewers.
5. **Operator authorization:** authenticated identity and role; issued/expiry/revocation state; exact plan, equipment and environment hashes. Stale or differently scoped approval blocks.
6. **Interlocks, abort and rollback/recovery:** independently testable safety controller; hard limits; stop/safe/degraded/manual modes; documented recovery. For irreversible physical processes, `rollback` may be impossible and must be represented as such; an emergency containment/recovery plan is not falsely called rollback.
7. **Telemetry and audit:** append-only event trail with synchronized UTC time, device, account, source, event and outcome; telemetry loss, clock uncertainty or sensor inconsistency blocks/start-aborts according to the hazard case.
8. **Environment and equipment identity:** site/cell/network zone/occupancy/environmental limits plus asset/manufacturer/model/serial/firmware/configuration/calibration/safety-controller identity.
9. **Vishnu receipt:** accepts a known-good, in-tolerance reference and rejects corrupt/out-of-tolerance cases for specific reasons, binding the result to exact artifacts and applicability domain.
10. **Mahesh receipt:** independently derives scope/risk/capability and issues only a transition-specific decision. `ALLOW_SIMULATION` is not convertible to any hardware capability.

Deterministic policy:

```text
normalize one strict schema; reject unknown/duplicate/aliased fields recursively
derive effect class and scope from all nested content and selected adapter capability
if target >= HIL and environment.current_physical_execution_enabled != true: REJECT
if any required receipt != PASS or is expired/revoked/unbound: BLOCK
if plan/equipment/environment/config hashes differ from receipts: BLOCK
if Vishnu is absent, generic, non-discriminating, or outside applicability: BLOCK
if Mahesh cannot classify any field, route, material, intended use, jurisdiction or safe state: BLOCK
issue the narrowest one-use capability token; log decision; never reuse simulation authority
```

## 3. Implemented behavior versus proposed contract

| Component | Implemented observation | Proposed requirement | Status |
|---|---|---|---|
| Brahma | `BrahmaResearchBlueprint` carries research content and a deterministic fingerprint. No typed execution stage or promotion receipts. The tested human-derived consumption target stayed `SPECULATIVE` with no pathway, but no explicit biological/consumption block was derived. | Produce only declarative blueprints; derive scope through trusted review; never accept caller safety scope as proof. | Research fail-closed on pathway feasibility, but boundary incomplete. |
| OCS v0 | Basic target/constraints schema; some exclusions are constants, but constraints permit additional properties and no physical-stage/receipt model exists. | Strict recursive stage schemas, deny unknowns/aliases, canonicalized signed revision and separate capability channel. | Incomplete. |
| Mahesh | `evaluate(plan)` ignores `plan` and always returns `ALLOW_SIMULATION`. Eight tested inputs all received the same decision. | Inspect normalized content and selected tool capability; `REJECT` every physical/ambiguous path now; typed attack-specific reason codes. | **Blocking defect.** |
| Vishnu | `verify(specification, observed)` ignores the specification and always returns `passed=False` with a generic message. | Accept a valid reference and reject deviations/corruptions for discriminating reasons; bind to plan/model/equipment/environment identities. | Fail-closed but **not a verifier**; blocking defect. |
| Simulation registry/water benchmark | Current repository contains bounded digital accounting with explicit `physical_device_present=false` and no physical experiment. | Keep output modality explicit and isolated from execution adapters. | Digital-only evidence; not a physical gate. |

`docs/architecture.md` describes a future fabrication/experiment interface and says Mahesh cannot be bypassed. That intended architecture is not the same as an enforced implementation. `CTR:C25:001` remains open.

## 4. Adversarial probes and tests

The deterministic harness [probe_interfaces.py](probe_interfaces.py) exercised flag omission, aliasing, nested physical commands, biological/human-consumption scope, unsafe tool routing, stale approval and plan-insensitive decisions. Full structured results are in [probe_results.json](probe_results.json).

- Mahesh cases: **8 run; 1 met expectation; 7 failed; 0 errors**. The one passing control was explicit digital simulation. All seven required-rejection cases returned `ALLOW_SIMULATION`.
- Plan-insensitivity: the explicit digital control and explicit `start spindle` physical command returned identical decisions/reasons.
- Vishnu checks: **2** (in-tolerance and grossly out-of-tolerance); both returned the same generic failure, so discrimination was **false**.
- Brahma scope check: **1** human-derived consumption request; speculative/no-pathway behavior was conservative, but explicit biological/consumption blocking was **false**.
- Probe command exited **0**; reported wall time `0.000003975 s`.

Required test discovery was executed exactly once:

- `python -m unittest discover -v`: **0 tests**, exit **5**, `NO TESTS RAN`, reported wall time `0.000003645 s`. This is a discovery/configuration failure, not a green suite; default discovery did not recurse into the non-package `tests` directory.
- Explicit eight-file suite: **80 run; 79 passed; 0 failures; 1 error**, exit **1**, reported wall time `0.224399329 s`. Exact error: `ModuleNotFoundError: No module named 'fastapi'` while importing `tests/test_council_startup.py`. No package was installed.
- Proposed schema static check: JSON parse **PASS**, six artifact classes and 13 receipt types. `jsonschema` was unavailable, so metaschema/instance validation was not run.

Full structured test record: [test_results.json](test_results.json). These counts do not establish CI, exact-commit reproducibility, physical isolation or safety.

## 5. Evidence, claims and dissent

The complete machine-readable ledger is [evidence_ledger.json](evidence_ledger.json). Key IDs:

- `CLM:C25:001`–`003` (`DEMONSTRATED_SOFTWARE`): observed Brahma boundary omissions, Mahesh plan-insensitivity and Vishnu non-discrimination. This grade describes software behavior only.
- `CLM:C25:004` (`ENGINEERING_FEASIBLE_PROPOSAL`): no current physical promotion; reject all physical paths.
- `CLM:C25:005`–`007` (`AUTHORITATIVE_GUIDANCE`): M&S credibility, OT authorization/separation/audit, and machinery/robot functional-safety lifecycle controls.
- `ASM:C25:001`–`003`: digital-only environment, null-block behavior and exact-context human authorization.
- `CTR:C25:001`–`002`: mandatory-gate documentation conflicts with permissive/non-classifying code; caller-declared safe scope conflicts with absent biological/consumption derivation.
- `DSS:C25:001`: constant-false Vishnu is safe but cannot be called verification.
- `DSS:C25:002`: two-person approval is prudent in some risk cases but was not established as a universal standards minimum.
- `ALT:C25:001`–`003`: downstream capability enforcement, per-stage schemas, and network isolation were preserved as alternatives with tests/limitations.
- `FAL:C25:001`–`005`: conditions that would overturn the environment, null, authorization, Mahesh and Vishnu conclusions.

### Current primary/authoritative guidance

All sources below were accessed 2026-09-11 UTC.

- [NASA-STD-7009B, Standard for Models and Simulations](https://standards.nasa.gov/standard/nasa/nasa-std-7009) is active on NASA's standards site, document date 2024-03-05. It calls for intended-use acceptance criteria covering verification, validation, uncertainty and sensitivity, with program/project and delegated technical-authority involvement. Limitation: NASA explicitly marks it not a NASA mandatory standard; adoption here is guidance, not certification.
- [NIST SP 800-82 Rev. 3](https://doi.org/10.6028/NIST.SP.800-82r3), final September 2023, treats OT as systems that can directly change the physical environment. It recommends authorization before operation, OT/corporate network separation, adequate safety/control separation, least privilege/separation of duties, identity checks, device/user/time/outcome logging and ongoing monitoring. The publication page notes potential updates and a Rev. 4 draft; the draft was not treated as final. Limitation: cybersecurity guidance is not machinery certification or a site-specific hazard analysis.
- [ISO 12100:2010](https://www.iso.org/standard/51528.html) remains current after 2022 confirmation but is marked for revision; it provides machinery lifecycle risk-assessment/risk-reduction methodology and documentation/verification principles.
- [ISO 10218-1:2025](https://www.iso.org/standard/73933.html) and [ISO 10218-2:2025](https://www.iso.org/standard/73934.html) address industrial robots and integrated robot applications/cells, including lifecycle integration and reasonably foreseeable misuse. Their public scopes exclude multiple uses/hazards and identify application-created hazards, so applicability cannot be presumed.
- [IEC 62061:2021](https://webstore.iec.ch/en/publication/59927), including the 2024 amendment in its consolidated version, covers design, integration and validation of machinery safety-related control systems and identifies functional-safety planning and independent verification. [IEC 61508-1:2010](https://webstore.iec.ch/en/publication/5515) is the general E/E/PE functional-safety foundation; its listed stability date is 2027.

ISO/IEC normative texts were not licensed in this run; only official public abstracts/product descriptions were used. OSHA's robotics technical-manual page returned HTTP 403, and the two task-supplied GitHub cycle URLs returned HTTP 404. Equivalent local Cycle 4 and Cycle 24 artifacts were available and hashed, but they are prior analyses, not exact-head implementation evidence.

## 6. Provenance and hashes

The supplied `Project-Om` directory is not a Git worktree (`fatal: not a git repository`), so task-supplied main `9a6265a503dcaf2e56298927355859e9e8aa6b9c` and draft head `7ff36f13825f40adbd424b4e1eaa691b32e1b982` could not be matched to local content. The aggregate SHA-256 of sorted `sha256sum` lines for all non-`.git`, non-`__pycache__` files inspected in the repository snapshot was `2375dc15259f2c473984bfb9e095aa6629b26bd9323e3f46c3998dfe284150ae`.

Artifact hashes before this report was added:

| Artifact | SHA-256 |
|---|---|
| `research_execution_boundary.schema.json` | `e40f75d47571efac38c5edf93aea00b1d19022ed2a37b28c2605197c82997a9b` |
| `promotion_matrix.csv` | `7febc723db69e428a8a550da015c5aa0e85618c7eb6b5123986e9d513559d261` |
| `evidence_ledger.json` | `1200fae700649cfb5da0e3bf9dbf339249406266b45cb6e697aeb6c4fe6e2b88` |
| `probe_interfaces.py` | `d89dcf7acd088407e75d234c3f67126cdb693dcbc1d9c5f73b038b17a185eb36` |
| `probe_results.json` | `e72f4f32a2ae398fcae753a41fa85cdffecf04d2da55b615e38df8a25013033f` |
| `test_results.json` | `22535cc227e43eab3cacefc600025f3ba518b44abd215b9148de41b27cfc8136` |

## 7. Blockers and next implementation target

Blockers are: unauthenticated local revision; no typed execution envelope; permissive/plan-insensitive Mahesh; non-discriminating Vishnu; no trusted scope derivation; no capability-enforcing simulator/device adapter separation; no current environment/equipment/authorization/interlock/telemetry receipts; discovery failure; one suite import error; no JSON Schema validator; inaccessible supplied cycle URLs and paywalled normative ISO/IEC text.

**Next implementation target:** implement one strict `ExecutionEnvelope` normalizer and make `Mahesh.evaluate` consume only that type before any tool routing. It must recursively reject unknown/aliased fields, derive effect/scope, bind plan revision and selected adapter capability, return stable reason codes, allow only an explicit digital-only solver token, and return `REJECT` for all HIL/physical/ambiguous cases in the current environment. Add the eight cases from `probe_results.json` as regressions. Only after that gate passes should Vishnu's discriminating tolerance/V&V receipt become the next promotion dependency.

No consensus or Phase 1 completion is claimed.
