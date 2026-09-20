# Cycle 253 — controller cache isolated, hardcoded workflow mandate failed closed

- Cycle ID: `20260920T115708Z-cycle253`
- Started: `2026-09-20T11:57:08Z`
- Closed: `2026-09-20T12:09:39Z`
- Operations head immediately before checkpoint write: `00f5e4384b85375004a84053535252780ebf2faf`
- Decision: **FAILED CLOSED**
- Authenticated candidate receipts: **0**
- External evidence anchor: **NOT PUBLISHED**
- Safety/Metrology: **DEFERRED**
- Phase 1: **IN_PROGRESS**
- `main`: untouched

## Preflight and ownership

This cycle continued from the Cycle 252 checkpoint, preserved rejected PR #202 unchanged, and re-authenticated current state:

- `main`: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`, draft/open, zero submitted reviews
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`, draft/open, zero submitted reviews
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`, draft/open, zero submitted reviews
- rejected PR #202: `d4884736f2035f12a9911427b4c403b8e2220b6a`
- starting operations head: `14cf81464b26cbb8458c77d04e5cbc23d0546ef4`
- previous checkpoint: `research/operations/cycles/20260920T105609Z-cycle252-pr202-controller-pyc-failed.md`, blob `cda4333909dc020fae56de0e57add05fe59e4f5f`

Required documents were read from their actual refs:

- six-month plan: `7e167ace4db01204fe509c30a4baa36e38fe3f67`
- Phase 1 status: `fbfc86a584516c73e4651127fc6fae650c4a107e`
- council: `d3876af122f5aebcc57fa1b7bf1500c58f3a27a8`
- Research Council skill: `a21d362b720a01311fe179d68e4fab57f81f2873`
- operations README: `b0c6cc46423052f2190421618356bfa1a37cc6dc`
- PR #2 AGENTS: `e58f6677f778f58f0df16ad537729c3da39879e1`
- PR #2 Workbench skill: `793dd280bcb8c3d34155fb0c36629f004a9d9e0a`
- PR #3 integration plan: `d9ccb6b2d3a0fbb592d91038ed599bffaa1f5ac8`

No Cycle 253 successor or competing writer existed. One specialist received exclusive ownership of fresh PR #2-based source branches and unique Cycle 253 authority/index/readiness/failure paths.

## Actual specialist execution

- team/role: `scientific_computing::computational_scientist`
- runtime/task ID: `/root/cycle253_controller_cache`
- task: `phase1-workbench-controller-cache-isolation-recovery`
- exact base: PR #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- one diagnosed recovery; no further retry

The candidate establishes job-wide `PYTHONPYCACHEPREFIX=/tmp/cycle253-controller-pycache` before every controller-side Python process, creates and restricts that external directory before setup/install, and adds an executable regression proving imports put bytecode outside the checkout while the controller status remains byte-identical and empty. It preserves authority → exact registry → repository-owned readiness → PR-open dispatch ordering.

## Initial failure retained

- Draft PR: [#203](https://github.com/dev091/Project-Om/pull/203)
- exact head: `ede17258dbcacf6577938d712ddb6119ca8450bb`
- tree: `971319e3561d81166cb779142e1d52a7e66780aa`
- [run 35509549520](https://github.com/dev091/Project-Om/actions/runs/35509549520)
- job: `106074946534`
- artifact: `10604893677`, 626 bytes
- artifact SHA-256: `01767a85707f4bccf4225605e564b05e24101a41d5a42dbb8c34c7dd757e7d96`
- outcome: authority loader rejected non-canonical operations-record bytes because the generated JSON records lacked a required trailing newline.

Initial authority/index/readiness operations commits were respectively `d1b018eeb457b6dd333fed463b155b8a4c56e0c2`, `29f5b3a0adc195de3f63c9d9e9bfa8a2b2db6841`, and `34f5f9c174d921b1648b5a4c0fbeb9579fa2214f`.

The failure is preserved at:

- operations commit: `bf3b8045a7ed0c7f450859a2c9af2e5520991df4`
- path: `research/operations/failures/20260920T120504Z-cycle253-noncanonical-records-failed.json`

PR #203 remains unchanged. The single recovery republished canonical newline-terminated operations records without weakening the loader.

## Recovery source and records

Recovery source:

- Draft PR: [#204](https://github.com/dev091/Project-Om/pull/204)
- exact head: `1d9cc97cc32b29a3fe2b56366cd6b2c739bc5464`
- tree: `a89dd0a6f19e5c0d53d0c4903c364e39d938324e`
- workflow blob: `acd352df23326b4e11c48823642909705deedcdf`
- workflow SHA-256: `08df0ec072eb60b283358ec9b1939565f45274835ab02833b19d0d82535d6aff`
- workflow size: 9,837 bytes
- source manifest blob: `7d41c0c9edf204095c5f8ae46b14bfbefc917152`
- source manifest SHA-256: `4cec642c3e46e990bc49a1c2d467b927ae16b7d98cbd162ad26a442858f61ced`
- source manifest size: 4,275 bytes
- controller-cache regression blob: `27af14dd8b73e984307e9b3aff1447c254421cd1`
- regression SHA-256: `19478dc560f899c108604ba32eae3bccac24959bae0499d1fe44bb5bd359185a`
- regression size: 1,839 bytes

Canonical recovery authority:

- operations commit: `195127de993d4e07a0a5acd3bd0f975d0c2b804f`
- path: `research/operations/authorities/20260920T120504Z-cycle253-workbench-source-authority-recovery-r1.json`
- blob: `0ba94c3b49039373d29007fe0288a50a23f2e826`
- SHA-256: `3d5acfe078bc87efa816190a7c3e7d8499aed209f48434d416fec198b2c86ffd`
- size: 1,449 bytes

Exact registry:

- operations commit: `828658544ffceea5f247956c961ec124949d5118`
- path: `research/operations/authority-index/1d9cc97cc32b29a3fe2b56366cd6b2c739bc5464.json`
- blob: `f54e4d6b0ec5d9c02f40b05eb2d6a44ce8610c63`
- SHA-256: `deb729ebb7f061d0ff92357f4bcab37788f47b2b86c1135a37237987591d56f4`
- size: 433 bytes

Repository-owned readiness:

- operations commit: `4f8018f9c195da698856097fc33540a55f666ebc`
- path: `research/operations/readiness/by-revision/1d9cc97cc32b29a3fe2b56366cd6b2c739bc5464.json`

All records were published before Draft PR #204 was opened.

## Recovery failure retained

Recovery [run 35509690288](https://github.com/dev091/Project-Om/actions/runs/35509690288), job `106075317468`:

- exact checkout/head proof: PASS
- supported Python setup: PASS
- existing runtime requirements: PASS
- canonical readiness/registry/authority parsing: advanced past Cycle 253 record formatting
- effective authority gate: FAIL
- focused seeds: SKIPPED
- full repository gate: SKIPPED
- checksum/transcript index: SKIPPED
- authenticated receipts: 0

The exact error was:

`ValueError: operations source authority omits a mandatory file`

Lead-assistant source inspection pinned the root cause to `src/council/workbench.py`: the mandatory set hardcodes `.github/workflows/cycle252-readiness-dispatch.yml`. The recovery authority correctly identifies the exact Cycle 253 workflow, but no Cycle 253 record can satisfy that obsolete literal. Accepting the wrong Cycle 252 file would break exact execution-workflow provenance, so the run correctly failed closed.

Recovery artifact:

- ID: `10603844718`
- size: 627 bytes
- ZIP SHA-256: `45c74bfa16e7d8e953aa1bbe63fbe2fc55925b97b96160cda5b5a4419ba5066b`
- independent connector download digest: MATCH
- contents: `head.txt`, `tree.txt`, `operations-head.txt`, zero-byte `controller-before.nul`
- no test, receipt, event, transcript, checksum or success evidence

Final failure record:

- operations commit: `00f5e4384b85375004a84053535252780ebf2faf`
- path: `research/operations/failures/20260920T120755Z-cycle253-hardcoded-workflow-mandate-failed.json`

## Decision and next dependency

Controller-wide external bytecode-cache isolation and its regression are present in the bounded source candidate, but they were not accepted because the authority gate failed before test execution. No unchanged rerun is permitted. No external evidence anchor exists, so Safety and Metrology were correctly deferred and no PR #3/carrier update is authorized.

The 10 ms monitor remains sampled-only. No untrusted-code sandbox, authenticated external source-body evidence, scientific capability, physical execution, Vishnu or Mahesh certification is claimed.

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

Next ready task: create a fresh PR #2-based successor that replaces the hardcoded Cycle 252 workflow literal with an exact manifest-and-operations-bound execution-workflow identity, requires that exact identity at loader/verifier boundaries, adds omission/substitution/generic-path regressions, retains controller cache isolation and the ordered readiness dispatch, then performs full exact-head execution and external anchoring before independent reviews.
