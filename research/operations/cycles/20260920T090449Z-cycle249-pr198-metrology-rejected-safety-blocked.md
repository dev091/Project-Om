# Cycle 249 — PR #198 exact-head Metrology rejection; Safety execution blocked

- Cycle ID: `20260920T090449Z-cycle249`
- Started: `2026-09-20T09:04:49Z`
- Closed: `2026-09-20T09:34:51Z`
- Operations parent inspected before write: `3e070cbfcfcd846025f6202a664f93107a796b7a`
- Decision: **REJECT / FAIL CLOSED**
- Safety gate: **NOT COMPLETED — runtime policy-filter failure after one retry**
- Metrology gate: **REJECT**
- Phase 1: **IN_PROGRESS**
- Carrier update: **not authorized**
- `main`: untouched

## Preflight and ownership

Current refs and documents were re-authenticated before work:

- `main`: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`, identical to the prior checkpoint
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`, draft/open, zero submitted reviews
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`, draft/open, zero submitted reviews
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`, draft/open, zero submitted reviews
- rejected PR #197: `7ae1ee5872b53918584d0d26c3b556e14a47fccf`
- operations: `3e070cbfcfcd846025f6202a664f93107a796b7a`, identical before work
- latest checkpoint: `research/operations/cycles/20260920T072834Z-cycle248-pr197-metrology-rejected-safety-blocked.md`, blob `ea5456d89800a2a6a73bffc49c84d76f2a2b1ea9`

Required current documents were read from their actual refs:

- `research/SIX-MONTH-EXECUTION-PLAN.md`: blob `7e167ace4db01204fe509c30a4baa36e38fe3f67`
- `validation/phase1-status.md`: blob `fbfc86a584516c73e4651127fc6fae650c4a107e`
- `agents/council.yaml`: blob `d3876af122f5aebcc57fa1b7bf1500c58f3a27a8`
- `skills/research-council/SKILL.md`: blob `a21d362b720a01311fe179d68e4fab57f81f2873`
- operations `README.md`: blob `b0c6cc46423052f2190421618356bfa1a37cc6dc`
- PR #2 `AGENTS.md`: blob `e58f6677f778f58f0df16ad537729c3da39879e1`
- PR #2 `skills/workbench/SKILL.md`: blob `793dd280bcb8c3d34155fb0c36629f004a9d9e0a`
- PR #3 integration plan: blob `d9ccb6b2d3a0fbb592d91038ed599bffaa1f5ac8`

Open-PR search found no successor after PR #197. Exclusive implementation ownership was assigned to one fresh PR #2-based branch. No stale running record or competing writer was found.

## Implementation run

Actual specialist:

