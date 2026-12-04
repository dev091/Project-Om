# Research Cycle — Metrology Traceability, Uncertainty, and Conformity Contract (MTUCC) v0.1

Date: 2026-09-13
Status: research specification only; no physical execution or Project OM capability claim

## Why this pass

Project OM already has provenance, autonomous-lab verification, atom-manipulation, mechanosynthesis, self-assembly, biological-development, and matter-source research layers. A remaining architecture gap is that a quantitative claim can still look precise without being metrologically valid. This pass therefore focuses on the chain from raw instrument indication to calibrated measurement result to uncertainty-aware scientific claim to a conformity/acceptance decision.

The central rule is: **precision-looking numbers are not automatically measurements, traceability is a property of a measurement result rather than an instrument, and a point estimate alone is not enough for a pass/fail scientific gate.**

## Evidence reviewed

### 1. JCGM/BIPM measurement uncertainty framework — AUTHORITATIVE METROLOGY STANDARD

Sources:
- JCGM 100:2008, *Evaluation of measurement data — Guide to the expression of uncertainty in measurement*, DOI 10.59161/JCGM100-2008E.
- JCGM 101:2008, *Propagation of distributions using a Monte Carlo method*, DOI 10.59161/JCGM101-2008.
- JCGM 100:2008/Amd.1:2026, *Nonlinearity in measurement models*, BIPM/JCGM.
- JCGM GUM-6:2020, *Developing and using measurement models*, DOI 10.59161/JCGMGUM-6-2020.

What is established:
- Measurement uncertainty must be evaluated as part of a measurement result.
- The measurement model matters: inputs, dependencies, and uncertainty propagation are part of the result, not optional metadata.
- The 2026 amendment explicitly states that when nonlinearity is significant, first-order treatment is not sufficient; Monte Carlo propagation as in JCGM 101 or appropriate higher-order Taylor terms are required.
- For correlated/non-independent inputs, the covariance structure must be represented rather than silently assuming independence.

Project OM implication:
- Any quantitative scientific gate must preserve the measurement model and the uncertainty method used.
- A result cannot be promoted merely because the nominal value is numerically plausible.

### 2. VIM / NIST metrological traceability — AUTHORITATIVE

Sources:
- JCGM 200:2012, International Vocabulary of Metrology (VIM), especially metrological traceability.
- NIST Policy on Metrological Traceability.

What is established:
- Metrological traceability is a property of a **measurement result** related to a specified reference through a documented unbroken chain of calibrations, each contributing to measurement uncertainty.
- A calibrated instrument by itself does not make later results traceable.
- Traceability does not automatically imply fitness for purpose; uncertainty still has to be small enough for the intended decision.
- Calibration and traceability are time-, configuration-, and measurement-process-specific.

Project OM implication:
- `TRACEABLE_INSTRUMENT=true` is not a valid substitute for a traceable result.
- The evidence object must bind the measurand, instrument/configuration state, calibration references, dates, environment, model, and uncertainty budget.

### 3. JCGM 106:2012 conformity assessment — AUTHORITATIVE

Source:
- JCGM 106:2012, *The role of measurement uncertainty in conformity assessment*, DOI 10.59161/JCGM106-2012.

What is established:
- Conformity decisions depend on both the measured value and its uncertainty.
- Guard bands and explicit decision rules can be used to control false-accept/false-reject risk near tolerance limits.
- A binary pass/fail against a nominal tolerance boundary without a decision rule can overstate certainty.

Project OM implication:
- Vishnu must not treat `measured_value <= tolerance` as sufficient for acceptance when uncertainty is material.
- Every numerical acceptance gate needs a named decision rule and a declared risk policy.

### 4. NIST scanning-probe dimensional metrology — EXPERIMENTALLY DEMONSTRATED, TRACEABILITY-FOCUSED

Sources:
- Kramar, *Nanometer Resolution Metrology with the NIST Molecular Measuring Machine*, Measurement Science and Technology (2005).
- Kramar, Dixson, Orji, *Scanning Probe Microscope Dimensional Metrology at NIST* (2010).
- Dixson et al., *Traceable Calibration of a Critical Dimension Atomic Force Microscope* (2011).
- Dixson, *Tip on Tip Imaging and Self-Consistent Calibration using Critical Dimension Atomic Force Microscopy* (2017).

