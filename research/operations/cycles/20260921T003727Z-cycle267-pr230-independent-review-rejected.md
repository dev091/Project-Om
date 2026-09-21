# Cycle 267 — PR #230 independent P1-W01 recovery review rejected

- Cycle: 267
- State: completed / fail-closed
- Completed: 2026-09-21T00:37:27Z
- Candidate: draft PR #230
- Exact head: `dec80b32a355307c1e35fa56ce68d261e603076a`
- Exact tree: `45d4024d9fe658314275d906967c9de16f41a596`
- Base: PR #2 head `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- Independent verdict: **REJECT**

## Actual specialist execution

1. `ai_for_science::computational_scientist`
   - Runtime: `/root/cycle267_pr2_workbench_recovery`
   - Implemented the bounded F1–F7 recovery candidate and published PR #230.
2. `ai_for_science::reproducibility_reviewer`
   - Runtime: `/root/cycle267_p1w01_recovery_review`
   - Independently replayed and challenged the frozen exact head.

The lead assistant independently checked the exact PR state, CI logs, immutable anchor and downloaded artifact digest/checksum closure.

## Reproducibility evidence

- Exact-head CI run: `35547276535`, job `106175329873`
- Candidate CI: focused `10/10 ×2`, full `149/149`, clean checkout before and after
- Independent fresh checkout: focused `10/10`, full `149/149`, clean before and after
- Artifact `10617430142`: 27,617 bytes, 22 files
- Independently downloaded ZIP SHA-256: `7af97624a67f3f20b48eca0b13611c8f7a1fd2b3197b1d0ee85afa0616a06f95`
- ZIP integrity: PASS; outer checksums `21/21`; inner checksums `14/14`
- Immutable anchor commit: `506deb0aca4c4837125fc37a4223d164e7ae7f48`
- Anchor blob: `8834b346655c70e63a37a889d03ab9cc0a89f51e`
- Independent review commit: `607cac7933a6aa157d500ead34d066bdca680b4b`
- Review blob: `e8deb860d99122f4a84b17a4303f4a9e839dbf30`
- Challenge matrix: `15/19` behaved as required; `4` false accepts

The initial head `f4adb843790dd6f8c54541e518e45dfb53cc7213`, run `35546889482`, and artifact `10616833662` remain retained as a rejected negative result. They were not relabelled.

## False accepts and open findings

1. The full CLI accepted a caller-selected external allocation with a caller-supplied matching digest. Allocation identity is not fixed by repository authority.
2. An empty observed dependency closure was accepted and could mint a frozen candidate identity.
3. A caller-created object carrying `verified=True` could mint a frozen identity for a nonexistent callable.
4. Two fresh ledger copies consumed the same `30/30` validation identities, shared parent `3f519c337801911e063c2169f1de661cf77cb2495ab0fde9e7ce8c3bd9a192b5`, and produced sibling sequence-2 heads.

Therefore Cycle 266 findings F1, F2 and F3 remain open. Green software tests and the synthetic 98.44% measured fixture improvement do not establish trustworthy evaluator governance, production readiness or scientific capability.

## Gate truth and next task

- P1-W01 recovery: **REJECTED**
- PR #230: open, draft, unmerged, frozen; do not rerun unchanged
- Cycle 265 bounded source/run trust acceptance: unchanged
- Source bodies: `0/4` verified
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`

Next: create a fresh PR #2-based successor whose evaluator resolves allocation path and bytes only from verified repository authority, requires the concrete verifier-minted authority type, binds the complete observed dependency closure, and consumes an operations-backed current single-writer ledger/history that rejects case replay and sibling forks. Add all four false-accept regressions, then repeat exact-head independent review. Do not update PR #3 until a reviewed source head passes.
