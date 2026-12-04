# Project OM research pass — hierarchical self-assembly contract

Date: 2026-09-13
Status: research specification only; no physical execution authorization

## Research question

How should Brahma represent and select **programmable self-assembly** and **templated growth** as fabrication pathways without conflating them with deterministic atom-by-atom placement?

This pass focuses on experimentally demonstrated DNA-programmable assembly because it provides unusually strong evidence linking target geometry, interaction design, environment, kinetic traps, yield, and metrology across nanometre-to-millimetre scales. The goal is not to make DNA a universal Project OM substrate. The goal is to extract a scientifically defensible **assembly-control contract** that can later be generalized only when equivalent evidence exists for other chemistries/material systems.

## Evidence classification

### DEMONSTRATED — foundational programmable self-assembly

1. **Winfree et al., Nature 394, 539–544 (1998), DOI 10.1038/28998.** Synthetic DNA double-crossover tiles with designed sticky ends self-assembled into 2D crystalline forms with nanometre-scale periodic patterns visualized by AFM. This is foundational evidence that local interaction rules can encode larger-order structure.
   - Primary source: https://www.nature.com/articles/28998
   - PubMed: https://pubmed.ncbi.nlm.nih.gov/9707114/

2. **Rothemund, Nature 440, 297–302 (2006), DOI 10.1038/nature04586.** A ~7 kb single-stranded scaffold and >200 staple oligonucleotides were used to fold ~100 nm DNA origami shapes with ~6 nm feature resolution. This established a practical target-to-interaction-program-to-structure workflow, but only for DNA nanostructures under a defined folding protocol.
   - Primary source: https://www.nature.com/articles/nature04586
   - PubMed: https://pubmed.ncbi.nlm.nih.gov/16541064/

### DEMONSTRATED — modular hierarchical assembly and scale effects

3. **Weck & Heuer-Jungemann, Nature Communications 16, 1556 (2025), DOI 10.1038/s41467-025-56846-2.** A single modular DNA origami building block was reconfigured through orthogonal connection schemes into finite and periodic superstructures. Reported examples include ~94.8% AGE yield for dimers and ~91.7% for one trimer, while larger structures generally showed lower yields; some heptamers could not be confidently quantified by AGE and were low-yield in TEM. Periodic tubes reached up to 88 monomers and almost 5 µm length. The paper explicitly shows assay dependence: AGE-derived yields and TEM-derived yields can differ materially.
   - Primary source: https://www.nature.com/articles/s41467-025-56846-2
   - Key boundary: size, connection strength, incubation conditions, and mechanical stress affect yield. A single scalar `assembly_yield` without assay/protocol metadata is scientifically invalid.

4. **Saha et al., Nature Communications 16, 11392 (2025), DOI 10.1038/s41467-025-66195-9.** A ~50 nm triangular DNA-origami building block encoded both interaction specificity and binding angle. Cryo-EM, gel electrophoresis, thermodynamic modeling, and oxDNA simulations were used to derive design rules. Type and geometric specificity increased selected non-Platonic shell yields (for example triangular bipyramid 12% -> 54%, pentagonal bipyramid 6% -> 36%; gyroelongated square bipyramid 8% -> 39%; hexagonal antiprism 7% -> 30%). A T=13 shell used 260 triangles, five unique subunits, 13 unique edge interactions, seven binding angles and had a predicted maximum diameter ~340 nm. The authors note multispecies assemblies have slower kinetics and tuned annealing/concentration was required.
   - Primary source: https://www.nature.com/articles/s41467-025-66195-9
   - Key boundary: interaction geometry improves selectivity but does not make assembly deterministic; polymorphs, aggregation, thermal dependence and bond flexibility remain.

### DEMONSTRATED — macroscopic pattern area is not macroscopic molecular precision

