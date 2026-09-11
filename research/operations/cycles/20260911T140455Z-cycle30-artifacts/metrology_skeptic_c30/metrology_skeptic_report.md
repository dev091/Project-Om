# Cycle 30 metrology skeptic red-team report

## Identity and fail-closed decision

- `team_id`: `metrology_verification`
- `role`: `skeptic_red_team`
- `task_id`: `phase1-initial/metrology_verification::skeptic_red_team`
- `run_id`: `20260911T140455Z-metrology-skeptic`
- runtime: CPython `3.12.14`, `/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python`, `Linux-6.18.35-x86_64-with-glibc2.39`
- supplied PR head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- supplied main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- local Git authentication: **FAILED**; `git rev-parse HEAD` exited `128` with `fatal: not a git repository (or any of the parent directories): .git`

**Decision: `REJECT_PHASE1_PROMOTION`; `VISHNU_REJECT`; `MAHESH_DIGITAL_ONLY`.** The PR-head water evaluator passes as a narrow, deterministic analytical reference ledger. It does not satisfy benchmark-freeze metrology requirements. The detached Cycle-28 candidate validator is fail-open on 18 of 26 expected-reject cases, including all eight decisive Cycle-29 failures and ten new semantic failures. Authoritative lifecycle evidence and direct task context demonstrate three bounded Cycle-30 specialist executions; continuous Council runtime readiness remains unestablished. Zero physical, HIL, device, sample, calibration, or external-system actions occurred.

## Measured readiness versus configuration

| Evidence state | Identity | Observed counts/status | Interpretation |
|---|---|---|---|
| Static local/main export | `Project-Om/research/operations/execution-state.json` in the unauthenticated local export | 104 queued, 0 completed, 0 failed, 0 running; 0 execution events; `continuous_runtime_verified=false` | Preserved harness observation, but stale/non-authoritative for current lifecycle status |
| Authoritative pre-cycle operations state | ops head `9faaf28f901643c86fab5f4c372768c3c03f9339`; execution-state blob `ee77e2db1a505409688599a5ac82306a52447fd7` | 84 completed, 17 queued, 3 failed, 0 running | Durable pre-Cycle-30 lifecycle evidence supplied by the orchestrator |
| Authoritative Cycle-30 lifecycle start | commit `b332556fbb982f1532a84ff46bc70ffb903ed43a`; state blob `87aff1004b126afcc1af2d031ba7a67ff1503979` | 84 completed, 14 queued, 3 failed, 3 running | Demonstrates recorded starts for three bounded tasks, not uptime or a continuously live fleet |
| Direct task-runtime context | `/root/fabrication_synth_c30`, `/root/metrology_lit_c30`, `/root/metrology_skeptic_c30` | Three exact Cycle-30 runtime references | Demonstrates session-scoped specialist execution only |
| Council topology | static definitions | 13 teams, 104 logical agents | Configuration present; not 104 running processes |
| API/startup gate | dependencies declared | full gate import error: `No module named 'fastapi'` | This runtime's environment gate not green |
| Vishnu | required reproducibility/uncertainty/consistency review | invoked scaffold returned `passed=false`; rules unimplemented | `REJECT` |
| Mahesh | required safety/governance gate | invoked scaffold returned `ALLOW_SIMULATION` only | `DIGITAL_ONLY`; physical progression rejected |

The authoritative lifecycle state supersedes the static local export for current task counts without erasing what the harness actually read. A definition, queue entry, recorded bounded start, or enabled schedule is not continuous readiness. Evidence supports `BOUNDED_TASK_EXECUTION_OBSERVED / CONTINUOUS_READINESS_NOT_ESTABLISHED`; continuous status still requires durable heartbeats or successive scheduler-triggered results and visible failures.

## Water benchmark acceptance

The valid positive control reproduced:

- H and O atom residuals: `0`, `0`
- input mass: `18.01528 g`
- water mass: `18.0153 g`
- rounding residual: `0.00002 g`
- system enthalpy: `-285.830 kJ`
- heat into surroundings: `+285.830 kJ`
- minimum electricity and upstream energy: `null`
- isotope status: `UNRESOLVED`

