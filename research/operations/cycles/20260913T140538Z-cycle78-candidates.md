# Cycle 78 candidate publication: RPV-009 v5 and source-body v3

- Source lifecycle commit: `04656b65203a2fc64770671cafa8856134bb224a`; state blob `35c11a4f311df894a3e0731e89466a70e814c205`.
- Actual specialists: `scientific_computing::computational_scientist` and `epistemology_frontier::literature_reviewer`. (Canonical agent id remains `epistemology_frontier::literature_reviewer`.)
- RPV-009 v5 bounded candidate: exact inputs 12/12; blockers 8/8 and paths 23/23 mapped; final 44/44 PASS = 12 distinct controls, 23 attacks/safe checks, 8 parser negatives and 1 input-symlink negative. Empty matrix, input/output symlink, existing-output and oversized-input probes failed closed; two receipts byte-identical. Operational executions 0; external calls 0.
- RPV v5 retained negative development evidence: initial NameError exit 1; second candidate 38/44 with 2 unsafe accepts. These are preserved in the execution log and are not relabelled.
- Source-body v3 bounded candidate: exact inputs 10/10; blockers 15/15 and paths 48/48 mapped; 60/60 PASS = 48 attacks rejected and 12 controls retained-unverified; parser negatives 8/8; two receipts byte-identical. Bodies acquired/authenticated 0/4; all remain `UNAVAILABLE_UNVERIFIED`.
- Lead replay: both published-candidate bundles compiled, strict JSON parsed, emitted matrices matched, two executions each were byte-identical to retained receipts, and empty matrices failed nonzero. SHA-256 and Git identities for 17 payloads matched. Source-body specialist's wildcard hash wrapper failure on generated `__pycache__` is retained; corrected file-only verification passed and cache is not published.
- Both are synthetic candidates pending exact-head Safety. Metrology remains blocked.
- Gates unchanged: `RPV-009=OPEN_BLOCKING_OPERATIONAL`; external authority `NOT_DEPLOYED_NOT_VERIFIED`; positive path `TEST_DOUBLE_ONLY`; Phase 1 `IN_PROGRESS`; Safety/Vishnu/freeze `REJECTED`; Mahesh `DIGITAL_ONLY`.
