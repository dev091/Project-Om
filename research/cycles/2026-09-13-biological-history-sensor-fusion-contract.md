# Research cycle: biological history recording and multimodal sensor fusion

Date: 2026-09-13 UTC. Scope: primary-literature review plus an implementation-ready, simulation-only Project OM contract for retrospective molecular recording, chronic functional sensing, cross-modal alignment and information-aware sensor scheduling. This note does **not** authorize wet-lab, genetic, genome-editing, organoid, implantation, robotic or physical execution and does not claim that Project OM has recorded or controlled a living biological system.

## Why this pass

The cumulative Project OM research branch already contains BDC for developmental semantics, MIBC for initial-condition/boundary control, and MSEOC for partially observed developmental-state estimation. MSEOC established that no single assay can be treated as a complete latent-state readout. The next implementation gap is **history**.

A developmental controller may need to know not only the current state but how the system arrived there. Live imaging or electrophysiology can provide a continuous low-dimensional trace; endpoint molecular assays can provide high-dimensional state but destroy or fix the sample; engineered molecular recorders can preserve aspects of prior signaling for later readout. These modalities are not interchangeable. They have different integration kernels, delays, saturation, perturbation, spatial support and identity semantics.

The evidence in this pass supports a new architectural rule:

`latent biological history -> sensor/recorder transfer function -> encoded or live observation -> readout/calibration -> cross-modal association -> uncertainty-bearing history estimate`

Brahma must never invert that chain as if the observed record were the latent history itself.

## Primary evidence reviewed

### A. GEMINI: retrospective intracellular chronology with explicit calibration and reporter latency

Y. Yan et al., *Genetically encoded assembly recorder temporally resolves cellular history*, **Nature 652, 1049-1059 (2026)**. DOI: 10.1038/s41586-026-10323-y.

Primary source: https://doi.org/10.1038/s41586-026-10323-y

Evidence status: **peer-reviewed experimental retrospective intracellular history recording in engineered cells, xenografts and mouse brain**.

#### Method and demonstrated scale

GEMINI (granularly expanding memory for intracellular narrative integration) is a computationally designed self-assembling protein lattice that grows in living cells. Distinct fluorescent HaloTag-ligand timestamps and signal-dependent reporter subunits become incorporated into the expanding lattice, creating concentric, tree-ring-like spatial records that are read after fixation.

The authors monitored growth over 48 h and modeled particle radius as `r=(K*t+A)^(1/3)` under their tested conditions. The population-average linearized growth fit had R²=0.995 and individual particles had mean R²=0.982. In a dye-mimetic timing experiment with more than 200 particles per ground-truth time group, 75.9% of decoded single-particle event times were within ±1 h, 98.2% within ±2 h and 100% within ±3 h. When recording began 48 h after expression and continued for another 36 h, timing precision degraded: the reported timing standard deviation was 2-4 h and 92.9% of particles were within 6 h of ground truth.

For physiological NF-κB recording, the recorder used a transcriptional reporter. TNF events introduced at 3, 6 and 9 h were decoded at 4.82±1.35, 7.72±1.59 and 10.71±1.18 h, respectively—roughly a two-hour lag associated with transcription/translation. Signal deactivation also showed about a two-hour lag due in part to persistence of reporter mRNA. With a destabilized boosted reporter, two NF-κB events separated by 15 min could still be distinguished in the reported condition. This is **event-separation resolution**, not 15-min absolute timing accuracy.

The authors extended the method to HEK293T xenografts and mouse brain. In the xenograft experiment, 5×10^6 engineered cells were implanted; inflammation-driven NF-κB records were spatially associated with vascular context. Complete data and custom analysis code are publicly available on GitHub.

#### What was actually demonstrated

- a growing intracellular assembly can preserve retrospective, spatially readable records of selected reporter activity;
- timestamps plus a calibrated growth model can support hour-scale absolute chronology over a bounded window;
- engineered reporter dynamics can distinguish events separated by 15 min under the boosted NF-κB condition;
- recorder output can quantify signal amplitude over calibrated ranges;
- the system can function in tested xenograft and mouse-brain settings.

#### Hard boundaries

