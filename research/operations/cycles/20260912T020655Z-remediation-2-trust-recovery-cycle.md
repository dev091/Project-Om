# Cycle 43 — Remediation 2 repository trust recovery

**Cycle ID:** `20260912T020655Z`  
**Outcome:** one actual specialist execution completed; bounded code recovery published to draft PR #1; exact-head CI green; independent scientific review still pending.

## Actual execution

- `scientific_computing::computational_scientist`
- Runtime identity: `/root/c43_rem2_trust_recovery`
- Run: `20260912T020655Z-rem2-trust-recovery`
- Task: `phase1-remediation-2-recovery-1/scientific_computing::computational_scientist`

No command process or GitHub runner was counted as an independent agent. PR #2's Workbench runner was inspected but not executed.

## Result

- Replaced Cycle 42's rejected hardcoded trust maps with an immutable manifest/loader binding exact repository and operations revisions, paths, SHA-256 values and Git blob IDs.
- Caller authentication flags, unsupported/future run tuples, tampered bytes and `EXPLICITLY_UNAVAILABLE` source bodies cannot earn provenance `PASS`.
- Immutable harness: **55/55** expected dispositions; G **12/12 reject**, W **12/12 reject**, R **28/28 reject**, P **3/3 accept**; zero unsafe accepts/false rejects.
- Water benchmark remains byte-identical: SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`. Isotope `UNRESOLVED`; nuclide `NOT_EVALUATED`; device/physical execution false; minimum and upstream energy null.

## Publication and verification

- First candidate `745c056d76849ebbd7a77ffda0f52059b0fc328d` failed GitHub run `34668003250` because the test read an operations-only local staging path. Failure retained.
- Same lifecycle corrected the hidden dependency with two checked-in byte-source copies matching the durable operations artifacts exactly; authority stays pinned to operations commit `e6e3a4860f53f8d29a5a4c3afa83db7674598a7b`. No runtime fetch.
- Final draft PR #1 head: `8d99f1dbeea805234e55cead1e66442d73bac401`, published by non-forced fast-forward; no merge.
- Clean-tree affected **38/38 PASS**; local full **98/98 PASS**.
- Exact-head GitHub Research-99 Core CI run `34668760208`, job `103485943198`: compile PASS; **98/98 PASS**.
- Cycle evidence and corrected agent artifacts: operations commit `a1be54b99c6eeaa6c7f5a498bf452847a381bf24`.

## Current PR/review reconciliation

- Main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`, unchanged.
- PR #1: exact branch head `8d99f1d...`, open/draft/unmerged; zero submitted GitHub reviews.
- PR #2: exact branch head `c978898184b815655597715882f09d2bb0cb0c9c`, open/draft/unmerged; zero submitted reviews. Current `AGENTS.md`, Workbench skill and Workbench operations protocol were read from that branch.
- PR #3: exact integration head `07f011de76cc9a02f1cf7ab83142d7873863e5be`, open/draft/unmerged; zero submitted reviews. Its plan still pins old PR #1 head `8120f04...`, so integration refresh remains blocked pending review of the new source head.

## Gates and next work

- Vishnu / contract freeze: **REJECT_PENDING_INDEPENDENT_EXACT_HEAD_REVIEW**.
- Mahesh: **DIGITAL_ONLY**.
- Phase 1: **IN_PROGRESS**.
- Initial Council history remains **101 completed / 3 failed**. Expanded lifecycle ledger after this result: **106 completed / 5 failed / 2 queued / 0 running**; historical failures remain immutable.
- Next ready task: `phase1-remediation-2/safety_ethics_governance::skeptic_red_team` must independently challenge exact head `8d99f1d...`. Metrology replay remains queued behind that review. PR #2 independent Workbench/evaluator review is separately ready in the approved integration plan and must not be confused with this implementation's self-review.

Green software tests establish bounded fail-closed behavior and byte integrity only. They do not authenticate external scientific truth, resolve isotopes/nuclides, demonstrate matter creation, or clear Phase 1.
