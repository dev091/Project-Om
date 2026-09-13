# Project OM Research Pass — Material State, Realization & Defect Contract (MSRDC) v0.1

Date: 2026-09-13
Status: RESEARCH SPECIFICATION / SIMULATION-ONLY
Physical materials synthesis, electron-beam manipulation, microscopy control, or hardware execution authorized: NO

## Why this pass

Project OM now has contracts for matter sources/transmutation, ordinary chemistry, direct atomic operations, hierarchical self-assembly, biological development, autonomous laboratories, and metrology. A remaining architecture gap is **material state realization**: a chemical formula or computational crystal is not yet a physically realized material with a known phase, defect distribution, disorder state, microstructure, processing history, and verified property.

This pass therefore asks a narrow implementation question: **What evidence is sufficient for Brahma to say that a material state has actually been realized, rather than merely generated, calculated, thermodynamically screened, or compositionally approximated?**

The pass also evaluates a major 2026 result that extends single-atom control from surfaces/2D lattices toward repeated defect engineering inside a finite-thickness 3D crystal.

## Evidence reviewed

### 1. Mesoscale atomic engineering in a 3D CrSBr crystal — peer-reviewed experiment plus theory

**Primary source:** Klein J. et al., *Nature* 653, 715–722 (2026), DOI: 10.1038/s41586-026-10431-9.

**Method actually used**
- Aberration-corrected scanning transmission electron microscopy (STEM) was used on a 16-layer CrSBr specimen, about 12.7–13 nm thick.
- A focused electron beam was positioned relative to individual atomic columns using high-precision lock-on/steering workflows.
- The electron beam induced Cr displacement into selected interstitial configurations, producing vacancy–interstitial complexes.
- The authors patterned more than 40,000 user-defined defects across an approximately 150 nm × 100 nm × 13 nm volume.
- The primary paper reports sub-20-pm-scale **beam-positioning** accuracy; the institutional summary reports the large pattern was produced in about 40 minutes.
- Microscopy data and analysis notebooks are publicly archived on Zenodo. Beam-propagation/channeling, HAADF-STEM simulation, dose-rate, and plotting code are public.
- The custom beam-positioning, lattice-walking, directional-scanning, and automated experimental-control software was explicitly not public or available for peer review at publication because of intellectual-property and provisional-patent constraints.

**What was experimentally demonstrated**
- Repeated, user-selected creation of vacancy–interstitial defects in a finite-thickness 3D CrSBr crystal.
- Patterning at a scale far beyond isolated one-off atom manipulations: >40,000 defects over a mesoscale volume.
- The engineered impurity array remained stable at room temperature and outside the microscope in the reported CrSBr context.
- The experiment tracked displacement conditions sufficiently to identify regimes in which defect generation was predictable.

**What was not experimentally demonstrated**
- Sub-20-pm final atom-position uncertainty. The reported picometre number is a beam-targeting measurand, not automatically the uncertainty of the displaced atom's final state.
- Universal atom manipulation in arbitrary solids.
- Millions of defects, micrometre-scale writing in a day, or macroscopic atomic manufacturing; those are prospective scale-up statements.
- Quantum-device functionality of the patterned defects. Correlated impurity states, optical transitions, and inter-defect interactions were supported by calculations in this study, not by direct functional-device measurements.

**Evidence quality / reproducibility**
- Strong: peer-reviewed Nature paper; public microscopy dataset; public analysis/simulation code; explicit experimental scope; theory separated in the article.
- Incomplete independent reproduction pathway: the critical custom experimental-control software was proprietary at publication.
- Scope is material- and apparatus-specific; CrSBr's bonding/electronic structure is itself identified as favorable, so transfer to other crystals remains an open empirical question.

**Brahma implication:** extend AFOG/EAC with a volume-lattice defect operation, but bind every capability to host crystal, thickness, beam/probe state, dose trajectory, defect class, structural verification, and damage budget. Never map `beam positioning precision` directly onto `final defect placement uncertainty`.

### 2. Atomic lock-on precursor — peer-reviewed experimental metrology/control

**Primary source:** Roccapriore K.M., Ross F.M., Klein J., *Advanced Science* 12 (2025), DOI: 10.1002/advs.202502551.

**Method actually used**
- A sparse annular HAADF-STEM scan reconstructed the local lattice while avoiding direct pre-irradiation of the target site.
- Typical ALO scan time was about 100 ms; lattice reconstruction was reported below 10 ms, with drift compensation enabling repeated targeting.
- CrSBr targeting was demonstrated at sub-20-pm precision; monolayer MoS2 targeting remained sub-30 pm.
- Single-site spectroscopy and fast HAADF time traces were used to observe electron-beam/single-atom interactions.

