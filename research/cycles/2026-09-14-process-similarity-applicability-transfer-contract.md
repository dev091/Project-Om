# Research cycle: process similarity, applicability, and transfer

Date: 2026-09-14 UTC. Scope: primary-literature and authoritative-source review plus an implementation-ready, **simulation-only** Project OM contract for deciding whether a process model, control law, reaction condition, or manufacturing result may be transferred across scale. This note does **not** authorize chemical synthesis, biological culture, photochemical processing, reactor operation, additive manufacturing, autonomous hardware, or production deployment. It does not claim that Project OM has physically scaled, fabricated, manufactured, or validated any process.

## Why this pass

The cumulative Project OM branch already contains STMQC for scale transfer/manufacturing/qualification. The unresolved gap is upstream of qualification: **how Brahma decides whether the source and target processes are physically similar enough for any transfer claim to be credible at all**.

A larger system is not a geometrically enlarged copy in the physical sense unless all mechanisms that matter to the claimed observable remain in the same relevant regimes. Heat transfer, momentum transport, mass transfer, mixing, reaction, gas-liquid exchange, light penetration, residence-time distribution, shear, phase behavior, and controller dynamics can scale differently. A single scale-up rule such as constant power/volume can therefore preserve one property while breaking another.

This pass adds the rule:

`ScientificQuestion -> PhenomenonInventory -> SourceScaleState -> TargetScaleState -> SimilarityVector -> RegimeComparison -> MechanismInvarianceHypothesis -> TargetAnchorEvidence -> ModelFormUncertainty -> CrossScaleApplicability -> TransferValidationReceipt -> STMQC disposition`

No similarity analysis, simulation, transfer-learning model, or dimensional argument can by itself promote a physical target-scale claim to `EXPERIMENTALLY_DEMONSTRATED`.

## Primary and authoritative evidence reviewed

### A. Foundational similitude: Buckingham's Pi theorem is necessary structure, not a guarantee of complete physical equivalence

E. Buckingham, *On Physically Similar Systems; Illustrations of the Use of Dimensional Equations*, **Physical Review 4, 345-376 (1914)**. DOI: 10.1103/PhysRev.4.345.

Evidence status: **foundational theoretical dimensional-analysis result**.

Buckingham formalized physical similarity in terms of dimensionless combinations of the quantities controlling a phenomenon. The essential implementation lesson for Brahma is not merely to calculate familiar dimensionless numbers, but to make the relevant **phenomenon set explicit first**. Two systems can be similar with respect to one physical relation while not being similar with respect to another.

Hard boundary: dimensional consistency and matching selected Pi groups do not prove that omitted physics is negligible. A transfer claim remains conditional on the mechanism inventory being complete enough for the claimed observable.

### B. Experimental millireactor scale-up: preserving geometry-sensitive flow regimes can preserve key transport behavior

H. Liu et al., *Seamless scale-up of tube-in-tube millireactors by annular structure and feed method design: Micromixing, residence time distribution and heat transfer*, **AIChE Journal 71, e18695 (2025)**. DOI: 10.1002/aic.18695.

Evidence status: **peer-reviewed experimental plus CFD reactor study**.

The authors deliberately combined number-up and size-up while maintaining a constant annular gap and adding a multi-hole jet inlet/deflectors. CFD and experiments showed micromixing times below 2 ms for Re_h > 2000, plug-flow-like residence-time behavior, and reported heat-transfer capacity up to 12.4 times that of conventional comparison designs.

What was actually demonstrated: a specific tube-in-tube reactor family can be scaled while preserving useful transport characteristics when geometry and feed design are engineered to maintain the relevant regime.

Hard boundary: this does not establish universal scale invariance. The successful transfer is tied to the tested geometry, fluids, flow regime, and observables. The lesson for Brahma is that a similarity strategy may require **changing geometry**, not merely enlarging it.

Reproducibility: supporting data are supplied by the publisher; the article reports both numerical and experimental validation.

### C. Experimental photoreactor scale-up: matching mixing/reaction timescales helped preserve yield, but optical depth remained an independent mechanism

S. Chen et al., *Flat-plate mesophotoreactor with a serpentine channel and inclined baffles for balancing mixing performance and reaction throughput*, **Reaction Chemistry & Engineering (2025)**. DOI: 10.1039/D4RE00523F.

Evidence status: **peer-reviewed experimental plus COMSOL study**.

