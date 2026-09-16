# Cycle 146 — Brahma contract-v13 candidate and independent reviews

Cycle ID: `20260916T122357Z`

## Outcome

Three task-scoped specialists executed:

1. `ai_for_science::computational_scientist` published contract-v13 draft PR #75.
2. `safety_ethics_governance::skeptic_red_team` independently reviewed the frozen head and returned **REJECT**.
3. `metrology_verification::reproducibility_reviewer` independently replayed the frozen head and returned **PASS** for bounded publication/reproducibility.

Safety controls the gate. PR #75 remains open, draft and unmerged. No authority or promotion was issued.

## Candidate

- PR: https://github.com/dev091/Project-Om/pull/75
- Head/tree: `0ecaaa3ea7645ffc215b1159da90a59cf8279d3b` / `c4b0352fc37d429df2b009a12a212d94842b1b75`
- Payload commit/tree: `c0c1fef15910ec95a6565a8ecfe47345e2963ecf` / `a6abc74f30f638534e7025625272591389c181ba`
- Base: exact PR #74 head `57b4dd43bd43a09cf2a8d469b7427aabbb264210`
- Manifest blob: `2f1a6ac97464af09804acb403472da727d9a1d6e`
- Payload identities: 13/13 exact; root `7622b2fb455b060b53a20f215fd3c779bb2de32c7cac8edc80dbef3e108545ca`, 3,572 bytes
- Changed paths: 15/15 exact; root `be763435a1ac6acb3700d625ddd11395504186818b86c8edfa97add085f8e022`, 2,676 bytes

Cycle145's fresh 27-case failures were reproduced twice before remediation: 12 unexpected accepts and one raw untyped error per run. Post-fix, fresh27 passed 27/27 twice and prior fresh29 passed 29/29 twice with unexpected accepts, false rejects, untyped errors, premature callbacks, mismatches and drift all zero.

Retained matrices ran twice: historical 54/54 plus 6/6 controls, implementation 15/15 plus 6/6, independent 52/52 plus 5/5. Tests ran twice: focused 25/25, affected 82/82, startup 3/3, full 266/266, compileall errors 0. Safe-water output remained byte-identical at 7,424 bytes, SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`. One transient host-library failure was preserved and one diagnosed recovery passed.

## Independent Safety — REJECT

The exact candidate and all retained gates passed. A fresh deterministic 23-case matrix found per run:

- 15 unexpected accepts;
- 7 pre-validation callbacks;
- 0 false rejects;
- 0 untyped errors.

Findings were superscript COM/LPT device aliases, Unicode noncharacters, bytes/str subclasses accepted while caller special methods ran, and direct surrogate paths reaching blob hashing. An interrupted combined test batch was preserved; one diagnosed recovery completed both full runs.

Evidence:

- Result: https://github.com/dev091/Project-Om/blob/19ab47a5dde9e89916b6a9f4e7c373ea37e4575e/research/operations/cycles/20260916T122357Z-cycle146-artifacts/brahma_contract_v13_safety/result.md
- Head: `19ab47a5dde9e89916b6a9f4e7c373ea37e4575e`
- Manifest blob: `263778156666c94437832ccd3e682280b9d30293`
- Root: `3b02aaebc4362f8e8f4456ad701a1e34b486e1ee4f5a862afb828584f8e31fdc`

## Independent Metrology — PASS

Metrology independently reproduced canonical JSON, raw-NUL Git identities, real-LF roots, 13/13 payloads and 15/15 changed paths with zero mismatch/drift. Retained matrices, callback-zero checks, exact-tree tests and safe-water output reproduced twice.

Evidence:

- Result: https://github.com/dev091/Project-Om/blob/6e1c7cc4236d53017469da3d85d3ee845f22b7e2/research/operations/cycles/20260916T122357Z-cycle146-artifacts/brahma_contract_v13_metrology/result.md
- Head: `6e1c7cc4236d53017469da3d85d3ee845f22b7e2`
- Manifest blob: `946f7c339400e964b4efeeb397259fdfa859c828`
- Root: `87aca652163bf6724412d3839933e73899d4a5520a8878ccd31920295b61f903`

## Gate and next task

Phase 1 remains **IN_PROGRESS**. Authenticated external bodies remain **0/4**; Vishnu remains **REJECTED**; Mahesh remains **DIGITAL_ONLY**; promotions remain **0**.

Next ready task: contract-v14 must require exact built-in `str`/`bytes` before special-method access, reject surrogate code points before hashing, and extend the portable device-alias and Unicode-noncharacter policies. All 23 fresh cases must become regressions before new exact-head independent reviews.

Ledger after closure: **313 completed, 104 failed, 13 queued, 0 running**.
