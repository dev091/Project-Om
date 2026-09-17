# Cycle 157 P1-T01 Computational Scientist result

Verdict: `IMPLEMENTER_CANDIDATE_PUBLISHED_PENDING_INDEPENDENT_REVIEW`.

## Target and publication

- Role: `scientific_computing::computational_scientist`.
- Frozen source: PR #82 head `68072972ac31f04b8d729bd0414a377467df3a4f`,
  tree `a1b2c212fdbce122350bda51d00325efa02bd30e`.
- Draft PR: https://github.com/dev091/Project-Om/pull/85
- Published head/tree: `6ba684a2df59d1587f26b65d0cba9c9103e6d707` /
  `2237af31547127b531982388deb0857e13f99258`.
- PR state readback: open, draft, mergeable, unmerged; one commit/four paths.

Changed paths and Git blobs:

- `docs/cycle157-unicode-device-profile.md` —
  `6594e6362746f90509389e3c564b199072a002ec`
- `src/council/artifact_manifest.py` —
  `72250df2a53e4ad9665c286da74607099a56bb89`
- `src/council/data/confusables-18.0.0-ascii.txt` —
  `9b96acb6589e5ad2ed2271517826cd9f871e5694`
- `tests/test_artifact_manifest_unicode_profile.py` —
  `9228d377d30c369f42704a06283572d92a5f3bd4`

No PR #70 blobs or PR #66/#84 context tooling were included.

## Source policy

Unicode UTS #39 data was fetched from
`https://www.unicode.org/Public/security/latest/confusables.txt` on 2026-09-17
UTC. Its header reports version 18.0.0 and date 2026-08-06. Exact upstream:
763,128 bytes, SHA-256
`6ed3ee967c9dfdf6677d563c9985182fbc50a2efb7d6059cd57b2e2ce18f5b92`.

The repository-owned generated profile contains 2,269 unique single-code-point
rows with entirely ASCII target sequences, sorted by source scalar: 30,724
bytes, SHA-256
`722d2d268509b77425a95da411696b0a276821a77810bcd8f7a34fc8ff7781ab`.
Runtime verifies its bytes, SHA-256, provenance headers, grammar, count,
uniqueness, scalar range and ASCII targets. There is no runtime network or
caller-supplied mapping/trust flag. The pre-existing Cycle155 closed mapping is
retained as a separate first layer.

## Executed evidence

- Pre-fix Cycle156 replay twice: 72 cases/run, 10 unsafe accepts/run; zero
  callbacks, premature callbacks, untyped errors and false rejects. Both exact
  JSON outputs: 25,079 bytes, SHA-256
  `eacffbb3f3036f8e3a96734f11d13c3a9f071f400112e0d6125b4d10b46d2853`.
- Negative implementation attempt retained in the runtime transcript: replacing
  the old mapping rather than layering the profile caused 58 focused failures
  and one error across 35 tests. It was diagnosed as changed Cycle155
  case-closure semantics and was not accepted or relabelled.
- Post-fix Cycle156 replay twice: 72 expected dispositions/run; zero unsafe
  accepts, callbacks, premature callbacks, untyped errors or false rejects;
  9/9 controls accepted. Both outputs: 25,628 bytes, SHA-256
  `9ce341157b9e1b7329e911bf30617a48b4435f98c8ed57bd54b9c1920a4118f2`.
- Focused new plus retained case-closure tests: 22/22 PASS.
- Clean exact candidate tree full suite: 321/321 PASS with `PYTHONHASHSEED=271`
  and 321/321 PASS with `PYTHONHASHSEED=991`. Logs: 55,197 bytes each;
  SHA-256 `ac6e6d59f1f1ccce64e9cfb2872f2d5cb84d9abf9b15915d8e9fdacf0cac2379`
  and `cdd266ecdc73fad43721b6d44881ff72b42667dda844810c82e2e3fd107cc906`.
- Retained Cycle156 Metrology probe under both seeds: 17 invalid, 10 valid and
  five callback cases/run; all error/drift counters zero. Stable 378-byte root
  `eaae548d0f6321b8531c1b3d00bd34a79b794d5d5bc0d60643beae461c1611b9`.
- `compileall` exit 0.
- Safe-water output: 7,424 bytes, SHA-256
  `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`,
  identical across two runs and the tracked golden.

GitHub exact-head CI run `35174300821`, job `105052486178`, completed success
against published head/tree. It compiled source, ran 321/321 twice under seeds
0 and 1, verified the tracked checkout unchanged, and recorded log identities:

- seed 0: 56,964 bytes, SHA-256
  `ac3dff13def84acc03601e8e1d121f0725727f305a7d03ab6af9586ee72e038b`
- seed 1: 56,964 bytes, SHA-256
  `57f1e9e2a01a550ae56e4572be2cf42afcf121925827d71e330498544964a19b`

Artifact `10477737891`: 16,631 bytes, ZIP SHA-256
`1435ec0b63ab1189e53f5ebb7aa4c402087607e8a18e3e3a23f4be0466f2d265`.

## Failed attempts and retry discipline

One profile-generation command initially used the wrong sibling relative path
and failed before writing candidate bytes. A single diagnosed retry with the
correct path succeeded. The initial replacement-style focused test failure was
fixed by changing the design; it was not rerun unchanged.

## Boundary and next task

This is implementer and automated software evidence only. It is not Safety or
Metrology acceptance, Vishnu/Mahesh approval, source-body authentication,
scientific/physical validation, authority, promotion, merge or Phase 1
completion. Phase 1 remains `IN_PROGRESS`; external bodies `0/4`; Vishnu
`REJECTED`; Mahesh `DIGITAL_ONLY`; promotions `0`. Next: independent Safety and
Metrology reviews against the exact frozen PR #85 head.
