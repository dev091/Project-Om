# Project OM Research Pass — Correlated Uncertainty Graph & Targeted Planning Contract (CUGTPC) v0.1

Date: 2026-09-14
Status: RESEARCH SPECIFICATION / SOFTWARE-SIMULATION ONLY
Physical experiment, instrument-control, accelerator, reactor, wet-lab, fabrication, or production-Brahma execution authorized: NO

## Why this pass

QPMIC now separates statistics, systematics, calibration/reference transfer, model form, theory/reference uncertainty, and external reproducibility. MTUCC supplies general traceability and uncertainty semantics. EDIGC and NMEPC can choose measurements or interventions. A remaining cross-cutting gap is that these uncertainty sources are not independent scalars: the same calibration, reference clock, batch, detector model, theoretical correction, raw events, or analysis model can couple many downstream results.

CUGTPC therefore enforces:

`SMALL_MARGINAL_ERROR != INDEPENDENT_EVIDENCE != SMALL_CLAIM_UNCERTAINTY != CORRECT_UNCERTAINTY_DECOMPOSITION != HIGH_INFORMATION_VALUE_ACTION`

The objective is not to create one larger error bar. It is to make the dependency structure explicit enough that Brahma can identify the uncertainty component actually limiting a scoped claim and can recommend, in simulation only, the next evidence action expected to reduce that claim-level uncertainty.

## Evidence reviewed

### 1. JCGM/BIPM — correlated inputs and multi-stage covariance propagation

Authoritative sources:
- JCGM 100:2008, *Evaluation of measurement data — Guide to the expression of uncertainty in measurement*.
- JCGM GUM-6:2020, *Guide to the expression of uncertainty in measurement — Part 6: Developing and using measurement models*.

JCGM 100 explicitly states that the usual uncorrelated-input formula is valid only for independent/uncorrelated inputs and gives the covariance-aware propagation law for correlated quantities. GUM-6 gives a concrete multi-stage signal-processing example: if filtered data are `z = C y`, then `U_z = C U_y C^T`; a downstream scalar `p = w^T z` has variance `w^T U_z w`. It also notes that baseline subtraction introduces further correlation, calibration parameters must pass their covariances between stages, and model choice itself can contribute material uncertainty.

Evidence quality: international metrology guidance rather than a new physical experiment. It is the authoritative semantic/propagation basis for this contract.

Hard boundary: a list of per-node standard deviations is insufficient when shared sources or transformations induce covariance.

### 2. CODATA 2022 adjustment, published 2025 — a real global correlated evidence network

Primary/authoritative source: P. J. Mohr, D. B. Newell, B. N. Taylor, E. Tiesinga, *CODATA recommended values of the fundamental physical constants: 2022*, J. Phys. Chem. Ref. Data 54, 033105 (2025), DOI:10.1063/5.0279860.

Method: a least-squares adjustment of a network of theoretical and experimental observational equations, with published uncertainties and correlation coefficients.

Scale/result: 133 input data and 79 adjusted constants give 54 degrees of freedom. The initial adjustment had `chi^2 = 109.6`, corresponding to `p = 0.001%`; eight input data accounted for about 70% of the chi-square. CODATA applied documented uncertainty expansion factors of 1.7 to specified groups and 2.5 to data D1–D6; the final adjustment yielded `chi^2 = 44.2` and `p = 83%`.

Reproducibility/evidence quality: authoritative NIST/CODATA publication with tables of input values, observational equations, correlations, and adjustment details. Inputs are frozen to the stated 31 December 2022 closing date.

Hard boundaries:
- global consistency cannot be inferred from tiny individual uncertainties;
- uncertainty inflation is a documented model/consistency response, not a license for arbitrary post-hoc widening;
- correlations must transform consistently when grouped uncertainties are rescaled;
- a recommended constant is a network-adjusted result, not an independent direct measurement.

### 3. ATLAS+CMS 2024 top-quark mass combination — physical measurements with shared systematics

Primary source: ATLAS and CMS Collaborations, *Combination of measurements of the top quark mass from data collected by the ATLAS and CMS experiments at sqrt(s)=7 and 8 TeV*, Phys. Rev. Lett. 132, 261902 (2024), DOI:10.1103/PhysRevLett.132.261902.