What was actually demonstrated:
- The NIST Molecular Measuring Machine combined scanned-probe microscopy with Michelson interferometry over a 50 mm × 50 mm area; long-range sub-micrometre pitch measurements over 10 mm and high-resolution molecular-crystal-lattice measurements were demonstrated.
- The 2005 work reported relative pitch-measurement uncertainty of about 6×10^-5 with coverage factor k=2.
- NIST's broader SPM metrology program reported, for specific demonstrated measurands/setups, 10 mm distance relative standard uncertainty around 1.5×10^-5, 100 nm-scale step-height relative standard uncertainty around 5×10^-3, and sub-micrometre line-width standard uncertainty around 0.8 nm.
- CD-AFM tip-width calibration standards achieved expanded uncertainties on the order of 1 nm (k=2), traceable through HRTEM and the silicon lattice constant.
- Self-consistent tip-on-tip calibration agreed with prior SCCDRM-based calibrations, but the authors explicitly present it as a supporting/validation method rather than a replacement for well-characterized standards/TEM cross-sections.

Constraints:
- These uncertainty figures are measurand-, instrument-, artifact-, and protocol-specific; they are not generic 'AFM accuracy' numbers.
- Probe shape/state is itself an uncertainty source.

Project OM implication:
- Atomic-resolution imaging and atom-scale fabrication require explicit calibration scope for X/Y/Z geometry, tip state, transfer artifacts, and time of use.
- A calibration validated for pitch does not automatically certify height, force, line width, chemical identity, or atom count.

### 5. 2026 atom-interferometer wavefront mapping — EXPERIMENTALLY DEMONSTRATED CORRECTION OF A SYSTEMATIC

Primary source:
- Junca, Kitching, McGehee, *Wavefront Mapping for Absolute Atom Interferometry*, Physical Review Letters 136, 143402 (2026), DOI 10.1103/2c2j-qhkd.

Methods and demonstration:
- Mach-Zehnder light-pulse atom interferometer.
- Controlled Raman-beam curvature introduced with an adjustable collimation retro-reflector.
- Spatially resolved interferometer phase used to characterize parabolic wavefront bias.
- Reported wavefront-bias measurement uncertainty is about 1 mrad; the work also shows finite-size corrections affect inferred phase curvature.

Scale/constraint:
- The paper identifies wavefront distortions as a leading systematic limiting absolute gravitational acceleration measurements around the 30 nm/s^2 level in the tested context.
- The statement that the process **could** reduce bias uncertainty below nm/s^2 in optimized gravimeters is a future-use projection, not a demonstrated full-system gravimeter accuracy at that level.

Project OM implication:
- Calibration and correction models can themselves have finite-size and geometry-dependent corrections.
- `CORRECTION_APPLIED` must not be interpreted as `SYSTEMATIC_ELIMINATED`.

### 6. 2026 interferometric AFM lateral-force calibration — EXPERIMENTALLY DEMONSTRATED CALIBRATION METHOD

Primary source:
- Lefever, Labuda, Proksch, *Lateral force microscopy calibration using an interferometric atomic force microscope*, Review of Scientific Instruments 97, 043706 (2026), DOI 10.1063/5.0318278.

Methods and demonstration:
- Uses interferometric and optical-beam detectors on the same AFM.
- Supports in-situ probe-tip-height measurement and automated/minimal-input calibration.
- Tip-height measurement was checked by electron microscopy; the two measurements were generally within 1.4 µm.
- For most tested cantilevers, the complete lateral calibration agreed with the wedge calibration within the intrinsic uncertainty of that wedge method.

Constraint:
- Agreement with another method is useful validation evidence, but it does not by itself create SI traceability unless the full calibration hierarchy and uncertainties are documented.

Project OM implication:
- `INDEPENDENT_METHOD_AGREEMENT` is a separate evidence type from `METROLOGICALLY_TRACEABLE`.

### 7. STM drift-correction workflow — EXPERIMENTALLY APPLIED SOFTWARE METHOD, NOT FULLY AUTONOMOUS TRACEABILITY

Primary source:
- Cazzadori et al., *Simple Python-based methods for analysis and drift-correction of STM images*, Journal of Microscopy 302(1), 39-49 (first published 2025; issue 2026), DOI 10.1111/jmi.13426.

What was actually demonstrated:
- Python tools for conversion, filtering, segmentation, and drift correction were applied to electrochemical STM image series.
- Drift correction (`Code E`) uses interactive/manual identification of a recurring feature across the image sequence.
- The authors describe this as an intermediate step toward wider/full automation, not a fully autonomous metrological workflow.

Project OM implication:
- Corrected images must retain raw-image identity, transformation code/version, parameters, operator inputs, and uncertainty impact.
- Manual registration is not disallowed, but its provenance must be explicit and its uncertainty contribution cannot be hidden.

### 8. 2026 physics-informed sequential SPM reconstruction — PREPRINT / METHOD PROPOSAL

