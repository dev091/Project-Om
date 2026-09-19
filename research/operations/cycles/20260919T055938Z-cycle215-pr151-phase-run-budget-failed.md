# Cycle 215 — PR #151 phase-run budget failure

- Cycle ID: `20260919T055938Z-cycle215-pr151-phase-run-budget-failed`
- Lifecycle state: `failed_after_single_diagnosed_retry`
- Overall verdict: `FAIL_CLOSED_ZERO_SUCCESSFUL_RECEIPTS`
- Scope: non-authenticating Phase 1 integration-mode software evidence only
- Initial candidate: draft PR #150, head `c8c8a1be2843c551249fb2c2a935f7d329d0b9bf`
- Recovery candidate: draft PR #151, head `9c66cb4c0a0911c19927e6752ec87926e0a92466`
- Recovery tree: `a12a3fc241741ca01da8bdbe9c18ff0c77ec3dd0`
- Sole parent / exact main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Successful receipts: `0`
- Authority: `NONE / NON_AUTHENTICATING`
- Merge readiness: `REJECTED`

## Continuity and ownership

This cycle continued from failed Cycle 214 operations commit
`c013f06bca70a093d594cdd8e4d6dfd184391b51` and checkpoint
`research/operations/cycles/20260919T051956Z-cycle214-pr149-snapshot-budget-failed.md`
at blob `c465ac0b2e29330702407f63916d3b867640ba36`, whose exact Git tree
entry is 6,669 bytes.

The lead assistant reread current main plan/status/council/research-council skill,
the operations contract and Cycle 214 checkpoint, exact PR #2 AGENTS/workbench
instructions, and exact PR #3 integration plan. Live refs remained main
`9a6265a5...`, PR #1 `934fc019...`, PR #2 `5bdfbc6...`, PR #3
`d2800e79...`, PR #149 `ac026459...`, and operations `c013f06b...`.
The inspected PRs were open drafts with zero submitted reviews. Operations exactly
matched the expected Cycle 214 commit before this single-writer publish.

## P1-I44 — implementation and one diagnosed retry

- Team / role: `scientific_computing::computational_scientist`
- Runtime ID: `/root/cycle215_phase_deadline_impl`
- Runtime window: `2026-09-19T05:48:14Z–05:58:18Z`
- Lifecycle result: `failed_after_single_diagnosed_retry`

The implementation retained descriptor-relative source-`.git` traversal,
private read-only snapshot modes, stable source/copy identities, serialized
query-interval child fingerprints, bounded chunked I/O and scans, hard-link and
Unicode-declaration rejection, fail-closed cleanup, and exact repository-derived
Cycle 197–214 ledger identities. It introduced exact typed exclusive construction,
identity-recheck, Git-query and aggregate budgets with deterministic counters.
PR #148 and PR #149 failures remain unchanged negative evidence.

### Initial PR #150 — retained failure

- URL: https://github.com/dev091/Project-Om/pull/150
- branch: `cycle215-phase-scoped-snapshot-budgets`
- head: `c8c8a1be2843c551249fb2c2a935f7d329d0b9bf`
- tree: `a0cfe9f8af86516b6287b75bd9e3c0c243293046`
- exact sole parent: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- diff: 11 additive files, `+5812/-0`, one commit, one ahead / zero behind
- local: `py_compile` PASS; focused 84/84 PASS under seeds 23 and 424242
- dedicated run `35424926122`, job `105849101259`: focused 84/84
  PASS twice, then `REJECT:ANCESTRY_WALL_TIME_BUDGET_EXCEEDED`
- core run `35424926047`, job `105849100798`: 125/125 PASS
- successful receipts: 0
- failure artifact `10578308688`: 20,825,796 bytes, ZIP SHA-256
  `45a3eadefffa4f02c468608d15db800f95c276918d9a966173374328ac9c9716`

