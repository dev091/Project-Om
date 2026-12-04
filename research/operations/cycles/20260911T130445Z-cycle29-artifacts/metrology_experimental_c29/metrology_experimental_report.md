# Cycle 29 metrology verification — bounded digital experiment

## Decision

**`REJECT_CONTRACT_FREEZE_AND_PHASE_PROMOTION`; council runtime `NOT_RUNTIME_READY`; Mahesh `DIGITAL_ONLY`.**

The current one-mole water evaluator is accepted only as a narrow deterministic analytical/reference-ledger regression. It passed all Cycle 29 water and independent-arithmetic probes and regenerated the stored golden bytes exactly on two runs. The broader metrology contract is not freeze-ready: the Cycle 28 semantic validator accepted eight deliberately invalid/fail-open packages, the local snapshot cannot authenticate the supplied Git head or immutable external source bytes, uncertainty/coverage/covariance remain incomplete, the repository Vishnu engine is an always-reject scaffold, and the required repository gate is red because `fastapi` is unavailable. No physical sample, instrument, calibration, production, minimum-electricity, or upstream-energy result exists.

## Exact scope and identity

- `task_id`: `phase1-initial/metrology_verification::experimentalist`
- `team_id`: `metrology_verification`
- `role`: `experimentalist`
- `run_id`: `20260911T130445Z-metrology-experimental`
- `execution_reference`: `/root/metrology_experimental_c29`
- Supplied draft PR head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- Supplied main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Local Git identity: unavailable; `Project-Om` is not a Git worktree, so neither supplied SHA is locally authenticated.
- Execution: CPython `3.12.14`, `/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python`, Linux x86_64; runtime identity SHA-256 `631ea98cba010f7900bb330d0b728d852ed8e53a65be7b6d181267c87be867e4`.
- Boundary: digital/analytical only; no physical sample, device, HIL, instrument access, package install, service, calibration act, external mutation, or paid API.

## Measured digital experiment

The experiment executed **68 distinct digital cases** developed for Cycle 29 rather than copying Cycle 27/28 case counts:

| Mode | Cases | Expectation matched | Result |
|---|---:|---:|---|
| Positive | 8 | 8 | Pass |
| Negative | 45 | 45 | Pass |
| Metamorphic | 7 | 7 | Pass |
| Falsification | 8 | 0 | Eight fail-open defects exposed |
| **Total** | **68** | **60** | **Eight candidate-validator blockers** |

By target:

- Current Project-Om water evaluator/loader/CLI plus independent arithmetic: **31/31 expectations met**. This includes exact baseline arithmetic, direct-copy determinism, manifest key-order invariance, decimal-lexeme equivalence, excess-feedstock invariance, two exact CLI/golden replays, nonfinite/numeric-domain rejection, and recursive unit/state/phase/isotope/energy/source/reaction closure.
- Cycle 28 candidate semantic validator: **29/37 expectations met**. Its two positive, three metamorphic, and 24 ordinary rejection probes behaved as intended; all eight dedicated falsification cases were incorrectly accepted.

### Independently reconstructed quantities

Classification: **local analytical output**, not measurement and not solver/model output.

For `H2(g) + 0.5 O2(g) -> H2O(l)` at `298.15 K`, `1 bar`, extent `1 mol`:

- H atom residual: `0`
- O atom residual: `0`
- H2 input: `1 mol`
- O2 input: `0.5 mol`
- H2O endpoint: `1 mol`
- Total input mass using pinned conventional molar masses: `18.01528 g`
- H2O product mass: `18.0153 g`
- Conventional-molar-mass rounding residual: `+0.00002 g`
- System enthalpy change: `-285.830 kJ`
- Heat into surroundings under the pinned sign convention: `+285.830 kJ`
- Reported evaluated-reference interval: `±0.040 kJ mol-1`
- Arithmetic regression tolerance: `0.000001 kJ mol-1`; reference-interval/tolerance ratio: `40000`
- Isotope composition: `UNRESOLVED`
- Minimum electricity: `null`
- Upstream energy: `null`

