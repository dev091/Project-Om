# Project OM Research Pass — Atomistic Simulation Evidence & Applicability Contract (ASEAC) v0.1

Date: 2026-09-13
Status: RESEARCH SPECIFICATION / SIMULATION-ONLY
Physical execution authorized: NO
Production Brahma modification authorized in this pass: NO

## Why this pass

Project OM already has evidence contracts for atomic operations (EAC/AFOG), chemistry (CRNC), material-state realization (MSRDC), metrology (MTUCC), autonomous-lab claim verification (ALVEC), matter sourcing/transmutation (MSTC/NIDEC), self-assembly (HSAC), biological development (BDC), and quantum-state/physical-transport semantics (QSPTC). A remaining implementation gap sits underneath several of them: **how much trust may Brahma place in an atomistic simulation before using it to rank a route, declare a barrier, predict a defect/property, or authorize a downstream claim?**

Modern universal machine-learned interatomic potentials (uMLIPs) can extend atomistic simulations to time/length scales that direct first-principles calculations cannot routinely reach. The literature also shows systematic failure modes: near-equilibrium training can soften high-energy parts of a potential-energy surface, low energy/force error can coexist with poor phonons or barriers, numerically stable trajectories can disagree with mechanical properties or experiment, search efficiency can decouple from energetic fidelity, and raw uncertainty scores can be badly miscalibrated under distribution shift.

This pass therefore defines a fail-closed contract between **reference electronic-structure evidence**, **surrogate atomistic models**, and **downstream Project OM claims**. The central rule is:

> A fast atomistic model predicts relative to a specific learned/reference data-generating process; it does not automatically predict physical reality. Validation must be task-, state-, reference-method-, scale-, and domain-specific.

No Project OM physical capability is claimed here.

## Evidence reviewed

### 1. Reproducible DFT still requires pinned numerical and methodological context

**Authoritative methodology source:** E. Bosoni et al., “How to verify the precision of density-functional-theory implementations via reproducible and universal workflows,” *Nature Reviews Physics* 6, 45–58 (2024), DOI: 10.1038/s42254-023-00655-3.

**Method/evidence**
- The work constructs a verification protocol across the periodic table and reports a reference dataset of 960 equations of state cross-checked between two all-electron codes before comparison with nine pseudopotential-based approaches.
- The authors emphasize common automated workflows, full numerical/methodological provenance, and property-specific applicability of reference datasets.
- The workflow/data provenance is openly available through AiiDA/Materials Cloud.

**What was actually established**
- DFT implementation precision can be made highly reproducible when the code, workflow, numerical settings, and target property are explicitly controlled.
- A reference dataset valid for one property or computational setup must not silently be treated as universal ground truth for another.

**What this does not establish**
- Agreement between DFT implementations is not the same thing as exact agreement with nature.
- A surrogate that accurately reproduces one DFT level therefore inherits the reference model’s scientific scope and approximations unless separately anchored to experiment.

**Project OM boundary**
Every first-principles reference used to validate a surrogate requires a `ReferenceMethodRecord`: code/version, exchange-correlation functional, pseudopotential or all-electron method, +U choices, dispersion/SOC/magnetism treatment, cutoffs/basis settings, k-point sampling, convergence criteria, charge/spin state, boundary conditions, workflow hash, and target property.

### 2. CHGNet demonstrates the scale and value of universal pretrained atomistic models — computationally

**Primary source:** B. Deng et al., “CHGNet as a pretrained universal neural network potential for charge-informed atomistic modelling,” *Nature Machine Intelligence* 5, 1031–1041 (2023), DOI: 10.1038/s42256-023-00716-3.

**Method actually used**
- CHGNet was trained on the Materials Project Trajectory dataset extracted from approximately 146,000 inorganic materials.
- The reported training corpus contains 1,580,395 atom configurations with energies, roughly 49.3 million force labels, 14.2 million stress labels, and about 7.94 million site magnetic moments.
- Reported held-out errors with magnetic-moment training were about 30 meV/atom for energy, 77 meV/Å for forces, 0.348 GPa for stress, and 0.032 μB for magnetic moments.
- The paper demonstrates long-time computational applications including LiMnO2 phase transformation, LiFePO4 finite-temperature phase behavior, and lithium diffusion in garnet conductors, with selected DFT and experimental comparisons.

