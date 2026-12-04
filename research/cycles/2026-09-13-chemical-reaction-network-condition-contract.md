# Project OM Research Pass — Chemical Reaction Network & Condition Contract (CRNC) v0.1

Date: 2026-09-13
Status: RESEARCH SPECIFICATION / SIMULATION-ONLY
Physical or chemical execution authorized: NO

## Why this pass

Project OM already has research contracts for matter source/transmutation, atomic operations, hierarchical self-assembly, autonomous laboratories, biological development, and metrology. A missing bridge remains between `feedstock exists` and `fabrication can use it`: ordinary chemical transformations are not single deterministic mappings. They are condition-dependent reaction networks with competing pathways, intermediates, side products, kinetics, thermodynamics, work-up, analytical ambiguity, scale effects, and model-domain limits.

This pass therefore asks a narrower implementation question: **What evidence is sufficient for Brahma to represent a chemical transformation or multistep synthesis route without silently converting a thermodynamic possibility, model prediction, high-confidence AI suggestion, or one-condition yield into a demonstrated general capability?**

## Evidence reviewed

### 1. Robot-assisted mapping of chemical reaction hyperspaces and networks — peer-reviewed experiment

**Primary source:** Jia Y. et al., *Nature* 645, 922–931 (2025), DOI: 10.1038/s41586-025-09490-1.

**Method actually used**
- House-built robotic liquid-handling platform with UV–Vis detection, roughly 1,000 reactions/day.
- More than 9,000 reactions were examined across several reaction classes.
- Crude UV–Vis spectra were decomposed against spectra of isolated species; conventional HPLC/NMR/MS was used to identify the basis-set components.
- Stoichiometric constraints and residual/autocorrelation diagnostics were used to reject invalid spectral-unmixing solutions and flag unmodelled species.
- Reported repeatability was about 2% relative standard deviation for repeated optical detection of the same crude and about 5% for complete experimental repeats under the same conditions.
- Robot-derived yields correlated with purified/ex-roboto analyses with R^2 = 0.96 for the tested scope.

**What was demonstrated**
- Reaction outcomes can vary over multidimensional condition spaces and can switch among major products.
- Narrow condition regions can contain unexpected products not represented in the initial model.
- In the Hantzsch network, three major products were selected in different hyperspace regions with reported maxima around 63.5%, ~66%, and 61.7% yield.
- A four-dimensional Ugi-type network was represented by a mechanistic model containing 12 reactions and 15 proton-transfer steps; the fit captured multiple maxima but still carried a reported relative standard error of 14.6% at the compared maxima.

**Constraints / evidence quality**
- The optical method fails or becomes borderline when components do not provide sufficiently distinguishable UV–Vis signals; purely aliphatic products without useful absorption above ~220 nm are an explicit limitation.
- Spectral unmixing is ill-conditioned when component spectra are strongly collinear.
- A fitted reaction-network model is not automatically a unique mechanistic proof; separate experiments were used to verify key network connections.
- The data demonstrate condition dependence for specific chemistries and apparatus, not universal smoothness or universal transferability across all reaction classes.

**Brahma implication:** a reaction record must bind the chemical identity, complete condition domain, analytical model, basis set, residual/anomaly state, and uncertainty. `A + B -> C` is insufficient.

### 2. Hyperspace exploration of the Biginelli reaction — peer-reviewed experiment

**Primary source:** Matuszczyk D. et al., *Nature Synthesis* (2026), DOI: 10.1038/s44160-026-01096-3.

**Method actually used**
- Four-dimensional regular grid of 960 conditions: three substrate concentrations plus camphorsulfonic-acid catalyst concentration.
- All reactions were run at 100 °C for 24 h.
- Iterative HPLC purification, NMR characterization, calibrated UV–Vis basis spectra, and spectral unmixing were used.
- Eight HPLC/NMR iterations were required to obtain a 12-component basis set that adequately represented the hyperspace.
- Key product structures and network links were checked with higher-specificity methods, including X-ray diffraction and separate reactions.

**What was demonstrated**
- A previously unrecognized pseudo-seven-component transformation was discovered in a century-old reaction family.
- The unexpected product reached only ~9% yield in the original multicomponent space.
- Mechanistic decomposition led to a two-step route that raised the reported isolated yield to 28% and supported synthesis of nine analogues.

**Constraints / evidence quality**
- UV–Vis hyperspace mapping is not suitable for every chemistry; the authors explicitly note limitations for purely aliphatic scaffolds.
- The mechanistic route was initially AI-proposed and then supported by isolated intermediates/separate reactions; the algorithmic proposal alone was not experimental proof.
- The highest-yield route was not the original elegant multicomponent route; route quality depends on competition between branches and work-up decisions.

