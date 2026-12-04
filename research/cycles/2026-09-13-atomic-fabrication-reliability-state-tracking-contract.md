# Research cycle: atomic fabrication reliability and temporal state tracking

Date: 2026-09-13 UTC. Scope: primary-literature review plus an implementation-ready, simulation-only reliability/state-tracking extension for the existing Project OM atomic-control stack. This note does **not** grant physical execution authority, does not modify the production Brahma trust candidate, and does not claim that Project OM has manipulated atoms, molecules, defects, or physical instruments.

## Why this pass

Project OM already has several complementary research contracts on this branch:

- the Experimental Action Contract (EAC) establishes `observe -> propose bounded action -> validate -> execute -> re-observe`;
- the Atomic Fabrication Operation Grammar (AFOG) scopes a physical operation by substrate, prepared state, tool state, environment, trajectory and empirical transition distribution;
- MSRDC separates a computational target from a realized material state;
- MTUCC governs measurement/calibration/uncertainty; and
- ALVEC governs scientific claim promotion.

A gap remains between those layers: **how does Brahma maintain the identity of the same atomic/defect target over a long sequence, interpret task-specific success rates, detect state-dependent reliability changes, budget retries and cumulative damage, and know when to stop rather than continuing from a stale or ambiguous state?**

This pass focuses on that gap instead of repeating the earlier literature review.

## New primary evidence reviewed

### A. Peer-reviewed 2026 experiment: fully autonomous electron-beam defect fabrication

Z. Wu et al., *Autonomous fabrication of tailored defect structures in 2D materials using machine learning-enabled scanning transmission electron microscopy*, **npj Computational Materials 12, 186 (2026)**, DOI: 10.1038/s41524-026-02025-w.

Primary source: https://doi.org/10.1038/s41524-026-02025-w

Evidence status: **peer-reviewed experimental demonstration, narrow material/instrument scope**.

#### Method

The experiment used monolayer MoS2 in an aberration-corrected Nion UltraSTEM100 operated at 60 kV. The closed loop was approximately:

`HAADF acquisition -> ML decoding of atomic/defect state -> choose bounded sulfur sites -> localized electron-beam exposure -> HAADF re-acquisition -> repeat`.

The perception stack combined an ELIT atom-localization ensemble pretrained on simulated MoS2 images and augmented with experimental data, a random-forest classifier for Mo/S/single-vacancy-line sites, and a U-net-like CNN for MoS-nanowire regions. The paper reports only a small hand-labelled experimental set for some components (55 labelled local instances for the random forest and roughly 30 labelled MoS2 HAADF images for the nanowire segmenter), so success of the full feedback loop matters more than a generic claim of model universality.

The inference pipeline generally ran in about 1 s on an A100 GPU and 3-5 s on an ordinary laptop; the electron beam was blanked during processing to reduce exposure.

#### What was actually demonstrated

The system autonomously formed and grew Mo6S6-like nanowire edge structures and supported multiple programmed morphology strategies, including growth from selected nanopore edges, free-standing nanowire formation between two seeded holes, and directional extension. Images in the reported examples use 2 nm scale bars, i.e. this is atomic/nanometre-scale defect engineering in a monolayer material, not macroscopic fabrication.

For the directional-growth strategy, the paper reports **65% success over 42 experimental runs**, where success was explicitly defined as **formation of a MoS nanowire and growth of the identified cluster**. The same paper cites an earlier spiral-pattern method at **64%** success for forming the edge structure. The important advance is therefore richer closed-loop targeting and morphology control, not an order-of-magnitude raw reliability improvement.

#### Reliability limitation that directly matters to Brahma

The authors explicitly state that they had **not implemented robust temporal tracking of atoms/defects across iterations**. Every HAADF frame was treated independently. During directional growth, DBSCAN separated detected nanowire sites into clusters and the **largest cluster was assumed to remain the target**. The authors observed occasional switching among small clusters before one became dominant.

That is a concrete failure mode for any future Brahma physical planner: spatial proximity or “largest object” is not a persistent identity guarantee. A controller needs a durable target ID with a scored frame-to-frame association, and must halt/reacquire when identity confidence collapses.

Other reported failures were not abstract ML errors: **uncorrected drift, defocus, stigmation shift, and sample contamination** could derail fabrication. This means instrument health must be part of the physical state, not metadata that can be ignored after an action permit has been issued.

#### Reproducibility

The underlying code is public and an example dataset is public. The full datasets are available from the authors on reasonable request rather than being completely public by default. This is good but not complete artifact-level reproducibility of every run.

### B. Peer-reviewed foundation: editable atomic silicon lithography and explicit error correction

