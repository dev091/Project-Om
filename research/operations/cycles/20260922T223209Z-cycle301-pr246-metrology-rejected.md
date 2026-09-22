# Cycle 301 checkpoint — PR #246 Metrology rejected

Status: **REJECTED / NOT_ACCEPTED / NOT_READY**.

- Actual specialist: `metrology_verification::reproducibility_reviewer`, runtime `/root/cycle301_p1m01_pr246_metrology`.
- Frozen draft PR #246: head `c147e4d7a25e071df5a730ed0c17350b9bdfd259`, tree `7ecb04a251bfc66f58d502869c698c803bf6b163`, parent `8fdb30415cbc162a3d6d68a5b4fc637f93c85f13`, base main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`.
- Exact source: 12/12 path/blob/SHA-256/byte identities matched; 185043 bytes; aggregate `039409744e54c18e4a1ec6e5bfe441a75ba152a4f8f430d8b1deb8efb67768d1`.
- Replays: hash-locked wheels 22/22 PASS; wrong hash exit 1; validator/compile PASS; focused 32/32 twice; executable matrix 83/83 twice with false accepts/rejects/unexecuted 0/0/0; full suite 73/73.
- Independent falsification: the isolated verifier accepted a five-file minimal artifact with no command logs/metadata, environment, authority proofs, authenticated tree or clean-state evidence. Result: `PASS_ISOLATED_RECEIPT`; false accepts 1.
- Generic CI run `35785261702` checked synthetic merge `d633cd1540e4c4de9cac6bef850c40fff129070c`, had one job and zero artifacts. Exact three-job operational runs/artifacts remain 0/0.
- [Independent review](../reviews/cycle301-p1m01-pr246/review.md), [execution log](../logs/20260922T223209Z-cycle301-p1m01-pr246.log.md), [machine result](../results/20260922T223209Z-cycle301-p1m01-pr246-result.json), [start](../starts/20260922T223209Z-cycle301-p1m01-pr246.md).

Next remediation: fresh verifier must authenticate the complete evidence/checksum graph and recompute repository/operations/readiness objects, command receipts, runner/interpreter, cwd/environment/executable identities and clean state; add the minimal-artifact regression; only then run and inspect one exact three-job artifact chain.

No Safety conclusion was read or used. No source/PR/workflow mutation, dispatch/retry, merge, authority/readiness publication, permission/credential change or deployment occurred. Phase 1 remains `IN_PROGRESS`; source bodies `UNVERIFIED_0_OF_4`; Vishnu `NOT_GRANTED`; Mahesh `DIGITAL_ONLY`.
