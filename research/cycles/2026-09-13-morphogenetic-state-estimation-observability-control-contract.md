# Research cycle: morphogenetic state observability, estimation and closed-loop control

Date: 2026-09-13 UTC. Scope: primary-literature review plus an implementation-ready, simulation-only Project OM contract for observing and estimating living developmental state. This note does **not** authorize wet-lab, genetic, organoid, optogenetic, robotic or physical execution and does not claim that Project OM has observed or controlled a living developmental system.

## Why this pass

The cumulative Project OM research branch already contains BDC for developmental semantics and MIBC for initial geometry, dynamic material boundaries, transport fields, morphogen schedules and developmental timing. The next unresolved architecture problem is **partial observability**.

A living structure can look morphologically similar while differing in transcript state, chromatin state, signaling history, mechanical state or future fate. Conversely, high-dimensional molecular assays usually destroy the sampled cells or tissue, so a sequence of destructive snapshots is not automatically a trajectory of the same physical cells. A control loop therefore cannot safely be represented as `image -> state -> action`. It needs explicit observation semantics, sensor perturbation, latent-state uncertainty, data-association identity, model inference status and causal intervention evidence.

For Brahma the relevant abstraction is a partially observed dynamical system:

`x_(t+1) ~ f(x_t, u_t, theta) + process_uncertainty`
`y_t ~ h(x_t, sensor_t) + measurement_uncertainty`

where `x_t` is latent developmental state, `u_t` is a bounded intervention, and `y_t` is what a particular assay actually observes. The observer must return a distribution/uncertainty-bearing state estimate rather than silently treating `y_t == x_t`.

## Primary evidence reviewed

### A. 2026 non-destructive transcriptomics by vesicular export (NTVE)

N. Armbrust et al., *Non-destructive transcriptomics via vesicular export*, **Nature Communications 17, 3812 (2026)**, published 25 April 2026. DOI: 10.1038/s41467-026-72072-w.

Primary source: https://doi.org/10.1038/s41467-026-72072-w

Evidence status: **peer-reviewed experimental longitudinal population transcriptomics in engineered living cell systems**.

#### Method and demonstrated scale

NTVE uses an inducible HIV-1-Gag-derived, non-infectious budding system plus RNA-binding adapters to package and export RNA in virus-like particles into the culture supernatant. The stable NTVE_PABP implementation exports polyadenylated cytoplasmic transcripts. Matching HEK293T NTVE and lysate samples showed Pearson correlation 0.95 and Spearman rho 0.88 across detected genes; 14,522 genes were detected in both NTVE and lysate samples, while 1,423 were lysate-only in that comparison. The authors also found an expected 3-prime read-depth bias and depletion of mitochondrial transcripts.

The system was integrated into human iPSC lines and used for daily longitudinal monitoring during 5–7 day trilineage differentiation and a 9-day cardiomyocyte differentiation protocol. Visible cardiomyocyte contraction began on day 6 in the reported experiment. Raw RNA-seq data, processed data, source data, genetic constructs and processing code are publicly deposited.

#### What was actually demonstrated

- a genetically engineered living cell population can repeatedly export RNA that provides a useful longitudinal readout of changes in cytoplasmic transcript abundance;
- the exported transcript distribution substantially agrees with destructive lysate RNA-seq in the tested systems;
- daily population-level expression dynamics can be followed through directed differentiation without lysing the monitored culture at each time point;
- inducible export did not show a significant viability/cytotoxicity effect in the reported hiPSC assay at the tested condition.

#### Hard boundaries

`NON_DESTRUCTIVE_TRANSCRIPTOMICS` is not equivalent to unmodified native sensing. The cells are engineered to express an export apparatus and the export must be induced and validated in each relevant protocol. NTVE currently does not export nuclear-localized transcripts, including many non-coding and small nucleolar RNAs. Most importantly for Brahma, the method does **not** currently assign individual exported endogenous transcripts to individual cells. The organoid/ex-vivo-slice use discussed by the authors is a future extension; this paper did not demonstrate longitudinal transcriptomics of an intact organoid with single-cell identity.

A population-level NTVE readout is therefore a `LIVE_POPULATION_PROXY`, not a complete per-cell latent state.

### B. Foundational Live-seq: direct same-cell transcript sampling, but sparse and invasive

W. Chen et al., *Live-seq enables temporal transcriptomic recording of single cells*, **Nature 608, 733–740 (2022)**. DOI: 10.1038/s41586-022-05046-9.

