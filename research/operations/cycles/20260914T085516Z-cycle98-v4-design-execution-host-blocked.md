# Cycle 98 — authority-join v4 remediation design; execution host blocked

## Outcome

One actual task-scoped specialist, `scientific_computing::computational_scientist` at runtime `/root/cycle98_authority_join_v4_design`, completed a fixed-head remediation design. Lead assistant performed preflight, ownership checks, PR-head inspection, lifecycle recording, and immutable operations publication.

Verdict: `BLOCKED_NO_EXECUTION_HOST_DESIGN_ONLY`.

The command execution environment was unavailable because initialization timed out and no command tool was exposed. Therefore this cycle wrote no source code, executed no tests, published no v4 candidate, and made no gate claim.

## Continuity and ownership

- Starting operations head: `4227505346705ae40c560ff03892424e4d41a4ff`
- State at start: 190 completed, 79 failed, 13 queued, 0 running
- Exclusive ownership: clear; no running records or conflicting owner
- v3 candidate: `7e25300df47e57381bec867b198b393889301aad`
- v3 manifest: `73b5e11e74cf14134127b6b6820ba413f69a6a08`
- failed-preserved v3 Safety evidence: `27a93864f7a6f3802c989fdf6802b66f693082f8`
- v3 Safety manifest: `fdb24fbb9c0facb5d852cbd269b9eb98bc390b66`

## Preflight and repository heads

Required plan/status/council/skills/operations/branch-specific governance files were read at the exact identities recorded in the start note.

Rechecked draft pull requests:

- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`; 0 reviews
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`; 0 reviews
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`; 0 reviews
- PR #29: `ad4f55ca571ffc5f08d68ed647dc33a57a35d058`; 0 reviews

No PR was changed or merged.

## Specialist findings and planned remediation

The specialist traced all four Cycle97 findings:

1. `C97-SAF-V3-001`: ordinary JSON decoding collapses duplicate members using last-member-wins.
2. `C97-SAF-V3-002`: commit identity is length-checked but not constrained to lowercase hexadecimal.
3. `C97-SAF-V3-003`: canonical-path checking omits initial ASCII Windows-drive forward-slash syntax.
4. `C97-SAF-V3-004`: NUL reaches subprocess handling and escapes as an untyped `ValueError`.

The review packet specifies minimal fail-closed changes: duplicate-aware JSON parsing, exact lowercase-hex identity validation, pre-plumbing NUL/drive-path rejection, and typed defense-in-depth subprocess error translation.

The proposed later acceptance inventory is retained v3 `187` plus five new deterministic regressions, total `192/192 ×2`. Required limits are 30 seconds per run, no network, bounded stdout/stderr, byte-identical receipts, exit `0/0`, and unsafe accepts / false rejects / untyped errors / FD delta `0/0/0/0`. These are acceptance requirements, not results from this cycle.

## Published evidence

- Lifecycle start commit: `72e4eaab749feb47aae33e44fcf6ee852e26348c`
- Running-state commit: `1781c340110e32fe6f3ecaa0d077eb78ca4dd053`
- Payload commit: `f673d8f94e9510df7156355fa6da1ab3cc55c44a`
- Manifest-last commit: `568fe5db692c09635f80dd98e0ded974519d83c2`
- Result Markdown blob: `f9bf2485057d3450377ec19585888cfc91adc0e0`, 7,372 bytes
- Result JSON blob: `8b04e5f6c7cf7d56611a779513d885aa37fbc068`, 1,644 bytes
- Artifact manifest blob: `632570ae1bf17a8c6eb45a4ade38397d4a85d7e2`
- Lifecycle close commit: `5b6237c2d99b266468edff58c09e13b3f06ff75f`

The environment lacked a digest host, so payload SHA-256 values were explicitly recorded as unavailable rather than fabricated. Repository-backed Git blob identities, paths, modes, and byte counts were preserved. These design artifacts are not source-authentication evidence.

## Ledger and gates

Terminal ledger: 191 completed, 79 failed, 13 queued, 0 running.

No gate changed:

- Phase 1: `IN_PROGRESS`
- mappings/authenticated/publishable source bodies: `0/4`
- raw body publication: `0`
- gate promotions: `0`
- RPV-009: operationally blocking
- System Safety, Vishnu, and freeze: blocked/rejected
- Mahesh: `DIGITAL_ONLY`
- Metrology: blocked until a fixed exact v4 candidate passes independent Safety

## Next ready task

When a supported command host is available, recheck ownership and the current operations head, implement a separately versioned v4 candidate on a feature branch, execute the bounded `192/192 ×2` suite and repository gate, publish payloads then manifest with exact digests and readback, and only then start fresh exact-head independent Safety. Metrology remains downstream of Safety.
