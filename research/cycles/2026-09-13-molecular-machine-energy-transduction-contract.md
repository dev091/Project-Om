# Research cycle: molecular machines, nonequilibrium operation and energy transduction

Date: 2026-09-13 UTC. Scope: primary-literature review plus an implementation-ready, simulation-only Project OM contract for autonomous molecular machines and energy transduction. This note does **not** grant chemical, biological, optical, robotic, wet-lab or physical execution authority and does not claim that Project OM has built or operated a molecular machine.

## Why this pass

Project OM already has HSAC for programmed self-assembly, CRNC for reaction networks, BDC for biological development, MTUCC for measurement claims and ALVEC for scientific claim promotion. A gap remains after a structure has assembled and a reaction network has been defined: **what evidence is required to say that a molecular system is a functioning machine that repeatedly converts an energy source into controlled motion, directional transport, stored free energy or useful work?**

This distinction matters for Brahma because static geometry, reversible switching, cyclic motion, directional bias, fuel consumption, load-bearing work, energy storage and system-level efficiency are different claims. The literature contains real demonstrations of autonomous molecular motion, but it also contains easy opportunities for overpromotion—for example treating a switching trajectory as a motor, using literature-scale hybridization forces as if force were directly measured in the device, or treating a calculated energy-conversion efficiency as direct calorimetric work output.

## Primary evidence reviewed

### A. 2026 RNA-fuelled DNA-origami micro-engine

K. Wang et al., *A tunable autonomous RNA-fueled micro-engine*, **Nature Communications 17, 3164 (2026)**, DOI: 10.1038/s41467-026-69521-x.

Primary source: https://doi.org/10.1038/s41467-026-69521-x

Evidence status: **peer-reviewed experimental autonomous cyclic actuator; direct trajectory evidence, indirect force/work evidence**.

#### Method and scale

The device is built from four approximately 410 nm six-helix-bundle DNA-origami rods. Two ssDNA hinges create a compliant joint; RNA linkers hybridize to sticky ends and fold the joint; RNase H cleaves RNA in DNA/RNA duplexes and releases the constraint. A fluorescent 500 nm polystyrene bead attached to the distal end converts the nanostructural motion into an optically trackable signal.

The authors performed biochemical controls, AFM structural checks and real-time optical particle tracking. At 37 C, one reported condition yielded more than 1000 switching events with mean dwell times about 39 +/- 1 s in the unfolded state and 34 +/- 1 s in the folded state. At high RNA/RNase-H concentrations and higher frame rate, cycles of roughly 10 s were observed. Controls lacking fuel/enzyme or using scrambled RNA did not show the same switching behavior.

#### What was demonstrated

- repeated autonomous switching between two conformational states while RNA fuel and RNase H are present;
- sequence-specific addressability of the hinge actuation chemistry;
- tunability with temperature, RNA concentration and RNase-H concentration;
- a kinetic role for both productive hybridization and enzymatic clearing of misfolded intermediates.

#### Hard boundaries

The paper compares DNA/RNA hybridization energies and forces with ATP-powered biological motors, but those force figures are literature-scale properties of nucleic-acid interactions, **not a direct force-versus-displacement measurement of this complete engine under load**. The experiment directly shows bead motion and state switching, not a measured mechanical work output or a measured thermodynamic efficiency of the whole machine.

State assignment is also not perfect. The two position distributions partially overlap, and the analysis uses trajectory smoothing. The paper explicitly notes that short-lived transitions can be attenuated or missed. Therefore a fitted cycle rate is an analysis-dependent observable and must retain its detection/filtering model.

The fitted kinetic model is useful mechanistic evidence, but some fitted rate constants differ from conventional RNase-H values because partial cleavage can be sufficient for actuation and the duplex is geometrically constrained. Brahma must preserve the difference between a device-specific effective rate and a universal enzyme constant.

Reproducibility is comparatively strong: the article is open access, source data accompany the figures, and the paper discloses controls and analysis details. That still does not make the architecture transferable to arbitrary molecular machines.

### B. 2025 autonomous redox-powered directional C-C bond rotation

J. V. M. A. Berreur et al., *Redox-powered autonomous directional C-C bond rotation under enzyme control*, **Nature 644, 96-101 (2025)**, DOI: 10.1038/s41586-025-09291-6.

Primary source: https://doi.org/10.1038/s41586-025-09291-6

Evidence status: **peer-reviewed experimental chemically fuelled directional molecular motor, demonstrated through reaction-network, stereochemical and isotopic evidence rather than real-time single-molecule imaging**.

#### Method