A conventional 1 mm microreactor was compared with a 5 mm x 3 mm mesoreactor. Direct geometric enlargement without baffles degraded mixing. The optimized baffled reactor restored Dean-vortex-enhanced mixing; under similar residence times it delivered nearly the same homogeneous-reaction yield as the microreactor while increasing reported reaction flux by about 180-fold. The authors explicitly compared characteristic mixing time and the second Damköhler number and also measured reaction performance. Ink-mixing experiments were used to check the CFD mixing predictions.

The paper also states why those metrics are not sufficient in isolation: light intensity attenuates with optical path length, so mixing, mass transfer, light utilization, and geometry all matter. In the extended heterogeneous reactor, yield and photochemical space-time yield changed again.

Hard boundary: `matched_Damkohler_number` or `matched_mixing_time` cannot become `FULL_PROCESS_SIMILARITY`. Photochemical transfer additionally requires an optical/absorption state and, for multiphase systems, interfacial transport.

Reproducibility: article data are included in the electronic supporting information.

### D. Experimental biological counterexample: the 'right' similarity criterion is outcome- and mechanism-dependent

A. Neuss et al., *Scale-up of CHO cell cultures: from 96-well-microtiter plates to stirred tank reactors across three orders of magnitude*, **Journal of Biological Engineering 19, 5 (2025)**. DOI: 10.1186/s13036-024-00475-8.

Evidence status: **peer-reviewed experimental mammalian-cell scale-transfer study**.

The study compared CHO DP12 cultivation in 96-deep-well plates, 50 mL shake flasks, and a 600 mL stirred-tank working volume. Matching maximum oxygen-transfer capacity produced comparable conditions between shaken systems, but transferring that criterion to the stirred tank caused excessive hydromechanical stress. A later transfer using volumetric power input as the criterion reproduced key metabolite trajectories and final antibody titer across the tested scales.

The reported working-volume range was 0.4 mL to 600 mL. Two independent plate/flask experiments included 66-72 microplate replicates and three shake-flask replicates per experiment; the STR experiments used explicit off-gas and offline assays.

Hard boundary: a parameter that is a good scaling coordinate within one equipment class is not automatically valid across a change in operating principle. Matching oxygen-transfer capacity did not simultaneously match cellular shear exposure. Likewise, a successful constant-P/V transfer for this CHO clone/process cannot be generalized to every cell line, medium, impeller, sparger, or scale.

### E. Lab-to-pilot transfer learning in FCC: strong target anchoring, but augmented data must not be counted as independent experiments

Z. Chen et al., *Scale-up of complex molecular reaction system by hybrid mechanistic modeling and deep transfer learning*, **Nature Communications 16, 8905 (2025)**. DOI: 10.1038/s41467-025-63982-2.

Evidence status: **peer-reviewed experimental lab/pilot process study plus mechanistic modeling and transfer learning**.

The source mechanistic FCC model represented more than 100 molecules and hundreds of reactions; approximately 10,000 source-domain samples were generated computationally for neural-network training. For naphtha 2, the target domain contained **15 actual pilot experiments**. Because 15 points were considered insufficient for network training, the authors expanded the target dataset by interpolation and studied augmented dataset sizes ranging from 40 to 980 samples. The transferred model was then evaluated against the pilot experimental data.

The physical source and target systems were meaningfully different: laboratory operation was batch/isothermal, whereas the larger riser context is continuous/adiabatic with different flow and catalyst-transport behavior. The transfer architecture therefore kept molecular-reaction information distinct from scale-dependent process representations.

What was demonstrated: within the studied FCC family, a mechanistic-plus-transfer-learning strategy could use sparse pilot evidence to improve cross-scale product prediction.

Hard boundaries:
- 60 or 980 interpolated target-domain samples are not 60 or 980 independent pilot experiments; the empirical anchor remains 15 runs for the stated case;
- the method assumes substantial reaction-mechanism continuity and related feed/catalyst domains;
- pilot-scale validation is not industrial-scale demonstration;
- interpolation cannot establish behavior outside the convex/validated target domain.

Reproducibility: source data and code are publicly available with the article.

### F. Physics-encoded CHO transfer learning: useful computational evidence, not a new physical scale-up experiment

M. Li, M. Xiao, Z. Wu, *Physics-encoded transfer learning for scale-up modeling of CHO cell bioreactors*, **AIChE Journal 72, e70542 (2026)**. DOI: 10.1002/aic.70542.

Evidence status: **peer-reviewed simulation/methodology study with an experimentally calibrated mechanistic basis**.

