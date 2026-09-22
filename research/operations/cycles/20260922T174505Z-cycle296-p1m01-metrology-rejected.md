# Cycle 296 P1-M01 checkpoint — exact-head metrology rejected

Independent `metrology_verification::reproducibility_reviewer` replayed frozen PR #242 head `5afd1e7bd3b01603bbc99ccefaa6f2fd617e4cea` and returned **REJECT**.

Evidence reproduced: exact tree and 9/9 changed-file identities; compile/validator PASS; targeted 17/17 after one diagnosed dependency-materialization retry and 17/17 in a second non-overlay directory; full 58/58; 80/80 internally consistent published matrix ledger; output/timeout/aggregate/missing-artifact controls 4/4 fail closed; source tree clean pre/post.

Acceptance blockers: 22 exact dependency versions but zero artifact hashes; missing runner image variables still produce environment PASS; matrix results are not an executable one-to-one 80-case artifact; generic CI is tree-equivalent synthetic merge `82356663...` with 58/58 but zero artifacts and no exact dispatcher execution.

No dispatch, merge, source/PR mutation or authority publication occurred. Phase 1 remains IN_PROGRESS; bodies 0/4; Vishnu NOT_GRANTED; Mahesh DIGITAL_ONLY.

See `research/operations/reviews/cycle296-p1m01-metrology-5afd1e7b/review.md` and `result.json`.