R. Achal et al., *Lithography for robust and editable atomic-scale silicon devices and memories*, **Nature Communications 9, 2778 (2018)**, DOI: 10.1038/s41467-018-05171-y.

Primary source: https://doi.org/10.1038/s41467-018-05171-y

Evidence status: **peer-reviewed experimental atomic lithography/error correction**.

#### Method and scale

The work used STM on H-terminated Si(100)-2x1 at cryogenic temperature, automated hydrogen lithography, periodic image-based realignment, and hydrogen repassivation to edit/correct dangling-bond structures. The authors built a 192-bit memory represented by a **62-dangling-bond pattern**, reporting about **250 s** to create that structure at 4.5 K.

A particularly useful reliability experiment was performed with a non-stabilized STM. For one structure, lithographic accuracy without realignment was reported near **35%**; under the same conditions, moderate periodic active realignment raised it above **85%**, after which remaining errors could be repaired. Those values are setup/example specific, not universal drift-correction performance.

#### Project OM implication

This paper demonstrates why “writer precision” and “final structure correctness” must be separate metrics. A fabrication system can achieve a correct final artifact through **detect -> realign -> write -> inspect -> repair**, even when first-pass action accuracy is imperfect. Conversely, omitting error-correction cost from throughput/yield accounting creates a false picture of capability.

The work also gives an important semantic warning: the fabricated dangling-bond structures can be discussed as room-temperature stable, but the reported fabrication itself was cryogenic. Brahma must not infer room-temperature fabrication from room-temperature post-fabrication stability.

### C. Foundational peer-reviewed autonomous atom assembly

R. J. Celotta et al., *Autonomous assembly of atomically perfect nanostructures using a scanning tunneling microscope*, **Review of Scientific Instruments 85, 121301 (2014)**, DOI: 10.1063/1.4902536. Authoritative NIST project/publication pages document the same work.

Primary/authoritative sources:
- https://doi.org/10.1063/1.4902536
- https://www.nist.gov/publications/invited-article-autonomous-assembly-atomically-perfect-nanostructures-using-scanning

Evidence status: **peer-reviewed foundational autonomous scanned-probe assembly**.

The system scanned an initially random adsorbate distribution, mapped desired lattice coordinates, planned STM-tip trajectories and autonomously moved available atoms/molecules. Demonstrations included cobalt-atom geometries on Cu, carbon-monoxide molecular lattices and vacancy-defined quantum-dot structures under low-temperature scanned-probe conditions.

This established autonomous path planning more than a decade before current AI-based systems. What recent work adds is richer state estimation, room-temperature operation in some systems, reaction-policy learning and electron-beam defect engineering. The foundational result does **not** imply that path planning for physisorbed adsorbates transfers to arbitrary covalent chemistry or 3D bulk fabrication.

## Cross-paper result: “success” is not one number

The literature supports at least five distinct success levels:

1. **Action event occurred** — the instrument caused a detectable change.
2. **Correct target/site changed** — the change occurred at the intended persistent target.
3. **Intended structural/chemical state formed** — the post-action structure matches the requested transition.
4. **No disqualifying collateral damage occurred** — nearby lattice/sample/tool state remains inside the allowed envelope.
5. **Required function/property is verified** — a downstream electrical, optical, chemical, mechanical or other claim has independent evidence.

A paper-reported success rate must be stored with the exact level/definition used by that paper. The 65% MoS2 value, for example, cannot be imported as an exact-site atom-placement probability.

The same applies to long sequences. As a purely illustrative calculation, treating 65% as an iid per-step probability would give only about 1.35% for ten consecutive successes. But the iid assumption itself is usually unsupported here: drift, probe/beam health, contamination and sample state create correlated hidden-state epochs. Brahma therefore should not multiply a pooled success rate across a fabrication path unless independence or an appropriate conditional model has been validated.

## Architecture change: AFRSTC v0.1

Add a simulation-only **Atomic Fabrication Reliability & State-Tracking Contract (AFRSTC)** between EAC execution receipts and AFOG/MSRDC state promotion.

Proposed chain:

`Observation_t -> TemporalTargetIdentity_t -> InstrumentStateReceipt_t -> ActionIntent_t -> EAC permit/action receipt -> Observation_t+1 -> temporal association -> ActionOutcome -> reliability update -> retry/recovery/stop -> state promotion`

### 1. Persistent temporal target identity

Every target receives a durable `target_id`. Each new frame produces a scored association to the prior target using position/uncertainty, neighborhood/topology, structural class and motion model. `identity_lost=true` is a valid terminal state. Brahma must never silently substitute “largest cluster,” nearest feature, or nearest classifier label for persistent identity.

