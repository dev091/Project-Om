# Cycle 79 — exact-head Safety rejections and RPV-009 v6 remediation

## Scope and actual specialist executions

Three task-scoped ChatGPT specialists executed:

1. `20260913T150548Z-rpv009-v5-safety-recovery` — `safety_ethics_governance::skeptic_red_team Blackjack.`
2. `20260913T150548Z-source-body-v3-safety` — `safety_ethics_governance::skeptic_red_team`.
3. `20260913T151753Z-rpv009-v6` — `scientific_computing::computational_scientist`.

Lead assistant performed preflight, ownership checks, lifecycle publication, artifact identity verification, one bounded replay, and gate/ledger preservation. No specialist conclusions were shared before the two independent Safety reviews completed.

## Frozen inputs and repository state

- Repository: `dev091/Project-Om`
- RPV-009 v5/source-body v3 candidate commit: `587cf1793d81df07116f1236b08b557d9ecb15b1`
- Candidate tree: `78d10ec97c6855d4032996c13391decd1c2deedc`
- Candidate state blob: `6a69622d0bce1d00da3be0324a75097e50761c96`
- PR heads rechecked: PR #1 `934fc0194b014b65588191f61ec698ffe1d864d0`; PR #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`; PR #3 `d2800e79b6cea92058e587e860553d44f3442fcf`; PR #29 `ad4f55ca571ffc5f08d68ed647dc33a57a35d058`. All remain open/draft/unmerged; main remains `9a6265a503dcaf2e56298927355859e9e8aa6b9c`.

## Independent Safety results

### RPV-009 v5 recovery — REJECT

- Target commit/tree/state `3/3`, artifacts `9/9`, manifest payloads `8/8`.
- Published `44/44` replay reproduced twice byte-identically.
- Fresh checks `26`: matrix mutations `6/6` rejected, packet negatives `2/2` rejected, control `1/1` accepted, but relational/canonical attacks `17/17` unsafe accepted.
- Eight blockers: request digest; runtime/result assertions; review semantics; proof semantics; clock/revocation/policy evidence; global counters; first replay root; top-level canonical bytes.
- I/O negatives failed closed. Operational executions and external calls: `0`.

### Source-body v3 — REJECT

- Target identities `3/3`, artifacts `8/8`, manifest payloads `7/7`.
- Published `60/60` replay reproduced twice byte-identically.
- Fresh `32`: controls `4/4`, direct promotions `4/4` rejected, but contradictory/incomplete packets `24/24` accepted as retain-unverified.
- Declared controls were only `4/12` unique packets.
- Input symlink, existing-output clobber, and output-symlink clobber returned exit `0`.
- Ten blockers. Bodies acquired/authenticated remain `0/4`; all four remain `UNAVAILABLE_UNVERIFIED`.

## RPV-009 v6 bounded remediation candidate

Published candidate commit: `f5ae765a5edaeeaec10c274b38750e58f86e2453`.
Reconstructed exact tree from base tree plus all changed path/blob identities: `749fb3d109fce464885666d9192377e43799a528`.
State blob present at the candidate commit: `ba6928977becd5f1b0679e3d875200a27324ed8b`.

- Source identities: v5 artifacts `9/9`; Cycle79 Safety artifacts `4/4`; prior rejection retained.
- Closure: blockers `8/8`; fresh attacks `17/17` mapped executable.
- Two final replays: `61/61 PASS` each and byte-identical receipts.
- Breakdown: controls `12/12`; attacks `40/40` expected outcomes (retained `23/23`, fresh `17/17`); parser negatives `8/8`; I/O negative `1/1`; unsafe accepts `0`; false rejects `0`.
- Empty matrix, existing output, input/output symlink, and oversize input failed closed; symlink target unchanged.
- Lead inspected imports, compiled the exact evaluator, and independently reproduced a `61/61` receipt with SHA-256 `b9d0c9821e449b8c79b8b679f53d2e42742c8c71c94aad361f3201e6cd7e644b`, byte-identical to the published receipt.
- Two development failures were retained: missing review-result counter; then `59/61` with two expected-code mismatches.
- Decision: `PASS_BOUNDED_SYNTHETIC_EVALUATOR_PENDING_INDEPENDENT_SAFETY`.
- Operational executions, external calls, deployments, capability promotions: `0`.

## Gates and next dependency

Phase 1 remains `IN_PROGRESS`. `RPV-009=OPEN_BLOCKING_OPERATIONAL`; system Safety, Vishnu, and freeze remain `REJECTED`; Mahesh remains `DIGITAL_ONLY`; external authority remains `NOT_DEPLOYED_NOT_VERIFIED`; positive path remains `TEST_DOUBLE_ONLY`. PR #29 remains draft/unmerged. Green synthetic execution does not certify scientific, institutional, operational, or physical capability.

Next ready task: exact-head v6 independent Safety review against commit `f5ae765a5edaeeaec10c274b38750e58f86e2453`, tree `749fb3d109fce464885666d9192377e43799a528`, state blob `ba6928977becd5f1b0679e3d875200a27324ed8b`. Metrology remains blocked until that review passes. Source-body v4 recovery remains queued separately.