The mass residual is a consequence of separately rounded conventional formula molar masses and is within the pinned `0.0001 g` arithmetic tolerance. The enthalpy regression tolerance is not an uncertainty, acceptance interval, or guard band.

### Exact golden determinism

The CLI ran twice. Both runs exited `0`, emitted no stderr, and produced stdout SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`, exactly matching the stored golden bytes. Manifest key-order permutation preserved the same canonical result. Equivalent decimal lexemes preserved physical quantities but correctly changed the manifest digest because the input bytes/lexemes changed.

### Negative coverage that passed

The repository evaluator rejected non-string input, `NaN`, `Infinity`, negative and out-of-domain inventories, excessive decimal exponent, non-one-mole target, insufficient H2/O2, unknown keys/units, altered temperature/phase/isotope/device/energy, enthalpy-sign tampering, stoichiometric coefficient tampering, altered uncertainty coverage, and removal of declared energy unknowns.

The Cycle 28 validator correctly rejected unit/result-class mismatch, invalid sign/isotope/nonfinite value, missing or mismatched source digest, malformed Git/tool/runtime/evaluator/dependency binding, analytical records carrying instrument identity, missing reproducibility, incomplete uncertainty budget, invalid coverage or expanded uncertainty, absent conformity decision rule, unresolved unknowns combined with `CONFORMING`, unsupported energy with no supporting records, rejected Vishnu, out-of-profile physical approval, and asymmetric/indefinite covariance.

## Eight fail-open findings in the Cycle 28 validator

Each case expected `REJECT` but observed `ACCEPT`:

1. `C28-F01` — a record retains unresolved unknowns and `NOT_EVALUATED` while package `contract_freeze=PASS`.
2. `C28-F02` — `physical_device_present=true` is accepted under an analytical profile with `mahesh=DIGITAL_ONLY`.
3. `C28-F03` — bogus supporting-record IDs permit nonfinite strings (`NaN`, `Infinity`) for minimum electricity/upstream energy; record linkage and energy numeric validation are absent.
4. `C28-F04` — malformed source URL accepted.
5. `C28-F05` — unknown source class accepted.
6. `C28-F06` — provenance command `[null]` accepted because command members are not typed.
7. `C28-F07` — a complete uncertainty declaration with a `0.04 kJ` budget component but `9 kJ` combined standard uncertainty is accepted; only `U = k*u` is checked, not recomputation from components/sensitivities/covariance.
8. `C28-F08` — a `primary_measurement` with incomplete instrument/sample dictionaries, a string instead of a calibration-chain list, and empty repeatability evidence is accepted.

These are candidate/harness defects, not failures of the current closed water evaluator. They independently corroborate and sharpen Cycle 28's own schema-gap warnings. Any one blocks contract freeze; the unknown, physical/energy, uncertainty, and measurement-identity cases are especially material.

## Result-class separation

| Class | Present? | Exact disposition |
|---|---|---|
| Evaluated reference | Yes | NIST SRD 69 values transcribed in the repository manifest; no local measurement |
| Historical measured data | Yes | 1931 NBS calorimetry cited for sign/phase/scale only; not a local replication |
| Local analytical output | Yes | Fraction/Decimal atom, mass, enthalpy, uncertainty-separation checks above |
| Model/simulation output | No | No kinetic, quantum, dynamic, or bounded process model executed |
| Physical-sample output | No | `null`; no sample, instrument, batch, custody, calibration, or repeatability evidence |

Deterministic software reruns are computational reproducibility evidence, not measurement repeatability. A source's historical measured value is not a current Project Om sample result.

## Council runtime readiness

The stored execution state contains `13` teams, `104` logical agents, and `104` queued tasks, with `0` running, `0` completed, and `0` failed. `continuous_runtime_verified=false`; the file explicitly says its basis is recorded events without heartbeat or uptime verification. Therefore definitions and a queue do not establish active workers or runtime readiness.

In this environment `pydantic 2.13.5` and `PyYAML 6.0.3` import, but `fastapi` and `jsonschema` do not. Missing `fastapi` blocks the council API startup test; missing `jsonschema` blocks independent Draft 2020-12 schema meta-validation. No package was installed.

The repository Vishnu engine returned `passed=false` with `Verification rules are not yet implemented.` The Mahesh engine returned `ALLOW_SIMULATION` and explicitly disables physical execution. Thus:

- Vishnu: `REJECT`
- Mahesh: `DIGITAL_ONLY`
- Contract freeze: `REJECT`
- Phase 1 promotion: `REJECT`
- Physical progression/calibration/certification: not authorized and not claimed

## Tests and repository gate

Required gate was executed **once** for this logical run:

```text
cd Project-Om
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -p 'test_*.py' -v
```

Exact outcome: exit `1`; `Ran 80 tests in 0.228s`; `FAILED (errors=1)`. Seventy-nine tests reported `ok`; `test_council_startup` failed at import with `ModuleNotFoundError: No module named 'fastapi'`. Stdout was empty (SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`); stderr SHA-256 was `31538f47a54842a28674e522737256d9464af5d66b5b6290c914cec2b30036e9`.