The framework uses an LSTM biological backbone and FiLM conditioning to represent scale-dependent transport. It compares a 2 L source domain with an 80 L target domain using context such as kLa, power/volume, gas flow, impeller diameter and sparger area. The study's transfer-learning benchmark is generated from a mechanistic simulator; synthetic measurement noise is added. The simulator parameters draw from prior experimental CHO data (26 reported 2 L experiments and five 80 L experiments), but the 2026 model evaluation itself uses synthetic cross-scale datasets. The authors explicitly state that detailed feed schedules and absolute scales in the reference 80 L dataset are incompletely disclosed, so their validation focuses on qualitative temporal agreement.

The full simulator, training scripts and reported datasets are supplied in the supporting information.

Hard boundary: `PHYSICS_ENCODED_TRANSFER_MODEL_OUTPERFORMS_BASELINE_ON_SYNTHETIC_TESTBED` is not `EXPERIMENTAL_80L_TRANSFER_DEMONSTRATED_BY_THIS_MODEL`. Brahma must preserve the provenance of the target labels.

### G. Stirred-reactor multiobjective scale-up: single-criterion rules can hide trade-offs, but this 2026 result is computational

Y. Liao et al., *Safe multi-objective optimization of stirred reactor scale-up with a scale-aware shared-expert CFD surrogate*, **AIChE Journal (2026)**. DOI: 10.1002/aic.70478.

Evidence status: **peer-reviewed computational/CFD and surrogate-optimization study**.

The authors construct a multi-scale 3D CFD database spanning reactor geometries, scales, fluids, mixing time, heat transfer and power. A scale-aware shared-expert neural surrogate plus safe-operating-window constraint is optimized with NSGA-II. The reported optimized design reduced mixing time by 41.7% and increased heat transfer by 48.4% relative to constant-P/V scaling in the modeled design problem.

Hard boundary: this is strong evidence that competing scale objectives exist and that constant P/V can be insufficient, but the reported optimization numbers are **model/simulation outcomes** unless separately validated experimentally. Brahma must not reclassify them as physical reactor performance.

### H. Industrial-scale bioreactor CFD: model-form choices can dominate the predicted transfer coefficient

*Gas-liquid mass-transfer modeling in industrial-scale bioreactors: A standardized framework and critical assessment*, **Chemical Engineering Journal Advances 25, 100982 (2026)**. DOI: 10.1016/j.ceja.2025.100982.

Evidence status: **peer-reviewed computational critical assessment**.

The study applies multiphase CFD to a 96 m3 Rushton-impeller tank and a 134 m3 bubble column and systematically compares submodels governing kLa. Bubble-size representation and drag law dominate much of the variation in gas holdup/interfacial area/kLa, while kL and bubble-induced-turbulence choices remain relevant. The paper emphasizes that experimental validation at large scale is difficult because large-scale kLa datasets are limited.

A particularly important applicability warning is that commonly reused empirical correlations can be far outside their original fitted scale. Brahma therefore needs to store the calibration range of every correlation, closure, and surrogate rather than treating an equation name as a universal physical law.

Hard boundary: the 96 m3 and 134 m3 systems are **modeled industrial-scale geometries**, not evidence of an experimental campaign at those volumes in this paper.

### I. NIST additive-manufacturing model validation: the simplest adequate model is task- and regime-specific

V. Holla, J. Redford, P. Kopp, S. Kollmannsberger, *The trace of heat: on the predictive power of modeling transient diffusion*, **Progress in Additive Manufacturing (2025)**. DOI: 10.1007/s40964-025-01147-9; NIST publication page dated 26 June 2025.

Evidence status: **peer-reviewed modeling study with measurement comparison and authoritative NIST provenance**.

The authors test a transient heat equation with phase change and temperature-dependent coefficients for rapid-turnaround laser powder-bed-fusion scan strategies. Comparison with surface topography shows that the conduction model captures a substantial part of the evolving melt-pool morphology in that tested regime; the validated model is then used in a feed-forward-control proof of concept.

Hard boundary: success for the selected morphology/scan-regime prediction does not prove that fluid flow, recoil pressure, keyholing, porosity, composition, or every melt-pool observable is adequately represented. Model adequacy is **measurand- and regime-bound**.

## Cross-paper synthesis

The evidence supports the following Project OM rules.