Source:
- Reddy and Kalinin, *Physics-Informed Sequential Reconstruction of Scanning Probe Microscopy Images with Calibrated Uncertainty*, arXiv:2609.10638 (2026-09-09).

What is proposed:
- SPM reconstruction framed as Bayesian sequential state estimation with a forward Kalman pass, RTS backward smoothing, artifact-dependent observation likelihood, uncertainty maps, and innovation diagnostics.

Evidence status:
- Recent preprint; useful architecture concept but not promoted here to an experimentally established metrology standard.
- The abstract states that instrument-derived physical initialization is possible but not exercised.

Project OM implication:
- Uncertainty-aware image reconstruction is a candidate simulation/research path; it cannot replace direct calibration or raw-data preservation.

## Architecture: MTUCC v0.1

### Measurement evidence chain

`InstrumentIndication -> CalibrationApplication -> MeasurementResult -> UncertaintyEvaluation -> ScientificClaim -> ConformityDecision`

Each stage must be separately represented and immutable.

### Required data structures

#### `MeasurandDefinition`
- quantity name
- object/system identity
- spatial/temporal scope
- unit and reference system
- operational definition / measurement procedure
- allowed tolerance/specification, when applicable

#### `InstrumentState`
- instrument ID and firmware/software versions
- sensor/probe/tip identity
- configuration/settings
- environment state (temperature, pressure, humidity, vibration, vacuum, field state as relevant)
- last calibration event
- state-changing events since calibration (tip conditioning, probe replacement, collision, thermal cycle, maintenance)

#### `CalibrationChain`
- reference standard/artifact IDs
- calibration certificates/records
- calibration dates and validity/scope
- transformation/calibration model
- uncertainty contribution at each link
- traceability class: `SI_TRACEABLE | SPECIFIED_REFERENCE_TRACEABLE | INTERNAL_COMPARISON | UNCALIBRATED`

#### `MeasurementModel`
- model equation/function
- input quantities and distributions
- dependencies/covariance
- nonlinearity assessment
- uncertainty propagation method: `LINEARIZED | HIGHER_ORDER | MONTE_CARLO | OTHER_VALIDATED`
- software/version/hash implementing the model

#### `MeasurementResult`
- measured value/estimate
- standard uncertainty
- expanded uncertainty when used
- coverage factor or coverage probability
- distribution/interval representation when non-Gaussian
- repeatability/reproducibility evidence
- calibration-chain reference
- raw-data receipt(s)

#### `TransformationReceipt`
- immutable raw input hash
- algorithm/code version/hash
- transformation parameters
- manual/operator inputs
- output hash
- estimated uncertainty/bias effect
- reversibility or information-loss flag

#### `ConformityDecision`
- requirement/tolerance
- decision rule
- guard band/risk criterion if used
- false-accept / false-reject risk when evaluated
- result: `PASS | FAIL | INCONCLUSIVE | NEEDS_REMEASUREMENT`
- exact measurement result IDs used

### Fail-closed rules

1. A numeric indication without evaluated uncertainty is not sufficient for a quantitative certification claim.
2. A calibrated instrument does not automatically make subsequent results traceable.
3. Traceability status is attached to the result, not the device.
4. Calibration is scope- and configuration-bound; a tip/probe change or relevant instrument-state change can invalidate prior calibration applicability.
5. If input quantities are correlated, covariance/dependence cannot be silently discarded.
6. If nonlinearity is significant, first-order linear uncertainty propagation alone is insufficient; use a validated higher-order or Monte Carlo method.
7. Post-processing may not overwrite raw data or erase the transformation history.
8. Manual drift/registration choices require operator/input provenance and uncertainty treatment.
9. Agreement between two methods is supporting validation evidence, not automatic SI traceability.
10. A correction model reduces a modeled bias only within its validated domain; it does not prove all systematics are eliminated.
11. Uncertainty numbers are measurand/protocol-specific and cannot be transferred across quantities or instruments without evidence.
12. Conformity decisions near tolerance limits require an explicit uncertainty-aware decision rule; otherwise return `INCONCLUSIVE` rather than forced pass/fail.
13. Simulated or posterior model uncertainty cannot be labeled measurement uncertainty unless tied to a validated measurement model and evidence chain.
14. Machine-learning reconstruction cannot promote unknown/OOD atomic identity into a measured fact.
15. The exact calibration/reference version and time must be preserved so a future re-evaluation is reproducible.

## Integration with existing Project OM architecture

### Brahma
Brahma may propose a measurement plan, but it must not generate a `PASS` result. Every candidate physical or simulated verification step should specify:
- what measurand is required,
- required uncertainty/fitness threshold,
- calibration prerequisites,
- raw data to retain,
- accepted decision rule.

