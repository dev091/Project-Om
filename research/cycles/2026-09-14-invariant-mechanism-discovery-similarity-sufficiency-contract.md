# Research cycle: invariant mechanism discovery and similarity sufficiency

Date: 2026-09-14 UTC. Scope: primary-literature and authoritative-source review plus an implementation-ready, **simulation-only** Project OM contract for deciding when a compact process description is merely dimensionally valid or predictive, versus when it is sufficiently invariant and identified to support a bounded cross-regime/cross-scale transfer claim. This note does **not** authorize physical experimentation, chemical synthesis, biological perturbation, reactor operation, fabrication, instrument control, autonomous hardware, or production deployment. It does not claim Project OM has discovered a new physical law or demonstrated any physical capability.

## Why this pass

The preceding PSATC pass established that scale transfer must be claim-specific, multi-mechanism, regime-aware, target-anchored, and explicit about model-form uncertainty. The unresolved question is now upstream of PSATC:

> How should Brahma discover the *minimally sufficient* similarity/mechanism variables for an exact observable without mistaking dimensional consistency or predictive compression for causal physical invariance?

This matters because modern data-driven methods can recover compact dimensionless coordinates, sparse governing equations, or predictors that generalize within an observed dataset. Those are scientifically useful, but they answer different questions. A variable set can be:

- dimensionally admissible but physically incomplete;
- highly predictive but non-causal;
- sparse only in a fortunate coordinate system or candidate basis;
- stable across random train/test splits yet fail under intervention or a new regime;
- invariant across the tested environments but non-identifiable outside them;
- supported only by simulation, interpolation, or analytical pseudo-labels rather than physical target-scale observations.

This pass introduces the following evidence chain:

`ScientificQuestion -> VariableUniverse -> UnitsAndMeasurementProvenance -> CandidateDimensionlessSpace -> PredictiveSufficiencyAssessment -> RegimePartition -> DynamicLawCandidate -> EnvironmentInterventionSet -> InvarianceTest -> OmittedVariableStressTest -> TargetAnchorEvidence -> MechanismClaimDisposition -> PSATC transfer eligibility`

No stage automatically promotes to the next. In particular:

`DIMENSIONALLY_VALID != PREDICTIVELY_SUFFICIENT != ENVIRONMENT_INVARIANT != CAUSAL_MECHANISM_IDENTIFIED != PHYSICALLY_TRANSFER_VALIDATED`.

## Primary literature reviewed

### A. Information-theoretic dimensionless learning: predictive sufficiency can be quantified without claiming causality

S. Yuan and A. Lozano-Duran, *Dimensionless learning based on information*, **Nature Communications 16, 9171 (2025)**. DOI: 10.1038/s41467-025-64425-8.

Evidence status: **peer-reviewed computational/methodological study with open code/data**.

The paper introduces IT-Pi, combining dimensional invariance with an information-theoretic estimate of model-independent irreducible prediction error. Candidate dimensionless groups are searched in a Buckingham-Pi-compatible space and ranked by the information they retain about the target. The method is intended to identify a compact set of dimensionless variables, characteristic scales, and regime changes while reducing dependence on a specific downstream regression model.

Important demonstrated points for Brahma:

- In canonical friction examples, the method recovers dimensionless coordinates associated with roughness and Reynolds-number effects and resolves regimes in which their relative importance changes.
- In a rough-wall supersonic-flow application, a compact two-coordinate description captured much of the target information that a larger Buckingham-Pi basis could represent; the paper reports a normalized irreducible-error scale of about 0.1 for the selected representation.
- The method can rank candidate coordinate sets by predictive information content rather than by one fitted model's R-squared alone.
- Code is public at `ALD-Lab/IT_PI`; the article links archived data/code at Zenodo DOI 10.5281/zenodo.17080657.

Hard boundary: a small information-theoretic prediction error is **predictive sufficiency in the sampled distribution**, not proof that omitted variables are causally irrelevant. Regime discovery is also conditional on the available data support. An unobserved or unperturbed mechanism can remain invisible until a new intervention or operating regime activates it.

Project OM implication: IT-Pi-like methods may nominate a candidate `PredictiveSimilarityVector`, but the result must enter an invariance/identifiability gate before PSATC can treat the vector as a mechanism-preserving transfer basis.

### B. Dimensionless learning from scarce measurements: missing and redundant variables expose identifiability failure directly

X. Xie, A. Samaei, J. Guo, W. K. Liu and Z. Gan, *Data-driven discovery of dimensionless numbers and governing laws from scarce measurements*, **Nature Communications 13, 7562 (2022)**. DOI: 10.1038/s41467-022-35084-w.

