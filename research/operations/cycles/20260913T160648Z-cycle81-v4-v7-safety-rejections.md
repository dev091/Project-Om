# Project Om Cycle 81 — source-body v4 and RPV-009 v7 Safety rejections

## Bounded outcome

Three actual task-scoped specialists executed; the lead assistant performed preflight, exclusive-ownership checks, exact artifact publication/readback, lifecycle transitions, and gate preservation.

1. `safety_ethics_governance::skeptic_red_team` independently reviewed exact source-body v4.
2. `scientific_computing::computational_scientist` built separately versioned RPV-009 v7 synthetic evidence validation.
3. `safety_ethics_governance::skeptic_red_team` independently reviewed exact published v7.

No paid API, production authority, external source acquisition, deployment, provisioning, permission/credential/billing change, external message, merge, or physical action occurred.

## Preflight and ownership

- Main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`.
- Source operations head: `f1dca0b5d20f879259dbe8db6355785089d452ae`; current-state blob `5c1c19e1392d24e27b2f24633764b9b460f197b7`; revision 156.
- Exclusive ownership: 0 running records before this cycle.
- PR branch heads: PR #1 `934fc0194b014b65588191f61ec698ffe1d864d0`; PR #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`; PR #3 `d2800e79b6cea92058e587e860553d44f3442fcf`; PR #29 `ad4f55ca571ffc5f08d68ed647dc33a57a35d058`.
- Recorded GitHub review submissions for PR #1/#2/#3/#29: 0 each.
- Mandatory main and actual feature/integration branch instructions were read at their current blobs. No source or PR branch was changed.

## Source-body v4 Safety — REJECT

Exact target:
- commit `4ab53efeaea3e5885a67bebf891bcf8cc2d93db0`
- tree `879370d82338aa4721031e073ea7aa8934bc1fc5`
- state blob `22ed0d7add0558e4396252d8b714bda34ab4dbab`

Evidence:
- target identities 3/3; artifact paths 9/9; payload SHA-256/Git blobs 8/8.
- declared replay 84/84 twice byte-identically; retained attacks 48/48, Cycle79 regressions 24/24, controls 12/12 and unique packet identities 12/12.
- independent fresh set: 35 cases; controls 4/4 accepted; attacks 0/31 rejected, therefore **31 unsafe accepts**; false rejects 0.
- bounded I/O probes 6/6 PASS.
- eight blockers cover raw request/DNS joins, response status, controller/lifecycle identity, TLS/rights relations, path/size enforcement and locators.
- bodies authenticated 0/4; all remain `UNAVAILABLE_UNVERIFIED`.

Review artifacts: `research/operations/cycles/20260913T160648Z-cycle81-artifacts/source_body_v4_safety/`; manifest Git blob `68dff750fc8e1b0ffb31f7e08f7029a8dbfa097a`.

## RPV-009 v7 candidate — bounded implementation result, not accepted

Published exact candidate commit: `89a08b3080effce22d529c44d7cb5d240890637a`; candidate state blob: `7d2f300ed30251dd7d8851ec4cd9341c558c8802`.

Evidence:
- exact artifact blobs 9/9; manifest blob `a01062c97979bd923bc75b409b67f823f5cc9701`.
- final replay 84/84 PASS twice byte-identically.
- attacks 59/59 rejected: retained 40/40 plus Cycle80 regressions 19/19.
- controls 12/12 accepted; parser negatives 8/8; I/O negatives 5/5; unsafe accepts 0; false rejects 0.
- first run 82/84 due two expected-code mismatches was preserved; one expectation correction was made.
- operational/external/deployment/provisioning counts all zero.

## Exact-head v7 Safety — REJECT

- exact commit and state authenticated; candidate path blobs 9/9; manifest payloads 8/8.
- retained 84/84 replay twice byte-identically; candidate 82/84 failure preserved and not relabeled.
- fresh: 44 attacks, 35 rejected, **9 unsafe accepts**; controls 4/4, false rejects 0; fresh I/O 6/6 fail-closed.
- five blockers: Python/JSON boolean/integer/float type confusion across runtime, output, request-variant and revocation fields, plus escaped lone-surrogate parser acceptance.
- reviewer-side initial Python compile failure was preserved; corrected validator compiled and completed once.
- review artifacts 8/8 read back at `research/operations/cycles/20260913T160648Z-cycle81-artifacts/rpv009_v7_safety/`; manifest blob `89f8e4257e9f19d7eb8d3a9aa7b98cf78f175f30`.

## Gate and queue state

Phase 1 remains `IN_PROGRESS`. `RPV-009` remains `OPEN_BLOCKING_OPERATIONAL`. System Safety, Vishnu and freeze remain `REJECTED`; Mahesh remains `DIGITAL_ONLY`. External authority is `NOT_DEPLOYED_NOT_VERIFIED`; positive path is `TEST_DOUBLE_ONLY`. Metrology remains blocked. No scientific, institutional, physical or capability certification is made.

Next ready tasks:
1. RPV-009 v8 remediation for the five v7 blockers and nine unsafe accepts.
2. Source-body v5 remediation for the eight v4 blockers and 31 unsafe accepts.
Both require a new exact-head independent Safety review before Metrology.
