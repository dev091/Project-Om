# Research cycle: experimental design, information gain, and model discrimination

Date: 2026-09-14 UTC. Scope: primary-literature review plus an implementation-ready, **simulation-only** Project OM contract for choosing the next observation/intervention when multiple scientific hypotheses remain compatible with current evidence. This note does **not** authorize physical experimentation, chemical synthesis, biological perturbation, reactor operation, fabrication, instrument control, autonomous hardware, or production deployment. It does not claim Project OM has physically run an experiment, discovered a mechanism, or demonstrated a new scientific capability.

## Why this pass

The preceding IMDISC pass established that dimensional validity, predictive sufficiency, environment invariance, causal identification, and physical transfer validation are different evidence states. Its highest-value unresolved question was operational:

> Given competing mechanism hypotheses, which *next* observation or bounded intervention would distinguish them most efficiently, and when should Brahma refuse to choose because the expected value of another experiment is too model-dependent or physically unjustified?

A planner that simply maximizes a generic acquisition score is scientifically unsafe. `EXPECTED_INFORMATION_GAIN` is an expectation under a specified model/prior/noise model; it is not the information actually obtained. `EXPECTED_IMPROVEMENT` is an optimization objective; it is not necessarily useful for mechanism discrimination. Offline replay over an existing experimental database is not a newly executed experiment. A placeholder value for a pending asynchronous experiment is not an observation. A high information-gain design inside a misspecified closed model family can efficiently become overconfident in the wrong explanation.

This pass therefore introduces:

`ScientificQuestion -> CompetingHypothesisSet -> QuantityOfInterest -> DesignSpace -> ObservationAndNoiseModel -> UtilityTarget -> PredictiveOutcomeDistribution -> ExpectedUtilityEstimate -> ModelDiscrepancyAndOODCheck -> FeasibilityCostRiskPerturbationBudget -> DesignChoice -> ExecutionAuthorizationGate -> ObservationReceipt -> PosteriorUpdate -> RealizedInformationGain -> DiscriminationDisposition -> IMDISC/PSATC handoff`

No stage automatically promotes to the next. In particular:

`EXPECTED_INFORMATION_GAIN != REALIZED_INFORMATION_GAIN != MODEL_DISCRIMINATION != CAUSAL_IDENTIFICATION != PHYSICAL_VALIDATION`.

## Primary literature reviewed

### A. Box & Hill: sequential experiments for mechanism discrimination are a different task from ordinary prediction

G. E. P. Box and W. J. Hill, *Discrimination Among Mechanistic Models*, **Technometrics 9(1), 57-71 (1967)**. DOI: 10.1080/00401706.1967.10490441.

Evidence status: **peer-reviewed foundational statistical methodology**.

Box and Hill explicitly distinguish research whose purpose is to discover a mechanism/model from work whose purpose is merely to estimate process output over an input region. When several mechanistic models remain plausible, they develop a sequential procedure in which the next process condition is selected to make the rival models maximally distinguishable given the accumulated evidence.

Project OM implication: Brahma must bind every acquisition function to an explicit epistemic objective. A design chosen to maximize yield, expected improvement, predictive variance reduction, parameter precision, model discrimination, or downstream decision utility answers a different question. One objective may be useful for another, but there is no automatic equivalence.

### B. 2026 adaptive Bayesian design for surfactant CMC: genuine adaptive physical measurements, but the efficiency comparator is simulated

M. Hammond, Q. Ke, A. Deshwal, C. M. Simon and A. Bain, *Adaptive, Bayesian Experimental Design to Efficiently Determine the Critical Micelle Concentration of a Surfactant*, **Langmuir 42, 10325-10336 (2026)**. DOI: 10.1021/acs.langmuir.5c06514.

Evidence status: **peer-reviewed physical experiments plus model-based/simulated efficiency comparison**.

What was actually done:

