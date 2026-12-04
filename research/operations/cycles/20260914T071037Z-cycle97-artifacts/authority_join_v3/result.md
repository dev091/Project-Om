# Cycle 97 — authority-join v3 recovery candidate

## Verdict

`PASS_BOUNDED_CANDIDATE_PENDING_FRESH_EXACT_HEAD_INDEPENDENT_SAFETY`

This is a separately versioned bounded remediation of `C97-SAF-001` and `C97-SAF-002`. It does not authenticate an external source body, authorize a mapping, establish republication rights, certify System Safety, or complete Phase 1.

## Exact execution

- Actual specialist: `scientific_computing::computational_scientist`
- Runtime: `/root/cycle97_authority_join_v3`
- Fixed Safety source: `2de7e6780ffb1660cd65ea62cab4ffd316c8bc36`
- Command: `PYTHONDONTWRITEBYTECODE=1 timeout 30s python3 validate_authority_join_v3.py`
- Runs: `2`; exits `0/0`
- Receipt: 38,310 bytes; SHA-256 `9b98d815a78a1e1f128e1c022b5f0408894f2811afefca9a301b7f8f1da3e58d`; byte-identical
- Tests per run: `187/187`
- Retained v2: `66/66`; retained Cycle97 Safety semantics: `97/97`
- Focused bool/int: `4/4`; focused symlink/hardlink/FIFO: `3/3`
- Synthetic Git mechanics: `2/2`; new Git/path/object negatives: `15/15`
- Unsafe accepts / false rejects / untyped errors / FD delta: `0 / 0 / 0 / 0`

## Recovery boundary

All document scalars and containers are checked using exact JSON types, including the Python `bool` versus `int` distinction. Production authority can only be loaded from the fixed `.repository-object-db` using Git plumbing and exact commit, tree path, mode, object type, blob, byte count, and SHA-256 bindings. The inspected object database was unavailable, so the typed deterministic state is `AUTHORITY_UNAVAILABLE`.

Local regular-file bytes remain non-authority. Symlink, multi-link/hardlink, FIFO, device, absent and non-directory inputs are rejected before content trust. A deterministic synthetic Git fixture tests plumbing mechanics only and is labeled `SYNTHETIC_NON_AUTHORITY`; it cannot authenticate external bodies or authorize any actual SB mapping.

## Preserved negative evidence

The v1 and v2 Safety decisions remain `REJECT`. An initial v3 development run failed at `171/185` because immutable values were insufficiently pinned, and a socket construction test was platform-filtered. Both are recorded in `preliminary-failures.json`; neither is relabeled successful.

## Gates and unresolved dependencies

Accepted mappings, authenticated bodies and publishable bodies remain `0/4`; raw publication and gate promotions remain zero; Phase 1 remains `IN_PROGRESS`. A fresh exact-head independent Safety review is required. Genuine shared-key mapping authority, publisher-authenticated second acquisition, and source-specific republication authority remain unresolved.