**Evidence quality**
Peer reviewed; the model and training approach are public/reproducible enough to serve as a foundational computational reference.

**Critical scope boundary**
The training set is heavily tied to Materials Project GGA/GGA+U relaxation/static workflows. The model is therefore not a universal experimental truth engine. Its successful long-time simulations demonstrate computational reach, not physical fabrication or experimental discovery by Project OM.

### 3. Near-equilibrium pretraining produces systematic softening in high-energy/OOD regions

**Primary source:** B. Deng et al., “Systematic softening in universal machine learning interatomic potentials,” *npj Computational Materials* 11, 9 (2025), DOI: 10.1038/s41524-024-01500-6.

**Method actually used**
The authors benchmarked M3GNet, CHGNet, and MACE-MP-0 against DFT on tasks that depart from ordinary relaxed bulk structures:
- 147 surfaces across 29 chemical systems;
- point defects across 32 chemical systems;
- solid-solution energetics;
- 470 Mg-ion migration pathways in 110 structures;
- harmonic phonons for 229 materials;
- general high-energy configurations.

**What was demonstrated computationally**
- The three tested uMLIPs showed systematic energy/force underprediction in many high-energy and low-coordination regimes.
- For the reported Mg migration benchmark, the barrier MAEs against DFT were about 0.34 eV for MACE, 0.39 eV for CHGNet and 0.49 eV for M3GNet, with most barriers underestimated.
- More than 90% of the 229-material phonon set showed lower maximum phonon frequency than the DFT reference for the tested models.
- The authors trace the effect primarily to insufficient curvature/high-energy sampling in near-equilibrium-heavy pretraining data.
- Local fine-tuning or even a simple local correction can remove a large systematic component in a **specific chemical system**.

**Boundary that matters to Brahma**
A successful correction in one chemical system is not evidence for a universal global correction. `NEAR_EQUILIBRIUM_VALIDATED` cannot be promoted to `DEFECT_VALIDATED`, `BARRIER_VALIDATED`, `SURFACE_VALIDATED`, or `HIGH_ENERGY_VALIDATED` without task-specific evidence.

### 4. Energy/force accuracy near equilibrium does not guarantee phonon/second-derivative fidelity

**Primary source:** A. Loew et al., “Universal machine learning interatomic potentials are ready for phonons,” *npj Computational Materials* 11, 178 (2025), DOI: 10.1038/s41524-025-01650-1.

**Method actually used**
- Seven universal models were benchmarked against roughly 10,000 ab initio phonon calculations.
- The analysis separately assessed structural relaxation and harmonic vibrational properties.

**What was demonstrated computationally**
- Some uMLIPs produced high-quality harmonic phonons, while others were inaccurate despite strong energy/force performance near dynamical equilibrium.
- In the tested ORB and eqV2-M versions, forces were direct model outputs rather than gradients of the predicted energy; the paper reports excellent equilibrium geometry but poor/often imaginary phonons and attributes the issue to non-conservative force behavior for small displacements.
- MatterSim-v1 and, to a lesser extent, SevenNet-0 performed very strongly on the phonon benchmark.

**Project OM boundary**
Brahma must track the derivative order and conservation properties required by a task. Energy MAE cannot certify forces; force MAE cannot certify Hessians/phonons; and direct force heads require an explicit energy-conservation/integrability check before they support tasks that assume a conservative potential.

### 5. 2026 experiment-grounded benchmarking reveals a simulation-to-reality gap

**Primary source:** S. Mannan et al., “UniFFBench: evaluating universal machine learning force fields against experimental measurements,” *Nature Computational Science* 6, 894–906 (2026), DOI: 10.1038/s43588-026-01019-4.

**Method actually used**
- UniFFBench evaluates six state-of-the-art universal force fields using MinX, a dataset of more than 1,500 mineral systems spanning 85 elements.
- The benchmark includes experimentally reported structures/properties and regimes extending to 0–5,000 K and 0–1,000 GPa, including partial occupancy and disorder.
- Tasks include density/structure behavior, temporal simulation stability, elastic/mechanical properties and bond-length behavior.
- Source data and benchmark code are released.

