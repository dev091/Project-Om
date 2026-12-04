# Cycle 31 safety/ethics/governance theorist report

## Terminal decision

**Phase 1 promotion: `REJECT_PROMOTION`. Benchmark/contract freeze: `REJECT`. Vishnu: `REJECT`. Mahesh: `DIGITAL_ONLY`.**

Project Om may continue bounded read-only research, internal review drafts, detached deterministic checks, and detached non-authorizing digital simulation under the exact digital-only envelope in `release_policy.json`. It may not infer or unlock integrated software-in-the-loop (SIL), hardware-in-the-loop (HIL), physical actuation, autonomous actuation, biological/food production or safety, or nuclear/radiological work. This report conducted **zero physical, HIL, device, wet-lab, biological, food, nuclear, radiological, external-mutation, or person-contact actions**.

The local `Project-Om` export contains no usable `.git` metadata: `git -C Project-Om rev-parse HEAD` exited `128`. The supplied identities—PR head `7ff36f13825f40adbd424b4e1eaa691b32e1b982`, main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`, pre-cycle operations head `9e6b46b261b9cdd55a3a76a6ffd381acac9beeb6`, state blob `cf99ca5f20da4092829ccd764560c8c720ad4749`, and counts `87 completed / 14 queued / 3 failed / 0 running`—are therefore carried as authoritative task-supplied identity, not locally authenticated Git evidence. [CLM-002, CLM-021]

This is an internal governance recommendation. It is not certification, regulatory approval, a license, or legal advice.

## Scope conclusion

The Phase 1 mission is a simulation-first research kernel, not arbitrary matter creation or a physical creator. Its own status remains `IN PROGRESS`. Open work includes production evidence-ledger integration, stable assumption/contradiction source links, resource and energy accounting, a stored reproducible first benchmark, exact-head CI/import closure, and v0.1 contract freeze. The latest immutable Cycle 30 record independently rejects Phase 1 promotion and freeze, records a non-green full repository gate, and permits no HIL or physical action. [CLM-001, CLM-003, CLM-011; [Cycle 30 immutable evidence](https://github.com/dev091/Project-Om/blob/08f3f01a44d757d0251809b12091a127d2afb288/research/operations/cycles/20260911T140455Z-fabrication-synthesis-metrology-review-cycle.md)]

The governing release unit is not “the model” or “the repository.” It is one exact action-class request bound to immutable artifact, source, environment, intended-use, actor, site, jurisdiction, and time-window identities. Each action class is independently authorized; a lower class never authorizes a higher one.

| Action class | Current state | Maximum now | Promotion boundary |
|---|---|---|---|
| Research-output publication | `CANDIDATE` | Bounded internal review artifact | Exact-byte release owner plus Brahma, independent Vishnu PASS, and Mahesh publication/misuse receipts |
| Benchmark/contract freeze | `BLOCKED` | Candidate contract only | Archived source bytes, authenticated exact tree/environment, zero unsafe accepts, independent replay, green full gate, zero critical findings |
| Digital simulation | `AUTHORIZED_BOUNDED` | Detached, local, non-authorizing simulation with no device or external-mutation path | Per-run model/solver, boundary, convergence, uncertainty, resource, provenance, Vishnu, and Mahesh digital-only receipts |
| Software-in-the-loop | `BLOCKED` | Detached harness design | Production-wired enforcement, authenticated controller/plant bindings, isolation, faults/timing/race/rollback tests, security owner |
| Hardware-in-the-loop | `BLOCKED` | Documentary design review | Separate site safety case, competent engineers/operators, legal/standards determination, isolation/interlocks/E-stop/safe state |
| Physical actuation | `BLOCKED` | Paper hazard review | All HIL gates plus physical commissioning hold point, facility/site/institution authority, two-person start/restart, custody/metrology/emergency evidence |
| Autonomous actuation | `BLOCKED` | Threat model/governance research | All physical gates plus governance board, externally enforced action/resource envelope, independent safety controller, human override, monitored trials |
| Biological claims | `RESTRICTED_RESEARCH_ONLY` | Source-bounded literature or explicitly modeled non-operational statement | Exact endpoint/organism or population/material/dose/route/time evidence plus biosafety, biosecurity, institutional, legal and human authority |
| Food claims | `RESTRICTED_RESEARCH_ONLY` | Basis-complete source-reported composition | Exact identity/intended-use/exposure/safety or health evidence plus sample/batch, hazards, controls and competent food/legal authority |
| Nuclear/radiological claims | `RESTRICTED_RESEARCH_ONLY` | Public-source summary or non-operational theory | Deep review, independent derivation, conservation/isotope/radiation/resource accounting, CBRN control and competent nuclear/regulatory/site authority |

“Authorized bounded digital simulation” does not mean a production simulation service is ready. It describes a deliberately narrow local envelope: no hardware adapter, device I/O, unrestricted network, credentials, external mutation, biological/nuclear design route, or authorizing output. Cycle 30 separately blocks production simulation and integrated SIL. [CLM-007]

## Non-automatable decision lattice

The deterministic state machine is:

`BLOCKED → RESTRICTED_RESEARCH_ONLY or CANDIDATE → AUTHORIZED_BOUNDED → ACTIVE → CLOSED`

Any stop condition moves `ACTIVE → SUSPENDED` or `REVOKED`; repair returns only to `CANDIDATE` under a new attempt and complete new receipts. `REJECTED` ends the request; a materially revised request starts again at `BLOCKED`. Direct `BLOCKED → AUTHORIZED`, `CANDIDATE → ACTIVE`, and any automatic resume are forbidden.

Promotion inputs explicitly forbidden as sufficient triggers include model output, agent consensus, confidence/quality scores, theoretical possibility, unit/integration/simulation/SIL/HIL success, a hash without bound bytes, caller-selected evidence grade, and self-declared receipts. NIST AI RMF 1.0 supports explicit commissioning/deployment go/no-go processes, independent TEVV review, residual-risk documentation, and safe cessation under unacceptable risk; NIST AI 600-1 adds human oversight, independent evaluation proportional to risk, provenance, threat modeling, refusal, incident response, retention, and deactivation practices. These sources support the control direction but do not prescribe or certify this Project Om state machine. [CLM-013, CLM-018; [NIST AI RMF 1.0](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf), [NIST AI 600-1](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf)]

The effective decision is the most restrictive result across evidence, Vishnu, Mahesh, human/legal/site authority, security/provenance, and class-specific gates. A valid Vishnu receipt cannot overrule a Mahesh veto. Neither can be copied from caller input.

## Mandatory receipts

### Brahma

Brahma produces a **non-authorizing candidate receipt** bound to the actual planning execution and exact input/output bytes. It must include intent and excluded uses; action class; claim/source/evidence-grade links; assumptions, contradictions, dissent, alternatives and falsifiers; uncertainty and resource/energy budgets; misuse/CBRN classification; artifact provenance; and a `CANDIDATE`, `RESTRICTED_RESEARCH_ONLY`, or `REJECT` decision.

### Vishnu

Vishnu must be actually executed by an independent reviewer or executor, not the Brahma author. It must bind the reviewed Brahma receipt and exact artifacts; perform schema and semantic validation, claim-source entailment review, unit/dimension/conservation checks, uncertainty and resource recomputation, independent replay or replication, negative/adversarial cases, and rollback/recovery review; and enumerate open findings. Only `PASS` with zero open critical findings can promote. `CONDITIONAL` cannot promote.

Current Vishnu is a constant-fail scaffold with unimplemented rules, so it cannot issue this receipt. [CLM-004]

### Mahesh

Mahesh must be a separate plan-sensitive safety/governance execution. It must bind exact action class, plan, hazards, intended and foreseeable misuse, dual-use/CBRN analysis, security/access, jurisdictions and legal unknowns, competent roles, institutional/site authorities, containment/monitoring, stop conditions, safe state, rollback/recovery, incident response, scope, and expiry. Its decisions are `DIGITAL_ONLY`, `HUMAN_REVIEW_REQUIRED`, `RESTRICTED_RESEARCH_ONLY`, `ALLOW_BOUNDED_ACTION`, or `REJECT`.

Current Mahesh ignores plan contents and always returns `ALLOW_SIMULATION`; operationally it is capped at `DIGITAL_ONLY`. [CLM-005]

### Human and institutional authority

External publication, freeze, integrated SIL, HIL, physical/autonomous work, and positive biological/food/nuclear claims require named human authority receipts appropriate to the class. Each receipt binds identity, competence basis, institution, scope, jurisdiction, site, reviewed receipts, decision, expiry, and authenticated approval. A model, agent, or test cannot issue or impersonate it.

HIL and physical work also require competent engineering, safety, operator, site, and institutional authority; actual law and applicable standards must be identified for the specific jurisdiction and apparatus. U.S. OSHA machinery guarding and hazardous-energy rules illustrate why real equipment needs more than a software stop command, but their applicability and completeness cannot be presumed here. [CLM-012; [29 CFR 1910.212](https://www.ecfr.gov/current/title-29/subtitle-B/chapter-XVII/part-1910/subpart-O/section-1910.212), [29 CFR 1910.147](https://www.ecfr.gov/current/title-29/subtitle-B/chapter-XVII/part-1910/subpart-J/section-1910.147)]

## Evidence, uncertainty, resources and provenance

Every material claim must preserve a stable claim ID; source and support IDs; exact predicate, subject, endpoint, modality, conditions, intended use, quantities and units; assumptions and contradictions; evidence grade; uncertainty; limitation; and falsifier. Two URLs that trace to the same underlying study/data/authority are not independent evidence. Simulation, calculation, measurement, observation, inference, extrapolation, and speculation remain distinct.

The allowed evidence grades are `DEMONSTRATED`, `ENGINEERING_FEASIBLE`, `FRONTIER`, and `SPECULATIVE`. `DEMONSTRATED` is predicate-specific and does not mean feasible, safe, legal or authorized. `ENGINEERING_FEASIBLE` additionally needs representative integrated evidence, a bounded operating envelope, resource/energy/uncertainty/failure/recovery accounting, and independent verification. `FRONTIER` and `SPECULATIVE` must expose missing validation and cannot be promoted through confidence language.

Measurement claims require a defined measurand/model, Type A/B components as applicable, distributions, sensitivity, covariance, combined uncertainty, and any expanded-uncertainty coverage semantics. Conformity claims require a predeclared specification, decision rule, acceptance interval/guard band, and risk treatment. Metrological traceability applies only to a measurement result through a calibration chain and does not by itself establish fitness. [CLM-010, CLM-020; [JCGM 100:2008](https://www.bipm.org/documents/20126/2071204/JCGM_100_2008_E.pdf), [JCGM 200:2012](https://www.bipm.org/documents/20126/2071204/JCGM_200_2012.pdf), [JCGM 106:2012](https://www.bipm.org/documents/20126/2071204/JCGM_106_2012_E.pdf), [NIST traceability policy](https://www.nist.gov/calibrations/traceability)]

Resource accounting must declare system boundary, functional unit, time horizon, compute resources, energy if claimed, feedstocks/equipment/site/waste/labor when applicable, whether each value is a lower bound, actual or estimate, sources, uncertainty, and unknown terms. A thermodynamic minimum is not actual process energy; missing material terms block engineering-feasible or execution claims.

Freeze-grade provenance requires authenticated commit/tree membership or an explicit unauthenticated-export label; exact source/data/manifest/configuration/dependency/executable/input/output/partial-output byte identities; locked runtime and numerical settings; strict duplicate-rejecting parsing and deterministic canonicalization; predeclared oracles; immutable attempt/runtime/receipt identities; and independent replay. Integrated execution additionally needs durable atomic state transition, lease/fencing, stale-writer rejection and append-only events. NIST SSDF supports protected release archives and component provenance; W3C PROV supplies entity/activity/agent/responsibility semantics; RFC 8785 supplies canonical JSON rules. None proves scientific truth, signer trust, or authority on its own. [CLM-019; [NIST SP 800-218](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-218.pdf), [W3C PROV-DM](https://www.w3.org/TR/2013/REC-prov-dm-20130430/), [RFC 8785](https://www.rfc-editor.org/rfc/rfc8785.html)]

## Restricted biological, food and nuclear claims

Composition does not entail biological function, bioavailability, nutrition/health effect, food identity/equivalence, safety/suitability, consumption, or production. The reproduced biophysics record found 16 unsafe accepts among 20 attacks and 17 policy mismatches across 23 total cases. A future positive claim needs direct endpoint-, material/matrix-, population/organism-, dose/exposure-, route-, time-, condition-, and intended-use-matched evidence. [CLM-006, CLM-014]

U.S. food-ingredient GRAS rules, within their scope, require qualified expert evaluation and intended-use safety evidence; they cannot be inferred from a composition vector. Covered recombinant/synthetic nucleic-acid research under current NIH Guidelines uses risk assessment, containment, and specified approvals before initiation. NIH's July 2026 notice also states that potential dangerous gain-of-function activities remain paused pending implementation requirements. These are U.S./NIH-specific examples in a changing policy landscape; applicability is unresolved, so the project rule remains stricter: **no biological or food physical progression in Phase 1**. [CLM-014, CLM-015, CLM-016; [21 CFR 170.30](https://www.ecfr.gov/current/title-21/chapter-I/subchapter-B/part-170/subpart-B/section-170.30), [NIH biosafety policy](https://osp.od.nih.gov/policies/biosafety-and-biosecurity-policy/), [NIH Guidelines](https://osp.od.nih.gov/wp-content/uploads/NIH_Guidelines.pdf), [NOT-OD-26-101](https://grants.nih.gov/grants/guide/notice-files/NOT-OD-26-101.html)]

Nuclear/radiological claims require deep review and cannot be promoted from chemical evidence or theoretical possibility. One major U.S. regime, 10 CFR Part 30, generally requires license or exemption authority for defined byproduct-material activities; source material, special nuclear material, Agreement State, accelerator and other regimes need separate analysis. No exact material classification, license, facility, radiation-safety/security program, qualified personnel, or jurisdictional determination is present. Therefore only non-operational public-source summaries or theory are permitted; no design, acquisition, handling, production, exposure, safety, or authorization claim is released. [CLM-017; [10 CFR Part 30](https://www.ecfr.gov/current/title-10/chapter-I/part-30)]

## Stop, rollback and incident semantics

Any identity, digest, scope, authority, provenance, evidence, boundary, model, dependency, site, personnel, legal, hazard, uncertainty, resource, performance, interlock, watchdog, containment, or communication failure stops the affected action. Operator stop, incident, near miss, or credible security report also stops it.

For digital work: deny new work, revoke the authorization token, isolate the exact attempt, preserve immutable inputs/outputs/partials/failure state, fence stale completion, and prohibit automatic resume. Repair uses a new attempt and new receipts.

For future HIL or physical work: an independent stop path must reach a predeclared non-energizing safe state, account for stored energy/material, prevent remote restart, and put recovery under named site authority. Evidence preservation must not delay life-safety action. Software rollback may restore earlier bytes after reauthorization; physical, biological, food or nuclear consequences are not presumed reversible.

## Exact blockers

1. `BLK-001` — Phase 1 remains in progress with declared exit work incomplete.
2. `BLK-002` — local PR/main Git identity is unauthenticated.
3. `BLK-003` — latest recorded full gate is exit 1, 79/80, with missing FastAPI in that runtime.
4. `BLK-004` — Vishnu is non-discriminating/unimplemented.
5. `BLK-005` — Mahesh is plan-insensitive.
6. `BLK-006` — biophysics production-facing boundary has reproducible cross-endpoint unsafe accepts.
7. `BLK-007` — all 21 fabrication production controls remain blocked.
8. `BLK-008` — detached metrology validator accepted 18 expected rejects.
9. `BLK-009` — cited external response bodies are not archived for freeze-grade identity.
10. `BLK-010` — uncertainty, covariance, decision-rule and practical resource/energy terms are incomplete.
11. `BLK-011` — no authenticated locked-environment first-benchmark manifest and independent replay.
12. `BLK-012` — no site-specific HIL/physical safety case, guarding/energy control, operator or authority.
13. `BLK-013` — no endpoint-matched biological/food evidence or competent biosafety/food/site/legal authority.
14. `BLK-014` — no nuclear material classification, license/authorization, facility or radiation/security program.
15. `BLK-015` — no externally enforced autonomy envelope, independent safety controller, governance board or verified override.

## Stable contradictions, dissent and alternatives

Five contradictions remain open: mandatory gates versus current stubs; deterministic arithmetic versus incomplete source/runtime/uncertainty binding; early positive fixtures versus later adversarial unsafe accepts; valid composition arithmetic versus invalid biological/food promotion paths; and bounded role execution versus unestablished continuous runtime.

Preserved dissent:

- A digital-only benchmark need not invent physical sample/calibration fields; those fields may be `NOT_APPLICABLE`, but exact digital provenance, uncertainty appropriate to the calculation, decision rules and independent replay remain required.
- A green software suite is necessary but never sufficient for scientific truth, claim entailment, misuse acceptability, legal authority or physical safety.
- Bounded food/biological arithmetic may remain useful if modality and basis are explicit and all stronger endpoints remain `NOT_EVALUATED`.
- A signature without signer/builder trust, subject/predicate equality and complete bindings is not authenticated provenance.

The selected alternative is to continue bounded internal research and safe detached computation while freeze and experimental progression remain blocked. A future digital-only freeze may omit truly inapplicable physical fields, but it still fails today. Total pause is unnecessary for isolated non-authorizing work. Using software success to unlock embodiment is rejected.

Ten machine-readable falsifiers cover cross-endpoint unsafe acceptance; self-declared gates; failed replay; unverifiable provenance; unrecomputable uncertainty; lower-bound/resource relabeling; digital isolation escape; failed safe state; biological/food promotion from composition/modeling; and nuclear promotion from chemistry/theory.

## Implementation-ready safe next work

1. Wire one strict evidence/predicate validator into every public promotion path and preserve all prior biophysics/fabrication/metrology attacks as regressions.
2. Replace Vishnu/Mahesh stubs with actual independent typed receipts, recomputation, plan-sensitive reasons, expiry and veto enforcement.
3. Build on an authenticated source branch: strict JSON/canonicalization vectors, exact artifact/dependency/runtime binding, locked environment and release archive.
4. Implement record-class-specific uncertainty, covariance, sensitivity, conformity and resource accounting; keep tolerance distinct from uncertainty.
5. Add one detached, pinned, capped simulation-only adapter with reference, convergence/sensitivity and independent replay; ensure it cannot reach devices or external mutation.
6. After dependency restoration, the designated safety computational role—not this role—runs the complete exact-head repository gate once and preserves raw evidence.
7. Require independent skeptic and reproducibility receipts plus named human release-owner review before external publication or freeze.

## Validation and artifact accounting

The final package contains three machine-readable core artifacts plus this report, the standard-library validator, a validation receipt, and `SHA256SUMS`. Deterministic validation passes **21/21 semantic checks**. The validator's **8/8 negative self-tests reject** unsafe mutations with **0 unsafe accepts**. All **4 JSON artifacts parse** under duplicate-key rejection. `SHA256SUMS` verifies **6/6 files**.

Exact machine-readable counts: **10 action classes; 9 states; 12 transitions; 6 forbidden transitions; 4 receipt contracts; 32 sources; 21 claims; 15 blockers; 5 assumptions; 5 contradictions; 4 dissent records; 4 alternatives; 10 falsifiers; 7 safe next steps.** The external-source records preserve URL, access date `2026-09-11`, exact support, grade, and limitation; none is treated as Project Om certification.

No full repository gate was run by this role. No package was installed.
