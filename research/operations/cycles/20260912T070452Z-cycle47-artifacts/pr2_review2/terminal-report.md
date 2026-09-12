# PR #2 remediation-2 independent conformance review

## Lifecycle and ownership

- Cycle: `20260912T070452Z`
- Task: `phase1-workbench-remediation-2-review/ai_for_science::skeptic_red_team`
- Runtime identity: `/root/c47_pr2_review2`
- Started: `2026-09-12T07:37:11.782Z`
- Finished: `2026-09-12T07:42:23.721Z`
- Immutable target: PR #2 `620f0ae85f300702da2717efdfebe6fcfb7713f4`
- Target tree: `d82a495151da692f7f8b10ed0fac267bb60cf3f1`
- Main comparator: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Operations checkpoint: `c1a3a37a9350b6406611bdfd51f20b5166dcee51`
- Implementation artifacts commit: `48ee56499a4f8fb90204cdbb2ef66a5c1aefa7ba`
- Ownership respected: review output only under `cycle47/pr2_review2/`. No repository branch, operations state, PR metadata, merge, deployment, external contact, paid API, permission, credential, billing or physical action was performed.

## Decision

**`CONFORMANT_WITH_BOUNDED_DISSENT` for this software remediation review.**

All three preserved Cycle 47 blockers now fail closed, the original fourteen-case
control matrix remains green, and narrow benign variants did not find a new unsafe
acceptance or false rejection. This clears this task's independent skeptic
conformance dependency only. It does not certify security, scientific quality,
institutional capability or production readiness; Metrology replay is still
required before PR #2 can feed the combined integration candidate.

## Source and package authentication

- Connected GitHub re-confirmed PR #2 is open, draft, unmerged and still at exact
  head `620f0ae…`, based on unchanged main `9a6265a…`.
- GitHub identifies the exact target tree as `d82a4951…`. Commits are repository
  objects, not externally signed attestations.
- Authority manifest v2: Git blob `d04b63ff4eaf6bebea95c160ea845cb07f460d9f`,
  SHA-256 `e4c177c93a8df19b8a0440c0f47d21c47777fafbcc2ff6e7951f3134991c43d8`.
- Authority entries: **13/13 PASS** for declared SHA-256, byte size and Git blob.
- Implementation artifacts at operations commit `48ee564…`: **14/14 PASS** against
  the connected repository Git blobs and local SHA-256 values. This includes the
  original failed CLI receipt and the corrected successful CLI package.
- Local executable reconstruction commit `2a5d7ad…` has a different whole-tree ID
  (`dd032df…`) but carries every one of the 13 exact published authority-listed
  blobs. Local results are therefore attributed to those authenticated blobs;
  exact published-head whole-tree integration is attributed separately to CI.

## Execution evidence

After inspecting `AGENTS.md`, the workbench skill, authority manifest, policy,
implementation, tests and implementation receipts, the following were executed:

- `PYTHONDONTWRITEBYTECODE=1 python cycle47/pr2_review2/conformance_review.py`
  - Original matrix: **14/14 PASS**.
  - Narrow variants: **6/6 groups PASS**, representing ten concrete checks.
  - Zero unsafe accepts and zero false rejects.
- `python -m unittest -v tests.test_repository_trust tests.test_self_improvement tests.test_workbench`
  - **84/84 PASS**, zero failures/errors.
- `python -m unittest discover -s tests -v`
  - **130/130 PASS**, zero failures/errors.
- Exact-head GitHub Actions run `34680842768`, job `103519078983`
  - Success; **130/130 PASS**.
  - Generated merge `4f4c1c82…` explicitly pins PR head `620f0ae…` into unchanged
    main `9a6265a…`.

Command processes and CI are execution evidence, not independent model agents.

## Blocker and control results

1. Caller-populated Candidate metadata reports `source_revision_authenticated=false`
   unless the verified loader minted the opaque proof. Copying the proof to a
   changed version/callable is also rejected by the bound-identity unit control.
2. Removing `checkpoint.json` from the hashed artifact manifest and recomputing the
   ordinary report digest changes verification from true to false.
3. Inline `-c`, module `-m`, unlisted, escaping and source-mismatched Python entry
   points are all rejected before output creation. The authority-listed direct
   script succeeds and its receipt binds path, Git blob and SHA-256.
4. Timeout, output-limit, dependency-blocking and descendant-cleanup controls remain
   covered and passing in the affected/full suites.
5. The public Euler/Heun fixture remains `development_candidate_only`; it performs
   no scientific certification or production promotion.
6. A regressing candidate leaves the champion selected, the negative result is
   retained, and a wrong append-only ledger head is rejected.
7. The initial CLI failure remains preserved with report SHA-256
   `2eab59190f5fc9ef5b36f29545229914d40920753043d88ac3faf4a0b9d61421`;
   it was not overwritten or relabeled successful.

## Claims, assumptions, contradictions and falsifiers

- `CLM-WB-C47-R2-001` — Measured software output, grade A for bounded deterministic
  replay: all three preserved blocker paths and all earlier controls pass on the
  authenticated source/test blobs.
- `CLM-WB-C47-R2-002` — Source transcription, grade A for repository provenance:
  exact-head CI passes 130 tests on the generated merge that names both revisions.
  This is necessary software evidence only.
- `ASM-WB-C47-R2-001` — The connected private GitHub repository and operations
  branch are the authorized provenance stores. Their compromise is out of scope.
- `CON-WB-C47-R2-001` — The opaque candidate token is a process-local integrity
  boundary, not protection against malicious code already executing in the same
  interpreter. The runner remains for inspected trusted Python only.
- Dissent: repository Git hashes are not external signatures, and public evaluation
  data is not a protected holdout. No result here establishes generalization or an
  actual 1% improvement on a scientific workload.
- Falsifiers: any caller-only identity authenticates; any incomplete required
  artifact set verifies; any invalid entry point executes; an authority-listed
  valid entry point is falsely rejected; timeout/output/dependency controls regress;
  a negative candidate replaces the champion or disappears from the ledger; exact
  CI fails; or the PR head moves before downstream replay.

## Remaining gates

- PR #2 skeptic conformance dependency: **PASS with bounded dissent**.
- PR #2 Metrology replay: **still required** on exact head `620f0ae…`.
- PR #3 refresh/integration: **blocked** until Metrology completes and current source
  heads are pinned and revalidated.
- Vishnu/freeze: **not cleared** by this review.
- Mahesh: **digital-only**; no physical execution.
- Phase 1: **`IN_PROGRESS`**.

Next bounded task: Metrology independently authenticate and double-replay the exact
PR #2 head and this receipt before any PR #3 update.
