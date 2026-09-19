# Cycle 232 — PR #180 external bytecode-cache source remediation rejected

- **Cycle ID:** `20260919T175558Z-cycle232-pr180-workbench-cache-rejected`
- **Lifecycle:** `COMPLETED_INDEPENDENT_REVIEWS_REJECTED`
- **Started (UTC):** `2026-09-19T17:55:58Z`
- **Closed (UTC):** `2026-09-19T18:16:23Z`
- **Task:** `P1-W01 workbench source remediation and independent review`
- **Candidate:** [draft PR #180](https://github.com/dev091/Project-Om/pull/180)
- **Frozen head:** `7ac39dea3c9e2169035a82ba4002ff27715e12e7`
- **Frozen tree:** `62dfdfad81abcb30587941adf4d7b602da82fa92`
- **Exact base:** PR #2 branch `feat/measured-self-improvement-20260911` at `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- **Overall verdict:** `REJECT`

## Continuity and ownership

The lead assistant re-read current main plan, Phase 1 status, council roster, research-council skill, operations contract, Cycle 231 checkpoint, PR #1/#2/#3 heads and reviews, PR #2 workbench instructions, and PR #3 integration plan. Preflight heads were:

- main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- operations: `7c5b6165c01f71ddda65ce6f559ccc590fe1ebb7`
- Cycle 231 checkpoint blob: `acf89e72c2ef3ee72468e215eff11c64900253c4`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`; GitHub review objects: 0
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`; GitHub review objects: 0
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`; GitHub review objects: 0

No newer PR or active owner existed at cycle start. Source work was isolated from main, PR #2, PR #179 and operations.

## Actual specialist execution

Three task-scoped agents ran:

1. `/root/cycle232_workbench_cache_remediation`
   - team / role: `scientific_computing::computational_scientist`
   - interval: `2026-09-19T17:55:58Z–18:10:13Z`
   - ownership: source remediation only
2. `/root/cycle232_safety_review`
   - team / role: `safety_ethics_governance::skeptic_red_team`
   - recorded interval: `2026-09-19T18:15:12Z–18:16:23Z`
   - verdict: `REJECT`
3. `/root/cycle232_metrology_review`
   - team / role: `metrology_verification::reproducibility_reviewer`
   - evidence window: `2026-09-19T18:15:17Z–18:16:15Z`
   - verdict: `REJECT`

Safety and Metrology reviewed the frozen head independently with distinct scopes and no shared conclusions before return. Their actual agent outputs are recorded here; GitHub PR review objects remain zero.

## Candidate and implementation evidence

Branch: `feat/cycle232-workbench-external-pycache`

Exact compare from PR #2 base is ahead 4 / behind 0 and changes three paths:

- `src/council/workbench.py`
  - blob: `9726a33741757d6d4c182cd7fc20a7af29df2ae8`
  - bytes: 38,875
- `tests/test_workbench.py`
  - blob: `36dc11ab95a291c9c80603166714943a7c829079`
  - bytes: 28,531
- `research/operations/evaluation-authority.json`
  - blob: `0ca0f6c84371606bd13b661c1b4ded9b546044b8`
  - bytes: 4,080

The candidate assigns a unique mode-0700 external `PYTHONPYCACHEPREFIX` per trusted task, overrides caller environment, records parent/cache identities, enforces 4,096-entry and 64-MiB limits, and fails closed on reported cleanup errors. It retains the real `compileall` task and does not delete or ignore checkout-local cache files after the fact.

Initial exact-head candidate `c7cf7143c546520d0d86fc552d1403b872de6d25` failed [run 35460213533](https://github.com/dev091/Project-Om/actions/runs/35460213533), job `105942600647`, because the seeded nested replay lacked the correct module path. One diagnosed recovery fixed the harness and produced the frozen head.

Successful software run: [35460303873](https://github.com/dev091/Project-Om/actions/runs/35460303873), job `105942845084`:

- exact reported head: `7ac39dea3c9e2169035a82ba4002ff27715e12e7`
- checkout commit: PR merge commit `eab11bddd53e8d15e9662b9f679cdf539827e5cc`
- checkout tree: `62dfdfad81abcb30587941adf4d7b602da82fa92`, byte-identical to the frozen target tree
- compile: PASS
- full source suite: `145/145` PASS in 16.678 seconds
- authored affected replay: `5/5 ×2` under seeds 23 and 424242
- uploaded artifacts: 0

Software CI success is preserved but does not establish acceptance.

## Independent Safety review — REJECT

Safety confirmed the exact target head/tree and exact workbench/test blobs. Reproduced or identified blocking gaps:

- post-creation cache-directory permission changes are not revalidated; mode `0777` was accepted and cleanup reported success;
- symlink and hardlink cases fail closed, but inode replacement can leave the original moved cache behind;
- overflow cleanup invokes path-based recursive removal after the declared scan budget trips;
- cleanup has no independent time deadline or descriptor continuity;
- lifecycle receipts do not preserve start/end ownership, mode and inode evidence;
- the published CI used the byte-identical PR merge tree rather than a direct frozen-head checkout;
- hostile concurrent mutation and interruption cases remain incompletely replayed.

Required Safety remediation: descriptor-bound creation/traversal/deletion, continuous ownership/mode/inode checks, bounded cleanup time/entries/bytes, bounded lifecycle evidence, and regressions for permission mutation, replacement leaks, races, exhaustion and interruption.

## Independent Metrology review — REJECT

Metrology independently confirmed the exact base/head/tree and three-path diff. Blocking measurement gaps:

1. The successful run uploaded zero artifacts; raw log bytes, sizes and hashes are not durably bound.
2. CI records no pre/post exact-target NUL `git status` bytes/hash. The authored temp-fixture assertion is not an exact-checkout clean-tree proof.
3. Cache receipts omit cache-instance/path hashes and complete start/final dev+ino/ownership/mode evidence; overflow and cleanup-failure outcomes can leave observed counts null.
4. There is no independent semantic verifier for the `python_cache` receipt block.
5. The stale/concurrent test creates only fresh concurrent caches; it does not prepopulate and challenge stale reuse.
6. Entry-limit and rehashed semantic-receipt mutations are absent.
7. The two-seed replay is nested inside the candidate suite and does not preserve distinct per-seed logs/receipts.

Authored controls for caller prefix rejection, concurrent fresh caches, cleanup failure and byte overflow passed, but do not close these gaps.

Required Metrology remediation: semantic receipt validation; persisted per-task cache identities and counters on every outcome; genuine stale, entry-overflow and rehashed-receipt mutations; direct exact-head pre/post clean-status evidence; distinct raw seed logs/receipts; immutable hashed artifacts.

## Gate state and dependency

- PR #180: open, draft, unmerged, frozen at reviewed head
- successful software tests: preserved
- source remediation acceptance: `REJECT`
- carrier update: blocked
- authenticated source/run authority: `NONE / NON_AUTHENTICATING`
- source bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`
- main: untouched

The next ready task is a fresh, separately versioned PR #180 successor from the same exact PR #2 base. It must make cache lifecycle operations descriptor-bound and fully resource-bounded, add continuous metadata checks and semantic receipt validation, preserve complete failure counters/identities, add the missing mutations, and publish direct exact-head clean-status plus distinct raw seed artifacts. PR #180 and both rejection findings must remain immutable and must not be relabelled accepted.