**What was demonstrated**
- Strong computational-benchmark performance did not reliably translate to experimental-material accuracy.
- The paper reports a substantial “reality gap”; even the best tested model exceeded the density-error threshold the authors considered necessary for practical applications.
- Simulation stability and mechanical-property accuracy were disconnected in important cases; errors correlated strongly with representation in training data.

**Critical distinction**
This is experimental **validation data used to evaluate simulations**. It is not an experiment performed by the models, and it does not make every prediction of a high-ranked model experimentally verified.

**Project OM boundary**
For a physical-material claim, `REFERENCE_DFT_MATCHED` and `EXPERIMENTALLY_CORROBORATED` are separate evidence states. Whenever suitable experimental reference data exist, a reality-gap check is required before a surrogate prediction is elevated to a physical-property claim.

### 6. Structural-search skill, static energy accuracy and long-time dynamics are separable capabilities

**Primary source:** J. Xu et al., “Benchmarking universal machine learning interatomic potentials for supported nanoparticles: decoupling energy accuracy from structural exploration,” *npj Computational Materials* 12, 189 (2026), DOI: 10.1038/s41524-026-02043-8.

**Method actually used**
- Multiple universal models and a domain-specific deep potential were tested on Cu nanoparticles supported on Al2O3 surfaces.
- The study compares binding energies with DFT, global low-energy structure searches, and finite-temperature MD.
- For Cu13/Al2O3, 20-ps MLIP trajectories were compared with available AIMD on MSD/RDF observables; longer MLIP simulations were then cross-compared because equivalent long AIMD references were not available.

**What was demonstrated computationally**
- MACE-OMAT achieved strong binding-energy performance in this system.
- MatterSim could sometimes locate very stable structures despite worse absolute binding-energy behavior, showing that **exploration ability and preset energy error are not the same metric**.
- Some 20-ps dynamics observables agreed reasonably with AIMD, but the authors state that the longer-time regime lacks direct AIMD truth and that even 100-ps trends remain too short for reliable quantitative diffusion/MSD conclusions.
- The domain-specific potential was roughly two orders of magnitude faster than the tested MACE-based universal models in the reported performance comparison.

**Project OM boundary**
A model can be useful as a candidate generator even if it is not accurate enough to certify candidate energies. Conversely, low static energy error does not certify global search completeness or long-time kinetics. Brahma must maintain separate `EXPLORATION_SCORE`, `ENERGY_FIDELITY`, `FORCE_FIDELITY`, `DYNAMICS_FIDELITY`, and `LONG_TIME_OBSERVABLE_VALIDATION` fields.

### 7. 2026 elemental benchmarking confirms that smoothness/robustness can decouple from physical fidelity

**Primary source:** H. Tahmasbi et al., “Benchmarking universal machine learning interatomic potentials on elemental systems,” *npj Computational Materials* 12, 251 (2026), DOI: 10.1038/s41524-026-02251-2.

**Method actually used**
- Equation-of-state tests probe near-equilibrium volumes, bulk moduli and PES curvature.
- Extensive Minima Hopping searches probe far-from-equilibrium exploration, recovery of known minima, energetic ordering and numerical instability.
- Models include MACE-, PET- and MatterSim-family potentials plus a balanced unary diagnostic model.

**What was demonstrated computationally**
- Performance varies strongly by chemical group even in elemental systems.
- Most tested models struggled to faithfully reproduce fine energetic ordering of discovered minima.
- Smoother PES behavior improved convergence but did not guarantee a more accurate energetic landscape or correct minima.
- The authors explicitly restrict the conclusions to unary systems; unary success is necessary but insufficient for multicomponent universality.

**Project OM boundary**
`NUMERICALLY_STABLE`, `SEARCH_EFFICIENT`, `STRUCTURE_RECOVERED`, and `ENERGETICALLY_CORRECT` must be distinct states. Benchmark scope must not transfer from unary to mixed chemistry without evidence.

### 8. Uncertainty scores require empirical calibration; raw model confidence is not error