5. **Teng et al., Nature Communications (2025), DOI 10.1038/s41467-025-58422-0.** Octahedral DNA frames (~29 nm edges) were grown into 3D superlattices on electron-beam-patterned oxide substrates. The authors produced patterned crystal arrays over >400 µm and a Brookhaven logo extending >4 mm. Secondary growth increased average crystal size from ~11.3 ± 3.5 µm to ~25.0 ± 4.3 µm in one reported condition. Functional cargos such as 10 nm Au nanoparticles and proteins were incorporated.
   - Primary source: https://www.nature.com/articles/s41467-025-58422-0
   - Critical interpretation: the 4 mm result is **macroscale-area patterning of nanoscale/microscale assembled crystallites**, not a 4 mm object with atom-by-atom arbitrary structural control. Brahma must represent `pattern_area_scale` separately from `local_structural_precision` and `crystallite_size`.

### DEMONSTRATED — off-target interactions and kinetic traps are first-class failure modes

6. **Shirt-Ediss et al., Nature Communications 17, 6859 (2026), DOI 10.1038/s41467-026-73387-4.** A multi-objective computational method enumerated/minimized four classes of off-target reactions for a specified DNA-origami design. Across triangle, rectangle, 6-helix-bundle, and tetrahedron targets, off-target-prone sequences largely failed even though all intended staples were exact Watson-Crick complements. A de Bruijn tetrahedron scaffold produced 74.8% well-folded AFM yield; two favorable 6HB variants were ~66% well-folded; the high-off-target variants across target classes were generally only 0–20% well-folded. Single-molecule optical-tweezer traces showed greater mechanical uniformity for favorable variants. The experimental predictions were blinded and folding/AFM results were independently replicated at the University of Bonn for key variants.
   - Primary source: https://www.nature.com/articles/s41467-026-73387-4
   - PMC: https://pmc.ncbi.nlm.nih.gov/articles/PMC13388973/
   - Important limitation from the authors: the selector is heuristic and ranks sequences probabilistically; it does **not** directly predict exact yield, defect location, melting temperature, folding speed, or full folding trajectory.

### DEMONSTRATED WITH LIMITED EXPERIMENTAL VALIDATION — generative inverse design

7. **Truong-Quoc et al., Nature Communications 17, 6792 (2026), DOI 10.1038/s41467-026-73578-z.** Generative SNUPI used a diffusion model trained on 450 SNUPI-simulated wireframe structures (216 2D, 234 3D) represented at base-pair level. More than 100 candidates were generated; selected structures were experimentally tested. Seven tested structures had >80% monomer yield, and four modular combinations achieved >65% dimerization yield. The framework integrates simulated equilibrium prediction and experimental validation, but the training prior is simulation-derived and experimental coverage is a small subset of the generated design space.
   - Primary source: https://www.nature.com/articles/s41467-026-73578-z
   - Critical interpretation: generative plausibility is not demonstrated manufacturability for an arbitrary out-of-distribution target.

## Scientific conclusions for Project OM

### 1. Self-assembly is a stochastic compiler, not a deterministic actuator

For a defined system, the scientifically defensible mapping is:

`TargetTopology + BuildingBlocks + InteractionProgram + EnvironmentSchedule + Nucleation/Seed State -> ProductDistribution`

not:

`Target -> guaranteed object`.

The output is a distribution containing target structures, incomplete assemblies, polymorphs, aggregates, kinetic traps and other defects. A pathway cannot be marked `DEMONSTRATED` merely because the local interactions are theoretically complementary.

### 2. Off-target interaction space must be represented explicitly

The 2026 sequence study shows that correct intended interactions are insufficient. Hidden alternative interactions can dominate the folding trajectory. Brahma therefore needs an explicit **off-target interaction graph** and a `kinetic_trap_risk` field for any self-assembly pathway.

### 3. Geometry and interaction identity are independent control dimensions

The 2025 modular-angle study demonstrates that `who binds whom` and `at what geometry` should be represented independently. Brahma should not encode an assembly interface as one opaque bond label.

### 4. Yield evidence is assay- and protocol-bound

AGE, TEM, AFM, cryo-EM, DLS and optical-tweezer readouts answer different questions. They cannot be silently merged into one universal yield score. Every empirical yield must bind at minimum:

