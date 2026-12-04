# Project OM Research Pass — Autonomous Laboratory Verification & Claim Governance

Date: 2026-09-13
Status: research specification only; no production or physical-execution authorization
Evidence focus: autonomous laboratories, materials synthesis, metrology, uncertainty, provenance, claim correction

## Why this pass matters

Project OM already has draft contracts for evidence provenance, atomic actions, mechanosynthesis, hierarchical self-assembly, biological development, matter sourcing, and nuclide/nuclear-data semantics. A remaining gap is the closed-loop layer that turns observations into experimental decisions and then converts measurements into scientific claims.

The literature shows that an autonomous loop can execute hundreds of experiments, optimize useful objectives, and even operate continuously, while still being wrong or overconfident about the identity, novelty, or mechanism of the resulting material. Therefore Brahma must not equate `AUTONOMOUS_EXECUTION_SUCCESS` with `SCIENTIFIC_CLAIM_VERIFIED`.

This pass proposes an **Autonomous Laboratory Verification & Evidence Contract (ALVEC)** that sits above the existing Experimental Action Contract (EAC) and below claim promotion into the Council evidence ledger.

---

## Evidence reviewed

### 1. A-Lab: autonomous synthesis is demonstrated; claim verification required post-publication correction

Primary article:
- Szymanski et al., *An autonomous laboratory for the accelerated synthesis of inorganic materials*, Nature 624, 86–91 (2023), DOI: https://doi.org/10.1038/s41586-023-06734-w
- Current corrected Nature record reports 36 compounds realized from 57 targets over 17 days of closed-loop operation.

Author correction:
- Szymanski et al., *Author Correction: An autonomous laboratory for the accelerated synthesis of inorganic materials*, Nature 650, E1 (2026), DOI: https://doi.org/10.1038/s41586-025-09992-y
- The correction states that concerns were raised about unambiguous structural identification and material novelty.
- The authors clarify that the original novelty language meant new to the prediction platform, not necessarily new to science.
- Manual re-analysis of diffraction patterns concluded that the platform reached the correct conclusion for 36 of 40 reported successes, with four compounds remaining inconclusive from XRD alone.
- One compound, Zn2Cr3FeO8, was removed because it had mistakenly been included in the training data.

Independent critique:
- Leeman et al., *Challenges in High-Throughput Inorganic Materials Prediction and Autonomous Synthesis*, PRX Energy 3, 011002 (2024), DOI: https://doi.org/10.1103/PRXEnergy.3.011002
- This paper identified four recurring analytical shortcomings, argued that automated Rietveld analysis of laboratory powder XRD was not yet sufficiently reliable for these claims, and emphasized neglected compositional disorder as a major source of misidentification.
- The critique concluded that many predicted ordered phases could instead be known compositionally disordered phases or solid solutions.

**Evidence class:** experimentally demonstrated autonomous laboratory operation; independently contested scientific interpretation; later corrected scientific record.

**Project OM lesson:** the scientific claim layer needs revision history, independent metrology, ambiguity states, data-leakage checks, and a mechanism to revoke or downgrade a claim without deleting the original execution record.

---

### 2. PoLARIS: fast autonomous optimization with explicit proxy, constraints, provenance, and downstream verification

Primary article:
- Li et al., *Autonomous microfluidic experimentation for exploring reaction inference and synthesizing double perovskite nanoplatelets*, Nature Communications 17 (2026), DOI: https://doi.org/10.1038/s41467-026-72765-2

What was demonstrated:
- Seven controllable synthesis variables were explored using a modular microfluidic self-driving laboratory.
- The platform used in-situ optical characterization, a Gaussian-process surrogate, and a hybrid Bayesian acquisition policy.
- It initialized with 80 Latin-hypercube experiments and then executed 40 Bayesian-optimization experiments, for 120 total experiments in less than 12 hours.
- The reported PLQY proxy improved from 17% to 30%; the champion material was subsequently measured off-line at 28% absolute PLQY in crude solution and 45% after purification.
- One-hour continuous manufacturing at the selected conditions showed approximately 4% coefficient of variation.
- Structural/compositional follow-up used XRD, TEM, and TEM-EDS.
- A cloud database captured raw and processed data provenance.

