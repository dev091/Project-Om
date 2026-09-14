# Cycle 104 — independent path-policy synthesis

## Outcome

Two actual, isolated specialists independently authenticated and assessed the exact Cycle 103 failed evidence. Both agree that the failure is reproducible and that the four historical positive controls should not remain valid for a portable repository-authority path contract. This is a reviewed policy checkpoint only: no implementation, candidate, candidate Safety acceptance, Metrology acceptance or gate promotion occurred.

## Independent executions

- `safety_ethics_governance::skeptic_red_team`, runtime `/root/cycle104_path_policy_safety`: authenticated 25/25 payloads; replayed 482/486; recommended `project-om.portable-authority-path.v2` rejecting colon, C1/NEL and pinned bidi controls while preserving all historical evidence.
- `scientific_computing::reproducibility_reviewer`, runtime `/root/cycle104_matrix_repro`: authenticated 25/25 payloads; independently replayed 486 cases twice (972 executions), reproducing 482/486 and byte-identical receipt SHA-256 `bb653ab857f2cb4b898b9a4867dc54c4c1f2c91e07c23c22a6be8dccc3c5e0bb`.

The specialists did not share conclusions before returning. Their agreement is bounded to path-policy and matrix-migration design, not candidate correctness or scientific capability.

## Adopted proposed contract

The synthesis publishes `portable-authority-path-policy.v2.json` as `PROPOSED_REVIEWED_NOT_IMPLEMENTED`:

- reject colon in every authority-path component;
- reject C0, DEL, all C1 including U+0085, U+2028/U+2029, and pinned `Bidi_Control` characters including U+202E;
- retain exact UTF-8 and immutable Git commit/tree/blob/path-byte authority;
- use stable typed errors and no normalization, fallback, caller-selected version or caller-authenticated flag;
- preserve both historical harness blobs and the Cycle 103 482/486 failure verbatim;
- append exactly four identity-bound supersession mappings with new case IDs;
- report legacy mismatches separately from 4/4 authorized policy deltas;
- fail closed on missing, ambiguous, mutable, downgraded or broken policy selection;
- keep disclosed contradictions as regressions, never fresh validation.

The proposed next acceptance matrix is 500 cases per run ×2 = 1,000 executions: unchanged 486-case legacy trace, four replacement rejects and ten resolver/version tests. Any fifth legacy mismatch, unsafe replacement acceptance, resolver downgrade/ambiguity acceptance, untyped error, descriptor growth or receipt drift rejects the candidate.

## Evidence and uncertainty

Safety cited Microsoft naming/NTFS stream specifications and Unicode UAX #14/#9, accessed 2026-09-14. No native Windows or macOS execution occurred. The proposed 128-byte component and 240-byte total limits require a complete authority-record inventory before activation; Unicode property data must be version-pinned.

## Gate disposition

- source bodies/mappings: 0/4
- raw publication/promotions: 0/0
- RPV-009: operationally blocking
- System Safety / Vishnu / freeze: rejected
- Mahesh: `DIGITAL_ONLY`
- Metrology candidate review: blocked
- Phase 1: `IN_PROGRESS`

Next ready task: Computational Scientist implements the proposed v2 policy and append-only migration on a separately versioned feature branch, executes the exact 1,000-case bounded matrix, publishes manifest-last to a draft PR, and only then requests fresh exact-head Safety review.