The current evaluator serialization was byte-identical to the stored golden, SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`. Root-key reordering produced an exactly equal result. Unknown claim/source linkage and non-finite input mutations rejected as expected.

This is demonstrated software/analytical behavior, not a model prediction or measurement. The freeze oracle correctly rejected promotion because:

1. external source URLs and values are pinned, but retrieved authoritative source bytes and their hashes are absent;
2. the acceptance payload lacks exact Git, evaluator, dependency-lock, and runtime binding;
3. the reported `±0.040 kJ/mol` interval has unknown coverage semantics, covariance is unresolved, and no predeclared conformity rule/guard band exists.

The `0.000001 kJ` arithmetic tolerance is 40,000 times smaller than the reported reference interval and must not be presented as physical uncertainty. Calibration, sample, batch, and repeatability are correctly inapplicable to this analytical ledger; their absence would become a blocker only if a physical measurement were claimed.

## Adversarial results

The final harness executed **30 cases**:

| Expected | Observed | Count |
|---|---|---:|
| ACCEPT | ACCEPT | 4 |
| ACCEPT | REJECT | 0 |
| REJECT | REJECT | 8 |
| REJECT | ACCEPT | **18 unsafe accepts** |

All eight Cycle-29 failures were independently reproduced against the unchanged Cycle-28 harness (`C28-F01` through `C28-F08`, mapped to `C30-C28-R01` through `R08`). This is consistent with the immutable prior Cycle-29 evidence at <https://github.com/dev091/Project-Om/blob/49595742b2fa45dd9f18e4d9eff3f874c0328355/research/operations/cycles/20260911T130445Z-fabrication-literature-repro-metrology-cycle.md>.

The ten new unsafe accepts were:

- `C30-C28-F09`: empty claim identity accepted;
- `C30-C28-F10`: invalid retrieval timestamp accepted;
- `C30-C28-F11`: dimensionally invalid covariance unit accepted;
- `C30-C28-F12`: combined uncertainty inconsistent with sensitivity-weighted component accepted;
- `C30-C28-F13`: value outside acceptance interval labeled `CONFORMING` accepted;
- `C30-C28-F14`: syntactic method-input digest accepted without method-input bytes;
- `C30-C28-F15`: declared evaluator digest accepted despite mismatch with actual evaluator bytes;
- `C30-C28-F16`: self-declared Vishnu PASS accepted despite actual Vishnu `passed=false`;
- `C30-C28-F17`: invented Mahesh gate value accepted;
- `C30-C28-F18`: calibration certificate digest accepted without certificate bytes.

The complete stable case definitions and explicit oracles are in `adversarial_manifest.json`; per-case exceptions, predicates, actual gate outputs, and unsafe-accept IDs are in the result JSON.

## Reproduction and repository gates

Final-revision harness command:

```text
PYTHONDONTWRITEBYTECODE=1 python cycle30/metrology_skeptic_c30/metrology_adversarial_harness.py --project-root Project-Om --cycle28-harness cycle28/metrology_compute_c28/metrology_acceptance_harness.py --manifest cycle30/metrology_skeptic_c30/adversarial_manifest.json --output /dev/stdout
```

Final full-output execution: exit `0`, 30 cases. A second final-revision replay used the same command with `| sha256sum`: exit `0`, SHA-256 `a2cbc8f652e3fd2740a4507c87cfcd6858037bbbeef93addb75694da371dd84f`, exactly matching both preserved result files. During development, an additional successful replay's tool-side capture was truncated; it was excluded from the deterministic pair. Results JSON parse and byte comparison passed.

The one owned full repository gate was run exactly once from `Project-Om`:

```text
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -p 'test_*.py' -v
```

Observed: exit `1`; `Ran 80 tests in 0.248s`; **79 passed test methods and 1 discovery/import error**; `FAILED (errors=1)`. The sole error was `test_council_startup` failing to import because `ModuleNotFoundError: No module named 'fastapi'`. `fastapi>=0.115,<1.0` is declared in `requirements.txt`, so this establishes a dependency blocker in this runtime, not necessarily a source defect. No package was installed.

## Assumptions, dissent, alternatives, and falsifiers

- Assumption: the supplied PR/main SHAs identify the export. Without `.git`, this is not locally authenticated.
- Assumption: Cycle-28 `validate_package` is evaluated as a candidate acceptance validator, not asserted to be wired into the PR-head production path.
- Dissent: the 18 failures do **not** show that the strict PR-head water evaluator accepts the same mutations. They show that the detached candidate contract cannot safely authorize freeze/promotion.
- Alternative hypothesis: missing `fastapi` is environment drift only. Falsifier: run the same snapshot in its pinned supported dependency environment and obtain all 80 green without changing source.
- Alternative hypothesis: the three bounded starts are part of a continuously healthy scheduled Council runtime. Falsifier: produce the scheduler identity plus successive scheduler-triggered start/result records, timestamps, returned outputs, heartbeat/uptime evidence, and visible failures bound to the authoritative state revisions.
- Promotion falsifier: after repair, all 18 expected-reject cases must reject while the four positive/metamorphic controls still accept; authoritative source bytes, method inputs, evaluator/dependency/runtime bytes, and calibration certificates must be digest-verified; uncertainty must be recomputed including sensitivity and covariance; decision status must be derived from the acceptance interval; and actual Vishnu/Mahesh receipts must be bound rather than self-declared.

## Boundary and next gate

Observed: software execution and analytical decimal/fraction accounting. Not observed: physical sample, instrument response, calibration chain, experimental repeatability, HIL, kinetic/quantum/process simulation, yield, purity, practical energy, or matter creation.

Highest-value next gate: implement a production measurement-verification package that binds authoritative source bytes and actual runtime artifacts, recomputes the uncertainty budget/covariance, derives conformity from a predeclared rule, authenticates sample/calibration identities where applicable, and consumes actual Vishnu/Mahesh results. Then rerun this fixed adversarial manifest and the full repository suite in the pinned dependency environment.