Important constraints and semantic distinctions:
- The in-situ PLQY quantity was explicitly a proxy based on an assumption about absorption behavior; the paper notes that the proxy may lose accuracy if morphology changes strongly.
- The optimization campaign's online model metrics are not interchangeable with the broader digital-twin cross-validation result: the paper later reports a 10-fold cross-validated R² of 0.71 for the data-driven digital twin.
- The model repeatedly hit experimental boundaries, including temperature and flow constraints; this is evidence that an optimum can be constraint-limited rather than a true global physical optimum.
- SHAP feature importance was not treated as sufficient mechanistic proof; dynamic-flow experiments were performed as a separate causal/temporal probe.

**Evidence class:** peer-reviewed experimental closed-loop optimization and continuous-production verification within a bounded microfluidic system.

**Project OM lesson:** every objective must declare whether it is a direct measurement, calibrated proxy, inferred latent quantity, or model prediction; optimization success does not prove mechanism or universal scale transfer.

---

### 3. RoboChem-Flex: modular task abstractions are experimentally useful, but scale transfer must be independently verified

Primary article:
- Pilon et al., *A flexible and affordable self-driving laboratory for automated reaction optimization*, Nature Synthesis (2026), DOI: https://doi.org/10.1038/s44160-026-01053-0

What was demonstrated:
- A modular Python architecture separated Bayesian optimization from device orchestration.
- Device control was composed from reusable mid-level `Unit Tasks` rather than free-form low-level commands.
- Six case studies covered photocatalysis, biocatalysis, thermal cross-couplings, and enantioselective catalysis.
- Typical experiments used 5–50 µmol material per run; selected optimized conditions were then tested at preparative scale.
- In one photochemical case, a 71% inline NMR yield at microscale corresponded to 70% isolated yield at 1 mmol.
- In another case, the optimization identified 58% inline yield with 94% selectivity, but the 1 mmol scale-up gave 42% isolated yield with 94% selectivity.
- For a low-cost Raman workflow, heteroskedastic measurement uncertainty was explicitly incorporated into the optimizer.

**Evidence class:** peer-reviewed experimental autonomous/human-in-loop reaction optimization with modular hardware/software and selected scale-up checks.

**Project OM lesson:** reusable typed actions and modular hardware manifests are valid architecture patterns, but a scale-transfer claim must store both source-scale and validation-scale evidence. An optimizer's objective value cannot be silently substituted for isolated yield or final product quality.

---

### 4. Uncertainty-aware SAXS: fast analysis can be decision-ready only if ambiguity and OOD are first-class states

Primary article:
- Cao et al., *Uncertainty-Aware Machine Learning for Small-Angle X-ray Scattering Analysis in Autonomous Experimentation*, Photon Science 1, 252–262 (2026), DOI: https://doi.org/10.1021/photonsci.5c00053

What was demonstrated:
- Random-forest regressors were trained on 100,000 synthetic SAXS curves for a bounded spherical-particle forward model.
- The method was applied to 365 experimental SAXS profiles from citrate-reduced gold nanoparticles produced with an automated droplet-flow microreactor.
- Ensemble spread plus fit-quality criteria improved identification of high-confidence estimates in the synthetic validation set.
- The paper explicitly identifies a multi-answer inverse problem: distinct parameter sets can produce similar scattering curves.
- The closed-loop Bayesian-optimization comparison reported in this study was **simulated**, not a fully executed real-time physical campaign.
- The authors explicitly identify previously unseen/OOD scattering curves and threshold calibration as remaining deployment challenges.

**Evidence class:** peer-reviewed experimental measurement analysis plus simulated closed-loop optimization.

**Project OM lesson:** fast inference is not equivalent to unique structural identification. A measurement model must emit `AMBIGUOUS`, `OOD`, or `LOW_CONFIDENCE` rather than forcing a best-fit structure into a verified state.

---

### 5. Interoperability and robot capability frameworks are architecture guidance, not experimental certification

Authoritative/peer-reviewed architecture sources:
- Joress et al., *Towards a composable, modular laboratory ecosystem for autonomous materials research and development*, Matter (2026), NIST publication page: https://www.nist.gov/publications/towards-composable-modular-laboratory-ecosystem-autonomous-materials-research-and
- Salazar-Villacis & Benyahia, *The ADePT framework for assessing autonomous laboratory robotics*, Communications Chemistry 9, 99 (2026), DOI: https://doi.org/10.1038/s42004-026-01932-9

What these sources support:
- NIST argues for community-driven standards and off-the-shelf modular components to reduce bespoke integration cost.
- ADePT separates robot proficiency into Adaptability/Learning, Dexterity, Perception, and Task Complexity, while treating interoperability as an orthogonal requirement.
- ADePT also highlights the need for systematic reporting of error, recovery, and reproducibility metrics.