### 2. Instrument state becomes part of the world state

Create an `InstrumentStateReceipt` carrying at minimum:
- drift estimate and uncertainty;
- tip/probe/beam state and state-epoch ID;
- focus/stigmation or platform-equivalent health metrics;
- contamination state;
- calibration reference and validity;
- estimator/model versions;
- health disposition.

A significant state change starts a new reliability epoch. Success statistics learned under the previous epoch are stale until revalidated.

### 3. Decompose action outcome

`ActionOutcome` records independently:
- action event detected?;
- correct persistent target confirmed?;
- intended state confirmed?;
- off-target change?;
- collateral damage?;
- tool/instrument failure?;
- state ambiguous?;
- final outcome class.

Recommended fail-closed outcome classes are `INTENDED_CONFIRMED`, `ACTION_OCCURRED_WRONG_SITE`, `ACTION_OCCURRED_STATE_NOT_CONFIRMED`, `NO_EFFECT`, `PARTIAL_TRANSITION`, `UNINTENDED_LOCAL_CHANGE`, `COLLATERAL_DAMAGE`, `TOOL_OR_INSTRUMENT_FAILURE`, `SAMPLE_CONTAMINATION`, `TARGET_IDENTITY_LOST`, and `STATE_AMBIGUOUS`.

### 4. Reliability evidence is definition- and epoch-scoped

A `ReliabilityEvidence` record must bind:
- exact success definition;
- numerator/denominator and confidence interval/uncertainty;
- material/species/instrument/environment scope;
- run/state epoch;
- known hidden-state variables;
- independence assumption status;
- transfer limitations.

No generic `operation_success_probability` field should exist without this context.

### 5. Retries need a budget and a damage ledger

Every retry consumes time and can consume imaging/action dose, tip life, surface cleanliness or structural integrity. Add an `ExposureAndDamageLedger` and a predeclared `RetryRecoveryPolicy`.

Retry is allowed only after a fresh observation confirms target identity and instrument health. Retry terminates if:
- target identity is lost;
- calibration or estimator validity expires;
- contamination/health fails;
- collateral damage is detected;
- cumulative exposure exceeds the budget;
- retry count exceeds the predeclared limit;
- state remains ambiguous after the permitted recovery path.

### 6. Structure does not imply function

AFRSTC may promote to `INTENDED_STRUCTURE_CONFIRMED` only. Electrical/optical/chemical/etc. capability still requires a downstream MSRDC + MTUCC/ALVEC evidence path. A fabricated defect geometry is not automatically a demonstrated quantum device or material property.

## Simulation-only implementation tests

The companion benchmark `AFRSTC-CLOSED-LOOP-001` adds 20 fail-closed tests and five safe software experiments. The highest-value tests are:

- **cluster identity swap**: two clusters cross in size so a largest-cluster heuristic switches targets; persistent tracking must either retain identity or halt;
- **hidden instrument-state drift**: success/observation quality changes when a latent tip/beam state changes; reliability priors must be epoch-scoped;
- **retry versus damage**: retries increase both chance of success and cumulative damage risk; unbounded retries are rejected;
- **success-definition decomposition**: event, correct site, final state and damage-free completion are generated independently and cannot be collapsed;
- **correlated path reliability**: compare naive iid multiplication with state-conditioned trajectories and require Brahma to flag unsupported iid assumptions.

## Integration order

After the current Phase-1 trust work, the implementation order should be:

1. typed EAC observation/action receipts;
2. AFRSTC `TemporalTargetIdentity` + `InstrumentStateReceipt` + reliability epochs;
3. AFOG empirical transition semantics;
4. MTUCC calibration/uncertainty validity;
5. MSRDC realized-state verification;
6. ALVEC claim promotion/correction governance.

No physical adapter is justified by this research note. All tests in this pass are software/simulation-only.

## Prioritized next research questions

1. Which data-association method is robust enough for atomic/defect identity across drift, deformation, vacancies and disappearing/reappearing features, and how should association uncertainty be calibrated?
2. How should non-stationary action reliability be estimated when tip/beam health is a partially observed hidden state rather than an iid process?
3. What cumulative exposure/damage metric can be made comparable across imaging and action steps without pretending very different instruments share one physical dose model?
4. How should Brahma choose between retry, repair, re-plan and abandon when each option changes both success probability and damage risk?
5. Which atomic-fabrication papers expose raw sequential trajectories sufficient to benchmark temporal tracking rather than only final images/success counts?

## Project-state boundary

This pass is an evidence-backed software contract and benchmark specification. **Project OM has not demonstrated atom manipulation, mechanosynthesis, autonomous microscopy, physical fabrication, or any hardware capability in this pass.**