Experimentally grounded combination: fifteen previously performed ATLAS/CMS top-mass measurements from LHC Run-1 data were combined while explicitly accounting for correlations among measurements. The combination reported `m_t = 172.52 ± 0.14 (stat) ± 0.30 (syst) GeV`, total uncertainty 0.33 GeV, a 31% improvement relative to the most precise input measurement.

Evidence quality: peer-reviewed combination from two LHC collaborations with public auxiliary correlation information.

Hard boundary: fifteen inputs are not fifteen independent copies of the same experiment. The precision gain depends on the correlation model and the diversity of inputs; shared systematics must not be counted as independent evidence.

### 4. Pinto et al. 2024 — profile-likelihood “impacts” are not uncertainty components

Primary source: A. Pinto et al., *Uncertainty components in profile likelihood fits*, Eur. Phys. J. C 84, 593 (2024), DOI:10.1140/epjc/s10052-024-12877-5.

Method/result: the paper derives consistent uncertainty decompositions for covariance and nuisance-parameter representations and extends the treatment to nonlinear/non-Gaussian profile-likelihood fits using shifted observables.

Key demonstrated methodological result: routine nuisance-parameter “impacts” do not equal uncertainty components appropriate for downstream combinations. The authors show that “statistical-only” refits underestimate the statistical uncertainty of the full fit and impacts correspondingly overestimate genuine systematic components. In the Gaussian limit, a consistent decomposition can be obtained from the fit covariance; more general fits require methods that preserve the actual dependency structure.

Evidence quality: peer-reviewed methodological paper with analytical derivations and worked numerical examples; not a new physical measurement.

Hard boundary: `NUISANCE_IMPACT` must never be stored as if it were an additive independent variance component.

### 5. Canonero & Cowan 2025 — uncertainty in the size of a systematic is itself uncertainty

Primary source: E. Canonero and G. Cowan, *Correlated systematic uncertainties and errors-on-errors in measurement combinations with an application to the 7–8 TeV ATLAS–CMS top quark mass combination*, Eur. Phys. J. C 85, 156 (2025), DOI:10.1140/epjc/s10052-025-13884-w.

Method: the Gamma Variance Model (GVM) extends combination likelihoods so assigned systematic variances can themselves be uncertain while retaining non-trivial correlation structure. The authors apply the method to the published ATLAS+CMS top-mass combination and separately study a deliberately fictitious outlier.

Result/constraint: for the real published combination, the central value remained stable over the explored error-on-error settings and the confidence interval increased by up to about 10% when the dominant b-JES uncertainty was itself assigned roughly 50% relative uncertainty. In the hypothetical-outlier study, larger error-on-error could inflate the interval substantially (up to about 25% in the illustrated scenario) and reduce the outlier's leverage.

Evidence quality: peer-reviewed methodology reusing published experimental data; the outlier is synthetic, and the paper explicitly says the aim is to illustrate sensitivity rather than assign precise new systematic uncertainties. Code is available on reasonable request, not as a new physical dataset.

Hard boundary: a quoted systematic standard deviation is not necessarily known exactly. `UNCERTAINTY_ON_UNCERTAINTY` must remain distinct from the physical systematic effect itself.

### 6. Zhong et al. 2026 — target the predictive claim, not necessarily every parameter

Primary source: S. Zhong, W. Shen, T. Catanach, X. Huan, *Goal-Oriented Bayesian Optimal Experimental Design for Nonlinear Models Using Markov Chain Monte Carlo*, SIAM/ASA Journal on Uncertainty Quantification 14(1), 19–47 (2026), DOI:10.1137/24M1649344.

Method: predictive goal-oriented OED estimates expected information gain on a predictive quantity of interest (QoI), using nested Monte Carlo, MCMC posterior sampling, kernel density estimation of predictive densities, KL divergence, and Bayesian optimization over the design space.

What was demonstrated: computational test problems and a sensor-placement problem for source inversion in a convection-diffusion field show that a design optimized for the QoI can differ from one optimized for generic model-parameter information.

Evidence quality: peer-reviewed computational methodology. It is not a new physical autonomous-laboratory campaign.

Hard boundary: expected information gain under a model is not realized uncertainty reduction, and narrowing irrelevant model parameters is not automatically useful for the exact scientific claim.