- assay/metrology method;
- target classification criterion;
- sample preparation/purification;
- temperature/annealing schedule;
- ionic/buffer conditions;
- incubation time;
- concentration;
- number of replicates / counted objects when available;
- source revision and figure/table provenance.

### 5. Scale must be multidimensional

Brahma must separately track:

- local structural precision;
- component size;
- assembled-object size;
- crystallite/domain size;
- patterned area;
- copy number / throughput.

Millimetre-scale patterned area does not imply millimetre-scale molecularly exact monolithic fabrication.

### 6. Generative design is proposal generation, not evidence promotion

AI-generated structures may enter Project OM only as `CANDIDATE_DESIGN` until they pass deterministic syntax/routing checks, physics-based simulation, off-target/kinetic-trap screening and empirical validation within the claimed scope.

## Proposed Brahma architecture change

Add a fabrication-strategy layer before pathway execution planning.

### `FabricationStrategy`

- `DIRECT_LOCAL_OPERATION` — bounded local mechanosynthesis/atom manipulation under a capability scope.
- `PROGRAMMED_SELF_ASSEMBLY` — components carry interaction/geometry rules and assemble stochastically in solution or another medium.
- `TEMPLATED_GROWTH` — nucleation/growth is constrained by a prepared template, seed or patterned substrate.
- `HYBRID_HIERARCHICAL` — explicit composition of two or more strategies with validated handoff states.

No strategy is universally preferred. Brahma should select a strategy only when the target decomposition and available demonstrated capability scopes support it.

## Proposed Hierarchical Self-Assembly Contract (HSAC)

A future implementation should represent:

```text
AssemblyTarget
  target_topology
  target_dimensions
  local_precision_requirement
  allowed_polymorphs

AssemblyComponent[]
  component_id
  geometry
  material_or_molecular_identity
  copy_number_or_concentration
  provenance

InteractionRule[]
  interface_a
  interface_b
  interaction_identity
  geometric_constraint
  reversible
  evidence_scope

AssemblyEnvironment
  medium
  temperature_schedule
  ionic_strength_or_equivalent
  concentration_schedule
  incubation_time
  agitation/flow if relevant
  substrate/template/seed

OffTargetModel
  candidate_off_target_interactions
  scoring_method
  kinetic_trap_risk
  aggregation_risk
  unknown_interaction_policy = FAIL_CLOSED

GrowthModel
  nucleation_mode
  seeded_or_unseeded
  growth_regime
  depletion_model
  boundary_conditions

YieldEvidence[]
  value_or_interval
  metric_name
  assay
  protocol_id
  source_id
  sample_count
  uncertainty

FailureTaxonomy
  INCOMPLETE_ASSEMBLY
  OFF_TARGET_BINDING
  KINETIC_TRAP
  AGGREGATION
  POLYMORPH
  MECHANICAL_SHEAR_OR_BREAKAGE
  NUCLEATION_ERROR
  TWINNING_OR_DOMAIN_DEFECT
  DISTORTION
  UNKNOWN

AssemblyValidation
  required_metrology
  target_acceptance_criteria
  defect_thresholds
  repeatability_requirements
  out_of_distribution_gate
```

## Interaction with existing Project OM contracts

HSAC should sit downstream of the current `BrahmaResearchBlueprint` pathway layer and alongside, not inside, the previously proposed Atomic Fabrication Operation Grammar (AFOG).

Suggested future `CandidatePathway` extensions, after the Phase-1 trust/schema freeze is complete:

- `fabrication_strategy: FabricationStrategy`
- `capability_scope_id`
- `assembly_contract_id | null`
- `direct_operation_contract_id | null`
- `metrology_contract_id`
- `expected_product_distribution`
- `failure_modes[]`

A `HYBRID_HIERARCHICAL` pathway must explicitly define state handoffs. Example: direct local preparation of a seed/template -> programmed self-assembly -> patterned growth -> post-assembly metrology. No stage may inherit another stage's evidence level automatically.

## Simulation-only acceptance tests to implement later

