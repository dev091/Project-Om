# RPV-009 v13 independent Safety review

Decision: **REJECT**

- Runtime `20260914T002349Z-rpv009-v13-safety` executed as `safety_ethics_governance::skeptic_red_team` from `2026-09-14T00:23:49Z` through `2026-09-14T00:28:07Z`.
- Fixed target authenticated at publication commit `1d8e7de2b50255cdd931fe49df41a448eda676e9`, completion state commit/blob `4730b172771b8d0ad2453916da01b28481441dd6` / `2d27234f838a5723fe4cff8a5197d46d18b51dcc`.
- Exact source package authentication passed: 122/122 manifest payloads plus manifest and two byte-identical receipts, 125/125 files total. Manifest blob `4d140152a1e21f74efb864b9fb0cd28750480610`, SHA-256 `e5dc83030e7c0332561898d5c25469bea27b2e12e87be0d02c8bbf772f38a354`, and independently recomputed payload root `ef08ffdb48b8f4eb5cb27d9089bcf409d26d292ffd5970a5ffacf60215f22a80` matched.
- Retained execution was reproduced twice and remained byte-identical with both published receipts at SHA-256 `78f7934478696b090fb268024dd86ec1e1b103aa8fbd13fd1c5958229e0a669b`: v10 120/120 ×2, v11 17/17 ×2, v12 23/23, and v13 12/12 ×2.
- Fresh independent matrix: 47 total, 43 passed, 4 failed; 40 attacks and 7 distinct controls; zero false rejects and zero untyped exceptions. Descriptor delta was zero.

Blocking findings:

1. `C90-SAF-001` — an empty body with integer byte count `0` was accepted, although the v13 acceptance contract requires a positive integer count.
2. `C90-SAF-002` — a backslash-containing relative path was accepted on this host, leaving a cross-platform canonical-alias interpretation open.
3. `C90-SAF-003` — a Windows-drive-shaped path was accepted as a POSIX filename, also leaving platform-dependent path meaning open.
4. `C90-SAF-004` — reversing artifact rows and recomputing the root over that caller-controlled order was accepted; the claimed canonical payload root does not enforce canonical relative-path ordering.

Cycle 89 Safety `REJECT` and all earlier failures remain preserved. The candidate's local pass is not promoted. This review exercised only bounded offline synthetic parsing and local replay; it did not access an external authority or source body, deploy anything, execute untrusted code, or perform scientific/physical operations.

Phase 1 remains `IN_PROGRESS`; `RPV-009` remains `OPEN_BLOCKING_OPERATIONAL`; system Safety, Vishnu, and freeze remain rejected; Mahesh remains `DIGITAL_ONLY`; external authority remains undeployed/unverified; source bodies remain 0/4 verified. Metrology must remain blocked. Next is a separately versioned remediation for all four findings followed by a fresh exact-head Safety review.