Evidence status: **peer-reviewed method demonstrated on experimental datasets and simulation-generated fields; open data/code**.

The method constrains candidate power-law combinations to the null space of the dimensional matrix, then optimizes the dimensionless representation against measured outcomes. It also combines dimensional invariance with sparsity-promoting equation discovery.

What was actually demonstrated:

- Turbulent Rayleigh-Benard convection: 182 literature measurements were used; the classical Rayleigh-number form was recovered with a reported test R-squared of 0.999.
- Laser-metal keyhole dynamics: 90 experimental measurements across Ti6Al4V, Al6061 and SS316 were used; the recovered keyhole-number relation reached roughly R-squared 0.98 in the reported analysis.
- Removing thermal diffusivity from the candidate variable list drove the best achievable fit below 0.80 in the paper's sensitivity analysis, directly showing that an incomplete variable universe can block recovery of a valid compact coordinate.
- Adding redundant quantities produced multiple alternative high-performing dimensionless groups. The authors explicitly state that additional experiments would be needed to distinguish them.
- The paper's differential-equation workflow inherits sparse-library dependence; the authors note that constructing the regression library still relies materially on scientific judgment.
- Datasets and implementation are public through the PyDimension repository and Zenodo DOI 10.5281/zenodo.7317017.

Hard boundary: dimensional homogeneity plus high predictive fit does not uniquely establish a causal mechanism. The redundant-variable experiment is especially important for Brahma: several algebraically and statistically plausible representations can coexist until a discriminating experiment/environment is supplied.

### C. SINDy: sparse governing equations are basis- and coordinate-dependent candidates, not automatically discovered physical truth

S. L. Brunton, J. L. Proctor and J. N. Kutz, *Discovering governing equations from data by sparse identification of nonlinear dynamical systems*, **PNAS 113, 3932-3937 (2016)**. DOI: 10.1073/pnas.1517384113.

Evidence status: **peer-reviewed foundational computational system-identification work**.

SINDy constructs a library of candidate nonlinear functions of the measured state and uses sparse regression to identify a parsimonious dynamical model. The paper demonstrates the method on canonical dynamical systems, chaotic Lorenz dynamics, parameterized systems, and fluid vortex shedding.

The implementation boundary is stated clearly by the authors: successful sparse identification relies on a favorable measurement coordinate system and a function basis in which the dynamics are sparse. The paper explores examples in which the method fails after nonlinear coordinate transformations or when the basis is poorly matched. Numerical differentiation and measurement noise are additional error sources, motivating smoothing/regularization.

Project OM implication: a recovered differential equation must carry its coordinate system, derivative estimator, candidate library, normalization, sparsification threshold, noise model, and stability tests. `SPARSE_EQUATION_RECOVERED` is a model-identification result, not a claim that the selected terms are uniquely causal physical mechanisms.

### D. Invariant causal prediction: cross-environment invariance can support causal identification, but only under explicit assumptions

J. Peters, P. Buehlmann and N. Meinshausen, *Causal inference by using invariant prediction: identification and confidence intervals*, **Journal of the Royal Statistical Society Series B 78, 947-1012 (2016)**. DOI: 10.1111/rssb.12167.

Evidence status: **peer-reviewed statistical theory plus empirical studies**.

Invariant Causal Prediction (ICP) exploits a property expected of a causal predictive relation: after interventions or environment changes that do not alter the target mechanism itself, the conditional relation between the target and its direct causal predictors should remain invariant. The method tests candidate predictor sets across multiple environments and, under stated structural assumptions, can return conservative confidence statements for identifiable causal predictors.

Hard boundaries relevant to Brahma:

- invariance is evidence for causal structure only relative to the assumed structural model and the tested environments;
- environment diversity determines identifiability power;
- an invariance that survives observational resampling is weaker than one tested under informative interventions;
- hidden variables, interventions on the target mechanism, measurement changes, or untested future regimes can invalidate the interpretation;
- the method is designed to return conservative/non-identifiable outcomes rather than force a causal answer.

Project OM implication: `ENVIRONMENT_INVARIANT_UNDER_TESTED_SHIFTS` must remain distinct from `CAUSAL_PARENTS_IDENTIFIED_UNDER_ASSUMPTIONS`.

### E. Independent perturbation validation: intervention diversity can improve causal discrimination, but domain transfer remains bounded

