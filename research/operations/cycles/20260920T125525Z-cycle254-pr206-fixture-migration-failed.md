# Cycle 254 — workflow identity bound, retained fixtures failed closed

- Cycle ID: `20260920T125525Z-cycle254`
- Started: `2026-09-20T12:55:25Z`
- Closed: `2026-09-20T13:19:55Z`
- Operations head immediately before checkpoint write: `e49a7f638c398101aef1eacfadfce831e1ab686f`
- Decision: **FAILED CLOSED**
- Authenticated candidate receipts: **0**
- External evidence anchor: **NOT PUBLISHED**
- Safety/Metrology: **DEFERRED**
- Phase 1: **IN_PROGRESS**
- `main`: untouched

## Preflight and ownership

The cycle continued from the Cycle 253 checkpoint and preserved rejected PR #204 unchanged. Current state was authenticated:

- `main`: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`, draft/open, zero submitted reviews
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`, draft/open, zero submitted reviews
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`, draft/open, zero submitted reviews
- rejected PR #204: `1d9cc97cc32b29a3fe2b56366cd6b2c739bc5464`
- starting operations head: `716598ca2f00dcc18f0f6f95f8d4a2d37ba1471a`
- previous checkpoint: `research/operations/cycles/20260920T115708Z-cycle253-pr204-hardcoded-workflow-failed.md`, blob `e8f4d2fb02d52ab0f3ae9dc02feb4c613ddab8f4`

Required documents were read from their actual main, operations, PR #2 and PR #3 refs. Their blob identities remained:

- plan `7e167ace4db01204fe509c30a4baa36e38fe3f67`
- Phase 1 status `fbfc86a584516c73e4651127fc6fae650c4a107e`
- council `d3876af122f5aebcc57fa1b7bf1500c58f3a27a8`
- Research Council skill `a21d362b720a01311fe179d68e4fab57f81f2873`
- operations README `b0c6cc46423052f2190421618356bfa1a37cc6dc`
- PR #2 AGENTS `e58f6677f778f58f0df16ad537729c3da39879e1`
- PR #2 Workbench skill `793dd280bcb8c3d34155fb0c36629f004a9d9e0a`
- PR #3 integration plan `d9ccb6b2d3a0fbb592d91038ed599bffaa1f5ac8`

No Cycle 254 successor or competing writer existed. One specialist owned fresh PR #2-based source branches and unique Cycle 254 records.

## Actual specialist execution

- team/role: `scientific_computing::computational_scientist`
- runtime/task ID: `/root/cycle254_workflow_identity`
- task: `phase1-workbench-execution-workflow-identity-recovery`
- exact base: PR #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- one diagnosed recovery; no further retry

The candidate removed the Cycle 252 workflow filename literal. The source manifest now declares an exact execution-workflow path and full path/blob/SHA-256/size identity. Immutable operations authority independently repeats that identity, lists the workflow and authority manifest among required files, and the loader verifies exact current bytes. Canonical `.github/workflows/*.yml|*.yaml` constraints and absence, omission, substitution, generic/latest, manifest/operations disagreement, wrong identity and control-path regressions were added. Controller-wide external `PYTHONPYCACHEPREFIX` and ordered authority → registry → readiness → PR-open dispatch were retained.

## Initial failure retained

- Draft PR: [#205](https://github.com/dev091/Project-Om/pull/205)
- exact head: `bd8def62c83e56a8ca1a30ae919ce388b870d42f`
- tree: `34b03c1ff894b574d455a57dc9ec8cfa951fddd0`
- [run 35512631727](https://github.com/dev091/Project-Om/actions/runs/35512631727)
- job: `106083103875`
- artifact: `10606147496`, 628 bytes
- artifact SHA-256: `c04bf972502db1303feb206b3962ed189ad28d24c00bcdd9b165caf2ef33d9ad`
- outcome: operations authority copied the manifest-declared files but omitted the exact authority-manifest file identity itself; the loader correctly rejected it as a missing mandatory file.

Initial authority, registry and readiness commits were published in order as `619e5be81aaa8ee10ec469dbd907f69349d74e88`, `82897bfc2c9ec71be9c2c72c37881acbae576b7a`, and `075f828ba2e380d2373644cab3a9f8712665d7c0`.

The failure is preserved at:

- operations commit: `d9381ef5`
- path: `research/operations/failures/20260920T131000Z-cycle254-manifest-required-file-omission-failed.json`
- blob: `b2755197e3bcd43a3b4b297b2cf2296166d9f9b4`

The single recovery added an explicit omission regression and a complete authority required-file set.

## Recovery source and records

Recovery source:

- Draft PR: [#206](https://github.com/dev091/Project-Om/pull/206)
- exact head: `7f7cbebfcfff62ee5a290b606f8688fb340bd757`
- tree: `4a384a434b5ac5de12d380384ce006f5d60f4c71`
- execution workflow path: `.github/workflows/cycle254-execution-workflow-identity-recovery.yml`
- workflow blob: `8b6022b56d464e06200b136abc70c7f4666fbd35`
- workflow SHA-256: `86b1837b3a52c2468ca83e2c68ffdb600c6013089f7c8f589d4d66b29e90431d`
- workflow size: 11,101 bytes
- authority manifest blob: `067fc61e849c08c11600559b825b55a6f74c8361`
- manifest SHA-256: `ee40c103f7f5b8b259b8e708eea65414b8e1bbefab794bcac5396db1c7a56f83`
- manifest size: 4,745 bytes

Recovery operations records were published before PR dispatch:

- authority commit: `2f7ad49bb60f35930f3308010519ca6bc339ff17`
- authority path: `research/operations/authorities/20260920T131700Z-cycle254-recovery-workbench-source-authority.json`
- authority blob: `55e55f5a8fa01b532846dad918db4c5d8d513724`
- authority SHA-256: `3c9c173889e018fb80793e33292a4d9f0a7b4dc9d9e2a5ee6d46e123b70413cd`
- authority size: 4,066 bytes
- exact registry commit: `03a04785f8ab3f6979c4d3f41ba940983774074d`
- registry path: `research/operations/authority-index/7f7cbebfcfff62ee5a290b606f8688fb340bd757.json`
- registry blob: `9b88052a397486641d6480fb28954210881acdfa`
- registry SHA-256: `10553a5a460065b839dc4bfaac382984fa59b15b83b867b4857014a4c534e3f0`
- registry size: 430 bytes
- readiness commit: `8161fb121d15bea31098fbc9b2068fed2c68dea7`
- readiness path: `research/operations/readiness/by-revision/7f7cbebfcfff62ee5a290b606f8688fb340bd757.json`
- readiness blob: `41b3d414088df5933d5d1b15c9aeb11477c9e396`
- readiness records revision: `03a04785f8ab3f6979c4d3f41ba940983774074d`

## Recovery execution evidence

Recovery [run 35513062188](https://github.com/dev091/Project-Om/actions/runs/35513062188), job `106084268701`:

- exact checkout/head/tree proof: PASS
- dependencies: PASS
- repository-owned readiness and exact workflow authority: PASS
- focused seed 23: 23 tests, 7 PASS and 16 ERROR
- focused seed 424242: SKIPPED
- full repository gate: SKIPPED
- transcript/checksum index: SKIPPED
- external evidence anchor: NOT PUBLISHED
- authenticated receipts: 0

Independent raw-log and artifact inspection reproduced two blockers:

1. `tests/test_cycle254_controller_cache.py` still opens the obsolete nonexistent `.github/workflows/cycle254-controller-cache-isolation.yml` instead of resolving the workflow identity from the manifest.
2. Fifteen retained `tests/test_workbench.py` cases construct local `authority.json` fixtures without the newly mandatory `execution_workflow` object and fail in setUp with `ValueError: unsupported or incomplete authority manifest`.

Recovery artifact:

- ID: `10605907571`
- size: 3,671 bytes
- ZIP SHA-256: `4ec2e9c73712a33183daf0fe47b4407f2dd848448f6e9cc6d518a6f6afbf6471`
- independent connector download digest: MATCH
- evidence files: verified authority, exact head/tree/operations head, controller-before, seed-23 log/receipt/status files
- no seed-424242, full-suite, receipt/event/transcript package, checksum index or success evidence

Final failure record:

- operations commit: `e49a7f638c398101aef1eacfadfce831e1ab686f`
- path: `research/operations/failures/20260920T131900Z-cycle254-recovery-fixture-migration-failed.json`
- blob: `72e3c851b252343a507147a32108d2dd159e3705`

## Decision and next dependency

The exact execution-workflow identity now reaches and passes the repository-owned authority gate. The source candidate remains rejected because retained fixtures were not migrated and the controller-cache regression retained another filename literal. The single recovery budget is exhausted; PR #206 must not be rerun unchanged or relabelled accepted.

No complete exact-head evidence package or immutable external anchor exists. Safety and Metrology were correctly deferred; no PR #3/carrier update is authorized.

Gate state:

- repository/run authority: `NONE / NON_AUTHENTICATING`
- authenticated external source bodies: `0/4`
- authenticated candidate receipts: `0`
- Safety: `DEFERRED`
- Metrology: `DEFERRED`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`
- `main`, PR #1, PR #2 and PR #3: untouched

Next ready task: create a fresh PR #2-based successor that migrates every local authority fixture through one exact `execution_workflow` helper, makes the controller-cache regression resolve the manifest-declared workflow instead of any filename literal, preserves all workflow-identity attacks and ordered readiness dispatch, and then performs full exact-head execution and external anchoring before independent reviews.
