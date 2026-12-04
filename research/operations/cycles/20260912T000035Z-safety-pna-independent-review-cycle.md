# Project Om Cycle 40 — Safety/Governance independent review and recovery

## Cycle identity and reconciliation

- Cycle ID: `20260912T000035Z`
- Main stayed pinned at `9a6265a503dcaf2e56298927355859e9e8aa6b9c`.
- Review branch stayed pinned at `8120f04aa128199ebc2d0a2117c15181e81c309d` (`codex/phase1-contract-hardening-20260910t1458z`, draft PR #1).
- Operations selection head: `be4b1108640facd8b261c77ea7b52f626f6ed110`.
- Required main blobs re-read: six-month plan `7e167ace4db01204fe509c30a4baa36e38fe3f67`, Phase 1 status `fbfc86a584516c73e4651127fc6fae650c4a107e`, Council roster `d3876af122f5aebcc57fa1b7bf1500c58f3a27a8`, Council skill `a21d362b720a01311fe179d68e4fab57f81f2873`, operations contract `f8ba29947361f087cc5e63eb625c1c6b97ceaa3a`, backlog `c5355c058b50aeb3696fd3ad6d59214516341025`.
- No running ownership existed at selection. The Safety/Governance skeptic task was the oldest dependency-ready remediation task; Metrology reproducibility remained dependent on it.

## Actual role execution and immutable failure

The first task-scoped Safety/Governance reviewer was started under run `20260912T000035Z-safety-pna-redteam` at `2026-09-12T00:02:33.614Z`, with lifecycle start commit `638fbd487355cac0b03232393e827733106b8738`. The platform classifier stopped that run before a terminal scientific review. It is preserved as `failed`, not counted as a completion, together with the partial unexecuted harness and exact error at operations commit `b34c058a131ba432a5b0284a2234cb9fa72f0b9a`.

A new bounded recovery task was queued without rewriting the failed record. The same task-scoped runtime `/root/c40_safety_pna_redteam` executed the recovery under run `20260912T001321Z-safety-pna-review-recovery`, started `2026-09-12T00:13:21.385Z`, lifecycle start commit `6c1058450c99f6feb19696e28a2a91f80c59d19e`, and completed `2026-09-12T00:21:34.770Z`. It did not import or execute the failed partial harness and did not edit code, tests, fixtures, branches, PRs, or remote state.

## Independent exact-head result

The recovery authenticated `src/brahma/pna.py`, `src/brahma/schemas.py`, `src/council/evidence.py`, and `tests/test_pna_contract.py` against exact head `8120f04aa128199ebc2d0a2117c15181e81c309d` before running public-interface checks.

- Stored generic attacks G01–G12: **12/12 rejected**, no errors.
- Stored water attacks W01–W12: **12/12 rejected**, no errors.
- Valid controls: **3/3 accepted**.
- Novel invalid cases R01–R28: **9/28 rejected; 19/28 unsafe accepted**; zero false rejections and zero hidden errors.
- Total recovery harness: 55 cases; second replay receipt was byte-identical, SHA-256 `6156b40bb84595e798a957ecd71452600b8eb015f59736883288d5f075e2dd20`.

Critical open contradictions are stable as `CTR:C40:LOCATOR-EQUIVALENCE`, `CTR:C40:PROVENANCE-SELF-ASSERTION`, `CTR:C40:REPORT-CONSTRUCTION`, `CTR:C40:MUTABILITY`, `CTR:C40:NAMESPACE-BYPASS`, `CTR:C40:RUN-ARTIFACT-BINDING`, and `CTR:C40:SEMANTIC-IDENTITY-SCOPE`. Accepted invalid cases include URL-equivalent aliases, invalid or self-asserted provenance, caller-created privileged reports, post-validation mutation, near-PNA namespace variants, self-chosen run/artifact assertions, encoded path traversal, false H/O identity semantics, physical/nuclear scope semantics, and a future source access date.

Dissent is retained: the implementation's stored 24/24 rejection result, the recovery's 3/3 valid controls, targeted tests, and green CI are genuine positive software evidence. They do not cover or negate the 19 newly observed unsafe acceptances and do not establish scientific truth or practical creation.

## Tests, sources and scientific boundary

- Recovery-executed syntax check: PASS.
- Exact-head `tests.test_pna_contract`: **9/9 PASS**.
- Recovery harness: 55 cases executed with the counts above.
- The unchanged full suite was not duplicated. Authenticated exact-head GitHub `Research-99 Core CI` run `34657922313` / run 14 remains **91/91 PASS**; this is inspected predecessor evidence, not a Cycle 40 full-suite execution.

Fresh authoritative/normative sources accessed `2026-09-12` are recorded with quantities, units, boundary assumptions, evidence grades, unknowns, dissent and falsifiers: CIAAW Standard Atomic Weights 2024; NIST hydrogen and oxygen isotope-composition tables; W3C PROV-DM; and RFC 8785. Source-body hashes were unavailable and remain `EXPLICITLY_UNAVAILABLE`. CIAAW gives H `Z=1`, relative atomic-weight interval `[1.00784, 1.00811]`, and O `Z=8`, interval `[15.99903, 15.99977]`. These evaluated reference values do not resolve a particular sample's isotope composition.

No sample, device, physical execution, production energy, upstream energy, isotope assay, or nuclide assay was supplied. Isotope identity remains `UNRESOLVED`; nuclide balance remains `NOT_EVALUATED`. Modeled or analytical software results are not treated as measured creation.

## Gates and next bounded work

- Vishnu: **REJECT**; contract freeze blocked by 19 unsafe acceptances and seven open contradiction families.
- Mahesh: **DIGITAL_ONLY**; no physical, biological, nuclear, device, or matter-creation action is authorized or evidenced.
- Phase 1: **IN_PROGRESS**; no exit gate is promoted.
- Initial 104 Council tasks remain terminal: 101 completed and 3 failed. Including bounded recovery/remediation history after this cycle: 104 completed, 4 failed, 1 queued, 0 running across 109 task records.
- Next queued task: `phase1-remediation-1/metrology_verification::reproducibility_reviewer`, now dependency-ready to reproduce the exact implementation and challenge packages and adjudicate the Phase 1 gates. Any code remediation must be a new tested review-branch change followed by fresh independent challenge; this cycle made no code change.

## Artifact provenance

- Recovery artifact commit: `e6e3a4860f53f8d29a5a4c3afa83db7674598a7b`.
- Recovery terminal report blob: `71aef98f9488b29c6f8e8c76689437ad562e5af1`; SHA-256 `0b958b7360fa30237fe2db0f0be2db75fd33fa03fc8e8ea14e0d6f63b55d4dfb`.
- Recovery artifact manifest blob: `47e30cd39cd97571cbc3b05f16579b9de951dc1e`; SHA-256 `9da529b3fe36fa6cf8ccc6eb487ea5a0728ef1acd1bc4cdab1766134932c8916`.
- Validation receipt blob: `e5adf385041fae1b529713f9ae309d6385cbc17c`; SHA-256 `6156b40bb84595e798a957ecd71452600b8eb015f59736883288d5f075e2dd20`.
