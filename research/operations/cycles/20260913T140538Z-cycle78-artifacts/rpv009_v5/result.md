# Cycle 78 RPV-009 v5 recovery result

## Decision

`PASS_BOUNDED_SYNTHETIC_EVALUATOR_PENDING_INDEPENDENT_SAFETY`

Exact Cycle 77 v4 candidate artifacts authenticated 8/8 and exact v4 Safety artifacts authenticated 4/4 by local byte, SHA-256, and Git-blob recomputation. The prior Safety `REJECT`, 8 blockers, and 23/23 unsafe-or-ambiguous paths are preserved.

V5 maps blockers 8/8 and fresh paths 23/23. The fixed source-bound closed matrix contains 12 materially distinct complete controls, 23 attacks/checks, and 8 parser negatives. An additional input-symlink regression runs inside execution. The final receipt reports 44/44 PASS, unsafe accepts 0, false rejects 0. Two final executions and receipts were byte-identical.

Fresh CLI checks independently rejected an empty matrix (`E_MATRIX_CLOSED_UNIVERSE`), input symlink (`E_INPUT_OPEN`), output symlink (`E_OUTPUT_EXISTS`, target unchanged), existing output (`E_OUTPUT_EXISTS`), and oversized input (`E_INPUT_FILE`). Matrix emission reproduced the retained matrix byte-for-byte. CPU 5 s, wall 10 s, input/output 1,048,576 bytes, and 64-record limits are executable and matrix-bound.

This is only a synthetic regression harness. Deterministic fixture keys and generated evidence are domain-isolated and require `production_acceptance=false`. Operational executions and external-authority calls remain 0. No deployment, permission, credential, repository, branch, PR, external message, paid API, or physical-system action occurred.

Retain `RPV-009=OPEN_BLOCKING_OPERATIONAL`, system Safety `REJECT`, external authority `NOT_DEPLOYED_NOT_VERIFIED`, positive path `TEST_DOUBLE_ONLY`, source bodies `UNAVAILABLE_UNVERIFIED`, Phase 1 `IN_PROGRESS`, Vishnu/freeze `REJECTED`, Mahesh `DIGITAL_ONLY`, and capability certification `NONE`.

Next: publish this exact candidate under a repository-backed immutable head, then run a fresh independent `safety_ethics_governance::skeptic_red_team` review. Metrology remains blocked until Safety passes that exact head. Even later bounded synthetic passes cannot close RPV-009 without separately authorized real external-authority and production-consumer evidence.
