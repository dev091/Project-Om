# Research cycle: morphogenesis initial conditions, dynamic boundaries and developmental-state control

Date: 2026-09-13 UTC. Scope: primary-literature review plus an implementation-ready, simulation-only Project OM contract for living morphogenesis. This note does **not** authorize wet-lab, biological, genetic, bioprinting, tissue-culture, robotic or physical execution and does not claim that Project OM has fabricated an organoid, tissue or living structure.

## Why this pass

Project OM already has BDC for developmental-state semantics, HSAC for self-assembly, CRNC for reaction networks, MTUCC for measurement claims and ALVEC for scientific claim promotion. A gap remains between those layers: **morphogenesis is not determined only by cell identity or a named protocol. Initial geometry, dynamic boundary mechanics, transport fields, developmental timing and latent intracellular state can change the realized structure even when the nominal cells and ingredients are the same.**

For Brahma, these variables must become explicit state in the model rather than metadata. The implementation target is a fail-closed contract that prevents a planner from representing living self-organization as `cells + protocol -> fixed structure`.

## Primary evidence reviewed

### A. 2026 stress-relaxing granular bioprinting and organoid self-organization

A. J. Graham et al., *Stress-relaxing granular bioprinting materials enable complex and uniform organoid self-organization*, **Nature Materials 25, 1239-1251 (2026)**, DOI: 10.1038/s41563-026-02519-4.

Primary source: https://doi.org/10.1038/s41563-026-02519-4

Evidence status: **peer-reviewed experimental tissue engineering; direct evidence that initial geometry and long-timescale/large-strain matrix relaxation alter morphogenesis**.

#### Method and demonstrated scale

The authors developed a granular Matrigel-alginate composite (MAGIC matrix) that behaves as a yield-stress material for embedded printing at low temperature and supports viscoelastic relaxation during culture. Rheology was measured at printing and culture-relevant temperatures, including long-time stress-relaxation tests and micrometre-scale nanoindentation. Dense cell/organoid suspensions were spatially deposited with a piezoelectric printhead and then allowed to self-organize.

The system supported multiple mouse and human tissue models spanning endodermal, ectodermal and mesodermal lineages. The paper reports patterned organoid arrays and long vascular cords; these are spatially controlled living constructs, not evidence for a centimetre-scale mature organ. Source data are published and custom analysis code is archived.

#### What was actually demonstrated

- materials with similar short-timescale mechanical behavior can produce different morphogenesis when their longer-timescale, larger-deformation stress relaxation differs;
- printed intestinal organoids with ~250 micrometre centre-to-centre spacing contacted and fused, whereas 500 or 1,000 micrometre spacing remained distinct for at least the reported observation window;
- in 3 x 3 arrays at 500 micrometre spacing, the central local environment differed from the periphery and late crypt morphology diverged; the authors hypothesize nutrient depletion and/or autocrine gradients rather than claiming a uniquely established mechanism;
- z-depth relative to the matrix-media interface altered growth and crypt formation, demonstrating that spatial position changes the effective culture environment;
- controlled initial conditions substantially reduced organoid heterogeneity relative to manual seeding.

#### Hard boundaries

A printed coordinate is an **initial condition**, not a complete future shape specification. Centimetre-scale patterned vascular cords do not establish centimetre-scale mature vascular organs. Matrix modulus at one strain/frequency cannot substitute for the full time- and strain-dependent rheology relevant to morphogenesis. The central-array phenotype does not uniquely identify nutrient depletion versus autocrine signaling; Brahma must keep that mechanism as `HYPOTHESIS/UNRESOLVED` unless directly measured.

### B. 2026 programmable 3D shape from cellular nematic stresses

P. Guillamat et al., *Guidance of cellular nematic elastomers into shape-programmable living surfaces*, **Science 392, 317-323 (2026)**, DOI: 10.1126/science.adz9174.

Primary source: https://doi.org/10.1126/science.adz9174

Evidence status: **peer-reviewed experimental active-matter morphogenesis with theory/simulation cross-support**.

The study combined surface patterning, live-cell imaging, traction-force microscopy and a model coupling contractile nematics to thin-sheet mechanics. Cellular orientation and topological defects generated patterned active stress fields. When the living sheet was detached from its substrate, stress relaxation produced reproducible out-of-plane deformations whose shape depended on the programmed nematic pattern.

This is strong evidence that **mechanical field topology plus a release event can encode a later three-dimensional shape transformation**. It is not organogenesis. The theoretical framework is predictive within the tested class but does not certify arbitrary cell types, material boundaries, organ-level functionality or general 3D living-object fabrication.

### C. 2026 multi-omic organoid atlas and morphogen screen

N. Azbukina et al., *Single-cell multi-omic atlas and morphogen screening informs midbrain and hindbrain organoid engineering*, **Nature Neuroscience 29, 1548-1558 (2026)**, DOI: 10.1038/s41593-026-02316-x.