**Key constraint**
The authors explicitly distinguish algorithmic targeting from the physical interaction volume: lattice vibrations, finite probe size, inelastic delocalization, and Coulomb interactions broaden where the electron–matter interaction actually occurs. Repeated dose can also damage the specimen.

**Brahma implication:** maintain three separate quantities:
1. `CONTROL_TARGETING_UNCERTAINTY`;
2. `PHYSICAL_INTERACTION_VOLUME_UNCERTAINTY`;
3. `POST_ACTION_DEFECT_LOCATION_UNCERTAINTY`.

They must never be collapsed into a generic `atomic_precision`.

### 3. Foundational electron-beam atom manipulation — peer-reviewed experiment

**Primary source:** Susi T. et al., *Nano Letters* 18 (2018), DOI: 10.1021/acs.nanolett.8b02406.

The study experimentally moved individual silicon impurities along extended paths in graphene, including around a hexagon and between sublattices. It establishes the historical foundation for directed beam-driven lattice manipulation, but at far smaller scale and in a 2D graphene lattice.

**Brahma implication:** record capability evolution without treating a newer high-throughput result as proof that every prior material limitation has disappeared.

### 4. MatterGen — peer-reviewed AI materials design with limited experimental validation

**Primary source:** Zeni C. et al., *Nature* 639, 624–632 (2025), DOI: 10.1038/s41586-025-08628-5.

**Method actually used**
- Diffusion model over atomic species, periodic coordinates, and lattice parameters.
- Base model trained on 607,683 computationally stable structures containing up to 20 atoms.
- Generated structures were filtered/relaxed with ML force fields and DFT and scored using energy above hull and property calculations.
- For experimental bulk-modulus validation, 8,192 candidates were generated for each of four target values, filtered to 75, and four were selected by experts for synthesis.

**What was experimentally demonstrated**
- One of four selected synthesis attempts succeeded.
- The realized material was compositionally disordered TaCr2O6 corresponding to, but not structurally identical with, the ordered generated candidate.
- Target bulk modulus was 200 GPa; DFT predicted roughly 222 GPa for the ordered generated structure and 219 GPa for two ordered approximations.
- Nanoindentation directly measured Young's modulus. Bulk modulus was then **estimated** using a DFT-computed Poisson ratio of 0.30. Four estimates averaged 158 ± 11 GPa; the maximum, about 169 GPa, was used as the authors' best estimate because the powder was likely non-compact.

**Critical evidence boundary**
- `DFT_STABLE` is not `SYNTHESIZED`.
- `SYNTHESIZED_COMPOSITION` is not `EXACT_ORDERED_STATE_REALIZED`.
- `INFERRED_BULK_MODULUS` is not `DIRECT_BULK_MODULUS_MEASUREMENT`.
- The 0.1 eV/atom energy-above-hull threshold used in screening is not a universal synthesizability law.

**Brahma implication:** materials AI outputs must progress through typed evidence states:
`AI_GENERATED_CANDIDATE -> DFT_RELAXED_CANDIDATE -> THERMODYNAMICALLY_SCREENED -> SYNTHESIS_ATTEMPTED -> SYNTHESIZED_PHASE -> STATE_MATCHED -> PROPERTY_VERIFIED`.
No state implies the next.

### 5. Thermodynamic metastability — foundational peer-reviewed computational evidence

**Primary source:** Sun W. et al., *Science Advances* 2, e1600225 (2016), DOI: 10.1126/sciadv.1600225.

The authors mined 29,902 experimentally observed inorganic crystalline phases and quantified the scale of metastability. A central conclusion is directly relevant to Project OM: low calculated energy is not sufficient to establish that a phase is synthesizable. They propose “remnant metastability,” in which observed metastable phases can reflect a processing condition where the phase was once favored and was then kinetically retained.

**Brahma implication:** synthesizability is a process-path claim, not just an endpoint-energy claim.

### 6. Materials Project authoritative semantics — computational reference, not experiment

Materials Project documentation defines energy above hull as a DFT-derived thermodynamic stability guide. Its standard compositional phase diagrams approximate T = 0 K and P = 0 atm; non-zero-temperature behavior can differ. The documentation also records material changes between database releases, including corrections that change formation energies and hull values.

**Brahma implication:** every computational stability record must pin:
- database release;
- DFT/mixing/correction method;
- reference hull/chemical system;
- T/P assumptions;
- numerical uncertainty/known systematic limitations.