**Brahma implication:** route planning must represent competing branches and permit a less elegant multistep route to dominate if it has stronger experimental evidence or better selectivity/yield.

### 3. Automated reaction-path side-channel search — peer-reviewed computation plus experimental validation

**Primary source:** Ueno Y. et al., *Communications Chemistry* (2026), DOI: 10.1038/s42004-026-02114-3.

**Method actually used**
- Automated quantum-chemical reaction-path searches generated networks containing dominant and side pathways.
- A `network editing` strategy removed kinetically dominant branches in silico and used kinetic simulations to expose masked routes.
- Candidate transformations were then converted into experimentally testable chemistry by changing substituents to suppress the dominant pathway.

**What was demonstrated**
- Computationally identified side channels can inspire experimentally viable synthetic routes, including arylcarboxylation chemistry leading to five- and six-membered N-heterocycles.

**Constraint / evidence quality**
- Reaction-path search produces many computationally possible or imaginary routes; computation is a hypothesis generator, not a synthesis certificate.

**Brahma implication:** `COMPUTATIONALLY_REACHABLE` and `EXPERIMENTALLY_VALIDATED_ROUTE` must be separate states.

### 4. MOSAIC collective intelligence for chemical synthesis — peer-reviewed AI-assisted experiment

**Primary source:** Li H. et al., *Nature* 651, 107–115 (2026), DOI: 10.1038/s41586-026-10131-4.

**Method actually used**
- Llama-3.1-8B-derived framework with 2,498 specialized chemical experts over clustered reaction space.
- Experimental validation of generated procedures across diverse targets.

**What was demonstrated**
- Overall reported experimental success rate was 71%, with more than 35 new compounds realized in the validation campaign.
- The paper includes high-confidence predictions that nevertheless produced poor experimental results (<15% yield for the top two procedures).
- Transformations poorly represented in patent-heavy training data remained difficult.

**Brahma implication:** model confidence is not physical success probability unless separately calibrated on the same chemical domain; a high-confidence protocol remains a `CANDIDATE_PROTOCOL` until execution and identity verification.

### 5. Independent RXNGraphormer reusability study — peer-reviewed independent reproduction

**Primary source:** Zhang C. et al., *Nature Machine Intelligence* 8, 1066–1074 (2026), DOI: 10.1038/s42256-026-01257-1.

**What was demonstrated**
- Major benchmark results from the original RXNGraphormer work were independently reproduced using released implementation/checkpoints.
- Transfer to several standardized HTE datasets was useful with limited fine-tuning.
- Forward reaction prediction remained comparatively strong on an external sequence benchmark, while retrosynthetic prediction was more sensitive to distribution shift.

**Brahma implication:** task transfer must be explicit. Forward-prediction accuracy cannot be promoted into retrosynthetic-route reliability, and benchmark reproducibility does not imply universal OOD validity.

### 6. Reaction-yield ML good-practice evidence — peer-reviewed benchmarking

**Primary source:** *Yield Smarter, Not Harder: Good Practices for Machine Learning of Reaction Outcomes*, JACS (2026), DOI: 10.1021/jacs.6c02213.

**What was demonstrated**
- On multiple public HTE datasets, simpler interpretable descriptors/models could remain competitive under rigorous validation.
- Component-wise splits and external validation materially change the assessment of generalization.

**Brahma implication:** every learned reaction predictor needs a recorded split/domain definition and low-cost baseline. Random-split accuracy alone cannot authorize a route.

### 7. Authoritative chemical-data semantics

**NIST Chemical Kinetics Database, SRD 17, Data Version 2026**
- Compiles >38,000 gas-phase reaction records covering >11,700 reactant pairs.
- Records may include rate parameters, uncertainty, temperature/pressure validity ranges, experimental method, and evidence type (experimental, theoretical, modelling, relative-rate, etc.).
- Important limitation: the stated literature coverage is largely through early 2000; `Data Version 2026` does not mean every modern reaction is covered.

**NIST Chemistry WebBook, SRD 69**
- Provides thermochemical data for >7,000 compounds and reaction thermochemistry for >8,000 reactions, plus spectral/physical data.
- Thermodynamic values are source- and state-specific reference data, not kinetic rate or practical process-yield claims.

**IUPAC Gold Book (5th ed., online 2025)**
- Defines extent/rate of reaction, fractional selectivity, and standard reaction quantities.
- These definitions reinforce that conversion, yield, selectivity, reaction rate, and standard thermodynamic quantities are different measurands and must not be collapsed into one `reaction success` scalar.

