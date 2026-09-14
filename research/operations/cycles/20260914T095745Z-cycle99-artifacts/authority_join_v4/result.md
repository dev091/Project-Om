# Cycle 99 authority-join v4 remediation result

Verdict: `PASS_BOUNDED_CANDIDATE_PENDING_FRESH_EXACT_HEAD_INDEPENDENT_SAFETY`

## Scope and provenance

- Task: `phase1-brahma-water-source-body-authority-join-4-remediation-1`
- Team/role: `scientific_computing::computational_scientist`
- Runtime: `/root/cycle99_authority_join_v4`
- Operations checkpoint: `e7610b2ebf04f920e8120d62e0707a3b89414652`
- Exact v3 candidate: `7e25300df47e57381bec867b198b393889301aad`; manifest blob `73b5e11e74cf14134127b6b6820ba413f69a6a08`
- Failed-preserved v3 Safety: `27a93864f7a6f3802c989fdf6802b66f693082f8`; manifest blob `fdb24fbb9c0facb5d852cbd269b9eb98bc390b66`
- Cycle98 design result blob: `f9bf2485057d3450377ec19585888cfc91adc0e0`

## Remediation

1. JSON duplicate names now fail closed at every nesting level through a duplicate-detecting `object_pairs_hook`.
2. Commit and Git blob identities must be exactly 40 lowercase hexadecimal characters; SHA-256 must be exactly 64 lowercase hexadecimal characters before Git plumbing.
3. NUL and initial ASCII Windows-drive paths are rejected before Git plumbing.
4. `safe_git` converts a defensive subprocess `ValueError` into typed `AuthorityUnavailable` rather than permitting an untyped escape.

These changes locally close `C97-SAF-V3-001..004`; independent review is still required.

## Executed evidence

Candidate command, twice:

`PYTHONDONTWRITEBYTECODE=1 timeout 30s python3 validate_authority_join_v4.py`

- Exit codes: `0, 0`
- Cases: `192/192 ×2` (`187/187` retained plus `5/5` Cycle98 regressions)
- Stdout: 39,615 bytes per run; SHA-256 `9596a811ca45213ba82f047b430957529c45ce8049b6c3f92eb90332b9a4323f`; byte-identical
- Stderr: 0 bytes per run; SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`; byte-identical
- Unsafe accepts / false rejects / untyped errors / FD delta: `0 / 0 / 0 / 0`
- Output remained below the 256 KiB stdout and 64 KiB stderr bounds.

Local developer regression command, twice:

`PYTHONDONTWRITEBYTECODE=1 timeout 30s python3 developer_safety_regression.py`

- Exact Cycle97 constructions plus lowercase-hex controls: `12/12 ×2`
- Stable IDs are listed in `v4-regression-inventory.json`; all five exact requested IDs rejected as expected.
- Exit codes: `0, 0`; byte-identical SHA-256 `7cba0ed564360f05e672d73a85cc126225df7ddaa9f7d6bdc92f79405a248930`
- Unsafe accepts / false rejects / untyped errors / FD delta: `0 / 0 / 0 / 0`
- This is explicitly **not** an independent Safety review.

## Preserved boundaries

- v1, v2 and v3 remain `REJECT`; no result was relabeled.
- Accepted mappings, authenticated bodies and publishable bodies remain `0/4`.
- Raw publication and gate promotions remain `0`.
- Phase 1 remains `IN_PROGRESS`.
- No source-body bytes, deployment, external message, permission, credential, billing or physical action occurred.

Next: publish an immutable exact v4 head, then independently challenge that exact head with Safety; Metrology remains dependency-blocked until Safety passes.
