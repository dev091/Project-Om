# Cycle 234 — PR #182 runtime cache enforcement failed after single recovery

- **Cycle ID:** `20260919T195520Z-cycle234-pr182-nlink-transition-failed`
- **Lifecycle:** `FAILED_AFTER_SINGLE_DIAGNOSED_RECOVERY`
- **Started (UTC):** `2026-09-19T19:55:20Z`
- **Closed (UTC):** `2026-09-19T20:11:07Z`
- **Task:** `P1-W01 runtime cache lifecycle enforcement recovery`
- **Candidate:** [draft PR #182](https://github.com/dev091/Project-Om/pull/182)
- **Frozen failed head:** `91e7c9ed2e999b79f54a6f24f0e5d888de0f321e`
- **Frozen failed tree:** `86402e90d33fd8da31f3276b8272ed8153b8fedc`
- **Exact base:** PR #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- **Overall verdict:** `FAILED_NO_SUCCESSFUL_RECEIPT`

## Continuity and ownership

The lead assistant re-read current main plan, Phase 1 status, council roster, research-council skill, operations contract, Cycle 233 checkpoint, PR #1/#2/#3 heads and reviews, PR #2 workbench instructions, and PR #3 integration plan. Preflight was stable:

- main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- operations: `fe15398e57c1b493223658fd075ad68aeb2014be`
- Cycle 233 checkpoint blob: `50f53213dd4c0184c19ffd714b66c5e0e5f21564`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`; reviews: 0
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`; reviews: 0
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`; reviews: 0
- PR #181 remained frozen at its rejected head `49f93605b7b3f229c6249fb734b5991a62f21bc8`

No newer PR or active owner existed at cycle start. The candidate was published on fresh branch `feat/cycle234-runtime-cache-enforcement`; main, operations, PR #2, PR #181 and the carrier were untouched.

## Actual specialist execution

One task-scoped specialist ran:

- runtime: `/root/cycle234_runtime_cache_enforcement`
- team / role: `scientific_computing::computational_scientist`
- interval: `2026-09-19T19:55:20Z–20:11:07Z`
- ownership: source/test/workflow candidate only

Safety and Metrology were correctly not started because neither candidate produced a successful receipt.

## Candidate provenance

Exact compare from the PR #2 base is ahead 2 / behind 0 and changes four paths:

- `.github/workflows/cycle234-runtime-cache-enforcement.yml`: blob `14b0c1143f5b025bf6f0b855de25542f06ce8be0`
- `research/operations/evaluation-authority.json`: blob `af3145ed0c66e0d6c690ebf886a719706323cef6`
- `src/council/workbench.py`: blob `ce5cf19859bfbddaa9f8c2d834dce5dae4ac35b0`
- `tests/test_workbench.py`: blob `b68c29848d4556bbcdb50eefa24357e56f619b4f`

The candidate attempted:

- nlink binding and residual type/uid/gid/mode/dev/ino/nlink validation;
- descriptor-relative partial-creation rollback;
- bounded 10-millisecond runtime sampling of metadata and entry/byte peaks;
- semantic receipt cross-field checks;
- isolated seed/full worktrees, caches, logs, receipts and status proofs.

The claim was explicitly limited: periodic 10-ms sampling cannot guarantee detection of mutations entirely between samples or during scheduler stalls.

## Initial failure

Initial head `308dd7f56c30cd74ebcd6cf54bb659ee6fc43ce6`, tree `246ed013…`, failed [run 35466215545](https://github.com/dev091/Project-Om/actions/runs/35466215545), job `105958904031`.

- seed 23: 9 tests, 14 errors
- seed 424242: 9 tests, 14 errors
- full gate: 152 tests, 4 failures / 44 errors
- exact controller/worktree cleanliness and artifact upload completed, then final gate failed
- artifact `10591566482`: 12,248 bytes, SHA-256 `b39c41e2de2a1c4d8c75ee257d3766af312b1b31ad57c057a25e7bc69da58338`

Diagnosis: monitor interval validation disagreed with the intended bounded interval, and direct CI Python cache use dirtied the checkout. One recovery corrected the interval contract and placed the CI harness cache outside the checkout.

## Sole recovery failure

Recovery head `91e7c9ed2e999b79f54a6f24f0e5d888de0f321e` failed [run 35466340622](https://github.com/dev091/Project-Om/actions/runs/35466340622), job `105959247394`.

- seed 23: 9 tests, 15 errors
- seed 424242: 9 tests, 15 errors
- full gate: 152 tests, 4 failures / 44 errors
- every package path reported `workbench package failed internal verification`
- receipts returned code 1
- controller and isolated worktrees remained zero-byte clean
- external harness caches were cleaned
- artifact `10591177124`: 13,042 bytes, SHA-256 `f2989942a1c871b2451fa215427dbb19f1b3136b3beafb930af67241da619442`
- raw log hashes:
  - seed 23: `0b2fa25c…`
  - seed 424242: `d83df37c…`
  - full gate: `3edaee81…`

## Exact blocker

The recovery now binds nlink, but its cleanup phase does not model legitimate descriptor-owned link-count transitions:

1. before cleanup, the private container nlink is 3;
2. removal of the owned cache directory legitimately changes the container nlink from 3 to 2;
3. the subsequent monitor tick compares the retained container descriptor against stale expected nlink 3;
4. it records `identity_changed`;
5. semantic receipt verification rejects every otherwise successful package.

Separately, the partial-creation regression mocks `os.mkdir` too broadly; the injected error intercepts the enclosing batch-staging `mkdtemp` before reaching cache creation/rollback, so the intended rollback path is not measured.

This failure is distinct from the initial interval mismatch. The single recovery allowance is exhausted and no further retry was made.

## Gate state and dependency

- PR #182: open, draft, unmerged, frozen at failed recovery head
- successful workbench receipts: 0
- independent Safety/Metrology: deferred
- source remediation acceptance: not eligible
- carrier update: blocked
- authority: `NONE / NON_AUTHENTICATING`
- source bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`
- main: untouched

The next ready task is a fresh, separately versioned successor from the exact PR #2 base. It must model phase-aware expected nlink transitions for descriptor-owned removals and scope partial-creation fault injection strictly to cache creation. The bounded sampling limitation must remain explicit. PR #182 and both failure artifacts remain immutable.