**Primary source:** C. H. Ho, C. Ortner and Y. Wang, “Flexible uncertainty calibration for machine-learned interatomic potentials,” *npj Computational Materials* (2026), DOI: 10.1038/s41524-026-02080-3.

**Method actually used**
- A post-hoc environment-dependent calibration model is applied to MACE-MP-0 uncertainty estimates.
- Tests include ionic crystals, catalytic surfaces, high-entropy alloys and an Open Molecule subset with a strong composition and exchange-correlation-functional shift.

**What was demonstrated computationally**
- Baseline LLPR uncertainty could correlate poorly with actual force errors; on one LiCl example Spearman correlation improved from 0.386 to 0.589 after flexible calibration.
- On the strongly shifted Open Molecule test, the baseline uncertainty collapsed to a narrow range while the flexible calibration tracked actual errors better.
- Calibration behavior improved rapidly with modest calibration data, with one reported study plateauing in coverage behavior at roughly 25 configurations and correlation behavior around roughly 50 configurations.

**Limitations stated by the evidence**
- The calibration is relative to the available reference labels; it does not convert DFT-reference error into experimental truth.
- Calibration gain depends on structure in the error distribution and the representativeness of calibration data.
- Energy, force and stress uncertainties are separate quantities and are not automatically jointly calibrated.

**Project OM boundary**
`PREDICTED_UNCERTAINTY` is not `ACTUAL_ERROR`. Any uncertainty value used as an authorization or active-learning gate must carry its calibration set, target observable, reference level, empirical coverage/error metric, and distribution-shift status.

## ASEAC v0.1 architecture

### Core evidence chain

`ScientificQuestion -> ReferenceMethodRecord -> SurrogateModelRecord -> SimulationTaskScope -> ApplicabilityAssessment -> SimulationReceipt -> UncertaintyEvidence -> ReferenceCrossCheck -> ExperimentalCrossCheckIfApplicable -> ClaimDisposition`

A surrogate-only result cannot skip directly to `EXPERIMENTALLY_DEMONSTRATED`.

### Required typed objects

#### `ReferenceMethodRecord`
- method family (`DFT`, wavefunction/QMC, empirical reference, experimental observable, other);
- code and version;
- exchange-correlation functional or Hamiltonian definition;
- pseudopotential/all-electron/basis identity and version;
- +U, dispersion, SOC, relativistic and magnetism settings where relevant;
- charge/spin/electron-count state;
- cutoffs/basis/convergence settings;
- k-point/smearing/finite-size choices;
- temperature/pressure treatment;
- workflow/input/output hashes;
- property/measurand for which the reference is valid.

#### `SurrogateModelRecord`
- model family and exact checkpoint/version/hash;
- architecture/version;
- training dataset identities and versions;
- label-generating reference methods;
- elemental/compositional coverage;
- sampled configuration/energy/temperature/pressure regimes;
- whether force = negative energy gradient;
- supported outputs and derivative order;
- public code/weights availability and licence;
- known benchmark failures/corrections.

#### `SimulationTaskScope`
- target composition/species/isotopes where relevant;
- phase/defect/surface/interface/chemical environment;
- equilibrium versus far-from-equilibrium classification;
- target observable (`ENERGY`, `FORCE`, `STRESS`, `BARRIER`, `PHONON`, `DIFFUSION`, `FREE_ENERGY`, `STRUCTURE_SEARCH`, etc.);
- derivative order required;
- T/P/field/boundary conditions;
- atom count, time span, timestep and ensemble;
- precision/tolerance required by downstream decision.

#### `ApplicabilityAssessment`
- training-domain overlap evidence;
- OOD indicators and method;
- chemical/structural/thermodynamic shift flags;
- reference-method shift flag;
- high-energy/rare-event exposure;
- model-specific benchmark evidence for this task;
- `IN_SCOPE`, `BORDERLINE`, `OOD`, or `UNKNOWN` disposition.

#### `UncertaintyEvidence`
- uncertainty method/version;
- observable covered;
- calibration/reference dataset;
- calibration/reference method;
- coverage/correlation/reliability metric;
- target distribution;
- transfer evidence if XC functional or chemistry shifts;
- explicit statement that uncertainty is an estimate, not actual error.