Primary source: https://doi.org/10.1038/s41593-026-02316-x

Evidence status: **peer-reviewed experimental developmental-state mapping and perturbation; transcriptomic/chromatin identity evidence rather than complete tissue-function equivalence**.

The authors profiled **104,452 cells** across five time points from day 7 through day 120 and three human iPS-cell lines using paired transcriptome and chromatin-accessibility measurements. Existing posterior-brain organoid protocols produced mixed regional identities; 57% of neurons in the profiled atlas carried hindbrain rather than midbrain signatures. The group then screened 48 morphogen conditions spanning ten modulators, with single-cell readouts and biological replicates, and found conditions enriching previously underrepresented posterior-brain cell types.

The architecture lesson is that morphogen **identity, concentration, combination and timing window** must be part of the state transition. A protocol name is insufficient. Cross-mapping to developing human-brain atlases provides valuable identity evidence, but transcriptomic/chromatin similarity is not a direct demonstration of neuronal physiology or whole-region function; the paper itself notes the need for complementary functional assays.

### D. 2026 stage-gated cell competition in mosaic gastruloids

S. Frenster et al., *Mosaic gastruloids reveal a temporal restriction for developmental cell competition*, **Nature Cell Biology 28, 875-889 (2026)**, DOI: 10.1038/s41556-026-01923-x.

Primary source: https://doi.org/10.1038/s41556-026-01923-x

Evidence status: **peer-reviewed experimental developmental timing effect in a 3D mouse gastruloid model**.

The authors show that p53-deficient supercompetitor cells affect neighboring wild-type cells only in a restricted developmental window, approximately 48-96 h in the tested gastruloid system. As few as two p53KO cells (~1.3% of the initial population) measurably affected neighbors. Changing initial gastruloid size from 75 to 600 cells changed absolute size/cell number but did not shift the competition timing, supporting a developmental-stage gate rather than a simple cell-count threshold.

For Brahma, elapsed time and measured developmental state cannot be replaced by population size. The same genotype and cell mixture can have different interaction rules at a different developmental stage. Gastruloids remain models of selected developmental processes, not full embryos.

### E. 2026 post-transcriptional state changes body-plan-like patterning

D. Taborsky et al., *Regulation of mRNA poly(A) tail length governs mammalian body plan formation in gastruloids*, **Nature Communications (2026)**, DOI: 10.1038/s41467-026-76897-3, published 29 August 2026.

Primary source: https://doi.org/10.1038/s41467-026-76897-3

Evidence status: **peer-reviewed experimental perturbation in mouse gastruloids with single-cell CRISPR/transcriptomic evidence**.

Loss of the Cnot8 deadenylase caused widespread poly(A)-tail elongation and transcript stabilization, shifted mesoderm differentiation toward ectopic notochord fate and disrupted axial patterning. This demonstrates that a latent **post-transcriptional cell state** can alter morphogenesis even when external geometry or a named differentiation protocol is held conceptually constant. Source data and transparent peer review are available.

The result is specific to the tested mouse gastruloid system. It does not justify direct human transfer, whole-body reconstruction, or arbitrary control of mammalian body plans.

## Cross-paper result: morphogenesis is path- and boundary-dependent

The evidence supports a stateful representation:

`LivingTargetDefinition -> CellPopulationState -> InitialConditionGeometry -> BoundaryMaterialState -> SignalingSchedule -> TransportEnvironment -> DevelopmentalState -> MechanicalField -> MorphogeneticTrajectory -> OutcomeDistribution -> MultiAssayIdentity -> FunctionalClaimDisposition`

The important consequence is that two systems with the same nominal cell types can diverge because of spacing, depth, matrix relaxation, release conditions, developmental stage, morphogen timing or intracellular regulatory state. Conversely, similar morphology does not prove identical cell composition or function.

## Architecture change: MIBC v0.1

Add a simulation-only **Morphogenesis Initial-Condition & Boundary Contract (MIBC)** between BDC/HSAC/CRNC and downstream MTUCC/ALVEC claim promotion.

### 1. `CellPopulationState`

Must bind lineage/cell type, genotype where relevant, epigenetic/post-transcriptional state when known, developmental stage, cell counts and proportions, viability, source/lot or cell-line identity, and uncertainty. Unknown state is recorded as `UNKNOWN`, not silently defaulted.

### 2. `InitialConditionGeometry`

Must bind initial size/shape, local density, spatial coordinates, inter-tissue spacing, z-depth, orientation, support geometry and coordinate uncertainty. Geometry is versioned as part of the causal state, not presentation metadata.

### 3. `BoundaryMaterialState`