## CUGTPC evidence and planning chain

`ScopedClaimOrQoI -> EvidenceNodes -> UncertaintySourceNodes -> DependencyEdges -> JointUncertaintyModel -> PropagationReceipt -> ComponentDecomposition -> Consistency/TensionAssessment -> ClaimLevelUncertainty -> BottleneckAssessment -> CandidateEvidenceActions -> ExpectedClaimLevelReduction -> EDIGC/NMEPC AuthorizationGate -> NewObservationReceipt -> RealizedGraphUpdate -> RealizedClaimLevelReduction -> ClaimDisposition`

### Required objects

- `ScopedClaimOrQoI`: the exact scalar/vector claim or decision quantity whose uncertainty is being evaluated.
- `EvidenceNode`: immutable identity/provenance for a measurement, calibration, theory/reference value, model output, raw-data-derived estimate, or external comparison.
- `UncertaintySourceNode`: uncertainty source with class, units, distribution/interval, validity range, provenance, and whether its assigned magnitude is itself uncertain.
- `DependencyEdge`: explicit covariance/correlation or shared-source dependency with provenance and scope.
- `SharedSourceReceipt`: links results that share a calibration, clock/reference, material batch, detector response, theoretical correction, raw events, training data, or analysis model.
- `UncertaintyOnUncertainty`: uncertainty in an assigned uncertainty magnitude/model.
- `JointUncertaintyModel`: version-pinned covariance matrix, joint distribution, nuisance model, or sample-based representation.
- `PropagationReceipt`: method, Jacobian/sampler/profile-likelihood version, nonlinearity checks, and output covariance/posterior.
- `UncertaintyComponentReceipt`: an actual decomposed contribution; never silently substituted by a nuisance impact.
- `ConsistencyTensionReceipt`: residuals/goodness-of-fit/outlier or between-source consistency evidence.
- `BottleneckAssessment`: claim-level sensitivity to each source after covariance and model dependence are included.
- `CandidateEvidenceAction`: simulation-only proposal such as more events, recalibration, independent technique/lab, alternate model, theory calculation, or targeted diagnostic.
- `ExpectedClaimLevelReduction`: expected reduction in the scoped QoI/claim uncertainty; distinct from realized reduction.
- `RealizedClaimLevelReduction`: recomputed only after a real authorized observation exists.

### Dependency edge classes

At minimum:
`COVARIANCE_NUMERIC`, `SHARED_REFERENCE`, `SHARED_CALIBRATION`, `SHARED_BATCH`, `SHARED_DETECTOR_OR_SENSOR_MODEL`, `SHARED_THEORY_CORRECTION`, `SHARED_RAW_DATA`, `SHARED_TRAINING_OR_SIMULATION_DATA`, `DERIVED_TRANSFORMATION`, `MODEL_FORM_COUPLING`, and `INDEPENDENT_EXTERNAL_EVIDENCE`.

`INDEPENDENT_EXTERNAL_EVIDENCE` is a positive assertion that requires provenance; it is not the default for missing edges.

### Required fail-closed rules

1. Missing covariance/dependency metadata for a known shared source is not interpreted as zero correlation.
2. Pairwise correlation assignments that do not form a valid positive-semidefinite joint covariance are rejected or explicitly marked unresolved; they are never silently repaired.
3. Rescaling a source uncertainty must consistently update affected covariances/correlations.
4. Re-analyses of the same raw events do not become independent experiments.
5. Repeats using the same calibration/reference/batch/model are not automatically independent.
6. Nuisance impacts are not uncertainty components.
7. A statistical-only fit is not automatically the statistical component of the full fit.
8. Uncertainty magnitudes may carry their own uncertainty where evidence supports it.
9. Global tension must remain visible; shrinking a combined scalar error must not hide incompatible inputs.
10. Expected uncertainty reduction is not realized reduction.
11. Goal-oriented planning must name the exact QoI/claim; generic parameter information is insufficient.
12. No simulation/planner output authorizes physical execution.

### Bounded dispositions