#### `SimulationReceipt`
- input structure/state hash;
- model/reference method hash;
- software/environment versions;
- random seeds;
- full boundary/ensemble/integrator settings;
- trajectory/output hashes;
- numerical stability events;
- conservation/integrability tests where required;
- no silent mutation of model/checkpoint/settings.

#### `ReferenceCrossCheck`
- selected configurations/transition states/perturbations re-evaluated at pinned reference level;
- task-matched metrics, not generic energy/force MAE alone;
- barrier/path checks for kinetics;
- Hessian/phonon checks for vibrational claims;
- finite-temperature observable checks for dynamics;
- pass/fail threshold chosen before claim promotion.

#### `ExperimentalCrossCheck`
- experimental measurand/condition identity;
- MTUCC traceability/uncertainty reference when available;
- sample/material-state equivalence through MSRDC;
- comparison metric and uncertainty;
- whether the evidence corroborates or contradicts the simulation.

## Claim states

1. `MODEL_PREDICTION_UNCHECKED`
2. `MODEL_PREDICTION_SCOPE_SCREENED`
3. `MODEL_PREDICTION_CALIBRATED_UQ`
4. `REFERENCE_METHOD_CROSSCHECKED`
5. `REFERENCE_SIMULATION_VERIFIED_FOR_TASK`
6. `MULTI_MODEL_OR_MULTI_METHOD_CORROBORATED`
7. `EXPERIMENTALLY_CORROBORATED_FOR_MEASURAND`
8. `OUT_OF_SCOPE_OR_UNSUPPORTED`

No state automatically promotes to the next. In particular:
- `REFERENCE_SIMULATION_VERIFIED_FOR_TASK` is **not** an experimental demonstration;
- `EXPERIMENTALLY_CORROBORATED_FOR_MEASURAND` applies only to the specific measured property/state/conditions;
- successful candidate generation does not certify candidate ordering or physical realizability.

## Required fail-closed gates

1. Low energy MAE must not be used as proof of phonon, barrier, diffusion, defect or surface accuracy.
2. Stable MD must not be treated as quantitatively correct dynamics without observable-level validation.
3. Near-equilibrium validation must not certify high-energy transition states or rare events.
4. PBE-trained/reference models must not silently claim r2SCAN, hybrid-functional, QMC or experimental accuracy.
5. Mixed reference levels require explicit head/reference reconciliation; inconsistent labels cannot be silently merged.
6. Direct force outputs that are not energy gradients require task-specific non-conservativity checks before use in conservative-PES applications.
7. A model-generated structure is a candidate, not a DFT-stable or experimentally realizable material.
8. Search efficiency/smoothness cannot be used as a proxy for energetic fidelity.
9. Strong energetic fidelity on a preset set cannot be used as a proxy for global-search completeness.
10. Unary/elemental benchmark success cannot certify multicomponent chemistry.
11. A local fine-tuning correction may not be generalized outside its validated chemical/configurational domain.
12. Raw uncertainty/confidence is not actual error and may not authorize an action without calibration evidence.
13. Low calibrated uncertainty does not erase reference-method/model-form error relative to experiment.
14. A short AIMD match cannot certify a long-time diffusion coefficient or rare-event rate.
15. Cross-model agreement without a common external reference is corroboration, not truth.
16. A DFT implementation agreement/precision result does not prove experimental accuracy.
17. Missing model checkpoint, training/reference provenance, or critical numerical settings causes fail-closed disposition.
18. Model/software update invalidates cached applicability evidence unless compatibility is explicitly demonstrated.
19. OOD/UNKNOWN task state cannot be silently coerced to IN_SCOPE.
20. Physical/fabrication claims require downstream MSRDC/MTUCC/ALVEC evidence even when simulation evidence is strong.

## Concrete Project OM implementation work

### Architecture changes

1. Add ASEAC objects as a simulation evidence layer used by AFOG, CRNC and MSRDC before any simulated route/property result can support a physical claim.
2. Give Vishnu separate verifiers for `reference_method_precision`, `surrogate_task_accuracy`, `uncertainty_calibration`, and `experimental_reality_gap` rather than one generic `simulation_valid` flag.
3. Give Brahma a two-stage simulation strategy:
   - **exploration model** for candidate generation and broad search;
   - **verification model/reference** for task-specific re-evaluation of selected candidates.
