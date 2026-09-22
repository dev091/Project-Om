# Cycle 297 checkpoint — P1-M01 exact-head metrology rejected

Status: **REJECTED / FAIL-CLOSED / NOT ACCEPTED**.

- Frozen candidate: [draft PR #243](https://github.com/dev091/Project-Om/pull/243), head `188c7e3a836a2afb0d98a15adbc06b3090fba28d`, tree `1f5097356916e37d380e90327dad0c598c2ca991`, base/parent `9a6265a503dcaf2e56298927355859e9e8aa6b9c`.
- Actual specialist: `metrology_verification::reproducibility_reviewer`, runtime `/root/cycle297_p1m01_review`.
- Repository identities: 10/10 path/blob/SHA-256/byte matches.
- Dependency evidence: 22/22 wheel identities; offline hash-enforced install PASS; wrong-hash control rejected.
- Runner identity controls: 13/13 missing/blank/mismatch cases rejected.
- Exact local replays: focused 19/19 twice; executable matrix 80/80 twice with false accepts/rejects/unexecuted all 0; full suite 60/60; eight semantic cross-bind regressions rejected; source closure unchanged.
- Generic CI [35768384741](https://github.com/dev091/Project-Om/actions/runs/35768384741): SUCCESS on synthetic merge `8f3961c2...`, not exact head; artifacts 0.
- Blocking gate: exact-head operational run/artifact remains absent, so end-to-end evidence finalization is unverified.

Evidence paths:

- `research/operations/logs/20260922T184501Z-cycle297-p1m01-metrology.log.md`
- `research/operations/results/20260922T184501Z-cycle297-p1m01-metrology-result.json`
- `research/operations/reviews/20260922T184501Z-cycle297-p1m01-metrology/review.md`

Next ready task: after independent Safety verdict is complete, remediate any source finding first. If source remains frozen and reviewed, obtain exactly one authorized exact-head operational artifact, then independently download and verify it before any acceptance claim.

No dispatch/retry/merge/PR mutation/authority publication occurred. Phase 1 remains `IN_PROGRESS`; source bodies `UNVERIFIED_0_OF_4`; Vishnu `NOT_GRANTED`; Mahesh `DIGITAL_ONLY`.
