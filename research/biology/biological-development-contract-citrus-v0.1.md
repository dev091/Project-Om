# Project OM — Biological Development Contract (BDC) for Citrus v0.1

Status: `SIMULATION_ONLY_RESEARCH_SPECIFICATION`

Physical or biological execution authorized: **NO**

Purpose: convert current plant-regeneration and citrus-development evidence into a fail-closed Brahma contract for living biological targets. This document does not claim that Project OM can create, regenerate, grow, or engineer a citrus fruit.

## Research question

For a target such as an orange, what does current experimental biology actually justify as a computational/developmental model, and which assumptions must Brahma refuse?

## Primary evidence reviewed

### 1. Time-resolved somatic-cell reprogramming to a totipotent trajectory

Tang et al., *Cell* (2025), DOI `10.1016/j.cell.2025.08.031`, peer-reviewed primary experiment. PubMed PMID 40961939. A published erratum is linked under DOI `10.1016/j.cell.2025.10.035`.

Methods reported in the primary study include time-course live imaging, single-nucleus RNA sequencing, spatial laser-capture microdissection plus RNA-seq, genetics, and promoter analysis. In Arabidopsis cotyledons, LEC2 redirected SPCH-expressing meristemoid mother cells away from stomatal-lineage progression toward somatic embryo founder cells. A GMC-auxin intermediate and a local TAA1/YUC4 auxin-biosynthesis circuit were identified as necessary parts of the studied transition.

**What this demonstrates:** a specific differentiated plant-cell lineage can be experimentally redirected toward somatic embryogenesis through a defined, time-resolved transcriptional/hormonal trajectory.

**What it does not demonstrate:** universal totipotency of arbitrary cells, transfer of the exact Arabidopsis control logic to citrus, deterministic whole-organism regeneration from any single cell, or direct fruit construction.

Evidence class: `PEER_REVIEWED_PRIMARY_CAUSAL_DEVELOPMENTAL_TRAJECTORY`.

### 2. Citrus-specific somatic-embryogenesis control network

Wang et al., *Journal of Integrative Plant Biology* (2026), DOI `10.1111/jipb.70114`, peer-reviewed primary citrus study. Raw sequencing is reported under NCBI BioProject `PRJNA1295665`.

The study identifies a citrus auxin-regulatory cascade in embryogenic callus. CsARF5 promotes CsHAT14 expression; CsHAT14 suppresses regeneration-related targets including CsDOF3.4 and CsWOX13; CsIAA4 interaction with CsARF5 attenuates that activation. Knockdown of CsDOF3.4 impaired somatic embryogenesis and reduced cell-cycle-related expression.

**What this demonstrates:** citrus somatic embryogenesis is controlled by a species-specific regulatory network involving auxin signaling, regeneration genes, and cell-cycle state.

**What it does not demonstrate:** that one gene or hormone is a universal “regeneration switch,” that the network guarantees embryo formation across cultivars/tissues, or that somatic embryogenesis directly yields a fruit.

Evidence class: `PEER_REVIEWED_PRIMARY_CITRUS_CAUSAL_NETWORK`.

### 3. Whole-citrus regeneration and genetic-fidelity boundary

Zhang et al., *Horticulture Advances* (2024), DOI `10.1007/s44281-024-00054-3`, peer-reviewed primary experiment.

Undeveloped citrus ovules were driven through embryoid formation, bud regeneration, grafting, and plant recovery. The reported full regeneration workflow took about 3–5 months in the studied system and produced more than 20 grafted/rooted plants. Whole-genome resequencing and marker analysis found high genetic fidelity to maternal plants. The authors also report cultivar dependence and greater difficulty in monoembryonic material.

**What this demonstrates:** citrus developmental programs can be reset sufficiently to regenerate whole plants from defined starting tissues, while retaining high genomic similarity in tested material.

**Critical semantic limit:** genomic similarity is not equivalent to identity of epigenetic state, developmental state, morphology, physiology, fruit quality, or future phenotype. “Genetically faithful regenerated plant” must never be serialized as “exact copy of the maternal organism.”

Evidence class: `PEER_REVIEWED_PRIMARY_CITRUS_REGENERATION`.

### 4. Citrus juice-sac initiation is positional, temporal, and incompletely understood