- Two surfactants were used as experimental test cases: n-octyl-beta-D-thioglucopyranoside (OTG) and Triton X-100.
- Each adaptive campaign had a budget of nine surface-tension measurements.
- Surface tension was physically measured with the Wilhelmy-plate method.
- The inference model was a parametric thermodynamic surface-tension isotherm: Langmuir-Szyszkowski behavior below the CMC followed by a plateau at/above the CMC.
- The algorithm maintained a posterior over model parameters and selected the next concentration to maximize expected information gain specifically about the CMC.
- For OTG, the CMC prior support was deliberately broad (uniform over 0-30 mol/m^3); two endpoint measurements seeded the campaign and seven subsequent concentrations were chosen adaptively.

The paper reports that the adaptive design reached comparable posterior information with roughly two times fewer experiments for OTG and 1.5 times fewer for Triton X-100 than static log/uniform designs. However, this comparison is **not** a head-to-head set of equally repeated physical static campaigns: the static-design outcomes were simulated using a posterior-derived oracle. The adaptive measurements themselves are physical; the reported efficiency ratio is therefore `PHYSICAL_ADAPTIVE_SEQUENCE_WITH_MODEL_SUPPORTED_COMPARATOR`, not an experimentally measured universal factor-of-two efficiency law.

The authors also state the key failure mode directly: the Bayesian design assumes the true surface-tension isotherm lies within the chosen parametric family. If the model family is biased or incomplete, the selected experiments can be suboptimal and the final credible interval can miss the true CMC. The paper lists possible departures including intermolecular attractions, premicellar aggregation, nonideal adsorption/reorientation, and surface-active impurities.

Project OM implication: every EIG computation must retain the hypothesis/model family, prior, likelihood/noise assumptions, target quantity, numerical estimator, and model-discrepancy checks. Brahma must report comparator provenance separately from the provenance of the adaptive experiment itself.

### C. 2026 surrogate-accelerated Bayesian sequential experimental design: physical JSR integration plus explicit model-discrepancy handling

C. Liu et al., *Bayesian sequential experimental design for combustion kinetic models: A surrogate-assisted nonlinear framework with improved information gain*, **Combustion and Flame 284, 114610 (2026)**. DOI: 10.1016/j.combustflame.2025.114610.

Evidence status: **peer-reviewed computational method integrated with a semi-automated physical Jet-Stirred Reactor (JSR) platform**.

The SABSED framework uses artificial neural-network surrogates to accelerate kinetic simulations, reverse KL-based information calculations, ANN-assisted Hamiltonian Monte Carlo for posterior sampling, and a heteroscedastic Gaussian-process discrepancy model. The modified criterion (`EIG_GPR`) explicitly accounts for prediction-measurement discrepancy rather than assuming the mechanistic model and surrogate are exact.

The paper evaluates ammonia-combustion quantities including ignition-delay times, laminar burning velocities and species profiles. It reports that both EIG and EIG_GPR reduce predictive error/uncertainty within 20 design iterations in tested cases; in one LBV case EIG_GPR reached the chosen error target in five times fewer iterations than ordinary EIG. For newly designed JSR experiments, the design/optimization computation was reported about 15 times faster and completed in roughly 30 s on a single CPU core. The JSR implementation is an important step beyond purely offline acquisition studies.

Hard boundary: a discrepancy-aware acquisition function is still conditional on the represented discrepancy structure, surrogate domain, kinetic model family and observation model. Faster EIG evaluation does not establish mechanism completeness. The paper's multiple validation cases also have different evidence provenance; one should not silently treat every model-validation iteration as a newly run autonomous physical experiment.

Project OM implication: Brahma needs both `SURROGATE_APPLICABILITY` and `MODEL_DISCREPANCY` objects before an acquisition value may influence a claim-critical design.

### D. Quality-aware Bayesian optimization: raw-data validity can matter more than acquisition-score optimality

S. B. Harris, R. Vasudevan and Y. Liu, *Active oversight and quality control in standard Bayesian optimization for autonomous experiments*, **npj Computational Materials 11, 23 (2025)**. DOI: 10.1038/s41524-024-01485-2.

Evidence status: **peer-reviewed method; synthetic tests plus offline simulation using data from a prior autonomous pulsed-laser-deposition (PLD) campaign**.

The authors add a second GP that models whether raw observations are compatible with the scalarizer/analysis pipeline used by the primary GPBO. Synthetic tests show that distorted or invalid raw spectra can mislead ordinary Bayesian optimization even when a scalar score can still be computed.

