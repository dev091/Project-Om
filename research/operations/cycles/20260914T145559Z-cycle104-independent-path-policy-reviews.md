# Project Om Cycle 104 — independent path-policy reviews

## Outcome

Cycle 104 completed two independent read-only reviews against the exact Cycle 103 failed-evidence head. Both authenticated the frozen records and agreed on a bounded, append-only portable authority-path v2 policy. This is a reviewed design checkpoint only. No implementation, feature candidate, draft PR, candidate Safety/Metrology acceptance or gate promotion occurred.

## Actual specialist executions

1. `safety_ethics_governance::skeptic_red_team`
   - runtime: `/root/cycle104_path_policy_safety`
   - task: `phase1-authority-join-path-policy-supersession-safety-1`
   - verdict: `RECOMMEND_PORTABLE_AUTHORITY_PATH_V2_POLICY_ONLY_NO_CANDIDATE_ACCEPTANCE`
2. `scientific_computing::reproducibility_reviewer`
   - runtime: `/root/cycle104_matrix_repro`
   - task: `phase1-authority-join-matrix-policy-reproducibility-1`
   - verdict: `PASS_BOUNDED_EXACT_REPRODUCTION_AND_MIGRATION_CONTRACT_DESIGN_ONLY`

The specialists used separate output paths and did not share conclusions before returning. The lead assistant performed current-state/ownership and PR-head checks, lifecycle recording, synthesis, manifest-last publication and exact Git readback.

## Preflight

- source operations head: `616920792834b02cb206bc900135c634441c605a`
- starting state blob/revision: `16ae243eb44e3a3e5088dc52a157ef06dd0d2a09` / 256
- running before starts: 0
- lifecycle commits: `5a406fba4abe6902f490c10667787407071c1ca7` then `0d5bfd78642cea721bb5cf63eac4f6e865275b8a`
- main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- PR #1/#2/#3: `934fc0194b014b65588191f61ec698ffe1d864d0` / `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d` / `d2800e79b6cea92058e587e860553d44f3442fcf`; all open draft, unmerged, 0 reviews
- PR #33: `a05ac6dc769885ff91b111b51978efa2e7f43377`; open draft, unmerged, 0 reviews
- frozen Cycle 103 evidence: head `6bcfbe4ca36724d98a14e8c6ec750435d2339b94`, manifest blob `86e57ddb5a33974f1e39c434cc6d3666af4904ec`

## Authentication and independent execution

Both specialists authenticated 25/25 payloads plus manifest/root identities. The Reproducibility Reviewer independently reran the exact bounded aggregate twice:

- **486 cases/run ×2 = 972 executions**
- **482/486** each run
- components: **220/220, 92/92, 65/67, 29/31, 52/52, 24/24**
- unsafe accepts / false rejects / untyped errors / FD delta: **0 / 4 / 0 / 0**
- each run remained within 30 s / 262144 stdout / 65536 stderr limits
- both receipts matched the published SHA-256 `bb653ab857f2cb4b898b9a4867dc54c4c1f2c91e07c23c22a6be8dccc3c5e0bb`

The exact four contradictions and immutable old harness blobs were reproduced; nothing historical was edited or relabelled.

## Proposed reviewed policy

The synthesis records `project-om.portable-authority-path.v2` as `PROPOSED_REVIEWED_NOT_IMPLEMENTED`:

- reject colon in every authority-path component;
- reject C0, DEL, all C1 including U+0085, U+2028/U+2029 and pinned bidi controls including U+202E;
- retain exact UTF-8 and immutable Git commit/tree/blob/path-byte binding;
- use typed errors, exact policy blob/epoch identities and fail-closed downgrade/ambiguity handling;
- keep the historical 486-case trace at 482/486 and record exactly four append-only authorized policy deltas with new case IDs;
- never claim that the historical matrix passed;
- treat the four disclosed cases only as regressions, not independent validation.

The next candidate must execute 500 cases/run ×2 = 1,000 executions: unchanged historical trace, four replacement rejects and ten resolver/version tests. Any fifth historical mismatch, unsafe accept, resolver downgrade/ambiguity accept, untyped error, descriptor growth or receipt drift rejects it.

## Sources, uncertainty and falsification

Authoritative primary/standards sources accessed 2026-09-14:

- Microsoft naming rules: https://learn.microsoft.com/en-us/windows/win32/fileio/naming-a-file
- Microsoft NTFS stream names: https://learn.microsoft.com/en-us/windows/win32/fileio/file-streams
- Unicode UAX #14 for NEL: https://www.unicode.org/reports/tr14/
- Unicode UAX #9 for RLO/bidi: https://www.unicode.org/reports/tr9/

No native Windows or macOS execution occurred. The proposed 128-byte component and 240-byte total limits remain medium-confidence until the full current authority-record inventory and native-platform checks complete. Unicode property data must be pinned. The proposal is falsified by historical mutation, anything other than the exact four supersession mappings, downgrade/ambiguous selection, an unexpected replacement acceptance, extra legacy drift, evaluator/candidate mutation after holdout disclosure, or native-platform evidence of an unhandled alias.

## Immutable review package

- payload commit: `19a4dcc1b3bb46b459ecb732de89226caa1406b6`
- manifest-last head: `cfba07523f4f2efd919858eb71001da12ead9a66`
- payloads: 6/6 exact Git blob readback
- manifest: 1/1 exact
- manifest blob / bytes / SHA-256: `a4a228a58fd66f9a3d42f2c25a9aa4473caabaa4` / 2045 / `746ca84c27b83413d3cd19266f7253d72fe7f6a39618c5b4fe4af4e0fdd2e69b`
- payload root: `d58656138502dec72901587a42be5dc06c6af2a1670fce93054b1f74d1422605`

## Gate disposition and next task

- source bodies/mappings: 0/4
- raw publication/promotions: 0/0
- RPV-009: operationally blocking
- System Safety / Vishnu / freeze: rejected
- Mahesh: `DIGITAL_ONLY`
- candidate Metrology: blocked
- Phase 1: `IN_PROGRESS`

Next ready task: Computational Scientist implements this exact proposed policy/migration on a new feature branch, executes the 1,000-case bounded matrix, publishes manifest-last to a draft PR, and then requests a fresh independent exact-head Safety review.
