# Cycle 233 — PR #181 cache-lifecycle hardening independently rejected

- **Cycle ID:** `20260919T190342Z-cycle233-pr181-cache-lifecycle-rejected`
- **Lifecycle:** `COMPLETED_INDEPENDENT_REVIEWS_REJECTED`
- **Started (UTC):** `2026-09-19T19:03:42Z`
- **Closed (UTC):** `2026-09-19T19:25:39.833Z`
- **Task:** `P1-W01 descriptor-bound cache lifecycle recovery and independent review`
- **Candidate:** [draft PR #181](https://github.com/dev091/Project-Om/pull/181)
- **Frozen head:** `49f93605b7b3f229c6249fb734b5991a62f21bc8`
- **Frozen tree:** `c152990be2de44039165c1a9ceb29d3dc1ddd902`
- **Exact base:** PR #2 branch at `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- **Overall verdict:** `REJECT`

## Continuity and ownership

The lead assistant re-read current main plan, Phase 1 status, council roster, research-council skill, operations contract, Cycle 232 checkpoint, PR #1/#2/#3 heads and reviews, PR #2 workbench instructions, and PR #3 integration plan. Preflight was stable:

- main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- operations: `fd4a9a7b725b79174bb37d9dc9cb6b9112693643`
- Cycle 232 checkpoint blob: `1f796f723f938f7315394b36634d19f935839005`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`; GitHub review objects: 0
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`; GitHub review objects: 0
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`; GitHub review objects: 0
- rejected PR #180 remained frozen at `7ac39dea3c9e2169035a82ba4002ff27715e12e7`

No newer PR or active owner existed at cycle start. PR #181 was created as a fresh, separately versioned source candidate; main, PR #2, PR #180, operations and the carrier were not mutated.

## Actual specialist execution

Three task-scoped agents ran:

1. `/root/cycle233_workbench_cache_hardening`
   - team / role: `scientific_computing::computational_scientist`
   - interval: `2026-09-19T19:03:42Z–19:19:36Z`
   - ownership: source/test/workflow candidate only
2. `/root/cycle233_safety_review`
   - team / role: `safety_ethics_governance::skeptic_red_team`
   - first tool-call start was not exposed; end `2026-09-19T19:24:18Z`
   - verdict: `REJECT`
3. `/root/cycle233_metrology_review`
   - team / role: `metrology_verification::reproducibility_reviewer`
   - interval: `2026-09-19T19:21:46.059Z–19:25:39.833Z`
   - verdict: `REJECT`

Safety and Metrology reviewed the same frozen head independently and did not read each other's conclusions before returning.

## Candidate and implementation evidence

Branch: `feat/cycle233-workbench-cache-hardening`

Exact compare from the PR #2 base is ahead 2 / behind 0 and changes four paths:

- `.github/workflows/cycle233-workbench-cache-hardening.yml`: blob `046060f55538271b108e3db2672d7e7b6bcdd518`
- `research/operations/evaluation-authority.json`: blob `f1a05a99602d060ba96e1eb0fca06ce2190b38a7`
- `src/council/workbench.py`: blob `8e0b65a1d696e7153b5259b520553a934f8c40ad`
- `tests/test_workbench.py`: blob `8ad259f5106e7875b86a5daac31e7fa3a07ee4bc`

The candidate introduced descriptor-relative private cache containers, recorded metadata/counters, resource and cleanup deadlines, task-unique instance/path hashes, semantic receipt checks, external CI cache isolation and Cycle 232 regressions. It retained the real compile task and did not delete or ignore checkout-local cache files after execution.

Initial exact-head `85e0c4332752bccc746769bb2491f30e53b9346e` failed [run 35463770218](https://github.com/dev091/Project-Om/actions/runs/35463770218), job `105952164233`: focused seed steps passed, but the nested full replay used the wrong module path and direct CI Python dirtied the checkout. Failure artifact `10590612697` is 7,516 bytes with SHA-256 `a7cf9d20c271b08ce49a5659c28017fd6593b357a4d65f3d8e45199cf066d381`.

One diagnosed recovery changed only the test harness module path, authority binding and bounded external CI cache.

Recovery [run 35463917664](https://github.com/dev091/Project-Om/actions/runs/35463917664), job `105952555021`:

- direct frozen-head checkout and exact base/head/tree/blob assertions: PASS
- focused replay seed 23: `6/6` PASS
- focused replay seed 424242: `6/6` PASS
- compile: return code 0
- full repository gate: `148/148` PASS
- pre/post NUL status: zero bytes; SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`
- harness cache: 1,211 entries / 16,475,541 bytes / cleaned=true
- artifact `10590443346`: 7,873-byte ZIP, SHA-256 `dac67fd115bd1e7662cf7faeb6e5f137120effee3379580af1cc665f9fbfec5a`
- artifact internal hash manifest covered all 13 payload files
- seed logs were distinct; full log and semantic receipts were hashed

This exact-head software evidence is preserved but does not establish acceptance.

## Independent Safety review — REJECT

Safety verified the exact target, four blobs, run, job and artifact. Benign exact-source reproductions found:

- `nlink` is recorded but omitted from `_same_object`; an nlink-only mismatch is accepted;
- sibling symlink and hard-link residuals can be removed and reported `clean` instead of failing closed;
- a group/world-writable sibling directory can also be reported clean;
- leftover entries do not receive complete type, uid/gid, mode, dev, inode and link-count validation plus revalidation.

Descriptor operations, caller-environment isolation, ordinary resource/deadline tests, real compile and clean-tree CI evidence otherwise passed. Continuous identity, hard/symlink defense and unsafe-residual fail-close remain incomplete.

Required Safety remediation: bind nlink in every identity comparison; validate and revalidate every residual entry; fail closed on symlink, hard-linked, non-regular or unsafe-mode entries/directories; add both-seed regressions for those cases.

## Independent Metrology review — REJECT

Metrology independently verified the exact base/head/tree/blobs, downloaded artifact digest and its 13 internal hashes, both seed logs, all receipts, full log and clean status proofs. It then reproduced nine semantic false accepts:

1. transient cache permission change and restoration during the child was accepted;
2. transient cache inode rename/replacement/restoration was accepted;
3. transient entry-count overflow followed by deletion was accepted;
4. transient byte overflow followed by deletion was accepted;
5. a rehashed receipt with `cleanup.attempted=false` was accepted;
6. a rehashed receipt with cleanup duration beyond the limit was accepted;
7. a rehashed arbitrary path hash was accepted;
8. a rehashed contradictory all-zero final parent identity was accepted;
9. failure after owned-container creation but before cache creation left an unmeasured orphan container.

The cause is that metadata and resource accounting begins after child exit rather than measuring lifecycle peaks/invariants during execution. The semantic verifier validates shape/hash but does not bind several cross-field invariants. Focused and full validation also reuse one checkout and harness cache until final cleanup.

Required Metrology remediation:

- enforce or measure invariants and entry/byte peaks during execution; if strict host enforcement is unavailable, narrow the contract claim explicitly;
- bind cleanup attempted/duration/deadline, task-unique path hash and final-to-initial parent identity;
- descriptor-relative rollback for every partial creation stage with measured residual state;
- preserve raw per-task receipts for success and each failure class;
- execute seeds/full gate with independently cleaned caches/checkouts and before/after proofs.

## Gate state and dependency

- PR #181: open, draft, unmerged, frozen at reviewed head
- software CI: PASS and preserved
- source remediation acceptance: `REJECT`
- carrier update: blocked
- authority: `NONE / NON_AUTHENTICATING`
- source bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`
- main: untouched

The next ready task is a fresh, separately versioned PR #181 successor from the same PR #2 base. It must fail closed on all unsafe residual types and nlink-only changes, measure or enforce lifecycle peaks during the child, close semantic receipt cross-field invariants, roll back partial creation descriptor-relatively, isolate every validation case, and preserve per-task raw evidence. PR #181 and both independent rejections remain immutable and may not be relabelled accepted.
