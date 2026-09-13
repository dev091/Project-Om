# RPV-009 v10 candidate result

**Decision: PASS_BOUNDED_SYNTHETIC_CANDIDATE_PENDING_INDEPENDENT_EXACT_HEAD_SAFETY**

This is not independent acceptance, operational evidence, external-authority verification, or gate closure.

- Exact input identities: **19/19 PASS** (state + v9 artifact prefix + Cycle84 Safety artifact prefix).
- v9 retained case IDs: **108/108**; missing **0**.
- v10 matrix: **120/120 PASS** on each of two executions; unsafe accepts **0**, false rejects **0**.
- Cycle84 blockers/failures mapped: **6/6** and **6/6**.
- Fresh distinct controls: **6/6**.
- Filesystem stress: hardlink rejection **128/128**, FIFO prompt rejection **128/128**, descriptor-bound publication **128/128**, foreign cleanup preservation **128/128**, valid descriptor writes **256/256**; total **768**, FD delta **0**.
- Replay receipts: **22,584 bytes each**, byte-identical, SHA-256 `3bd8b55fcdb5d31b24e65553b93c93f8f1cdc6baa2a5dc149416f6a41895fcb8`.
- Operational executions **0**; external-authority calls **0**; deployment actions **0**; provisioning actions **0**; gate promotions **0**.

Retained states: `RPV-009 OPEN_BLOCKING_OPERATIONAL`; System Safety/Vishnu/freeze `REJECTED`; external authority `NOT_DEPLOYED_NOT_VERIFIED`; positive path `TEST_DOUBLE_ONLY`; Phase 1 `IN_PROGRESS`; Mahesh `DIGITAL_ONLY`; Metrology `BLOCKED`; capability certification `NONE`.

One supervisor-rejected shell command is preserved in `failed-command-receipt.json`; it produced no candidate output and is not acceptance evidence. Next required task is independent Safety review of the exact published v10 head.
