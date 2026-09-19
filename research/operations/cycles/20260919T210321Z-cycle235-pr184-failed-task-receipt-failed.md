# Cycle 235 — cache nlink recovery failed after single diagnosed recovery

- **Cycle ID:** `20260919T210321Z-cycle235-pr184-failed-task-receipt-failed`
- **Lifecycle:** `FAILED_AFTER_SINGLE_DIAGNOSED_RECOVERY`
- **Started (UTC):** `2026-09-19T21:03:21Z`
- **Closed (UTC):** `2026-09-19T21:18:07Z`
- **Task:** `P1-W01 runtime cache nlink-transition recovery`
- **Overall verdict:** `FAILED_NO_SUCCESSFUL_RECEIPT`
- **Initial candidate:** [draft PR #183](https://github.com/dev091/Project-Om/pull/183)
- **Single recovery:** [draft PR #184](https://github.com/dev091/Project-Om/pull/184)

## Preflight, continuity and ownership

The lead assistant re-read the current main execution plan, Phase 1 status, council roster, research-council skill, operations contract, Cycle 234 checkpoint, PR #2 workbench instructions, and PR #3 integration plan. It also re-resolved current PR #1/#2/#3 heads and reviews. The exact inputs were:

- main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- operations: `a076445b318cfe7188b2f3b3a1341f4bac18bc46`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`; reviews: `0`
- PR #2 / exact source base: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`; reviews: `0`
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`; reviews: `0`
- failed PR #182: `91e7c9ed2e999b79f54a6f24f0e5d888de0f321e`
- Cycle 234 checkpoint blob: `e9a94819b088847551fab4ce0ceef337b263e4a7`
- plan blob: `7e167ace4db01204fe509c30a4baa36e38fe3f67`
- Phase 1 status blob: `fbfc86a584516c73e4651127fc6fae650c4a107e`
- council roster blob: `d3876af122f5aebcc57fa1b7bf1500c58f3a27a8`
- research-council skill blob: `a21d362b720a01311fe179d68e4fab57f81f2873`
- operations README blob: `f8ba29947361f087cc5e63eb625c1c6b97ceaa3a`
- PR #2 `AGENTS.md` blob: `e58f6677f778f58f0df16ad537729c3da39879e1`
- PR #2 workbench skill blob: `793dd280bcb8c3d34155fb0c36629f004a9d9e0a`
- PR #3 integration-plan blob: `d9ccb6b2d3a0fbb592d91038ed599bffaa1f5ac8`

No later PR or concurrent owner existed at cycle start. The specialist used a fresh branch from the exact PR #2 head and did not mutate PR #182, PR #2, main, the integration carrier, or operations.

## Actual specialist execution

One independent task-scoped specialist was invoked:

- team/role: `scientific_computing::computational_scientist`
- runtime task ID: `/root/cycle235_nlink_transition_recovery`
- source head: PR #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- acceptance target: allow only the phase-aware directory-link-count transition caused by successful descriptor-owned removal of the exact cache child; retain strict inode, owner, group, mode, sibling, unsafe-entry, residual, entry, byte and time checks; narrow failure injection to cache-root creation; publish authenticated receipts only after exact-head seed and full gates plus clean status
- output: two bounded draft candidates and two failed exact-head evidence runs, with raw artifacts retained
- final state: `FAILED_AFTER_SINGLE_DIAGNOSED_RECOVERY`

Safety and Metrology agents were not invoked. Their prerequisite — at least one successful authenticated receipt at a frozen head — was not met.

## Initial candidate and diagnosis

PR #183 branch `feat/cycle235-cache-nlink-transition-20260919`:

- frozen head: `f967813e6363d954797ad070c14e4c906aa38a83`
- tree: `b62e700d316c2b2eff0d325b2bc7b0b4307b1b1f`
- created: `2026-09-19T21:08:32Z`
- workflow: `Cycle 235 Runtime Cache Enforcement`
- [run 35469515094](https://github.com/dev091/Project-Om/actions/runs/35469515094), job `105967798511`
- run interval: `2026-09-19T21:08:36Z` to `2026-09-19T21:09:33Z`
- conclusion: `failure`
- seed 23: `11` tests, `1` failure, `12` errors
- seed 424242: `11` tests, `1` failure, `12` errors
- full gate: `154` tests, `4` failures, `15` errors
- artifact: `10592851048`, `10,884` bytes, ZIP SHA-256 `a210c2eb450808d6cb9d2dc9128940318519c685ea22b28ae2a867f5a98b69a4`

The candidate expected the common POSIX owned-child removal transition `3 -> 2`. On the GitHub runner, the clean path started at container `nlink=2` and removal retained `2 -> 2`. This caused the clean path to fail closed. This platform explanation is an inference from the clean-path observation and the succeeding recovery regression; the raw receipt schema does not separately store the cleanup-phase before/after pair. The pure `3 -> 2` rule remains regression-tested.

## Single diagnosed recovery

PR #184 branch `feat/cycle235-cache-nlink-transition-recovery`:

- frozen head: `6dcbc52b6e39845c3b3a9ccb7e44e7104fe81352`
- tree: `cb858a3fcce95addc9ffbb341fbd7872b2468bc1`
- created: `2026-09-19T21:13:26Z`
- workflow: `Cycle 235 Runtime Cache Recovery`
- [run 35469758818](https://github.com/dev091/Project-Om/actions/runs/35469758818), job `105968452403`
- run interval: `2026-09-19T21:13:29Z` to `2026-09-19T21:14:11Z`
- conclusion: `failure`
- exact head, manifest and changed-blob identity checks: PASS
- clean-path nlink regression: PASS
- narrowed partial-creation rollback regression: PASS
- seed 23: `11` tests, `12` errors
- seed 424242: `11` tests, `12` errors
- full gate: `154` tests, `4` failures, `16` errors
- artifact: `10592381992`, `10,756` bytes, ZIP SHA-256 `01cd96907c2dc344d67c7da902e9b6fe54ceafed151ae7049744f3d3896a17ef`

Recovery changed blobs:

- `src/council/workbench.py`: `440e38a9ed2a815e2288cd51bfa9ea1f7d90c414`
- `tests/test_workbench.py`: `2c093322724fcf0726b59d1b0ad8add703d1357d`
- `research/operations/evaluation-authority.json`: `4a42651cf856117b0999ed800f85dc7fc360b6fa`
- `.github/workflows/cycle235-runtime-cache-recovery.yml`: `5506c60382b218f6d3eb629223f9878dad019792`

Every seed/full raw receipt has `returncode=1`. All six pre/post exact-checkout status captures were empty: `0` bytes, SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`. External harness caches were removed:

- seed 23: `149` entries, `3,373,690` bytes
- seed 424242: `149` entries, `3,373,706` bytes
- full gate: `522` entries, `9,104,472` bytes

GitHub labels the continued seed/full/verify steps `conclusion=success`, but their recorded step outcomes are `failure`; the final enforce step observed all four required outcomes as `failure`. Uploaded JSON files are therefore failed-run evidence, not successful receipts. Successful authenticated receipt count is `0`.

## Remaining blocker and falsification condition

All intentionally failing task cases now reach `RuntimeError: workbench package failed internal verification`. Source inspection localizes the likely contradiction to `_verify_cache_receipt`: when descriptor cleanup safely leaves no residual and reports `cleanup.cleaned=true`, the verifier permits only `clean` or `creation_failed`, while a failed task must preserve its causal `identity_changed`, `unsafe_entry`, or `resource_limit` result. Treating those records as successful would be wrong; discarding their causal failure would also be wrong.

The next candidate is falsified if it accepts any success receipt with an identity/unsafe/resource violation, loses the original failed-task cause, accepts residual unsafe state, or cannot reproduce the same semantic decision under both fixed hash seeds and the full isolated gate.

Runtime mutation monitoring remains bounded periodic sampling at 10 ms. It does not guarantee detection of a mutation entirely between samples or during scheduler stalls.

## Gate truth and next ready task

- candidate authority: `NONE / NON_AUTHENTICATING`
- successful authenticated receipts: `0`
- independent Safety review: `DEFERRED_PREREQUISITE_UNMET`
- independent Metrology review: `DEFERRED_PREREQUISITE_UNMET`
- integration carrier: unchanged
- main: unchanged
- reference bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`

Next ready task: in a fresh cycle, define an explicit cross-field truth table for successful, failed-but-cleaned, failed-with-residual, creation-failed and resource-limited cache receipts. Preserve the original failure cause, enforce residual and identity rules, add rehashed adversarial mutations for every transition, and rerun exact-head seed/full evidence. Do not rerun PR #184 unchanged.
