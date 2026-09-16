# Cycle133 integration source-map verifier v2 candidate

Verdict: **PASS_BOUNDED_CANDIDATE_REQUIRES_INDEPENDENT_SAFETY_AND_METROLOGY_REVIEW**.

This candidate preserves PR #61 and its Cycle132 Safety rejection. The unchanged attack harness reproduced five findings twice: four unsafe accepts and one untyped exception per run.

The v2 verifier is additive and does not alter the reviewed 233-file integration payload. It binds the exact 122,716-byte PR61 source map (`334e3938...`), authenticates a fixed authority blob, enforces exact built-in types and closed schemas, rejects unsafe repository paths before any entry path operation, derives unique complete sorted paths and counts, binds each selected source to an exact commit/tree, and reads every entry from its declared Git commit before comparing source and checked-out bytes. It accepts no caller-supplied authentication flag, source-map override or authority override.

Two isolated environments each passed 16 verifier regressions, 88 focused integration/workbench tests, 26 root-contract tests, 3 startup tests, and 358 full repository tests: **982 successful test executions** total. Compileall exited zero twice. No reviewed test was weakened.

The direct CLI failed closed twice in the local content-only Git test checkout because it lacked the exact PR3/PR48/PR60 commit objects. This is preserved, not relabelled as success. The 233-entry repository-positive path is covered deterministically in the v2 suite; independent reviewers must replay the real Git path against the frozen published head with all exact source objects present.

Boundaries remain unchanged: Phase 1 `IN_PROGRESS`; authenticated external bodies `0/4`; promotions `0`; no merge; no scientific, institutional, or physical certification.