The motor is an achiral biphenyl whose reduced form is configurationally stable while an oxidized monoaldehyde state is rotationally labile. An alcohol dehydrogenase performs stereoselective oxidation; a chemical reducing agent provides a non-selective reverse chemical transformation. The concurrent oxidation/reduction pathways are not microscopic reverses of one another and therefore create a dissipative cyclic reaction network. NADP, an NADPH oxidase and oxygen support the biocatalytic arm; ammonia borane supplies reducing equivalents.

The study used HPLC, 1H/19F NMR, deuterium labelling and kinetic analysis. In a model deracemization network, 96% yield and 94% ee after 24 h were reported under optimized conditions, with triplicate measurements. For the motor itself, incorporation and positional redistribution of deuterium demonstrated repeated redox cycling and stereochemically biased passage through the rotationally labile intermediate.

#### What was demonstrated

The evidence supports autonomous net directional rotation about a C-C single bond while the dissipative redox network operates. The authors establish a required rate hierarchy for rotary rather than merely oscillatory behavior and use isotopomer distributions to determine the sense of rotation.

#### Hard boundaries

This is an **ensemble chemical inference of directional cycling**, not a movie of one molecule completing consecutive turns. Directionality therefore must retain its evidentiary method. The existence of a directional cycle also does not by itself establish torque against an external load, useful work delivered to a separate subsystem, or machine efficiency.

### C. 2025 catalysis-driven dual molecular motor: sustained rate, fuel efficiency and chemostat boundary

P. L. Wang et al., *A Catalysis-Driven Dual Molecular Motor*, **Journal of the American Chemical Society 147 (2025)**, DOI: 10.1021/jacs.5c01275.

Primary source: https://doi.org/10.1021/jacs.5c01275

Evidence status: **peer-reviewed experimental chemically fuelled continuous molecular rotation**.

The head-to-tail dual motor couples two information-ratchet units to carbodiimide hydration. Under batch fuel it reached an initial reported directional rate of **0.43 rpm**. When fuel was continuously supplied by syringe pump to chemostat the chemical environment, sustained rotation was reported at **0.24 rpm for 100 min**, with no detectable motor degradation over that interval. Under the fast-operation condition the paper reports approximately **one net directional rotation per ten fuel molecules consumed**, i.e. about 10% fuel-to-net-cycle efficiency in that defined bookkeeping sense. Under a condition optimized for directionality, the reported forward/backward rotation ratio reached 11.5.

This paper is particularly useful for Brahma because it distinguishes **batch-autonomous operation inside a finite fuel inventory** from **sustained chemostated operation that depends on continuous external fuel delivery and waste handling**. Both are legitimate, but they are different system boundaries. The reported rotation rate and fuel-use metric are not a measurement of mechanical power against an external torque load.

### D. 2026 light-powered molecular pump with quantified stored free energy

F. Nicoli et al., *An Artificial Molecular Pump Powered by Light*, **Angewandte Chemie International Edition (2026)**, DOI: 10.1002/anie.8103353.

Primary source: https://doi.org/10.1002/anie.8103353

Evidence status: **peer-reviewed experimental dissipative molecular pumping with model-supported energy accounting**.

#### Method and result

Time-resolved 19F NMR with in-situ irradiation tracked macrocycle populations on a photoresponsive axle. Continuous 369 +/- 15 nm irradiation depleted free rings and increased the population of loaded species in a non-equilibrium steady state. In a typical experiment, about 5 x 10^-8 mol of macrocycles were loaded, approximately 8% of the rings that were uncomplexed in the dark.

The authors estimate that the axle absorbed about 4.5 x 10^-5 mol of photons while pumping 5 x 10^-8 mol of rings: roughly **900 absorbed photons per pumped ring** under those conditions. Their reaction-network/photokinetic analysis gives a stored energy density of about **0.012 J L^-1** and an estimated light-to-chemical energy conversion efficiency of about **0.9%**.

#### Hard boundaries

The population shift is directly measured by NMR, while stored energy and efficiency are **derived from a kinetic/thermodynamic model and explicit assumptions**, not direct calorimetry. The authors state that the efficiency is low and that most absorbed energy is dissipated in photoisomerization. Brahma therefore must label such evidence `EFFICIENCY_MODEL_ESTIMATE_SUPPORTED_BY_EXPERIMENT`, not `DIRECT_WORK_MEASUREMENT`.

This is a strong positive example for an energy ledger because input photon flux, pumped population, dissipation and stored free energy are explicitly separated.

### E. 2026 ATP-fuelled pathway-selective signal transduction on DNA nanostructures

X. Liu, Y. Liu & J. Deng, *ATP-fueled autonomous pathway-selective signal transduction on DNA-nanostructure tracks*, **Nature Communications (2026)**, published 21 August 2026, DOI: 10.1038/s41467-026-76957-8.

Primary source: https://doi.org/10.1038/s41467-026-76957-8

Evidence status: **peer-reviewed accepted experimental nonequilibrium signal-transduction/self-assembly system; early article version**.

