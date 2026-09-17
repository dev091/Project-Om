# Cycle 162 — PR #93 source-pin recovery and independent reviews

- Cycle ID: `20260917T063202Z-cycle162`
- Recorded at: `2026-09-17T06:51:58Z`
- Repository: `dev091/Project-Om`
- Operations parent: `58bca2ea6a5a172fa72ca554c3fae2a35cdb9d1a`
- Main observed unchanged: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Phase 1 status: `IN_PROGRESS`

## Selection and dependency state

PR #92 remained frozen at `488e45c475792d1dbd12133b93b11b7a2b2be961`, but GitHub still returned no exact-head workflow run. Its CI, Safety and Metrology gates therefore remain unsatisfied. That blocked dependency was not bypassed or relabelled.

A separate ready task was selected: diagnose the two failing required workflows on stable PR #90 head `7d10261c3afbd8c22076356703e4be79df2dd0fa`. PR #90 had one successful benchmark workflow and two failed full-suite workflows, while its stored checkpoint described an older executable head.

## Implementation specialist

- Team / role: `scientific_computing::synthesizer`
- Runtime identity: `/root/cycle162_pr90_ci_recovery`
- Approximate run window: `2026-09-17T06:32Z–06:45Z`
- Source: exact PR #90 head `7d10261c3afbd8c22076356703e4be79df2dd0fa`, tree `22e0e2a6a5ec95cf213d5a48487525ed59373915`
- Published draft PR: #93, branch `phase1/pr90-source-pin-recovery-cycle162`
- Frozen candidate: `ff7790c7e4656c5f8422f35b1f8dce7d1b32d356`
- Tree: `313bd8bd6d6028c100a00859c46cd9615296f591`
- Ancestry: sole parent and merge-base exact PR #90; ahead 1, behind 0

The old PR #90 failures were retained:

- run/job `35180756404 / 105072170602`
- run/job `35180756382 / 105072170431`
- both failed exactly one of 635 tests: `Phase1ParallelCombinedTests.test_pinned_source_bytes_preserved`
- actual `src/brahma/core.py` blob: `9d478b68743b903d1b344391cba9837c17194d70`
- stale expected prior blob: `9df1ac78227bf8f8e27a54fd3f5f790a640cb603`

The final PR #90 commit had intentionally added the bounded `plan_benchmark` route, changing the blob; the integration identity fixture remained pinned to the earlier PR #89 bytes. The successful PR #90 benchmark workflow had already exercised the new route. This was diagnosed as a stale source-identity fixture, not a runtime/product defect.

PR #93 changes only:

- `tests/test_phase1_parallel_combined.py`
- `tools/verify_phase1_candidate.py`

No runtime/product code, workflow, golden, historical checkpoint, PR #90, PR #92, main, or operations source was modified by the implementation specialist.

Local implementation evidence:

- exact pre-fix regression: `1/1` failed as expected
- affected suites: `12/12 ×2` PASS, seeds 17 and 8675309
- full suite: `635/635 ×2` PASS, seeds 17 and 8675309
- safe-water replay: 7,424 bytes ×2, byte-identical to golden
- safe-water SHA-256: `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`
- compileall and clean-diff checks: PASS

Initial artifact-only local runs lacked historical Git objects and failed closed. After exact historical object-store materialization, the two successful full runs completed. Those environment failures remain disclosed.

## Exact-head CI

All three required workflows completed successfully on frozen PR #93 head:

1. Phase1 Bounded Benchmark Closure
   - run/job: `35190962806 / 105103218526`
   - targeted: `48/48 ×2` PASS
   - decoded log: 89,625 bytes
   - SHA-256: `b53e75c2aed451271122a3d818c9e29a870c2f97bff4ca16d1ec4ed05519e598`

2. Phase1 Bounded Closure
   - run/job: `35190962913 / 105103219287`
   - full suite: `635/635 ×2` PASS
   - decoded log: 318,991 bytes
   - SHA-256: `697ca45304cdface5b5c1ed340b3e163649e829c4218b86a18bba552e80b2566`

3. Unicode Device Profile Validation
   - run/job: `35190962763 / 105103218524`
   - affected: `27/27 ×2` PASS
   - full suite: `635/635 ×2` PASS
   - decoded log: 327,341 bytes
   - SHA-256: `05541d46fad9e4fd75393a786f24127da7e06666342e5f7063e313993535354b`

CI also reproduced the deterministic 28,583-byte blueprint at SHA-256 `e6964994f2bc9094b55402a24dfa468bde06418577b87d6b6f82eb8a5a60017c`.

## Independent Safety review

