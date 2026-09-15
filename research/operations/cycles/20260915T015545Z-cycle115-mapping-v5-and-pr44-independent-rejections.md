# Cycle 115 — mapping v5 candidate and independent PR #44 rejections

- Cycle ID: `20260915T015545Z`
- Phase: Phase 1 remains `IN_PROGRESS`
- Actual work: one Computational Scientist implementation plus independent Safety and Reproducibility reviews on a separate frozen target. Lead assistant owned preflight, lifecycle, dependency order and checkpoint.
- Promotions: 0. Institutional mapping/authentication/acquisitions/bodies remain `0/4`; raw source publication remains 0.

## Preflight and ownership

Current `main` remained `9a6265a503dcaf2e56298927355859e9e8aa6b9c`; current operations head was `3ccd1e9622faa881864bb3242a08001ef5738315`, state revision 292, counts 224 completed/88 failed/13 queued and no running task. Required plan/status/council/skills/operations documents and Cycle 114 were read from current refs. PR1/2/3 remained draft at `934fc019`/`5bdfbc6`/`d2800e7` with zero reviews. PR43 was frozen at `f54852a`; PR44 at `a3c336e`. Branch-specific AGENTS, workbench skill and integration plan were read from PR29, PR2 and PR3. No stale run or ownership collision existed.

## scientific_computing::computational_scientist — mapping v5

Runtime `/root/cycle115_mapping_v5` published draft PR #45 at exact head `5be0fe515b4ef2a7be862602d7d3b5ff4685a28e`. Public `git_blob_sha1` and all audited raw boundaries now perform exact built-in-`bytes` validation before hashing or other work. Pre-hash attacks were 18/18 typed rejects with zero wrong-type hash calls.

All supplied and published regression matrices passed: focused 104/104 x2, retained 17/17 x2, frozen 217/217 x2, Cycle-113 295/295 x2, Cycle-114 252/252 x2 and repository 60/60 x2—`1,908/1,908` successful executions. Unsafe accepts, false rejects, untyped errors, FD, outcome and classification drift were all zero. Default-host missing-`fastapi` failures and diagnosed setup attempts were preserved; one supported exact-environment recovery passed.

Manifest-last evidence has 29 payloads, a 6,065-byte preimage and independently exact root `76c277aef41e85150c5830c42de9fac1e62be30d268b9bc0f2295a0fb92adaec`. This is candidate-only; exact-head independent Safety is still required before Metrology.

## safety_ethics_governance::skeptic_red_team — exact PR #44

Runtime `/root/cycle115_pr44_safety` authenticated the frozen target and independently reproduced both historical and package roots. Supplied v1 6/6 x2, v2 20/20 x2 and repository 147/147 passed.

Fresh 80 x2 receipts were byte-identical; per run 66 passed, 13 were unsafe accepts and one was an untyped error, with zero false rejects or FD delta. Verdict: `REJECT`.

- `C115-SAF-001` HIGH: nonfinite overflow accepted and huge integer leaked raw ValueError.
- `C115-SAF-002` HIGH: symlink, hardlink and parent aliases undermine the claimed immutable Git-path acquisition boundary.
- `C115-SAF-003` MEDIUM: portable-path controls and Windows aliases were accepted.
- `C115-SAF-004` MEDIUM: generic JSON depth and width were unbounded.

Evidence head `e4a44f009f2212fadab24aec603760d3895a023f` contains 20 payloads and manifest, root `7bc8bcff...`.

## metrology_verification::reproducibility_reviewer — exact PR #44

Runtime `/root/cycle115_pr44_repro` independently reproduced twice: historical 5/5 payloads, 1,277-byte preimage, `bf474cfb...`; package 7/7 payloads, 1,255-byte preimage, `1c9b4f3a...`. Shuffled-order and CLI receipts had zero drift. Supplied v1 6/6 x2, v2 20/20 x2 and repository 147/147 passed.

Fresh 24 x2 had, per run, five unexpected accepts and two untyped errors. Findings were huge/deep JSON raw exceptions, escaped lone-surrogate acceptance and crafted `str`-subclass path bypasses. Verdict: `REJECT_EXACT_ROOTS_REPRODUCED_BUT_TYPED_PARSER_BOUNDARY_INCOMPLETE`. Evidence head `52968a9f2b1f4bea428851b24175bdd3a8e2d3c2` contains 15/15 payloads, root `8a7f4f54...`.

## Gate state and next dependency

PR44's two independent rejections are preserved and not overridden by its green supplied suites. Phase 1, Vishnu and freeze remain unresolved; Mahesh remains `DIGITAL_ONLY`. No scientific or institutional capability was certified.

Next critical dependency: independent Safety review of immutable PR45. If it passes, independent Metrology may replay that exact head. Separately, root-contract v3 must enforce bounded strict numeric/depth/width JSON, exact built-in string/path types, portable immutable repository path acquisition and alias rejection before new independent reviews.