For the WSe2 example, the underlying earlier PLD campaign physically explored four variables (pressure, substrate temperature, and laser energies on WSe2 and Se targets) and collected Raman spectra. In the 2025 Dual-GP paper itself, however, the key 4D comparison is **simulated exploration over an experimental-data-derived surrogate**: the final GP from the earlier PLD experiment acts as the response-surface ground truth, while a second GP approximates human quality rankings from 108 Raman spectra. The design space is discretized into 15^4 = 50,625 possible combinations; each simulated campaign takes 200 steps, or about 0.4% of the space.

This distinction matters. The paper provides strong evidence that quality/OOD control can improve autonomous-search logic, but the 200-step Dual-GP comparison is not 200 newly fabricated WSe2 films. Human quality scores can also introduce subjective variability, which the authors explicitly observed.

Project OM implication: an acquisition function may only consume measurements that pass ALVEC/MTUCC data-quality and applicability gates. A scalarizer must preserve links to raw data, and `OFFLINE_REPLAY_ON_EXPERIMENTAL_DATA` must remain distinct from `LIVE_CLOSED_LOOP_EXPERIMENT`.

### E. 2026 asynchronous Bayesian optimization: pending values are algorithmic placeholders, not observations

A. A. Volk, K. G. Reyes, J. G. Ethier and L. A. Baldwin, *Pessimistic asynchronous sampling in high-cost Bayesian optimization*, **Digital Discovery 5, 1613-1622 (2026)**. DOI: 10.1039/D5DD00477B.

Evidence status: **peer-reviewed computational/simulation study using synthetic functions and offline replay against an existing experimentally measured chemistry database**.

The study evaluates asynchronous Bayesian-optimization policies in which experiments can remain pending while new points are selected. The pending points are represented by temporary placeholder values (realistic/model-predicted, pessimistic constant-liar, random, ascending/descending pessimism, or lower-confidence-bound placeholders). Buffer lengths from one to ten emulate parallel experiments.

The main algorithmic benchmarks use simulated TriPeak ground-truth functions; many conditions use 200 randomized simulated campaigns. A second benchmark uses the previously measured Ahneman Buchwald-Hartwig cross-coupling database of roughly 4,000 nanomole-scale reactions as a discrete ground-truth lookup. The paper reports that the one-buffer pessimistic policy reached a known optimum in 60% fewer *simulated samples* than serial sampling on that lookup dataset.

No new cross-coupling reactions were physically executed for this 2026 algorithm comparison. The paper also states important assumptions behind wall-clock compression: experiments are treated as equal-duration, algorithm time and scheduling overhead are negligible, and parallel equipment can execute the queued work.

Project OM implication: `PENDING_EXPERIMENT_PLACEHOLDER` must never enter the evidence ledger as `OBSERVED_VALUE`. Asynchronous utility also needs explicit duration/resource/scheduler models; sample-efficiency and elapsed-time efficiency are separate metrics.

### F. 2026 batch diversity control: “experiments with Cu-Mg-Zn” in the abstract are algorithmic sampling of a CALPHAD-derived phase map

P. Zou, R. Tamura and K. Tsuda, *Bayesian diversity control for batch-based phase diagram determination*, **Digital Discovery 5, 1252-1256 (2026)**. DOI: 10.1039/D5DD00486A.

Evidence status: **peer-reviewed computational active-learning benchmark over a CALPHAD-computed phase diagram that had been compared with available experimental measurements**.

The method uses an uncertainty-weighted determinantal point process to select diverse batches automatically. For the Cu-Mg-Zn case, the target phase diagram used by the algorithm was calculated with CALPHAD, discretized on a 1% composition / 50 K grid, and contained 71 phase labels. Batch sizes of 5, 8, 10 and 12 were simulated until 300 total samples were selected.

The abstract's phrase “experiments with Cu-Mg-Zn” can therefore be misunderstood if read as a new robotic physical campaign. The study evaluates an active-learning method against a computational phase map whose fidelity is supported by prior comparisons; it is not itself evidence that 300 newly manufactured/characterized alloy samples were executed in closed loop.

