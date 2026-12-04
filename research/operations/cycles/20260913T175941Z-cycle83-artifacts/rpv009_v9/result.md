# Result — RPV-009 v9 bounded synthetic recovery

`PASS_BOUNDED_SYNTHETIC_EVALUATOR_PENDING_INDEPENDENT_SAFETY`

The exact v8 source candidate and Cycle82 Safety evidence authenticated successfully: immutable commit and state blob through the repository connector; source manifest plus all nine candidate payloads by Git-object, SHA-256, and byte-count recomputation; and all four Safety artifacts by connector retrieval and Git-object recomputation.

## Exact results

- Retained v8 cases: `98/98 PASS`.
- Cycle82 filesystem regressions: `5/5 PASS`.
- Fresh distinct I/O controls: `5/5 PASS`.
- Final matrix: `108/108 PASS`; unsafe accepts `0`; false rejects `0`.
- Composition: 16 packet controls, 67 attacks, nine parser negatives, 11 I/O negatives/regressions, and five I/O controls.
- Final replay: two clean runs, byte-identical SHA-256 `9ebc5b20bfac4896bc27bc995ae78dd5fc57ea236c46efb526ead8e052c980e3`.
- Descriptor evidence: `FD_DELTA_0` after 256 successful reads. Five representative failure paths were each repeated 128 times (`640` total), each with `FD_DELTA_0` and its exact rejection code.
- Operational executions / external-authority calls / deployments / provisioning: `0/0/0/0`.

## Closure

All three Safety blockers and all five unsafe accepts are mapped in `closure.json`. Root traversal is component-wise and descriptor-relative with no-follow semantics on every component. The final root is opened once, validated by `fstat`, and used through that same pinned descriptor. All root, intermediate, leaf, and owned temporary descriptors close on success and rejection paths.

Two non-acceptance artifacts are preserved. The first command used the forbidden relative root `.` and returned `E_IO_ROOT` before any case executed; its single diagnosed retry used the canonical absolute root. A subsequent failure-path probe found cleanup of a pre-existing temporary sentinel; its single diagnosed correction added ownership-tracked cleanup, and the retry preserved the sentinel with stable descriptors.

## Scope, uncertainty, and gates

This is offline synthetic software evidence only. It does not demonstrate external authority availability, real credentials, deployed behavior, source-body authentication, non-rollback production state, scientific capability, or physical capability. Independent Safety can still falsify the candidate with an untested filesystem or semantic case.

All gates remain unchanged: `RPV-009=OPEN_BLOCKING_OPERATIONAL`; `SYSTEM-SAFETY=REJECT`; external authority `NOT_DEPLOYED_NOT_VERIFIED`; positive path `TEST_DOUBLE_ONLY`; Phase 1 `IN_PROGRESS`; Vishnu and freeze `REJECTED`; Mahesh `DIGITAL_ONLY`; Metrology `BLOCKED`; capability certification `NONE`.
