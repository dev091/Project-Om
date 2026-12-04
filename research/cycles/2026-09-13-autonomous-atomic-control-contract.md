# Research cycle: autonomous atomic control and deterministic instrument execution

Date: 2026-09-13 UTC. Scope: primary-literature review plus a bounded architecture/acceptance-test specification for future Project OM atomic-scale experimentation. This note does **not** grant physical execution authority, does not modify the current Brahma trust candidate, and does not claim that Project OM has manipulated atoms or molecules.

## Why this pass

The current Project OM Phase 1 work is correctly concentrated on evidence provenance, fail-closed validation, and the safe-water analytical benchmark. A future Brahma physical pathway will eventually need to move from `blueprint -> proposed operation` to `measurement -> bounded action -> post-action verification` without allowing a probabilistic model to issue unconstrained low-level instrument commands.

This pass therefore asks a narrow implementation question: **what has already been demonstrated in autonomous scanning-probe chemistry/manipulation, what failure modes remain, and what execution contract should Project OM implement before any future hardware adapter can exist?**

## Evidence reviewed

### A. Peer-reviewed: autonomous atom manipulation at room temperature

J. Okuyama, Z. Diao, H. Yamashita, M. Abe, *Integrated AI Framework for Room-Temperature Atom Manipulation in Scanning Probe Microscopy*, Nano Letters 25 (2025) 17771-17777, DOI 10.1021/acs.nanolett.5c04982.

Primary sources:
- https://pubs.acs.org/doi/10.1021/acs.nanolett.5c04982
- https://pubmed.ncbi.nlm.nih.gov/41400171/
- reproducibility repository identified in the article SI: https://github.com/DIAOZHUO/AgManipulationNet

What was demonstrated:
- autonomous STM manipulation of individual Ag atoms on Si(111)-(7x7) at room temperature;
- lateral transfer between adjacent half-unit cells and vertical pickup;
- long-duration autonomous operation over 25 hours;
- four specialized models covering tip/surface classification, defect-free site detection, Ag-atom detection, and manipulation-event detection;
- automatic drift correction and tip conditioning are part of the integrated workflow.

Reproducibility evidence exposed by the publication/SI:
- source/model implementation and pretrained weights were made available;
- the SI documents explicit train/test dataset sizes for the four models rather than only reporting an end-to-end result;
- the manipulation-event detector is a dual-input 1D CNN over Z and current signals; object/site detection uses image models.

Critical limitations:
- the authors explicitly state that manipulation success remained limited by tip stability;
- the demonstrated chemistry/physics is substrate-, species-, tip-state-, and instrument-condition-specific;
- room-temperature manipulation remains stochastic; a successful target location does not imply deterministic outcome selection;
- this is not arbitrary atom placement, bulk fabrication, or general mechanosynthesis.

Evidence grade for OM: **experimentally demonstrated, peer reviewed, narrow physical system**.

### B. Peer-reviewed: autonomous single-bond reaction control

Z. Zhu et al., *Deep learning drives autonomous molecular reactions with single-bond selectivity in tetra-brominated porphyrins on Au(111)*, Nature Communications 17, 2348 (2026), DOI 10.1038/s41467-026-69080-1.

Primary source:
- https://www.nature.com/articles/s41467-026-69080-1

Method:
- STM under ultrahigh vacuum with the sample measured at liquid-helium temperature;
- computer vision locates molecules and estimates orientation/state;
- a ResNet-18 classifier determines the dissociation state of four C-Br sites;
- Soft Actor-Critic reinforcement learning selects a four-dimensional action `[X, Y, V, I]`;
- the explored action window was bounded in advance: 13 tip positions, 2.4-4.2 V bias in 0.05 V steps, and 0.3-1.5 nA current in 0.05 nA steps;
- after each attempted reaction, the system rescans the molecule and updates the state before choosing the next action.

Scale and evidence:
- training used 341 reaction episodes comprising 948 single-bond manipulation processes over 36 hours;
- late-training individual step success rates reported by the paper span roughly 50-79% depending on the transition;
- complete programmed four-step pathways were materially harder: 35.4% success for the reported ortho path without molecule degradation and 29.2% for the para path;
- unwanted multi-bond events and irreversible degradation were observed and explicitly penalized in the reward function;
- changing tip conditions caused performance drops, after which continued learning could recover higher reward.