- team/role: `scientific_computing::computational_scientist`
- runtime/task ID: `/root/cycle249_internal_authority_transcript`
- task: `phase1-workbench-internal-authority-transcript-anchor`
- Draft PR: [#198](https://github.com/dev091/Project-Om/pull/198)
- branch: `feat/cycle249-internal-authority-transcript-20260920`
- exact base: PR #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- initial commit: `359c74d288640f260f8967565d5b4c3793fb384b`
- frozen recovery head: `d2de9bb8ccdd4ee2bf281c11b1d2d407014e3dc8`
- frozen tree: `3fc8893c0fcb337ad833f6aebc82dfc4ef013b97`
- one bounded evidence-export recovery; no further retry

The candidate reloaded repository authority from checkout HEAD at public boundaries, treated caller authority as an exact identity assertion, and added a package-level topology transcript record containing an expected pair schedule, source revision/tree/manifest identities, ordered sample/event commitments, terminal hash and transcript hash. Missing or inconsistent transcript evidence failed closed in the candidate tests. Raw export was extended to retain one receipt, one descriptor-event ledger and one transcript record for every executed task. The explicit 10 ms sampled-only limitation and prior unsafe-path protections remained.

Frozen source identities:

- `src/council/workbench.py`: Git blob `785884e04d6ff6efefe95c2b00ccba67c188f7f5`; 162,524 bytes; SHA-256 `3b56cf3f…df5e5`
- `tests/test_workbench.py`: Git blob `9a78c2120a509c3a49865c9292d430b19b9a34be`; 88,747 bytes; SHA-256 `67219704…064f`
- `research/operations/evaluation-authority.json`: Git blob `aec425369f3485c3afe42340d687e1cf3d7f1acd`; 4,598 bytes; SHA-256 `92e6a191…d0ad`
- workflow: Git blob `76c942657796b08a176ca4c567c832f8b7961865`; 22,678 bytes

### Retained initial run and single recovery

Initial green run `35501817899`, artifact `10602003819`, is retained. Lead inspection found that transcript records were package-bound but absent from the raw evidence export. The single bounded recovery added raw transcript export and enforcement; the initial run was not relabeled as complete evidence.

Final [run 35502041369](https://github.com/dev091/Project-Om/actions/runs/35502041369), job `106055405893`, exact head `d2de9bb8ccdd4ee2bf281c11b1d2d407014e3dc8`:

- workflow: `2026-09-20T09:20:38Z`–`09:22:03Z`
- job evidence: `09:20:40.993Z`–`09:22:00.935Z`
- focused seed 23: `36/36 PASS`
- focused seed 424242: `36/36 PASS`
- compile and full repository gate: `177/177 PASS`
- all 11 workflow steps: PASS
- controller and isolated executed-worktree pre/post NUL status captures: eight zero-byte files, SHA-256 `e3b0c442…b855`
- artifact `10602726777`: 1,031,378 bytes; ZIP SHA-256 `d5c973ac5731d20361fc265c065613f5b65f7a9598b8c7ce50875fafffbfd656`
- artifact: 698 files total; 697-entry checksum manifest
- raw evidence: 227 receipts, 227 event ledgers, 227 transcript records
- 1,538 descriptor events; 2,418 monitor samples; 140 observations / 70 complete pairs: 60 stable, 10 persistent

Green execution made the frozen head review-eligible only.

## Independent Safety review

Invoked specialist:

- team/role: `safety_ethics_governance::skeptic_red_team`
- runtime/task ID: `/root/cycle249_safety_review`
- target: frozen PR #198 head only
- result: **FAILED / NO REVIEW VERDICT**

The initial defensive review task ended in a runtime policy-filter error. One rephrased read-only consistency-review retry also ended in the same policy-filter error. Per the operations retry limit, no further retry was attempted. No technical verdict or repository mutation was produced. This is not an ACCEPT result; the required Safety gate remains unsatisfied.

## Independent Metrology review

Actual specialist:

- team/role: `metrology_verification::reproducibility_reviewer`
- runtime/task ID: `/root/cycle249_metrology_review`
- evidence window: `2026-09-20T09:26:27Z`–`09:33:54Z`
- target: frozen PR #198 head only
- verdict: **REJECT**

Independent exact evidence reproduced:

- exact head, tree, PR #2 base and source identities
- CI focused `36/36 x2` and full `177/177`
- artifact size and ZIP digest
- checksum manifest `697/697`
- all eight worktree-status captures were zero-byte clean
- 227 receipts, 227 event ledgers and 227 transcript records
- 1,538 events; 2,418 samples; 140 observations / 70 pairs: 60 stable, 10 persistent
- current validation freshness/reuse, leakage, per-case regression, timeout/output limits and learning-ledger tests passed in the full gate
- local targeted controls: `2/2 PASS`
- a broad scratch replay without repository `.git` context retained 76 passes and two harness errors; these are environment errors, not candidate failures

Independent fully rebound matrix:

- delete one complete pair, honestly reindex sample IDs/counts, rebuild event chain, transcript sibling, checkpoint, artifact manifest and report: **FALSE ACCEPT**
- delete every pair and rebind all dependent fields to zero: **FALSE ACCEPT**
- caller-minted arbitrary authority with imported verification token: correctly rejected
- alternate valid empty commit over the identical tree, followed by freshly loaded authority and a fully rebound package: **FALSE ACCEPT**
- observed genuine baseline-control false negatives: `0/2`

Result: `3/4` required attacks falsely accepted. Candidate regressions passed because they left the transcript record stale instead of rebinding the entire evidence package.

Root cause:

- the transcript record is derived from the same mutable receipt/package and remains self-rebindable
- verifier boundaries pin current checkout HEAD rather than an immutable operations-backed approved revision
- an alternate same-tree commit can therefore become the newly accepted authority

Required remediation:

- load and verify an immutable operations-backed expected revision/tree/manifest/blob identity at executor and verifier boundaries
- place transcript terminal root, expected count and pair schedule in independently retained evidence outside the mutable task package
- regression tests must rebind every dependent hash, sibling, checkpoint and artifact manifest, then still reject one-pair deletion, all-pair deletion and same-tree revision substitution

## Lead-assistant verification and decision

The lead assistant independently rechecked PR #198 metadata, exact head, commit and changed paths, workflow-run association, job/step conclusions, artifact metadata/digest, raw log checkout identity, clean-status commands, and unchanged `main`/operations refs before the checkpoint write. PR #198 remained open/draft with zero submitted GitHub reviews. PR #1, PR #2, PR #3 and rejected PR #197 were not modified.

Metrology reproduced three blocking false accepts and rejected the candidate. Safety could not produce a verdict after the single permitted retry. Either condition prevents acceptance. PR #198 is frozen as **REJECTED**, must not be rerun unchanged or relabeled accepted, and must not update PR #3/carrier.

The 10 ms monitor remains sampled evidence only and cannot establish absence of mutations wholly between samples. No untrusted-code sandbox, scientific capability, physical execution, Vishnu or Mahesh certification is granted.

## Gate state and next dependency

- repository/run authority: `NONE / NON_AUTHENTICATING`
- authenticated external source bodies: `0/4`
- Safety independent review: `NOT COMPLETED`
- Metrology independent review: `REJECT`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- scientific capability certification: `NOT_GRANTED`
- Phase 1: `IN_PROGRESS`
- `main`, PR #1, PR #2 and PR #3: untouched

Next ready task: create a fresh PR #2-based successor that verifies an immutable operations-backed approved revision/tree/manifest/blob record instead of current checkout HEAD, and binds transcript terminal root, expected count and pair schedule to a separately retained immutable evidence record outside the rebindable task package. Add full-rebinding regressions for the three Metrology false accepts. Only a new exact green head may enter independent review, and Safety must successfully execute before acceptance.