The system couples ATP-fuelled DNA ligase/nickase chemistry with hairpin chain reaction. Initiators localized on colloids confine transient covalent HCR to those sites; ATP depletion leads to gradual monomer shedding. Tethered hairpins on DNA-nanostructure tracks support pathway-selective transient signal transduction, and an RNase-H input-clearance network allows repeated recognition and directional transduction of multiple inputs. The article provides supplementary data, source data and transparent peer review.

The important boundary is semantic: **directed information/signal propagation on a programmed molecular track is not automatically physical cargo transport or useful mechanical work**. It is, however, strong evidence that chemical fuel can sustain spatially programmed, transient, resettable nonequilibrium behavior.

### F. Foundational reference: 2016 autonomous chemically fuelled small-molecule motor

M. R. Wilson et al., *An autonomous chemically fuelled small-molecule motor*, **Nature 534, 235-240 (2016)**, DOI: 10.1038/nature18013.

Primary source: https://doi.org/10.1038/nature18013

Evidence status: **peer-reviewed foundational chemically fuelled information-ratchet motor**.

A macrocycle undergoes net directional transport around a cyclic track as an irreversible fuel drives attachment and cleavage chemistry with position-dependent rates. Directional transport was monitored by 1H NMR and continued while unreacted fuel remained. This established the modern experimental baseline that autonomous chemically fuelled directional motion can emerge from kinetic asymmetry without any macroscopic controller applying each individual step.

## Cross-paper result: motion, work and efficiency are separate claims

The evidence supports a strict hierarchy rather than one generic `machine_works=true` flag:

1. `STATIC_STRUCTURE_VERIFIED`
2. `REVERSIBLE_STATE_SWITCHING_OBSERVED`
3. `AUTONOMOUS_CYCLIC_OPERATION_OBSERVED`
4. `DIRECTIONAL_BIAS_VERIFIED`
5. `FUEL_TO_STATE_NETWORK_COUPLING_VERIFIED`
6. `LOAD_RESPONSE_MEASURED`
7. `MECHANICAL_OR_CHEMICAL_WORK_OUTPUT_MEASURED`
8. `ENERGY_STORAGE_OR_FREE_ENERGY_INCREASE_VERIFIED`
9. `SYSTEM_BOUNDARY_EFFICIENCY_ESTIMATED_OR_MEASURED`
10. `DOWNSTREAM_TASK_VERIFIED`

No state automatically promotes to the next.

A molecular system can cycle without being directionally biased. It can be directionally biased without doing useful work against a load. It can consume fuel without efficiently transducing that fuel into the claimed output. It can move a reporter bead without the force, work or power of the complete engine being directly measured. It can store chemical potential without being a mechanical motor. It can propagate a molecular signal without transporting physical cargo.

## Architecture change: MMETC v0.1

Add a simulation-only **Molecular Machine Energy-Transduction Contract (MMETC)** between HSAC/CRNC and downstream MTUCC/ALVEC claim promotion.

Proposed chain:

`MachineIdentity -> StateNetwork -> FuelOrEnergyInput -> NonequilibriumDrive -> ObservedStateTrajectory -> DirectionalityEvidence -> LoadOrStorageEvidence -> EnergyLedger -> TaskEffectEvidence -> ClaimDisposition`

### 1. Machine identity and state network

`MachineIdentity` binds exact composition, assembly state, environment, reference sequence/structure and lot/batch where relevant. `StateNetwork` records experimentally distinguishable states, allowed transitions, hidden/misfold states, transition-detection method and whether the network is an empirical model or a hypothesized mechanism.

A two-state trajectory cannot silently become a one-cycle motor unless the transition topology and net cycle current are established.

### 2. Energy/fuel ledger

Every driven machine receives an `EnergyInputLedger` containing:
- fuel or photon identity;
- amount/flux/concentration and delivery mode;
- chemical potential or photon-energy basis where known;
- cofactors/catalysts/enzymes required;
- waste products and accumulation/removal;
- batch versus chemostated/open-flow boundary;
- input measurement uncertainty;
- external support energy omitted from the paper, if any, recorded as `UNKNOWN` rather than zero.

The ledger must not equate fuel turnover with useful output.

### 3. Trajectory and directionality evidence

`MotionEvidence` records whether evidence is direct single-particle/single-molecule tracking, ensemble population kinetics, isotope-label inference, NMR population change or model reconstruction. `DirectionalityEvidence` must record the forward/backward definition, bias metric, temporal window, confidence/uncertainty, and whether directional motion is directly observed or inferred from a validated network.

### 4. Work/load/storage evidence

