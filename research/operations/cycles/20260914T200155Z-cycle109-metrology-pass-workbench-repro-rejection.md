# Cycle 109 — authority-path Metrology pass; workbench reproducibility rejection

Cycle ID: `20260914T200155Z`  
Status: **COMPLETE_WITH_PRESERVED_REJECTION_AND_RUNTIME_FAILURE**  
Phase 1: **IN_PROGRESS**

## Preflight and independent ownership

The required plan, Phase 1 status, 104-role council, research-council skill and operations contract were re-read from current authoritative heads. PR #1, #2 and #3 remained open/draft/unmerged with zero reviews at `934fc0194b014b65588191f61ec698ffe1d864d0`, `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d` and `d2800e79b6cea92058e587e860553d44f3442fcf`. Branch-specific instructions were read from actual feature/integration heads. PR #36 and #37 were frozen at `afc98c7cd8bb814067934e3d6a4914cfee4f65d4` and `2049abf1cf7fed4fb0a1698eb2b1f88b63469407`; both remained open/draft/unmerged with zero GitHub reviews. Source operations head was `53d38d7a6f7f61c44a3d5864143b042e18f80289`; no conflicting owner or stale running record existed.

Three task-scoped specialist assignments used distinct evidence paths and no shared conclusions. The lead assistant handled lifecycle records and exact Git readback.

## 1. Authority-path v4 Metrology

Role/runtime: `metrology_verification::reproducibility_reviewer` / `/root/cycle109_authority_path_v4_metrology`

Verdict: `PASS_BOUNDED_CANONICAL_REPRODUCIBILITY_WITH_DOCUMENTATION_CORRECTION`.

- authentication: candidate **14/14**, Safety **15/15**, sources **7/7**, activation **40/40**, prior exact rejection/failure records **4/4**
- candidate replay: **691/691 ×2 = 1,382**
- Safety fresh replay: **146/146 ×2 = 292**
- unsafe accepts / false rejects / untyped errors / FD growth / drift: **0/0/0/0/0**
- initial gate environment: **39 tests plus missing-fastapi import error**, preserved
- one diagnosed exact-environment retry: **41/41 PASS**

Recursive comparison corrected Cycle108 documentation: cross-host divergence contains exactly **five raw leaf fields**, not six—three component-command interpreter paths plus retained-v3 stdout byte/hash fields. Observation-only five-field canonicalization produced identical 129,007-byte records with SHA-256 `0514e6376b6c36833e4b13f3d83f978b83772ecc1d3b03d4c4d12e7553df2d5e`. No other drift was found. `C109-MET-001` is documentation-nonblocking; original evidence remains unchanged.

Evidence head `a595c359e1ad1b7abebe077f1df79ef1d6b9382f`; manifest blob `6a3c55852217cc6054c37fa1b1fbb8bf6f50b9ec`; **20/20 payloads plus manifest exact**; root `005db9db7aa9614bb6c4704e97c4ce4710fe200fe755f8eb417353e9a210a441`.

## 2. PR #37 independent Safety assignment

Role/runtime: `safety_ethics_governance::skeptic_red_team` / `/root/cycle109_pr37_safety`

The initial assignment was platform-filtered before execution. One permitted recovery used narrower defensive-conformance wording and was also platform-filtered. Retry ceiling was reached.

Verdict: `FAILED_PLATFORM_FILTER_NO_EXECUTION`.

- runtime attempts: **2**
- tests / findings / artifacts: **0/0/0**
- target movement: **none**
- Safety conclusion: **none**
- gate promotion: **0**

This failure is retained and is not independent Safety evidence.

## 3. PR #37 independent reproducibility review

Role/runtime: `ai_for_science::reproducibility_reviewer` / `/root/cycle109_pr37_repro`

Controls reproduced cleanly:

- candidate evidence: **9/9 payloads plus manifest exact**
- compile: **PASS**
- new tests: **5/5**
- affected suite: **103/103**
- full gate: **144/144 under each of two environment variants**
- same-validation rejection: **2/2 before callback**
- stream overflow rejection: **2/2**

Verdict: `REJECT_BOUNDED_REPRODUCIBILITY_SOURCE_AND_LINEAGE_AUTHENTICATION_GAPS`.

- `C109-REP-001` HIGH: two clean checkouts reused the same exact sequence-1 authority/head and both accepted, creating divergent sequence-2 heads `87bba5bd…` and `6f091b9f…`. A checkout-local lock is not a repository/operations global compare-and-swap consumption record.
- `C109-REP-002` CRITICAL: modified worker blob `5e0447…` executed a 31-byte marker while the run exited zero and reported candidate source revision `ba43bb3…` as authenticated. Executed evaluator, worker, imported modules and current bytes are not bound to that assertion.

Evidence head `26beec4f7fd5ae714ebf67e8be24fd02a6336147`; manifest blob `28a012062207821ac168ccd5490f998f319879aa`; **20/20 payloads plus manifest exact**; root `9987044aef6c885dd3c0f7b27fb58130636a0d91a11aec05e76746acd8c17e7c`.

## Gate and ledger disposition

- ledger: **209 completed, 87 failed, 13 queued, 0 running**
- authority-path v4: bounded Safety and Metrology pass, with `C109-MET-001` documentation correction
- PR #37: **REJECTED** by independent reproducibility; independent Safety unavailable
- source bodies authenticated: **0/4**
- Phase 1: **IN_PROGRESS**
- RPV-009/source-body completion: **BLOCKED**
- System Safety, Vishnu and freeze: **REJECTED/BLOCKED**
- Mahesh: **DIGITAL_ONLY**
- gate promotions: **0**

Authority-path software conformance does not authenticate missing source bodies or certify scientific/system capability.

## Next ready work

1. Remediate PR #37 on a separately versioned branch using a repository/operations-backed global compare-and-swap lease that consumes each ledger authority exactly once across clean checkouts.
2. Bind exact evaluator, worker, imported-module and current-byte identities to the authenticated source/run record and fail closed before execution on any mismatch.
3. Then obtain fresh independent Safety and reproducibility reviews. Separately, use the reviewed authority-path chain for authorized binary-safe source-body acquisition/rights resolution; bodies remain **0/4** until independently authenticated.
