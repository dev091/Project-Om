# Cycle 142 — Brahma contract-v9 candidate and independent rejections

- Cycle: `20260916T074246Z`
- Repository: `dev091/Project-Om`
- Phase: `IN_PROGRESS`
- Authenticated external source bodies: `0/4`
- Promotions: `0`
- Merge/deployment/physical execution: none

## Ownership and actual runs

1. `ai_for_science::computational_scientist`
   - Runtime: `/root/cycle142_brahma_contract_v9`
   - Task: `phase1-brahma-water-contract-9-recovery-cycle142-1`
   - Result: bounded candidate PASS pending independent review.
2. `safety_ethics_governance::skeptic_red_team`
   - Runtime: `/root/cycle142_brahma_safety`
   - Task: `phase1-brahma-contract-v9-safety-cycle142-1`
   - Result: **REJECT**.
3. `metrology_verification::reproducibility_reviewer`
   - Runtime: `/root/cycle142_brahma_metrology`
   - Task: `phase1-brahma-contract-v9-metrology-cycle142-1`
   - Result: **REJECT**.

The two reviews used distinct evidence branches and did not share conclusions before completing.

## Candidate

Draft PR [#71](https://github.com/dev091/Project-Om/pull/71) is stacked on exact PR #22 head `7ed090e40f0c3afd0246f72adfc92556e2c6ba39`.

- Frozen head/tree: `14708e4803c020aa9193afca30e4fbc9aa0206c0` / `a1211eba7c92e234b4451414e11f470dbcac851c`
- Payload commit/tree: `be33ada6e46d1e6151f8d5e767953e004a5a75e9` / `f02576206f364ea10969887995873c3062fc4ded`
- Manifest blob: `c58a734aea4f4a0fa74b8eb9753689a7cf62ce00`
- 40 evidence payloads, root `4ca75709889e4fde744d725f8680d9d75cade897f727b1785b6d28e2854accfa`

The implementer reproduced the prior `33/49` rejection with `16` unsafe accepts. Post-fix, twice: historical `54/54`, implementation `15/15`, original independent `49/49`, and new metadata `3/3` invalids rejected, with zero reported unsafe accepts, false rejects, untyped errors, leaks, or drift.

Tests passed twice: focused `21/21`, affected `57/57`, startup `3/3`, full `241/241`, compileall PASS. Safe-water output was byte-identical: 7,424 bytes, SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.

## Independent Safety — REJECT

Fresh 22-case matrix repeated twice:

- invalids rejected: `12/20`
- unsafe accepts: `8/run`
- premature Git operations: `3/run`
- safe controls accepted: `2/2`
- untyped errors, false rejects, drift: `0`

Unsafe accepts covered target and authority `.git/refs` symlinks, loose-object fanout symlinks, and portable-path failures for `CON`, `AUX.txt`, non-NFC text, and U+2028. Some authority-root symlink cases rejected only after a target Git operation.

Evidence:

- [Safety result](https://github.com/dev091/Project-Om/blob/a6c982ff9c1f87f98d3d69aeb12f9d6bb3875539/research/operations/cycles/20260916T074246Z-cycle142-artifacts/brahma_contract_v9_safety/result.md)
- Head/tree: `a6c982ff9c1f87f98d3d69aeb12f9d6bb3875539` / `06aec484728092d4286db11879874e4b7b41fa52`
- Manifest blob: `e15e7c7810de7aac6c288365ef0c2fb566e63744`
- 11/11 payload root: `d1fdc1e673ff9391c8b3ff6fb10980639e6c636d337229302613ce2af7f9028a`

## Independent Metrology — REJECT

The exact PR topology, all `40/40` candidate payloads, candidate root, retained matrices, suites, and safe-water bytes were reproduced. Fresh clean probes repeated twice found:

- missing trusted leaf: untyped `FileNotFoundError`
- missing trusted parent: untyped `FileNotFoundError`
- `2` untyped errors per run

Evidence:

- [Metrology result](https://github.com/dev091/Project-Om/blob/f4394cac92395f8df671235ebab14d7d598e35b8/research/operations/cycles/20260916T074246Z-cycle142-artifacts/brahma_contract_v9_metrology/result.md)
- Head/tree: `f4394cac92395f8df671235ebab14d7d598e35b8` / `0a20ea0c894a497850e1f598c3a0fe36e38967bd`
- Manifest blob: `a4426184bcfae86ea872b5416551b9ccc19c95f9`
- 19/19 payload root: `657851de98098cd528505deb56e48a6b1cdb9d8d9ffea38f8c801a90a867fb1e`

## Disposition and next dependency

PR #71 remains an unmerged draft and is not accepted. Its included proposed authority remains `PROPOSED_NOT_AUTHORITY`; no external operations authority was issued for a rejected candidate.

Next recovery must:

1. pre-validate both repository roots and every metadata component before any Git/path operation;
2. reject symlinked `.git/refs`, loose-object, pack, and info components;
3. enforce the established portable Unicode/device-name path policy;
4. translate missing trusted leaf/parent conditions into the typed fail-closed contract; and
5. publish a separately versioned frozen candidate, then obtain fresh independent Safety and Metrology reviews.

Scientific boundary remains unchanged: isotope/sample identity, minimum electricity, upstream resources, and solver/model capability are unknown; Vishnu is REJECTED; Mahesh remains DIGITAL_ONLY. Green software tests do not certify practical synthesis or institutional capability.