N. Meinshausen, A. Hauser, J. M. Mooij, J. Peters, P. Versteeg and P. Buehlmann, *Methods for causal inference from gene perturbation experiments and validation*, **PNAS 113, 7361-7368 (2016)**. DOI: 10.1073/pnas.1510493113.

Evidence status: **peer-reviewed experimental-data validation using genome-wide Saccharomyces cerevisiae perturbations**.

The study used large-scale gene perturbation experiments to evaluate causal-inference procedures including ICP. It provides empirical evidence that interventional diversity can help prioritize or predict effects of future perturbations more reliably than purely observational fitting.

Hard boundary: this is evidence for the statistical principle in a specific gene-regulatory perturbation setting. It does not certify that the same assumptions, intervention semantics, measurement quality, or identifiability hold for fluid dynamics, materials processing, molecular assembly, or any other Project OM domain.

### F. 2026 cross-scale digital-model study: target 'validation' can be partly analytical rather than a physical target-scale measurement

D. Karanfil and B. Ravani, *Scaling digital models*, **Scientific Reports 16, 5962 (2026)**. DOI: 10.1038/s41598-026-36310-x.

Evidence status: **peer-reviewed engineering study combining physical full-scale calibration, dimensional analysis, ML distortion correction, and analytical target-scale validation labels**.

The paper develops a scaling framework for wheel-loader digital models. A full-size loader was instrumented for calibration. For the miniature loader, however, the validation target values were obtained from a static-equilibrium analytical solution using known weights rather than from a comparably instrumented miniature excavation campaign. The paper reports an average error of 42.04% for direct Pi scaling and 4.29% for the feed-forward-neural-network framework on the miniature validation task.

The authors explicitly state that broader applicability beyond wheel loaders has not yet been experimentally demonstrated.

This is an important provenance lesson for Brahma: a target-scale label can be scientifically useful without being a direct physical measurement. `ANALYTICAL_TARGET_LABEL`, `SIMULATED_TARGET_LABEL`, `INTERPOLATED_TARGET_LABEL`, and `PHYSICAL_TARGET_MEASUREMENT` must remain separate evidence classes. A low target error against an analytical pseudo-label cannot be promoted to a direct physical target-scale validation claim.

## Cross-paper synthesis

The reviewed literature supports a layered discovery architecture:

1. **Dimensional admissibility** constrains what representations are physically unit-consistent.
2. **Predictive sufficiency** asks whether a compact coordinate retains enough information for an exact target on the observed support.
3. **Regime discovery** asks whether the same coordinate/law remains adequate throughout the support or whether the dominant mechanism changes.
4. **Dynamic-law identification** proposes sparse equations, but must expose basis/coordinate/noise dependence.
5. **Environment/intervention invariance** asks whether the predictive relation persists under informative distribution shifts.
6. **Identifiability analysis** asks whether several distinct candidate mechanisms remain observationally equivalent.
7. **Target anchoring** distinguishes direct physical measurements from simulations, interpolation, analytical pseudo-labels, and synthetic augmentation.
8. **PSATC transfer eligibility** is claim-specific and can be granted only inside explicit regime and evidence bounds.

A crucial consequence is that Brahma must never reduce a multi-stage scientific argument to a scalar `law_confidence` or `similarity_score`.

## IMDISC v0.1 — Invariant Mechanism Discovery & Similarity Sufficiency Contract

### 1. VariableUniverse

Required fields:

- `variable_id`
- `physical_meaning`
- `units_and_dimension_vector`
- `measurement_or_simulation_provenance`
- `role`: `CONTROLLABLE | OBSERVED | DERIVED | LATENT_HYPOTHESIS | UNKNOWN`
- `sensor_or_model_identity`
- `uncertainty_model`
- `valid_range`
- `candidate_mechanisms`

A variable absent from the universe cannot be declared causally irrelevant merely because the selected representation predicts well.

### 2. DimensionlessCandidateSet

Required fields:

- dimensional matrix and version;
- null-space/basis construction method;
- candidate group expressions;
- canonical/equivalence representation;
- optimization algorithm/version;
- search constraints and priors;
- numerical precision/tolerances.

Algebraically equivalent Pi bases must be recognized as alternative coordinates on the same dimensionless subspace rather than counted as independent physical discoveries.

### 3. PredictiveSufficiencyEvidence

Required fields:

- exact target/measurand;
- dataset IDs and provenance;
- split strategy, including environment grouping;
- predictive metric and why it is appropriate;
- information-theoretic/irreducible-error estimate when available;
- bootstrap/repeat uncertainty;
- support/range of each selected coordinate;
- comparison against richer candidate sets;
- residual diagnostics.

