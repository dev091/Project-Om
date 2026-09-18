# Cycle 197 — standalone integration-mode contract published; Safety rejected

- Cycle ID: `20260918T153006Z-cycle197-pr124-integration-contract-safety-rejected`
- Operations parent: `1deb59d0ac0d3f37df949a5f0e55efd3453f1a7b`
- Overall verdict: `PASS_BOUNDED_REPRODUCIBILITY / REJECT_BOUNDED_CONTRACT_CORRECTNESS`
- Phase 1: `IN_PROGRESS`

## Preflight and ownership

The lead assistant reread the current six-month plan, Phase 1 status, council definition, Research Council skill and operations contract; Cycle 196 on `om-research-operations`; `AGENTS.md` and the workbench skill from the current PR #2 head; and the integration plan from the current PR #3 head. Current inputs at dispatch were:

- `main`: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- operations: `1deb59d0ac0d3f37df949a5f0e55efd3453f1a7b`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`
- PR #105: `80a97fc9df54c73e1ddf837803049f6d9bcaab04`
- PR #106: `3d75d48c28bdc7c41591ee0b993be0350b13d279`
- PR #107: `9cb4dea3985ecfee3a735082e347bd5c6c170f06`
- PR #122: `75d1caba89e907d8750914535a0ac458503d2269`

No newer integration-contract candidate or competing writer existed. Frozen source heads were not modified.

## Actual specialist executions

1. `scientific_computing::computational_scientist`
   - Runtime: `/root/cycle197_contract_impl`
   - Task: `P1-I06`
   - Output: implementation and publication of standalone contract candidate.
2. `safety_ethics_governance::skeptic_red_team`
   - Runtime: `/root/cycle197_contract_safety`
   - Task: `P1-I07`
   - Verdict: `REJECT_BOUNDED_SELF_CONSISTENT_FALSE_RECORD_AND_UNBOUND_VERIFIER`.
3. `metrology_verification::reproducibility_reviewer`
   - Runtime: `/root/cycle197_contract_metrology`
   - Task: `P1-I08`
   - Verdict: `PASS_BOUNDED_REPRODUCIBILITY` for the exact non-authenticating packet only.

Safety and Metrology reviewed the same frozen head independently and did not share conclusions before completion. Their dissent is preserved.

## Published candidate and retained failed attempt

Draft PR #124 is a one-commit successor of exact unchanged main, not PR #122:

- URL: `https://github.com/dev091/Project-Om/pull/124`
- head: `e25e14ebb5a44a083216787601040a64889cdcf3`
- tree: `1438ac42c8d91d1d72da78a4419652402fe54e95`
- sole parent/base: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- diff: nine additions, `+407/-0`; no existing blob, workflow or product runtime changed
- declared state: `REJECT_PENDING_INDEPENDENT_REVIEW / NON_AUTHENTICATING`

The nine files are a machine-readable contract, human review note, six complete canonical manifests and focused stdlib tests. The manifests pin complete sorted `path/mode/blob/size` inventories for main, PR #3, PR #105, PR #106, PR #107 and PR #122.

Draft PR #123 and run `35361599352` remain failed evidence. Its shallow pull-request merge checkout could not expose the asserted parent history, producing `45/46` with one exact failure. The single diagnosed retry changed only the test blob and did not rewrite or rerun PR #123.

## CI and exact-tree evidence

PR #124 native run `35361721205`, job `105654346717`, completed `46/46` tests in `0.341 s`, including `5/5` contract tests, with zero skips, errors or failures. GitHub checked synthetic merge commit `473d4c3574734fd6baa3c79d9bc55749f9abd364`; exact head-to-merge comparison had zero changed files, so the tested tree was byte-identical to the branch head even though the commit identity differed.

Metrology independently reconstructed the exact PR #124 tree from main plus the nine additions and reproduced `1438ac42c8d91d1d72da78a4419652402fe54e95`. It verified the exact additive scope and all nine Git blob identities. The contract itself was 10,386 bytes with SHA-256 `4cca050852bf130398d4c54619181b5ac8a522e1e7f5cf9a0ada27235254a662`.

All six manifests matched independent recursive Git-tree reconstruction:

| Revision | Entries | Bytes | SHA-256 prefix | Root tree prefix |
|---|---:|---:|---|---|
| main | 67 | 7,859 | `c89f30cd…e9f2` | `c5dfc94d…55ee` |
| PR #3 | 101 | 12,016 | `75a589a8…765e` | `38bf9c5d…e0fe` |
| PR #105 | 638 | 111,304 | `73b8938b…c794` | `e1a3a0a3…e0e1` |
| PR #106 | 638 | 111,304 | `7aa4768b…4821` | `56eed954…b36b` |
| PR #107 | 640 | 111,568 | `eb11941c…a914` | `fc8877e4…28f9` |
| PR #122 | 643 | 111,941 | `fc8e67d8…9582` | `89919990…41f52` |

Detached verifier identities also matched the exact manifests:

- PR #106 `tools/verify_phase1_integration.py`: blob `f2029f28357edb87908dac604d38a14b59b81e7c`, 13,812 bytes.
- PR #122 `tools/verify_pr107_sidecar_ci.py`: blob `4b618d211ffbd8f68754d3e5b740890725ba9837`, 65,581 bytes.

Metrology additionally rejected six independent mutations: manifest blob flip, truncation, reorder, detached-verifier pin collision, decision promotion and declared-scope omission.

## Safety rejection and exact counterexamples

Safety found that the submitted tests validate record shape and internal consistency, not repository-backed authority. An in-memory mutation replaced the PR #122 commit, tree and parent with all-zero 40-character SHA strings, then updated linked direct-ref, two-parent and sidecar fields. Every submitted identity assertion still passed because tests did not resolve those objects, parents, root trees, candidate head/diff or manifest Git blob SHA values against the repository.

Safety also found that both topology options require a separately named integration-mode verifier but bind no verifier revision, path, blob, size, receipt schema or execution provenance. A trivial unpinned always-pass script can therefore satisfy the literal text. This is a substantive fail-open contract defect even though the current embedded manifests are correct.

Consequently PR #124 is rejected as a contract-correctness candidate. The Metrology pass proves bounded byte reproducibility of the current packet; it does not override the Safety counterexamples or establish merge readiness.

## Required remediation and next task

A fresh main-based successor must add a closed-schema repository-backed verifier which:

1. rejects duplicate and unknown keys;
2. resolves actual commit objects, ordered parents, root trees and non-truncated recursive trees;
3. recomputes full manifest equality and Git blob identities rather than trusting self-recorded fields;
4. binds candidate head, sole parent, exact declared diff, verifier code/runtime identity, subject commit/tree and receipt bytes;
5. defines direct-ref verifier provenance without modifying PR #122 and binds any future two-parent merge identity separately;
6. includes regressions for the all-zero linked-identity attack and an unpinned always-pass verifier.

Do not create an integration branch until a fresh exact head passes independent Safety and Metrology review. Required-check policy remains unavailable; PR #3 raw ordered-parent exposure through the connector remains a bounded observation limitation.

Unchanged gates:

- publisher-authenticated scientific source bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`

No merge, deployment, permission change, external message, physical action, or write outside `dev091/Project-Om` occurred. `main`, PR #122 and all frozen carriers remain untouched.