Primary source: https://doi.org/10.1038/s41586-022-05046-9

Evidence status: **peer-reviewed experimental same-cell longitudinal transcriptomic sampling**.

Live-seq uses FluidFM to withdraw a small cytoplasmic biopsy from a living single cell, followed by an ultra-low-input RNA-seq workflow. In the initial mouse brown preadipocyte test it detected on average about 2,100 genes at roughly one million reads per sample. Extracted volumes ranged roughly 0.2–3.5 pL with an average around 1.1 pL across the tested cell types. Post-sampling viability was about 85–89%, only modestly below conventional dissociation in the authors' comparison, and the authors found only limited transcriptomic perturbation under their tests.

The most important evidence for Project OM is the sequential-sampling experiment. Forty-four adipose stromal cells were sampled, but only **eight paired before/after transcript profiles** passed quality control. Those cells could be followed after differentiation, providing genuine same-cell trajectory anchors. The paper also shows that conventional trajectory inference can generate spurious connections that are absent from directly tracked Live-seq cells.

#### Hard boundaries

Live-seq provides a rare direct longitudinal molecular anchor, but it is neither non-contact nor perfect. Sampling is a physical biopsy, viability is below 100%, recovered transcriptomes are partial, throughput is limited, and the sequential paired dataset was small. Brahma must not use a small set of directly observed trajectories to silently certify all inferred trajectories in a heterogeneous tissue.

`SAME_CELL_DIRECT_SAMPLE` is stronger than snapshot-based inference, but still has sampling perturbation and missing-state uncertainty.

### C. 2026 SPOT: high-throughput label-free morphodynamics are not a transcriptome

F. Y. Zhou et al., *Identifying phenotype-genotype-function coupling in 3D organoid imaging using Shape, Appearance and Motion Phenotype Observation Tool (SPOT)*, **Nature Communications 17, 8410 (2026)**, published 17 August 2026. DOI: 10.1038/s41467-026-75506-7.

Primary source: https://doi.org/10.1038/s41467-026-75506-7

Evidence status: **peer-reviewed experimental label-free longitudinal imaging plus independent molecular/fluorescent cross-checks**.

SPOT computes a standardized 2,185-dimensional Shape-Appearance-Motion feature representation from time-lapse images. In a 96-well human duodenal-organoid drug experiment, 60–100 organoids were seeded per well and imaged hourly for five days; 516,503 segmented **organoid instances** were generated from 96 videos. Across the broader study the authors analysed more than 1.6 million mouse and human organoid instances under genetic and chemical perturbations. Source data, scRNA-seq data, simulated datasets and the SPOT code are available.

The paper cross-validates parts of the imaging phenotype with independent fluorescent death markers, a normalized growth metric, and scRNA-seq. It links irregular morphogenesis to altered WNT-associated states in the tested intestinal-organoid systems.

#### Critical claim correction

The phrase “image-transcriptome” in the paper is an analogy for a high-dimensional image phenome. SPOT does **not** directly measure RNA. Likewise, >1.6 million organoid instances are repeated segmented observations across time and conditions, not >1.6 million independent organoids. The paper itself reports >9,000 organoids in one high-content setting and at least three technical video replicates per condition.

Morphodynamic features are therefore powerful longitudinal observations, not a complete latent-state readout. Batch/plate effects were present and the authors discuss normalization/alignment strategies. A visually inferred state must remain `IMAGE_DERIVED_STATE_ESTIMATE` until molecular or functional evidence supports stronger identity claims.

### D. 2026 stVCR: reconstructed trajectories from destructive snapshots are model inference

Q. Peng, P. Zhou & T. Li, *stVCR: spatiotemporal dynamics of single cells*, **Nature Methods 23, 542–553 (2026)**. DOI: 10.1038/s41592-026-03010-3.

Primary source: https://doi.org/10.1038/s41592-026-03010-3

Evidence status: **peer-reviewed computational method validated on simulations and applied to real spatial-transcriptomic datasets**.

Spatial transcriptomics is destructive, so samples collected at successive time points are usually different cells and often different biological replicates. stVCR addresses this using a generative dynamical optimal-transport model with an unbalanced setting for proliferation/death, rigid-transformation-invariant spatial alignment and optional biological priors. It reconstructs continuous differentiation, population growth and spatial migration from time-series spatial transcriptomic snapshots and was applied to axolotl brain regeneration and 3D Drosophila development. Code, tutorial notebooks and a reproducible Code Ocean capsule are public.

