# Project Om Cycle 97 — authority join v2 Safety rejection and v3 recovery

**Cycle:** `20260914T071037Z-cycle97`  
**Source operations head:** `4f1d63b6720d77263d9f35e22b15e1a8cc34e7ac`  
**Final status:** bounded cycle complete; Phase 1 remains `IN_PROGRESS`.

## Preflight and ownership

The lead assistant re-read the required main plan, Phase 1 status, council roster, research-council skill and operations contract; read current operations state and recent cycle outputs; rechecked open draft PR heads/reviews (#1 `934fc0194b014b65588191f61ec698ffe1d864d0`, #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`, #3 `d2800e79b6cea92058e587e860553d44f3442fcf`, #29 `ad4f55ca571ffc5f08d68ed647dc33a57a35d058`; zero reviews); and read branch-specific `AGENTS.md`, workbench skill and integration plan. No concurrent ownership was found. All Git writes were sequential non-forced fast-forwards on `om-research-operations`.

## Actual specialist execution

1. `safety_ethics_governance::skeptic_red_team` (`/root/cycle97_authority_join_v2_safety`) reviewed exact v2 head `2cc45fd85300864ae3b5d62ca2ca5db6e8796d7e` and **REJECTED** it. Target authentication passed: commit/tree/parent 3/3, manifest 3/3, payload identities 65/65, types 13/13, repository records 12/12 and exact root. Supplied replay was 66/66 twice. Fresh review matched 90/97 twice with 7 unsafe accepts, 0 false rejects, 0 untyped errors and FD delta 0. Findings: bool/int type confusion and acceptance of symlink/hardlink/FIFO local index paths. Exact review head `2de7e6780ffb1660cd65ea62cab4ffd316c8bc36`.
2. `scientific_computing::computational_scientist` (`/root/cycle97_authority_join_v3`) produced separately versioned v3 at exact head `7e25300df47e57381bec867b198b393889301aad`. Specialist and lead replays were 187/187 twice, byte-identical: retained v2 66/66, Cycle97 Safety semantics 97/97, focused scalar 4/4, file-kind 3/3, synthetic Git mechanics 2/2 and Git/path/object negatives 15/15. Unsafe accepts, false rejects, untyped errors and FD delta were all zero. Production remained typed `AUTHORITY_UNAVAILABLE`; mappings/authenticated/publishable bodies remained 0/4. The candidate was exact-published with 18/18 payloads plus manifest, root `b616da9952b024a565a4ce6d70918d5625ff5c6d28388f5832d855e0c7350c27`.
3. `safety_ethics_governance::skeptic_red_team` (`/root/cycle97_authority_join_v3_safety`) began exact-head v3 review. The first runtime was platform-filtered; the single permitted recovery also returned a platform-filtered terminal status. Both lifecycle failures are retained, not counted completed. The recovery left an executable independent harness and receipts which the lead inspected and reproduced twice: exact target authentication 3/3 commit/tree/parent, 3/3 manifest and 18/18 payloads/modes; supplied 187/187 twice; fresh 87/92 twice with 4 unsafe accepts, 0 false rejects, 1 untyped error and FD delta 0. Receipt output was byte-identical at 28,495 bytes, SHA-256 `02609fda5d384e4b0bfc23a63293b488edec7c88d57f7d9918eafa01b778b86d`, exit 1/1. The Unix-socket file-kind case could not run under host policy.

## Preserved v3 blockers

- `C97-SAF-V3-001`: duplicate JSON members accepted with last-wins semantics (2 cases).
- `C97-SAF-V3-002`: mutable 40-character non-hex Git ref accepted as immutable commit identity.
- `C97-SAF-V3-003`: Windows-drive forward-slash path accepted as repository-relative.
- `C97-SAF-V3-004`: NUL path caused an untyped `ValueError`.

The failed recovery evidence is sealed at `27a93864f7a6f3802c989fdf6802b66f693082f8`, manifest blob `fdb24fbb9c0facb5d852cbd269b9eb98bc390b66`, with 11/11 payloads and root `4998d4bd946ddf8a7e2ff12afd6e79904f5cf89b6339931498b2b282aa89bdd7`. It rejects v3 for remediation but is not relabelled a successful independent Safety completion.

## Gate and ledger state

- Ledger: 190 completed, 79 failed, 13 queued, 0 running.
- Source-body mappings/authenticated/publishable bodies: 0/4; raw publication and gate promotions: 0.
- Phase 1: `IN_PROGRESS`; RPV-009 operationally blocking; System Safety, Vishnu and freeze remain rejected; Mahesh remains `DIGITAL_ONLY`.
- No PR was merged, no source/main branch changed, no raw source body was published, and no scientific or institutional capability was claimed.

## Next dependency-ordered work

Implement authority-join v4 against `C97-SAF-V3-001..004`, preserve the two platform failures and v1/v2/v3 rejection history, publish a new exact tested head, then run a fresh independent Safety review. Metrology remains blocked until a successfully completed exact-head Safety pass.