Assili et al., *Planta* (2026), DOI `10.1007/s00425-026-05008-9`, peer-reviewed primary comparative experiment.

The edible citrus juice sac originates from the endocarp. The study compared a juice-sac-forming citron cultivar with a non-forming cultivar across closed flower, anthesis, and one- and two-week post-anthesis stages, using laser-capture microdissection transcriptomics, WGCNA, and metabolomics. In the forming cultivar, genes associated with DNA replication, cell proliferation, cytokinesis, cell-wall remodeling, and expansion were enriched around the period in which juice-sac primordia emerge. The paper explicitly characterizes many proposed regulators as candidates and states that mechanisms remain unclear. Metabolomics was performed on larger ovary/fruitlet material rather than the exact endocarp cell population, which limits causal interpretation.

The same study notes that juice-sac primordia become detectable around one week after anthesis and are clearly visible by two weeks in the forming cultivar. Earlier literature summarized by the authors places the origin in the innermost endocarp layers and reports primordial domes shortly after anthesis.

**What this demonstrates:** citrus fruit structure emerges from tissue-specific, spatially organized developmental programs over time; fruit identity cannot be reduced to genome plus bulk chemical composition.

**What remains unresolved:** causal control sufficient to generate a complete citrus juice-sac program de novo, full cell-state lineage maps for orange fruit development, and a validated recipe for assembling a mature fruit outside its normal developmental organ context.

Evidence class: `PEER_REVIEWED_PRIMARY_CORRELATIVE_SPATIOTEMPORAL_FRUIT_DEVELOPMENT`.

### 5. Whole-fruit development is tissue- and stage-specific

Feng et al., *Horticulture Research* / PubMed PMID 33471410 (2021), high-spatiotemporal transcriptomics of *Citrus sinensis*. Four fruit tissue types across six developmental stages were profiled. Tissue-specific co-expression networks and hormone/metabolic programs were identified, including distinct sucrose/citrate, chlorophyll, cell-wall, ABA and auxin behavior.

**Implication:** a mature orange is a coordinated multi-tissue developmental state, not a homogeneous material target.

Evidence class: `PEER_REVIEWED_PRIMARY_SPATIOTEMPORAL_OMICS`.

## Core scientific correction for Project OM

For living targets, Brahma must not model fabrication as only:

`composition + geometry -> object`.

A biologically defensible abstraction is:

`StartingBiologicalState + Genotype/EpigeneticState + SpatialContext + SignalingFields + EnvironmentHistory + Time -> Distribution over developmental trajectories -> Multi-assay phenotype evidence`

The developmental history is part of the state. Two samples with nearly identical DNA and bulk composition may occupy different cell identities, chromatin states, morphologies, metabolic states, or developmental competencies.

## Biological Development Contract (BDC)

Every biological pathway candidate should include these fields.

### 1. TargetIdentity

- species / cultivar / genotype confidence
- living vs nonliving target
- target level: cell, tissue, organ, organism, harvested product
- whether the requested target requires developmental function or only structural/chemical mimicry

### 2. StartingState

- source cell/tissue identity
- lineage/state markers
- developmental age/stage
- genomic identity evidence
- epigenetic identity evidence or `UNKNOWN`
- pathogen/microbiome status where relevant
- viability and proliferative competence

### 3. DevelopmentalContext

- neighboring tissue requirements
- positional/geometry context
- signaling gradients/fields
- mechanical boundary conditions
- nutrient/environment history
- time/history dependence

### 4. TransitionEvidence

A transition is not a generic verb such as `DIFFERENTIATE`.

It is a scoped evidence record:

`State_A + Context + PerturbationClass -> observed distribution of State_B / alternate states / failure states`

Each transition must bind species/cultivar, source tissue, assay, time window, evidence class, source, uncertainty, and whether the relationship is causal or correlational.

### 5. OutcomeDistribution

Biological transitions are represented as distributions, not a single deterministic endpoint. Required categories include:

- intended lineage/state
- alternative lineage/state
- arrested development
- dedifferentiation/callus state
- abnormal morphology
- nonviable state
- contamination/pathogen state
- `UNKNOWN`

### 6. MultiAssayVerification

No single assay certifies biological identity. Evidence classes remain separate:

