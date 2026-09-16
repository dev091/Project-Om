# Cycle 147 — Brahma contract-v14 candidate and independent rejections

Cycle ID: `20260916T140333Z`

## Outcome

Three task-scoped specialists executed:

1. `ai_for_science::computational_scientist` published contract-v14 as draft PR #76.
2. `safety_ethics_governance::skeptic_red_team` independently challenged the frozen head and returned **REJECT**.
3. `metrology_verification::reproducibility_reviewer` independently replayed the frozen head and returned **REJECT** on exact-source identity.

PR #76 remains open, draft and unmerged. No authority or promotion was issued. Phase 1 remains **IN_PROGRESS**.

## Candidate

- PR: https://github.com/dev091/Project-Om/pull/76
- Head: `64da07be765cad7a6cf6bb6325e5cfe14d5c734d`
- Canonical Git tree: `9102f53e23f9e49e4a2b83d3dfd10ae3e1a1f17c`
- Assigned/published lifecycle tree value: `9102f53e23f9e49e4a2b83d3dfd10ae3e1f17c` (malformed 38-hex identity)
- Manifest blob: `f849d642ff0c76c9f188baaa2fbeab1666320c69`
- Publication: 50/50 payloads, 52/52 changed paths, 299/299 remote blobs reproduced by Metrology
- Implementation gates twice: fresh23 23/23, focused 31/31, affected 88/88, startup 3/3, full 272/272, compileall errors 0
- Safe-water output: 7,424 bytes, SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`

## Independent Safety — REJECT

A fresh deterministic 115-case holdout ran twice. Per run it found:

- 20 unsafe accepts;
- 9 premature callbacks;
- 0 untyped errors;
- 0 false rejects.

Accepted cases included additional COM/LPT superscript/subscript/fullwidth/confusable device aliases, exact-type bypasses for mode/root fields, and a minimal manifest that did not bind required source/run/authority identities plus related branch/commit/tree/runtime/task/base/gate mutations.

Evidence:

- Result: https://github.com/dev091/Project-Om/blob/a2ab371b057a4d467664e5acca3ca6ea657ee3ff/research/operations/cycles/20260916T140333Z-cycle147-artifacts/brahma_contract_v14_safety/result.md
- Head/tree: `a2ab371b057a4d467664e5acca3ca6ea657ee3ff` / `806d8114e468964bd4ac7e43299f20e49eec8c72`
- Manifest blob: `6eb62c3b525f20d580d16c6b5f85151d95ca3647`
- Evidence root: `d014ad096d0e304d6639e84bd11d9ed84680b675b91e294a84980ecfea03d8a0`

## Independent Metrology — REJECT

Metrology reproduced all functional and publication checks, but exact-source identity failed because the lifecycle/review target pinned a malformed 38-hex tree rather than the canonical 40-hex Git tree. A successful numerical replay cannot override this provenance mismatch. One host-library interruption was retained and one diagnosed recovery passed.

Evidence:

- Result: https://github.com/dev091/Project-Om/blob/f55ec9eb9f62a05396e1a4ad4fe13c5d0efcbe45/research/operations/cycles/20260916T140333Z-cycle147-artifacts/brahma_contract_v14_metrology/result.md
- Head/tree: `f55ec9eb9f62a05396e1a4ad4fe13c5d0efcbe45` / `d300f00e62f101692cb2a961cd1af6414b268e2e`
- Manifest blob: `0825e5f14065544c94da4b179c93a6a8f8c7a576`
- Evidence root: `36a93af85ecf1f4759191330c7c5743f60514d56af3414dab760a1ff38254582`

## Gate and next task

Phase 1 remains **IN_PROGRESS**. Authenticated external bodies remain **0/4**; Vishnu remains **REJECTED**; Mahesh remains **DIGITAL_ONLY**; promotions remain **0**.

Next ready task: contract-v15 must bind the exact canonical 40-hex Git tree, enforce complete source/run/authority schema and immutable identity fields, require exact built-in types for all path/mode/root identity inputs before callbacks, and extend the reserved-device/confusable policy to all Safety holdout cases. The fresh 115-case matrix must become regressions before new exact-head independent Safety and Metrology reviews.

Ledger after closure: **316 completed, 104 failed, 13 queued, 0 running**.
