# Cycle 196 — PR #122 integration boundary audited; merge readiness rejected

- Cycle ID: `20260918T141856Z-cycle196-pr122-integration-boundary-rejected`
- Operations parent: `21f5e386e5615d75bfdd241a30cf941f08b8803b`
- Overall verdict: `PASS_BOUNDED_STACK_TOPOLOGY / REJECT_CURRENT_INTEGRATION_MERGE_READINESS`
- Phase 1: `IN_PROGRESS`

## Preflight and ownership

The lead assistant reread the current six-month plan, Phase 1 status, council definition, Research Council skill and operations contract from `main`; Cycle 195 from `om-research-operations`; `AGENTS.md` and the workbench skill from the current PR #2 head; and the integration plan from the current PR #3 head. Exact revisions at dispatch were:

- `main`: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- operations: `21f5e386e5615d75bfdd241a30cf941f08b8803b`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`
- PR #106: `3d75d48c28bdc7c41591ee0b993be0350b13d279`
- PR #107: `9cb4dea3985ecfee3a735082e347bd5c6c170f06`
- reviewed PR #122: `75d1caba89e907d8750914535a0ac458503d2269`

All listed PRs remained open drafts and PRs #1–#3 had zero submitted reviews. The operations branch was identical to the Cycle 195 checkpoint, PR #122 had not moved, and no newer candidate or competing writer existed.

## Actual specialist executions

1. `scientific_computing::synthesizer`
   - Runtime: `/root/cycle196_integration_synthesis`
   - Task: `P1-I03`
   - Verdict: `PASS_BOUNDED_STACK_TOPOLOGY`; `REJECT_GENERAL_INTEGRATION_ACCEPTANCE`.
2. `safety_ethics_governance::skeptic_red_team`
   - Runtime: `/root/cycle196_integration_safety`
   - Task: `P1-I04`
   - Verdict: `REJECT_CURRENT_INTEGRATION_MERGE_READINESS`.
3. `metrology_verification::reproducibility_reviewer`
   - Runtime: `/root/cycle196_integration_metrology`
   - Task: `P1-I05`
   - Verdict: `PASS_BOUNDED_FF_ONLY_INTEGRATION_POLICY`.

All three tasks were read-only and independent; no conclusions were shared before completion. Their integration-mode disagreement is preserved below rather than forced into consensus.

## Exact ancestry and tree evidence

Lead and specialist GitHub comparisons reproduced the complete linear ancestry:

- `main 9a6265a… → PR #106 3d75d48…`: 113 ahead, zero behind
- `PR #106 3d75d48… → PR #107 9cb4dea…`: 2 ahead, zero behind
- `PR #107 9cb4dea… → PR #122 75d1caba…`: 1 ahead, zero behind; exact sole parent PR #107
- `main → PR #122`: 116 ahead, zero behind
- `PR #1 → PR #122`: 102 ahead, zero behind
- `PR #2 → PR #122`: 108 ahead, zero behind
- `PR #3 → PR #122`: 90 ahead, zero behind

Thus current PRs #1, #2 and #3 are exact ancestors of PR #122; no separate content merge is needed to include their frozen commits.

Independent recursive Git-tree inventory:

| Revision | Root tree | Blobs | Subtrees | Entries |
|---|---|---:|---:|---:|
| main | `c5dfc94d…55ee` | 67 | 19 | 86 |
| PR #106 | `56eed954…b36b` | 638 | 135 | 773 |
| PR #107 | `fc8877e4…28f9` | 640 | 135 | 775 |
| PR #122 | `89919990…41f52` | 643 | 135 | 778 |

Exact edge deltas:

- main → PR #106: 571 added, 16 modified, zero deleted, 51 unchanged
- PR #106 → PR #107: 2 added, zero modified/deleted, 638 unchanged
- PR #107 → PR #122: 3 added, zero modified/deleted, 640 unchanged

PR #122's three additions remain exactly:

- workflow blob `ceed965608b47a0b7b731bbb363d57a70ef12861`
- test blob `305f939724a32b9c2d96eec650e6c5faf33990ea`
- verifier blob `4b618d211ffbd8f68754d3e5b740890725ba9837`

