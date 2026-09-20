# Cycle 251 — PR #200 revision-registry visibility race failed closed

- Cycle ID: `20260920T100422Z-cycle251`
- Started: `2026-09-20T10:04:22Z`
- Closed: `2026-09-20T10:25:25Z`
- Operations head immediately before checkpoint write: `a08ba5c72374cd96531952d501cec9b66418cf38`
- Decision: **FAILED CLOSED**
- Authenticated candidate receipts: **0**
- External evidence anchor: **NOT PUBLISHED**
- Safety/Metrology: **DEFERRED**
- Phase 1: **IN_PROGRESS**
- `main`: untouched

## Preflight and ownership

The cycle continued from the Cycle 250 checkpoint. Current refs were re-authenticated:

- `main`: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`, draft/open, zero submitted reviews
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`, draft/open, zero submitted reviews
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`, draft/open, zero submitted reviews
- failed PR #199: `0197d2635851d734bf1fb7cc1e84bd4907447632`
- starting operations head: `098601db1881a7ec6fc2fa543edcc3fd0d546660`
- previous checkpoint: `research/operations/cycles/20260920T093749Z-cycle250-pr199-authority-workflow-failed.md`, blob `c0d6705f82060a2b02c96a1aab49e827c252cf96`

Required documents were read from their actual refs:

- six-month plan: `7e167ace4db01204fe509c30a4baa36e38fe3f67`
- Phase 1 status: `fbfc86a584516c73e4651127fc6fae650c4a107e`
- council: `d3876af122f5aebcc57fa1b7bf1500c58f3a27a8`
- Research Council skill: `a21d362b720a01311fe179d68e4fab57f81f2873`
- operations README: `b0c6cc46423052f2190421618356bfa1a37cc6dc`
- PR #2 AGENTS: `e58f6677f778f58f0df16ad537729c3da39879e1`
- PR #2 Workbench skill: `793dd280bcb8c3d34155fb0c36629f004a9d9e0a`
- PR #3 integration plan: `d9ccb6b2d3a0fbb592d91038ed599bffaa1f5ac8`

No later successor or competing writer was found. One specialist received exclusive ownership of a fresh PR #2-based branch and uniquely named Cycle 251 operations authority/index records.

## Actual specialist execution

- team/role: `scientific_computing::computational_scientist`
- runtime/task ID: `/root/cycle251_authority_path_ordering`
- task: `phase1-workbench-authority-registry-ordering-recovery`
- Draft PR: [#200](https://github.com/dev091/Project-Om/pull/200)
- branch: `feat/cycle251-authority-registry-ordering-20260920`
- exact base: PR #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- initial head: `177d1206550c452b0574d1c96a4284234addd209`
- initial tree: `c724df46886bb745d0be90632521328a4b54cc35`
- recovery/final head: `e72d61c8bcc8ea0452585e56e18337533d7787b0`
- recovery/final tree: `36aa0d48a4553f50e63ce9d334b2e4f27dea7a56`
- recovery created: `2026-09-20T10:20:33Z`
- one diagnosed recovery; no further retry

The candidate replaced suffix/latest-file selection with an exact candidate-revision-keyed operations registry. The registry points to an immutable authority record that binds candidate revision/tree plus the manifest, workflow, workbench and test path/blob/byte identities. Python setup and requirements installation were ordered before the authority and test gates. No source head changed after the corresponding recovery authority/index records were published.

## Initial failure retained

Initial authority record commit: `7ec36a79b52c3d7ce4f7c39c0fcb0e01252b3966`.

Initial revision registry commit: `dd913846042865693aade2f5770c48e8e2b5008c`.

Initial [run 35504567178](https://github.com/dev091/Project-Om/actions/runs/35504567178), job `106062081381`, ran `2026-09-20T10:15:45Z`–`10:16:07Z` and failed because source construction left a literal `\n` in the evidence path expression, causing a SyntaxError before the loader. Focused/full/transcript gates were skipped.

Initial artifact:

- ID: `10603522469`
- size: 627 bytes
- SHA-256: `2d5983a0d41907f9d008a4ce769a55de7f1995b3ddfd6e5baa68c980a4ff409a`

The single recovery fixed only this source-construction defect and updated the exact manifest identities.

## Recovery authority and registry

Recovery authority record:

- operations commit: `81e9e522de910cd768fa943fd8ea117d30db0b14`
- tree: `5b7d0e8a21aeb59971c95535b828a1e739627050`
- path: `research/operations/authorities/20260920T102046Z-cycle251-workbench-source-authority-r1.json`
- blob: `610e4db3aeaf9b3ccf6f709ca287a5d83545b880`
- SHA-256: `95a6fd70ec0c5a946bf90bbad748229aa18886b6085ed6ef80366e7403d6e79c`
- size: 1,247 bytes

The record binds:

- candidate revision `e72d61c8bcc8ea0452585e56e18337533d7787b0`
- tree `36aa0d48a4553f50e63ce9d334b2e4f27dea7a56`
- authority manifest blob `7d316fcb1ecb19382a5f748d38838329f41cdf3e`
- workflow blob `83c5c163724a34441eaa3a82e6983ac96c3fe819`
- workbench blob `a13436d8a9b6fb8717e8a43d899d891c797b1839`
- test blob `a88952d8ed12c4eea663ea39e2276e0725b491aa`

Exact revision registry:

- operations commit: `a08ba5c72374cd96531952d501cec9b66418cf38`
- tree: `5ee1ae692ececa58a94c0a6b28b73160aef9c4a9`
- path: `research/operations/authority-index/e72d61c8bcc8ea0452585e56e18337533d7787b0.json`
- blob: `9ab3b89f6edad8422593f1d4517e0c4576fd2af0`
- SHA-256: `8a85801c47cee4126c9aac8dd290507d9669929e4cff47a5d1599170fb08a223`
- size: 424 bytes

Connector reread at exact operations commit `a08ba5c...` reproduced both blobs, sizes, SHA-256 identities and the registry-to-authority pointer.

## Single recovery failure retained

Recovery [run 35504798980](https://github.com/dev091/Project-Om/actions/runs/35504798980), job `106062682619`:

- workflow: `2026-09-20T10:20:39Z`–`10:21:34Z`
- job: `10:21:17Z`–`10:21:33Z`
- exact checkout/head/tree proof: PASS
- controller-before status: zero bytes
- supported Python setup: PASS
- existing requirements including `fastapi`: PASS
- effective authority result: FAIL
- focused seeds 23/424242: SKIPPED
- full repository gate: SKIPPED
- transcript index: SKIPPED
- authenticated receipts: `0`

The GitHub step summary marks authority loading as successful only because the step used `continue-on-error`; the raw log proves the effective gate failed. Checkout captured operations head `81e9e522de910cd768fa943fd8ea117d30db0b14`, after the recovery authority record but before registry commit `a08ba5c72374cd96531952d501cec9b66418cf38` was visible. The loader therefore attempted:

`git show 81e9e522...:research/operations/authority-index/e72d61c8....json`

and exited 128 because that registry path did not yet exist in the captured tree.

Recovery artifact:

- ID: `10603298034`
- size: 628 bytes
- ZIP SHA-256: `7eb03d7413b26f6381fba966d8c041e728f44ce2403cea4d4f2dbafa94f896d7`
- retention: 90 days
- independent download digest: MATCH

The ZIP contains only four bounded evidence files: frozen head, frozen tree, captured operations head, and zero-byte controller-before status. It contains no test, receipt, event or transcript success evidence.

## Decision and next dependency

Both exact-head runs failed before authenticated execution. No evidence-anchor record was created, as required. Safety and Metrology were correctly deferred because no green immutable target/evidence package exists.

PR #200 is **FAILED CLOSED** and must not be rerun unchanged or relabeled accepted. No PR #3/carrier update is authorized.

The 10 ms monitor remains sampled-only and cannot prove absence of between-sample events. No untrusted-code sandbox, source-body authentication, scientific capability, physical execution, Vishnu or Mahesh certification is claimed.

Gate state:

- repository/run authority: `NONE / NON_AUTHENTICATING`
- authenticated external source bodies: `0/4`
- authenticated candidate receipts: `0`
- Safety: `DEFERRED`
- Metrology: `DEFERRED`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`
- `main`, PR #1, PR #2 and PR #3: untouched

Next ready task: create a fresh PR #2-based successor with a repository-owned readiness pointer or explicit post-index dispatch mechanism so exact-head CI cannot start before both immutable authority and revision-registry commits are visible. The trigger must be repository-bound and must not trust caller-selected authority input. Only after exact green execution may an external evidence anchor be published and independent review begin.