1. **Similarity starts from mechanisms, not from a favorite scale-up number.** Identify the physical phenomena that can influence the claimed output before selecting dimensionless groups or empirical correlations.
2. **Similarity is vector-valued.** Reynolds, Péclet, Damköhler, power number, gas-transfer descriptors, mixing time, residence-time distribution, optical depth, interfacial area, shear exposure, thermal ratios, control bandwidth, and geometry may all matter; only the relevant subset should be required, but a single scalar is generally not enough.
3. **Matching one criterion can break another.** The CHO result is a direct experimental example: an oxygen-transfer criterion transferred poorly across an equipment-class change because shear changed.
4. **Changing geometry can be the correct scale-up strategy.** The millireactor and photoreactor studies deliberately alter internal geometry to preserve transport behavior.
5. **Dimensionless similarity does not certify omitted physics.** The photoreactor still needs optical-state accounting; multiphase reactors need interfacial-state accounting.
6. **Target empirical anchors must be counted honestly.** Interpolated, simulated, or augmented target points do not increase the number of independent physical target-scale experiments.
7. **Cross-scale ML needs provenance-preserving target labels.** Synthetic benchmark success, even when based on experimentally calibrated models, remains simulation evidence.
8. **Model-form uncertainty is distinct from parameter uncertainty.** Different physically plausible closures can produce materially different scale predictions.
9. **A correlation carries a calibration domain.** Reactor type, scale range, fluid properties, flow regime, geometry and measurement method belong to the evidence object.
10. **Process similarity is claim-specific.** A pair of systems can be similar enough for yield while not being similar enough for shear damage, product quality, defect density, lifetime, or safety margin.

## Architecture change: PSATC v0.1

Add a simulation-only **Process Similarity, Applicability & Transfer Contract (PSATC)** as an explicit precondition inside STMQC `ScaleTransferPlan` and as an applicability layer for CRNC, MIBC/BDC, ALVEC, ASEAC and manufacturing models.

### 1. `PhenomenonInventory`

Required fields:
- claim/measurand being transferred;
- candidate governing mechanisms;
- mechanisms retained in the model;
- mechanisms omitted/simplified and justification;
- evidence for each relevance decision;
- interaction/coupling graph;
- unknown mechanisms.

If an important mechanism is `UNKNOWN`, Brahma cannot return full similarity.

### 2. `ScaleState`

For source and target independently:
- geometry and characteristic lengths;
- area/volume/mass/throughput;
- operating mode (batch, continuous, pulsed, etc.);
- fluid/material properties;
- phase inventory;
- flow and residence-time state;
- thermal boundary conditions;
- mass-transfer state;
- optical/electromagnetic state if applicable;
- biological shear/transport state if applicable;
- controller/sensor bandwidth and delays;
- equipment identity and calibration.

### 3. `SimilarityVector`

Each element stores:
- dimensionless group or dimensional similarity descriptor;
- physical meaning;
- formula/version/source;
- measured vs inferred vs simulated inputs;
- source value/distribution;
- target value/distribution;
- uncertainty/covariance;
- acceptance band;
- sensitivity of claimed output to mismatch;
- regime boundary crossings.

No `similarity_score` may erase the individual components.

### 4. `RegimeSignature`

Explicit categorical/continuous regimes:
- laminar/transitional/turbulent or applicable analogue;
- diffusion-/convection-/reaction-limited;
- single-/multi-phase;
- optically thin/thick or measured attenuation regime;
- heat-transfer regime;
- catalyst/particle suspension or segregation state;
- biological stress/limitation regime;
- controller saturation/delay regime.

A regime crossing is a default revalidation trigger.

### 5. `MechanismInvarianceHypothesis`

Stores which submodels are proposed to remain invariant across scale and why. Examples include intrinsic reaction network, cellular metabolic backbone, or material constitutive law. Each hypothesis carries:
- evidence level;
- known counterexamples;
- allowed source/target domain;
- falsification observables;
- expiration/revalidation conditions.

### 6. `TargetAnchorEvidence`

Separates:
- independent physical target-scale experiments;
- repeated runs;
- interpolated/augmented samples;
- synthetic simulator samples;
- historical external data;
- endpoint vs trajectory measurements;
- destructive vs online observations.

The independent-physical-run count is immutable and cannot be inflated by augmentation.

### 7. `CorrelationOrModelDomain`

For every empirical correlation, CFD closure, surrogate, or transfer model:
- training/calibration systems;
- scale range;
- geometry range;
- fluid/material-property range;
- operating and regime range;
- target variables;
- validation systems;
- version/checksum;
- known failure modes.

### 8. `ModelFormUncertainty`

Requires an ensemble or explicit justification when multiple credible physical closures exist. Stores:
- alternate models/closures;
- prediction spread;
- common assumptions;
- target-scale experimental discrimination evidence;
- dominant structural uncertainty;
- whether spread exceeds the claim tolerance.

### 9. `CrossScaleApplicabilityAssessment`

