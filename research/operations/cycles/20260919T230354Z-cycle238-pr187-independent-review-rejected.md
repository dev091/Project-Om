# Cycle 238 — PR #187 independently rejected despite green exact-head evidence

- **Cycle ID:** `20260919T230354Z-cycle238-pr187-independent-review-rejected`
- **Lifecycle:** `COMPLETED_REJECTED`
- **Started (UTC):** `2026-09-19T23:03:54Z`
- **Closed (UTC):** `2026-09-19T23:23:56Z`
- **Task:** `P1-W01 closed cache causality recovery plus independent P1-S01/P1-M01 review`
- **Overall verdict:** `REJECT`
- **Candidate:** [draft PR #187](https://github.com/dev091/Project-Om/pull/187)

## Preflight and source provenance

The lead assistant re-read the current main plan, Phase 1 status, council roster, research-council skill, operations contract, Cycle 237 checkpoint, PR #2 workbench instructions, and PR #3 integration plan. It re-resolved the current heads and reviews:

- main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- operations: `5411e4da11c629ee80b63aa25a751d6dd319d28d`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`; reviews `0`
- PR #2 / exact source base: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`; reviews `0`
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`; reviews `0`
- failed PR #186: `fc3893e7fe2ff89a4492a9e4e565b0f10676fd41`
- Cycle 237 checkpoint blob: `3cf1a4e61fde2a995a6c753f5bacd3d6bbc565a1`
- main plan blob: `7e167ace4db01204fe509c30a4baa36e38fe3f67`
- Phase 1 status blob: `fbfc86a584516c73e4651127fc6fae650c4a107e`
- council roster blob: `d3876af122f5aebcc57fa1b7bf1500c58f3a27a8`
- research-council skill blob: `a21d362b720a01311fe179d68e4fab57f81f2873`
- operations README blob: `b0c6cc46423052f2190421618356bfa1a37cc6dc`
- PR #2 `AGENTS.md` blob: `e58f6677f778f58f0df16ad537729c3da39879e1`
- PR #2 workbench skill blob: `793dd280bcb8c3d34155fb0c36629f004a9d9e0a`
- PR #3 integration-plan blob: `d9ccb6b2d3a0fbb592d91038ed599bffaa1f5ac8`

PR #186 was the latest candidate at preflight. No newer PR or concurrent owner existed. The implementation specialist created a fresh PR #2-based candidate and did not mutate PR #186, PR #2, main, operations or the integration carrier.

## Implementation specialist

- team/role: `scientific_computing::computational_scientist`
- runtime task ID: `/root/cycle238_closed_cause_bijection`
- exact source: PR #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- output state: `SUCCESS_REVIEW_ELIGIBLE`

PR #187 branch `feat/cycle238-closed-cache-causality-20260919`:

- created: `2026-09-19T23:12:46Z`
- frozen head: `2a83dd9f2f8692f8eca89ec283b44ff683b16407`
- frozen tree: `151dff3c7da3158e47a65824e4b37b22256e1f57`
- commit time: `2026-09-19T23:12:33Z`
- workflow: `Cycle 238 Runtime Cache Recovery`
- [run 35475483396](https://github.com/dev091/Project-Om/actions/runs/35475483396), job `105983892605`
- run interval: `2026-09-19T23:12:49Z` to `2026-09-19T23:13:52Z`
- conclusion: `success`
- seed 23: `15/15` PASS
- seed 424242: `15/15` PASS
- full repository gate: `158/158` PASS
- artifact `10593108914`: `9,190` bytes; ZIP SHA-256 `5075278f75429afb41bc52c447ff093969a0fcc6db9c595180a4ae0de1e4bfef`

Receipt hashes:

- seed 23: `05c22580351388236a80dd3f1d8e01282fede73175b975593c145cdb6875c1fc`
- seed 424242: `f91d35a575888e9cf56717180dfbbf07b7dccefafb614b174e04c7dde4c08e1c`
- full gate: `e3d5f74d4994a9be4bce3dc2e713902c94eeb9a76a742cafb658f2377398d416`

All controller and executed-worktree pre/post status captures were empty: `0` bytes with the empty SHA-256. External harness caches were removed.

Changed blobs:

- `src/council/workbench.py`: blob `473673e72c509d74f0c247ca703a05c75c633518`, `77,216` bytes, SHA-256 `bcb81ea3f9c2a77d1e1457867ff789af3d036f63846dbf461fd0b143791fc319`
- `tests/test_workbench.py`: blob `f767608b982800143e943bea429600635bc78f6e`, `51,992` bytes, SHA-256 `8165ad20e773e5f5787a5ad5a95ddbe97aafe37edc5ab665299ce79b7979af95`
- `research/operations/evaluation-authority.json`: blob `68161dae968be96795a15172864cfa31c3a5ee46`, `4,597` bytes, SHA-256 `1d48426597ebed79d53ee9e5086540a1838ec177caa46f68dac2d495dc2afc3e`
- workflow: blob `18d7d974816e3dc583e6a4a1d88c977f90d9f04d`, `16,179` bytes, SHA-256 `8b9a76acf681a61387fef6a3885bb0993441195621d33398b08962def3a07eca`

This green software run established review eligibility only; it did not establish scientific, safety or institutional acceptance.

## Independent Metrology review

- team/role: `metrology_verification::reproducibility_reviewer`
- runtime task ID: `/root/cycle238_metrology_review`
- exact reviewed head: `2a83dd9f2f8692f8eca89ec283b44ff683b16407`
- review completed: `2026-09-19T23:20:12Z`
- repository writes: none
- verdict: `REJECT`

Metrology independently matched the head, tree, base, three source blobs, sizes, run, job, artifact digest, manifest hashes, zero-byte statuses and receipt bindings. Measured CI durations:

- seed 23: `15/15` in `8.460 s`
- seed 424242: `15/15` in `7.491 s`
- full: `158/158` in `23.632 s`

Measured cache evidence:

- seed 23: `149` entries, `3,401,658` bytes, cleanup `0.007052 s`
- seed 424242: `149` entries, `3,401,674` bytes, cleanup `0.007134 s`
- full: `522` entries, `9,132,440` bytes, cleanup `0.022433 s`

Independent exact-source positive replay passed `3/3` in `1.734 s`. A distinct `25`-case rehashed mutation matrix rejected `22/25`, but falsely accepted `3/25`: generated identity-changed, unsafe-entry and resource-limit receipts still validated after changing only `cleanup.attempted: true -> false` and rehashing. The actual producer always sets `attempted=true` when completed cleanup runs, so these are impossible cross-field claims.

Required Metrology correction: require `cleanup.attempted=true` for every completed cleanup class; bind `creation_failed` separately to its creation stage; add generated-receipt rehash regressions.

## Independent Safety review

- team/role: `safety_ethics_governance::skeptic_red_team`
- runtime task ID: `/root/cycle238_safety_review`
- exact reviewed head: `2a83dd9f2f8692f8eca89ec283b44ff683b16407`
- bounded attack executed: `2026-09-19T23:21:51Z`
- repository writes: none
- verdict: `REJECT`

Safety independently verified the run, job, artifact, internal hashes, seed/full counts and clean status evidence. The artifact count descriptions differed only by convention: Safety counted the manifest plus payload files as `17/17`; Metrology described the `16` payload entries whose hashes the manifest binds. Neither reported a hash mismatch.

A focused local replay initially produced one cache-wide-directory internal-verification error; an immediate unchanged same-seed replay passed `15/15`. This is retained as an unreproduced flake and is not the rejection basis.

Safety attack script:

- size: `4,050` bytes
- SHA-256: `023393d428df644a7af2eb6bce34b98cd4ac842dcbbd6230ca1f7c30f17cca07`
- attacks: `9`
- correctly rejected: `2/9`
- falsely accepted: `7/9`

False accepts:

1. fabricated `identity_changed + unexpected_child`;
2. fabricated `unsafe_entry + unexpected_child`;
3. fabricated resource limit using an invented observed counter;
4. failed/clean receipt hiding over-limit evidence;
5. failed/clean receipt with zero monitor samples;
6. fabricated creation failure;
7. fabricated descriptor identities.

The verifier treats caller-editable cause strings and counters as independent evidence. Descriptor identities are structurally checked but are not bound to retained descriptor events. The immutable CI artifact retains outer harness receipts and logs, but not the raw per-task cache receipts or descriptor-event ledger needed for causal replay.

Positive protections retained: symlink, hard-link, unsafe directory, inode replacement, transient mutation, partial rollback and true three-task overlap regressions.

## Contradictions, uncertainty and falsification

The green `15/15 x2` and `158/158` run is contradicted by two independent generated-receipt attack passes. Passing included tests therefore does not close the receipt schema.

The one unreproduced cache-wide-directory error is an unresolved flake. The independent rejection does not rely on it.

Runtime monitoring remains periodic 10 ms sampling; it cannot prove absence of changes entirely between samples or during scheduler stalls.

A recovery is falsified if any completed cleanup can set `attempted=false`, any cause string/counter can independently manufacture a causal event, any descriptor identity lacks an immutable event binding, creation failure lacks stage evidence, over-limit evidence can hide under failed/clean, or raw task receipts/events are absent from the evidence artifact.

## Gate truth and next ready task

- candidate authority: `NONE / NON_AUTHENTICATING`
- implementation receipts: successful but independently rejected
- independent Safety: `REJECT`
- independent Metrology: `REJECT`
- PR #187 GitHub reviews at freeze: `0`
- integration carrier: unchanged
- main: unchanged
- PR #2: unchanged
- reference bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`

Next ready task: create a fresh PR #2-based successor with immutable descriptor-event records bound to exact child names and before/after identities; derive causes/results from those events rather than strings/counters; enforce `cleanup.attempted=true` for every completed cleanup class; apply sample/limit invariants to every task status; bind creation failure to a creation stage; retain raw per-task receipts and event records in the artifact; and add all `7` Safety plus `3` Metrology false accepts as generated-receipt regressions. Do not rerun PR #187 unchanged.
