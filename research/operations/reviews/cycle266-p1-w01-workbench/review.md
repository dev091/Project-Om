# Cycle 266 P1-W01 — independent PR #2 workbench review

- **Verdict:** **REJECT**
- **Specialist:** `ai_for_science::reproducibility_reviewer`
- **Runtime:** `/root/cycle266_p1w01_workbench_audit`
- **Review completed:** 2026-09-20T23:13:25Z
- **Target:** Draft PR #2, exact head `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- **Target tree:** `86fb08597d4aa22a8e6852ae58d944cfcb9dc46a`
- **Base:** `main` at `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- **Review scope:** read-only software-quality and reproducibility evaluation; no PR #2 source changes

The initial broader invocation was stopped by a platform policy filter before any task-scoped execution, tests, artifact, or verdict. The single narrower retry used only repository-declared unit tests and benign local fixtures. That invocation failure is retained in `start.json`; it is not counted as a scientific review.

## Provenance and prior learning

The review read the current main execution plan/status/council contract, PR #2's actual `AGENTS.md`, workbench and self-improvement skills, the operations lifecycle README, PR #2 changed files/commits/reviews/CI, Cycle 265's accepted bounded source/run-trust checkpoint, and prior P1-W01 lessons including Cycles 44, 107–110, 159–160 and 256. Cycle 265 PR #229 was not assumed present in PR #2.

Selected exact PR #2 blobs independently checked:

- `src/council/self_improvement.py`: `7ffb6ebc…`
- `src/council/improvement_ledger.py`: `af19a7e…`
- `src/council/workbench.py`: `343aa0d…`
- `src/council/repository_trust.py`: `01e7c24…`
- `examples/run_workbench.py`: `220fc688…`
- `examples/self_improvement_cycle.py`: `fdbb5d78…`
- `tests/test_self_improvement.py`: `7551a0e…`
- `tests/test_workbench.py`: `7ba8ffa…`

A local checkout was reconstructed from repository-read target blobs. `git write-tree` exactly matched `86fb08597d4aa22a8e6852ae58d944cfcb9dc46a`. Because the remote PR commit object was not in the local git store, local Git-dependent tests used synthetic commit `1dcb69752af718eaec70f3106f2af662c7548064` over that exact tree. This synthetic commit is only a local test carrier and is not asserted to equal the PR head.

## Exact execution evidence

Current CI [run 34685642419](https://github.com/dev091/Project-Om/actions/runs/34685642419), job `103532045140`, checked out GitHub merge commit `e6205901e21d819b1b92e25ecbc2e4ddfdfe7634` combining the exact PR head and base. CPython 3.12.14 compiled the modules and ran **139/139 tests PASS** in 5.222 s. The run uploaded **zero artifacts**. PR #2 has zero submitted reviews.

The independently replayed relevant suite was:

`python -m unittest tests.test_self_improvement tests.test_improvement_integration tests.test_repository_trust tests.test_workbench -q`

Result: **98/98 PASS** in 3.850 s:

- self-improvement: 47/47
- integration: 5/5
- repository trust: 6/6
- workbench: 40/40

Positive controls passed for duplicate IDs/inputs, reorder-only validation reuse, NaN/infinity and invalid values, per-case regression, aggregate masking, timeout/inherited-pipe cleanup, output limits, retained failures/checkpoints, ledger tamper/truncation checks, replay determinism, no forced one-percent gain, baseline preservation, and no production auto-promotion.

## Blocking benign reproductions

### F1 — case-level validation reuse is accepted (HIGH)

A first repository-authenticated run consumed the canonical 30 validation inputs 20…49. A second run declared the first digest as used but shifted the window to inputs 21…50. It reused **29/30** inputs, received a different whole-set digest, and was accepted with `validation_consumed=true` and `decision=development_candidate_only`.

- first digest: `5a59b3e8311912f46983aca5e8a0247ca1f658c587e17b5bc6769ed13b8529d2`
- second digest: `8b621b52c296730c2d0a6044521a374f42f3a722d18c1b99b019d4b8e5ae99b5`
- source and repository evidence identity flags: both true

The implementation prevents only exact whole-set reuse. It does not enforce a repository-owned train/development/validation/holdout allocation or case-level non-reuse.

### F2 — the canonical wrapper forks learning history (HIGH)

Three successful `examples.run_workbench` executions used fresh output directories. All consumed the same validation digest and measured the same relative error reduction, `0.9844323662347033`. Each emitted a new ledger at sequence 1 with the all-zero previous head and returned `development_candidate_only`.

The low-level ledger detects truncation/forking only when a durable ledger and expected head are supplied. The canonical wrapper creates its ledger inside each fresh output directory and supplies the empty head itself, so cross-run continuity and validation reuse are bypassed.

### F3 — declared configuration can diverge from the live callable (HIGH)

A repository-bound `functools.partial(euler, steps=8)` was authenticated. Mutating the live partial's keyword to `steps=800` left `repository_authenticated=true` and the declared config digest unchanged, while the same prediction changed from `0.5359618307374574` to `0.5486881056045003`.

The receipt binds the declared configuration, not an immutable callable/configuration object actually executed.

### F4 — reference answers are visible in the candidate process (HIGH)

A benign synthetic callable walked its own Python frames and read `NumericalCase.expected` from the evaluator. The evaluator reported zero validation loss, `relative_error_reduction=1.0`, and recommended it as `development_candidate_only`.

The report correctly said source/evidence identity authentication was false and performed no production promotion. This still demonstrates that the evaluator does not isolate reference answers from candidate code. Its own docstring delegates isolation to the caller, so PR #2 cannot independently satisfy the no-reference-leakage gate.

### F5 — dependency identity is declarative (MEDIUM)

Candidate dependency identity hashes strings such as `python >=3.12` and a stdlib module list. It does not bind the observed interpreter binary, resolved package artifacts, versions and hashes used by the evaluation. CI happened to install CPython 3.12.14 and floating requirement versions, but no retained workbench package binds those observed bytes to a result.

### F6 — successful execution leaves the checkout dirty (MEDIUM)

From a clean exact-tree checkout, the canonical workbench returned `all_succeeded=true` and `logs_verified=true`, but the compile task left five untracked source-tree `__pycache__` directories under `src/brahma`, `src/council`, `src/mahesh`, `src/simulation`, and `src/vishnu`. The index tree remained exact, but no retained pre/post clean-status condition gates success.

### F7 — current CI retains no immutable workbench package (MEDIUM)

The current green workflow tests a merge ref and uploads zero artifacts. It therefore provides no closed, checksum-indexed exact-head package binding commands, source/config/dependency identity, output, failures/timeouts, evaluation bytes, ledger row/head and post-run checkout state.

## Acceptance matrix

| Requirement | Result |
|---|---|
| Exact source/script identity | Partial; source blobs/tests pass, live callable config can diverge |
| Observed dependency/config identity | **Fail** |
| Actual bounded subprocess execution | Pass for tested workbench paths |
| Clean checkout proof | **Fail** |
| Immutable input/evaluation bytes | Partial |
| Append-only ledger head continuity | **Fail** at canonical wrapper |
| Development/validation separation | Partial |
| Fresh validation/non-reuse | **Fail** at case-overlap and fresh-output reset |
| Per-case non-regression and aggregate calculation | Pass |
| Finite numeric validation | Pass |
| Timeout/output/process cleanup | Pass for declared tests |
| Failed/timeout retention | Pass for declared tests |
| Champion preserved; no auto-promotion | Pass |
| One-percent target stated and not guaranteed | Pass |
| Protected reference answers | **Fail** |
| Immutable CI execution package | **Fail** |

## Verdict and bounded remediation

PR #2 is **REJECTED** for P1-W01 at the frozen head. The green tests establish useful safeguards but do not make the measured-improvement evidence trustworthy across runs.

A bounded successor must:

1. persist repository-owned case identities and reject prohibited overlap across development/validation/holdout history;
2. require a durable externally anchored ledger path/head at the top-level wrapper and reject reset/fork/replay;
3. freeze or reconstruct the exact live callable/configuration/dependency closure immediately before execution;
4. execute candidates without exposing references, then score retained outputs separately;
5. bind observed interpreter and resolved dependency artifacts;
6. isolate bytecode/cache output and gate success on retained clean-status proof; and
7. retain a closed exact-head CI package.

This verdict does not relabel Cycle 265's bounded source/run-trust acceptance, certify or refute scientific capability, claim a guaranteed one-percent gain, or authorize production promotion. PR #2 remains unchanged.

Observed primary refs remained:

- `main`: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`
