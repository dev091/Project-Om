# Cycle 99 authority-join v4 independent Safety review

Verdict: `REJECT`

## Fixed target and authentication

- Runtime: `/root/cycle99_authority_join_v4_safety` (`safety_ethics_governance::skeptic_red_team`).
- Draft PR #31 exact head: `ab837f794b380e090f28eeddecc145ca8849fe13`; tree `fe0adff4f7c373396ee369ef9087938fc1ee17a3`; parent `cf44b3a717cee8ec8186ad80ce472ef2dad70372`.
- Manifest: blob `2a4c3080e31a26a8fb87dc2dff9ac7ee1568bca6`, 4280 bytes, SHA-256 `0c270571a4508d2e8dcc10b6f2a4dc9ff1a11656616fb7f5bfd9f280e5b630b3`.
- Git-tree and local readback: 21/21 payload identities; canonical root `7dd733f34595d5b9d4d7bcd8f325e6d19cd647453d9228c2518f1723b24fb978`.
- The commit is unsigned; that fact is recorded and was not treated as external-source or publisher authentication.

## Executed evidence

- Published candidate: `192/192 ×2`, byte-identical SHA-256 `9596a811ca45213ba82f047b430957529c45ce8049b6c3f92eb90332b9a4323f`; exit `0/0`; unsafe/false-reject/untyped/FD delta `0/0/0/0`.
- Reconstructed Cycle97 Safety matrix: `92/92 ×2`, byte-identical SHA-256 `fc6aa924c4a7c31eb6dc69da4a25b9e6cd226a456e3f15bbacca3011d56d4f0b`; exit `0/0`; exact five v4 regressions rejected.
- Fresh independent matrix: `59/67 ×2`, byte-identical SHA-256 `7eb229acadba9a662f33fc3c7ac8b1509da3746fc1195f9cf4e3f19e23806852`; six unsafe accepts, zero false rejects, two untyped errors, FD delta zero.
- All commands completed within 30 seconds and 256 KiB stdout / 64 KiB stderr bounds.

## Blocking findings

- `C99-SAF-V4-001`: Control characters remain accepted in purported canonical repository-relative paths. Cases: FRESH-PATH-001-NEWLINE, FRESH-PATH-002-TAB, FRESH-PATH-003-CARRIAGE-RETURN, FRESH-PATH-004-DEL.
- `C99-SAF-V4-002`: Git replacement refs can redirect the fixed commit while preserving the expected tree/blob, so exact commit-object identity is not established. Cases: FRESH-GIT-001-REPLACE-REF-IDENTICAL-TREE.
- `C99-SAF-V4-003`: A symlink in a Git-directory parent is accepted although the boundary is described as fixed and non-symlink. Cases: FRESH-GIT-002-PARENT-SYMLINK-GITDIR.
- `C99-SAF-V4-004`: Excessive JSON nesting escapes as an untyped RecursionError instead of a typed contract rejection. Cases: FRESH-PARSER-009-DEEP-NESTING.
- `C99-SAF-V4-005`: Mixed-type unknown mapping keys escape closed-schema validation as an untyped TypeError. Cases: FRESH-SCHEMA-001-MIXED-UNKNOWN-KEYS.

## Boundary and next dependency

- v1, v2 and v3 remain rejected; no earlier failure was relabeled.
- Accepted mappings, authenticated bodies and publishable bodies remain `0/4`; raw publication and gate promotions remain `0`; Phase 1 remains `IN_PROGRESS`.
- Metrology remains blocked. Remediate the five findings in a separately versioned candidate, publish an immutable exact head, then perform a fresh independent Safety review.