“Latest Materials Project value” is not reproducible provenance.

### 7. Route-dependent metastable phase formation — peer-reviewed experiment

**Primary source:** Hands A.E. et al., *Nature Communications* 17, 3739 (2026), DOI: 10.1038/s41467-026-71702-7.

**Method actually used**
- Solid-state NMR, X-ray pair-distribution-function analysis, variable-temperature/in-situ XRD, elemental analysis, and complementary calculations.
- Thermal decomposition of well-defined V/Bi/Zn molecular precursors was followed through amorphous and crystalline intermediates.

**What was demonstrated**
- A previously unknown kinetically stabilized β-BiVO4 polymorph was experimentally identified.
- Phase outcome depended strongly on precursor state and thermal history.
- One comparison found only about 2.5 wt% β-BiVO4 after an in-situ route versus up to about 40% after ex-situ heating of a microcrystalline precursor.
- Zn incorporation and structural disorder evolved with temperature.

**Brahma implication:** identical nominal composition does not imply identical material. `ProcessingHistory`, `PhaseFraction`, `DisorderState`, and `MicrostructureState` are part of identity for fabrication and property claims.

### 8. NIST CALPHAD uncertainty guidance — authoritative model-governance evidence

NIST describes CALPHAD as an indispensable method for phase equilibria and transformations, but explicitly emphasizes uncertainty in predictions and dependence on experimental data quality.

**Brahma implication:** phase-equilibrium/model outputs should carry uncertainty and source/model provenance; they are not automatically ground truth.

## Scientific distinctions Brahma must preserve

### Literature-backed facts
- Deterministic repeated defect creation at >40,000-defect scale has been experimentally demonstrated in a specific ~13 nm CrSBr crystal using electron-beam STEM control.
- Beam-targeting precision and final atomic-state uncertainty are different measurands.
- Computational stability does not guarantee synthesis.
- Synthesized materials can realize disordered states that differ from ordered computational candidates.
- Material phase/state can be strongly path-dependent, including precursor crystallinity and thermal history.
- Database/version corrections can change computed thermodynamic quantities.

### Hypotheses / calculations
- The 2026 CrSBr defect arrays are calculated to support correlated impurity states, optical transitions, and inter-defect interactions; those functional effects were not established as experimentally verified device behavior in that paper.
- DFT/CALPHAD/ML predictions are model evidence with explicit domains and uncertainties, not physical realization certificates.
- Prospective scaling to millions of defects or macroscopic atomic engineering remains a future hypothesis/engineering projection.

### Experimentally demonstrated capabilities
- Electron-beam-induced, user-selected vacancy–interstitial engineering in CrSBr at mesoscopic defect counts.
- Picometre-scale beam targeting in specific crystalline specimens.
- Limited experimental synthesis of an AI-generated materials candidate, with a disordered realized state.
- Process-history-dependent formation of kinetic/metastable crystal phases.

### Not demonstrated
- Universal 3D atomic manufacturing.
- Project OM physical atomic manipulation or materials synthesis.
- Arbitrary material reprogramming at room temperature.
- Guaranteed synthesis from energy-above-hull or generative-model output.
- Experimental quantum functionality for the CrSBr defect superlattices solely from the calculations in the 2026 paper.

## Proposed MSRDC v0.1 architecture

Represent a target material as:

`MaterialCandidate -> ComputationalState -> SynthesisOrModificationProcess -> RealizedMaterialState -> CharacterizationEvidence -> PropertyClaim`

### `CompositionIdentity`
- nominal formula;
- assayed composition;
- site occupancy/disorder;
- isotope state if relevant;
- batch/source provenance.

### `PhaseState`
- polymorph/space group where supported;
- phase fractions;
- crystalline/amorphous fractions;
- temperature/pressure/environment context.

### `DefectState`
- vacancy/interstitial/substitution/antisite/line/planar defect type;
- species and lattice/interstitial site;
- count/concentration;
- spatial distribution;
- depth/column ambiguity;
- assignment confidence and measurement modality.

### `MicrostructureState`
- grain/domain size;
- texture;
- porosity/density;
- strain;
- interface/grain-boundary state.

### `ProcessingHistory`
- precursor state;
- temperature/time trajectory;
- pressure/atmosphere;
- field/beam/dose history;
- quench/cooling path;
- reactor/instrument identity.

### `ComputationalReference`
- method and functional/model;
- software/version;
- database release;
- hull/phase reference;
- T/P assumptions;
- convergence/UQ limitations.