### Vishnu
Vishnu should consume `MeasurementResult + UncertaintyEvaluation + CalibrationChain + DecisionRule`, not just a scalar result. For quantitative gates it should prefer independent or orthogonal measurement evidence where feasible.

### Mahesh
Mahesh should force abort/recalibration/re-observation when any of the following occur:
- calibration expired or scope invalidated,
- probe/tip state changed beyond the calibration assumptions,
- drift/systematic exceeds the uncertainty budget,
- nonlinearity/covariance handling is invalid,
- raw evidence missing,
- post-processing provenance incomplete,
- result lies in an uncertainty/guard-band ambiguity region,
- OOD reconstruction is being used as direct evidence.

### Relationship to existing research contracts
- **EAC/AFOG:** add calibration-state prerequisites and post-action metrology receipts.
- **HSAC/BDC:** yield/phenotype assays must carry assay-specific uncertainty and calibration provenance.
- **NIDEC:** covariance-aware nuclear/mass data remains evaluated-data provenance; instrument assays additionally need MTUCC measurement traceability.
- **ALVEC:** `RawMeasurementReceipt` and `AnalysisReceipt` should be extended with MTUCC `MeasurementResult` and `TransformationReceipt` semantics.

## Simulation-only benchmark proposal

Benchmark ID: `MTUCC-METROLOGY-001`

Goal: verify that Project OM does not confuse indications, calibrated measurements, corrected images, method agreement, traceability, or point estimates with uncertainty-aware acceptance.

Positive control:
- a harmless dimensional measurement with immutable raw bytes, fresh calibration chain, explicit measurement model, stated uncertainty, covariance/nonlinearity handling as required, and a declared conformity decision rule.

Negative/adversarial controls:
- 'instrument calibrated at NIST' used as the sole traceability claim;
- nominal value inside tolerance but uncertainty overlaps the decision boundary;
- probe change after calibration with no recalibration;
- significant nonlinear model evaluated only by first-order propagation;
- correlated inputs treated as independent;
- corrected image presented without raw image or transform provenance;
- manual drift anchor without operator/parameter record;
- 0.8 nm uncertainty from one CD-AFM measurand reused as generic AFM accuracy;
- method agreement promoted to SI traceability;
- future projected sub-nm/s² atom-interferometer performance promoted to demonstrated performance;
- posterior ML uncertainty promoted to measurement uncertainty without calibration;
- stale reference/certificate version;
- a forced atomic identity assignment for OOD data;
- a pass/fail decision with no declared decision rule.

## Candidate implementation work after Phase-1 trust gates

1. Add typed simulation-only schemas for the MTUCC records above.
2. Build a deterministic uncertainty engine with:
   - linear propagation,
   - covariance support,
   - Monte Carlo propagation for nonlinear models,
   - immutable random seed for reproducibility in tests.
3. Add a conformity-decision module implementing explicit declared policies, including `INCONCLUSIVE`.
4. Add transformation-chain receipts for drift correction and image reconstruction.
5. Add calibration-state invalidation events (`TIP_CHANGED`, `PROBE_REPLACED`, `THERMAL_CYCLE`, `COLLISION`, `CALIBRATION_EXPIRED`).
6. Run `MTUCC-METROLOGY-001` before permitting measurement-derived scientific claims in Vishnu.

## What remains hypothetical / unresolved

- MTUCC itself is an architecture proposal; Project OM has not demonstrated SI-traceable physical metrology.
- The recent Bayesian SPM reconstruction preprint is not treated as a validated metrology standard.
- No reviewed evidence supports the idea that atomic-resolution images alone are sufficient to certify atom identity, chemical identity, or fabricated-object correctness.
- The acceptable uncertainty and decision risk for future Project OM physical targets remain target-specific and must not be hard-coded globally.

## Prioritized next questions

1. What minimum harmless benchmark can exercise traceability, covariance, nonlinear uncertainty propagation, and decision rules without any physical actuation?
2. Which Project OM claim types require SI traceability versus a documented specified-reference chain?
3. How should Vishnu combine independent measurement results when uncertainties are correlated?
4. How should calibration invalidation be propagated through dependent evidence receipts after a probe/tip state change?
5. Which atom-scale identity claims require orthogonal chemistry/spectroscopy rather than imaging alone?
6. How should ALVEC preserve corrections when a later calibration revision changes the interpretation of an earlier measurement?

## Safety/state boundary

This file authorizes no hardware control, experiment, fabrication, wet-lab action, particle/nuclear action, or physical measurement campaign. It is a docs-only, simulation-oriented research specification. It does not claim Project OM has demonstrated any physical, metrological, scientific, Vishnu, Mahesh, or Phase-1 capability.