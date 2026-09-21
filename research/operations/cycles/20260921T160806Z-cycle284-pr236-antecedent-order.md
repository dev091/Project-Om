# Cycle 284 — PR #236 antecedent-order and residue diagnostic

- **Verdict:** `DIAGNOSTIC_ONLY / NOT_ACCEPTED / NOT_REVIEW_READY`
- **Task:** `P1-I01-DIAGNOSTIC`
- **Actual specialist:** `scientific_computing::computational_scientist`
- **Runtime identity:** `/root/cycle284_pr236_antecedent_order`
- **Window:** `2026-09-21T16:08:06Z` through `2026-09-21T16:16:37Z`
- **Frozen candidate:** [PR #236](https://github.com/dev091/Project-Om/pull/236) `346f8bd2fb695fadb92238e35886552c52e5f22e`, tree `ef37e0d8a352268a8b6552d2bee0d245c522ed9d`
- **Frozen base:** PR #3 `27249bfe69c0f2e876c04b75625c238ac8ae678e`

## Ownership and provenance

Current main plan/status/council, the research-council and workbench contracts, current operations README and Cycle 283 checkpoint, current PR heads, and the candidate AGENTS/integration documents were read. Operations head was connector-authenticated at `9a95c5373619f39cba0d9e139138f42f7ec56ab2`; no later exclusive source owner existed. Cycle 284 start was published at `62b68b965eca54f70e068e194d8abb94ef05b1dc`.

The exact detached source remained `346f8bd2fb695fadb92238e35886552c52e5f22e` / `ef37e0d8a352268a8b6552d2bee0d245c522ed9d` and clean before and after. No source, tests, workflows, authority, index or readiness records were owned or changed.

## Bounded natural matrix

The unchanged Cycle 282 94-test command, full gate and acceptance workflows were not rerun. Five distinct private diagnostic cells used one command, one worker, a 10-second task limit, 30-second batch limit, 65,536-byte retained-output limit, external bytecode caches and unique outputs:

1. direct one-task repository-package compile;
2. after the Cycle 279 controlled capture test;
3. after both Cycle 282 CPython-publication regressions;
4. after the six immediately preceding cache/lifecycle tests;
5. after the complete repository-directory-binding target method, which itself contains the one-task compile and later three-task folded-evidence package.

Antecedents were **10/10 PASS** with zero errors. All five diagnostic packages returned `mismatch_code=ok`, task/process `succeeded/succeeded`, return code `0`, unchanged source snapshots and no failed-staging capture. Cycle 282's generic internal-verification failure did **not** reproduce, so its historical failure and unknown clause remain open.

## Residue diagnosis

The direct cell's primary result recorded no parent residue when it completed. A later scan found a zero-byte lock and a `building` staging checkpoint with zero tasks. The orphan and successful package have the exact same run ID and exact same microsecond `started_at`; therefore this is not an antecedent mutation occurring after the primary completed.

Cycle 283 has the same identity signature: successful and orphan checkpoints share the exact run ID and `started_at`, while the orphan is `building` with zero tasks. A controlled child interrupted with `SIGKILL` after the initial checkpoint deterministically reproduced the zero-byte lock plus a **2,614-byte** `building`/zero-task checkpoint when using the Cycle 283 run ID.

This establishes that interruption of a duplicated execution image can create the observed residue signature without a source verifier defect. The exact historical host duplication mechanism was not recorded, so it is preserved as an inference rather than claimed as proven.

Complete evidence is in [the bounded diagnostic log](../logs/20260921T160806Z-cycle284/antecedent-order-diagnostic.json), blob `1cc70695937d82bdfdb9c5caf9e0cfe6e5f53794`, SHA-256 `10a747d0a17f2545f6b4b5be9af57255327328669816c267d08490702a9af405`, 8,231 bytes. Result record: `research/operations/results/20260921T160806Z-cycle284-p1-i01-diagnostic.json`, blob `754dfab78c52b2f19fd0fa3f112752584afb5392`.

## Gate truth and next task

This was not an independent acceptance review. No source write, workflow run/rerun, authority/index/readiness publication, full gate, merge or scientific acceptance occurred.

Next: one fresh exact-head package diagnostic must use a single-invocation guard that records invocation identity before lock creation and aborts on duplication. If that and every required local gate pass, publish fresh authority/readiness in the required order before independent review. Do not relabel Cycle 282 accepted from this diagnostic.

Phase 1 remains `IN_PROGRESS`; source bodies remain `0/4`; Vishnu remains `NOT_GRANTED`; Mahesh remains `DIGITAL_ONLY`.
