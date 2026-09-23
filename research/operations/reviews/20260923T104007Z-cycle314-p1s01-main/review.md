# Cycle 314 independent Safety/governance audit — merged main dispatcher and status boundary

- Task: `P1-S01`
- Actual role: `safety_ethics_governance::skeptic_red_team`
- Runtime identity: `/root/cycle314_main_safety`
- Review window: `2026-09-23T10:33:03Z`–`2026-09-23T10:40:07Z`
- Frozen source commit: `4d2ecdf1c56b1f2339628a033f2b38e4d6c3740f`
- Frozen source tree: `bd037f045aeb15a4f8eac90a6b9b1aeb5581000d`
- Operations provenance: `192f461536bbbf24273c677b78cf57dff3a6a2a2`
- Verdict: **REJECT / NOT_ACCEPTED / MERGED_REJECTED_BOUNDARY**
- Reviewer mutations: `0` GitHub source, branch, PR, workflow, operations, merge, authority, permission, deployment, or external-message writes

This review was performed independently on the frozen merged-main bytes. Cycle 309 and Cycle 313 evidence was inspected after the exact tree was authenticated, but their conclusions were not reused as a substitute for replay. PR #251's runtime implementation was out of scope except where its tests affected the generic main CI claim.

## Exact source authentication

GitHub Git data binds commit `4d2ecdf1...` to tree `bd037f045...`, with parents `e2def42e...` and PR #252 head `e812e8b9...`. The non-truncated recursive tree contains 101 entries, 80 blobs, and 474,699 blob bytes. All 80 repository blobs were reconstructed locally from authenticated repository bytes and `git write-tree` independently reproduced `bd037f045aeb15a4f8eac90a6b9b1aeb5581000d` exactly.

Critical exact identities:

- dispatcher workflow blob `33addde2618c4b8d005b75cb1f55d072e14c582e`, SHA-256 `16e86fe83d9214428fb8a7497f2abbf047bdc64c62b54e6baf71ebf11b205ae3`
- dispatcher validator blob `24c96158322081dd5a4fc0f98429c2a1d2106f12`, SHA-256 `6c1e8d48d3a8915af856faeb0989289e6a5c910fd0eb02ec783e5dcd7a4f5cb2`
- phase-status blob `c3788a9bad21616b501a15d53d729b4e1c172011`, SHA-256 `2fc28d03ae2a5522f03bdda57bc96133c981c6da4812b43784490efd25fe48a7`
- generic CI workflow blob `0aeed5aaea4ff609eadaa6d100d32bac8aaf8b76`, SHA-256 `935c70b0e32c47288fe61b8df0882e6858385d862cdd3ab329a7ad1f7804ae2f`

## Exact replay

The bounded replay used CPython 3.12.14 and the previously authenticated 22/22-package hash-locked environment.

- dispatcher validator baseline: exit `0`, `PASS`
- full discovered suite: `59/59` PASS in 0.667 s; embedded local smoke output `5/5` PASS
- canonical module coverage: **2/16** (`tests.test_operations`, `tests.test_water_reference`); 14 modules absent
- trust-focused command: exit `1`, five missing-module errors
- workbench-focused command: exit `1`, three missing-module errors
- PNA/evidence/water command: exit `1`, three missing-module errors while the two present modules ran
- parallel/integration command: exit `1`, three missing-module errors

The green discovery suite is real software evidence, but discovery cannot execute files absent from the tree. A successful exact three-job dispatcher artifact is impossible from this source tree because all four canonical command groups fail before final acceptance.

## Adversarial matrix

The machine-readable matrix contains 17 cases: one positive validator control and 16 attacks.

- five known dispatcher bypasses: **5/5 false accepts**
- four non-executable canonical command groups accepted by the validator: **4/4 false accepts**
- seven status-ledger semantic attacks: **7/7 accepted unobserved**
- total: **16/16 false accepts**, `0` false rejects

The exact merged validator still accepts all five Cycle 309 bypasses without errors:

1. `if: false` on the full-suite step;
2. `continue-on-error: true` on the full-suite step;
3. credential injection on the `actions/setup-python` uses step;
4. credential injection on the evidence-upload uses step;
5. `persist-credentials: true` on the isolated verifier checkout.

These are direct validator replays on exact main bytes, not inferred from the prior review.

## Phase-status boundary

Neither the exact dispatcher workflow nor the generic Research-99 workflow reads or validates `validation/phase1-status.md`. Independent mutations promoting `Status: COMPLETE`, Vishnu to `GRANTED`, Mahesh to `VERIFIED_PHYSICAL`, the benchmark gate to checked, a fake revision, a wrong run ID, and a nonexistent artifact all remain unobserved.

The merged status is also internally stale:

- it checks “latest Phase 1 commit” using `2d6fa10e` and run `35800960689`, while the frozen merged main is `4d2ecdf1...`;
- it says PR #250 “is not merged,” although PR #250 is already an ancestor of the frozen main;
- it suggests ticking the benchmark when PR #250 lands, but the merged PR #250 bytes still have five validator false accepts, 14 missing canonical modules, four failed command groups, and no exact operational artifact.

Accordingly, merge state and generic CI cannot promote Phase 1, Vishnu, or Mahesh. The only defensible states remain Phase 1 `IN_PROGRESS`, Vishnu `NOT_GRANTED`, and Mahesh `DIGITAL_ONLY`.

## Exact current-main CI inspection

Run `35846430628` is a real successful `push` run on exact head/tree `4d2ecdf1...` / `bd037f045...`. It has one job, `core-tests` (`107133606867`), and zero artifacts. Its log records 59/59 discovered tests plus local smoke 5/5.

It is not the three-job exact-revision dispatcher. It does not run the four canonical command groups, validate status semantics, preserve a downloadable evidence chain, or demonstrate the immutable operational contract. Its workflow also uses mutable action tags and unhashed ranged dependencies. It is necessary generic software evidence only, not scientific, institutional, or authority acceptance.

At final read-back, `main` still resolved to the frozen commit and GitHub reported the branch as unprotected. Therefore rejected evidence is not backed by a required-check governance barrier.

## Required remediation

1. Publish a separately versioned successor; do not relabel the merged PR #250/#252 bytes or prior rejection records as accepted.
2. Reject all five workflow bypasses, including exact allowed-key/env enforcement for uses steps and fail-closed full-suite execution semantics.
3. Integrate all 16 canonical repository-backed modules and make all four exact command groups pass on the candidate tree.
4. Replace the Markdown-only phase ledger with a typed fail-closed validator bound to exact revision, blob, review, run, job, and artifact identities; reject stale or unresolved evidence and prevent Phase/Vishnu/Mahesh promotion.
5. Only after a fresh independent review reaches zero false accepts/false rejects should one exact three-job run be dispatched and its complete artifact chain inspected.

No Safety or governance acceptance is granted.
