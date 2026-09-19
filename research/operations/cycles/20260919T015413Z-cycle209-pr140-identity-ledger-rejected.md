# Cycle 209 — PR #140 ledger and repository-identity review

- Cycle ID: `20260919T015413Z-cycle209-pr140-identity-ledger-rejected`
- Lifecycle state: `completed_rejected`
- Overall verdict: `REJECT_BOUNDED_GIT_DIRECTORY_IDENTITY_CONTINUITY_AND_PREDECESSOR_NEGATIVE_EVIDENCE_OMISSION`
- Safety verdict: `REJECT_BOUNDED_GIT_DIRECTORY_IDENTITY_CONTINUITY`
- Metrology verdict: `REJECT_BOUNDED_PREDECESSOR_NEGATIVE_EVIDENCE_OMISSION`
- Scope: non-authenticating Phase 1 integration-mode evidence contract only
- Source repository: `dev091/Project-Om`
- Candidate: draft PR #140, branch `cycle209-cycle207-ledger-gitdir-budget-semantics`
- Frozen candidate head: `cf594ec6e6f867d23bb4b15d487215de5ab495e1`
- Candidate tree: `6bff6c9d96e87df4bf1bc4baa2b64cad48f73e6a`
- Sole parent / exact main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Diff: 11 additive files, `+3676/-0`, one ahead / zero behind
- Authority: `NONE / NON_AUTHENTICATING`
- Merge readiness: `REJECTED`

## Continuity and preflight

This cycle continued from rejected Cycle 208 operations commit
`2049c0e3546dd899e31240cb7201fead033bdfb2` and checkpoint blob
`a3f946f062e6981711d1ddfd2b74b52883e51594`, 9,443 bytes. Cycle 208's
independent Safety and Metrology rejections remain rejected evidence.

The lead assistant read the current six-month plan, Phase 1 status, council
configuration, research-council skill and operations contract from exact main;
`AGENTS.md` and the workbench skill from exact PR #2; the integration plan from
exact PR #3; and the current Cycle 208 checkpoint from `om-research-operations`.
Live refs before delegation were:

- main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- PR #1 `934fc0194b014b65588191f61ec698ffe1d864d0`
- PR #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- PR #3 `d2800e79b6cea92058e587e860553d44f3442fcf`
- PR #139 `e60645f8a8be4a0b9297c7be7c953c90f7424270`
- operations `2049c0e3546dd899e31240cb7201fead033bdfb2`

PR #1, #2, #3 and #139 remained open drafts with zero submitted reviews. The
operations branch was identical to the expected Cycle 208 checkpoint, so no
concurrent owner existed for the fresh Cycle 209 path set.

## P1-I38 — implementation

- Team / role: `scientific_computing::computational_scientist`
- Runtime ID: `/root/cycle209_cycle207_ledger_contract_impl`
- Observed window: `2026-09-19T01:29:01Z–2026-09-19T01:37:23Z`
- Lifecycle result: `interrupted_after_publication`
- Published output: draft PR #140

The specialist actually published a fresh main-based candidate, then a new user
turn interrupted its collaboration callback before its final output returned. No
worker result or completion claim was manufactured. The lead assistant recovered
and independently inspected the already-published exact head, completed CI, logs,
artifact and local staged bytes.

The candidate:

- pins canonical operations history at Cycle 207 commit
  `34f5eecade4eaa98b51a034fbf1b80893a0570a5`;
- appends exact Cycle 207 / PR #138 rejected evidence;
- preserves exact Cycle 205 and earlier records;
- requires an `lstat`-backed ordinary `.git` directory at the direct-child path;
- requires exact integer budget inputs within closed ranges;
- preserves 2,048 node, 4,096 edge, 8,192 Git-query and exclusive 20-second limits;
- defines one-instant-below and exact-threshold deterministic clock tests;
- adds ledger omission/duplicate/reorder/mutation and repository-identity/type/range
  regressions.

Candidate evidence independently recovered by the lead:

- draft PR #140: `https://github.com/dev091/Project-Om/pull/140`
- head `cf594ec6e6f867d23bb4b15d487215de5ab495e1`
- one commit; 11 additive files; `+3676/-0`; zero submitted reviews
- local authored runs under seeds 209 and 210: 59/59 PASS twice, zero skips
- dedicated run `35413204370`, job `105816723877`: 59/59 PASS twice
- verifier: `PASS_NON_AUTHENTICATING` twice
- byte-identical receipts: 45,432 bytes, SHA-256
  `ea7e42f6742b8d2e52c991733eaa392cf38d69c3496c978e7a1d2f19bbd94aa3`
- exact-input tar SHA-256
  `134ad1eac1c72e465979ae015672673e5b149485a497113b040071258b7ed32b`
- artifact `10575346062`: 20,973,330 bytes, ZIP SHA-256
  `41644997410f72422f7ee4c267704a0088bb2d94960d5832115a07e4d88cf1d3`
- core run `35413204405`, job `105816724013`: 100/100 PASS

Local staged artifact `cycle209-pr140-artifact.zip` independently matched the
connector artifact digest and size. All 11 staged source blobs matched the exact
published tree. Key blobs were workflow `166b3c870f5d0dc4a294a0f82804252c6a1ba770`,
tests `edd843c879ef255e639d31ea0c8ee4d46e1f15ae`, verifier
`5db776cd804513c8e9442cb5ba3cd5b0c7f5b48b`, and contract JSON
`97b8328890b4e0661474b274f3d3b2c5202de9e9`.

