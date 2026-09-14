# Cycle 112 — mapping v2 rejected; PR38 root contract documented

Cycle ID: `20260914T230400Z`  
Status: **COMPLETE_WITH_MAPPING_REJECTION**  
Phase 1: **IN_PROGRESS**

## Preflight and ownership

Current main, plan, Phase 1 status, 104-role council, research-council skill and operations contract were re-read. Operations started from `94cac37ea2d2bb191dc7a7ce44caef418cd3adca` / revision 281 with **215 completed, 87 failed, 13 queued, 0 running**. PR #1/#2/#3/#36/#38/#39 remained open, draft and unmerged with zero reviews. Actual branch instructions, workbench skill and integration plan were read from their current feature/integration heads. No stale running task or conflicting owner existed.

Three bounded specialist assignments used distinct ownership paths. Lead assistant owned dependency ordering, lifecycle, exact-head release and readback. The first Safety runtime was platform-filtered before tests/findings and is preserved as failed; one permitted narrow recovery completed.

## Source-mapping v2 candidate

Role/runtime: `scientific_computing::computational_scientist` / `/root/cycle112_mapping_v2`

Draft PR #40 exact frozen head `1125993aa5325835932ef1fd398b9b7355ebda88`, payload commit `ab1f10da616c41f5dd6d09fecf59707b42ef51b9`, manifest `80b9063a0b49d81ef0ea4ff7a0207f824c49a527`, root `70b5ce276b3afc9e7e684623aed0e0e3dcb4d49d4c1cb8eb7dd2b3dabb0c05bb`.

The candidate typed and bound `candidate_id` and `non_authority_notice`, type-checked stable identities before string/path operations, bounded integer tokens before conversion and typed recursion failures.

- focused **54/54 ×2**, retaining **40/40 ×2**
- Cycle 111 Safety regressions **17/17 ×2**
- repository gate **57/57 ×2**
- unsafe accepts / false rejects / untyped errors / FD delta / classification drift: **0/0/0/0/0**
- exact remote source/test/manifest readback

This local pass was a bounded candidate only and did not clear independent Safety.

## PR38 payload-root contract

Role/runtime: `ai_for_science::computational_scientist` / `/root/cycle112_pr38_root_contract`

Draft PR #41 exact head `fa03b4d4492d91a3536e1efdfe7813b15781a8fb`. It publishes versioned canonical selection, path ordering, fixed keys, compact JSON framing, UTF-8/LF rules and the historical zero-byte domain tag.

- original manifest blob `76c54a7b844e1e1d6fe3f8b7527cd5bf8621e988` byte-exact
- original payloads **5/5**
- canonical preimage **1,277 bytes**
- claimed/recomputed root `bf474cfb53d686fdd635291c92b22747dbb61c330ae89533e1ea0ae24a75b856` exact
- compile PASS; targeted **6/6 ×2**; unchanged full gate **147/147**
- publication **7/7 payloads plus manifest exact**; package root `51639a507a10d147b7d55d9a8a95dc9474192026fc1215fd552ccacd18dff31b`
- two development failures retained

This closes only the implementer-root documentation gap; no workbench semantics, authority, champion or gate changed. Independent review remains required before integration.

## Independent mapping Safety

Role/runtime: `safety_ethics_governance::skeptic_red_team` / initial `/root/cycle112_mapping_v2_safety`, recovery `/root/cycle112_mapping_v2_safety_recovery`

The initial runtime was platform-filtered: **0 tests, 0 findings**. Recovery authenticated exact PR40: **14/14 payloads plus manifest and root exact**. Supplied focused **54/54 ×2**, retained Safety **17/17 ×2**, and repository **57/57** passed.

Fresh **217 cases ×2** were byte-identical but rejected the candidate. Per run: **5 unsafe accepts, 0 false rejects, 0 untyped errors, 0 FD drift, 0 outcome drift**.

`C112-SAF-001` MEDIUM: whole-dictionary Python equality accepted non-canonical numeric JSON types: bool/float zeros for integer gate fields and `95.0` for retained cycle `95`. Verdict: `REJECT_NUMERIC_JSON_TYPE_CONFUSION`.

Evidence head `ff6f6fc1ddbf939240e2de52b78e382cd16ad388`; manifest `ac97259dbcb17ffe238f27fb265403dce170d348`; payload root `2fcd7f248b31d824936abc899176fb6ea7f1beff25a2304b43df113d84ed88ea`; **13/13 payloads plus manifest exact**.

## Gates and next work

- ledger: **218 completed, 88 failed, 13 queued, 0 running**
- Phase 1: **IN_PROGRESS**
- PR #40 mapping v2: **REJECTED**
- institutional mapping / first authentication / second authentication / authenticated bodies: **0/4**
- raw publication / promotions: **0/0**
- Cycle 95 and PR39 rejection: preserved
- Metrology: **BLOCKED**
- System Safety, Vishnu and freeze: **BLOCKED/REJECTED**
- Mahesh: **DIGITAL_ONLY**

Next: separately versioned mapping v3 must validate exact JSON numeric types for every gate and retained-failure field, replay the frozen 217-case matrix twice, and receive fresh exact-head Safety before Metrology. Separately, PR41 requires independent evidence-contract review before integration consideration.
