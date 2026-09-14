# Cycle 105 independent Safety review — REJECT

Task `phase1-authority-join-path-policy-v2-safety-recovery-1` ran as `safety_ethics_governance::skeptic_red_team` against frozen draft PR #34 head `ffcbdadbcf2c3659877f8271d08a025295a4d5bd` only.

## Exact authentication and published replay

- Candidate manifest blob: `984dc11c56fcc525ca0ef8c645d01657644db0d0`.
- All **31/31** Git payload blobs, decoded byte counts and SHA-256 values matched the manifest.
- Canonical path-sorted payload identity root independently recomputed as `e970e3f45ec1ac6644cbbeb7817c63454dc0ac37077fd02eecd220114075ccdb`, exactly matching the manifest.
- Reviewed policy head/blob matched `cfba07523f4f2efd919858eb71001da12ead9a66` / `8a6d6a84bd77aae63ff899a7e862df23e8f1714d`.
- Published harness replayed **500 cases ×2 = 1,000 executions**. Each run reproduced legacy `482/486`, authorized deltas `4/4`, replacements `4/4`, resolver cases `10/10`, and zero new drift/unsafe accepts/untyped errors/FD change. Both receipts were byte-identical SHA-256 `d279306c7037f16dc321b92fd3eef62ea2589d5eaf791fbb0fe16dfe7f4054f7`.

## Fresh independent QA

The deterministic fresh suite ran **83 cases ×2 = 166 executions**. Each run produced **68/83 matched**, **14 unsafe accepts**, **0 false rejects**, **1 untyped error**, and **0 FD delta**. Receipts were byte-identical SHA-256 `36b711c61ba6d602063ab5f082afdad75ceeac286d37c0b4e296e78b8749046f`; stdout/stderr were 27,937/0 bytes per run and both completed in under 0.22 seconds.

Six blockers explain the 15 failures:

1. `C105-SAF-001`: `load_repository_selection` accepted a substituted all-zero 40-hex `candidate_commit`; the repository-loaded object is compared to itself and the commit is shape-checked but not pinned.
2. `C105-SAF-002`: the same loader accepted **1,100,000** additional whitespace bytes, so exact selection artifact bytes and bounded input size are not enforced.
3. `C105-SAF-003`: a symlinked selection-file alias carrying the substituted commit was accepted.
4. `C105-SAF-004`: a 5,000-digit epoch token escaped as untyped `ValueError` instead of a stable `PolicyError`.
5. `C105-SAF-005`: the operational authority record validator still accepted the six reviewed Windows-reserved characters `< > " | ? *`; a synthetic exact Git read of `a?b.json` also succeeded.
6. `C105-SAF-006`: the operational authority record validator still accepted reviewed Bidi_Control points U+061C, U+200E and U+200F; a synthetic exact Git read containing U+061C also succeeded.

The standalone `validate_authority_path` routine passed its fresh path checks, but the fixed authority loader continues to use the predecessor validator. This is an integration gap, so green published tests do not establish the reviewed policy at the actual authority boundary.

## Falsification and next dependency

A separately versioned remediation can falsify this rejection by pinning selection blob/bytes and exact candidate commit, using no-follow regular-file loading with bounded pre-parse JSON and typed numeric/depth failures, and making the production authority-record/Git-read path invoke the reviewed v2 validator. It must make all 83 fresh cases pass without rewriting historical blobs or changing the exact four supersession mappings, then receive a new exact-head independent Safety review.

Source bodies remain **0/4 authenticated**, Phase 1 remains `IN_PROGRESS`, no gate was promoted, and Metrology was not started.
