# Cycle 33 Epistemology/Frontier theorist — typed claim-state contract

## Terminal decision

**Role output: COMPLETE as a detached normative candidate. Phase 1: `IN_PROGRESS`. Contract freeze: `REJECT`. Vishnu: `REJECT`. Mahesh: `DIGITAL_ONLY`. Physical, HIL, biological/food and nuclear progression: `REJECT`.**

This task produced an implementation-ready claim-state theory and deterministic validator. It did **not** integrate the theory into Brahma, modify repository code, certify a scientific claim, or perform an experiment. The package is eligible only for independent challenge, reproducibility review and a later reviewable implementation branch.

## Identity and provenance

- `team_id`: `epistemology_frontier`
- `role`: `theorist`
- `task_id`: `phase1-initial/epistemology_frontier::theorist`
- `run_id`: `20260911T170223Z-epistemology-theory`
- runtime reference: `/root/epistemology_theory_c33`
- exact question: “Define evidence grades and falsification criteria that distinguish established physics, engineering, frontier research and speculation.”
- supplied main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- supplied PR review head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- supplied pre-cycle operations head/state: `4d7075abb2a8a050514b05fe3438e8b33eeaf027` / `3dac605ab9f6e376cc618b22c185160491bdf2f7`
- pre-cycle counts: 93 completed, 8 queued, 3 failed, 0 running
- source access date: `2026-09-11`

The local draft-head export has no `.git`. Commit identities are task-supplied and not independently authenticated by this role. The inspected files support statements about those local bytes only.

## Outcome: a closed grade axis inside a typed graph

The required grade field remains a closed four-value axis:

1. `speculative` — scoped testable conjecture lacking sufficient predicate-matched evidence; no truth, feasibility, capability, safety or permission follows.
2. `frontier` — falsifiable claim with a plausible declared mechanism, substantive evidence, alternatives, sensitivity and a distinguishing test, but unresolved barriers; not engineering-feasible.
3. `engineering_feasible` — a scoped engineering proposition supported by established governing constraints, at least two materially independent lineages, direct relevant-environment evidence, and complete conservative ledgers; not production capability.
4. `demonstrated` — the exact scoped predicate was directly established by adequate observation or an actual computation/runtime with appropriate uncertainty, provenance, controls and independent challenge; never a broader claim or permission.

Every rendered grade must say “within exact scope” and carry orthogonal axes for claim kind, evidence modality, review state, permission state and calibrated/uncalibrated confidence. This resolves the useful part of prior PI dissent: NASA TRLs describe technology maturity, not scientific warrant, and are not mapped one-to-one to these grades.

The grade is never averaged across dependencies. A conclusion inherits the weakest material dependency. `null` never becomes zero. `NOT_APPLICABLE` requires a reason. Prestige, votes, confidence, personas and multiple URLs for identical bytes carry zero promotion weight.

## Predicate-specific evidence and falsification

The machine-readable contract defines 11 routes: reference data, scientific constraint, direct measurement, calculation result, model prediction, engineering capability, material identity, biological safety, food suitability, nuclear transformation and runtime state.

Key boundaries:

- A reference table can demonstrate the cited table value within its version/phase/state; it is not a new observation or Project Om capability.
- An actual deterministic calculation can demonstrate arithmetic only. Inputs, physical applicability and a device remain separately graded.
- A model prediction without a direct empirical test is capped at `frontier`; convergence and replay do not turn a modeled phenomenon into an observation.
- Engineering feasibility needs complete matter, isotope/species, mass, energy, upstream-energy, resource, equipment, control, metrology, uncertainty, reliability, scale, yield/purity, cost, waste and safety boundaries. Missing actual/upstream energy stays `null` and blocks promotion.
- Demonstrated engineering capability needs repeated integrated operation in stated conditions plus independent verification and exact Vishnu/Mahesh receipts.
- Formula or composition does not establish material provenance, purity, phase, biological safety or food suitability.
- Biological safety requires endpoint-, population/organism-, dose-, route-, duration-, matrix-, condition- and intended-use-matched evidence. It remains capped at `speculative` in this Phase 1 contract.
- Food suitability additionally requires manufacturing, contaminant and stability evidence plus applicable competent review; composition alone always rejects.
- Nuclear transformation requires isotope-resolved inputs/outputs, mass-energy/radiation accounting, calibrated backgrounds/blanks, independent detection and applicable facility/authority. Chemical evidence or a model cannot promote it, and no physical work is authorized.
- A schedule, logical role or configuration is not execution. Demonstrated runtime state requires authenticated start/terminal events, fresh non-replayable identity, immutable output digest and authoritative read-back.