4. Require reference-level re-evaluation of high-consequence states: defects, surfaces, transition states, reaction pathways, high strain, unusual coordination and proposed actuator/fabrication endpoints.
5. Integrate `ExperimentalCrossCheck` with MSRDC + MTUCC whenever an observable is later measured physically.

### Candidate software experiments — simulation only

A. **Softened-PES adversarial toy model**
- Construct an analytic double-well reference PES and a deliberately softened surrogate.
- Make both agree near minima but differ at the saddle.
- Verify that an energy/force-near-minimum pass cannot promote the barrier claim.

B. **Conservativity test**
- Compare an energy-gradient force field with a deliberately non-conservative vector field around a closed loop.
- Require non-zero loop work to block phonon/conservative-MD promotion.

C. **OOD calibration test**
- Generate in-domain and shifted synthetic configurations.
- Feed deliberately overconfident raw UQ plus a calibrated UQ variant.
- Verify `UNKNOWN/OOD` and calibration provenance are preserved.

D. **Search-versus-fidelity test**
- Give one surrogate a smooth but wrongly ordered PES and another a rougher but correctly ordered PES.
- Confirm search convergence and energetic fidelity are scored independently.

E. **Short-time versus long-time test**
- Make two stochastic models match a short observable but diverge in a long-time transport statistic.
- Verify short-time agreement cannot certify the long-time claim.

These are harmless software tests only; they do not authorize or execute laboratory, fabrication, beam, biological, nuclear, antimatter, or quantum hardware operations.

## Integration with previous Project OM contracts

- **AFOG/EAC:** atomic-operation transition probabilities may use surrogate simulations only after ASEAC scope/verification is recorded; experimental transition counts remain higher-priority evidence when available.
- **CRNC:** computed reaction pathways/barriers remain `COMPUTATIONALLY_REACHABLE` until task-matched reference and experimental evidence promote them.
- **MSRDC:** predicted phase/defect/property state remains a computational candidate; realizability and physical state identity are separate.
- **MTUCC:** experimental comparison requires measurand, calibration, uncertainty and decision-rule provenance.
- **ALVEC:** autonomous optimization may use a surrogate as a proposal engine but cannot turn model convergence into scientific claim verification.
- **MSTC/NIDEC/QSPTC:** nuclear/particle/quantum claims require their own evidence contracts; an atomistic MLIP cannot bridge those domains by extrapolation.

## Evidence labels for this pass

- **Experimentally demonstrated by Project OM:** NONE.
- **Experimentally measured external reference used by literature:** yes, especially UniFFBench’s mineral/property comparisons; these are external data, not Project OM experiments.
- **Peer-reviewed computational demonstration:** CHGNet applications; systematic-softening benchmarks; phonon benchmark; supported-nanoparticle benchmark; 2026 elemental minima/EOS benchmark; flexible-UQ benchmark.
- **Authoritative methodological guidance:** DFT implementation verification/provenance work by Bosoni et al.
- **Project OM implementation in this pass:** docs/data-only ASEAC specification plus simulation-only adversarial benchmark manifest. No production Brahma code or physical adapter modified.

## Highest-priority next questions

1. Which exact atomistic simulator(s) should become Brahma’s **exploration-only** default for each domain, and what benchmark evidence supports each choice?
2. What minimum reference-level spot-check policy is sufficient for AFOG atomic transitions, CRNC reaction barriers and MSRDC defect/phase claims?
3. Can a single calibrated UQ interface cover energies, forces, stresses, barriers and derived observables, or must each be independently calibrated?
4. How should Brahma detect reference-level mismatch when a foundation model was trained on mixed GGA/GGA+U/PBEsol/r2SCAN or multi-head data?
5. What experimentally grounded atomistic benchmarks most directly overlap the first physical material system Project OM would ever attempt to verify?
6. How should long-time kinetic claims be bounded when reference AIMD is too short or computationally unavailable?

Until those gates are implemented and validated, Project OM must describe uMLIP/DFT results as **simulation evidence**, not as proof of physical fabrication, material identity, reaction success or experimentally demonstrated capability.