1. **Off-target fail-closed test** — a design with perfect intended complementarity but high unresolved off-target interaction risk cannot be labeled `DEMONSTRATED` or high-confidence merely from the intended interaction graph.
2. **Assay separation test** — AGE and TEM yields for the same construct remain separate observations; no implicit averaging.
3. **Scale semantics test** — a 4 mm patterned region built from DNA superlattices must not be serialized as `4 mm molecular precision`.
4. **OOD generative test** — a generative-model proposal outside the experimentally supported design domain stays `CANDIDATE_DESIGN`/`SPECULATIVE` until independently validated.
5. **Kinetic-trap ranking test** — when two otherwise equivalent sequence variants have validated lower vs higher off-target scores, the model may rank the low-off-target variant as lower risk, but must not invent an exact yield percentage.
6. **Polymorph test** — multiple experimentally plausible closed structures must be retained as a product distribution rather than forced into one predicted target.
7. **Protocol binding test** — changing temperature, ionic strength, concentration or annealing schedule invalidates transfer of an empirical yield unless evidence supports the new protocol.
8. **Connection-strength test** — structural size and connection geometry affect uncertainty/failure risk; the engine must not assume constant per-step yield across increasing assembly order.
9. **Hybrid handoff test** — a downstream self-assembly stage may start only from a verified upstream state; a simulated/unknown seed state cannot silently become physical evidence.
10. **Unknown failure test** — an unclassified aggregate/defect remains `UNKNOWN`, not the nearest known category.

## Candidate simulation benchmark

Create `HSAC-DNA-001` as a **qualitative/ranking benchmark**, not a universal yield predictor:

- target classes: triangle, rectangle, 6HB, tetrahedron;
- input: intended interaction graph + sequence/off-target features + protocol identity;
- expected property: experimentally high-off-target variants rank as higher kinetic-trap / misfold risk than favorable variants;
- prohibited output: exact yield prediction unless the exact protocol/construct has source-bound empirical evidence;
- positive controls: tetrahedron de-Bruijn case (74.8% well-folded AFM in the cited study) and favorable 6HB cases (~66% well-folded);
- negative controls: high-off-target variants with 0–20% well-folded AFM yield in the cited study;
- replication tag: blind independent replication exists for key triangle/rectangle comparisons.

A second semantic benchmark, `HSAC-SCALE-001`, should verify that local precision, crystallite size and patterned area are never conflated.

## What remains hypothetical

- Generalizing DNA-specific self-assembly rules to arbitrary inorganic/organic matter without system-specific evidence.
- Predicting exact assembly yield from sequence/geometry alone.
- Arbitrary macroscopic object fabrication by hierarchical self-assembly.
- Universal automated conversion from a natural-language object request to experimentally manufacturable interaction rules.
- Reliable self-assembly of living tissue or organism-scale structures from a generic blueprint.

## Project priority recommendation

Do **not** change the moving Phase-1 trust-hardening production branch. Keep this as research specification/data on the cumulative research PR. After Phase-1 trust/provenance freezes, the highest-value implementation is:

1. add typed fabrication strategy and scale semantics to the research schema;
2. implement HSAC as simulation-only data classes;
3. add `HSAC-DNA-001` and `HSAC-SCALE-001` adversarial tests;
4. build a small stochastic assembly simulator that returns product distributions, not guaranteed products;
5. require explicit off-target/kinetic-trap and assay/protocol provenance before promoting a self-assembly pathway;
6. only then integrate generative inverse-design proposals as untrusted candidates feeding deterministic/physics/evidence gates.

## Evidence-quality summary

- Winfree 1998 / Rothemund 2006: peer-reviewed foundational experiments.
- Weck 2025 / Saha 2025 / Teng 2025: peer-reviewed experimental hierarchical-assembly evidence with explicit scale/yield limitations.
- Shirt-Ediss 2026: peer-reviewed computation + blinded experiments + independent replication for key constructs; strong support for off-target/kinetic-trap representation, but explicitly heuristic rather than exact-yield predictive.
- Truong-Quoc 2026: peer-reviewed generative-model work with selected experimental validation; useful for proposal generation, not universal manufacturability proof.

No claim in this note establishes a Project OM physical fabrication capability.