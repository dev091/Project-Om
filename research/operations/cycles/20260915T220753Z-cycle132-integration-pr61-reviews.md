# Cycle 132 — isolated integration candidate and independent reviews

- Cycle: `20260915T220753Z`
- Scope: bounded software integration and exact-head independent review
- Final phase: `IN_PROGRESS`
- External source bodies authenticated: `0/4`
- Promotions / deployments / physical actions / paid APIs: `0`

## Preflight and ownership

The lead assistant read current main plan/status/council/Research Council skill, operations contract/state, PR #1/#2/#3 live heads and reviews, PR #2 branch `AGENTS.md` and Workbench skill, and PR #3 branch integration plan. PR #1, #2 and #3 remained open drafts at `934fc019…`, `5bdfbc6…`, and `d2800e79…`; platform review lists were empty. Reviewed recovery inputs were PR #48 `60e92f7e…` and PR #60 `b633ec26…`. Cycle 42 and all later rejected artifacts remain rejected.

State revision 342 acquired exclusive integration-writer ownership from Cycle 131's zero-running checkpoint. No reviewer started until draft PR #61 had a published frozen head. Revision 343 closed the writer and started two independent read-only reviews with distinct paths and no shared conclusions.

## Actual task-scoped specialists

1. `scientific_computing::computational_scientist` — `/root/cycle132_integration_writer`
2. `safety_ethics_governance::skeptic_red_team` — `/root/cycle132_pr61_safety`
3. `metrology_verification::reproducibility_reviewer` — `/root/cycle132_pr61_metrology`

The lead assistant handled lifecycle, exact Git readback and one two-parent union commit to retain concurrent review evidence; that work is not counted as an independent specialist.

## Frozen integration candidate

- Draft PR: #61
- Branch: `integration/phase1-pr60-pr48-pr2-cycle132`
- Frozen head/tree: `1afbbb64b13bfd4c1859b31a9cb4c07478b2029b` / `2f94fe8b4108f5e7dcdf127402482eee818f886b`
- Payload merge commit/tree: `4712336913206e2b5a483ac6780033cecbf2990e` / `47f9fdff976f6f660e7e579a10964a4dba4fdd68`
- Ordered payload parents: PR #3 `d2800e79…`, PR #60 `b633ec26…`, PR #48 `60e92f7e…`
- Source map blob: `334e3938fa06e14fd075891c05dd83e383464b45`
- Selection: 233 files — PR #3 101, PR #60 108, PR #48 24
- Candidate manifest: `e8d82b3dd15b8730f595067a422dd48a29f9fc19`
- Candidate root: 21 payloads, 5,564-byte preimage, `5cf9e7abafc4b66cdee6ec92b5149b3f32e1c95cd7e8e5dfa57cf483dbc93bff`

The writer's two-environment evidence passed focused trust/workbench/integration 88/88 ×2, root-contract 26/26 ×2, startup 3/3 ×2, full repository 358/358 ×2 and compile exit 0 ×2: 950 successful test executions. Initial missing-Git-context, missing-FastAPI and one offline-install failure were retained, each with at most one diagnosed recovery.

## Independent Safety — REJECT

Safety authenticated the frozen candidate, 233/233 declared map entries, 21/21 artifact identities/root and 950/950 replayed tests. A fresh 5-case matrix run twice produced per run:

- 4 unsafe accepts
- 1 untyped `TypeError`
- 0 drift

The candidate verifier accepted an omitted entry when self-declared counts were adjusted, duplicate paths, forged `selected_source`/commit/tree/count metadata, and an absolute external path with bool-as-int metadata before validation. It validates listed local bytes against caller-controlled hashes but does not authenticate immutable source-tree membership, completeness, uniqueness, repository confinement or exact types.

- Verdict: `REJECT_SOURCE_MAP_VERIFIER_NOT_FAIL_CLOSED`
- Evidence head/tree: `9258298db5a86dd4b3f3f0c751a7c2e989afbb29` / `3e47ea15d11943369e58b8e8f85ceba20f577034`
- Manifest: `de864fa2902f716f2a66f640f3983de98a9045d8`
- Evidence root: 18 payloads, 4,610-byte preimage, `025c3840a27230db498202151833446f77b3c2e9425d2b48eeff52566a95e157`
- Result blob: `7a2d115d2bc3821892c33d3d58ebb00618a2a793`

## Independent Metrology — PASS with publication correction

Metrology independently reproduced ordered payload parents, source selection 101/108/24, all 233 map entries with zero blob/mode/bytes/commit/tree/path/order/duplicate mismatch, all 21 root payloads and the 5,564-byte candidate root. Final coverage was 255 blobs = 233 mapped + 21 root-covered + manifest, with zero unbound blobs. Fresh exact-tree replays produced 950/950 passes; environment sensitivity passed 41/41 ×2 and fresh mutation/path/type probes passed.

Two non-forced publication CAS attempts raced with Safety. Per the retry contract, the reviewer stopped. Its 19-file payload commit `ac8bfa84c7716ed77afe7545629e9227b7851655` existed as a sibling without a manifest. The lead preserved both reviewers through two-parent union commit `c6e1c52e33514feac81d3483df5613885fef7b9a`; the Metrology tree is now branch-reachable, while the missing reviewer manifest remains an explicit publication correction.

- Verdict: `PASS_BOUNDED_EXACT_HEAD_REPRODUCIBILITY_WITH_PUBLICATION_CORRECTION`
- Payload tree: `90752b70bfb401bb6fe045ec49f37e6de9a97167`
- Result blob: `184de8ab64be2f6c9065abe38a3c976e89cb22a0`
- Fresh-probe blob: `4f9f4bf99f8073cd1f49f78a080ab067fc64e86a`

## Final disposition

PR #61 remains open, draft, unchanged and unmerged. Green integration and Metrology reproduction do not override the Safety rejection. The integration gate remains blocked.

- Final ledger: 275 completed, 95 failed, 13 queued, 0 running
- State revision: 344
- State blob: `8da4c5cf916ccaa25fdd4af60ed5b00b62feb678`
- State commit: `1723e7051c7b39b1fdfef7e7212bcff8a8ed5ce4`

## Next ready task

Create a separately versioned integration-v2 recovery from frozen PR #61 that implements a closed exact schema, immutable repository-backed source-map authority, exact built-in type and canonical repository-relative path validation before any `pathlib`/read/hash operation, unique complete fixed path-set enforcement, and exact declared-commit/tree blob acquisition. Reproduce all five Safety cases, retain PR #61's rejection, rerun affected/full gates, publish a new frozen head, then obtain fresh independent Safety and Metrology reviews.
