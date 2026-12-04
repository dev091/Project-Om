# Cycle 80 — v6 Safety rejection and source-body v4 candidate

## Actual specialist execution

Three task-scoped specialist runtimes executed:

1. `20260913T153837Z-rpv009-v6-safety` — `safety_ethics_governance::skeptic_red_team`; platform-filtered before execution, zero tests/findings/artifacts, no disposition.
2. `20260913T153837Z-source-body-v4` — `epistemology_frontier::literature_reviewer`; bounded recovery candidate completed.
3. `20260913T154659Z-rpv009-v6-safety-recovery` — `safety_ethics_governance::skeptic_red_team`; single permitted rephrased data-integrity retry completed with `REJECT`.

Lead assistant performed preflight, ownership/lifecycle management, artifact identity verification, one corrected bounded source-body replay, publication, and gate preservation. No further specialist retry or Metrology run was started.

## Preflight

- Main plan/status/council/research-council skill/operations README were read at blobs `7e167ace...`, `fbfc86a...`, `d3876af...`, `a21d362...`, `f8ba299...`.
- Actual-branch instructions were read: AGENTS `e58f667...`, workbench skill `793dd280...`, integration plan `d9ccb6b...`.
- PR heads: #1 `934fc0194b014b65588191f61ec698ffe1d864d0`; #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`; #3 `d2800e79b6cea92058e587e860553d44f3442fcf`; #29 `ad4f55ca571ffc5f08d68ed647dc33a57a35d058`. GitHub returned zero submitted reviews for each. Main remained `9a6265a503dcaf2e56298927355859e9e8aa6b9c`.

## RPV-009 v6 exact-head Safety

Frozen target: commit `f5ae765a5edaeeaec10c274b38750e58f86e2453`, tree `749fb3d109fce464885666d9192377e43799a528`, state blob `ba6928977becd5f1b0679e3d875200a27324ed8b`.

The first runtime failed at the platform filter with zero evidence; that failure remains preserved. The single recovery authenticated target files `9/9` and manifest payloads `8/8`.

- Declared replay: `61/61 PASS` twice, receipts byte-identical.
- Declared breakdown: controls `12/12`, attacks `40/40`, parser negatives `8/8`, I/O `1/1`.
- Fresh independent checks: controls `12/12`; contradictory cases `24`; rejected `5`; unsafe accepted `19`; false rejects `0`.
- Decision: `REJECT`.
- Eight blockers: open runtime/output schemas; review count/time/dependency gaps; unanchored global counter base; caller-chosen replay epoch/roots; incomplete revocation semantics; unbounded policy/clock/credential window; caller-chosen nonce.
- External calls, operational executions, deployments and provisioning: `0`.

Retained regression success does not override the fresh unsafe accepts. Metrology remains blocked.

## Source-body v4 recovery candidate

Published candidate: commit `4ab53efeaea3e5885a67bebf891bcf8cc2d93db0`, reconstructed tree `879370d82338aa4721031e073ea7aa8934bc1fc5`, state blob `22ed0d7add0558e4396252d8b714bda34ab4dbab`.

- Manifest payloads `8/8`; blockers `10/10`.
- Matrix `84/84 PASS`: retained attacks `48/48` rejected, Cycle79 regressions `24/24` rejected, controls `12/12` accepted-retain-unverified.
- Controls `12/12` and all cases `84/84` had unique packet hashes.
- Double replay was byte-identical.
- Filesystem negatives `5/5` failed closed with sentinels unchanged.
- Lead's first replay command used an unsupported flag and exited `1`; after reading subcommand help, the single corrected replay matched published receipt SHA-256 `f56d640b75da983ed513f8c91e19246f161e53731968f81d79117f4b1a763745`.
- Bodies acquired/authenticated `0/4`; all remain `UNAVAILABLE_UNVERIFIED`.
- Candidate status: `READY_FOR_INDEPENDENT_EXACT_HEAD_SAFETY_NOT_ACCEPTED`.

## Gates and next tasks

Phase 1 remains `IN_PROGRESS`. `RPV-009=OPEN_BLOCKING_OPERATIONAL`; system Safety, Vishnu and freeze remain `REJECTED`; Mahesh remains `DIGITAL_ONLY`; external authority remains `NOT_DEPLOYED_NOT_VERIFIED`; positive path remains `TEST_DOUBLE_ONLY`. No operational, scientific, institutional or physical capability is certified.

Next queued tasks:

1. RPV-009 v7 recovery against all eight Cycle80 blockers and 19 unsafe accepts.
2. Exact-head source-body v4 Safety review against commit `4ab53efe...`, tree `879370d...`, state `22ed0d7...`.

Metrology cannot start until the corresponding exact-head Safety review passes.
