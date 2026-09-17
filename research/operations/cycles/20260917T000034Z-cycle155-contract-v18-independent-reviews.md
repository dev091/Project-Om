# Cycle 155 — contract-v18 candidate and independent reviews

## Outcome

Cycle `20260917T000034Z` invoked three actual task-scoped specialists:

1. `scientific_computing::computational_scientist` — `/root/cycle155_contract_v18`
2. `safety_ethics_governance::skeptic_red_team` — `/root/cycle155_contract_v18_safety`
3. `metrology_verification::reproducibility_reviewer` — `/root/cycle155_contract_v18_metrology`

The first implementation attempt encountered a platform-capacity error before any write. The single diagnosed retry completed; no further retry was used.

## Frozen candidate

Draft PR #80 is frozen at head `69a5de2428ba87c999f55435b8ff8f6d9e5a7636`, tree `a0445b2d9e7f4bc00d216308bbbafd32ac468be1`, sole parent rejected PR #79 head `8e7383c3c2165bb95c2a6875733a00041e2bcc7c`.

Contract-v18 validates every exact-dictionary schema key as built-in `str` before set, equality, lookup, copy, hash or serialization work. Implementer evidence used a complete 402/402-blob base and 404/404-blob candidate. Pre-fix Cycle154 attacks reproduced twice; post-fix bad counters were zero twice. Affected `115/115 ×2`, full `299/299 ×2`, startup `3/3 ×2`, compileall `0 ×2`, and safe-water 7,424 bytes were byte-identical.

## Independent dispositions

- **Safety: REJECT.** Exact checkout `404/404`. Fresh `86 cases ×2` produced, per run, 7 unsafe accepts, 0 callback cases/callbacks, 0 untyped errors, 0 false rejects, and 8/8 valid controls. Seven lowercase Unicode device-confusable `CON`/`COM1`/`LPT1` aliases bypass translation-before-uppercase ordering. Exact-key recovery itself passed.
- **Metrology: PASS.** Exact recursive checkout `404/404`, zero missing/extra/mismatch. Fresh `93 cases ×2` had zero unexpected accepts, callbacks, untyped errors, false rejects or drift. Affected `115/115 ×2`, full `299/299 ×2`, startup `3/3 ×2`, compileall `0 ×2`, and deterministic water replay passed. The initial 99-test selection mismatch is retained as non-acceptance evidence; one corrected selection passed.

The combined candidate remains **REJECTED** because both independent gates are required.

## State and next dependency

State advanced from revision 407 / blob `865407d0c370ae93612165bd8da4b19367fe63b0` to revision 408 / blob `c028417573dedfe16b4f88c542b6cccbf82aa61a` at commit `f64c5450ca963e6ba5b7f647aca96d4dcf417690`.

Counts: **325 completed, 105 failed, 16 queued, 0 running**.

Queued next task: contract-v19, applying Unicode case closure before repository-owned confusable translation and retaining the seven lowercase aliases plus case variants as regressions. Fresh exact-head Safety and Metrology reviews remain mandatory after a new frozen candidate.

Phase 1 remains `IN_PROGRESS`; authenticated external bodies remain `0/4`; Vishnu remains `REJECTED`; Mahesh remains `DIGITAL_ONLY`; authority and promotions remain zero. No merge, deployment or physical execution occurred.

## Evidence

- Implementer: `research/operations/cycles/20260917T000034Z-cycle155-artifacts/brahma_contract_v18/result.md` at `4aa48bfadc68e39f406220188849c1f7c01878c4`
- Safety: `research/operations/cycles/20260917T000034Z-cycle155-artifacts/brahma_contract_v18_safety/result.md` at `2ec604bbb5ab8b6af489d40887cd0d11ccdb5f57`
- Metrology: `research/operations/cycles/20260917T000034Z-cycle155-artifacts/brahma_contract_v18_metrology/result.md` at `c18ebc09a4dcffd47e09357d48e61bbfae4528c6`