## Scientific distinctions Brahma must preserve

### Literature-backed facts
- Chemical outcomes depend on condition vectors and may switch between products.
- Side products can appear only in narrow condition regions.
- Thermodynamic possibility does not determine kinetic accessibility or product distribution.
- A predicted synthesis route can be computationally plausible yet experimentally unsuccessful.
- High model confidence can coexist with low experimental yield.
- Analytical inversion may be non-unique when signals are collinear or the basis set is incomplete.
- Retrosynthesis is more distribution-shift-sensitive than forward prediction in at least one independently reproduced modern reaction model.

### Hypotheses / models
- A fitted mechanistic network is a model of the data, not automatically the unique mechanism.
- Quantum-chemical side channels are candidate pathways until experimental evidence promotes them.
- ML confidence is only a calibrated success probability when calibration is demonstrated on the relevant domain and endpoint.

### Experimentally demonstrated capabilities
- Robotic platforms can map thousands of reaction conditions and discover condition-dependent product switching and unexpected products.
- Reaction-network hypotheses can be tested with isolated intermediates, separate reactions, XRD/NMR/MS and route reconstruction.
- AI-assisted protocols can support successful synthesis across diverse targets, but failure remains substantial.

### Not demonstrated
- Universal reaction prediction from structure alone.
- Universal transfer of a protocol across solvents, catalysts, temperatures, scales, or apparatus.
- Guaranteed synthesis from high AI confidence.
- A general Project OM chemical synthesis capability.

## Proposed CRNC v0.1 architecture

### 1. `ChemicalSpeciesIdentity`
Required fields:
- canonical structure representation plus stereochemistry/tautomer/protonation state where relevant;
- isotope state when material identity requires it;
- phase, purity/assay, concentration or activity;
- batch/source provenance;
- uncertainty/unknown markers rather than forced identity.

### 2. `ReactionInventory`
Required fields:
- complete reactant/reagent/catalyst/solvent inventory;
- stoichiometric coefficients;
- atom-map or elemental-balance check where available;
- limiting-reagent definition;
- products, side products, unreacted feedstock, gases/waste and unidentified material buckets.

Mass/atom imbalance must fail closed unless an explicitly measured unresolved fraction is retained.

### 3. `ConditionDomain`
Required fields:
- temperature history;
- pressure;
- solvent/composition;
- catalyst/ligand/base/acid identity and loading;
- light/electrochemical/mechanical input if present;
- concentration/activity vector;
- time/residence-time history;
- mixing/flow regime and reactor geometry when scale-sensitive;
- allowed domain bounds and interpolation/extrapolation flag.

### 4. `ReactionNetworkEvidence`
Represent chemistry as a graph, not a single arrow:
- species/intermediate nodes;
- transformation edges;
- competing branches;
- reversible edges;
- evidence class per edge: `DIRECT_EXPERIMENT`, `INFERRED_FROM_EXPERIMENT`, `EVALUATED_REFERENCE`, `QUANTUM_CHEMISTRY`, `KINETIC_FIT`, `ML_PREDICTION`, `HYPOTHESIS`;
- source/version/raw-evidence binding;
- confidence and unresolved alternatives.

### 5. `ThermodynamicEvidence`
- ΔrH, ΔrG, equilibrium constants or related quantities;
- standard-state definition;
- temperature/pressure domain;
- source/version and uncertainty;
- explicit prohibition on converting favourable ΔG into `FAST_REACTION`.

### 6. `KineticEvidence`
- rate law/model form;
- rate constants and uncertainty;
- T/P/solvent/domain bounds;
- evidence type and experimental method;
- fit residuals and identifiability notes;
- extrapolation status.

A NIST kinetics record outside its reported temperature/pressure/domain is not silently transferable.

### 7. `ProductDistribution`
Each outcome must carry:
- conversion;
- yield with definition and assay;
- selectivity with definition;
- isolated vs analytical yield;
- side-product fractions;
- unidentified fraction;
- replicate count/variance;
- analytical modality and calibration/provenance.

### 8. `AnalyticalEvidence`
- raw-data hashes;
- method identity;
- calibration/basis-set identity;
- detection limits;
- spectral collinearity/ill-conditioning diagnostics;
- residual/anomaly state;
- orthogonal confirmation when structural identity requires it.