- genomic sequence / variant identity
- epigenetic state
- transcriptomic state
- spatial morphology / histology
- metabolomic/chemical state
- mechanical/material properties
- physiological function
- developmental competence
- pathogen status
- sensory/quality attributes for food targets

A genomic PASS must not silently promote other assay dimensions to PASS.

## Required Brahma strategy split for an “orange” target

Brahma must distinguish at least three target interpretations before proposing a pathway:

1. `LIVING_DEVELOPMENTAL_RECONSTRUCTION` — a biologically living citrus fruit/tissue with developmental and physiological identity.
2. `BIOFABRICATED_TISSUE_ANALOG` — living or partially living engineered tissue intended to reproduce selected fruit properties without claiming natural developmental identity.
3. `NONLIVING_STRUCTURAL_BIOMIMIC` — a nonliving object matching selected geometry, texture, chemistry, color, aroma, or nutrition targets.

Evidence for one category cannot certify another. Current literature supports plant regeneration and partial developmental control; it does **not** support direct de novo construction of a complete mature orange from arbitrary feedstock.

## Fail-closed rules

- Arabidopsis lineage logic must not be promoted to citrus-specific causal logic without citrus evidence.
- A citrus somatic-embryogenesis result must not be promoted to fruit-development capability.
- Whole-plant regeneration must not be serialized as direct fruit generation.
- Genetic fidelity must not imply epigenetic, developmental, physiological, or sensory identity.
- Correlation from transcriptomics/WGCNA/metabolomics must remain `CANDIDATE_REGULATOR` unless causal perturbation evidence exists.
- Bulk tissue measurements cannot be substituted for the originating cell population without an explicit inference label.
- Developmental-stage evidence cannot be transferred to a different stage without evidence.
- Cultivar/tissue-specific regeneration success cannot be generalized to all citrus.
- Missing lineage, epigenetic, or spatial-context information must remain `UNKNOWN` rather than being imputed as normal.
- Biological execution remains disabled until separately reviewed biosafety, containment, instrumentation, provenance, and validation contracts exist.

## Simulation benchmark direction

A first BDC simulation should not attempt to “grow an orange.” It should test whether Brahma preserves scientific semantics across a small state graph:

`defined plant-cell/tissue state -> embryogenic competence -> somatic embryo -> regenerated plant`

and separately:

`flower/ovary endocarp state -> juice-sac primordium candidate trajectory`.

The benchmark should intentionally include false-transfer traps: Arabidopsis-to-citrus transfer, somatic-embryo-to-fruit transfer, genomic-fidelity-to-phenotype transfer, bulk-omics-to-cell-state transfer, and correlation-to-causation transfer.

## Immediate Project OM implementation requirements

1. Add typed `BiologicalTargetClass`, `BiologicalState`, `DevelopmentalContext`, `DevelopmentalTransitionEvidence`, and `MultiAssayIdentity` schemas after Phase-1 trust/provenance gates are stable.
2. Require `CAUSAL`, `CORRELATIVE`, `OBSERVATIONAL`, or `HYPOTHETICAL` relationship semantics on biological claims.
3. Add lineage/state provenance and time as mandatory fields; developmental time is not metadata only.
4. Integrate BDC with the existing fabrication-strategy selector: living targets may require developmental programs rather than direct atom-by-atom assembly.
5. Keep BDC simulation-only until an independent biological-safety and reproducibility review exists.

## Prioritized next research questions

1. Citrus single-cell/spatial atlases covering ovary, endocarp, juice-sac initiation, expansion, and maturation.
2. Causal validation of candidate citrus juice-sac regulators identified in 2024–2026 comparative studies.
3. Epigenetic and phenotypic fidelity after citrus somatic embryogenesis across cultivars and long-term development.
4. Quantitative transition/failure distributions for citrus regeneration rather than binary success reports.
5. How mechanical context, cell-wall state, hormone gradients, and vascular supply constrain citrus fruit morphogenesis.
6. Whether any peer-reviewed system has generated mature fruit-like citrus tissue outside normal flower/ovary development; no such capability was established in the sources reviewed in this pass.

## Project-state boundary

This is a research and software-architecture artifact. It does not change Project OM Phase-1 status, does not authorize wet-lab work, and does not claim biological or physical creation capability.
