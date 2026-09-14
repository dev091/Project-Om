# Cycle 110 — workbench global-CAS candidate; bounded Safety conformance; source-body rights readiness

Cycle ID: `20260914T205628Z`  
Status: **COMPLETE_WITH_REVIEW_COVERAGE_AND_SOURCE_AUTHENTICATION_BLOCKERS**  
Phase 1: **IN_PROGRESS**

## Preflight and ownership

Current main, the six-month plan, Phase 1 status, 104-role council and research-council skill were re-read. Operations began from `b7e3f42a1c007d646df4042cd94cf42360042a82` / state revision 275 with **209 completed, 87 failed, 13 queued, 0 running**. PR #1, #2 and #3 remained open/draft/unmerged at `934fc019…`, `5bdfbc6…`, and `d2800e79…`, with zero reviews. Branch-specific instructions were read from their actual feature/integration heads. PR #36 and #37 remained open/draft/unmerged. No stale or conflicting owner existed.

Three actual task-scoped specialist assignments used non-overlapping branches and artifact paths. The lead assistant owned lifecycle, dependency ordering and exact remote readback.

## 1. Workbench v2 recovery

Role/runtime: `ai_for_science::computational_scientist` / `/root/cycle110_workbench_v2`

Verdict: `PASS_BOUNDED_CANDIDATE_REQUIRES_INDEPENDENT_REVIEW`.

- frozen code: `236a7579f7bafbc3c0a4fa89313c1b289fda78f0`; tree `d44e1a57ee636a13e3743e604af60e1a96c0f350`
- draft PR #38 manifest-last head: `fbb2e4119f2efa069f09b877cea67347dc172697`; open/draft/unmerged; zero reviews
- compile PASS; targeted **8/8**; full repository gate **147/147**
- clean-checkout global CAS: exactly **1 accepted / 1 typed rejection**
- changed worker and imported module: rejected before spawn; marker/output **0**
- evidence **5/5 payloads plus manifest exact**; manifest `76c54a7b844e1e1d6fe3f8b7527cd5bf8621e988`; root `bf474cfb53d686fdd635291c92b22747dbb61c330ae89533e1ea0ae24a75b856`

One reconstruction-only gate failure from two absent local Git objects was preserved. Exact-ID object recovery was followed by the unchanged exact-head 147/147 pass. No production authority was consumed.

## 2. Independent workbench Safety conformance

Role/runtime: `safety_ethics_governance::skeptic_red_team` / `/root/cycle110_workbench_v2_safety`

The initial assignment was platform-filtered before execution. One permitted narrower defensive-conformance recovery completed against fixed code `236a7579…`.

Verdict: `PASS_BOUNDED_SUPPLIED_CONFORMANCE_WITH_TEST_COVERAGE_GAPS`.

- authentication: **95/95** reconstructed Git blobs; **12/12** relevant identities; execution rows Git/SHA-256/size **8/8 each**
- targeted **8/8 ×2**; compile PASS; full suite **147/147**
- CAS **1 success / 1 typed LeaseConflictError**
- changed worker/import: typed rejection before subprocess; marker/output absent
- validation reuse rejected
- unexpected accepts / false rejects / untyped errors / observed FD growth: **0/0/0/0**
- evidence head `272d97d3583395ccc4968bc122b3876827875ad2`; manifest `e7934353576ea1b79464a0fb8646964190f2388c`; **6/6 remote blobs exact**

Coverage gaps remain: the 8-test targeted suite lacks a direct application callback-marker assertion for validation-reuse precheck and direct `isolated_validation.py` overflow/timeout cases. The broader suite covers established limits. Independent Reproducibility review remains required before acceptance.

## 3. Source-body rights and authentication readiness

Role/runtime: `epistemology_frontier::literature_reviewer` / `/root/cycle110_source_body_rights`

Verdict: `PASS_BOUNDED_RIGHTS_READINESS_FAIL_CLOSED_NO_AUTHENTICATED_BODY`.

Official NIST evidence accessed 2026-09-14 UTC separated acquisition, authentication and republication:

- `SRC-WAT-001/002/003` are SRD 69 pages with copyright/all-rights-reserved terms; full-body private retention/republication remains **WITHHOLD_PENDING_EXPLICIT_PERMISSION**.
- `SRC-WAT-007` rights subblocker is resolved from NIST technical-series policy plus official evidence that sole author Frederick Rossini worked at NBS in 1931; citation and NIST courtesy notice remain required.
- reviewed PR #36 authority index still has **0 shared-key mappings, 0 independent second paths, 0 permission records**.
- current runtime did not provide end-to-end publisher certificate/header/raw-byte receipts; a DOI through the same inspection boundary is not an independent path.

Compile passed; **17/17 ×3 = 51/51**; retained **4/4** fixtures failed closed; unsafe accepts/errors **0/0**. Evidence head `4ca6c442cde4464de7a72fc4677253627b9d5643`; manifest `8dfa2338bed73d9850f4bfd386d67706bfe2de12`; **8/8 payloads plus manifest**, remote blob/byte readback **18/18**.

## Gate and ledger disposition

- ledger: **212 completed, 87 failed, 13 queued, 0 running**
- PR #38: bounded candidate plus bounded Safety conformance; independent Reproducibility pending
- source-body rights: one of four rights subblockers materially resolved
- SB→SRC mappings / first publisher authentication / independent second authentication / complete bindings / authenticated bodies: **0/4**
- raw-body publication: **0**
- Phase 1: **IN_PROGRESS**
- RPV-009, global Safety, Vishnu and freeze: **BLOCKED/REJECTED**
- Mahesh: **DIGITAL_ONLY**
- promotions: **0**

## Next ready work

1. Independently replay exact PR #38 candidate and Safety evidence, including direct callback-marker and isolated-validation limit cases.
2. Obtain explicit NIST permission for the three SRD bodies and publish reviewed immutable SB→SRC shared-key records.
3. Acquire each permitted source twice through genuinely independent publisher-authenticating paths with complete URL/status/header/certificate/body/hash/media bindings; only then begin body Safety/Metrology review.