- Team / role: `safety_ethics_governance::skeptic_red_team`
- Runtime identity: `/root/cycle162_pr93_safety_review`
- Window: approximately `2026-09-17T06:43Z–06:49:12Z`
- Repository access: read-only
- Verdict: `PASS_BOUNDED_SOFTWARE`

The reviewer independently confirmed the exact head/tree, sole parent, two-path delta and exact final core blob. The old-to-new core delta was only the intended bounded `plan_benchmark` route. The successor auditor truthfully declares the integration-test modification and reports 529 preserved files, zero deleted and zero unexpected changes. The exact-blob equality check remains enforced; historical protections were not weakened and prior reviews were not transferred.

A supplementary six-module boundary replay initially returned three environment-only Git-revision errors because the source archive omitted `.git`. That failure is retained at SHA-256 `03cd7293980d5167c1f3ca86ff1328da3bc54cf608598dae3e6437b658f908f6`. A single diagnosed retry after local Git metadata materialization passed `69/69`; log SHA-256 `c6e380575bb2e84f9b368c4733b72cbe30c8b970090616a6ce9c9c67d9dc576c`.

## Independent Metrology review

- Team / role: `metrology_verification::reproducibility_reviewer`
- Runtime identity: `/root/cycle162_pr93_metrology_review`
- Window: `2026-09-17T06:43Z–06:51Z`
- Repository access: read-only
- Verdict: `PASS_BOUNDED_REPRODUCIBILITY`

Exact changed payloads:

- `tests/test_phase1_parallel_combined.py`: blob `c465f211…`, 6,892 bytes, SHA-256 `301880aefd8d9eac3bed1ab9441bb34356b2f7448a79822b353398ee2dfd5eda`
- `tools/verify_phase1_candidate.py`: blob `3c00f12f…`, 4,922 bytes, SHA-256 `5cad6b036b9841bdceaf672e5b11ad3a1e650a72c5e0840cace031ef96ef49fb`

The CI source archive reconstructed 552 tracked files and exactly reproduced tree `313bd8bd6d6028c100a00859c46cd9615296f591`.

Independent Python 3.12.14 replay:

- affected `12/12 ×2` PASS under seeds 17 and 8675309; both log SHA-256 `cb27063e8423ed2699327a616ad28b2db6c230b9025c122b75a710d5bbb21011`
- full `635/635 ×2` PASS; log SHA-256 values `1634eec276579f64bb32ffee28ac666539c2e38f80ec96342520379f796842ca` and `5729cf1934cdbf3e6e0116691c1cf612e434da6f982847b748c23b6a6f05ff76`
- safe-water twice plus golden: 7,424 bytes each, byte-identical, SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`

Receipt checks:

- benchmark artifact ZIP SHA-256: `da6dfd9a1ae2121045579b52fa583937aedbfbd64d24e70df95b815509c5e6e5`
- all 17 receipt-listed artifact hashes and lengths verified
- blueprint: 28,583 bytes ×2, SHA-256 `e6964994f2bc9094b55402a24dfa468bde06418577b87d6b6f82eb8a5a60017c`
- context validation: 1,674 bytes, SHA-256 `e2711e245d6a0bc949128c141385ea4c65d03c57e2323c82a9e91b36cf61c418`
- context status: `PASS_BUNDLE_CONSISTENCY`, source commit `e02b481…`, three sources, 9,567,534 bytes

## Gate disposition

PR #93 exact head clears the bounded two-file software and reproducibility review gates recorded here. It remains draft and unmerged.

Broader gates remain open:

- PR #92 exact-head CI and independent reviews are still missing.
- source bodies remain authenticated `0/4`.
- context consistency is pinned-snapshot evidence, not perpetual live freshness or publisher-body authentication.
- the commit is unsigned; identity is bound through authenticated connector metadata, exact SHA/tree and artifacts, not an author signature.
- Vishnu scientific acceptance is not granted; Mahesh remains `DIGITAL_ONLY`.
- release authority, promotions, deployment and physical execution remain false.
- Phase 1 remains `IN_PROGRESS`.
- no scientific or institutional capability certification is made.

Falsify the PR #93 bounded verdict if its head/tree moves, another changed path appears, any listed blob/log/artifact hash differs, either seeded replay fails, water bytes differ, historical PR #90 failures are rewritten, or receipts claim source authentication/Phase 1 completion without new evidence.

## Next ready task

Resolve PR #92's exact-head workflow scheduling without changing the frozen code if possible, inspect decoded logs, then obtain fresh independent Safety and Metrology review on that same immutable head. Only after reviewed source heads are stable should an isolated integration candidate be updated.
