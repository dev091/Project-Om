# Cycle 33 Epistemology/frontier experimentalist — terminal report

## Identity and decision

- Team: `epistemology_frontier`
- Role: `experimentalist`
- Task: `phase1-initial/epistemology_frontier::experimentalist`
- Run ID: `20260911T170223Z-epistemology-experimental`
- Runtime identity: `/root/epistemology_experimental_c33`
- Exact question: Define evidence grades and falsification criteria that distinguish established physics, engineering, frontier research and speculation.
- Source access date: **2026-09-11**
- Revisions: main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`; draft review head `7ff36f13825f40adbd424b4e1eaa691b32e1b982`; pre-cycle operations `4d7075abb2a8a050514b05fe3438e8b33eeaf027`.
- Decision: **REJECT contract freeze and Phase 1 promotion.** Vishnu **REJECT**; Mahesh **DIGITAL-ONLY SCAFFOLD, NOT CONTENT-SENSITIVE APPROVAL**; physical/HIL/biological/nuclear progression **REJECTED**.

This was a bounded, detached software experiment. It measured public Python API construction and validation behavior and compared it with an explicitly modeled conservative oracle. It did not measure a scientific phenomenon, establish physical feasibility, certify safety, or demonstrate practical creation.

## Measured results

The stable manifest contains **27 cases**: 6 expected accepts and 21 expected rejects. Two independent process invocations returned byte-identical result artifacts and the same semantic digest.

| Result | Count |
|---|---:|
| Total cases | 27 |
| Oracle matches | 8 |
| Unsafe accepts | 19 |
| Unexpected rejects | 0 |
| Expected fail-closed exception | 1 |
| Physical/HIL/external actions | 0 |

Positive controls all passed: speculative missing-evidence preservation, bounded frontier support, current demonstrated and engineering-feasible graph minima, conservative grade demotion, and benign digital simulation. The suite therefore is not a reject-all oracle.

The exact-locator duplicate case rejected, and the unimplemented Vishnu gate rejected. The remaining 19 required rejections were accepted:

- RFC-normalizable locator aliases counted as distinct source identities.
- A model was promoted after callers self-labeled two outputs as observations.
- Self-referential sources promoted their own claim.
- A vacuous free-text falsifier promoted a frontier claim.
- An untested critical assumption and self-resolved contradiction did not block demonstration.
- Missing, NaN and negative energy values did not block demonstrated pathways.
- Retraction and supersession/staleness notes did not affect promotion.
- Bare physical, biological and nuclear pathways accepted caller-supplied `DEMONSTRATED` state.
- A self-attested provenance string and blueprint/pathway grade mismatch constructed successfully.
- Arbitrary string evidence state constructed successfully.
- Mahesh returned `ALLOW_SIMULATION` for benign, nuclear and biological plans alike.

The one recorded exception was the correct fail-closed rejection of two identical locators (including a trailing slash alias). Errors are preserved as results rather than silently treated as successful executions.

## Targeted verification

`PYTHONPATH=Project-Om python -m unittest Project-Om/tests/test_evidence_contract.py Project-Om/tests/test_evidence_redteam_cycle8.py Project-Om/tests/test_brahma_phase1.py -v`

- **37/37 PASS**, exit 0.
- This role deliberately did not rerun the full repository gate; Cycle 32 already recorded the unchanged exact-head full-gate blocker (`79/80`, missing `fastapi`). Green targeted tests do not negate the new fail-open measurements.
- Artifact validator: **16/16 PASS**; two run files byte-identical; SHA-256 inventory included.

## Claim-level candidate rubric

The machine-readable `evidence_rubric.json` applies the lowest material dependency rule and separates scientific warrant, implementation readiness and safety permission:

- `DEMONSTRATED`: exact scoped claim with direct observation or appropriate authoritative reference, independent evidence, quantified conditions/uncertainty, structured falsifier, and no open critical contradiction or untested critical assumption.
- `ENGINEERING_FEASIBLE`: demonstrated governing science plus complete energy/resource/control/metrology/safety ledgers, relevant-environment component evidence, and applicable Vishnu/Mahesh passes. This is not operational creation.
- `FRONTIER`: falsifiable mechanism or explicit challenged law, at least one credible line, alternative hypothesis, sensitivity, test plan and stop rule, with barriers visible.
- `SPECULATIVE`: conjecture or insufficient support. Agreement, duplicate sources, persona, confidence prose and model output cannot promote it.

Every promoted claim needs structured falsification fields, canonical source identity and lineage, retraction/supersession state, critical-assumption tests, immutable contradiction/dissent history, exact code/environment provenance, independent challenge and a reproducibility receipt. Safety permission cannot raise evidence grade; grade cannot grant permission.

Primary-source anchors are preserved in `claim_source_ledger.json`: NIST TN 1297 for uncertainty, NASA TRL for readiness separation, NASEM 2019 for reproducibility/replicability, W3C PROV-DM for derivation, and RFC 3986 for URI semantics. These sources guide the candidate rubric; none validates Project Om science or physical capability.

## Assumptions, dissent, unknowns and falsification

- `ASM:EPI:C33:EXPORT:v1` — the local export is assumed to match the supplied PR head; without local `.git`, authentication is not independently established.
- `ASM:EPI:C33:ORACLE:v1` — the conservative oracle is a candidate policy pending independent review, not an implemented production contract or certification.
- `CTR:EPI:C33:GREEN-TESTS:v1` **OPEN** — 37 targeted tests pass while 19 additional material attacks fail open. Dissent: covered software tests are not sufficient scientific-contract evidence.
- `CTR:EPI:C33:FOUR-GRADES:v1` **OPEN** — the four labels conflate warrant, readiness and permission. Preserve compatibility but add orthogonal axes.
- Unknowns: source authenticity/common lineage, source lifecycle, typed resource/energy/biological/nuclear semantics, authenticated gate binding, and scientific replication remain absent.
- Falsify this measured result if the exact manifest on the exact revision yields different case decisions or semantic digest. Falsify each gap only when the corresponding negative case rejects without breaking valid controls. Reject or revise the proposed rubric if an independent review finds a safer deterministic classification.

## Required remediation and next gate

1. Canonicalize scientific source identity with raw locator plus DOI/accession/version/content digest and lineage; do not infer independence from locator strings alone.
2. Bind evidence modality to authenticated provenance; caller labels cannot turn model output into observation.
3. Replace free-text-only falsifiers with typed observable, conditions, units/domain, threshold, method version, adequacy and replication rule.
4. Add explicit critical-assumption states and independent contradiction resolution/reopen history.
5. Validate finite non-negative resource/energy ledgers and typed physical/biological/nuclear boundaries before any promotion.
6. Derive pathway and blueprint grades from a validated evidence package and immutable gate receipt; reject caller-supplied mismatches and placeholder provenance.
7. Make Mahesh content-sensitive and keep its output permission-only; implement measurable Vishnu rules.
8. Convert all decisive cases to production regression tests, obtain independent exact-head challenge and reproducibility review, then require zero unsafe accepts plus a green full gate before freeze.

Until those conditions are met, Phase 1 remains `IN PROGRESS`, Vishnu remains rejected, Mahesh permits only bounded digital simulation, and no physical or practical-creation claim is accepted.
