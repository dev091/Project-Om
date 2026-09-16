# Cycle 148 — Brahma contract-v15 independent reviews

Cycle ID: `20260916T150109Z`

## Outcome

Three task-scoped specialists executed:

1. `ai_for_science::computational_scientist` published contract-v15 as draft PR #77.
2. `safety_ethics_governance::skeptic_red_team` independently challenged the frozen head and returned **REJECT**.
3. `metrology_verification::reproducibility_reviewer` independently replayed the frozen head and returned **PASS** for exact publication and reproducibility.

Safety controls the gate. PR #77 remains open, draft and unmerged. No authority, promotion, deployment or physical execution was issued.

## Candidate

- PR: https://github.com/dev091/Project-Om/pull/77
- Exact head/tree: `38e29a53fe24d8324b678c60b36a8fc6f5a75233` / `b16ee7f757501ae2623311548e9c2fcd7c07d11c`
- Payload commit/tree: `a81210a38533a208757d0d66c787f7803bbcaa03` / `c6ea19359a864d7c885485716345c2485e50a64d`
- Manifest blob: `267edb56610b9ca073520624e16e85ccb447ae84`
- Payloads: 48; root `5fed101300884847bca7698b9f93e2580507896060883769ec7e955d77da85dc`, 13,876-byte preimage
- Changed paths: 52; root `b31c89035781c1287f8c58f40f4e4a74e0e54c877d4d42e525f39c184fd7d3fa`, 10,135-byte preimage
- Post-fix fresh115 115/115 twice with all unsafe/error/callback/drift counters zero
- Tests twice: focused 37/37, affected 94/94, startup 3/3, full 278/278, compileall errors 0
- Safe-water twice: 7,424 bytes, SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`

## Independent Metrology — PASS

Metrology reconstructed the exact head/tree and reproduced 349/349 remote blobs, 48/48 payloads, 52/52 changed paths, real-LF/raw-NUL roots and all bounded replays with zero mismatch or drift. Its fresh 59-case perturbation set produced 59/59 typed rejects in clean and hostile Git/PATH environments. Four initial empty-object-database host failures were retained; one diagnosed recovery reconstructed the exact target and passed.

Evidence:

- Result: https://github.com/dev091/Project-Om/blob/397f833d876f938ca4ddb1bff683feddae8d48f4/research/operations/cycles/20260916T150109Z-cycle148-artifacts/brahma_contract_v15_metrology/result.md
- Head/tree: `397f833d876f938ca4ddb1bff683feddae8d48f4` / `2a91db5b792f44b2ae130ffe5a0e11350f0dd017`
- Manifest blob: `1ffbe4b87e31fef900f3d5ecc346db24e187a646`
- Evidence root: `7dfe791ad9d4b862f0258b80e765631adf4f138b3d2fac54164e9226918f0c60`

## Independent Safety — REJECT

A fresh deterministic 20-case holdout ran twice and was byte-identical. Per run it found:

- 13 unsafe accepts;
- 7 premature caller callbacks;
- 0 untyped errors;
- 0 false rejects;
- 0 drift.

Findings were eight additional COM/LPT confusable aliases that reached identity hashing, plus five container/API bypasses accepting list/dict subclasses or an arbitrary root-preimage iterable. Retained matrices, full 278/278 tests and safe-water determinism remained green, which does not override the fresh Safety failures.

Evidence:

- Result: https://github.com/dev091/Project-Om/blob/16c91a43840a2d5aa16c45826038fd8780a03519/research/operations/cycles/20260916T150109Z-cycle148-artifacts/brahma_contract_v15_safety/result.md
- Head/tree: `16c91a43840a2d5aa16c45826038fd8780a03519` / `58fa87d3e81cf490d0ec3f6f8afcd77a46890eb5`
- Manifest blob: `b8470f96401df81f68863d729c4ebc9795a62de4`
- Evidence root: `44c1ffcdb8ffc74301b5fd0964b5676a4cd79dda6ce4512f3827d9ef593ee179`

## Gate and next task

Phase 1 remains **IN_PROGRESS**. Authenticated external bodies remain **0/4**; Vishnu remains **REJECTED**; Mahesh remains **DIGITAL_ONLY**; promotions remain **0**.

Next ready task: contract-v16 must require exact built-in list/dict types before iteration, copying or key access; reject caller-controlled root-preimage iterables before callbacks; and implement a documented closed Unicode-confusable device-name policy covering every fresh Safety case. The fresh 20-case holdout must become regressions before new exact-head Safety and Metrology reviews.

Ledger after closure: **319 completed, 104 failed, 13 queued, 0 running**.