Simulation benchmarks provide ground truth for interpolation/reconstruction tests; the real biological datasets do not provide the same direct per-cell longitudinal ground truth because the assay destroys the sample. Reviews of the field additionally note that biological priors become particularly important when temporal sampling is sparse.

#### Hard boundary

A reconstructed stVCR path is `MODEL_INFERRED_TRAJECTORY`, not a directly observed lineage or migration track. A method name such as “video cassette recorder” cannot be allowed to promote inferred intermediate states into video-like direct measurement. Priors, alignment assumptions, time-point density and model class must remain attached to each trajectory claim.

### E. 2025 optogenetic Sonic hedgehog control: actuator command, physical field and cell-state response are distinct

D. Benzinger & J. Briscoe, *Investigating morphogen and patterning dynamics with optogenetic control of morphogen production*, **Developmental Cell 60, 3421–3430.e6 (2025)**. DOI: 10.1016/j.devcel.2025.07.019.

Primary source: https://doi.org/10.1016/j.devcel.2025.07.019

Evidence status: **peer-reviewed experimental spatiotemporal morphogen-source control in an in-vitro mouse neural-progenitor model**.

The authors engineered a dual small-molecule/light-controlled Shh production system. In rectangular micropatterns, a roughly 125 micrometre edge region was illuminated repeatedly from differentiation days 3–6, allowing about 40 micropatterns per experiment to be patterned. The resulting cell-identity domains extended roughly 100 micrometres beyond the localized source region in the reported setup. The study shows that positional identity depends on both Shh concentration and exposure duration.

The reported extracellular Shh half-life below 1.5 h is not a direct molecule-by-molecule lifetime measurement. It is a model-constrained estimate from observed response/clearance dynamics; the sampled posterior had a median clearance corresponding to a shorter half-life and a tail compatible with even faster clearance. The paper explicitly notes a finite width of the induced-expression boundary and other model limitations.

#### Architecture lesson

`ACTUATOR_COMMAND` (light), `SOURCE_EXPRESSION` (producer-cell output), `EXTRACELLULAR_MORPHOGEN_FIELD`, `INTRACELLULAR_SIGNAL_STATE`, and `CELL_FATE_MARKER_STATE` are different objects with different delays and uncertainties. Closed-loop control cannot compare the commanded light pattern directly with a target cell-fate map and call the error “morphogen error.”

### F. 2026 spatially localized morphogen delivery in human neural organoids

F. Yang et al., *Distinct spatial patterning and transcriptomic landscapes of human neural organoids by localized delivery of morphogens*, **Cell Stem Cell 33, 438–453.e7 (2026)**. DOI: 10.1016/j.stem.2026.01.008.

Primary source: https://doi.org/10.1016/j.stem.2026.01.008

Evidence status: **peer-reviewed experimental human neural-organoid patterning with spatial transcriptomic endpoint validation**.

The work used a Matrigel-free passive-diffusion morphogen-gradient generator to produce localized exogenous gradients and reported dorsal–ventral and rostral–caudal regionalization using Shh/WNT-related or retinoic-acid cues. Spatial transcriptomics showed regionalized identities in early patterned organoids and neurogenesis/migration signatures at later stages.

This is strong evidence that spatially localized inputs can bias organoid regionalization. It is not closed-loop control, and the spatial transcriptomics used to validate regional identity is an endpoint/destructive measurement rather than a continuous observation of the same cells. It therefore complements but does not eliminate the observability problem.

## Cross-paper result: developmental control is a partially observed state-estimation problem

The combined evidence supports a hierarchy of observation channels:

1. `DIRECT_LIVE_TRACKING`: direct physical object identity over time, but usually low molecular dimensionality.
2. `SAME_CELL_LIVE_BIOPSY`: molecular data from the same cell at multiple times, with sampling perturbation and throughput limitations.
3. `LIVE_POPULATION_EXPORT`: repeated molecular readout from one living population, but no endogenous single-cell assignment.
4. `LABEL_FREE_MORPHODYNAMICS`: scalable longitudinal morphology/motion, but molecular state is indirect.
5. `DESTRUCTIVE_SINGLE_CELL_OR_SPATIAL_SNAPSHOT`: rich molecular/spatial state at one time, but destroys exact-cell longitudinal identity.
6. `MODEL_INFERRED_TRAJECTORY`: continuous latent path reconstructed from snapshots/priors; useful, but not directly observed.
7. `FUNCTIONAL_READOUT`: physiology/behavior relevant to the target claim; often sparse but required for function.