Must bind matrix composition plus rheology at the **timescales and deformation range relevant to the target process**. A scalar elastic modulus is insufficient when stress relaxation, yielding or remodeling matter. Boundary changes and release/detachment events are first-class transitions.

### 4. `SignalingSchedule`

Must bind signal/morphogen identity, concentration/dose class, combination, start/stop times, sequence and measured or inferred exposure uncertainty. Results are scoped to the tested schedule and cell-state domain.

### 5. `TransportEnvironment`

Must represent media access/perfusion, diffusion path or depth, nutrient/oxygen status when measured, waste accumulation and known autocrine/paracrine source/sink fields. When a mechanism is not measured, competing explanations remain explicit rather than being collapsed to one cause.

### 6. `DevelopmentalState`

Elapsed clock time is not enough. Bind measured state markers where available, protocol phase and evidence for permissive windows. Transitions observed at one developmental stage cannot be transferred to another without evidence.

### 7. `MechanicalField`

For mechanically guided morphogenesis, represent orientation/nematic field, topological defects, traction/stress evidence, substrate constraint and release events. Simulated stress fields remain `MODELLED` until measurement supports them.

### 8. `OutcomeDistribution`

Morphogenesis is distributional. Record formation fraction, morphology distribution, cell-type composition distribution, spatial architecture, replicate/batch variability, assay and observation window. Do not force one deterministic endpoint from heterogeneous outcomes.

### 9. `IdentityAndFunctionEvidence`

Keep morphology, transcriptomic identity, chromatin identity, protein markers, electrophysiology, perfusion/transport assays and tissue-level function separate. Transcriptomic similarity does not promote directly to functional equivalence or organ identity.

### 10. Scale and reproducibility

Scale must be multidimensional: cell count, characteristic length/area/volume, culture duration and number of independently produced constructs. Pattern length, tissue maturity and functional scale are separate. Source-data/code availability improves auditability but is not equivalent to independent external replication.

## Claim states

- `INITIAL_CONDITIONS_DEFINED`
- `SELF_ORGANIZATION_OBSERVED`
- `MORPHOGENESIS_PATTERN_REPRODUCIBLE_IN_TESTED_DOMAIN`
- `CELL_TYPE_COMPOSITION_VERIFIED`
- `SPATIAL_ARCHITECTURE_VERIFIED`
- `MECHANICAL_SHAPE_TRANSFORMATION_VERIFIED`
- `TRANSPORT_OR_PERFUSION_FUNCTION_VERIFIED`
- `TISSUE_FUNCTION_VERIFIED`
- `ORGAN_EQUIVALENCE_UNSUPPORTED`
- `FULL_DEVELOPMENTAL_RECONSTRUCTION_UNSUPPORTED`
- `OUT_OF_SCOPE_OR_UNKNOWN`

No state automatically promotes to the next.

## Simulation-only candidate experiments

1. **Geometry/depth transport toy model:** hold an intrinsic developmental program fixed while varying inter-object spacing and depth; verify that the model does not force identical outcomes when transport fields differ.
2. **Viscoelastic-boundary test:** construct two boundaries with similar small-strain modulus but different long-time stress relaxation and verify different predicted folding constraints.
3. **Temporal-gate test:** implement a state-dependent interaction window and show why cell count cannot substitute for developmental phase.
4. **Morphogen schedule/OOD test:** use a response surface where concentration and timing interact; verify that untested schedules remain `OOD/UNKNOWN` rather than being interpolated with unjustified certainty.
5. **Active-nematic sheet test:** map a prescribed orientation/defect field through a bounded thin-sheet model and preserve the result as `SIMULATION`, not living-tissue demonstration.
6. **Multi-assay identity test:** create a synthetic case where external morphology matches a target but cell-type composition or functional assay does not; claim promotion must stop.

## Project OM integration

- **BDC** provides lineage/developmental semantics and biological target class.
- **HSAC** covers programmed assembly/interaction graphs where applicable.
- **CRNC** covers chemical/signaling reaction networks and condition domains.
- **MIBC** adds spatial initial conditions, dynamic material boundaries, transport fields and developmental timing.
- **MTUCC** governs rheology, geometry, concentration, force and assay measurement claims.
- **ALVEC** governs promotion from measurements/analyses to scientific claims.

The immediate implementation priority is a typed MIBC schema plus the adversarial benchmark in `research/benchmarks/morphogenesis-initial-condition-boundary-v0.1.json`. No production Brahma code or physical adapter is authorized in this pass.

## Current scientific boundary

Literature now demonstrates substantial control over initial conditions, matrix mechanics, morphogen exposure, active-stress topology and developmental state in specific living model systems. It does **not** demonstrate arbitrary de novo organ construction, deterministic morphogenesis from arbitrary feedstock, whole-organ equivalence from transcriptomic similarity, or general-purpose living fabrication. Project OM has not experimentally demonstrated any of these physical/biological capabilities.