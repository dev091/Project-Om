# Cycle 294 exact-main immutable-module recovery — published for independent review

- UTC cycle ID: `20260922T015211Z-cycle294-exact-main-gate`
- Runtime: `/root/cycle294_exact_main_gate`
- Actual role: `software_engineering::integration_engineer`
- Predecessor checkpoint: Cycle 293 failed closed at operations `4efb6b25e0b452b48213e4218863cca29d2a223a`
- Exact main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Exact main tree: `c5dfc94d4eff8e145ec966430955600da6da55ee`
- Verdict: `PUBLISHED / FROZEN / READY_FOR_INDEPENDENT_SOURCE_REVIEW / NOT_ACCEPTED`

## Diagnosis and clean reconstruction

Cycle 293's timeout is not treated as a product failure or as green evidence. Its workspace had exact-main bytes laid over integration-derived history and 68 non-main paths, seven of which were the unpublished candidate and 61 of which were integration/other paths. Two main blobs also differed. This topology made the long-running control non-exact and explains the inherited cache/topology contamination.

Cycle 294 created a new non-overlay reconstruction containing only the 67 repository-authenticated main blobs. The two differing blobs were fetched from the exact main revision. Every local Git blob then matched the repository inventory and `git write-tree` produced the exact main tree `c5dfc94d4eff8e145ec966430955600da6da55ee`. The seven Cycle 293 candidate files were copied only after their SHA-256 and byte sizes matched the failed-closed checkpoint.

## Bounded exact-tree gates

All commands used fresh run identity `20260922T015211Z-cycle294-exact-main-gate`, bounded timeouts, and external `PYTHONPYCACHEPREFIX=/workspace/scratch/617a0719676d/c294-pycache-015211`.

- candidate compile: PASS, exit 0
- parsed YAML + AST validator: PASS, exit 0
- immutable boundary behavior/mutation tests: `14/14` PASS in 1.028 s
- named matrix: `72/72` expected rejections; false accepts `0`; false rejects `0`
- exact-main default/affected discovery: `55/55` PASS in 1.794 s
- local candidate tree: `3654344a7ed0dbaa0bd4051edd82a647e562762a`

## Published candidate

Draft PR [#241](https://github.com/dev091/Project-Om/pull/241) is frozen at head `1adb7518cd963da0e93ea95528848370144257a1`, tree `3654344a7ed0dbaa0bd4051edd82a647e562762a`, parent exact main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`. All seven remote Git blobs read back with the tested identities; total bytes `75,120`. The PR is draft, open, unmerged and mergeable.

Generic Research-99 run [35677527127](https://github.com/dev091/Project-Om/actions/runs/35677527127), job `106587054047`, passed `55/55`. Raw logs prove checkout was synthetic merge `1b99118aa581fbc3945cd752a99c9af47bf746d8`; its tree equals the frozen head tree. This is tree-compatible CI evidence, not exact-head dispatcher authority and not operational dispatch evidence.

## Boundaries and next gate

No workflow dispatch, merge, authority/readiness publication, permission/credential/billing change, deployment, paid API, external message, or physical action occurred. PRs #238, #239 and #240 remain frozen and rejected; no predecessor failure is relabelled. No independent review has yet run.

Next ready tasks are independent, exact-head P1-S01 safety challenge and P1-M01 reproducibility replay against `1adb7518cd963da0e93ea95528848370144257a1`, with separate paths and no shared conclusion before review. Operational use remains blocked by absent dispatcher authority, unmerged workflow and unverified branch-protection state.

Phase 1 remains `IN_PROGRESS`; source bodies `UNVERIFIED_0_OF_4`; Vishnu `NOT_GRANTED`; Mahesh `DIGITAL_ONLY`.
