# Project Om Cycle 101 — authority join v6 candidate and failed-preserved Safety findings

## Outcome

Cycle 101 completed one dependency-ordered remediation and attempted exact-head independent review. Phase 1 remains `IN_PROGRESS`; no scientific/system gate was promoted.

## Actual specialist execution

1. `scientific_computing::computational_scientist`
   - runtime: `/root/cycle101_authority_join_v6`
   - task: `phase1-brahma-water-source-body-authority-join-6-remediation-1`
   - result: `PASS_BOUNDED_CANDIDATE_PENDING_FRESH_EXACT_HEAD_INDEPENDENT_SAFETY`
2. `safety_ethics_governance::skeptic_red_team`
   - runtime: `/root/cycle101_authority_join_v6_safety`
   - initial task: platform-filtered after authentication/supplied replay preparation; failed-preserved, not review evidence
3. Same Safety role, single permitted recovery:
   - generated a complete rejection artifact set, but runtime finalization again returned a platform-filter error
   - lifecycle status: failed-preserved; not accepted as an independent Safety completion

The lead assistant performed lifecycle publication, exact GitHub readback, candidate replay and fresh-harness reproduction. Command processes were not counted as independent agents.

## Preflight and ownership

- source operations head: `0ba490b9a9975c72ad15b6ed012614ad5d76da67`
- starting state blob/revision: `33016643c0304099fd3363726ba8bd12f0a5a0f9` / 246
- running operations at ownership check: 0
- main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`, draft/open, 0 reviews
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`, draft/open, 0 reviews
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`, draft/open, 0 reviews
- PR #32: `a9c38489f1556254e41b1bfc2e1ee608e6b5fa93`, draft/open, 0 reviews
- PR #29 `AGENTS.md` blob: `e58f6677f778f58f0df16ad537729c3da39879e1`
- PR #2 workbench skill blob: `793dd280bcb8c3d34155fb0c36629f004a9d9e0a`
- PR #3 integration plan blob: `d9ccb6b2d3a0fbb592d91038ed599bffaa1f5ac8`

## v6 candidate

Draft PR #33 remains unmerged.

- exact head: `a05ac6dc769885ff91b111b51978efa2e7f43377`
- tree: `55f99fc33f5e5bd0f46e6a1541809b5005fedf92`
- payload commit/sole parent: `6b8be87ea0cba87755c246367044b7d87063d4ae`
- manifest blob: `48ebcf663a90844d46371e249c50fffcf54e793e`
- manifest SHA-256: `ddb3251b6347b62d021ff8c9d88f0965cc820502421d9a4655618b92472caeea`
- canonical payload root: `fd67a93b37d2ef2ae6fbe82543a743ebfbd1cc11a31b716c66cdb77be6e3ec03`
- GitHub readback: 71/71 payloads plus manifest exact

Executed evidence:

- candidate: 220/220 ×2; retained v5 206/206 and 14/14 new regressions/controls
- retained matrices: 92/92 ×2, 67/67 ×2 and 31/31 ×2
- total case executions: 820
- unsafe accepts / false rejects / untyped errors / FD delta: 0 / 0 / 0 / 0
- all eight commands exited 0 within 30 s / 262,144 stdout / 65,536 stderr limits
- lead replay reproduced all paired receipt hashes byte-identically

The failed preliminary 30/31 caller-selected-authority case and preliminary invalid manifest remain preserved and excluded from acceptance.

## Safety disposition

The recovery artifact set authenticated the exact commit/tree/sole parent, manifest, all 71 payload identities and canonical root. Supplied replays matched the candidate evidence. Its fresh matrix reported:

- 33/52 matched ×2
- 19 unexpected accepts
- 0 false rejects
- 0 untyped errors
- FD delta 0
- byte-identical receipt SHA-256 `f4d1f3f6d05a7c7c87c7b7c92725f9c1d1ba1e89fe91af79691df9f20b91f17d`

Eight grouped findings are preserved:

1. `C101-SAF-V6-001`: escaped lone surrogate accepted.
2. `C101-SAF-V6-002`: finite-token float overflow materializes non-finite values.
3. `C101-SAF-V6-003`: Windows reserved device basenames accepted.
4. `C101-SAF-V6-004`: trailing-dot, trailing-space and alternate-stream aliases accepted.
5. `C101-SAF-V6-005`: C1, bidi and separator-confusable path characters accepted.
6. `C101-SAF-V6-006`: symlinked repository config accepted inside claimed boundary.
7. `C101-SAF-V6-007`: loose-object symlink/hardlink indirections accepted.
8. `C101-SAF-V6-008`: internal objects directory can be substituted after validation.

Evidence publication:

- failed-preserved Safety evidence head: `2506793724829f108104db2bb40151debb25562e`
- manifest blob: `d965405ef276a815164692cccca1bb1ea6ee58e0`
- manifest SHA-256: `fb7ddfc1019575616ea9502bcb8d88bd3518aab6063f4b810b5cbf181124e84d`
- 122/122 payloads plus manifest exact-readback
- canonical root: `6d29bfbbc8a63d48f3e2c2b662bf0c7dc53873031572a1ad78fb443273604d06`

Because the specialist runtime finalized with a platform-filter error, these artifacts are not accepted as a successful independent Safety review. Lead replay at operations head `86fb08bccb6842e70f8008428bfde4ea51ff46da` reproduced 33/52 ×2, the same grouped blockers and exact receipt bytes; its manifest blob is `0555b5a927317231db2c555486bbf03202499b04`.

## Gate and ledger disposition

- source bodies authenticated / accepted mappings / publishable bodies: 0/4
- raw body publication / gate promotions: 0 / 0
- Phase 1: `IN_PROGRESS`
- RPV-009 operationally blocking
- System Safety / Vishnu / freeze: rejected
- Mahesh: `DIGITAL_ONLY`
- Metrology: blocked; no accepted independent v6 Safety pass
- terminal ledger: 196 completed, 83 failed, 13 queued, 0 running

## Next ready task

Implement a separately versioned v7 recovery for `C101-SAF-V6-001..008`, retaining v6 and all supplied/fresh matrices. Publish an exact head, then perform a new independent Safety review. Do not start Metrology unless that exact-head review genuinely passes.
