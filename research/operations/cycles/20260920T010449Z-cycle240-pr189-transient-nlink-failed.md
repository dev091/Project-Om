# Cycle 240 — PR #189 transient topology recovery failed closed

- **Cycle ID:** `20260920T010449Z-cycle240-pr189-transient-nlink-failed`
- **Lifecycle:** `FAILED_AFTER_SINGLE_DIAGNOSED_RECOVERY`
- **Started (UTC):** `2026-09-20T01:04:49Z`
- **Closed (UTC):** `2026-09-20T01:21:01Z`
- **Task:** `P1-W01 peak, child identity and authority-schema recovery`
- **Overall verdict:** `FAILED_CLOSED`
- **Candidate:** [draft PR #189](https://github.com/dev091/Project-Om/pull/189)

## Preflight and provenance

The lead assistant re-read the current main plan, Phase 1 status, council roster, research-council protocol, operations contract, Cycle 239 checkpoint, PR #2 workbench instructions and PR #3 integration plan. It resolved:

- main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- operations: `2af1c64fdf152c804e40b62778190d7e22bd78f5`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`; open draft; reviews `0`
- PR #2 / exact source: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`; open draft; reviews `0`
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`; open draft; reviews `0`
- failed PR #188: `77feff4d6bee044871784f5236a9c079c91e3aa8`
- Cycle 239 checkpoint blob: `3323378ef9aa343d96d5e4e2077cc754be085fa9`
- main plan blob: `7e167ace4db01204fe509c30a4baa36e38fe3f67`
- Phase 1 status blob: `fbfc86a584516c73e4651127fc6fae650c4a107e`
- council roster blob: `d3876af122f5aebcc57fa1b7bf1500c58f3a27a8`
- research-council skill blob: `a21d362b720a01311fe179d68e4fab57f81f2873`
- operations README blob: `b0c6cc46423052f2190421618356bfa1a37cc6dc`
- PR #2 `AGENTS.md` blob: `e58f6677f778f58f0df16ad537729c3da39879e1`
- PR #2 workbench skill blob: `793dd280bcb8c3d34155fb0c36629f004a9d9e0a`
- PR #3 integration plan blob: `d9ccb6b2d3a0fbb592d91038ed599bffaa1f5ac8`

PR #188 was the latest candidate and no newer owner existed. The specialist used a fresh PR #2-based branch and did not mutate PR #188, PR #2, main, operations or PR #3.

## Actual specialist

- team/role: `scientific_computing::computational_scientist`
- runtime task ID: `/root/cycle240_peak_child_authority_recovery`
- branch: `feat/cycle240-peak-child-authority-20260920`
- exact source: PR #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- output: `FAILED_CLOSED_AFTER_SINGLE_DIAGNOSED_RECOVERY`

Implemented work persisted measured entry/byte/depth peaks before violation, separated canonical and located child names, bound rename/inode attacks to exact descriptor identities, deep-snapshotted descriptor events, removed the unsupported authority key and kept contract identities in the authenticated `files` field. Cycle 238 regressions, concurrency, raw export and the explicit 10 ms sampled-only limitation remained.

## Initial candidate and diagnosis

- head: `41b97b6f9d2b7eba426c3d05ead6d32f68e70760`
- tree: `85a1c82831657efeebdfb85a189944192661834a`
- [run 35480768910](https://github.com/dev091/Project-Om/actions/runs/35480768910), job `105998030462`
- job interval: `2026-09-20T01:12:08Z` to `2026-09-20T01:13:07Z`
- conclusion: `failure`
- diagnosis: authenticated file identities were stale
- artifact `10595547572`: `512,023` bytes; ZIP SHA-256 `95e7e6718c66830d814b37f3748809510882c4b2e680b5853aaf32c9bbb9ec06`

The specialist updated the supported authenticated file identities once and did not rerun the unchanged head.

## Single recovery

- frozen head: `6bd91426ad9a152938a0df19c49b4f3fe2aefe3c`
- tree: `cfd845eba275032a7fa32e16aa4018da82a1bd28`
- commit time: `2026-09-20T01:15:00Z`
- [run 35480913179](https://github.com/dev091/Project-Om/actions/runs/35480913179), job `105998437545`
- run interval: `2026-09-20T01:15:20Z` to `2026-09-20T01:16:27Z`
- conclusion: `failure`
- seed 23: `17/17` PASS in `10.295 s`
- seed 424242: `17/17` PASS in `9.033 s`
- full repository gate: `159/160` PASS in `24.540 s`
- artifact `10596146656`: `523,308` bytes; ZIP SHA-256 `9178a2a78d444b65f55b37e2720e825daa5bbf189f25fe5ee2690b3b0ce5b841`
- raw task receipts: `179`
- raw descriptor-event ledgers: `179`

Harness receipt hashes:

- seed 23: `7cec9e9c1efc485d959b296ea21d1cc0236bfcd28893fdd193956a8519b52634`
- seed 424242: `b092f92cef338182cf7efd4bb9ce09f215a6398cb623878bc6b90d5dd98d103d`
- full failure: `ff88a32e4dcfe8ab3377204fb0537d53502e216eb3b4ee43752b39c58bd7d739`

All controller and executed-worktree pre/post status captures were empty: `0` bytes, SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.

Final changed blobs:

- `src/council/workbench.py`: blob `8e1eff846f3ee3fba582b15b27247b2372a8d655`, `98,878` bytes, SHA-256 `3a4dabc6c92fe3ef3039139667ce7a06e514fe3c480a38297ad7fb057a0f88d8`
- `tests/test_workbench.py`: blob `bfe969444ab87fad2c44d7580ab74fbd5484d56b`, `57,576` bytes, SHA-256 `54bb67969c8f9581c4a9e7d7d29b29c447705ba939353664d9501543f3f5ed95`
- `research/operations/evaluation-authority.json`: blob `45da0e6739016be62841c49822f83d492ae8a5ab`, `4,080` bytes, SHA-256 `d110b65ef20a6f1ddea9e9a762c211b4c03e957c3f54d3f4652deba2f7b4a4d3`
- workflow: blob `6bf591262e0b898a414d694e724715b2f41497ec`, `17,274` bytes, SHA-256 `386c34cf3a34253a59fd90df98dffa688404174d6295247882bd01a3b5540b7d`

## Retained blocker

Legitimate concurrent `compileall` cache growth changed a directory link count between observations. The monitor classified that in-sample topology evolution as `nlink_changed`, causing the package task to end `cleanup_failed`. The full gate therefore failed even though both focused suites passed.

This is a false rejection, not acceptance evidence. A stable descriptor-relative two-pass/retry observation is needed to distinguish legitimate concurrent topology evolution from persistent or adversarial link-count changes while retaining real nlink-attack rejection.

## Review and gates

No successful authenticated overall receipt exists. P1-S01 Safety and P1-M01 Metrology reviews were correctly deferred. PR #189 remains unchanged after the single recovery and must not be rerun unchanged.

- source/run authority: `NONE / NON_AUTHENTICATING`
- source bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`
- main: unchanged

## Next bounded task

Create a fresh PR #2-based successor with descriptor-relative stable two-pass/retry sampling. It may tolerate only a legitimate, self-consistent in-sample topology transition and must still reject persistent, external or adversarial link-count mutation. Replay all Cycle 238/239 regressions, deterministic seeds, concurrency and the full gate before independent review.