No channel dominates every axis. Brahma therefore needs sensor fusion with explicit uncertainty and provenance rather than a single “ground truth state” field.

## Architecture change: MSEOC v0.1

Add a simulation-only **Morphogenetic State Estimation, Observability & Control Contract (MSEOC)** downstream of BDC/MIBC and upstream of any future biological controller.

### 1. `LatentDevelopmentalState`

Represents the state Brahma cares about but cannot assume is fully observed: lineage mixture, transcript/chromatin state, signaling history, spatial identity, mechanical context, metabolic/viability state and function-relevant variables. Each field is `KNOWN`, `ESTIMATED`, `UNOBSERVED` or `NOT_APPLICABLE`; absence is never silently imputed as normal.

### 2. `ObservationChannel`

Every sensor/assay must bind:
- modality;
- spatial, temporal and molecular resolution;
- single-cell versus population scope;
- destructive versus longitudinal status;
- object-identity persistence;
- perturbation/phototoxicity/biopsy/export burden;
- latency and integration window;
- measurement/calibration provenance;
- which latent-state variables it can and cannot observe.

### 3. `ObservationReceipt`

Immutable record of raw observation identity, time window, sample/cell/organoid identity, preprocessing/transformation chain, QC state and MTUCC uncertainty. A derived image cluster, exported-RNA profile or trajectory embedding cannot overwrite raw evidence.

### 4. `ObservationModel`

Binds the mapping `p(y|x, sensor_state)`. For ML/inference-based sensors this includes checkpoint/training domain, calibration, OOD status, target labels, uncertainty calibration and known non-identifiabilities.

### 5. `StateEstimate`

Must be posterior/distributional where ambiguity matters. Required fields include estimated state, credible/confidence region, alternative compatible states, contributing observation channels, temporal validity and estimate age.

### 6. `ObservabilityAssessment`

Brahma must explicitly decide whether the requested control variable is identifiable with the active sensor set. States:
- `OBSERVABLE_IN_TESTED_DOMAIN`
- `PARTIALLY_OBSERVABLE`
- `NON_IDENTIFIABLE`
- `OOD_OR_UNKNOWN`

If two materially different latent states predict the same available measurements, control requiring discrimination between them must fail closed or request an additional safe observation channel.

### 7. `PhysicalIdentityAndTrajectory`

Directly tracked cell/organoid identity is separated from inferred correspondence across destructive snapshots. stVCR/optimal-transport couplings are stored as probabilistic associations, not persistent physical IDs.

### 8. `InterventionIntent`

A control input records target state variable, bounded intervention class, expected mechanism, evidence domain, predicted delay, reversibility, safety/authorization state and the observation needed to judge outcome. In this research pass all biological/physical intervention execution is disabled.

### 9. `InputFieldReceipt`

A command is not the realized field. Light pattern, source-gene expression, secreted morphogen field, receptor signaling and downstream fate marker require separate receipts when evidence exists. Model-derived field estimates stay labelled `MODELLED`.

### 10. `CausalResponseEvidence`

Correlation between a live-image phenotype and a molecular state is not sufficient for a controller to claim a causal action model. Causal evidence must retain controls, intervention identity, dose/time domain, replicate/batch scope and competing explanations.

### 11. `ClosedLoopDecision`

Possible research-simulation decisions:
- `OBSERVE_MORE`
- `HOLD`
- `SIMULATION_INTERVENE`
- `REPLAN`
- `ABORT_LOW_OBSERVABILITY`
- `ABORT_OOD`
- `ABORT_SENSOR_DISAGREEMENT`
- `TARGET_REACHED_IN_MODEL`

No physical or biological action state exists in this version.

### 12. `ClaimDisposition`

Keep separate:
- `LIVE_SIGNAL_OBSERVED`
- `POPULATION_MOLECULAR_CHANGE_OBSERVED`
- `SAME_CELL_TRAJECTORY_PARTIALLY_OBSERVED`
- `LATENT_STATE_ESTIMATED`
- `TRAJECTORY_MODEL_INFERRED`
- `CAUSAL_RESPONSE_VERIFIED_IN_TESTED_DOMAIN`
- `FUNCTION_VERIFIED`
- `CLOSED_LOOP_CONTROL_SIMULATED`
- `PHYSICAL_CLOSED_LOOP_CONTROL_UNSUPPORTED`