Diagnosis: full descriptor-bound identity scans around many exact-object queries
consumed the retained exclusive ancestry wall-time. The candidate failed closed.

### Sole recovery PR #151 — terminal failure

- URL: https://github.com/dev091/Project-Om/pull/151
- branch: `cycle215-phase-scoped-snapshot-budgets-recovery-1`
- head: `9c66cb4c0a0911c19927e6752ec87926e0a92466`
- tree: `a12a3fc241741ca01da8bdbe9c18ff0c77ec3dd0`
- exact sole parent: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- diff: 11 additive files, `+5894/-0`, one commit, one ahead / zero behind
- local: `py_compile` PASS; focused 85/85 PASS under seeds 23 and 424242
- dedicated run `35425199860`, job `105849815484`: focused 85/85
  PASS twice, then the first verifier execution rejected with
  `REJECT:GIT_SNAPSHOT_PHASE_RUN_BUDGET_EXCEEDED:git_query_interval`
- core run `35425199779`, job `105849815169`: 126/126 PASS
- successful receipts: 0
- exact-input tar: not created
- failure artifact `10578574044`: 20,825,796 bytes, ZIP SHA-256
  `ce878a898fa440f44dc5d97c33590d272c2b4bb9fe69af39d1c89afbad749d4`

The artifact contained only the exact CPython archive (20,820,300 bytes,
SHA-256 `5c8462af5790baf43a321a1559dbe0db06d1be4300fb85fb53c40060668e548a`)
and trusted bootstrap (4,336 bytes, SHA-256
`d446cedf61947f36b49a6ade8867d34d42cd548d8547b92e4f97c0f66240e66f`).

The recovery kept full identity scans at validation phase boundaries and narrowed
per-query checks to the symbolic HEAD target and exact control roots. This removed
the first wall-time failure but exposed a closed-contract inconsistency: every
exact-object query opens a `git_query_interval` phase run. Canonical ancestry
requires more than `max_phase_runs=4096`, while the same contract permits up to
`max_git_queries=16384`. The verifier correctly failed closed before receipt.

Exact PR #151 changed source blobs, all mode 100644:
- workflow `166b3c870f5d0dc4a294a0f82804252c6a1ba770`, 10,654 bytes
- verifier `63957f7c0bbf836d1652e2f93caf995b958503f4`, 125,165 bytes
- tests `89d13b48ee4838ddd4220f28698482f70c012697`, 95,142 bytes
- contract JSON `60d1332f6c8c7b82bbd3fed188c0e86439533af3`, 24,441 bytes
- contract Markdown `8b3da177f318e559a17958cac9bf4e12864f6255`, 32,531 bytes
- six exact manifests retained as separate repository blobs

The lead assistant independently verified both draft PR heads, exact single-main
ancestry and additive diffs, zero reviews, workflow/job step conclusions, actual
84/84, 85/85, 125/125 and 126/126 log lines, both rejection literals, artifact
metadata, and unchanged source/main/operations refs before publication.

## Dependency handling

Safety and Metrology were not launched because neither PR produced a successful
receipt. Green focused/core tests cannot substitute for a successful immutable
receipt or independent exact-head review. No second retry occurred.

No merge, review submission, retarget, force-push, main modification, deployment,
external message, permission/billing/credential change, paid API or physical
action occurred.

## Decision and next bounded task

Cycle 215 failed safely. The next fresh-main successor must define phase-run
accounting consistently with per-query Git intervals: either distinguish phase
transitions from interval instances or use a separately typed interval count
closed against the Git-query cap. It must add exact-boundary and one-over
regressions, preserve all ancestry/query/time limits and every prior attack
regression, and must not weaken or remove fail-closed identity checks. A successful
immutable receipt must precede Safety and Metrology review.

## Gate truth

- `main`: untouched at `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- source bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- receipt authority: `NONE / NON_AUTHENTICATING`
- Phase 1: `IN_PROGRESS`
- merge readiness: `REJECTED`