Allowed states:
- `SIMILITUDE_SUPPORTED_FOR_EXACT_CLAIM`;
- `PARTIAL_SIMILITUDE_SUPPORTED`;
- `TARGET_ANCHORED_TRANSFER_MODEL_VALIDATED`;
- `SIMULATION_ONLY_TRANSFER_SUPPORT`;
- `MODEL_FORM_UNCERTAINTY_UNRESOLVED`;
- `REGIME_BOUNDARY_CROSSED`;
- `TARGET_DATA_INSUFFICIENT`;
- `TRANSFER_OOD`;
- `REVALIDATION_REQUIRED`.

No state here equals `EXPERIMENTALLY_DEMONSTRATED`; that comes only from scoped target-scale evidence downstream.

### 10. `TransferValidationReceipt`

Immutable receipt containing:
- source and target identities;
- claim/measurand;
- similarity vector and uncertainties;
- regime comparison;
- target-anchor count and provenance;
- model/correlation versions;
- held-out validation result;
- failure cases;
- date/equipment state;
- exact promotion allowed;
- unresolved unknowns.

## Candidate software experiments — simulation only

1. **Single-criterion failure test:** construct source/target stirred tanks with matched P/V but deliberately different mixing/heat-transfer states. Verify that PSATC rejects full similarity even when one traditional criterion is exact.
2. **Photoreactor hidden-physics test:** match residence time, mixing time and Damköhler number while changing optical depth/absorption. Verify that a yield-transfer claim remains blocked until optical similarity is assessed.
3. **Augmentation provenance test:** provide 15 independent target experiments plus 965 interpolated points. Verify that empirical target-anchor count remains 15 and confidence is not computed as if n=980.
4. **Model-form ensemble test:** run the same gas-liquid geometry with alternate bubble-size/drag closures. Treat between-model spread as structural uncertainty and fail closed when the claim tolerance is narrower than the spread.
5. **Synthetic-transfer adversary:** reproduce a 2 L→80 L transfer-learning benchmark using simulator-generated target trajectories. Verify that model success is labelled `SIMULATION_ONLY_TRANSFER_SUPPORT`, never physical 80 L demonstration.
6. **Equipment-class biological transfer test:** emulate the CHO counterexample in which an oxygen-transfer criterion matches while hydromechanical stress diverges; then compare with a criterion that better reproduces the tested biological output.
7. **Task-specific model-adequacy test:** use a reduced thermal model that is accurate for a selected melt-pool morphology observable but intentionally wrong for a coupled fluid-sensitive observable; ensure adequacy does not transfer between measurands.
8. **Regime-boundary detector:** sweep a scale transformation across laminar/transitional/turbulent or diffusion/reaction-limited boundaries and verify automatic `REVALIDATION_REQUIRED` at the crossing.

These are software/model tests only. They do not authorize physical reactor, biological, chemical, optical, thermal, or manufacturing experiments.

## Integration with existing Project OM contracts

- **STMQC:** PSATC becomes a required input to `ScaleTransferPlan`; STMQC still governs realized batches, manufacturing evidence and qualification.
- **CRNC:** reaction-network evidence may be transferable only if transport/condition changes do not push the process into an unvalidated reaction/transport regime.
- **BDC/MIBC:** biological scale transfer must account for transport, shear, oxygenation, gradient and developmental-state changes rather than volume alone.
- **ASEAC:** cross-scale CFD/ML models inherit applicability, OOD and reference-validation semantics; PSATC adds physical-regime and target-anchor structure.
- **ALVEC:** autonomous execution success does not validate the scale-transfer hypothesis; target-scale claim evidence remains independently adjudicated.
- **MTUCC:** every similarity input and target validation endpoint inherits measurement uncertainty, calibration and traceability requirements.

## Prioritized next research questions

1. Which dimensionless/regime descriptors are minimally sufficient for each Project OM process family rather than creating an uninformative universal list?
2. How should Brahma rank transfer risk when several similarity dimensions cannot be matched simultaneously?
3. What statistical rule should determine the minimum independent target-scale anchors needed for a scoped transfer claim under sparse data?
4. How should structural/model-form uncertainty be combined with measurement uncertainty without double-counting shared assumptions?
5. Can a causal mechanism graph identify which invariants are transferable and which must be relearned at target scale?
6. What explicit OOD thresholds should trigger target-scale observation, redesign, or rejection before any downstream qualification attempt?

## Current Project OM status

This pass produces a research/implementation specification and simulation-only benchmark. **Project OM has not demonstrated physical scale-up, process similarity, pilot operation, production operation, reactor control, photochemical processing, cell-culture scale-up, additive manufacturing, or manufacturing qualification.** All experimentally demonstrated physical capabilities discussed above belong to the cited external studies. Production Brahma remains outside the scope of this research branch.