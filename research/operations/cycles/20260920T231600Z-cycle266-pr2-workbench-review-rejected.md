# Cycle 266 — P1-W01 current PR #2 workbench review rejected

- **Cycle:** 266
- **Task:** `P1-W01`
- **Actual specialist:** `ai_for_science::reproducibility_reviewer`
- **Runtime ID:** `/root/cycle266_p1w01_workbench_audit`
- **Target:** Draft PR #2 head `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- **Target tree:** `86fb08597d4aa22a8e6852ae58d944cfcb9dc46a`
- **Base:** main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- **Final status:** **REJECT**
- **Completed:** 2026-09-20T23:16:00Z

## Invocation truth

The first specialist invocation was stopped by a platform policy filter before tests, artifacts or verdict. It is retained as a failed-before-execution invocation and does not count as review work. One permitted narrower retry used only repository-declared unit tests and benign local measurement-quality fixtures; that actual task-scoped run produced this verdict.

## Independent evidence

Current CI run `34685642419`, job `103532045140`, checked out GitHub merge object `e6205901e21d819b1b92e25ecbc2e4ddfdfe7634`, compiled source and passed `139/139` tests in 5.222 seconds. It uploaded zero artifacts.

The specialist reconstructed the exact PR #2 tree from repository-read blobs; `git write-tree` matched `86fb08597d4aa22a8e6852ae58d944cfcb9dc46a`. The independent relevant suite passed `98/98` in 3.850 seconds:

- self-improvement: 47
- integration: 5
- repository trust: 6
- workbench: 40

Useful safeguards passed for duplicate identifiers/inputs, reorder-only whole-set reuse, non-finite values, per-case regression, aggregate masking, time/output/process cleanup, failed-run retention, ledger tampering against a supplied durable head, deterministic replay, no forced one-percent gain and no production auto-promotion.

## Blocking findings

1. **Case-level validation reuse false accept.** After the canonical 30 inputs 20–49 were consumed, an authenticated second evaluation using inputs 21–50 reused 29/30 cases. Its whole-set digest differed, so it was accepted with `validation_consumed=true`. The implementation checks only exact whole-set digest reuse, not repository-owned case-level train/development/validation/holdout allocation.
2. **Canonical wrapper forks learning history.** Three fresh canonical workbench outputs reused the identical validation digest and each created a sequence-1 ledger row rooted at the all-zero head. `examples/run_workbench.py` creates the ledger inside the fresh output and always supplies the empty expected head, bypassing cross-run continuity.
3. **Live callable/configuration identity gap.** A repository-bound `functools.partial` authenticated at `steps=8` remained authenticated after its live keyword changed to `steps=800`; the declared configuration digest stayed unchanged while its prediction changed.
4. **Reference-answer isolation is absent.** Candidate code runs in the evaluator process and can observe `NumericalCase.expected`. The reproduced example correctly remained unauthenticated and development-only, but PR #2 cannot itself establish a protected evaluation boundary.
5. **Dependency identity is declarative.** The receipt hashes declared strings such as `python >=3.12`, not the observed interpreter and resolved dependency artifacts/versions/hashes used by a result.
6. **Clean-checkout postcondition is absent.** A canonical success reported `all_succeeded=true` and verified logs while compile left five untracked source-tree `__pycache__` directories.
7. **No immutable CI workbench package.** The green merge-ref CI uploaded zero artifacts, so it retained no closed exact-head package binding commands, inputs, config/dependencies, outputs, failures/timeouts, evaluation bytes, ledger row/head and clean status.

The lead assistant independently confirmed current CI `139/139`, zero uploaded artifacts, the whole-set-only validation comparison, top-level empty ledger head, mutable-partial proof design, declarative dependency mapping and source-tree `compileall` behavior from exact PR #2 blobs.

## Required bounded recovery

A fresh PR2-based successor must:

- bind repository-owned case identities and reject prohibited case overlap across persistent split history;
- require a durable externally anchored ledger path/head at the top-level wrapper and reject reset/fork/replay;
- reconstruct or freeze the exact callable/config/dependency closure immediately before execution;
- execute candidate outputs without reference answers and score only retained outputs afterward;
- bind observed interpreter and resolved dependency artifacts;
- place bytecode/cache output outside the checkout and require retained pre/post clean-status proof; and
- publish a closed checksum-indexed exact-head CI workbench package.

No PR #2 source was edited in this review. Do not update PR #3 until a separately versioned recovery is independently reviewed. Cycle 265's exact PR #229 source/run-trust acceptance is not relabeled by this evaluator/workbench rejection.

## Evidence and gate truth

- Review commit: `72026e9a2bd67de5bace28f563cea2b72bd1c0b0`
- Review path: `research/operations/reviews/cycle266-p1-w01-workbench/review.md`
- Result path: `research/operations/reviews/cycle266-p1-w01-workbench/result.json`

Observed primary refs remained unchanged:

- main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`

Source bodies remain `0/4` and unverified. Broader authority remains `NONE/NON_AUTHENTICATING`; Vishnu remains `NOT_GRANTED`; Mahesh remains `DIGITAL_ONLY`; Phase 1 remains `IN_PROGRESS`.