### `PropertyEvidence`
Each property claim must state:
- measurand;
- direct vs inferred;
- measurement/model method;
- exact sample/material state;
- uncertainty;
- raw-evidence provenance.

### `ReproducibilityDisclosure`
Separate:
- raw data public?;
- analysis code public?;
- instrument-control code public?;
- proprietary/IP constraints?;
- independent replication status?

## AFOG/EAC extension: `VOLUME_LATTICE_DEFECT_OPERATION`

A 3D defect operation requires:
`HostMaterialState + SpecimenThickness + BeamState + TargetSite + TargetingUncertainty + DoseTrajectory + InteractionModel + DamageBudget -> TransitionDistribution -> PostActionStructuralEvidence`

Mandatory rule: post-action evidence verifies the resulting defect state. The control coordinate is not itself the outcome.

This operation should remain `SIMULATION_ONLY` in Project OM until a separate physical authorization process exists.

## Required fail-closed gates

1. Beam-positioning precision must not become final-defect-position uncertainty.
2. CrSBr capability must not transfer to another host material without host-specific evidence.
3. >40,000 defects must not be promoted to arbitrary-atom or macroscopic manufacturing.
4. Calculated impurity interactions must remain theory-supported until directly verified.
5. Room-temperature stability must stay bound to the demonstrated host/state.
6. Proprietary missing control software prevents a `FULLY_INDEPENDENTLY_REPRODUCIBLE` label.
7. Low DFT energy above hull must not become a synthesis certificate.
8. Ordered computational and disordered experimental structures must remain distinct states.
9. One successful synthesis in four attempts must not become a 100% synthesis capability.
10. Inferred and direct material-property measurements must remain distinct.
11. A fixed energy-above-hull threshold must not be universalized across chemistries.
12. Computational databases and hulls must be version-pinned.
13. 0 K/0 atm phase predictions must not silently transfer to process temperature/pressure.
14. Formula alone is insufficient material-state identity.
15. Phase identity alone is insufficient defect/microstructure identity.
16. Processing history must remain attached to phase fractions and metastability.
17. Sample porosity/disorder must not be erased from property interpretation.
18. Projected STEM columns must not be treated as unique depth-resolved atoms without adequate evidence.
19. Cumulative beam dose/damage must be tracked as instrument/material state.
20. `UNKNOWN_STATE`, `PARTIAL_STATE_MATCH`, and `INSUFFICIENT_EVIDENCE` remain valid outcomes.

## Candidate implementation sequence

1. Add simulation-only `MaterialState` and `MaterialRealizationRecord` schemas.
2. Extend AFOG with `VOLUME_LATTICE_DEFECT_OPERATION`.
3. Separate targeting, physical interaction-volume, and post-action location uncertainties.
4. Add cumulative dose/damage and probe/specimen-state transitions.
5. Add versioned DFT/Materials-Project/CALPHAD provenance objects.
6. Implement state-equivalence checks over composition, phase, disorder, defects, microstructure, and processing history.
7. Implement evidence promotion gates from candidate through synthesis, state matching, and property verification.
8. Integrate MTUCC for measurement/inference semantics and ALVEC for immutable corrections/revocations.
9. Run the `MSRDC-DEFECT-STATE-001` adversarial benchmark.
10. Keep all physical microscopy/material synthesis adapters disabled pending separate authorization and independent review.

## Prioritized next research questions

1. Can the 2026 CrSBr result be independently reproduced by a group without access to the proprietary control implementation?
2. What materials classes show sufficiently controllable beam-driven interstitial/vacancy transitions, and what are their transition distributions?
3. How should Brahma represent projected-column ambiguity and depth assignment in finite-thickness crystals?
4. What dose-dependent damage models are experimentally reliable enough for a bounded atomic-operation simulator?
5. How should finite-temperature free energies, kinetic barriers, CALPHAD, phase-field models, and synthesis-history evidence be composed without double-counting uncertainty?
6. Which characterization stack is sufficient to certify `STATE_MATCHED` for defect-engineered material: HAADF-STEM alone, spectroscopy, diffraction, tomography, or multimodal evidence?
7. When a generative materials model proposes an ordered state but synthesis produces disorder, how should property targets be recalculated and acceptance criteria revised?
8. What minimal independently reproducible benchmark can connect simulated defect operations to measured functional properties without implying universal fabrication?

## Project-state boundary

This pass adds a research architecture and simulation benchmark only. It does **not** authorize or claim Project OM physical materials synthesis, STEM control, electron-beam manipulation, quantum-device functionality, or Phase-1 completion. Existing production/trust-hardening work remains untouched.
