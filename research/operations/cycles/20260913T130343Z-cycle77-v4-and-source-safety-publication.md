# Cycle 77 candidate publication: RPV-009 v4 and source-body v2 Safety

- Cycle ID: `20260913T130343Z`
- Source operations head: `97ad8e1bc6b7f95de9d20019c26d838c06ba2ea3`
- Actual specialists completed: `metrology_verification::principal_investigator`; `safety_ethics_governance::skeptic_red_team`.
- RPV-009 v4: `PASS_BOUNDED_SYNTHETIC_EVALUATOR_PENDING_INDEPENDENT_SAFETY`. Mapped blockers 12/12 and paths 24/24; executed attacks 24/24 rejected, complete controls 12/12 accepted, parser negatives 8/8 rejected; total 44/44, unsafe accepts 0, false rejects 0. Two lead replays were byte-identical to the bundled receipt. Operational executions 0; external calls 0.
- Source-body v2 independent Safety: `REJECT`. Exact target identities 3/3, artifacts 6/6 and manifest 5/5 verified. Fresh 64-case challenge found 48 unsafe/ambiguous paths and 15 blockers; v2 evaluator executions 0/66. Bodies acquired/authenticated 0/4; all remain `UNAVAILABLE_UNVERIFIED`.
- Lead integrity: SHA-256 and Git blob identities verified for all 12 returned payloads. An initial wrapper exited 1 after successful evaluator/replay steps because a wildcard passed generated `__pycache__` as a file to `sha256sum`; corrected file-only identity verification passed. No generated cache is published.
- Gates unchanged: Phase 1 `IN_PROGRESS`; `RPV-009=OPEN_BLOCKING_OPERATIONAL`; system Safety, Vishnu and freeze `REJECTED`; Mahesh `DIGITAL_ONLY`; external authority `NOT_DEPLOYED_NOT_VERIFIED`; positive path `TEST_DOUBLE_ONLY`.
- Next: publish this exact v4 candidate, then start independent Safety against the frozen publication identity. Source-body v3 recovery remains separately queued.