Allowed state: `PREDICTIVELY_SUFFICIENT_IN_OBSERVED_DOMAIN` only. This state has no causal implication.

### 4. RegimeMap

Required fields:

- regime IDs;
- regime-separating variables or statistics;
- support ranges;
- transition/boundary uncertainty;
- evidence source;
- whether transitions were physically observed, simulated, or statistically inferred;
- regime-specific sufficient variable sets.

A global compact representation is rejected when distinct regimes require different variables or laws unless the model explicitly contains the regime transition.

### 5. DynamicLawCandidate

Required fields:

- equation/expression;
- coordinate system;
- state-variable definitions;
- derivative estimator;
- candidate function library;
- regularization/sparsification settings;
- dimensional-homogeneity check;
- coefficient uncertainty/stability;
- sensitivity to noise;
- sensitivity to alternative bases/libraries;
- trajectory or attractor validation task.

### 6. EnvironmentInterventionRecord

Required fields:

- `environment_id`;
- what distribution, boundary condition, or variable changed;
- whether the change is observational, randomized, controlled, natural, simulated, or unknown;
- known intervention target if available;
- measurement-system/calibration state;
- target-mechanism invariance assumption;
- overlap/support diagnostics.

A sensor/calibration change must not be misclassified as a physical mechanism intervention.

### 7. InvarianceEvidence

Required fields:

- candidate predictor/mechanism set;
- environments used;
- invariance test and version;
- residual/conditional-distribution diagnostics;
- uncertainty/confidence statement;
- assumptions required for causal interpretation;
- tests for target-mechanism intervention;
- hidden-variable risk;
- untested environments.

States:

- `NOT_TESTED`
- `FAILED_INVARIANCE`
- `ENVIRONMENT_INVARIANT_UNDER_TESTED_SHIFTS`
- `CAUSAL_PARENTS_IDENTIFIED_UNDER_ASSUMPTIONS`
- `NON_IDENTIFIABLE`

### 8. OmittedVariableStressTest

Required fields:

- variable removal tests;
- redundant-variable insertion tests;
- latent-variable hypotheses;
- competing high-performing representations;
- discriminatory environment/experiment needed;
- sensitivity of selected vector/law to each perturbation.

If several candidate mechanisms remain compatible with the evidence, Brahma must return `NON_IDENTIFIABLE` rather than choose one by elegance or sparsity alone.

### 9. TargetAnchorEvidence

Evidence classes:

- `PHYSICAL_TARGET_MEASUREMENT`
- `INDEPENDENT_PHYSICAL_REPLICATION`
- `PHYSICAL_SOURCE_ONLY`
- `SIMULATED_TARGET_LABEL`
- `ANALYTICAL_TARGET_LABEL`
- `INTERPOLATED_TARGET_LABEL`
- `SYNTHETIC_AUGMENTATION`
- `NO_TARGET_ANCHOR`

Counts from interpolation or synthetic augmentation must never be added to the count of independent physical experiments.

### 10. MechanismClaimDisposition

Allowed states:

- `DIMENSIONALLY_VALID`
- `PREDICTIVELY_SUFFICIENT_IN_OBSERVED_DOMAIN`
- `REGIME_SPECIFIC_PREDICTOR`
- `DYNAMIC_LAW_CANDIDATE`
- `ENVIRONMENT_INVARIANT_UNDER_TESTED_SHIFTS`
- `CAUSAL_PARENTS_IDENTIFIED_UNDER_ASSUMPTIONS`
- `TARGET_SCALE_ANCHORED`
- `TRANSFER_ELIGIBLE_FOR_EXACT_CLAIM`
- `NON_IDENTIFIABLE`
- `LATENT_MECHANISM_RISK`
- `OOD_OR_REGIME_UNRESOLVED`
- `SIMULATION_ONLY_SUPPORT`
- `INSUFFICIENT_EVIDENCE`

No state in this list means `EXPERIMENTALLY_DEMONSTRATED_BY_PROJECT_OM`.

## Integration with existing Project OM contracts

IMDISC is upstream of PSATC:

`IMDISC -> PSATC -> STMQC -> ALVEC/MTUCC`

