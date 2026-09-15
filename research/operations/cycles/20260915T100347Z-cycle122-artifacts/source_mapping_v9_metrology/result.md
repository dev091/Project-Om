# Cycle 122 — PR #51 source-mapping v9 independent Metrology review

- Task: `P1-M01 / phase1-source-body-shared-key-mapping-v9-metrology-1`
- Team / role: `metrology_verification::reproducibility_reviewer`
- Runtime ID: `/root/cycle122_pr51_metrology`
- Frozen target: PR #51 head `847662b2566b86ebc450f1748d8f63a6ce75743c`, tree `00d67c431d41a8c8245d92be4725fe38127459f5`
- Execution commit / tree: `816c02c82d2455ff0825c34930f11cff883a948e` / `5c4d0b644b21da14a83e3dcccb5228e450a65223`
- Payload commit / tree: `cb79c407a5345c1de2d6dc4af3d7cd47f3850430` / `1cd4a6e18598e13bb1daea7c07aa3878335c0d09`
- Target manifest blob: `8cf68e1670d075932f5020412425730366df1059`

## Verdict

`PASS_BOUNDED_CANONICAL_REPRODUCIBILITY`

The frozen target and all 76 manifest identities authenticated exactly. Independent byte-length, SHA-256 and Git-blob-SHA-1 checks found zero mismatches. Two path-sorted canonical recomputations produced the declared 19,940-byte preimage and root `71faf2c26a06e58e9b29b064e0299bfe1cacd154f28f7617d939e2554f8269f6`.

The corrected component arithmetic independently reproduces exactly: `2714 + 19*2 + 260*2 + (65-63)*2 = 3276`. Candidate evidence records 3,958 observed assertions after separately adding the 16-case accounting controls twice and 325-case Safety control twice. Every one of the eleven candidate receipt pairs is byte-identical.

Independent replay in two clean roots and environment combinations passed accounting `16/16 x2`, the focused mapping suite `24/24 x2`, and repository gate `65/65 x2`. A fresh probe performed 2,001 accepted checks and 77 typed mismatch rejections per environment, including every named component ±1, wrong declared totals, huge integers, exact-type attacks, missing/extra components and reversed insertion order. Both canonical receipts had SHA-256 `9a62d901174d0bc0159eabd15bc30db05d201c0cbe62556c2d2fcd64a7de0965`. Untyped errors, FD delta, outcome/classification drift and host-path leakage were zero.

An initial variant command used a nonexistent `/usr/local/bin/python3.12` and failed before tests. The failure is preserved. One diagnosed retry used the supported `python3` alias and passed unchanged tests; no candidate behavior changed.

## Boundary

This is a bounded reproducibility pass for mapping-only software. It does not authenticate or publish source bodies and cannot promote Safety, Vishnu, Mahesh, freeze or Phase 1 gates. First acquisitions, independent second acquisitions and authenticated bodies remain `0/4`; raw publication and promotions remain `0`; Phase 1 remains `IN_PROGRESS`.