GEMINI is not a direct real-time observation of the underlying pathway. The physical record is read retrospectively, and physiological channels include transcription/translation and degradation kinetics. Absolute chronology depends on timestamps and a calibrated growth model. Temporal resolution is not constant over recorder age. The recorder entered only one daughter after cell division in the reported observation, so it cannot be assumed to preserve lineage-complete history. The authors also observed a modest basal IκBα/phosphorylation shift and cell-type-specific morphological effects, so “minimal perturbation” is not “zero perturbation in every cell type.”

Reproducibility evidence is comparatively strong for a new platform because source datasets and analysis code are public, but independent replication in unrelated laboratories is not established by the paper itself.

### B. INSCRIBE: cumulative genetic memory can encode amplitude or duration, but identifiability is conditional

K. Hao et al., *Genetic recording and in situ readout of single-cell signaling memory*, **Nature Chemical Biology (2026)**. DOI: 10.1038/s41589-026-02168-3.

Primary source: https://doi.org/10.1038/s41589-026-02168-3

Evidence status: **peer-reviewed experimental endpoint genetic signal recording in engineered mammalian cells**.

#### Method and demonstrated scale

INSCRIBE uses a CRISPR adenine base editor (ABE) to write irreversible A-to-G edits into synthetic genomic barcode arrays at a rate coupled to signal-responsive transcription. The final edit fraction is read by a two-channel ratiometric fluorescence assay; amplicon sequencing provides an independent molecular cross-check. In the described design, barcode arrays contain 12 repeated editable target units.

The authors engineered HEK293-derived lines for WNT and BMP recording. Three-day experiments showed signal-dependent edit accumulation. Duration experiments tracked accumulation for up to approximately 6-7 days depending on the barcode line: two configurations remained near-monotonic across the tested window, while a faster BMP barcode approached a nearly fully edited state after about four days. The final paper reports persistent BMP-response memory in progeny for up to three weeks. Final raw amplicon datasets are deposited in NCBI SRA and processed analysis pipelines are archived on Zenodo.

#### What was actually demonstrated

- selected WNT/BMP pathway activity can be transformed into a cumulative, single-cell-readable genomic record in the engineered lines;
- with an experimentally specified calibration, endpoint edit fraction can recover signal amplitude over a fixed recording window or duration at a known input level;
- a persistent correlation between initial and later BMP responses can be measured across progeny;
- barcode sequence stability/readout can be cross-checked using long-read sequencing.

#### Hard boundaries

A cumulative edit level is not an unconstrained continuous waveform. If both amplitude and duration are unknown, a single cumulative scalar can be non-identifiable unless additional structure or measurements are supplied. Saturation destroys linear sensitivity at long durations or high write rates. The authors explicitly note that a single cis-regulatory element may not capture all dimensions of pathway activity and that ABE expression can have off-target RNA-editing effects. WNT/BMP calibration therefore cannot be transferred to arbitrary pathways, cell types or in-vivo systems without new evidence.

The final publication provides SRA data and Zenodo analysis code, strengthening reproducibility, but the engineered biology and recorder response still require domain-specific replication.

### C. In situ graphene-seq: chronic function plus endpoint molecular state on the same tissue, not continuous multi-omics

J. Lee et al., *In situ graphene-seq: spatial transcriptomics and chronic electrophysiological characterization of tissue microenvironments*, **Nature Communications (2026)**. DOI: 10.1038/s41467-026-73883-7.

Primary source: https://doi.org/10.1038/s41467-026-73883-7

Evidence status: **peer-reviewed experimental multimodal functional/molecular measurement in engineered cardiac tissues**.

#### Method and demonstrated scale

The platform embeds transparent, stretchable graphene/PEDOT:PSS mesh electrodes into hiPSC-derived cardiac organoids. PEDOT:PSS reduced 1-kHz electrode impedance from 1319±600 kΩ to 168.7±156.1 kΩ while retaining greater than 80% visible-light transmission. Electrodes maintained electrochemical/structural integrity for more than 60 days in PBS at 37 °C.