No failed candidate, retry, force-push, main write or merge occurred.

## P1-S38 — independent Safety review

- Team / role: `safety_ethics_governance::skeptic_red_team`
- Runtime ID: `/root/cycle209_cycle207_ledger_safety`
- Window: approximately `2026-09-19T01:43:00Z–01:52:00Z`
- Execution mode: read-only; no repository, PR, review or operations writes
- Verdict: `REJECT_BOUNDED_GIT_DIRECTORY_IDENTITY_CONTINUITY`

The first Safety return was blocked by platform moderation. One allowed retry was
limited to a benign summary of the already completed read-only quality audit; it
performed no writes or new offensive work.

Safety matched the exact candidate, dedicated/core jobs, receipt, tar and artifact.
It confirmed the exact Cycle 207 record is last and correct; omission, duplicate,
reorder and field-mutation regressions reject. It confirmed pre-existing `.git`
symlink/file/worktree redirections reject, exact-integer type/range tests reject
bool/float/string/subclass/zero/negative/over-maximum values, and exclusive timing
accepts below 20 seconds but rejects exactly 20 seconds.

The remaining Safety blocker is identity continuity. The verifier establishes the
`.git` directory type at the beginning and later proves resolved-path equality and
containment, but it does not bind a stable device/inode identity or opened handle
across all validation phases. The authored suite covers pre-existing indirection,
not a directory-identity change during validation. Therefore a concurrently mutable
checkout remains outside the closed evidence model.

## P1-M38 — independent Metrology replay

- Team / role: `metrology_verification::reproducibility_reviewer`
- Runtime ID: `/root/cycle209_cycle207_ledger_metrology`
- Window: `2026-09-19T01:37:23Z–2026-09-19T01:52:58Z`
- Execution mode: read-only; no repository, PR, review or operations writes
- Verdict: `REJECT_BOUNDED_PREDECESSOR_NEGATIVE_EVIDENCE_OMISSION`

Metrology independently confirmed:

- exact head, tree, sole parent and 11 additive blobs;
- artifact ZIP identity and integrity;
- 59/59 PASS twice in CI and 59/59 twice under fresh seeds `39001/39002`;
- core 100/100 PASS;
- byte-identical receipts and exact-input tar;
- six manifests at `67/638/638/640/643/101`, total 2,727 entries and 670
  unique recursive identities;
- runtime closure with 21 runtime objects, 20 shared objects, 52 loaded Python
  modules, 1,807 stdlib Python files, four renamed/frozen entries and true pre/post
  comparisons;
- exact Cycle 205 and Cycle 207 records;
- 32 invalid budget values rejected; 19.999999 seconds accepted, exact 20.0 and
  20.000001 seconds rejected.

An initial `/usr/bin/time` wrapper failed before tests because the binary was absent.
One diagnosed retry used shell timestamps. No candidate or unchanged acceptance
test was rerun.

## Blocking falsifications

### Git-directory identity continuity

The repository metadata directory is type/path checked but not held to one stable
identity for the complete validation interval. A deterministic benign regression
must change only metadata-directory identity between validation phases and prove
fail-closed before mixed repository observations. A stable directory identity or
opened handle must be bound throughout.

### Immediate predecessor omission

PR #140 freezes its operations anchor at Cycle 207 commit
`34f5eecade4eaa98b51a034fbf1b80893a0570a5`, claims completeness through Cycle
207, and has 16 negative records ending at Cycle 207. Canonical Cycle 208 evidence
already existed when PR #140 was published:

- publishing operations commit `2049c0e3546dd899e31240cb7201fead033bdfb2`
- sole parent `34f5eecade4eaa98b51a034fbf1b80893a0570a5`
- checkpoint path `research/operations/cycles/20260919T012627Z-cycle208-pr139-cycle207-ledger-omission-rejected.md`
- blob `a3f946f062e6981711d1ddfd2b74b52883e51594`
- 9,443 bytes
- rejected PR #139 head `e60645f8a8be4a0b9297c7be7c953c90f7424270`
- verdict `REJECT_BOUNDED_PREDECESSOR_NEGATIVE_EVIDENCE_OMISSION`

Appending the exact Cycle 208 record fails as
`SEMANTIC_LEDGER_MUTATION:negative_evidence`; the corrected digest is
`f6ee8fe2d872d11c6f960efe96330823046ce4a59b5ed9975c57bb72496e89b4`.
Advancing the anchor fails as `OPERATIONS_HISTORY_ANCHOR_MUTATION`. Green execution
therefore reproduces a statically frozen Cycle 207 ledger, not the complete
predecessor evidence available at publication.

## Decision and next bounded task

PR #140 is mechanically reproducible but rejected. No merge, retarget, force-push,
review submission or main modification occurred.

Create a fresh main-based successor that pins operations at Cycle 208 commit
`2049c0e3546dd899e31240cb7201fead033bdfb2`, appends the exact Cycle 208 record,
updates the canonical digest/completeness claim and adds Cycle 208 omission,
duplicate, reorder and mutation regressions. Bind one stable `.git` directory
identity across the complete validation interval and add a deterministic benign
identity-change regression. Then publish a new immutable head and obtain fresh
independent Safety and Metrology reviews.

## Gate truth

- `main`: untouched
- source bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- receipt authority: `NONE / NON_AUTHENTICATING`
- Phase 1: `IN_PROGRESS`
- merge readiness: `REJECTED`