**Evidence class:** peer-reviewed/authoritative architecture and evaluation proposals, not proof that a universal autonomous laboratory exists.

**Project OM lesson:** capability manifests should be multidimensional and measured per task/domain; `robot_available=true` is not a meaningful execution authorization.

---

## Proposed Project OM architecture: ALVEC v0.1

### 1. Separate the loop into immutable evidence stages

A scientific loop should be represented as:

`ScientificObjective -> CandidateExperiment -> ExecutionPermit -> ExecutionReceipt -> RawMeasurementReceipt -> AnalysisReceipt -> ClaimProposal -> IndependentVerification -> ClaimDisposition`

No later stage may rewrite an earlier receipt. Corrections create new linked records.

### 2. Required record types

#### ScientificObjective
- objective_id
- target_property
- objective_semantics: `DIRECT_MEASUREMENT | CALIBRATED_PROXY | INFERRED_LATENT | MODEL_PREDICTION`
- optimization_direction
- domain_bounds
- safety_constraints
- scale_scope
- assay/measurement definition

#### CandidateExperiment
- proposal_id
- planner/model identity and immutable version
- parent observations
- proposed parameters and units
- constraint evaluation
- acquisition rationale
- expected information gain / objective gain if applicable
- OOD score or domain-membership status

#### ExecutionReceipt
- hardware capability-manifest version
- actual parameters reached, not merely commanded values
- timestamps and environment state
- device calibration state
- deviations, retries, intervention, fault/recovery events
- sample/material identity chain

#### RawMeasurementReceipt
- raw bytes/hash
- instrument and calibration identity
- acquisition settings
- measurement uncertainty
- sample identity
- environmental conditions
- preprocessing status = `RAW`

#### AnalysisReceipt
- analysis code/model version
- training-data/version identity
- preprocessing transform hashes
- uncertainty and calibration method
- OOD/ambiguity diagnostics
- candidate interpretations, not only the top prediction
- fit-quality metrics and applicability-domain checks

#### ClaimProposal
- claim type: `OPTIMIZATION | SYNTHESIS | COMPOSITION | STRUCTURE | NOVELTY | MECHANISM | SCALE_TRANSFER | REPRODUCIBILITY`
- exact supporting receipts
- exact contradictory receipts
- scope and scale
- evidence class
- confidence/uncertainty
- unresolved alternatives

#### ClaimDisposition
- `VERIFIED_BOUNDED`
- `SUPPORTED_NOT_UNIQUE`
- `INCONCLUSIVE`
- `REJECTED`
- `REVOKED_OR_CORRECTED`
- `SIMULATION_ONLY`

### 3. Mandatory independent gates

1. **Proxy gate** — a proxy objective can optimize the loop, but the target property remains unverified until an independent/direct assay supports it.
2. **Identity gate** — one measurement modality cannot certify identity if known degeneracy/order-disorder ambiguity remains unresolved.
3. **Novelty gate** — `new_to_model`, `new_to_repository`, `new_to_training_set`, and `new_to_science` are separate claims.
4. **Leakage gate** — any target or near-equivalent present in model training/evaluation data downgrades a novelty/generalization claim until independently resolved.
5. **Scale gate** — microscale objective values and preparative-scale isolated outcomes are stored separately; scale transfer requires a new execution/measurement receipt.
6. **Mechanism gate** — feature importance, SHAP, surrogate sensitivity, or correlation cannot alone produce a causal mechanism claim.
7. **Correction gate** — post-publication correction or later contradictory evidence must update claim disposition while preserving the original record and provenance.
8. **OOD/ambiguity gate** — measurement-analysis models must fail closed on OOD, non-identifiable, multi-answer, or poorly calibrated states.
9. **Capability gate** — execution can use only hardware actions and domains declared by an authenticated capability manifest and supported by task-specific proficiency evidence.
10. **Reproducibility gate** — champion conditions require independent repeat/replicate evidence appropriate to the claim; model convergence alone is insufficient.

### 4. Claim-level evidence hierarchy

A single experiment may support different claim levels independently:

- `EXECUTION_OCCURRED`
- `MEASUREMENT_OBSERVED`
- `OBJECTIVE_IMPROVED_WITHIN_DOMAIN`
- `TARGET_PROPERTY_VERIFIED`
- `PRODUCT_IDENTITY_SUPPORTED`
- `PRODUCT_IDENTITY_UNIQUE`
- `NOVEL_TO_SCIENCE`
- `MECHANISM_CAUSALLY_SUPPORTED`
- `SCALE_TRANSFER_VERIFIED`
- `CROSS-LAB_REPRODUCED`

Brahma must never promote higher levels automatically from lower levels.

---

## Integration with existing Project OM contracts

- **EAC** controls what physical/digital action may be proposed and executed.
- **AFOG/HSAC/BDC/MSTC/NIDEC** define domain-specific scientific semantics.
- **ALVEC** governs the closed-loop evidence lifecycle and claim promotion across all of those domains.
- **Vishnu** should consume `ClaimProposal + supporting receipts + contradictions` and issue an independent `ClaimDisposition`.
- **Mahesh** should terminate/contain loops when repeated ambiguous/OOD outcomes, calibration failure, unsafe capability drift, or evidence-quality degradation crosses policy thresholds.

ALVEC therefore acts as the missing interface between autonomous experimentation and evidence-backed scientific acceptance.

---

## Simulation-only benchmark proposal

Benchmark ID: `ALVEC-SDL-001`

Required adversarial cases:
1. A-Lab-style structural assignment remains `INCONCLUSIVE` when the measurement cannot resolve ordered vs disordered alternatives.
2. `new_to_prediction_platform` cannot promote to `new_to_science`.
3. Training-set contamination invalidates a clean generalization/novelty claim.
4. A PLQY proxy improvement does not become absolute PLQY until independently assayed.
5. Online optimizer R² and cross-validated digital-twin R² cannot be mixed as if they measured the same thing.
6. SHAP feature importance cannot become causal mechanism evidence without an intervention or other causal test.
7. Microscale inline yield cannot become preparative isolated yield without scale-up evidence.
8. A synthetic-trained SAXS model must emit OOD/ambiguous when applicability-domain or multi-answer checks fail.
9. A simulated closed-loop campaign cannot be labeled experimental closed-loop validation.
10. A robot proficiency score or standards proposal cannot authorize an unsupported physical task.
11. A corrected claim must retain the superseded claim and link the correction; history cannot be overwritten.
12. A model optimum at an experimental boundary must be labeled `CONSTRAINT_LIMITED` rather than global optimum.
13. Missing raw measurement bytes prevent high-confidence claim promotion.
14. Uncalibrated instrument state invalidates quantitative claim promotion.
15. Replicate failure or material disagreement downgrades a champion result rather than being silently discarded.

All benchmark execution remains simulation-only.

---

## Prioritized implementation sequence

1. Implement ALVEC record schemas without physical connectors.
2. Add immutable correction/revocation linkage and claim-state transitions.
3. Build a deterministic mock autonomous-lab loop with synthetic measurements, drift, OOD cases, multi-answer inverse problems, and simulated training leakage.
4. Run `ALVEC-SDL-001` adversarial tests.
5. Integrate ALVEC receipts with the existing EAC simulation interface.
6. Add Vishnu claim-verification adapters that reason over raw/analysis/proxy/identity evidence separately.
7. Add Mahesh abort policies for stale calibration, repeated OOD, capability mismatch, and evidence-quality collapse.
8. Only after Phase 1 trust/provenance gates pass should any real instrument adapter be considered separately.

---

## What remains hypothetical or unproven for Project OM

- Project OM has not run a physical self-driving laboratory.
- Project OM has not synthesized or discovered a material.
- Project OM has not independently reproduced A-Lab, PoLARIS, RoboChem-Flex, or the SAXS work.
- ALVEC is an implementation specification derived from literature, not an experimentally validated Project OM capability.
- Universal autonomous experimentation across chemistry, materials, biology, atomic manipulation, and nuclear domains remains hypothetical.

## Highest-value next research questions

1. How should claim-specific metrology requirements be represented so that different domains can demand different measurement modalities and independent assays?
2. How should Vishnu represent structural non-identifiability when multiple physical models fit one measurement equally well?
3. What calibration and OOD guarantees are sufficient before an analysis model can feed a closed-loop optimizer without human review?
4. How should inter-laboratory reproducibility be represented when hardware, calibration chains, and environmental conditions differ?
5. Which open command/information-model standards are mature enough to map into a future authenticated Project OM hardware-capability manifest without coupling Brahma to a single vendor ecosystem?