## State-estimation rules for Brahma

A future observer should never collapse all measurements into one vector without modality semantics. A practical inference graph is:

`Raw observations -> MTUCC-valid measurement receipts -> modality-specific likelihoods -> identity/time alignment -> OOD checks -> fused state posterior -> observability test -> simulated controller decision -> next observation`

Three fail-closed invariants are especially important:

- **identity invariant:** destructive snapshots cannot become exact-cell trajectories without direct lineage/tracking evidence;
- **sensor invariant:** an image, exported transcript pool or reporter only measures the variables its assay supports;
- **control invariant:** achieving a proxy/marker target does not certify complete developmental or functional target attainment.

## Simulation-only candidate experiments

1. **Hidden-state aliasing:** construct two latent developmental states with nearly identical morphology but different molecular/future-state dynamics. Verify morphology-only sensing returns `PARTIALLY_OBSERVABLE`; adding a molecular channel resolves the ambiguity.
2. **Snapshot-vs-track adversary:** generate true cell tracks, destroy identity at each time point, then reconstruct with optimal transport. Quantify where a plausible population flow differs from true individual trajectories and ensure Brahma labels it `MODEL_INFERRED_TRAJECTORY`.
3. **Population-mixture identifiability:** simulate NTVE-like aggregate transcript export from multiple subpopulations. Show that multiple single-cell mixtures can produce the same bulk export profile and prevent per-cell state claims.
4. **Actuator-to-field delay model:** simulate command -> source expression -> extracellular morphogen -> intracellular response with distinct time constants. Verify a controller that assumes zero delay oscillates or overshoots while an uncertainty-aware observer remains stable.
5. **Observer OOD test:** train a morphology-to-state observer on one perturbation family, shift geometry/cell line/signaling regime, and ensure calibrated OOD detection blocks control.
6. **Sensor scheduling/value-of-information:** trade high-rate low-dimensional imaging against sparse destructive/high-dimensional snapshots and same-cell biopsy anchors. Optimize information gain in simulation while accounting for sensor perturbation.
7. **Multimodal disagreement:** inject disagreement between image-derived and molecular state estimates and require `OBSERVE_MORE/ABORT_SENSOR_DISAGREEMENT` rather than averaging into false certainty.

## Project OM integration

- **BDC** defines biological target class, lineage and developmental-state semantics.
- **MIBC** defines spatial initial conditions, boundaries, transport environment and signaling schedule.
- **MTUCC** governs measurement traceability, transformations and uncertainty.
- **MSEOC** governs what is observable, what is inferred, state fusion, identity continuity and simulated feedback decisions.
- **ALVEC** governs promotion from observations/analyses to scientific claims.
- Future controller code, if ever considered, must remain behind independent safety/authorization gates and cannot be inferred from simulation success.

The immediate safe implementation priority is a typed MSEOC schema plus the adversarial benchmark in `research/benchmarks/morphogenetic-state-estimation-observability-control-v0.1.json`, followed by the seven software-only experiments above.

## Prioritized next research questions

1. Which combinations of longitudinal morphology, reporter dynamics and sparse molecular anchors maximize developmental-state observability without materially perturbing the system?
2. How should Brahma quantify non-identifiability when multiple latent developmental states explain the same observation history?
3. Can same-cell anchors such as Live-seq be used to calibrate trajectory-inference uncertainty without incorrectly transferring confidence to unobserved cells?
4. How should state-estimate confidence decay after an intervention when actuator-to-field delays and feedback are uncertain?
5. Which functional readouts are minimally necessary before a molecular/morphological target can be promoted to a function-level developmental claim?
6. How should cross-cell-line, cross-organoid and cross-species domain shifts invalidate an observer or controller model?

## Current scientific boundary

The reviewed literature demonstrates real advances in same-cell molecular sampling, longitudinal population transcriptomics, label-free organoid morphodynamics, computational reconstruction from destructive snapshots, and controlled morphogen-source perturbation in scoped experimental systems. It does **not** demonstrate a universal non-invasive full-state sensor, exact continuous molecular state knowledge for every cell in a developing organoid, or a general closed-loop system that can observe and steer arbitrary morphogenesis to a specified mature functional organ.

Project OM has not demonstrated biological state sensing, organoid control, morphogen control, transcriptomic measurement or any physical biological capability. This pass defines the evidence and software semantics required before Brahma could evaluate such claims.
