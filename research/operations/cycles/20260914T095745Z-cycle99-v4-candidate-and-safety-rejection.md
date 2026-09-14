# Cycle 99 — authority-join v4 candidate and independent Safety rejection

## Outcome

Three actual specialist executions were recorded:

1. `scientific_computing::computational_scientist` implemented and executed the separately versioned v4 candidate.
2. Initial `safety_ethics_governance::skeptic_red_team` review was platform-filtered with 0 tests and 0 findings; it remains failed-preserved.
3. The single permitted bounded Safety recovery completed against the exact published head and returned `REJECT`.

Lead assistant performed preflight, ownership checks, PR-head/review inspection, independent candidate replay, GitHub publication/readback, Safety replay verification, lifecycle updates, and integrity preservation.

## Candidate

- Draft PR: #31
- Feature branch: `feature/phase1-source-body-authority-join-v4-20260914t095745z`
- Exact candidate head: `ab837f794b380e090f28eeddecc145ca8849fe13`
- Payload commit: `cf44b3a717cee8ec8186ad80ce472ef2dad70372`
- Manifest blob: `2a4c3080e31a26a8fb87dc2dff9ac7ee1568bca6`
- Manifest SHA-256: `0c270571a4508d2e8dcc10b6f2a4dc9ff1a11656616fb7f5bfd9f280e5b630b3`
- Canonical payload root: `7dd733f34595d5b9d4d7bcd8f325e6d19cd647453d9228c2518f1723b24fb978`
- GitHub readback: 21/21 payloads plus manifest, 22/22 files exact

Candidate evidence:

- retained v3: `187/187`
- five Cycle98 regressions: `5/5`
- total: `192/192 ×2`
- exit codes: `0/0`
- byte-identical stdout: 39,615 bytes, SHA-256 `9596a811ca45213ba82f047b430957529c45ce8049b6c3f92eb90332b9a4323f`
- unsafe accepts / false rejects / untyped errors / FD delta: `0/0/0/0`
- developer-only prior-attack replay: `12/12 ×2`

The developer replay is not independent Safety evidence.

## Independent Safety

Fixed target authentication:

- commit/tree/parent: `3/3`
- manifest: `4/4`
- payload identities: `21/21`
- canonical root: exact match

Replays:

- published candidate: `192/192 ×2`
- reconstructed Cycle97 Safety matrix: `92/92 ×2`
- fresh independent matrix: `59/67 ×2`
- fresh unexpected outcomes per run: 6 unsafe accepts, 0 false rejects, 2 untyped errors, FD delta 0

Blocking findings:

1. `C99-SAF-V4-001`: newline, tab, carriage-return and DEL remain accepted in canonical repository paths (4 unsafe accepts).
2. `C99-SAF-V4-002`: a Git replacement ref can redirect an exact commit while preserving an identical tree.
3. `C99-SAF-V4-003`: a symlinked parent of the fixed Git directory is accepted.
4. `C99-SAF-V4-004`: deeply nested JSON escapes as untyped `RecursionError`.
5. `C99-SAF-V4-005`: mixed integer/string unknown keys escape closed-schema validation as untyped `TypeError`.

Safety evidence publication:

- payload commit: `7ad3a1083b98529ea17f1b3da4c910a2ba2fc255`
- manifest-last head: `710574101b8d285452fa31ebdcdf68d918468868`
- manifest blob: `cff6b29e88764d36329c3cd4d561232f9e2be106`
- manifest SHA-256: `8acd932773dae99351d96493ce081b021f950d484f1abd91ee7fa8617318415f`
- 35/35 payloads exact
- payload root: `c03de990f8ec62d0073ad72a44278de99ee86385ac31b18818452914bcf850c6`

## Lead integrity verification

Lead replay reproduced the prior matrix `92/92 ×2` and the fresh result `59/67 ×2` with the same six unsafe accepts, two untyped errors, and five Safety blockers. It also exposed an additional evidence-integrity issue:

- `C99-LEAD-INT-001-SAFETY-RECEIPT-DRIFT`: two fresh subprocess receipts had identical counts and findings but different bytes.
- run 1 SHA-256: `7eb229acadba9a662f33fc3c7ac8b1509da3746fc1195f9cf4e3f19e23806852`
- run 2 SHA-256: `b0b7acac410248d17a14f9e9a568545afc5e64de96ce276c7cddf2fc80731638`
- drift source: mixed-key `TypeError` diagnostic reversed `str/int` operand order across processes.

Therefore the specialist's fresh-receipt byte-identical claim is not accepted as reproducible, though its rejection counts and findings are reproduced.

Lead verification evidence:

- payload commit: `0c012393560584ff9ef04cbeb515784b97c771d8`
- manifest-last head: `3c5187b803c7390e702b132c478ddfa86aa12c33`
- manifest blob: `7447e547843ce36d2543b718b6c9d114f046b120`
- 9/9 payloads exact
- payload root: `3af17307a911b775d7fd323cc00317ce771478d763dfc9bb1797dbb81a7e9dfa`

## Ledger and gates

Terminal ledger: 193 completed, 80 failed, 13 queued, 0 running.

No gate was promoted:

- Phase 1: `IN_PROGRESS`
- source-body mappings/authenticated/publishable bodies: `0/4`
- raw source-body publication: `0`
- gate promotions: `0`
- RPV-009: operationally blocking
- System Safety, Vishnu and freeze: rejected/blocked
- Mahesh: `DIGITAL_ONLY`
- Metrology: blocked by exact-head Safety rejection

The v1/v2/v3 rejections remain unchanged and were not relabeled.

## Next ready task

A separately versioned v5 remediation should close the five Safety blockers and the receipt-drift integrity issue. Required regressions must cover ASCII control characters, Git replacement-object suppression or exact commit-object binding, every Git-directory parent symlink, bounded parser depth with typed errors, heterogeneous unknown-key handling, and deterministic diagnostic normalization. Only after a new fixed head is published may fresh independent Safety begin; Metrology remains downstream.