Create separate objects:
- `LoadResponseEvidence` for force/torque versus displacement or an equivalent calibrated load assay;
- `WorkOutputEvidence` for measured/inferred useful work with uncertainty and system boundary;
- `EnergyStorageEvidence` for verified increase in chemical/mechanical potential;
- `EfficiencyEvidence` for numerator, denominator, boundary, measurement/model method and dissipation terms.

Literature force scales or base-pair hybridization energies are context, not measurements of the assembled machine.

### 5. Autonomy semantics

Use explicit autonomy classes:
- `STEPWISE_EXTERNALLY_COMMANDED`
- `EXTERNALLY_CONTINUOUSLY_DRIVEN` (for example continuous illumination)
- `BATCH_FUEL_AUTONOMOUS_UNTIL_DEPLETION`
- `CHEMOSTATED_OPEN_SYSTEM_AUTONOMOUS_INTERNAL_DYNAMICS`
- `SELF_REGENERATING_OR_METABOLICALLY_COUPLED` only with separate evidence.

Continuous syringe-pump fuel delivery does not invalidate autonomous internal dynamics, but Brahma must not describe the entire platform as materially self-sustaining.

### 6. Fatigue and lifetime

Repeated operation requires `LifetimeEvidence`: cycle count/time, state-detection method, degradation products, drift, fuel/waste changes and the tested operating envelope. “No detectable degradation for 100 min” is not unlimited lifetime.

### 7. Integrate with existing Project OM contracts

- **HSAC**: verifies that the machine architecture assembled as intended.
- **CRNC**: represents the fuel/waste reaction network and competing pathways.
- **ASEAC**: scopes any atomistic/kinetic simulations used to infer unobserved states.
- **MTUCC**: governs calibrated force, displacement, photon flux, concentration and efficiency measurements.
- **ALVEC**: controls promotion from trajectory/analysis to claims such as directional motor, useful work or verified task execution.

## Simulation-only implementation tests

The companion benchmark `MMETC-MACHINE-ENERGY-001` contains fail-closed tests for the following literature-backed error modes:

- reversible switching promoted to a rotary/translational motor;
- reporter displacement promoted to direct engine force/work;
- literature hybridization force promoted to device-specific load measurement;
- fuel consumption promoted to useful-work efficiency;
- model-derived 0.9% pump efficiency promoted to direct calorimetric efficiency;
- ensemble/isotope directionality promoted to direct single-molecule tracking;
- batch autonomy conflated with chemostated/open-flow autonomy;
- 100-min operation promoted to unlimited lifetime;
- pathway-selective signal propagation promoted to cargo transport;
- fitted rate constants promoted to universal enzyme constants;
- smoothing-hidden events ignored when reporting cycle rates;
- external illumination or syringe-pump support energy silently omitted from the system boundary;
- `STATIC_STRUCTURE_VERIFIED` promoted directly to `DOWNSTREAM_TASK_VERIFIED`.

## Candidate software experiments

1. **Driven Markov-cycle test**: compare an equilibrium reversible switch with a nonequilibrium cycle that has identical visible states but non-zero cycle current. Pass only if Brahma distinguishes switching from directional motor operation.
2. **Hidden misfold-state test**: reproduce the RNA-engine lesson by adding an unobserved kinetic trap cleared by a reset reaction; show how coarse two-state analysis biases inferred rates.
3. **Trajectory-filtering test**: generate fast transitions and compare raw, moving-average and hidden-Markov state assignment; require cycle-rate uncertainty to expand when events are not resolvable.
4. **Load-versus-no-load test**: two models have identical free trajectories but different force/load response. Pass only if free motion does not certify work output.
5. **System-boundary efficiency test**: compute efficiency under molecule-only, reactor-level and platform-level boundaries; require explicit boundary labels and forbid silent denominator changes.
6. **Batch-versus-chemostat test**: compare finite fuel depletion with constant-concentration external feed; require different autonomy/system-boundary labels even when internal state trajectories are similar.

## Prioritized next research questions

1. Which artificial molecular-machine platforms have directly calibrated force/torque-versus-displacement measurements rather than motion-only evidence, and can those datasets benchmark `LoadResponseEvidence`?
2. How should Brahma infer directional cycle currents when only ensemble concentrations are observable and the hidden-state model is non-identifiable?
3. What minimum evidence is required to transfer a molecular motor from free-solution operation to a mechanically loaded architecture that performs an external task?
4. How should enzyme/cofactor regeneration, photon delivery, waste removal and environmental control be included in system-level efficiency without mixing molecular and facility scales?
5. Which long-duration molecular-machine datasets expose fatigue, chemical side products and loss of directionality over many thousands of cycles?

## Project-state boundary

This pass is an evidence-backed software contract and simulation benchmark specification. **Project OM has not demonstrated a molecular motor, autonomous molecular engine, energy conversion, load-bearing nanoscale work, artificial metabolism, or any physical molecular-machine capability in this pass.**