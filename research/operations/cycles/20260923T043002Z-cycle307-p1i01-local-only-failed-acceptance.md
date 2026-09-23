# Cycle 307 P1-I01 local-only failed-acceptance checkpoint

- Recorded UTC: `2026-09-23T04:30:02Z`
- Lifecycle verdict: **FAILED_ACCEPTANCE / LOCAL_ONLY / NOT_PUBLISHED / NOT_REVIEW_READY**
- Actual specialist: `scientific_computing::computational_scientist`
- Runtime: `/root/cycle307_p1i01_canonical_successor`
- Exact requested parent: `2d6fa10ef9f01f1de829e073a5f9ab517f0fd4a6`
- Local diagnostic commit: `43a04654460a3fe4038b5e213cd832093b570da2`
- Local diagnostic tree: `02b6e14d16fed20c693fecafc9239ce19dafa120`
- Local checkpoint SHA-256:
  `b4c3ce516862584957cc1fca115e5a7b00625bb3cee2c19049b13cab48f7021c`
- Source branch/PR/head: none.
- Dispatch/merge/authority publication: `0/0/0`.

## Bounded implementation

The local diagnostic reconstructed a current-main successor with the reviewed PR
#250 scope, PR #247 complete receipt closure, and Cycle 303's real canonical
command tree. The source map bound all `16/16` canonical test modules. Six
Cycle 306 validator regressions were added: stale validator self-pin, disabled
full suite, failure-masked full suite, two uses-step credential injections, and
verifier credential persistence.

Selected exact SHA-256 identities:

- workflow: `fae9556f0367a775ed954085636da13e56ed2d5944ffe519b7188b1ee42700af`
- validator: `e3040d3101cec2d5ad0b488c0be2f9774c645e2746d2bfc528d8dc46ba5cf3b0`
- receipt verifier: `ee14075225418fcb1be50b97bef7fe0392b2793187d88f96ede856b1dcbef7ff`
- six-regression test: `1df9a099f818245e52e86d3cf05d05d48d13045ed0ecb879ccd8a906a1a4f6bd`
- 16-module contract test: `d09093922cffa90680c92741f0adb65bb9e30fba9cc2e75f8f52e995e230f96a`
- 16-module source map: `ae6f2e9ebcf8da23e1b71ad02e7c1dbff128b9eafeee71cd291cf9d72b3d4134`
- water test: `a077412a178247efd7aa6b3a5b1ae8b35150b74f2fdb8fa0cb07769079b67a39`
- parallel integration test: `97433935a19c1c8d45eda692d63bf7f8298377e66a93971977e5c80014dff22e`
- integration source map: `7d8d7d13276f2e137391757556554b2d94c6665d16962da9de1fbdfdc64e07e3`

## Execution evidence

- Structural validator: PASS.
- Cycle 307 six-regression plus 16-module contract: `11/11 PASS`.
- Checkout-clean cache regression: `1/1 PASS`.
- Hash-locked offline install: `22/22` wheels with
  `--require-hashes --only-binary=:all:`.
- Locked affected replay with exact runner identities: `66/66 PASS` in
  `93.883 s`.
- Water/PNA/evidence replay after diagnosed integration fix: `81/81 PASS`.
- Compile/import: PASS.
- Full repository discovery was attempted once in the locked environment and
  interrupted after approximately four minutes after observing one failure and
  seven errors. It did not reach a final count or traceback. This incomplete
  gate is the acceptance blocker.

Negative results retained:

1. Initial water replay failed because PR #250's simplified test was
   incompatible with the integrated advanced schema. The exact advanced test
   was restored and the bounded replay then passed.
2. Initial broad replay on an unsupported host produced 13 failures because
   locked package and runner identities were absent. The exact offline
   environment and runner-identity replay closed those bounded failures at
   `66/66`.
3. The full gate remains failed/incomplete and is not relabeled green.

## Boundary and next action

No source branch or draft PR was created because the required full repository
gate did not complete green. The local commit/tree are diagnostic only and are
not repository authority.

Next cycle: start from exact current main; use this checkpoint only as
non-authoritative diagnostic evidence; reproduce and diagnose the first full-gate
failure/error once; publish a fresh candidate only after one complete green
locked gate. No independent Safety or Metrology review may start against this
unpublished target.

Phase 1: `IN_PROGRESS`; source bodies: `0/4`; Vishnu:
`NOT_GRANTED`; Mahesh: `DIGITAL_ONLY`.
