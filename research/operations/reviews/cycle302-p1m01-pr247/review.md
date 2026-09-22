# Independent P1-M01 Metrology review — PR #247

## Verdict

**ACCEPT — SOURCE CANDIDATE ONLY. OPERATIONAL EVIDENCE UNVERIFIED.**

The exact frozen draft PR #247 source at `b5b85ba95ffb476b219d8333055d640e1a836070` closes the Cycle 301 reproducibility defect in source. The isolated verifier now requires an exact 33-member artifact, exact checksum-key closure, strict finalization schema and trusted semantic/repository reauthentication. The source review found zero false accepts, zero false rejects and zero unexecuted committed cases.

This is not operational acceptance. Exact-head three-job workflow runs/jobs/artifacts are `0/0/0`, so no remote artifact chain was available for download and replay. No authority/readiness record is published by this review.

## Frozen target and provenance

- PR: [#247](https://github.com/dev091/Project-Om/pull/247), open, draft, unmerged.
- Head: `b5b85ba95ffb476b219d8333055d640e1a836070`.
- Tree: `c3e3027bc1b2f3ba5897312c9fe67e183406e81c`.
- Exact antecedent/merge base: PR #246 head `c147e4d7a25e071df5a730ed0c17350b9bdfd259`.
- Four changed paths; 4/4 remote blobs, byte counts and executed local contents matched; 59,138 bytes total.
- Reconstructed index tree matched the frozen tree; tracked bytes remained unchanged after replay.
- Operations anchor before this review: `7c24dffd8313cec1cae64fc2d6eeab346c14b363`.
- No Safety conclusion was read or used.

## Reproducibility evidence

- Offline hash-locked dependency installation: 22/22 PASS.
- Corrupted first hash: pip exit 1.
- Runner/interpreter/actions/modules: fixed and behavior-checked; `ubuntu-24.04`, CPython `3.12.14`, all GitHub actions pinned to 40-character SHAs, and authority/finalizer/verifier/validator byte identities pinned.
- Structural validator and compile: PASS.
- Focused verifier/dispatcher replay: 37/37 PASS twice.
- Executable attack matrix: 83/83 rejected as expected twice; false accepts/rejects/unexecuted `0/0/0`.
- Full suite: 78/78 PASS.
- Exact-head runs/jobs/artifacts: `0/0/0`.

## Independent challenge

The reviewer independently built one positive control and six adversarial artifacts:

1. complete 33-member control with positive trusted semantic result — accepted;
2. Cycle 301 minimal five-file artifact — rejected;
3. one required log omitted — rejected;
4. extra artifact member — rejected;
5. stale/substituted operations receipt and operations head with recomputed checksums — rejected against isolated receipt;
6. substituted command log with recomputed checksum ledger — rejected when trusted semantic reauthentication failed;
7. wrong workflow identity — rejected.

Results: six attacks rejected; false accepts `0`; false rejects `0`; unexecuted `0`.

The trusted finalizer reauthenticates repository-backed dispatcher/candidate/operations/readiness objects and cross-binds exact command argv, log bytes/digests, order, time/output limits, cwd, full allowlisted child environment, executable identity, runner/environment lock, tree and clean state. Caller-supplied finalization/checksum claims alone cannot satisfy the verifier.

## Remaining gate

One authorized exact three-job run must execute after the reviewed workflow is available. The resulting snapshot, candidate evidence and isolated verdict artifacts must be downloaded by artifact ID and independently checked against this exact source and repository records. Until then the operational gate is unverified and PR #247 must remain draft/unmerged.

No dispatch/retry, source/PR mutation, merge, authority/readiness publication, permission/credential change, deployment or external message occurred. Phase 1 remains `IN_PROGRESS`; source bodies `UNVERIFIED_0_OF_4`; Vishnu `NOT_GRANTED`; Mahesh `DIGITAL_ONLY`.