`JOINT_UNCERTAINTY_MODEL_VALIDATED_FOR_SCOPE`
`CORRELATION_MODEL_REQUIRED`
`COVARIANCE_INVALID_OR_UNRESOLVED`
`UNCERTAINTY_MAGNITUDE_UNCERTAIN`
`INTERNAL_TENSION_PRESENT`
`STATISTICS_LIMITED`
`CALIBRATION_OR_REFERENCE_LIMITED`
`MODEL_FORM_LIMITED`
`THEORY_OR_REFERENCE_LIMITED`
`EXTERNAL_REPRODUCIBILITY_LIMITED`
`MIXED_CORRELATED_LIMIT`
`GOAL_ORIENTED_NEXT_ACTION_IDENTIFIED_IN_SIMULATION`
`REALIZED_REDUCTION_REQUIRES_NEW_EVIDENCE`
`OUT_OF_SCOPE_OR_UNSUPPORTED`

## Candidate software experiments

1. **False-independence combination** — generate two precise measurements sharing one calibration offset; compare covariance-aware combination with a false-independent average.
2. **Correlation-sensitive priority reversal** — construct equal marginal variances but different correlation structures so the highest-value next calibration/measurement action changes.
3. **Errors-on-errors stress test** — place uncertainty on the size of the dominant systematic and test interval/tension sensitivity.
4. **Impact-versus-component adversary** — simulate a profile-likelihood fit where nuisance impacts and true uncertainty components differ, and forbid downstream reuse of impacts.
5. **CODATA-like network consistency** — construct a synthetic overdetermined constants network, inject a small set of discrepant inputs, perform residual/tension analysis, and require versioned inflation/model-review receipts.
6. **Goal-oriented action selection** — compare parameter-EIG against QoI-EIG; require the planner to choose the action that reduces uncertainty in the scoped claim rather than unrelated parameters.
7. **Independent-method value** — compare another same-platform repeat against an independent method that breaks shared calibration/model covariance; quantify claim-level value of independence.
8. **Covariance-integrity adversary** — supply pairwise correlations producing a non-positive-semidefinite matrix and require fail-closed rejection rather than silent matrix repair.

All eight are software/simulation experiments only.

## Brahma integration

CUGTPC sits downstream of QPMIC/MTUCC and supplies a dependency-aware uncertainty state to EDIGC/NMEPC. It also applies to every other Project OM contract whenever evidence is shared across material batches, simulators, reference datasets, assays, process models, atom-manipulation tips, self-assembly protocols, biological reporters, reactors, or manufacturing equipment.

The immediate implementation sequence is:
1. typed uncertainty/evidence graph schema;
2. covariance/joint-distribution validity checks;
3. shared-source provenance inference that defaults to `UNKNOWN`, never `INDEPENDENT`;
4. linear/Jacobian and Monte Carlo propagation backends with versioned receipts;
5. profile-likelihood component semantics distinct from impacts;
6. tension/residual node;
7. claim-level bottleneck/sensitivity engine;
8. EDIGC/NMEPC adapter optimizing expected reduction of a named QoI/claim uncertainty.

## Priority next research questions

- How should Brahma represent sparse/partially known correlations without inventing independence?
- When should covariance propagation be replaced by nonlinear Monte Carlo/profile-likelihood/posterior samples?
- How should uncertainty in a systematic magnitude be propagated across a graph with shared sources?
- How should internal tension and external replication update a claim without arbitrary scalar inflation?
- How can EDIGC/NMEPC value independent-method evidence versus another high-statistics same-platform repeat?
- Which graph cuts reveal the smallest set of calibrations/theory/model improvements needed to make a claim no longer limited by correlated systematics?
- How should correlated uncertainty propagate across a chain of Project OM contracts without double counting the same evidence source?

## Project OM capability boundary

Literature-backed physical facts: the external ATLAS/CMS measurements and CODATA input measurements/adjustments demonstrate the scoped physical measurement and combination activities described above.

Authoritative methodology: JCGM/BIPM defines measurement-uncertainty/covariance semantics; the cited methodological papers demonstrate statistical/computational procedures on published or simulated data.

Project OM software artifact in this pass: CUGTPC v0.1 and its machine-readable benchmark specification.

Not demonstrated by Project OM: any new particle-physics measurement, atomic-clock comparison, physical calibration, physical experiment, autonomous laboratory action, fabrication, mechanosynthesis, biological intervention, or uncertainty reduction in the real world.