In organoids, the same representative 16-channel system was recorded across five sessions. A representative trace was obtained 22 days after device integration, and stable extracellular field-potential recordings were reported over two weeks. Electrical sessions lasted 2-5 min at 10 kHz. After the final electrical measurement, the same tissue/electronics hybrid was fixed and subjected to imaging-based in situ sequencing. Fluorescent electrode barcodes, 3D segmentation and spatial alignment linked electrode-localized electrical features with nearby transcriptomic/cellular states.

In a designed heterogeneous cardiac microtissue, the paper compared CM-only and cardiomyocyte/endothelial co-culture regions and demonstrated spatially aligned electrical and molecular heterogeneity. Imaging data are deposited in BioImage Archive, single-cell reference data are in GEO, and analysis code is archived on GitHub/Zenodo.

#### What was actually demonstrated

- chronic extracellular electrical measurements can be obtained from embedded transparent electronics in a 3D cardiac tissue model;
- endpoint in situ transcriptomic data can be acquired from the same tissue architecture after chronic functional recording;
- the modalities can be spatially co-registered sufficiently to relate local electrophysiology to molecularly defined niches in the tested platform.

#### Hard boundaries

The transcriptome is measured after fixation; it is not continuously observed during the preceding electrical history. An electrode measures extracellular activity over a finite spatial support and is not automatically an exact single-cell intracellular sensor. “Same sample” is stronger than unrelated-sample integration, but exact cell/electrode identity still depends on segmentation and spatial registration. The cross-modal classifiers were proof-of-concept analyses in a deliberately structured tissue model; they do not establish universal transfer.

### D. Foundational XRI work: protein history recorders already exposed calibration and inheritance limits

C. Linghu et al., *Recording of cellular physiological histories along optically readable self-assembling protein chains*, **Nature Biotechnology 41, 640-651 (2023)**. DOI: 10.1038/s41587-022-01586-7.

Primary source: https://doi.org/10.1038/s41587-022-01586-7

Evidence status: **peer-reviewed foundational intracellular protein history recording**.

Expression recording islands (XRIs) store state-dependent tags along continuously growing intracellular protein chains. The paper demonstrated histories in cultured neurons and living mouse brain, with fraction-of-a-day resolution over days to weeks in reported use. Critically, the authors explicitly state two limitations that remain architecturally important: a large non-replicating assembly cannot be assumed to copy and partition cleanly across daughter cells, and the demonstrated time axis requires calibration. Their discussion characterizes the current calibrated temporal resolution as around one day and leaves the maximum recording duration unresolved. Data/code and constructs are publicly deposited.

GEMINI improves several of these limitations, but it does not erase the general rule: **recorder geometry is not a clock unless a clock/calibration mechanism is actually supplied**.

### E. DNA Typewriter: event order is a different observable from event time

J. Choi et al., *A time-resolved, multi-symbol molecular recorder via sequential genome editing*, **Nature 608, 98-107 (2022)**. DOI: 10.1038/s41586-022-04922-8.

Primary source: https://doi.org/10.1038/s41586-022-04922-8

Evidence status: **peer-reviewed experimental ordered DNA-event recording in mammalian cells**.

DNA Typewriter uses sequential prime editing of a tandem DNA tape. Each edit both records a symbol and activates the next site, so physical position on the tape preserves event order. The proof of concept encoded/decoded thousands of symbol identities across configurations, constructed a longer tape potentially supporting up to 20 serial events, and used tape accumulation with scRNA-seq to reconstruct a monophyletic lineage of 3,257 cells across at least 20 generations and 25 days of clonal expansion.

The important Project OM boundary is semantic: `A happened before B` is not the same observation as `A happened at 08:32`. Sequential tape provides order unless an independent timing model or timestamp channel is added. Recorder capacity is also not the same as per-cell realized error-free history.

## Cross-paper synthesis

The new evidence supports six distinct information types that Brahma must not collapse:

1. **Live functional trajectory** — e.g. extracellular electrophysiology. Strong temporal continuity, limited molecular state.
2. **Retrospective protein history** — e.g. XRI/GEMINI. Selected past events encoded in recorder geometry, with recorder kinetics and calibration.
3. **Retrospective genetic history** — e.g. INSCRIBE/DNA Typewriter. Persistent edits encode cumulative activity or order, with editing kinetics, saturation and perturbation.
4. **Destructive/terminal molecular state** — high-dimensional endpoint state but no direct continuous past.
5. **Cross-modal association** — a probabilistic/registered link between observations, not automatic identity equality.
6. **Model-inferred history** — deconvolution or state reconstruction constrained by the observation model; not direct measurement.

A history-aware Brahma observer therefore needs to preserve both **what information a channel can encode** and **what information has been lost**. Event order, absolute time, duration, amplitude, frequency and causal mechanism are separate claim dimensions.

## Architecture change: BHSFC v0.1

Add a simulation-only **Biological History & Sensor Fusion Contract (BHSFC)** as an extension of MSEOC.

### 1. `RecorderIdentity`

Required fields:
- recorder class and carrier (protein assembly, genomic edits, etc.);
- construct/version identity;
- host/cell/tissue domain;
- activation and readout mode;
- biological signal or proxy coupled to the writer.

### 2. `RecorderTransferFunction`

Represents how latent signal becomes stored memory:
- write latency;
- integration kernel/window;
- dynamic range;
- saturation;
- persistence/decay/reset;
- growth/edit-rate model;
- calibration domain;
- parameter/model uncertainty.

A recorder cannot be inverted outside this domain without `OOD_OR_UNKNOWN`.

### 3. `TemporalSemantics`

Stores separately whether evidence supports:
- event order;
- absolute time;
- duration;
- amplitude;
- frequency/cycle structure;
- minimum resolvable event separation;
- absolute timing-error distribution;
- valid recording window.

This prevents the GEMINI 15-min event-separation result from becoming a 15-min absolute clock claim, and prevents DNA Typewriter order from becoming absolute time.

### 4. `RecorderPerturbationState`

Tracks:
- engineered/genetic/physical intervention;
- known stress/off-target effects;
- division/lineage behavior;
- host-system scope;
- uncertainty about perturbation.

“Minimal impact in tested assays” remains evidence-scoped, never `ZERO_PERTURBATION`.

### 5. `EncodedMemoryReceipt`

Immutable evidence object containing:
- physical sample/cell identity;
- memory-carrier identity;
- write interval;
- readout time;
- raw data reference;
- preprocessing/decoding chain;
- QC;
- calibration/model version.

Raw readout and decoded history must both be preserved.

### 6. `LiveSensorReceipt`

For continuous channels such as electrophysiology:
- sensor/electrode identity;
- time window and sample rate;
- spatial support;
- signal-processing chain;
- noise/calibration;
- raw trace reference.

A live functional trace does not acquire unmeasured molecular variables simply because an endpoint assay is later co-registered.

### 7. `CrossModalAnchor`

Required before modalities can be fused:
- same physical sample continuity;
- exact-cell versus same-region versus population scope;
- spatial registration method;
- temporal alignment method;
- association probability/uncertainty;
- segmentation/deformation uncertainty.

`SAME_TISSUE` is not automatically `SAME_CELL`.

### 8. `StateHistoryEstimate`

Brahma stores a posterior over compatible histories, including:
- direct/live components;
- recorder-inferred components;
- model-inferred components;
- alternative compatible histories;
- temporal and amplitude uncertainty;
- validity domain.

If a cumulative recorder cannot distinguish amplitude from duration, the result must remain multimodal/non-identifiable.

### 9. `SensorDependenceModel`

Multimodal fusion must represent shared errors and common proxies. Two channels driven by the same reporter or calibration are not independent just because they are numerically distinct.

### 10. `InformationGainAssessment`

Simulation-only planner object:
- current posterior;
- candidate observation;
- predicted observation model;
- expected entropy/decision-loss reduction;
- measurement cost;
- perturbation cost;
- model uncertainty.

Value-of-information is a planning calculation, not evidence that a biological measurement is safe or authorized.

### 11. `SensorScheduleDecision`

Allowed research-simulation decisions include:
- `OBSERVE_MORE`;
- `KEEP_MONITORING`;
- `TERMINAL_ASSAY_IN_SIMULATION`;
- `STOP_NO_EXPECTED_INFORMATION_GAIN`;
- `NON_IDENTIFIABLE_REQUIRE_NEW_CHANNEL`.

