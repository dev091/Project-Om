# Cycle 236 — cache receipt truth-table recovery failed closed

- **Cycle ID:** `20260919T215726Z-cycle236-pr185-receipt-concurrency-failed`
- **Lifecycle:** `FAILED_AFTER_SINGLE_DIAGNOSED_RECOVERY`
- **Started (UTC):** `2026-09-19T21:57:26Z`
- **Closed (UTC):** `2026-09-19T22:20:35Z`
- **Task:** `P1-W01 failed-task cache receipt semantic recovery`
- **Overall verdict:** `FAILED_NO_SUCCESSFUL_RECEIPT`
- **Candidate:** [draft PR #185](https://github.com/dev091/Project-Om/pull/185)

## Preflight and source provenance

The lead assistant re-read the current main plan, Phase 1 status, council roster, research-council skill, current operations contract, Cycle 235 checkpoint, PR #2 workbench instructions, and PR #3 integration plan. It re-resolved source heads and review counts before delegating:

- main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- operations: `d3128bab2eabdb90eaf551de83a6b5b7f5fc0d01`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`; reviews `0`
- PR #2 / exact source base: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`; reviews `0`
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`; reviews `0`
- failed PR #184: `6dcbc52b6e39845c3b3a9ccb7e44e7104fe81352`
- Cycle 235 checkpoint blob: `29b797b2693999e49faa88c3fa0f10ca79309189`
- main plan blob: `7e167ace4db01204fe509c30a4baa36e38fe3f67`
- Phase 1 status blob: `fbfc86a584516c73e4651127fc6fae650c4a107e`
- council roster blob: `d3876af122f5aebcc57fa1b7bf1500c58f3a27a8`
- research-council skill blob: `a21d362b720a01311fe179d68e4fab57f81f2873`
- current operations README blob: `b0c6cc46423052f2190421618356bfa1a37cc6dc`
- PR #2 `AGENTS.md` blob: `e58f6677f778f58f0df16ad537729c3da39879e1`
- PR #2 workbench skill blob: `793dd280bcb8c3d34155fb0c36629f004a9d9e0a`
- PR #3 integration-plan blob: `d9ccb6b2d3a0fbb592d91038ed599bffaa1f5ac8`

The latest PR at cycle start was #184. No later PR or concurrent owner existed. PR #185 was created from the exact PR #2 head; main, PR #2, operations, and the integration carrier were not mutated by the specialist.

## Actual specialist execution

- team/role: `scientific_computing::computational_scientist`
- runtime task ID: `/root/cycle236_failed_receipt_truth_table`
- input revision: PR #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- acceptance target: a closed cross-field receipt truth table distinguishing success, failed-but-safely-cleaned, failed-with-residual, creation rollback, identity/unsafe failures and resource limits; success must reject every identity, unsafe or resource violation; failed receipts must preserve their causal failure; exact-head seed replays, full gate, semantic verification, clean statuses and immutable artifacts were required
- final state: `FAILED_AFTER_SINGLE_DIAGNOSED_RECOVERY`

Safety and Metrology agents were not started because successful authenticated receipt count remained `0`.

## Initial candidate

PR #185 branch `feat/cycle236-cache-receipt-truth-table` was created at `2026-09-19T22:05:59Z`, based on exact PR #2.

- initial head: `5f75ad318e2e76af274502e742996061ce254bc1`
- initial tree: `01dedccf620cb8d2267cb62afc033c9106d6a582`
- commit time: `2026-09-19T22:05:41Z`
- workflow: `Cycle 236 Runtime Cache Recovery`
- [run 35472338961](https://github.com/dev091/Project-Om/actions/runs/35472338961), job `105975452701`
- run interval: `2026-09-19T22:06:02Z` to `2026-09-19T22:06:56Z`
- conclusion: `failure`
- seed 23: `12` tests, `3` failures, `5` errors
- seed 424242: `12` tests, `3` failures, `5` errors
- full gate: `155` tests, `7` failures, `7` errors
- artifact `10593060941`: `10,861` bytes; ZIP SHA-256 `429d52af88f3fd9357df19dca48d78a569ba0d122b79580398657ad79af63982`

Diagnosis found that safely cleaned failure states still conflicted with the semantic verifier and that an overlay/platform-specific exact-child directory-link-count transition needed the same narrow handling already granted to the direct filesystem case.

## Single diagnosed recovery

The specialist made one non-forced successor commit on the same draft branch and froze PR #185 at:

- recovery head: `70b0db7625db613583ee7da6c2de199bbbd22c6b`
- recovery tree: `94147b370729bf410aa2f2e83551b3d8683e4300`
- commit time: `2026-09-19T22:12:31Z`
- [run 35472665092](https://github.com/dev091/Project-Om/actions/runs/35472665092), job `105976368953`
- run interval: `2026-09-19T22:12:46Z` to `2026-09-19T22:13:44Z`
- conclusion: `failure`
- seed 23: `12` tests, `1` failure, `0` errors
- seed 424242: `12` tests, `1` failure, `0` errors
- full gate: `155` tests, `4` failures, `3` errors
- artifact `10593225854`: `9,439` bytes; ZIP SHA-256 `e2be61e3b265764a2df7784051bd228fc6b44417c2c23b2e30f41679aacbf96c`

Changed blobs at the recovery head:

- `.github/workflows/cycle236-runtime-cache-recovery.yml`: `7e08033ba53156f15bf699bbe87739fe553d3308`
- `src/council/workbench.py`: blob `802c72624aa6ae4dd15a2bf06485b66e37f72111`, `73,196` bytes, SHA-256 `4bcad99f13d5ab3ce9177d397e9a9845e2bd697862b98935421ad234f4d0ae55`
- `tests/test_workbench.py`: blob `d03dc2b37d02b9271d889e63959bb4cbf0d31f6d`, `44,535` bytes, SHA-256 `317a498bee1f74be7f85bbced62c77769b31863cbe5c2bc5cf34e2ca0983b640`
- `research/operations/evaluation-authority.json`: `849709902b0d606512d41fa3e46b17376d97de11`

The recovery closed several Cycle 235 cases: overlay exact-owned-child link-count semantics, resource-limit receipt verification, and safely cleaned unsafe-entry cases. It did not satisfy the complete gate.

All three recovery harness receipts have `returncode=1`; authenticated successful receipts: `0`. Every executed worktree before/after status and controller before/after status was empty: `0` bytes, SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`. External harness caches were removed:

- seed 23: `149` entries, `3,384,909` bytes
- seed 424242: `149` entries, `3,384,925` bytes
- full gate: `522` entries, `9,115,691` bytes

Uploaded receipts are failed-run evidence, not successful authentication.

## Remaining blockers, contradiction and uncertainty

1. **Result-only rehash false acceptance.** A valid clean-success receipt can be changed only to task status `cleanup_failed` plus `cleanup.result=identity_changed`, rehashed, and accepted because the receipt contains no independent descriptor-produced closed cleanup-cause evidence. The new adversarial regression correctly exposes this as `True is not false`. A caller-selected result string therefore remains capable of manufacturing a causal failure record.

2. **Shared-parent concurrency false rejection.** Parallel task packages bind the shared `/tmp` parent directory's `nlink`. Other legitimate task-local cache containers can change that global count concurrently. The verifier then rejects otherwise valid three-task, concurrent-cache, overlap and downstream CLI packages. Global parent link-count stability is not a task-local identity proof.

These conclusions are source/test/log-backed software diagnoses, not an independent Safety or Metrology review. The next candidate is falsified if a result-only rehash can still create a valid causal failure, if any success receipt can carry a violation, if an unsafe residual is accepted, or if independent task-local containers interfere through shared-parent metadata.

Runtime mutation monitoring remains bounded periodic sampling at 10 ms. It does not guarantee detection of mutations entirely between samples or during scheduler stalls.

## Gate truth and next ready task

- candidate authority: `NONE / NON_AUTHENTICATING`
- successful authenticated receipts: `0`
- Safety review: `DEFERRED_PREREQUISITE_UNMET`
- Metrology review: `DEFERRED_PREREQUISITE_UNMET`
- PR #185 reviews at freeze: `0`
- main: unchanged
- PR #2: unchanged
- integration carrier: unchanged
- reference bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`

Next ready task: on a fresh successor, add a closed descriptor-produced cleanup-cause field/list and derive the public cleanup result from monitor plus cleanup causes so result-only rehashes fail. Bind the shared parent only on stable `dev/ino/uid/gid/mode`; prove the task's exact container presence/removal using its retained descriptor/name and a bounded one-child scan, without trusting global parent `nlink` under concurrency. Do not rerun PR #185 unchanged.
