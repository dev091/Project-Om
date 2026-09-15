# Cycle 113 — mapping v3 candidate, Safety rejection, and PR #41 root-contract rejection

- Cycle ID: `20260915T000503Z`
- Phase: Phase 1 remains `IN_PROGRESS`
- Scope: three bounded, non-overlapping task-scoped specialist runs; lead assistant owned preflight, lifecycle, dependency ordering, final state and checkpoint.
- Promotions: 0. Institutional mapping/authenticated source bodies remain `0/4`; raw source-body publication remains 0.

## Preflight and ownership

Current `main` was `9a6265a503dcaf2e56298927355859e9e8aa6b9c`; the six-month plan, Phase-1 status, council roster, research-council skill and operations contract were read from current refs. Current operations state and Cycle 112 were read from `om-research-operations`. Exact open heads were rechecked: PR1 `934fc019`, PR2 `5bdfbc6`, PR3 `d2800e7`, PR36 `afc98c7`, PR38 `fbb2e41`, PR40 `1125993`, PR41 `fa03b4d`. Branch-specific AGENTS came from PR29 `ad4f55c`, workbench skill from PR2, and integration plan from PR3. No stale running record or exclusive-ownership collision existed. All writes stayed in `dev091/Project-Om`; feature/review branches were distinct.

## Actual specialist runs

### scientific_computing::computational_scientist — mapping v3

Runtime `/root/cycle113_mapping_v3` produced draft PR #42, manifest-last head `e46a7f86bad39ebe968914556e2907361ea3ea3e`. Exact numeric typing closed C112-SAF-001 in the supplied matrix:

- focused `69/69 x2`
- retained Safety `17/17 x2`
- frozen Cycle-112 Safety `217/217 x2`
- repository gate `58/58 x2`
- unsafe accepts / false rejects / untyped errors / FD delta / classification drift: `0/0/0/0/0`

This was a bounded candidate only. Its declared 17-payload root was `543da67c278f975f6fc0a2c13c32b8ea75288d092dea5547dcf60eb91de4044a`.

### safety_ethics_governance::skeptic_red_team — exact PR #42

Runtime `/root/cycle113_mapping_v3_safety` authenticated the frozen head and replayed all supplied suites: `722/722` executions passed. Fresh `295 x2` checks had, per run, 3 expected accepts, 271 typed rejects, 0 unsafe accepts, 0 false rejects, 21 raw TypeErrors and FD delta 0; receipts were byte-identical.

Verdict: `REJECT_MANIFEST_ROOT_MISMATCH_AND_RAW_INPUT_PREHASH_TYPE_GAP`.

- `C113-SAF-001` CRITICAL: the declared root `543da67c...` recomputed to `b2cf4d19...` using the manifest's declared algorithm.
- `C113-SAF-002` HIGH: external raw inputs were not exact-`bytes` checked before length/hash/parser work; bytearray/memoryview probes reached SHA-256 in 6/6 cases before later rejection.

Evidence head: `54e0f2891def1e02b5a19ed6bd4e73697193b808`; 13/13 payloads plus manifest were read back exactly.

### metrology_verification::reproducibility_reviewer — exact PR #41

Runtime `/root/cycle113_pr41_repro` independently reproduced the documented original root (5/5 payloads, 1,277-byte preimage, `bf474cfb...`) and package root (7/7 payloads, 1,227-byte preimage, `51639a50...`) twice without drift. Supplied `6/6 x2` and full repository `147/147` passed.

Verdict: `REJECT_EXACT_ROOT_REPRODUCED_BUT_PARSER_AND_SELECTION_CONTRACT_UNBOUND`. Fresh 14-method checks x2 exposed four contract-contradicting accepts plus one raw UnicodeEncodeError per run: duplicate-key last-win parsing, unbound manifest/eligible-set selection (including unknown root keys/self-inclusion/extra payloads), and lone-surrogate handling. Evidence head: `a974d88e79d3aea2825d193cdf7e188939cb1747`.

## Gates and next dependency

Cycle 42 and all later rejected trust findings remain preserved; neither rejection is relabeled. Phase 1 remains `IN_PROGRESS`; Vishnu/freeze remain blocked or rejected and Mahesh remains `DIGITAL_ONLY`. Mapping Metrology review is blocked by the Safety rejection.

Next ready task: separately versioned mapping v4 that exact-`bytes` checks all four raw arguments before any length/hash/parser operation, preserves the fresh 295-case matrix plus a pre-hash spy requiring zero wrong-type hashing, and publishes a correctly recomputed manifest-last root. After a frozen exact head exists, run a fresh independent Safety review. Independently, PR #41 needs strict duplicate-key parsing, manifest-bound eligible-set selection and typed Unicode rejection before another root-contract review.
