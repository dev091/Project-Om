# Cycle 272 P1-W01 independent metrology review — REJECT

## Lifecycle and scope

- Task: `P1-W01`
- Team/role: `metrology_verification::reproducibility_reviewer`
- Actual runtime identity: `/root/cycle272_pr234_metrology_review`
- Started: `2026-09-21T05:04:27Z`
- Ended: `2026-09-21T05:13:39Z`
- State: **COMPLETED / REJECTED**
- Scope: read-only exact-head reproduction and ordinary isolated local data-integrity fixtures. No source, PR, authority, allocation, nonce, ledger, receipt or anchor was changed; no remote write or nonce consumption occurred.

The two Cycle 271 reviewer invocations failed before execution and are not counted. This is the first executed independent review of the frozen target.

## Frozen target and provenance

- Draft PR [#234](https://github.com/dev091/Project-Om/pull/234) remained open, draft and unmerged at exact head `e319d4dec2c4b44d90aadf06c0b8f1b165055f4c`, tree `93f4d405def57911e67156bc29db4a5d3c556ba8`, base `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`.
- Exact CI: run `35560590290`, job `106212598051`.
- Artifact `10621384267`, `cycle271-exact-head-authenticated-workbench-evidence`: 44,488 bytes, 41 files, SHA-256 `b36f4040b981613b2f55c512fa3cf64887697e44ac287912132a650184961f4e`.
- Reserved operations head `77c79370d203fd26b781ff8c9cfa2944b3e76de9`; claim `1b4f1e1fcee7c375f5e9fa950f07df4749568f29`; receipt head `d65a6fc2732c5d7f09e6a91a6abcfbfa97fe5637`; anchor `d40abfba5f76855120fe92894cfa2e4f27718348`.
- Receipt path/blob/SHA-256: `research/operations/workbench/receipts/cycle271.json`, `750a8a9953c1bf5240d49ba57beeae01301bc5e2`, `dbc1608750245bb71639bedc79753aa018bb5abb835736e69fce9ed829156d8e`.
- Anchor path/blob: `research/operations/workbench/anchors/cycle271.json`, `16ef6c74d79aafe8b9fa7d26281d7e4ce7eaa1a4`.
- Repository-issued run identity `cycle271-a870d546ac3b6f7429e0ecdb`; nonce `a870d546ac3b6f7429e0ecdbb21f38496e96aae67641006d8ed7285619610fde`; receipt verification identity `30c898eb40414b2669722ec30c0f87aee3514f0407244df0cd3d89081e08fcac`.

Isolated source, receipt and anchor checkouts resolved the exact heads/trees and exact canonical GitHub origin. Pre/post porcelain status was empty for all three checkouts. Python bytecode was redirected to an external `PYTHONPYCACHEPREFIX`.

## Independent execution evidence

- Focused suite: **27/27 PASS**, zero skips, 13.689 s reported; log SHA-256 `560cd794306523dd7df785fdb42eae0ae77d67226caf8c2d7033070f0f8a768c`.
- Full suite: **161/161 PASS**, three authenticated-remote-only skips, 28.959 s reported; log SHA-256 `79b029ec500c37b030e520cb567f00cd0b3612fa7e13bb81f284fff39d27c786`.
- Confirmation full suite: **161/161 PASS**, the same three skips, 29.300 s; log SHA-256 `b184d0ff3f33ece1c4f8ed9bbaccfd74bc69cbb691360735df1f6481d92b4b05`.
- Artifact: ZIP integrity PASS; outer checksums **40/40**; protected inner checksums **15/15**; checksum-index identity matched.
- Artifact source/tree/run/job identities, focused/full logs, production output, receipt output and all captured clean statuses matched the frozen target.
- Independent local receipt verifier accepted the exact old → claim → receipt two-step ancestry and returned the expected verification identity. The immutable anchor bound the exact source, tree, CI, artifact, nonce, run, claim, receipt and ledger sequence/head.

## P1-W01 measurement review

The implementation materially closes the Cycle 266/267/269/270 failures:

- The exact repository allocation contains 8 development, 30 validation and 5 holdout cases. Allocation bytes and case identities are repository-bound, and consumed case-level validation history is read from the authenticated ledger.
- Candidate payload contains exactly `case_id` and `inputs`; reference values remain in the scoring process.
- Subprocess execution has a fixed 10 s timeout and 262,144-byte stdout/stderr limit. Candidate source, callable, configuration, nonempty imported dependency closure, interpreter and resolved runtime artifacts are bound.
- The measured example reports mean normalized absolute error `0.03320354028159828 → 0.004017475912318392`, relative reduction `0.8790045917318968`, wins `30`, regressions `0`, and sign-test p-value `9.313225746154785e-10`. The policy requires at least 1% reduction, zero per-case regressions and significance; it marks only `candidate_for_review`.
- `production_promotion_performed=false` and `scientific_capability_certified=false`. This bounded public ODE example is not scientific or institutional capability certification.
- Ledger sequence `3 → 4`, parent/head continuity, canonical origin, authenticated ancestry, repository-issued one-use identity, receipt lineage and immutable anchor all verified for the exact run.

## Validation matrix and blocker

The required matrix plus exact-type coverage exercised **23** cases. Expected disposition was met for **22/23**; false accepts **1**, false rejects **0**. No-remote and Cycle 270 pretty-evidence behavior were reproduced only with local fixtures.

All named required invalid cases rejected and all required valid cases accepted. However, an additional exact-field-type case found a consequential false accept: a semantic evidence record with JSON `true` in integer-only `ledger_sequence` was accepted. In `src/council/operations_receipt.py::_semantic_record`, `isinstance(True, int)` evaluates true; the current special-case enforces exact type only when the required kind is `bool`, not when it is `int`.

That means the stated exact-field/type boundary is not exact and the review acceptance rule requiring zero false accepts is not met. Green CI and genuine receipt/anchor evidence cannot override this result.

## Verdict and next gate

**REJECT.** PR #234 stays frozen, draft and unmerged; its useful artifact and receipt/anchor evidence remain valid evidence of the executed candidate, not acceptance.

Next ready task: create a fresh PR2-based successor that applies exact primitive type checks (at minimum rejects booleans for integer fields), adds the regression for every semantic integer schema field, and issues a fresh repository-backed run/nonce/claim/receipt/anchor before a new independent review. Do not reuse the consumed Cycle 271 nonce or relabel this review.

Cycle 265 source/run trust acceptance is unchanged. P1-W01 and Phase 1 remain **IN_PROGRESS**; source bodies remain `0/4`, Vishnu `NOT_GRANTED`, Mahesh `DIGITAL_ONLY`.