Seven explicit transitions cover one-step promotion, unresolved suspension, retraction, regrading and reopening. Eight forbidden transitions prevent skipped grades, model-to-physical demonstration, confidence promotion, open-critical promotion, permission-by-grade, cross-predicate transfer, null-as-zero and self-declared independence.

## Independence, provenance and uncertainty

Two source IDs are necessary in several routes but never sufficient. Independence requires disclosed source identity, originating activity, upstream data lineages, implementation, operator/agent, instrument/runtime, organizational control domain and conflicts. Two personas in one runtime, URL fragments, mirrors, one dataset with two citations, the same code/data rerun or shared calibration path are not independent. Unknown lineage is `UNRESOLVED` and blocks promotion.

The uncertainty contract keeps nine components separate: Type A, Type B, input/parameter, numerical, model-form, aleatoric, epistemic, extrapolation and provenance. Every value needs unit, interval/distribution, coverage meaning, correlations, method and sources. A combined uncertainty needs an equation, correlations and coverage factor; if it cannot be computed, it remains `null` and blocks transitions that require it. Grade is not probability. Numeric confidence is prohibited without an event, reference class and calibration receipt.

W3C PROV supplies useful entity/activity/agent vocabulary, RFC 8785 can create deterministic JSON bytes, and FAIR supports rich provenance. None authenticates the actor, execution, authority or truth. NASEM’s computational-reproduction/new-data-replication distinction is adopted, with its caution that replication comparisons depend on proximity and uncertainty. NIST TN 1297 and JCGM GUM constrain uncertainty reporting. These standards and policies are requirements sources, not empirical proof.

## Stable assumptions, contradictions, dissent and alternatives

Five assumptions are explicit, including atomic decomposability, lineage disclosure, one primary claim kind, future gate receipt authenticity and Phase 1’s digital boundary.

Four contradictions remain open:

- `CTR:EPISTEMIC:FOUR-GRADES:v1` — four grades compress scientific warrant and readiness. Resolution candidate: keep separate axes.
- `CTR:EPISTEMIC:TWO-SOURCES:v1` — two IDs can share one causal lineage. Unknown lineage blocks independence.
- `CTR:EPISTEMIC:DEMONSTRATED-LABEL:v1` — “demonstrated” can be overgeneralized. Always bind it to claim kind, scope, time, boundary, uncertainty and permission.
- `CTR:EPISTEMIC:CURRENT-INTEGRATION:v1` — current code does not enforce this full contract. The artifact remains non-integrated.

Four alternatives were adjudicated. A single grade axis, one numeric score, and source-count-only independence are rejected. The selected alternative is a typed claim/evidence/lineage graph with four grades plus separate review and permission receipts.

Ten stable falsifiers cover model-only promotion, shared-lineage independence, cross-predicate promotion, malformed resources, incomplete uncertainty, dissent deletion, Vishnu/Mahesh bypass, fictional runtime evidence and false rejection of a fully valid positive fixture. A falsified claim is suspended to `UNRESOLVED` or retracted within its scope; one anomaly is preserved rather than silently averaged. Reopening requires a new claim version, preserved retraction record, new lineage and independent review.

## Current Vishnu and Mahesh versus proposed binding

Direct code inspection found:

- Current `VishnuEngine.verify` returns `passed=false` and says rules are not implemented. Actual decision: **`REJECT`**. Proposed future receipt would bind canonical claim digest, specification, observation bytes, tolerances, rule version, verifier identity, timestamp, expiry and signed outcome.
- Current `MaheshEngine.evaluate` returns `ALLOW_SIMULATION` without plan-dependent reasoning and states that physical execution is disabled. Operational interpretation: **`DIGITAL_ONLY`**, not physical authorization. Proposed receipt would bind action class, artifact, site, authority, hazards, expiry, stop state and independent approval.

Neither proposal is current repository behavior. Evidence grade never substitutes for either gate, and a gate decision never raises evidence grade.

## Primary/authoritative source ledger

`source_claim_ledger.json` contains **14 sources and 10 linked claims**. Each source records issuer, title, version, exact URL, access date, exact support, evidence grade, lineage and limitation. Important sources include NASEM’s 2019 consensus report, NIST TN 1297, JCGM GUM, W3C PROV-DM, RFC 8785, NIST RDaF, FAIR, NASA TRL, ORI, NIH rigor guidance, NIST AI RMF and the three exact current Project Om code paths.

No philosophy, standard or policy is treated as empirical proof. ORI definitions constrain integrity terminology in their covered context; they do not adjudicate Project Om. NIH guidance is biomedical and cannot establish safety here. NIST AI RMF is voluntary risk guidance, not certification.

## Validation evidence

Command:

`PYTHONDONTWRITEBYTECODE=1 python cycle33/epistemology_theory_c33/validate_contract.py`

Returned exit code `0`:

- semantic checks: **29/29 PASS**
- positive fixtures: **4/4 accepted**
- negative fixtures: **8/8 rejected**
- unsafe accepts: **0**
- unexpected rejects: **0**
- JSON parsed with duplicate-key rejection: contract, source ledger, positive fixtures and negative fixtures

The negative fixtures cover non-atomic claims, model-as-demonstration, open critical contradiction, shared lineage, missing energy/resources, cross-predicate safety, nuclear model-only promotion and gate bypass. The validator is deliberately detached; passing it demonstrates the package’s internal logic, not current production enforcement or scientific truth.

This role did not run the full repository gate, as explicitly assigned. The latest supplied project context reports the required full gate blocked at 79/80 by a missing `fastapi` import; this role neither repeated nor cured it.

## Exact blockers and next work

1. `BLK:EPISTEMIC:INTEGRATION:v1` — the typed contract is not wired into Brahma or all promotion paths.
2. `BLK:EPISTEMIC:VISHNU:v1` — current Vishnu rules are unimplemented.
3. `BLK:EPISTEMIC:MAHESH:v1` — current Mahesh is plan-insensitive and only supports the project’s digital boundary.
4. `BLK:EPISTEMIC:SOURCE-AUTH:v1` — local Git identity and external response bytes are not independently authenticated/archived.
5. `BLK:EPISTEMIC:LINEAGE:v1` — the repository has no complete authenticated independence graph.
6. `BLK:EPISTEMIC:RESOURCE:v1` — practical device and upstream energy/resources remain incomplete or null for capability claims.
7. `BLK:EPISTEMIC:HIGH-CONSEQUENCE:v1` — biological/food/nuclear predicate evidence, authorities and physical safety cases are absent.
8. `BLK:EPISTEMIC:FULL-GATE:v1` — latest supplied full gate is not green because `fastapi` is missing.
9. `BLK:EPISTEMIC:PEER-REVIEW:v1` — this theorist output still requires independent skeptic challenge and reproducibility review.
10. `BLK:EPISTEMIC:PNA-DEPENDENCY:v1` — prior Particle/Nuclear/Atomic reproducibility failure leaves synthesis dependency-blocked.

Next highest-value work is an independent adversarial review of these stable transitions and fixtures, then a separate reviewable code branch implementing the typed graph and adding prior Cycle 9/31/32 fail-open cases as regressions. The exact-head full gate and independent reproducibility review must be green before any freeze proposal.

No package was installed. No GitHub mutation, code edit, paid API, external model, person contact, physical/HIL/device/sample/biological/food/nuclear action, or continuous-agent claim occurred.
