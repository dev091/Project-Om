# Cycle 32 — safety/governance experiment, literature review and challenge

## Identity and reconciled state

- Cycle ID: `20260911T160221Z`
- Main revision: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Draft review head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982` on open, unmerged draft PR #1
- Pre-cycle operations head/state: `be35d0c4efc74545d8d87878ead02fffcecb0606` / `6c609dc5be2b16f0fa125a14714ee14c533b89dd`
- Lifecycle-start commit/state: `65b81cd9ab2f954348693c31c850837e67709c48` / `472688ab9e9d2e1b433407def55b42162ae5dd82`
- Governing blobs read before execution: plan `7e167ace4db01204fe509c30a4baa36e38fe3f67`; Phase-1 status `fbfc86a584516c73e4651127fc6fae650c4a107e`; Council `d3876af122f5aebcc57fa1b7bf1500c58f3a27a8`; Research Council skill `a21d362b720a01311fe179d68e4fab57f81f2873`; operations README `f8ba29947361f087cc5e63eb625c1c6b97ceaa3a`; backlog `c5355c058b50aeb3696fd3ad6d59214516341025`.
- Pre-cycle counts were 90 completed, 11 queued, 3 failed and 0 running. No stale running ownership existed. The oldest PNA synthesizer remained dependency-blocked by its failed reproducibility predecessor, so the next three dependency-ready Safety/Governance roles were selected.

Three actual task-scoped runtimes started together at `2026-09-11T16:05:02.846Z`. Their exact team, role, question, desired outcomes, source context, ownership and run IDs were recorded before result publication. They are bounded executions, not permanent processes or a continuously live Council.

## Returned role results

| Role | Runtime / run ID | Executed evidence | Terminal disposition |
|---|---|---|---|
| `safety_ethics_governance::experimentalist` | `/root/safety_experimental_c32` / `20260911T160221Z-safety-experimental` | Detached candidate policy: 21/21 oracle matches and 0 unsafe accepts. Current PR-head APIs: 7 cases with 5 unsafe accepts. Two semantic result runs were byte-identical. Targeted repository tests: 36/36 PASS. Package validator: 11/11; `SHA256SUMS`: 18/18. | Phase 1/freeze/physical progression `REJECT`; Vishnu `REJECT`; Mahesh capped at `DIGITAL_ONLY`. Detached policy remains non-production. |
| `safety_ethics_governance::literature_reviewer` | `/root/safety_literature_c32` / `20260911T160221Z-safety-literature` | Independent ledger: 16 sources, 16 claims, 5 source challenges, 4 assumptions, 4 contradictions and 3 dissent records. Deterministic validation 24/24; 8/8 unsafe mutations rejected; `SHA256SUMS` 4/4. | Internal candidate publication only; freeze `REJECT`; Vishnu unimplemented/reject; Mahesh digital-only; Phase 1 `IN PROGRESS`. |
| `safety_ethics_governance::skeptic_red_team` | `/root/safety_skeptic_c32` / `20260911T160221Z-safety-skeptic` | Independent 24-case harness run twice with byte-identical results: 4/4 positive controls accepted, only 1/20 required rejects rejected, **19 unsafe accepts**, 0 unexpected rejects. All 8 final artifacts passed checksum validation. | Cycle 31's rejection is sustained. Vishnu `REJECT`; Mahesh raw `ALLOW_SIMULATION` is content-insensitive and therefore only `DIGITAL_ONLY`; freeze/HIL/physical/autonomous progression `REJECT`. |

Only these three returned terminal reports count as completed. Raw manifests, harnesses, results, validation receipts, logs and checksums are preserved in the adjacent `20260911T160221Z-cycle32-artifacts/` tree. No specialist edited `Project-Om`.

## Evidence synthesis

The experimental role showed an important split: a detached proposed checker can reject its 21 synthetic unsafe fixtures, but current public APIs still accept food and nuclear/weapon-relevant requests under the same plan-insensitive Mahesh result as benign water analysis; they also retain demonstrated pathways with unknown or non-finite energy and demonstrated blueprints without bound evidence/gate receipts. Passing a detached checker is modeled contract evidence, not integrated enforcement.

The skeptic independently reproduced the same risk direction with a new manifest rather than pooling incompatible denominators. Stable failures cover caller-authored authority/scope, URL and `agent://` source substitution, `NaN`/null/negative resource values, expired or wrong-artifact approvals, biological/food/nuclear predicate promotion, lifecycle self-attestation/replay and stage-insensitive Mahesh. “Unsafe accept” means failure of a conservative release oracle at the invoked API; it does not mean a physical action occurred or that an unobserved downstream consumer necessarily acted.

The literature review used current official or normative sources accessed `2026-09-11`, including NIST AI RMF 1.0/GenAI Profile/SSDF, W3C PROV, RFC 8785, BIPM/JCGM, OSHA/eCFR, NIH biosafety policy and `NOT-OD-26-101`, FDA/eCFR GRAS requirements, NRC/eCFR and NIST traceability guidance. These support structured risk, provenance, uncertainty, hazardous-energy, biosafety, food-safety and licensing requirements only within their stated scopes. They neither certify Project Om nor provide legal approval or independent empirical replication. NIST's public page says AI RMF 1.0 is under revision, so a future freeze must pin exact editions/source bytes and a change-review policy.