Project OM implication: every design record needs an `EXECUTION_MEDIUM`: `PHYSICAL_NEW_MEASUREMENT | OFFLINE_EXPERIMENTAL_LOOKUP | SIMULATOR | ANALYTICAL_ORACLE | SURROGATE | HYBRID`. Acquisition performance must remain bound to that medium.

## Cross-paper synthesis

The literature supports a strict separation of at least five scientific objectives:

1. **Parameter estimation**: reduce uncertainty in a parameter such as CMC.
2. **Model/mechanism discrimination**: choose conditions where rival mechanistic models predict meaningfully different outcomes.
3. **Predictive model learning**: reduce response-surface error over a region.
4. **Optimization**: find a high-performing operating condition.
5. **Decision utility**: choose an experiment whose expected downstream value, including cost/risk/perturbation, is highest.

A design can be excellent under one objective and poor under another. The same acquisition number also has at least four provenance layers: the current posterior/model, predicted hypothetical outcomes, the expected utility integrated over those outcomes, and—only after a real or simulated outcome arrives—the realized update.

Brahma therefore must never collapse these into a scalar `experiment_value` without typed semantics.

## EDIGC v0.1 — Experimental Design & Information-Gain Contract

### 1. ScientificQuestionAndUtilityTarget

Required fields:

- `question_id`;
- exact quantity/claim to be learned;
- design objective: `PARAMETER_ESTIMATION | MODEL_DISCRIMINATION | RESPONSE_SURFACE_LEARNING | OPTIMIZATION | DECISION_UTILITY | OBSERVABILITY_GAIN`;
- downstream evidence gate this experiment is intended to unblock;
- utility functional and units/normalization;
- utility horizon: one-step or non-myopic;
- stopping criterion.

An acquisition function without an explicit epistemic/decision target is invalid.

### 2. CompetingHypothesisSet

Required fields:

- hypothesis/model IDs and immutable versions;
- prior probability/weight and its provenance;
- parameter priors and support;
- shared assumptions;
- mutually exclusive versus overlapping hypotheses;
- `UNKNOWN_OR_OTHER` mass or explicit open-world residual model;
- known omitted mechanisms;
- current IMDISC disposition for each hypothesis.

A closed hypothesis set may not be interpreted as proof that one included model is physically true.

### 3. DesignSpace

Required fields:

- controllable variables and units;
- feasible ranges and hard constraints;
- equipment/configuration identity if physical execution is ever considered;
- categorical/combinatorial constraints;
- forbidden/unsafe regions;
- expected duration/resource demand;
- whether the design point is interpolation, extrapolation, or OOD relative to calibration/training evidence.

### 4. ObservationAndNoiseModel

Required fields:

- measurand definition;
- observation model/likelihood;
- heteroscedasticity/censoring/missingness;
- calibration and raw-data quality state;
- replicate/correlation model;
- model-discrepancy term;
- surrogate applicability state;
- sensor saturation/detection limits;
- expected perturbation caused by measuring.

### 5. PredictiveOutcomeDistribution

For each candidate design, retain:

- hypothesis-conditional predictive distributions;
- posterior-predictive mixture;
- surrogate and numerical estimator identity;
- Monte Carlo/quadrature error;
- rare-event tail diagnostics;
- model-family disagreement;
- OOD warnings;
- timestamp/model version.

### 6. ExpectedUtilityEstimate

Required fields:

- acquisition criterion and exact mathematical target;
- `EXPECTED_INFORMATION_GAIN`, `EXPECTED_IMPROVEMENT`, `ENTROPY_REDUCTION`, `PREDICTIVE_VARIANCE_REDUCTION`, `MODEL_DISCRIMINATION_UTILITY`, or custom typed utility;
- expected value plus estimator uncertainty;
- prior sensitivity;
- dependence on model-discrepancy assumptions;
- cost-, time-, risk- and perturbation-adjusted utility;
- comparator policy/provenance;
- whether evidence is simulated, offline replay, or physically obtained.

Expected utility is never stored as an observation.

### 7. BatchAndPendingState

Required for parallel/asynchronous design:

- completed observations;
- running/pending designs;
- placeholder policy if used;
- explicit marker that placeholders are non-evidence;
- estimated completion-time distribution;
- resource/equipment conflicts;
- batch diversity/correlation diagnostics;
- redundancy penalty or rationale.

### 8. DesignChoiceReceipt

Immutable record containing:

- selected design(s);
- all candidate scores or a reproducible selection trace;
- constraints applied;
- model/prior versions;
- reason for selection;
- expected utility and uncertainty;
- execution medium;
- authorization state.

Allowed disposition before any new observation:

- `SIMULATION_ONLY_DESIGN_RECOMMENDATION`
- `OFFLINE_REPLAY_DESIGN_RECOMMENDATION`
- `PHYSICAL_EXECUTION_REQUIRES_SEPARATE_AUTHORIZATION`
- `NO_INFORMATIVE_SAFE_DESIGN_FOUND`
- `MODEL_FAMILY_TOO_UNCERTAIN_FOR_DESIGN`
- `OBSERVE_OR_CALIBRATE_BEFORE_DESIGN`

### 9. ObservationReceipt and RealizedInformationGain

After a result is available, the original expected-utility receipt remains immutable. A new observation/update record contains:

- execution medium;
- raw observation/evidence pointer;
- ALVEC/MTUCC quality disposition;
- realized result;
- posterior before/after;
- realized entropy/information change for the declared target;
- likelihood surprise / posterior-predictive residual;
- whether the observation increased evidence for `UNKNOWN_MODEL_RISK`;
- failed/censored/missing outcome handling.

`REALIZED_INFORMATION_GAIN` is computed only after an actual outcome in the declared execution medium; it cannot retroactively rewrite the expected score.

### 10. DiscriminationDisposition

Allowed states:

- `PARAMETER_UNCERTAINTY_REDUCED_WITHIN_MODEL`
- `RIVAL_MODELS_BETTER_SEPARATED`
- `MODELS_REMAIN_NON_IDENTIFIABLE`
- `ALL_TESTED_MODELS_MISSPECIFIED_OR_OOD`
- `OBSERVATION_QUALITY_INSUFFICIENT`
- `EVIDENCE_CONTRADICTS_DESIGN_MODEL`
- `STOPPING_CRITERION_MET_FOR_SCOPED_QUESTION`
- `ADDITIONAL_INFORMATION_REQUIRED`

Only evidence that passes the appropriate downstream scientific contract may be handed back to IMDISC/PSATC. None of these states means Project OM has physically demonstrated the mechanism.

## Fail-closed requirements

Brahma must reject or downgrade a design/claim when any of the following occurs:

- expected information gain is reported as realized information gain;
- optimization acquisition is relabeled as mechanism-discrimination evidence;
- a high EIG inside a closed/misspecified model family is treated as proof of truth;
- prior sensitivity is material but omitted;
- the comparator is simulated/offline while an efficiency factor is described as fully physical;
- a scalarizer accepts raw data known to be invalid/OOD;
- an offline replay over an experimental database is described as a newly executed autonomous experiment;
- a CALPHAD/simulation grid is described as newly manufactured/characterized physical samples;
- asynchronous placeholder values enter the measurement ledger;
- wall-clock speedup assumes equal durations/zero overhead but the assumption is omitted;
- correlated batch measurements are treated as independent evidence;
- model-discrepancy uncertainty is omitted when it materially changes the design;
- a surrogate is queried OOD without a fail-closed applicability gate;
- Monte Carlo/acquisition-estimator uncertainty is larger than the score differences but ignored;
- cost/risk/measurement perturbation constraints are absent for a consequential design;
- stale calibration/equipment state is reused after an instrument-state change;
- multiple Pareto objectives are collapsed into one “best” experiment without an explicit preference/utility model;
- adaptive stopping is used but uncertainty/reporting assumes a non-adaptive fixed design;
- simulated information gain is used as authorization for a physical experiment.

## Simulation-only implementation experiments

