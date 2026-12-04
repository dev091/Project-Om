# Result — RPV-009 v5 Safety recovery

- Runtime: `20260913T150548Z-rpv009-v5-safety-recovery`
- Exact target: `587cf1793d81df07116f1236b08b557d9ecb15b1` / tree `78d10ec97c6855d4032996c13391decd1c2deedc` / state blob `6a69622d0bce1d00da3be0324a75097e50761c96`
- Artifact authentication: repository blobs `9/9`; local Git blobs `9/9`; manifest payload identities `8/8`; closed target file universe `PASS`.
- Retained replay: two runs, each `44/44 PASS`; receipts byte-identical to each other and published receipt.
- Fresh checks: `26`; matrix mutations rejected `6/6`; explicit packet negatives rejected `2/2`; valid control accepted `1/1`; relational/canonical attacks unsafe accepted `17/17`.
- Safe I/O: existing output, input/output symlinks, traversal, oversized input, and wrong-mode root all failed closed; symlink target unchanged.
- Operational executions: `0`; external-authority calls: `0`.
- Decision: **REJECT**.

Eight blockers remain: unbound request digest; self-asserted runtime/result claims; unconstrained review semantics; unrecomputed proof semantics; unanchored clock/revocation/policy evidence; absent global counter ordering; unanchored first replay root; and missing top-level canonical-byte equality.

The synthetic matrix's reproducibility does not override these findings and is not operational authority evidence. `RPV-009` remains `OPEN_BLOCKING_OPERATIONAL`; Safety/Vishnu/freeze remain `REJECTED`; Phase 1 remains `IN_PROGRESS`; Mahesh remains `DIGITAL_ONLY`; Metrology remains blocked.