Interpretation:
- this is strong evidence that closed-loop state estimation + bounded action search + post-action observation can autonomously control selected single-bond reactions;
- it is equally strong evidence **against** treating an atomic action as deterministic merely because a policy selected it. Path success compounds per-step uncertainty, and high-bias actions can create off-target chemistry or destruction.

Evidence grade for OM: **experimentally demonstrated, peer reviewed, narrow molecule/substrate/reaction family**.

### C. Peer-reviewed: autonomous single-molecule metrology and chemical/isotopic classification

Y. Tian et al., *Autonomous Single-Molecule Chemical Identification with an AI-Enabled STM-TERS Platform*, Precision Chemistry (2026), DOI 10.1021/prechem.6c00036.

Primary source:
- https://pubs.acs.org/doi/10.1021/prechem.6c00036

Method and demonstrated capability:
- integrates STM imaging, autonomous molecular targeting/tip navigation, tip-enhanced Raman spectroscopy, and supervised classification;
- Faster R-CNN generates target coordinates and coarse topological labels;
- a 1D ResNet-18 classifies TERS spectra within a predefined chemical/isotopic label set;
- model system: pentacene/Ag(110) and thermally dehydrogenated derivatives;
- reported localization precision about 1.1 angstrom, detection accuracy above 90%, and spectral classification accuracy 98.04%.

Critical limitation:
- the authors explicitly characterize the work as proof of principle;
- classification is supervised inside a **predefined label space**, not open-world chemical identification;
- high classifier accuracy does not establish that an unknown molecule outside the training ontology will be identified correctly.

Evidence grade for OM: **experimentally demonstrated, peer reviewed metrology/classification, closed-world scope**.

### D. Peer-reviewed: self-driving synthesis optimization under UHV

Y. Li et al., *Self-Driving Laboratory for Accelerated On-Surface Synthesis under Ultrahigh Vacuum*, Nano Letters 25 (2025) 11609-11617, DOI 10.1021/acs.nanolett.5c02445.

Primary sources:
- https://pubs.acs.org/doi/10.1021/acs.nanolett.5c02445
- https://pubmed.ncbi.nlm.nih.gov/40668945/

What was demonstrated:
- a robotic/automated UHV synthesis loop with machine-learning-guided parameter selection;
- optimization of annealing temperature, time, and molecular coverage for graphene nanoribbon growth;
- an average GNR length of approximately 20 nm was reached in 12 experimental cycles;
- high-resolution STM was used to characterize outputs.

Critical limitation:
- this optimizes a bounded synthesis process; it is not an atom-by-atom universal constructor;
- the objective, process variables, substrate, precursor chemistry, and instrument stack are known in advance.

Evidence grade for OM: **experimentally demonstrated, peer reviewed, bounded process optimization**.

### E. Preprint: language-model orchestration of atomic-resolution instrumentation

Z. Diao et al., arXiv:2602.20669v2, *Integrating Domain-Specialized Language Models with AI Measurement Tools for Deterministic Atomic-Resolution Experimentation* (revised 2026-04-06).

Primary source:
- https://arxiv.org/abs/2602.20669

What was demonstrated by the preprint:
- real-time room-temperature atomic-resolution SPM operation;
- separation of routing/knowledge tasks from command generation;
- model-generated intent is converted to predefined instrument APIs rather than arbitrary low-level Python;
- a text parser sequentializes actions and checks completeness/correctness before execution;
- reported exact command accuracies are 99.3% for explicit instruction tasks and 95.2% for higher-level planning tasks in the evaluated domain.

Important self-reported limitation:
- closed-loop feedback exists inside individual AI modules, but the language model itself does not yet directly consume experimental outcomes; the authors therefore state that the system is **not fully autonomous**.

Evidence grade for OM: **promising experimental preprint; not peer-reviewed evidence at the same level as A-D**.

## Cross-paper finding

Across these independent systems, the successful pattern is not `LLM -> raw hardware`. The recurring architecture is:

`bounded objective -> state observation -> specialized perception -> typed/bounded action proposal -> deterministic instrument interface -> physical action -> independent post-action measurement -> state update/abort/retry`.