- **IMDISC** asks which variables/laws are sufficient, invariant, and identifiable for an exact claim.
- **PSATC** asks whether source and target occupy compatible physical regimes and whether transfer is justified.
- **STMQC** asks whether the transferred process actually scales, reproduces, and qualifies at the target implementation scale.
- **MTUCC** governs measurand definition, calibration, traceability, uncertainty, and conformity.
- **ALVEC** prevents autonomous execution success from being conflated with scientific claim verification.
- **ASEAC** remains applicable whenever atomistic surrogates or first-principles simulations supply candidate mechanism evidence.

An IMDISC result cannot bypass target physical evidence required downstream.

## Simulation-only implementation experiments

1. **Two-regime hidden-switch benchmark** — generate a system in which one dimensionless coordinate predicts well in regime A while an additional mechanism activates in regime B. Verify that global train/test accuracy cannot suppress the regime boundary.
2. **Predictive-but-noncausal benchmark** — create a confounded two-environment system where an observational predictor has excellent fit but fails after intervention. Require the disposition to fall from predictive sufficiency to failed invariance.
3. **Omitted-variable dimensionless-learning adversary** — remove one physically required variable and verify that the optimizer cannot promote the best remaining fit to a sufficient mechanism set.
4. **Redundant-variable non-identifiability adversary** — add nuisance variables that permit several high-performing Pi groups and require `NON_IDENTIFIABLE` plus a proposed discriminatory environment.
5. **SINDy basis/noise adversary** — vary coordinate transforms, candidate libraries, derivative noise and sparsification thresholds; quantify structural stability rather than reporting one sparse equation.
6. **Analytical-pseudo-label provenance test** — emulate the wheel-loader evidence structure and verify that excellent target error against an analytical label remains `ANALYTICAL_TARGET_LABEL`, not `PHYSICAL_TARGET_MEASUREMENT`.
7. **Equivalent-Pi-basis canonicalization** — generate algebraically equivalent bases and verify that Brahma does not inflate evidence by counting coordinate-equivalent groups as independent discoveries.
8. **Information-sufficiency vs intervention-sufficiency test** — compare a compact representation selected by predictive information with the subset surviving intervention-based invariance testing.

These experiments are digital only. They do not authorize or schedule real physical or biological interventions.

## Required validation gates before any production implementation

- exact schema review against PSATC/STMQC/MTUCC semantics;
- deterministic parser/serializer and provenance tests;
- benchmark replay on known analytical systems;
- adversarial coordinate/basis/noise/regime cases;
- explicit environment-leakage detection;
- target-evidence provenance verification;
- no automatic causal promotion from predictive metrics;
- no automatic physical promotion from simulation or analytical labels;
- independent Safety/Metrology review on a separately authorized production candidate.

## Prioritized research questions

1. Which invariance tests remain calibrated for nonlinear, heteroscedastic, small-sample physical systems rather than idealized linear-Gaussian settings?
2. How should Brahma choose interventions or environments that maximally discriminate between competing dimensionless/mechanistic hypotheses while remaining simulation-only at the current project stage?
3. How should information-theoretic sufficiency uncertainty be propagated into PSATC transfer risk?
4. How can regime boundaries be detected without mistaking sparse-data holes for genuine physical transitions?
5. What canonical representation should Project OM use for algebraically equivalent Pi bases?
6. How should model-form uncertainty across several plausible dynamic-law libraries be combined without collapsing it into a misleading scalar confidence?
7. What minimum target-anchor evidence is required for each downstream claim class before PSATC may issue `TRANSFER_ELIGIBLE_FOR_EXACT_CLAIM`?

## Evidence-status summary

- IT-Pi / information-based dimensionless learning: **peer-reviewed computational/methodological evidence**; supports predictive-sufficiency and regime-analysis machinery, not causal proof.
- Xie et al. dimensionless learning: **peer-reviewed experimental-data and simulation-method evidence**; directly demonstrates omitted/redundant-variable identifiability limits.
- SINDy: **peer-reviewed foundational computational system-identification evidence**; sparse laws remain coordinate/library dependent.
- Invariant Causal Prediction: **peer-reviewed statistical theory**; causal interpretation requires explicit assumptions and informative environments/interventions.
- Yeast perturbation validation: **peer-reviewed experimental-data validation** of causal-inference methods in a bounded biological domain.
- Scaling digital models (2026): **peer-reviewed engineering study** whose miniature target labels are partly analytical, illustrating why evidence provenance must remain explicit.
- IMDISC v0.1 and its proposed benchmark: **Project OM engineering specification / simulation-only research artifact**, not an experimentally demonstrated scientific capability.

Project OM has **not** discovered a new governing law, established a new causal mechanism, performed a physical intervention, validated target-scale hardware, or demonstrated cross-scale physical transfer in this pass.