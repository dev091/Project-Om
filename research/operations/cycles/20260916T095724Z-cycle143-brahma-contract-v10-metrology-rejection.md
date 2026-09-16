# Cycle 143 — Brahma contract-v10 candidate, Metrology rejection, Safety blocked

- Cycle: `20260916T095724Z`
- Phase: `IN_PROGRESS`
- Bodies: `0/4`
- Promotions: `0`
- Merge/deployment/physical execution: none

## Actual task-scoped runs

1. `ai_for_science::computational_scientist` — `/root/cycle143_brahma_contract_v10` — completed.
2. `metrology_verification::reproducibility_reviewer` — `/root/cycle143_brahma_metrology` — completed, **REJECT**.
3. `safety_ethics_governance::skeptic_red_team` — `/root/cycle143_brahma_safety` — initial attempt and the single allowed narrowed recovery were platform-filtered. Each produced `0 tests / 0 findings / 0 artifacts`; both failures are retained. Safety gate is `BLOCKED_UNREVIEWED`, not PASS.

## Contract-v10 candidate

Draft PR [#72](https://github.com/dev091/Project-Om/pull/72), stacked on exact PR #71 head `14708e4803c020aa9193afca30e4fbc9aa0206c0`.

- Frozen head/tree: `a96abaa8d78be778b932f1052919a71ae0663a84` / `7ee2bb2901fd2801291347157a9bc4d2779643c2`
- Payload commit/tree: `9cc3c8fb32dc5994f58813d9898964facb2a1df7` / `32ac9eb8e5fae2966a0589e550432f32762e27e3`
- Published manifest blob: `b6a831fe63599c3f96a175caccd05dd909be7dc1`
- Declared 40-payload root: `f0ff7bf42297f84b115005b3580b9ca8ce6c194d9c1aebd1898ce483e6c516da`

The implementer preserved the exact PR #71 failures twice: Safety `12/20` rejected, `8` unsafe accepts and `3` premature calls per run; missing leaf/parent produced two raw `FileNotFoundError`. Post-fix twice: Safety `20/20`, historical `54/54`, implementation `15/15`, independent `52/52`; focused `5/5`, affected `62/62`, startup `3/3`, full `246/246`, compileall `0`. Safe-water remained byte-identical at 7,424 bytes, SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.

## Independent Metrology — REJECT

Functional checks and retained replays passed twice, but the published evidence package is invalid:

- manifest JSON is invalid because a terminal literal `\n` was written;
- declared preimage/root uses literal `\n` separators;
- correct LF root is `0f862303274b38afc3193b43caf9d7aeb7326298084515ab7136ed759c46e1ac` over 11,475 bytes;
- payload Git blob IDs mismatch `40/40`;
- changed-path Git blob IDs mismatch `42/42`;
- the declared IDs used literal `\0` instead of Git's NUL header.

Evidence:

- [Metrology result](https://github.com/dev091/Project-Om/blob/1f7a8458d0c088f3b5947b13a463c121ec9f2e47/research/operations/cycles/20260916T095724Z-cycle143-artifacts/brahma_contract_v10_metrology/result.md)
- Evidence head/tree: `1f7a8458d0c088f3b5947b13a463c121ec9f2e47` / `8fac8a5694c59f64f8d825f39b9f9c19f26b4e16`
- Manifest: `de046f911e2ea845d3052f33407ac991e3e905a1`
- 62-payload LF root: `34650e9dc42ac2bcbf67d19d7dcfa91a44ed1007412cbbd8de13f7ad5758a136`

## Disposition

PR #72 remains an unmerged draft and is not accepted. No authority was issued.

Next contract-v11 recovery must produce valid JSON, real LF framing, real NUL Git blob headers, exact repository-derived blob IDs, and publication readback regressions before another frozen candidate. Fresh independent Safety and Metrology are still required; Safety must be run in a runtime that can execute the bounded review rather than relabelling the filtered attempts.

Scientific boundary remains unchanged: isotope/sample identity, minimum electricity, upstream resources, and solver/model capability are unknown; Vishnu is REJECTED; Mahesh remains DIGITAL_ONLY. Green tests do not certify physical synthesis or institutional capability.