The papers also converge on the same failure classes:
- drift and changing tip state;
- stochastic action outcomes;
- narrow model/domain validity;
- destructive/off-target events under aggressive parameters;
- compounding failure across multi-step pathways;
- closed-world classifiers that can be over-trusted outside their label space.

This pattern is directly relevant to Project OM because the current Brahma evidence/trust work already requires fail-closed provenance. A physical-control layer should preserve that philosophy rather than treating model confidence as instrument authority.

## Concrete Project OM architecture proposal

Add a future interface boundary named **Experimental Action Contract (EAC)**. It remains simulation-only until separate physical-execution gates are explicitly passed.

### 1. Separate reasoning authority from execution authority

A Brahma planner may propose an operation, but it must never directly issue arbitrary instrument code. A deterministic executor accepts only registered typed operations whose schema and physical limits are pinned by an authenticated capability manifest.

Minimum conceptual types:

```text
ObservationReceipt
  observation_id
  instrument_id/version
  sensor/modality
  sample_id
  acquisition_parameters
  raw_data_digest
  processed_state
  estimator_id/version
  confidence
  ontology_scope
  timestamp/sequence

ActionProposal
  proposal_id
  parent_observation_id
  target_state
  operation_type
  typed_parameters
  expected_effect
  allowed_effect_envelope
  preconditions
  abort_conditions
  epistemic_status

ExecutionPermit
  proposal_id
  capability_manifest_id
  deterministic_validator_version
  parameter_bounds_result
  safety_result
  vishnu_result
  mahesh_result
  mode = SIMULATION_ONLY | PHYSICAL_AUTHORIZED

ActionReceipt
  execution_id
  exact_permit_id
  issued_command_digest
  actual_instrument_parameters
  start/end timestamps
  interruption/fault state

OutcomeReceipt
  execution_id
  post_action_observation_id
  intended_effect_detected
  unintended_effects
  damage/degradation flag
  uncertainty
  terminal/retry decision
```

### 2. Enforce an observation-action-observation invariant

No second physical action may be issued from a stale inferred state. Every state-changing action must terminate in a new independently recorded observation before the planner can advance the pathway.

This directly mirrors the Nature Communications single-bond system, which rescans after each manipulation, and prevents a multi-step Brahma plan from assuming previous atomic operations succeeded.

### 3. Capability manifests must be instrument- and domain-specific

An authenticated capability manifest should include:
- instrument and controller identity/version;
- sample/substrate/species scope;
- calibrated coordinate system and drift model;
- allowed operation names;
- parameter ranges and rate limits;
- mandatory stabilization/conditioning steps;
- required sensor feedback;
- OOD/low-confidence thresholds;
- emergency abort/park sequence;
- model versions and validated ontology/class set.

A success on `Ag / Si(111)-(7x7) / room-temperature STM` must not grant authority for another atom, substrate, microscope, temperature, or reaction.

### 4. Independent outcome verification is mandatory

The model that chooses an action should not be the sole authority declaring its success. Post-action verification should use an independently versioned measurement/estimator path where practical.

For a future atom-manipulation benchmark, record separately:
- target localization confidence;
- action selection;
- raw post-action image/signal digest;
- event classifier output;
- structural state estimate;
- any evidence of damage or off-target events.

### 5. Closed-world classifiers must declare ontology scope

Any classifier similar to the STM-TERS proof of principle must expose its label universe. If a measurement is outside that ontology or below an OOD threshold, Project OM must return `UNKNOWN/REVIEW`, never force the nearest known class.

### 6. Multi-step pathway confidence must not equal single-step confidence

Do not promote a path because each atomic operation has a superficially high individual success rate. A pathway record must carry empirical transition probabilities/uncertainties and terminate/replan after every observation. The 2026 debromination study demonstrates why: individual transitions can be around 50-79% while complete undamaged pathways are substantially lower.

### 7. Learning cannot silently expand the safety envelope

An RL/active-learning policy may optimize **inside** an authenticated exploration envelope, but model updates may not enlarge voltage/current/force/temperature/time/geometry bounds without a new reviewed capability manifest.

Tip/sample instability or reward recovery is evidence that policies must adapt; it is not permission for open-ended parameter exploration.

