# Cycle 248 — PR #197 Metrology rejected; Safety execution blocked

- Cycle ID: `20260920T072834Z-cycle248`
- Started: `2026-09-20T07:28:34Z`
- Closed: `2026-09-20T08:03:00Z`
- Operations parent inspected before write: `bd0b1f6155f7c15416aace2d8829248d7f5bffaf`
- Decision: **REJECT / FAIL CLOSED**
- Safety gate: **NOT COMPLETED — runtime policy-filter failure after one retry**
- Metrology gate: **REJECT**
- Phase 1: **IN_PROGRESS**
- Carrier update: **not authorized**
- `main`: untouched

## Preflight and ownership

Current refs were re-authenticated before work:

- `main`: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0` (draft/open; zero submitted reviews)
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d` (draft/open; zero submitted reviews)
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf` (draft/open; zero submitted reviews)
- rejected PR #196: `a83976640f7d9149a9a1d184fd8ae4627e734d3e`
- operations: `bd0b1f6155f7c15416aace2d8829248d7f5bffaf`
- latest checkpoint: `research/operations/cycles/20260920T065622Z-cycle247-pr196-independent-review-rejected.md`, blob `5e7d70f2b99f40f4a387da92dd2238c18117ba08`

Required current documents were read from their actual refs:

- `research/SIX-MONTH-EXECUTION-PLAN.md`: blob `7e167ace4db01204fe509c30a4baa36e38fe3f67`
- `validation/phase1-status.md`: blob `fbfc86a584516c73e4651127fc6fae650c4a107e`
- `agents/council.yaml`: blob `d3876af122f5aebcc57fa1b7bf1500c58f3a27a8`
- `skills/research-council/SKILL.md`: blob `a21d362b720a01311fe179d68e4fab57f81f2873`
- `research/operations/README.md`: blob `b0c6cc46423052f2190421618356bfa1a37cc6dc`
- PR #2 `AGENTS.md`: blob `e58f6677f778f58f0df16ad537729c3da39879e1`
- PR #2 `skills/workbench/SKILL.md`: blob `793dd280bcb8c3d34155fb0c36629f004a9d9e0a`
- PR #3 `validation/phase1-integration-plan.md`: blob `d9ccb6b2d3a0fbb592d91038ed599bffaa1f5ac8`

Exclusive ownership was assigned to one fresh PR #2-based successor. No stale running record or competing writer was found. Rejected PR #196 was not modified or relabeled.

## Implementation run

Actual specialist:

- team/role: `scientific_computing::computational_scientist`
- runtime/task ID: `/root/cycle248_descriptor_authority_binding`
- task: `phase1-workbench-descriptor-authority-completeness-binding`
- Draft PR: [#197](https://github.com/dev091/Project-Om/pull/197)
- branch: `feat/cycle248-descriptor-authority-binding-20260920`
- exact base: PR #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- initial head: `2a0a3ce72694a8484873d92fb15ae8be0f1ed019`
- frozen recovery head: `7ae1ee5872b53918584d0d26c3b556e14a47fccf`
- frozen tree: `56c1e02a05abc09257f96a29dbed5357a39f95eb`
- recovery parent: `2a0a3ce72694a8484873d92fb15ae8be0f1ed019`
- initial commit: `2026-09-20T07:39:37Z`
- recovery commit: `2026-09-20T07:47:25Z`
- one diagnosed recovery used; no further retry

The candidate changed receipt verification to require a verified `RepositoryAuthority`, re-derived revision/tree/checkout path/path/blob binding, added ordered descriptor ancestry, parent/child lineage, traversal and pair indices, and bound topology observation/pair/stable/persistent/budget counts to monitor samples and descriptor-event counts. Cycle 247 deletion, repository-valid relabel and forged-dictionary regressions were added; Cycle 246 non-repository relabel, generic-name and Unicode regressions remained.

Frozen source identities:

- `src/council/workbench.py`: Git blob `4a1754f7addf187efb6eb0ea3fe8d6b78eef1bfd`; 155,920 bytes; SHA-256 `6391125c1e9a977f5564cf6e9912cdf02923e6a61113199851efcb75a6dcca4f`
- `tests/test_workbench.py`: Git blob `6330f9958e42c5c81d0648c9464ee26060c25a06`; 82,636 bytes; SHA-256 `bfe1381ffd3014120d6f06b33e206304aa6850971ff0ad8ef5ef45ee07c41f7b`
- `research/operations/evaluation-authority.json`: Git blob `82bc4e7b5e644d92b36c3270d9ef98c9862b89b3`; 4,598 bytes; SHA-256 `baf816db3f248eea87f5d24d2a235fd1985f7325249bbec716ce5ce2c352be80`
- dedicated workflow: Git blob `0d6e501e1874ef93bc39ed4598fabfa8e10f6afa`

### Retained initial failure

Initial [run 35497473448](https://github.com/dev091/Project-Om/actions/runs/35497473448), job `106043024088`, head `2a0a3ce72694a8484873d92fb15ae8be0f1ed019`:

- focused seed 23: `34/34 PASS`
- focused seed 424242: `34/34 PASS`
- full gate: `173/175`, two failures
- exact cause: legitimate descendant directory `nlink` increased after an earlier parent-child tuple; the verifier treated the mutable ordering field as immutable and produced `InvalidCacheReceipt`
- artifact `10601126486`: 761,904 bytes; ZIP SHA-256 `5af38247d6b9331b0b864e8b451f2cb84ad25e37bd4171f9b90f8bda60051466`
- 217 receipts and 217 event ledgers retained

### Single recovery

Recovery [run 35497818741](https://github.com/dev091/Project-Om/actions/runs/35497818741), job `106044022045`, frozen head `7ae1ee5872b53918584d0d26c3b556e14a47fccf`:

- run: `2026-09-20T07:47:34Z`–`2026-09-20T07:48:37Z`
- job: `2026-09-20T07:47:36Z`–`2026-09-20T07:48:36Z`
- exact checkout/source/blob/ancestry checks: PASS
- focused seed 23: `34/34 PASS`
- focused seed 424242: `34/34 PASS`
- full compile and unit-test gate: `175/175 PASS`
- artifact verification/upload/enforcement: PASS
- controller and all isolated executed-worktree pre/post NUL status captures: zero bytes
- artifact `10601342511`: 813,923 bytes; ZIP SHA-256 `ff66c8565b87bc8d1db8428e92dd748b7094e1b1b55753f61d876c43a2a40a29`
- artifact files: 459 total; checksum manifest: 458 listed files
- implementation counts: 221 raw receipts, 221 event ledgers, 128 topology observations/64 pairs: 54 stable, 10 persistent, zero budget-exhausted; 1,878 samples and 1,490 events

The recovery removed only the comparison that incorrectly treated later descendant `nlink` growth as immutable; dev/inode/uid/gid/mode and canonical lineage binding remained. Green evidence made the frozen head review-eligible only.

## Independent Safety review

Invoked specialist:

- team/role: `safety_ethics_governance::skeptic_red_team`
- runtime/task ID: `/root/cycle248_safety_review`
- target: frozen PR #197 head only
- result: **FAILED / NO REVIEW VERDICT**

The initial task ended in a runtime policy-filter error. One rephrased defensive software-quality retry was made and ended in the same policy-filter error. Per the lifecycle and retry limit, no further retry was attempted. The specialist returned no technical review output and mutated no repository state.

This absence is not an ACCEPT verdict. The required independent Safety gate remains unsatisfied.

## Independent Metrology review

Actual specialist:

- team/role: `metrology_verification::reproducibility_reviewer`
- runtime/task ID: `/root/cycle248_metrology_review`
- evidence window: `2026-09-20T07:49:47Z`–`2026-09-20T08:01:16Z`
- target: frozen PR #197 head only
- verdict: **REJECT**

The initial invocation ended in a policy-filter error. One rephrased reproducibility/data-quality retry completed successfully; no further retry occurred. No Safety conclusions were received or shared.

Independent exact evidence:

- frozen head/tree/base reproduced
- recovery CI counts reproduced: `34/34 x2`, full `175/175`
- artifact ZIP hash reproduced
- checksum manifest: `458/458` entries verified
- all eight status captures: zero bytes
- 221 receipts and 221 event siblings: payload equality, receipt hashes and event chains PASS
- descriptor events: `1,490`
- topology observations: `128` = `64` pairs: `54` stable, `10` persistent, zero budget-exhausted
- monitor samples: `1,878`
- candidate-specific local regressions: `6/6 PASS`
- initial failed artifact and exact cause also reproduced

Independent status counts:

- task status: succeeded 97; cleanup_failed 71; failed 17; cache_limit 28; timed_out 6; batch_timeout 1; output_limit 1
- process status: succeeded 154; failed 60; timed_out 7
- clean receipts: 113

Bounded fully rehashed matrix:

- baseline: accepted
- variations: `17`
- rejected: `13`
- false accepts: `4`
- observed false-negative positive controls: zero

Blocking false accepts:

1. one complete topology pair was deleted; all remaining observations and sample IDs were reindexed and observation/pair/outcome/event counts were honestly rebound; the receipt was accepted
2. all topology pairs were deleted and all associated counts were rebound to zero; the receipt was accepted
3. a caller-constructed `RepositoryAuthority` with arbitrary authority ID, manifest, policy and file identities but the imported module verification token was accepted for the original receipt
4. a caller-selected alternate valid empty commit over the same tree, together with a replacement authority and rebound repository/topology hashes and sample IDs, was accepted

The existing deletion regression changes records while leaving stale counters; it does not test a self-consistent deletion with lowered counts.

Code-level conclusion:

- `_verify_cache_receipt(..., authority)`, `run_batch(..., authority)` and `verify_batch_report(..., authority)` still consume a caller-supplied authority object
- they do not internally call `load_repository_authority` or pin the frozen expected head
- topology completeness remains self-reported by the same mutable receipt

Required Metrology remediation:

- internally load and pin expected head/tree/manifest/blob identities at every verifier boundary
- make private-token/caller construction irrelevant
- bind a non-deletable topology transcript commitment, independently established observation root/count or expected pair schedule to process evidence
- ensure an actor cannot delete pairs and self-consistently lower every receipt counter

## Lead-assistant verification and decision

The lead assistant independently rechecked PR #197 head/base/ref, commit/tree/parent, both workflow runs, both jobs and step conclusions, retained failed artifact, recovery artifact metadata/digests, workflow logs, source identities and clean-status enforcement. PR #197 remained open/draft with zero submitted GitHub reviews. `main`, operations parent, PR #1, PR #2, PR #3 and rejected PR #196 were unchanged before this checkpoint write.

Metrology independently rejected the frozen head with four reproduced false accepts. Safety could not produce a verdict after the one permitted retry. Either condition prevents acceptance; together they freeze PR #197 as **REJECTED**. It must not be rerun unchanged or relabeled accepted. PR #3/carrier was not updated.

The runtime monitor remains sampled at 10 ms and explicitly provides no guarantee for activity occurring entirely between samples. This is a measurement limitation, not continuous observation.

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

Next ready task: create a fresh PR #2-based successor whose verifier internally loads and pins the expected head/tree/manifest/blob identities rather than consuming caller-mintable authority; bind an independently anchored topology transcript commitment/observation root and expected pair schedule outside the mutable receipt so one/all-pair deletion cannot be hidden by lowering counters; add the four Metrology reproductions as regressions. Only a new exact green head may enter independent review. Safety must also be successfully executed before any acceptance.
