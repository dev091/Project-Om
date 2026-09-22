# Cycle 297 — P1-I01 executable evidence recovery

Status: **LOCAL_GREEN / NOT_ACCEPTED / REVIEW_REQUIRED**.

Actual specialist execution: `software_engineering::reliability_engineer`, runtime `/root/cycle297_semantic_evidence_recovery`, from 2026-09-22T18:04:15Z to 2026-09-22T18:39:35Z. Lead-assistant verification is separate.

## Frozen inputs and ownership

- Exact current main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`.
- Rejected PR #242 remains unchanged at `5afd1e7bd3b01603bbc99ccefaa6f2fd617e4cea`; it is not relabelled accepted.
- Cycle 296 Metrology rejection remains at operations revision `41ab7bed608f2e48ef4483b631999244bfd77ac8`.
- Cycle 296 Safety rejection remains at operations revision `4eeefd88a050d74bf993f77d7b12ec52ad852ec4`.
- No pre-existing Cycle297 source branch or these run paths existed at preflight.

## Published bounded candidate

Fresh draft [PR #243](https://github.com/dev091/Project-Om/pull/243) was created from exact main.

- Head: `188c7e3a836a2afb0d98a15adbc06b3090fba28d`
- Tree: `1f5097356916e37d380e90327dad0c598c2ca991`
- Base: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Changed files: 10
- Readback: all 10 repository blob SHAs matched the locally tested bytes; exact path/blob/SHA-256/byte identities are in the gate log.

The candidate adds a pip-compatible 22-package transitive wheel lock with an artifact hash for every entry and requires `pip --require-hashes --only-binary=:all:`. It fails closed on absent, blank, or mismatched `ImageOS`, `ImageVersion`, `RUNNER_ARCH`, and `RUNNER_OS`. It replaces the self-declared matrix verdict with an executable one-to-one 80-case harness. The finalizer now semantically parses and cross-binds dispatcher and candidate proofs, requested revision/tree, operations head, environment evidence, all ten command status/limit records, log digests, aggregate completeness, and the atomic final state.

## Exact local evidence

- Hash-enforced offline installation: 22 packages / 22 authenticated wheel artifacts, PASS.
- Targeted suite in two isolated pycache paths: `19/19` and `19/19`, PASS.
- Executable matrix in two isolated runs: `80/80` executed and rejected; false accepts `0`, false rejects `0`, unexecuted `0`.
- YAML/AST validator and compile: PASS.
- Full repository replay: `60/60`, PASS.
- Source pre/post aggregate SHA-256: `02af2a039148fc78fc9655db072d68b92f541d1915f6d86a268ec64d0a40c110` both times.

Generic [CI run 35768384741](https://github.com/dev091/Project-Om/actions/runs/35768384741) passed `60/60`, but raw logs show checkout of synthetic PR merge `8f3961c2ec29d2aac50787dc19ad950d3cefc95d`, not exact head `188c7e3a...`. It used the repository's generic CI and produced zero artifacts. It is necessary software evidence only, not exact operational evidence or acceptance.

## Fail-closed boundary and next task

No dispatch, retry, merge, authority/readiness publication, permissions/credentials change, deployment, or physical action occurred. The required exact-head operational artifact is absent, so this candidate remains not accepted.

Next ready tasks are independent, exact-head reviews:

1. `P1-M01 metrology_verification::reproducibility_reviewer` replays PR #243 and inspects hashes, environment identity, all 80 derived results, bounds, digests, and the absent operational artifact.
2. `P1-S01 safety_ethics_governance::skeptic_red_team` challenges PR #243 independently, including coordinated evidence/proof mutations and all eight prior false-accept families.

Phase 1 remains `IN_PROGRESS`; source bodies `UNVERIFIED_0_OF_4`; Vishnu `NOT_GRANTED`; Mahesh `DIGITAL_ONLY`.
