# Cycle 50 PR #3 integration refresh

Decision: PASS for bounded software integration.

## Identity and ancestry

- Task: `phase1-integration-refresh-1`
- Team / role: `scientific_computing / computational_scientist`
- Runtime: `/root/c50_pr3_integration`
- Durable run: `20260912T094346Z-pr3-integration-refresh`
- Started: `2026-09-12T09:43:46Z`
- Finished: `2026-09-12T10:07:55.079Z`
- Branch: `integration/phase1-pr1-pr2-20260911`
- Previous PR #3 head: `4331fba306b141de4b4ab7ae052e821e52a3dff8`
- New PR #3 head: `d2800e79b6cea92058e587e860553d44f3442fcf`
- New tree: `38bf9c5d6219f703ba285abff26fedb2ff6de0fe`
- Ordered parents: previous PR #3 `4331fba306b141de4b4ab7ae052e821e52a3dff8`,
  reviewed PR #1 `934fc0194b014b65588191f61ec698ffe1d864d0`,
  reviewed PR #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`.
- Ref update was non-forced and fast-forward-only.

Authenticated comparison found 19 PR #1 changed paths and 22 PR #2 changed
paths relative to unchanged main, with zero overlaps. The published candidate
matches every one of those reviewed blobs. The obsolete
`src/brahma/pna_trust_manifest.v1.json` is absent and reviewed v2 blob
`316db32eedbdb6c14996d281883ed60f8911613d` is present. Existing PR #3-only
parallel executor code, documentation and tests were preserved.

## Test evidence

- Source/test compilation: PASS.
- PR #1 focused PNA, evidence, operations and water tests: 78/78 PASS.
- PR #2 focused authority, self-improvement, workbench and ledger tests:
  98/98 PASS after one diagnosed environment-only retry.
- PR #3 integration and retained parallel tests: 23/23 PASS after updating stale
  integration-only API pins and the stricter `development_candidate_only`
  expectation.
- Startup checks: 3/3 PASS.
- Full combined local suite: 220/220 PASS on Python 3.12.14.
- Water CLI output equals the checked golden byte-for-byte; both SHA-256 values
  are `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.
- GitHub Actions run `34687590778`, job `103537191420`: SUCCESS.
  GitHub tested merge checkout `7ef924d` for exact PR head `d2800e79...`
  into unchanged main `9a6265a...`; logs report 220 tests and `OK`.

The first PR #2 focused attempt failed only because the reconstructed checkout
did not yet contain a Git repository, which two repository-authority tests
correctly rejected. After initializing the exact local tree as a repository,
the single retry passed. Initial integration tests then rejected stale PR #3
API assumptions and old v1 blob pins. Those failures and their logs are retained;
the fixes touch only PR #3 integration tests and plan.

## Boundaries and dissent

PASS means the reviewed code heads coexist and satisfy the stated software
gates. It does not certify scientific truth, independent model execution,
institutional capability, production readiness or physical execution. The
public numerical workload remains development-only. Phase 1 stays
`IN_PROGRESS`; Vishnu/freeze stays `REJECTED`; Mahesh stays
`DIGITAL_ONLY`. Isotope composition, total energy/resource requirements,
solver validation and unavailable source-body bytes remain unresolved.

Falsifiers include any changed source head, ancestry mismatch, missing evidence
artifact, source/blob mismatch, non-byte-identical golden replay, false
acceptance/rejection, test/CI regression, production-promotion flag, or attempt
to relabel historical failures.