Relevant evaluator and validator testing was performed directly by `experimental_metrology_harness.py`; the prior Cycle 28 harness main was not invoked, avoiding a second repository-gate execution. Two water CLI invocations were deliberate metamorphic exact-determinism probes.

## Current first-water-benchmark acceptance

The decision has three separate levels:

1. **Narrow analytical ledger regression: PASS.** Exact arithmetic, closed water manifest behavior, and golden determinism are demonstrated for the bound local bytes.
2. **Metrology contract freeze: REJECT.** Cycle 27's 23-criterion matrix remains `6 PASS / 6 PARTIAL / 8 FAIL / 3 NOT_APPLICABLE`, and Cycle 29 exposes eight fail-open paths in the proposed semantic validator.
3. **Phase/runtime/physical acceptance: REJECT.** Required repository gate is red, council workers are not evidenced as running, exact Git/source-byte closure is absent, uncertainty-aware conformity is unavailable, and no physical process or sample exists.

## Assumptions, contradictions, dissent, and falsifiers

Stable assumptions are the exact one-mole endpoint, existing H2/O2 feedstock, reference state, conventional molar masses, unresolved isotopes, and no bounded process-energy model. Conversion, yield, rate, purity, apparatus efficiency, heat recovery, minimum electricity, and upstream energy are not inferred.

Preserved dissent: byte-identical golden output is sufficient for a narrow software regression, but not for source immutability, complete metrological reproducibility, conformity, runtime readiness, or physical production. Physical calibration/sample fields should remain null for analytical records, but must be complete and structurally enforced for any measured record.

Falsifiers:

- Reject arithmetic if an independent path changes either atom residual or any stated mass/enthalpy/sign quantity.
- Reject reproducibility if exact bound manifest/evaluator/dependency/runtime identities do not regenerate the stored bytes.
- Reject conformity/freeze when unknowns remain unresolved, covariance is material but absent, or uncertainty and the predeclared decision rule/guard band are incomplete.
- Reject source binding if content hashes cannot be verified against retrieved bytes.
- Reject any physical, calibration, or energy claim without a bounded process/sample/instrument record and an explicit Mahesh-approved progression.

## Highest-value repair before another freeze attempt

Unify the JSON Schema and semantic validator into one pinned, executable acceptance path; enforce record-specific schemas, URL/source enums, command item types, linked resource records with finite units, uncertainty recomputation including covariance, and package-gate conditions tying any unresolved unknown or `NOT_EVALUATED` record to `contract_freeze != PASS`. Then provision the declared dependencies in a controlled environment, archive and hash authoritative source bytes, bind an authenticated Git head plus evaluator/dependency/runtime identities, and rerun the direct harness and one required full gate.

