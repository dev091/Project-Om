# Cycle 111 — PR38 reproducibility pass; source mapping candidate rejected

Cycle ID: `20260914T215606Z`  
Status: **COMPLETE_WITH_MAPPING_REJECTION**  
Phase 1: **IN_PROGRESS**

## Preflight and ownership

Current main, plan, Phase 1 status, 104-role council, research-council skill and operations contract were re-read. Operations started from `ad11ef07d6be881057644e154a2005123f4d8632` / revision 278 with **212 completed, 87 failed, 13 queued, 0 running**. PR #1/#2/#3/#36/#38 remained open, draft and unmerged with zero reviews. Actual branch instructions, workbench skill and integration plan were read from their current feature/integration heads. No stale running task or conflicting owner existed.

Three actual task-scoped specialists used distinct paths. Lead assistant owned dependency ordering, lifecycle and exact readback.

## PR #38 independent Reproducibility

Role/runtime: `ai_for_science::reproducibility_reviewer` / `/root/cycle111_pr38_repro`

The initial run was platform-filtered after exact reconstruction and before tests. One permitted narrow recovery completed against code `236a7579f7bafbc3c0a4fa89313c1b289fda78f0`.

Verdict: `PASS_BOUNDED_CODE_REPRODUCIBILITY_WITH_IMPLEMENTER_ROOT_DOCUMENTATION_GAP`.

- exact 106-file checkout/tree authenticated and clean
- compile PASS
- targeted **8/8 ×2**
- full repository gate **147/147 ×2** under default and benign locale/timezone/hash-seed variants
- fresh review-side assertions **5/5 PASS**: validation reuse before callback, worker mutation before child, stdout cap, stderr cap and timeout
- unexpected failures / outcome drift: **0/0**
- implementer payloads **5/5 exact**, but its claimed aggregate root lacks a published algorithm and cannot be independently recomputed
- Safety payloads **5/5** and documented root exact
- evidence head `a3457e8402ac02c3e0459b4b3850a6ac096a7f14`; manifest `d990d282dc7e1bf5ee084fd86ec73d9a026c2c06`; **6/6 payloads plus manifest exact**

PR #38 remained open/draft/unmerged at `fbb2e411…`, zero reviews. No gate/champion promotion occurred.

## Explicit source mapping candidate

Role/runtime: `scientific_computing::computational_scientist` / `/root/cycle111_source_mapping`

Candidate verdict: `PASS_BOUNDED_MAPPING_ONLY_CANDIDATE_PENDING_INDEPENDENT_EXACT_HEAD_REVIEW`.

- draft PR #39 exact head `3e0ce1393b3b181ed467a553ab20981e14bf3951`
- explicit repository-backed non-ordinal SB→SRC→canonical URL mapping candidate: **4/4**
- compile PASS; focused **40/40 ×2**; exact repository gate **54/54**
- manifest `bb8ad7998c437ead11914eff1e553c4e7040068b`; root `db043996678a160ef79c22283afb5bc8c1825accfa24f1ecfab56e95ce354d6f`
- initial incomplete-checkout run with **4 failures + 11 errors** retained as setup failure
- first/second authentication and bodies remained **0/4**; raw publication/promotions **0**

The candidate did not relabel Cycle 95 or authenticate body bytes.

## Independent mapping Safety

Role/runtime: `safety_ethics_governance::skeptic_red_team` / `/root/cycle111_source_mapping_safety`

Verdict: `REJECT_UNBOUND_DOCUMENT_IDENTITY_AND_UNTYPED_INPUT_ERRORS`.

Authentication of candidate, PR36 Safety/Metrology and Cycle110 rights inputs passed **52/52 payloads plus all four roots**. Supplied **40/40 ×2** and repository **54/54** also passed. Fresh **17 cases ×2** rejected the candidate:

- **4 unsafe accepts per run**
- **10 untyped errors per run**
- **0 false rejects**
- FD delta **0**
- `C111-SAF-001` HIGH: `candidate_id` and `non_authority_notice` drift/null accepted
- `C111-SAF-002` HIGH: nine wrong-type identifiers raise raw `TypeError`
- `C111-SAF-003` MEDIUM: 5000-digit integer raises raw `ValueError`

Evidence head `18f39c46c41f6e4fec9ccc8acd47cd9fc7730ddc`; manifest `0a966a8dae5c0b44d1d74e6ada26622849c05161`; root `1cbaef1d70ed06576243818fa53ea6ca5122ce273d5bcef4362baf11f5511e83`.

PR #39 remains rejected. Institutional mapping, first/second authentication, complete bindings and authenticated bodies remain **0/4**; raw publication/promotions **0**. Metrology is blocked.

## Ledger and next work

- ledger: **215 completed, 87 failed, 13 queued, 0 running**
- Phase 1: **IN_PROGRESS**
- PR #38: bounded Safety + Reproducibility pass, with implementer-root documentation gap
- PR #39 mapping: **REJECTED**
- Cycle 95: **REJECTED**
- source bodies: **0/4**
- System Safety, Vishnu and freeze: **BLOCKED/REJECTED**
- Mahesh: **DIGITAL_ONLY**
- promotions: **0**

Next: separately versioned PR39 remediation must bind candidate/document identity and type all identifier/large-integer failures, retain every historical regression, then receive fresh exact-head Safety before Metrology. Separately document PR38's payload-root algorithm before integration consideration.