No decision in this contract grants physical execution permission.

## Claim promotion rules

BHSFC adds the following fail-closed distinctions:

`EVENT_ORDER_RECORDED` != `ABSOLUTE_TIME_CALIBRATED`

`ABSOLUTE_TIME_CALIBRATED` != `DIRECT_REAL_TIME_OBSERVED`

`RETROSPECTIVE_SIGNAL_HISTORY` != `COMPLETE_CELL_STATE_HISTORY`

`LONGITUDINAL_FUNCTION_OBSERVED + ENDPOINT_MOLECULAR_STATE_OBSERVED` != `CONTINUOUS_MOLECULAR_TRAJECTORY`

`CROSS_MODAL_ALIGNMENT_SUPPORTED` requires identity/registration uncertainty.

`SENSOR_FUSION_SIMULATED` can never promote itself to physical closed-loop control.

## Project OM integration

BHSFC is not a replacement for MSEOC. MSEOC owns latent developmental state, posterior estimation and observability decisions. BHSFC supplies history-bearing observation channels, transfer functions and multimodal temporal semantics.

MTUCC supplies calibration and measurement uncertainty for sensors/readout. ALVEC owns immutable scientific-claim promotion/correction. MIBC supplies developmental timing, geometry, transport and signaling-field context. BDC supplies biological identity/developmental scope.

No production Brahma executor, wet-lab adapter or biological actuator should be added from this pass.

## Simulation-only validation work

The companion benchmark `BHSFC-HISTORY-FUSION-001` defines 26 acceptance/adversarial tests and six safe software experiments.

The highest-value experiments are:

1. **Recorder-kernel deconvolution** — generate latent pulses and pass them through delays, integration, growth/editing, noise and saturation. Require multiple compatible histories when inversion is non-identifiable.
2. **Temporal-aliasing phase diagram** — separately map event-separation resolution and absolute timing error across recorder age, timestamp density and reporter turnover.
3. **Correlated sensor fusion** — ensure shared reporter/calibration noise does not produce fictitious confidence gains.
4. **Recorder inheritance** — compare non-replicating protein memory with inheritable DNA memory across division and explicitly track history loss.
5. **Spatial-registration stress test** — deform tissue/electrode/cell coordinates and require same-cell claims to fail before broader same-region claims.
6. **Value-of-information scheduling** — choose simulated observations based on uncertainty reduction minus cost/perturbation, while retaining execution authorization as `false`.

## Evidence grades for this pass

- **Experimentally demonstrated:** bounded history recording with GEMINI, INSCRIBE, XRI and DNA Typewriter; chronic electrical recording plus terminal spatial molecular mapping with graphene-seq.
- **Literature-backed architecture inference:** recorder transfer functions, event-order/time separation, explicit cross-modal registration uncertainty and non-identifiable history states are necessary to avoid claim inflation.
- **Simulation proposal:** the six BHSFC software experiments and value-of-information scheduler.
- **Hypothesis:** combining calibrated complementary history channels could make some developmental states more identifiable than any one sensor alone. This must be measured in simulation/experiment; it is not assumed true because more modalities are present.
- **Not demonstrated by Project OM:** any biological recording, genetic editing, electrophysiology, organoid experiment, developmental control or physical sensor fusion.

## Prioritized next research questions

1. Which recorder/sensor combinations produce genuinely complementary information after shared-error covariance is accounted for?
2. How should Brahma estimate information gain when recorder-transfer parameters themselves are uncertain or drifting?
3. What minimum registration confidence is required for `SAME_CELL`, `SAME_REGION` and `SAME_TISSUE` fusion claims?
4. How should history loss at cell division or recorder saturation propagate into downstream developmental-state confidence?
5. Can safe simulation benchmarks define a sensor-selection policy that improves identifiability without pretending to authorize biological execution?

## Project-state boundary

This pass adds a docs/data-only research specification and simulation-only benchmark to the cumulative research branch. It does not modify production Brahma, does not authorize biological execution, and does not claim that Project OM has reproduced any external experimental capability.
