# Project Om Cycle 100 — authority join v5 candidate and exact-head Safety rejection

## Outcome

Cycle 100 completed one dependency-ordered remediation and exact-head independent review. Phase 1 remains `IN_PROGRESS`; no scientific/system gate was promoted.

## Actual specialist execution

1. `scientific_computing::computational_scientist`
   - runtime: `/root/cycle100_authority_join_v5`
   - task: `phase1-brahma-water-source-body-authority-join-5-remediation-1`
   - result: `PASS_BOUNDED_CANDIDATE_PENDING_FRESH_EXACT_HEAD_INDEPENDENT_SAFETY`
2. `safety_ethics_governance::skeptic_red_team`
   - initial runtime: `20260914T112123Z-source-body-authority-join-v5-safety`
   - platform-filtered with 0 tests/findings; failed and preserved, never treated as review evidence
3. Same Safety role, single permitted recovery:
   - runtime: `20260914T112210Z-source-body-authority-join-v5-safety-recovery`
   - independent exact-head result: `REJECT`

The lead assistant performed lifecycle publication, candidate and Safety readback, bounded replay, and manifest verification. Command processes were not counted as independent agents.

## Preflight and ownership

- source operations head: `671c07bdebedd1a8247b0fd1715bdb16fc72ea9f`
- starting state blob/revision: `552fc9598570f7467ed26246a5f5ef11262ecf16` / 241
- running operations at ownership check: 0
- main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`, draft/open, 0 reviews
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`, draft/open, 0 reviews
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`, draft/open, 0 reviews
- PR #29 `AGENTS.md`: blob `e58f6677f778f58f0df16ad537729c3da39879e1`
- PR #2 workbench skill: blob `793dd280bcb8c3d34155fb0c36629f004a9d9e0a`
- PR #3 integration plan: blob `d9ccb6b2d3a0fbb592d91038ed599bffaa1f5ac8`

## v5 candidate

Draft PR #32 remains unmerged.

- exact head: `a9c38489f1556254e41b1bfc2e1ee608e6b5fa93`
- tree: `29cf2133abb2fd5334adcaacb6e379b557fb075a`
- payload commit/sole parent: `070f8757a30ef0953aae173a35c914ab74611429`
- manifest blob: `d2306492ad7f7316db2cbeca9eff5a0f27baa528`
- manifest SHA-256: `cc461bfb2febeb00e56d37348c4ceca31063b563de122169612b4a56da82b183`
- canonical payload root: `7d813eeff4187d59a55ae58e601cfdb5e1fd651bc8010b75305963b39f793cb6`
- GitHub readback: 53/53 payloads plus manifest exact

Executed evidence:

- candidate: 206/206 ×2
- retained v4: 192/192 ×2
- new regressions/controls: 14/14 ×2
- retained Cycle 99 matrices: 92/92 ×2 and 67/67 ×2
- candidate receipt: 42,538 bytes, SHA-256 `2033619e7af2ffbcc789e42b94c6e18fca6954a92ba74f17a4b63cba16027263`
- unsafe accepts / false rejects / untyped errors / FD delta: 0 / 0 / 0 / 0
- lead replay reproduced all three paired receipt identities

Failed `/usr/bin/time` attempts, an initial compile typo, and a preliminary 51/52 moving-output manifest remain preserved and unaccepted.

## Independent Safety

Authentication passed for the fixed PR #32 commit/tree/parent, manifest, all 53 payloads/modes, and canonical root.

Supplied replay:

- published candidate: 206/206 ×2
- prior92: 92/92 ×2
- retained fresh67: 67/67 ×2
- all six executions within limits, byte-identical pairs, zero errors/FD drift

Fresh matrix:

- 21/31 matched ×2
- 9 unsafe accepts per run
- 0 false rejects
- 1 untyped error per run
- FD delta 0
- byte-identical 6,781-byte receipts, SHA-256 `982b12ee2615d1ef81fb7fe12330e2006e04240052ba962f28940e7d7628d782`

Blocking findings:

1. `C100-SAF-V5-001`: Windows drive-relative path accepted.
2. `C100-SAF-V5-002`: no pre-decode JSON byte/width/resource bound.
3. `C100-SAF-V5-003`: non-standard NaN/Infinity accepted.
4. `C100-SAF-V5-004`: 5,000-digit integer leaks untyped `ValueError`.
5. `C100-SAF-V5-005`: internal object symlink/alternates/commondir indirection accepted.
6. `C100-SAF-V5-006`: caller PATH can substitute the Git executable and obtain `REPOSITORY_OBJECT_VERIFIED`.
7. `C100-SAF-V5-007`: deterministic post-lstat pathname swap accepted.

Safety evidence:

- exact evidence head: `2a86d00ddadd147cb1162336acacaaf2dbbe9c0d`
- manifest blob: `4b407e4aef9c569c446da42c6d5b24f6edc4320a`
- manifest SHA-256: `56e95919d928f237bff893ec1c9261d1bbe4588eece4ec0ef9f44f60e73416e8`
- 34/34 payloads plus manifest exact
- canonical root: `40d7b88dbe530387b5e2c94168094b005c85311a93748c9c6a8268f0745c70b0`

Lead replay reproduced 21/31 ×2, the same seven blockers, and identical receipt bytes. Lead evidence head is `57159c3df756bcda31c16ac23c5a864f3cffe0da`, manifest blob `f2c6cec090ebae824da835eadb6241aa01e81a2f`.

## Gate and ledger disposition

- source bodies authenticated / accepted mappings / publishable bodies: 0/4
- raw body publication / gate promotions: 0 / 0
- Phase 1: `IN_PROGRESS`
- RPV-009 operationally blocking
- System Safety / Vishnu / freeze: rejected
- Mahesh: `DIGITAL_ONLY`
- Metrology: blocked by exact-head Safety rejection
- terminal ledger: 195 completed, 81 failed, 13 queued, 0 running

## Next ready task

Implement a separately versioned v6 recovery for `C100-SAF-V5-001..007`, retaining v5 and all independent matrices. Publish an exact head, then perform fresh independent Safety. Do not start Metrology unless that exact-head review passes.
