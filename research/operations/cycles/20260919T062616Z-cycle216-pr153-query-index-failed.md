# Cycle 216 — PR #153 query-index recovery failed

- Cycle ID: `20260919T062616Z-cycle216-pr153-query-index-failed`
- Lifecycle state: `failed_after_single_diagnosed_retry`
- Overall verdict: `FAIL_CLOSED_ZERO_SUCCESSFUL_RECEIPTS`
- Scope: non-authenticating Phase 1 integration-mode software evidence only
- Initial candidate: draft PR #152, head `16b3858cb4c099384663934b71d460d4b7a1bc34`
- Recovery candidate: draft PR #153, head `27744d0e847b8915cd6aa108bb041d35ff62697e`
- Recovery tree: `6e1c858d5a915e5fb3978db3608e638a9c134d52`
- Sole parent / exact main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Successful receipts: `0`
- Authority: `NONE / NON_AUTHENTICATING`
- Merge readiness: `REJECTED`

## Continuity and ownership

This cycle continued from failed Cycle 215 operations commit
`40cb4802e7c29edffbb790aee65b2df58decfe12` and checkpoint
`research/operations/cycles/20260919T055938Z-cycle215-pr151-phase-run-budget-failed.md`
at blob `d54b72fb3ae3751741df4e1dcf8b8e3386b5a0dc`, exact Git-tree size
7,045 bytes.

The lead assistant reread current main plan/status/council/research-council skill,
operations contract and Cycle 215 checkpoint, exact PR #2 AGENTS/workbench
instructions, and exact PR #3 integration plan. Live refs remained main
`9a6265a5...`, PR #1 `934fc019...`, PR #2 `5bdfbc6...`, PR #3
`d2800e79...`, PR #151 `9c66cb4c...`, and operations `40cb4802...`.
The inspected PRs were open drafts with zero submitted reviews. Operations exactly
matched the expected Cycle 215 commit before this single-writer publish.

## P1-I45 — implementation and one diagnosed retry

- Team / role: `scientific_computing::computational_scientist`
- Runtime ID: `/root/cycle216_interval_accounting_impl`
- Runtime window: `2026-09-19T06:05:29Z–06:25:13Z`
- Lifecycle result: `failed_after_single_diagnosed_retry`

The candidate separated semantic phase-run accounting from serialized Git-query
intervals and closed the interval cap against the 16,384 Git-query cap. It added
int-only type/range/cross-field validation, exact-boundary and one-over tests,
deterministic receipt counters, and the exact repository-derived Cycle 215 ledger.
All descriptor, snapshot, identity, ancestry, time, I/O, nlink, Unicode and cleanup
controls remained enabled. PR #150 and #151 failures remain negative evidence.

### Initial PR #152 — retained failure

- URL: https://github.com/dev091/Project-Om/pull/152
- branch: `cycle216-query-interval-accounting`
- head: `16b3858cb4c099384663934b71d460d4b7a1bc34`
- tree: `1926124d6da687860df961fa99450628375e098e`
- exact sole parent: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- diff: 11 additive files, `+6071/-0`, one commit, one ahead / zero behind
- local: `py_compile` PASS; focused 89/89 PASS twice; discovery 89/89 PASS
- dedicated run `35426052041`, job `105852065114`: focused 89/89 PASS
  twice, then `REJECT:GIT_SNAPSHOT_GIT_QUERY_INTERVAL_BUDGET_EXCEEDED`
- core run `35426052108`, job `105852065239`: 130/130 PASS
- successful receipts: 0; exact-input tar absent
- failure artifact `10579540195`: 20,825,796 bytes, ZIP SHA-256
  `0f14658fa6b6a09c8b63c5c714f8853266ba347bbfcffff0f877b571e7fb2cf8`

Diagnosis: fixing the accounting inconsistency exposed the real query volume.
Overlapping ancestry proofs repeatedly queried identical immutable commits and
checkpoint paths, exceeding the unchanged 16,384 query/interval cap.

### Sole recovery PR #153 — terminal failure

- URL: https://github.com/dev091/Project-Om/pull/153
- branch: `cycle216-query-interval-accounting-recovery-1`
- head: `27744d0e847b8915cd6aa108bb041d35ff62697e`
- tree: `6e1c858d5a915e5fb3978db3608e638a9c134d52`
- exact sole parent: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- diff: 11 additive files, `+6217/-0`, one commit, one ahead / zero behind
- local: `py_compile` PASS; focused 91/91 PASS under seeds 23 and 424242;
  discovery 91/91 PASS
- dedicated run `35426356995`, job `105852889458`: focused 91/91 PASS
  twice, then `REJECT:GIT_SNAPSHOT_GIT_QUERY_INTERVAL_BUDGET_EXCEEDED`
- core run `35426357000`, job `105852889376`: 132/132 PASS
- successful receipts: 0; exact-input tar absent
- failure artifact `10577964243`: 20,825,796 bytes, ZIP SHA-256
  `62cc0de1d7d41fb4c256d7a45dec26074701150ec62dfca44b5bd53d5f4dd41d`

The recovery added verification-local immutable-snapshot commit/path identity
caches with tuple/copy protection, no cross-run sharing, and unchanged security
and resource limits. Commit identity caching reduced repeated queries but was
insufficient: each distinct checkpoint path still issued a separate `ls-tree`
query for every commit across overlapping ancestry proofs.

Exact PR #153 tree entries, all mode 100644:
- workflow `166b3c870f5d0dc4a294a0f82804252c6a1ba770`, 10,654 bytes
- tests `cccc765aa9634c91ae3dc052fec1a68b165132e6`, 102,045 bytes
- verifier `6f154753563eb575ef7bfdd6077a1ed45b2e9991`, 129,898 bytes
- contract JSON `8fc3d222ee4eb076042aaad0a8acbd2a2fe9279f`, 24,979 bytes
- contract Markdown `319f445ddae784cf78c55ec72993538a142bd722`, 35,959 bytes
- six exact manifests retained as separate repository blobs

The lead assistant independently verified both draft PR heads, exact single-main
ancestry and additive diffs, zero reviews, workflow/job conclusions, actual
89/89, 91/91, 130/130 and 132/132 log lines, rejection literals, artifact
metadata, and unchanged main/operations refs before publication.

## Dependency handling

Safety and Metrology were not launched because neither PR produced a successful
receipt. Green focused/core tests cannot replace a successful immutable receipt.
No second retry occurred.

No merge, review submission, retarget, force-push, main modification, deployment,
external message, permission/billing/credential change, paid API or physical
action occurred.

## Decision and next bounded task

Cycle 216 failed safely. The next fresh-main successor should build one bounded
per-commit checkpoint-prefix membership index from the immutable snapshot and
share it across all path-absence proofs. Index construction, retained size,
entries, paths, bytes and queries must be explicitly bounded; malformed trees,
duplicate/conflicting entries, prefix confusion, cache/index mutation and
boundary/one-over cases must fail closed. Each proof must preserve its independent
node/edge/time accounting and the global query cap must remain unchanged. A
successful immutable receipt must precede independent Safety and Metrology review.

## Gate truth

- `main`: untouched at `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- source bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- receipt authority: `NONE / NON_AUTHENTICATING`
- Phase 1: `IN_PROGRESS`
- merge readiness: `REJECTED`