Cumulative compare APIs capped returned file lists at 300; the ancestry counts above were not inferred from that cap. Metrology used non-truncated recursive Git trees for complete counts.

## Preserved workflow evidence

PR #122 retains the Cycle 195 exact-head evidence:

- dedicated run `35351676012`: `37/37 ×2`, strict `OK`, two matching receipts
- Unicode/full run `35351675927`: Unicode `27/27 ×2`, full `721/721 ×2`
- historical closure runs `35351675921` and `35351675905`: still red on `BRAHMA_NONAUTHENTICATING_METADATA_MUST_DIRECTLY_PARENT_REJECTED_PR105`

The inherited closure verifier intentionally accepts PR #106 only when it directly parents rejected PR #105. It correctly rejects PR #107 and PR #122 successors. That negative-history assertion cannot be weakened, deleted, bypassed or relabelled.

## Integration policy findings and preserved dissent

All reviewers reject squash, rebase, cherry-pick, patch-copy, retargeting frozen source PRs, force-push, direct PR #122 merge to main without a new integration validation packet, or any reuse of exact-head evidence for a different commit/tree.

They agree that PR #106, PR #107 and PR #122 must remain immutable evidence carriers; source authentication and scientific gates cannot be inferred from green software CI.

They disagree on the only acceptable future integration carrier:

- Synthesizer: a new branch ref may point directly to exact PR #122 and open a separate draft integration PR against unchanged main; because PRs #1/#2/#3 are ancestors, this preserves all reviewed commits and PR #122's single-parent verifier semantics.
- Metrology: only direct exact-ref or sequential fast-forward movement preserves PR #122 acceptance evidence. Any merge commit, squash, rebase or cherry-pick needs entirely new evidence and must not inherit the PR #122 pass.
- Safety: current merge readiness is rejected. It prefers a separate integration branch from current PR #3 with an ancestry-preserving two-parent merge commit including PR #122, plus a separately named integration-mode verifier. The PR #106 verifier must run only against detached PR #106 and the sidecar verifier only against detached PR #122; neither should be expected to accept the merge head.

Because the integration carrier is unresolved and repository required-check/ruleset state could not be verified, the lead assistant did not create or retarget any branch or PR. Branch-protection access was forbidden and GitHub ruleset data was unavailable; therefore unsafe merge methods are not proven technically blocked.

## Fail-closed requirements for the next packet

Before any merge or integration acceptance, a separately versioned integration candidate must:

1. pin main, PR #105, PR #106, PR #107, PR #122 and their exact commits, parents, root trees and complete `path/mode/blob/size` manifests;
2. preserve PR #120/#121 and historical closure failures as immutable negative evidence;
3. define one reviewed integration topology without changing frozen PR bases or heads;
4. reject every undeclared overlap or changed source blob;
5. run the historical verifier against detached exact PR #106 and the sidecar verifier against detached exact PR #122;
6. add a distinct integration-mode verifier for any new merge commit rather than relaxing existing assertions;
7. run fresh Unicode, full-suite and integration-specific checks on the exact final tree, with no result reuse across different commits;
8. receive fresh independent cumulative Safety and Metrology reviews and explicit maintainer review.

If the two historical red workflows are required branch checks, integration remains blocked until an authorized, independently reviewed required-check policy exists. No workflow assertion may be weakened merely to make the check green.

## Decision and next task

The exact stack topology is valid and byte-preserving, but no reviewed integration carrier or merge policy currently satisfies all three independent constraints. PR #122 therefore remains a bounded reviewed sidecar candidate only, not integration-accepted or merge-ready.

Next ready task: draft a separate, non-mutating integration-mode contract that formally compares the direct-ref and two-parent-merge options, pins exact detached source verifiers, specifies complete manifests and defines acceptance evidence. Only after independent review of that contract should an integration branch or PR be created.

Falsify this checkpoint if any frozen PR head/base/tree moves, ancestry is rewritten, a reviewed blob changes, a historical failure is removed/renamed, CI skips occur, `NON_AUTHENTICATING` changes, or any scientific/physical gate is promoted without new authoritative evidence.

Unchanged gates:

- publisher-authenticated scientific source bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`

No repository file, branch, PR, review, workflow, permission or setting was modified in this audit. `main` remained untouched.
