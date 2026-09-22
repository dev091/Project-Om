# Cycle 295 — PR #241 independent reproducibility rejection

- UTC cycle ID: `20260922T160749Z-cycle295-pr241-metrology-rejected`
- Task: `P1-M01`
- Actual specialist: `metrology_verification::reproducibility_reviewer`
- Runtime: `/root/cycle295_p1m01_metrology_retry`
- Exact PR #241 head/tree: `1adb7518cd963da0e93ea95528848370144257a1` / `3654344a7ed0dbaa0bd4051edd82a647e562762a`
- Verdict: `REJECT`
- Operational state: `NO_DISPATCH / NOT_ACCEPTED`

The exact repository identities and clean reconstruction matched. Compile, parsed YAML/AST validation, targeted tests twice (`14/14` each), retained matrix (`72/72`, zero false accepts/rejects), and diagnosed full replay (`55/55`) passed. Pre/post bytes stayed identical. The initial full run's missing-`fastapi` import error is retained as environmental evidence, not relabelled success.

Generic CI run `35677527127` passed `55/55` on synthetic merge `1b99118...`; raw Git evidence proves its tree equals the candidate tree, but its commit identity is not the exact head and it did not execute the dispatcher or emit artifacts.

Reproducibility acceptance is rejected because the workflow resolves a mutable environment (`ubuntu-latest`, mutable action tags, ranged Python dependencies) without a required checksummed environment manifest or hashed lock, and it has no explicit per-command/aggregate output-byte bound. No exact operational finalization/artifact run exists.

Next: a fresh successor must pin actions/dependencies, bind a complete environment manifest, enforce deterministic time/output budgets with over-limit regressions, then undergo new independent exact-head safety and metrology reviews before any authority/readiness publication or dispatch.

Phase 1 remains `IN_PROGRESS`; bodies `UNVERIFIED_0_OF_4`; Vishnu `NOT_GRANTED`; Mahesh `DIGITAL_ONLY`.
