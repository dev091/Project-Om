# Cycle 269 P1-W01 recovery — independent reproducibility review

## Verdict

**REJECT / FAIL CLOSED.** PR #232 is green and its retained artifact is internally consistent, but the operations authority is not repository-origin authenticated. Two independently constructed, clean sibling Git repositories with no remote were each accepted as the operations authority. Both accepted the same caller-chosen replayed run ID from the same ledger parent. This permits a caller to mint a parallel authority → pointer → readiness chain and produce competing sequence-2 ledgers outside the repository-owned chain.

This verdict is bounded to P1-W01 recovery. It does not change Cycle 265 source/run-trust acceptance, does not certify scientific or institutional capability, and does not authorize promotion or merge.

## Exact target and provenance

- Task: `P1-W01-recovery-review-2`
- Actual specialist: `ai_for_science::reproducibility_reviewer`
- Runtime ID: `/root/cycle269_p1w01_recovery_review`
- PR #232 remained open, draft, and unmerged with zero submitted GitHub reviews.
- Frozen source head: `9aa41177129234716d0b46de34db45c3501ced7d`
- Frozen source tree: `aa3c69a66e1de4d0dc86fcf2bc6bfdb3a3ec80a2`
- Exact base: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- CI run/job: `35552590699` / `106189973981`
- Immutable candidate anchor: commit `01e74d1bfed5ae8634178b90019f80d745b3dda2`, blob `140ab5ebd227ca94b80a57b5d3ed95e3431563dc`.

GitHub supplied the exact PR head and tree. The isolated local snapshot exposed a tree-identical local commit (`d8511b4…`) rather than the remote commit object; the fresh checkout tree was verified as `aa3c69a…`, and all exact-head identities were independently checked against GitHub and the retained artifact.

## Artifact and CI verification

- Fresh download of artifact `10618414658`: 31,201 bytes, 31 files.
- ZIP SHA-256: `5d987869ac7822be35cd867f09d41fef66383c96b076803b757accad2138acb0` (matches GitHub metadata and anchor).
- Outer checksums: `30/30` PASS.
- Protected checksum index: `15/15` PASS.
- Artifact source head/tree: exact `9aa4117…` / `aa3c69a…`.
- Reserved/claimed operations commits: `45a578e…` → `6e2ecb7…`.
- Artifact ledger blob: `f48e066cea72ebfc7ce2885ffd3f8b77c902b749`, exactly matching the claimed repository commit.
- Artifact ledger: sequence `2`, parent `3f519c3…`, head `1c3ee64…`, run ID `cycle269-35552590699-1`.
- Candidate payload: 30 rows; each row contains only `case_id` and `inputs`; no reference field.
- Raw workflow steps were all successful. The retained intentional missing-test pipeline returned status `1`, proving `pipefail` survived `tee`.

## Independent replay

- Focused repository authority/protected-evaluation suite: `19/19` PASS.
- Full repository gate: `153/153` PASS.
- Fresh checkout status after both suites: clean (`0` status bytes).
- Focused log SHA-256: `d6a0bba809b6e15098385bb0e49e2a7bfc7f003a044fe26da39701b9809ba29e`.
- Full log SHA-256: `013ad0f13ae47ebf91a0e542ec7b9c904676ee0e2b4bf7eabbb83087ba529139`.

These passing tests cover repository-derived allocation and overlap/relabel variants, verifier-minted source authority, dependency closure, protected references, config/callable/source/runtime sensitivity, limits and failure retention, clean cache behavior, checksum omission/relabel, and workflow `pipefail`.

## Fresh control-plane challenge

Two safe isolated workspaces were built. In each, source and operations were sibling Git repositories under `GITHUB_WORKSPACE`; the operations repository was newly constructed from the candidate's own canonical record schema and had **no remote**. No live operations branch or claim was modified.

| Variant | Expected | Observed | Result |
|---|---|---|---|
| Synthetic operations root A, no remote, caller run ID `caller-chosen-replayed-run-id` | reject | accepted; sequence 2 from parent `3f519c3…` | false accept |
| Independent synthetic operations root B, same caller run ID and same parent | reject | accepted; second competing sequence 2 | false accept |

Custom control-plane variants: `0/2` rejected; `2` false accepts. Challenge script SHA-256: `5757d19e0628cb3deeb96d5ed297e2ff844e487201ee6accf3a3f2bcbbe3cb77`. Challenge log SHA-256: `f83b0b61db06f489d336ccd65056175728a71d4b40ab26c3f978541e8a139ce4`.

## Root cause

`load_operations_ledger()` proves only that the supplied directory is a clean Git repository containing internally self-consistent canonical bytes. It does not bind the repository origin, an externally pinned operations commit/ancestry, or a repository-issued execution/run identity. The hard-coded paths and reservation string do not supply that missing external authority. Consequently, the caller can recreate the complete record chain and mint an accepted lease. Non-forced push protects the real branch only inside the authenticated CI workflow; it is not part of verifier acceptance and does not prevent locally valid competing claims.

## Required remediation

1. Pin the operations authority to a repository-authenticated origin plus an immutable commit/ancestry or independently published commit identity that the caller cannot mint.
2. Bind a repository-issued execution nonce/run identity into authority, pointer, readiness, evaluation, ledger entry, artifact, and anchor; reject arbitrary or replayed `--run-id` values.
3. Make claim verification consume the repository-observed branch parent and successful atomic update receipt, not merely a locally clean Git directory.
4. Add regressions for two no-remote synthetic roots, same-run replay across roots, two sequence-2 children from one parent, stale/foreign operations origins, and missing/substituted claim receipts.
5. Publish a fresh PR2-based successor. Do not rerun unchanged PR #232.

## Gate truth

- P1-W01 recovery: **REJECT**.
- Cycle 267 rejection and Cycle 268 failures remain unchanged.
- PR #232 is a development-only candidate; no production promotion, merge, scientific certification, or institutional capability claim.
- Phase 1 remains `IN_PROGRESS`.