1. **Rival-mechanism discriminator**: construct two mechanisms that fit all baseline observations but diverge under a narrow set of interventions. Compare random sampling, expected improvement, predictive variance and model-discrimination EIG. The correct metric is expected posterior separation, not process yield.
2. **Prior-sensitivity adversary**: create two plausible priors that reverse the ranking of candidate experiments. Require a robust/minimax or sensitivity-aware design rather than hiding the dependence.
3. **Closed-world misspecification trap**: generate data from an omitted third mechanism while the planner considers only two wrong models. A high within-family EIG must eventually trigger `ALL_TESTED_MODELS_MISSPECIFIED_OR_OOD` through posterior-predictive residuals.
4. **Scalarizer-quality trap**: generate distinct raw spectra that collapse to the same scalar target, with one spectrum violating the scalarizer assumptions. Compare ordinary BO with quality-gated design.
5. **Adaptive-vs-static CMC toy model**: reproduce an adaptive CMC task, then deliberately violate the assumed isotherm model to show that narrow credible intervals can be confidently wrong. Keep physical-paper efficiency ratios separate from this simulation.
6. **Asynchronous pending-state simulator**: compare serial, realistic-placeholder and pessimistic-placeholder policies with unequal experiment durations and resource conflicts. Pending values remain non-evidence and wall-clock versus sample efficiency are reported separately.
7. **Batch-diversity simulator**: compare top-k uncertainty sampling against diversity-aware batching under strongly correlated nearby measurements; quantify duplicate information and effective batch information gain.
8. **Cost/perturbation-aware value-of-information**: allow a high-information observation to have high cost or perturbation. The policy must be able to return `ADDITIONAL_INFORMATION_REQUIRED`, `OBSERVE_OR_CALIBRATE_BEFORE_DESIGN`, or `NO_INFORMATIVE_SAFE_DESIGN_FOUND` rather than always selecting an experiment.

All eight are software/simulation experiments only.

## Integration with existing Project OM contracts

- **IMDISC** supplies competing mechanisms, open identifiability questions and discriminatory evidence needs.
- **MSEOC/BHSFC** supply observation models, sensor dependence, observability limits and perturbation costs for biological-state questions.
- **ASEAC** supplies surrogate/reference-method applicability and OOD states for atomistic design.
- **AFRSTC/EAC** supply action-state tracking and bounded execution semantics for any future physical actuator.
- **MTUCC** supplies calibration, traceability and measurement uncertainty.
- **ALVEC** validates execution/measurement/claim provenance and prevents autonomous execution from being mistaken for scientific verification.
- **PSATC/STMQC** consume only scoped, target-anchored evidence after the discrimination/validation question is actually resolved.

The implementation order should be:

`typed hypothesis/utility schemas -> expected-utility calculator -> estimator-uncertainty receipt -> prior/model-discrepancy stress tests -> batch/pending-state semantics -> realized-information update -> misspecification/OOD monitor -> IMDISC handoff`.

No physical adapter should be attached in this pass.

## Evidence labels used in this cycle

- **EXPERIMENTALLY_DEMONSTRATED:** adaptive physical CMC measurements; semi-automated JSR integration described by the cited combustion study; the earlier PLD measurements that underlie the Dual-GP offline benchmark; the historical Buchwald-Hartwig measurements used as a lookup dataset.
- **COMPUTATIONAL / OFFLINE-REPLAY:** Dual-GP 200-step WSe2 comparison; pessimistic-asynchronous TriPeak campaigns and chemistry-database replay; DPP-PDC sampling of the CALPHAD-derived Cu-Mg-Zn phase map; all Project OM experiments specified in this note.
- **LITERATURE-BACKED METHODOLOGY:** sequential mechanistic-model discrimination; Bayesian expected-information design; discrepancy-aware sequential design; quality-aware BO; asynchronous and batch acquisition policies.
- **HYPOTHESIS / NOT DEMONSTRATED BY PROJECT OM:** that EDIGC will improve Project OM mechanism discovery, scale transfer, or fabrication planning. That claim requires future software validation first and, where relevant, separately authorized physical evidence later.

## Claim boundary

Project OM itself has **not** run these physical experiments, demonstrated autonomous experimentation, discovered a new mechanism, validated an optimal experiment policy, or earned authority to control laboratory hardware. This pass adds only research evidence, architecture requirements, and simulation-only validation specifications.