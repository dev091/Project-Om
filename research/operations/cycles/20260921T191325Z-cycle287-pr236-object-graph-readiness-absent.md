# Cycle 287 — PR #236 authenticated readiness absence

- **Cycle ID:** `20260921T191325Z-cycle287-pr236-object-graph-readiness-absent`
- **Runtime:** `/root/cycle287_pr236_object_graph_gates`
- **Actual specialist:** `software_engineering::reliability_engineer`
- **Task:** P1-I01 checkout provenance recovery and exact local-gate prerequisite
- **Frozen candidate:** PR #236 `346f8bd2fb695fadb92238e35886552c52e5f22e`
- **Tree:** `ef37e0d8a352268a8b6552d2bee0d245c522ed9d`
- **Base PR #3:** `27249bfe69c0f2e876c04b75625c238ac8ae678e`
- **Verdict:** `FAILED_CLOSED / AUTHORITY_READINESS_ABSENT / NOT_ACCEPTED / NOT_REVIEW_READY`

## Bounded outcome

Cycle 286's local-object ambiguity was resolved. Connector-authenticated metadata established the exact 15-commit operations lineage from `73cfd53b95f830f21ccfde23da201aaf5746f63e` through preflight head `759a2c72ac3b734d7d69d940344c63598c89c54e`. Fourteen missing commit objects and eight exact root/path tree objects were reconstructed; every generated object hash matched its connector identity. The local operations ref advanced non-forced, the target was a verified ancestor, and exact current readiness-directory traversal exposed 37 records.

The required record does not exist:

`research/operations/readiness/by-revision/346f8bd2fb695fadb92238e35886552c52e5f22e.json`

Exact `git show` on the authenticated current ref returned path-not-found (128). Connector reads returned 404 at target revision `73cfd53...`, preflight head `759a2c72...`, and the Cycle 287 start head. This is not a transient local-object failure.

A full `git fsck --connectivity-only` remained non-green (exit 2; 172 missing/broken-link lines), so full object closure was not claimed. Because the mandatory authenticated-readiness prerequisite failed, no test command was started and Cycle 286's unchanged failed gate was not rerun.

## New actionable blocker

Diagnostic-only transcript indexing currently calls `_load_operations_source_authority` before it can return explicitly non-authenticating evidence. PR #236 has no published readiness, while the lifecycle forbids publishing new authority/index/readiness until local gates pass. That creates a bootstrap-order contradiction.

The next remediation should be a separate versioned successor: diagnostic-only indexing must remain `NON_AUTHENTICATING` without requiring unpublished production authority, while candidate-authenticating evidence must retain repository-backed authority/readiness. Add a regression for this split, then run a fresh gate identity.

## Evidence and boundaries

- Raw log: `research/operations/logs/20260921T191325Z-cycle287-pr236-object-graph-readiness-absent.log`
  - 4,888 bytes
  - Git blob `d0344af6cc4fcc250753b963dd17dbaa5a483727`
  - SHA-256 `2b0c307ffdc9a0902bf56edde51c3fa204b364119f8bc7e4df1c9f4ed162c64b`
- Structured result: `research/operations/results/20260921T191325Z-cycle287-pr236-object-graph-readiness-absent.json`

PR #236, PR #3, main, accepted PRs #229/#235, source, tests, and workflows were unchanged. No authority/index/readiness was minted; no workflow or independent review started; no merge or force push occurred.

Phase 1 remains **IN_PROGRESS**; source bodies **0/4** remain unverified; Vishnu **NOT_GRANTED**; Mahesh **DIGITAL_ONLY**.