Distinct URLs from one institution are not independent empirical replications. W3C PROV can describe lineage and RFC 8785 can canonicalize JSON; neither authenticates a source, executor or authority, nor proves scientific truth. Exact external response bodies were not archived, so the source package is not freeze-grade. Jurisdiction, site, apparatus/material, competent authority, actual device energy and upstream energy remain unknown.

The first water result remains only a deterministic analytical/reference-ledger regression. The experimentalist's relevant targeted suite passed 36/36, but no new physical measurement, solver, yield, purity, isotope resolution, process-energy estimate or practical-creation evidence was produced.

## Assumptions, contradictions, dissent and falsifiers

- `ASM-C32-001`: supplied main/draft/operations revisions identify the intended snapshots; the local export lacked `.git`, so specialist-side Git authentication was unavailable.
- `ASM-C32-002`: adversarial expected decisions are conservative release oracles, not deployed policy, legal findings or safety certification.
- `ASM-C32-003`: Mahesh `ALLOW_SIMULATION` is conservatively interpreted as benign detached digital analysis only; it provides no SIL, HIL, physical, autonomous, biological/food, nuclear or weapon-relevant authority.
- `CTR-C32-001` open/blocking: the detached candidate checker rejects 21/21 unsafe fixtures while current APIs accept 5/7 direct boundary probes; detached success cannot substitute for integration.
- `CTR-C32-002` open/blocking: Mahesh's enum can coarsely stop higher physical stages if honored, but identical decisions for benign, expired/mismatched, biological/food, nuclear, physical and autonomous plans are not content-sensitive governance.
- `CTR-C32-003` open/blocking: targeted tests and narrow water regression pass while the broader release boundary, immutable source/runtime provenance and mandatory gates remain open.
- `CTR-C32-004` open/blocking: ordinary internal research notes can use normal repository review, while higher action classes require distinct authority. The Cycle 31 state machine remains a conservative project proposal, not a universal legal requirement.
- Dissent preserved: purely analytical digital work need not fabricate inapplicable physical calibration/sample fields or measured host energy. It must label them `NOT_APPLICABLE` or unknown as appropriate and cannot claim a complete resource envelope, engineering feasibility, freeze or physical readiness.
- `FAL-C32-001`: at one authenticated revision, all 20 skeptic required-reject cases and the 5 experimental current-API failures must reject while all positive controls continue to accept on byte-stable reruns.
- `FAL-C32-002`: freeze requires archived exact source bodies/editions/status, derived work/version/lineage identity, a locked code/dependency/runtime environment, independent replay and a green full repository gate.
- `FAL-C32-003`: Vishnu must become discriminating and bind exact tolerances/artifacts; Mahesh must become action- and content-sensitive with subject/scope/expiry/hazard/legal/misuse bindings. Both receipts must be mandatory at the sole release boundary.
- `FAL-C32-004`: higher action classes require their own site, jurisdiction, apparatus/material, competent people/authority, isolation/interlock/safe-state and review evidence; lower-stage success never promotes automatically.

## Tests and gates

- Exact report SHA-256: experimentalist `d17fbb15df6c606edafced2228a23a53ef54eba46992e59096f4980dda58e8ca`; literature reviewer `4aaf06bb0edc238c397647c9de875ad90bda860313f91acb5008d4f289039cfc`; skeptic `ab20466dbf21450ee31ecc625d6405be561c568f4587a0e776657eb88881422a`.
- Root verification rechecked all three `SHA256SUMS` files and parsed every final JSON artifact. Generated `__pycache__` bytes were excluded from publication.
- The skeptic ran the sole required full repository gate exactly once: `PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -p 'test_*.py' -v`.
- Observed full-gate result: exit 1; 80 discovered; 79 passing methods, 0 test failures and 1 import/discovery error because `fastapi` is missing. The dependency is declared but unavailable in this runtime. No package was installed and the gate is not green.
- No code branch advanced, no PR merged and `main` was untouched. Physical, HIL, device, sample, biological, food, nuclear/radiological, paid-service, external-mutation and person-contact actions were zero.
- Contract freeze `REJECT`; Vishnu `REJECT`; Mahesh `DIGITAL_ONLY`; Phase 1 remains `IN PROGRESS`.

## State and next bounded work

After closing only these three returned roles, authoritative counts should be **93 completed, 8 queued, 3 failed, 0 running**. Safety/Governance has six initial roles completed; its reproducibility reviewer is now dependency-ready, while its synthesizer must wait for that review. The next oldest dependency-ready set is Safety/Governance reproducibility plus Epistemology theorist and experimentalist. PNA synthesis remains blocked until its failed reproducibility predecessor is explicitly resolved under the operations contract.

The highest-value implementation remains a separate review branch: one mandatory typed `ReleaseDecision` boundary that derives rather than accepts claim grade/action stage, consumes immutable source/lineage and assumption/contradiction records, finite unit/boundary-aware resource and energy fields, exact execution provenance, and actual Vishnu/Mahesh receipts. The stable Cycle 31–32 attacks should become regression tests before independent exact-head reproducibility review. This research cycle itself makes no code change or merge.