### 9. `RouteProposal`
Each multistep route carries separate states:
- `LITERATURE_REPORTED`;
- `COMPUTATIONALLY_REACHABLE`;
- `ML_PROPOSED`;
- `EXPERIMENTALLY_TESTED`;
- `IDENTITY_VERIFIED`;
- `SCALE_VERIFIED`.

No state may imply a later state.

### 10. `WorkupAndSeparation`
A route is incomplete without:
- quench;
- phase separation/extraction;
- purification;
- solvent/reagent recycle or waste accounting;
- isolated yield where scale claims are made.

### 11. `ScaleContext`
Keep distinct:
- analytical/HTE volume;
- microscale batch;
- preparative isolated scale;
- continuous-flow scale;
- production scale.

Transfer requires independent evidence; no linear extrapolation.

## Required fail-closed gates

1. Favourable thermodynamics must not imply fast kinetics.
2. A single-condition yield must not become a domain-wide capability.
3. A high-confidence AI protocol must remain a candidate until experimentally tested.
4. A quantum/reaction-path route must remain computational until experimentally validated.
5. Forward-prediction performance must not be reused as retrosynthesis reliability.
6. Random-split ML accuracy must not substitute for OOD/component-wise/external validation.
7. UV–Vis-only identity must fail if basis spectra are collinear or an anomaly indicates a missing species.
8. An unexplained spectral residual must create `UNRESOLVED_PRODUCT`, not be forced into the nearest known species.
9. Atom/mass balance gaps must be preserved as unresolved inventory, not deleted.
10. Yield, selectivity, conversion and rate must remain distinct typed quantities.
11. Analytical yield must not be promoted to isolated yield.
12. HTE/microscale performance must not be promoted to preparative or production scale without verification.
13. A kinetics datum outside its reported T/P/solvent range must be rejected or explicitly marked extrapolated.
14. Thermochemical values without phase/standard-state/source version are insufficient for route certification.
15. A fitted kinetic network must not be promoted to unique mechanism without discriminating evidence.
16. Missing catalyst/ligand/reactor state must block protocol reproduction.
17. Route planning must retain work-up/separation/waste steps rather than representing only bond changes.
18. `NO_KNOWN_ROUTE` and `INSUFFICIENT_EVIDENCE` must remain valid outcomes.

## Candidate Project OM implementation sequence

1. Add CRNC typed schemas in simulation-only namespace.
2. Implement deterministic stoichiometric/atom-balance validator.
3. Add typed thermodynamics-vs-kinetics distinction and source/version/domain checks.
4. Implement stochastic reaction-network simulator with competing branches and unresolved products.
5. Implement synthetic analytical layer that can create spectral collinearity, missing-basis and calibration failures.
6. Add ML-route proposal object with explicit training-domain/OOD and task-type metadata.
7. Integrate MTUCC for measurement uncertainty and ALVEC for claim promotion/correction.
8. Integrate MSTC/NIDEC so isotope/nuclide or feedstock changes cannot masquerade as ordinary chemistry.
9. Only after Phase-1 trust gates and independent review, consider production-code promotion. No physical chemistry adapter is authorized by this note.

## Benchmark recommendation

Create `CRNC-CHEM-001` as a simulation-only benchmark using empirical numbers only as fixed reference controls, not as transferable chemistry predictions. The benchmark should include:
- Nature 2025 repeatability, optical/whole-workflow error, hyperspace product switching and UV–Vis limitation controls;
- Nature Synthesis 2026 960-condition/12-component discovery record and 9% -> 28% route-reconstruction example;
- MOSAIC high-confidence/low-yield failure control;
- RXNGraphormer task/domain-shift control;
- computational-route-vs-experimental-validation control from Ueno et al.;
- NIST source/domain/version checks.

## Prioritized next research questions

1. Which open, machine-readable reaction datasets preserve negative results, side products and complete conditions rather than only successful patent reactions?
2. What is the most defensible calibration method for converting model scores into empirical success probabilities under chemical-domain shift?
3. How should Brahma represent non-identifiable kinetic networks where multiple mechanisms fit the same observations?
4. Which analysis modalities provide orthogonal structural identity at low sample mass without assuming a single measurement is unique?
5. How should route planning optimize not only target yield but also isolation, waste, solvent burden, energy, safety and scale robustness?
6. What harmless benchmark chemistry can be simulated/replayed from public data without enabling unsupervised real-world chemical execution?

## Current Project OM claim boundary

This pass **does not** demonstrate that Project OM can synthesize chemicals, predict arbitrary reaction outcomes, discover mechanisms, or operate laboratory hardware. It defines evidence and software contracts needed to prevent those capabilities from being claimed prematurely.