## Proposed validation tests before any physical adapter

1. **Raw-command rejection**: free-form Python/shell/instrument strings from Brahma must be rejected by the executor.
2. **Typed-operation allowlist**: only operations present in the exact capability manifest can be permitted.
3. **Bound check**: one parameter outside a declared safe/calibrated envelope must fail closed.
4. **Stale-state rejection**: an ActionProposal whose parent observation is not the latest accepted sample state must fail.
5. **Post-action observation gate**: a state-changing action cannot be followed by another action until an OutcomeReceipt exists.
6. **Planner/verifier separation**: fabricated planner confidence cannot create an OutcomeReceipt or success state.
7. **Closed-world OOD test**: unknown spectroscopy/image state must become `UNKNOWN`, not the nearest trained label.
8. **Domain-transfer rejection**: a capability learned for one species/substrate/instrument must not authorize another scope.
9. **Destructive-outcome test**: damage/degradation detection must terminate the pathway and invalidate pending downstream actions.
10. **Interrupted-action test**: controller fault, loss of feedback, or timeout produces an incomplete receipt and forces re-observation.
11. **Model-version provenance test**: changed detector/policy weights invalidate permits tied to the prior model digest.
12. **Learning-envelope test**: online/RL adaptation inside allowed bounds may update policy state, but attempting to expand bounds requires a new manifest/review.
13. **Compounded-risk test**: multi-step pathway evaluation must preserve transition-level uncertainty instead of copying a single confidence score to the whole path.
14. **Simulation/physical mode test**: until Vishnu, Mahesh, instrument, and governance gates are independently accepted, every EAC permit must remain `SIMULATION_ONLY`.

## Recommended Project OM implementation order

1. Keep current Phase 1 trust/provenance hardening as the blocking priority; do not merge this memo into the moving candidate code.
2. Implement the EAC data model first in a simulation-only package with no hardware dependencies.
3. Build a deterministic mock instrument with drift, stochastic action failure, off-target events, OOD observations, and controller interruption.
4. Run adversarial tests against stale observations, forged success receipts, parameter-bound bypass, model-version drift, and ontology forcing.
5. Only after those software gates pass, define one narrow research benchmark inspired by literature (for example a simulated single-atom relocation task), not an arbitrary-matter task.
6. Any real instrument integration would require separately authenticated hardware capability evidence, lab ownership/authorization, safety review, calibrated limits, Vishnu/Mahesh acceptance, and human emergency control.

## What this pass does **not** establish

- Project OM has not physically manipulated an atom or molecule.
- The reviewed systems do not demonstrate universal atom-by-atom manufacturing.
- High perception accuracy does not imply high fabrication yield.
- A successful reaction on one molecule/substrate does not establish transferability.
- The language-model preprint does not establish fully closed-loop autonomous science.
- None of these papers resolves arbitrary feedstock acquisition, bulk throughput, thermodynamic/process-energy requirements, or macroscopic assembly.

## Highest-value next research questions

1. What metrology combination best provides independent verification of atom identity, position, bond state, and unintended damage for a future single-operation benchmark?
2. How should Project OM represent empirically measured transition kernels and correlated failure across sequential atomic operations?
3. Which simulation environment can reproduce drift, tip-state change, stochastic manipulation, measurement noise, and destructive actions sufficiently well to adversarially test EAC before hardware?
4. What evidence is required to promote a capability from one sample/instrument configuration to a wider domain without unsafe generalization?
5. How should Vishnu and Mahesh independently inspect an EAC permit and OutcomeReceipt without sharing the planner's hidden assumptions?

## Evidence status

- Okuyama et al. 2025 Ag manipulation: **peer-reviewed experimental demonstration**.
- Zhu et al. 2026 bond-selective reactions: **peer-reviewed experimental demonstration**.
- Tian et al. 2026 STM-TERS: **peer-reviewed experimental demonstration, closed-world identification**.
- Li et al. 2025 UHV self-driving synthesis: **peer-reviewed experimental demonstration, bounded process optimization**.
- Diao et al. arXiv:2602.20669v2: **experimental preprint; architecture evidence, not peer-reviewed certification**.
- Experimental Action Contract above: **Project OM engineering proposal**.
- Project OM physical capability: **not demonstrated**.
