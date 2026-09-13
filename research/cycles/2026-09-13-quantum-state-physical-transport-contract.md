# Project OM Research Pass — Quantum State & Physical Transport Contract (QSPTC) v0.1

Date: 2026-09-13
Status: RESEARCH SPECIFICATION / SIMULATION-ONLY
Physical quantum-hardware, particle, antimatter, accelerator, strong-field, or transport execution authorized: NO

## Why this pass

Project OM already has separate contracts for matter sourcing/transmutation (MSTC), exact nuclide/data provenance (NIDEC), atom-scale operations (EAC/AFOG), metrology (MTUCC), and material-state realization (MSRDC). A remaining architecture gap is the word **transport**: current physics uses closely related language for physical particle motion, quantum-state teleportation, logical teleportation inside fault-tolerant computing, remote entanglement distribution, coherent tunnelling/superposition, and pair creation. Those are not interchangeable processes.

This pass asks one implementation question: **What evidence is required before Brahma may say that physical matter moved, a quantum state was transferred, entanglement was distributed, or particles were created?**

The result is a fail-closed semantic and conservation boundary that prevents quantum-information results from being promoted into unsupported matter-teleportation or arbitrary-matter-creation claims.

## Evidence reviewed

### 1. No-cloning theorem — foundational theory

**Primary source:** W. K. Wootters and W. H. Zurek, “A single quantum cannot be cloned,” Nature 299, 802–803 (1982), DOI: 10.1038/299802a0.

**What was established**
- The linearity of quantum mechanics forbids a universal process that perfectly copies an arbitrary unknown quantum state.
- The result applies to quantum systems generally, not only photon polarization.

**Project OM boundary**
A state-transfer record that claims the original unknown state remains intact while a perfect second copy appears must fail closed unless the state belongs to a separately justified restricted/known ensemble. QSPTC therefore treats `SOURCE_STATE_CONSUMED_OR_DISTURBED` as part of ordinary unknown-state teleportation semantics.

### 2. Quantum teleportation protocol — foundational theory with decades of experimental descendants

**Primary source:** C. H. Bennett et al., “Teleporting an unknown quantum state via dual classical and Einstein-Podolsky-Rosen channels,” Physical Review Letters 70, 1895 (1993), DOI: 10.1103/PhysRevLett.70.1895.

**Method/protocol actually proposed**
- Sender and receiver first share an entangled pair.
- The sender performs a joint measurement involving the unknown input and its half of the entangled resource.
- The sender communicates the classical measurement result.
- The receiver applies a conditioned transformation to a **pre-existing physical carrier**, reconstructing the input state there.
- The input state at the sender is not retained as an independent perfect copy.

**What this means**
Quantum teleportation transfers quantum-state information under a defined resource protocol. It does not transport the source particle’s rest mass from A to B, does not create a second copy, and does not remove the need for ordinary causal classical communication/feed-forward.

**Brahma implication:** `QUANTUM_STATE_TELEPORTATION` and `PHYSICAL_PARTICLE_TRANSPORT` must be different operation classes with different inventories and evidence.

### 3. Fault-tolerant neutral-atom processor — peer-reviewed experiment

**Primary source:** D. Bluvstein et al., “A fault-tolerant neutral-atom architecture for universal quantum computation,” Nature 649, 39–46 (2026), DOI: 10.1038/s41586-025-09848-5. Published 10 November 2025; issue 2026. A correction was published 19 January 2026.

**Method actually used**
- Reconfigurable arrays of up to 448 neutral 87Rb atoms.
- Qubits encoded in hyperfine clock states of atoms held in optical tweezers.
- Physical qubits were shuttled with a two-dimensional acousto-optic deflector; Rydberg excitation supplied entangling operations; Raman beams supplied programmable single-qubit operations.
- Surface-code repeated error correction, loss-aware decoding, and machine-learning decoding were used.
- Teleportation/measurement-based logical operations were implemented across encoded blocks; measured blocks were then reset/reused.

**What was experimentally demonstrated**
- In a four-round characterization circuit, distance-5 logical error per round was 2.14(13)x lower than distance 3.
- Reported distance-5 error per round was 0.62(3)%, trending toward about 0.1% on no-loss shots.
- Loss information plus machine-learning decoding improved QEC performance by 1.73(13)x over the stated conventional comparison.
- Logical algorithms used repeated entangle-measure-teleport cycles.

**Critical transport distinction**
The laboratory physically moves neutral atoms through optical-tweezer shuttling. Its use of the word teleportation refers to **logical quantum information** transferred through entanglement, measurement, and feed-forward; it does not mean that the 87Rb atoms themselves disappear and reappear elsewhere.

**Reproducibility/evidence quality**
Peer reviewed. Raw repeated-QEC data are publicly linked by the paper; other supporting data are available from authors on request. The paper provides annotated raw command strings in supplementary information. The 2026 correction must remain linked in provenance.

### 4. Measurement-induced directional transport of one atom — peer-reviewed experiment

**Primary source:** Z.-Y. Zhang et al., “Quantum Zeno effect in the spatial evolution of a single atom,” Nature Communications 17, 7464 (2026), DOI: 10.1038/s41467-026-74332-1.

**Method actually used**
- A single 87Rb atom was captured in an 840-nm optical tweezer with approximately 1.2 micrometre waist and 2.0 mK trap depth.
- Atomic temperature was about 175 microkelvin; vacuum was below 1e-8 Pa.
- Short measurement/trapping pulses alternated with free evolution.
- For directional motion, consecutive measurement positions were shifted by about 0.1 micrometre using an acousto-optic deflector.
- The experiment used 0.4-microsecond measurement pulses separated by 1.4 microseconds of free evolution and fluorescence imaging for readout.

**What was experimentally demonstrated**
- N=20 shifted measurements displaced the same trapped atom by approximately 2 micrometres; N=40 displaced it by approximately 4 micrometres.
- Effective drift velocity was about 0.7 m/s, versus about 0.05 m/s for continuous-trap adiabatic dragging in the same experimental system.

**Constraints**
- The result is a one-atom, low-temperature, optical-tweezer capability.
- Higher temperature increases spatial spreading and atom-loss risk; the authors explicitly state that the achievable transport rate is temperature limited.
- The final imaging scale and the protocol do not establish arbitrary atomic placement in arbitrary materials.

**Reproducibility/evidence quality**
Peer reviewed. Supporting data and code are deposited openly on Zenodo.

**Brahma implication:** this belongs to `PHYSICAL_PARTICLE_TRANSPORT`, because the physical carrier identity persists and measured spatial displacement occurs. It must not be labelled teleportation.

### 5. Metropolitan quantum repeater — peer-reviewed experiment

**Primary source:** T.-X. Zhu et al., “A metropolitan-scale multiplexed quantum repeater with Bell non-locality,” Nature Photonics 20, 812–817 (2026), DOI: 10.1038/s41566-026-01911-5.

**What was experimentally demonstrated**
- Heralded entanglement between two solid-state quantum memories separated by 14.5 km.
- Bell-state fidelity 78.6% ± 2.0%.
- CHSH-Bell inequality violation by 3.7 standard deviations.

**What was not demonstrated**
- Transfer of the physical quantum memories, their rest mass, or arbitrary material across 14.5 km.
- Faster-than-light controllable signalling.

**Brahma implication:** entanglement-distribution distance is not a material-transport distance.

### 6. 608-AMU Schrödinger-cat state — peer-reviewed experiment

**Primary source:** H. Zhang et al., “Scalable generation of massive Schrödinger cat states via quantum tunnelling,” Nature Physics 22, 1037–1043 (2026), DOI: 10.1038/s41567-026-03281-9.

**What was experimentally demonstrated**
- Coherent tunnelling of bound ultracold-atom clusters.
- A composite object with reported mass 608 AMU was placed in a spatially distributed entangled/superposition state.
- An interferometer was used to certify entanglement and to perform quantum-enhanced measurements.
- Source data are provided with the article.

**Critical distinction**
A coherent spatial superposition is not two independently usable 608-AMU objects and does not double the material inventory. Measurement branches are not separate classical stock entries.

**Brahma implication:** introduce `COHERENT_SUPERPOSITION_OR_TUNNELLING` as a separate operation/evidence class and conserve physical inventory across branches.

### 7. Gravity on antihydrogen — peer-reviewed CERN experiment plus authoritative CERN cross-check

**Primary source:** E. K. Anderson et al. (ALPHA Collaboration), “Observation of the effect of gravity on the motion of antimatter,” Nature 621, 716–722 (2023), DOI: 10.1038/s41586-023-06527-1.

**Method actually used**
- Approximately 100 trapped antihydrogen atoms per group were slowly released from the vertical ALPHA-g magnetic trap.
- Top/bottom annihilation distributions and scans of an additional magnetic-bias field were compared with apparatus simulations under different gravitational accelerations.

**Measured result**
- Best-fit acceleration toward Earth: (0.75 ± 0.13(statistical+systematic) ± 0.16(simulation)) g.
- The no-gravity hypothesis gave p about 2.9e-4 under the paper’s likelihood treatment.
- A repulsive gravity model of magnitude 1g was inconsistent with the data at probability below 1e-15.

**Authoritative cross-check:** CERN’s public summary states that seven release trials were averaged and the experiment’s precision was about 20% of g; the result was consistent with ordinary attractive gravity within that precision.

**What remains open**
This first measurement does not establish exact equality of antihydrogen and hydrogen gravitational acceleration at arbitrary precision and does not demonstrate an antigravity propulsion mechanism.

**Brahma implication:** `ANTIMATTER_GRAVITY = REPULSIVE_1G` is not an admissible planning assumption. The present evidence supports attractive/downward behavior within the experiment’s uncertainty, not arbitrary high-precision equivalence claims.

### 8. Strong-field Schwinger pair-production claims — current theory/facility boundary

**Authoritative facility source:** ELI-NP strong-field QED program documentation states that the direct laser-vacuum Schwinger threshold remains beyond contemporary laser technology and motivates boosted laser-electron configurations as an indirect route to strong-field QED regimes.

**Recent primary theory source:** A. Jangir and A. Ahmed, “Dynamically assisted Schwinger pair production in differently polarized electric fields with the frequency chirping,” Physical Review D 114, 036029 (2026), DOI: 10.1103/rygd-bkrv.

**Method actually used**
The 2026 paper uses the real-time Dirac-Heisenberg-Wigner formalism to calculate electron-positron pair spectra/yields under chirped, differently polarized one- and two-colour fields.

**Evidence boundary**
This is theoretical/computational strong-field QED, not a reported direct observation of vacuum pair production by the studied laser configuration. Any Brahma state that labels it `EXPERIMENTALLY_DEMONSTRATED_PAIR_CREATION` is invalid.

### 9. Conservation-law status — authoritative PDG review

**Authoritative source:** Particle Data Group, “Tests of Conservation Laws,” revised October 2025 in the 2025 Review of Particle Physics update.

**Relevant boundary**
- Electric charge conservation is tied to QED gauge symmetry and tested extremely strongly.
- Baryon and lepton numbers are conserved by renormalizable Standard Model operators but are not absolute first-principles prohibitions in all beyond-Standard-Model theories; higher-dimensional SMEFT operators can violate B and/or L.
- The PDG reports that extensive searches for baryon-number violation have found no positive signal; for example, strong limits exist on proton decay and neutron-antineutron oscillation.

**Brahma implication:** do not encode `B` or `L` as metaphysically impossible to violate, but also never let an ordinary process planner silently invoke a B/L-violating transition. Any such pathway requires explicit theory/evidence scope and separate authorization. Electric charge and all other applicable conserved quantities remain explicit inventory constraints.

## QSPTC v0.1 operation taxonomy

Brahma should replace any generic `teleport` or `quantum_move` primitive with one of these typed classes:

1. `PHYSICAL_PARTICLE_TRANSPORT`
2. `QUANTUM_STATE_TELEPORTATION`
3. `LOGICAL_STATE_TELEPORTATION`
4. `ENTANGLEMENT_DISTRIBUTION`
5. `COHERENT_SUPERPOSITION_OR_TUNNELLING`
6. `PAIR_CREATION` — delegated to MSTC for particle inventory/energy accounting
7. `ANTIMATTER_PHYSICAL_TRANSPORT_OR_RELEASE` — delegated to MSTC/NIDEC for species/confinement and inventory
8. `UNSUPPORTED_QUANTUM_TRANSPORT_CLAIM`

A generic `TELEPORT_MATTER` capability is intentionally absent.

## Required data structures

### `PhysicalCarrierIdentity`
- carrier_id;
- species and isotope where relevant;
- particle/atom count;
- source physical location;
- destination physical location;
- whether the same physical carrier persists;
- physical trajectory evidence or `NOT_APPLICABLE`;
- pre/post mass-charge inventory reference.

### `QuantumStateDescriptor`
- encoding/Hilbert-space scope;
- prepared/unknown/restricted-ensemble status;
- state-fidelity metric and uncertainty where measured;
- source-state disposition after protocol;
- destination carrier identity;
- decoherence/loss assumptions.

### `TeleportationResourceRecord`
- entangled resource identity;
- entanglement-generation evidence;
- joint measurement/Bell-measurement record;
- classical-message/feed-forward record;
- conditioned correction;
- target carrier pre-existence;
- timing/latency context.

### `EntanglementDistributionRecord`
- endpoint identities;
- physical separation/channel;
- heralding method/rate;
- state fidelity/uncertainty;
- Bell/nonlocality test if present;
- explicit `matter_transferred=false` unless separately proven by a physical-transport record.

### `MotionEvidence`
- persistent carrier identity;
- measured initial/final position;
- displacement and uncertainty;
- elapsed time;
- apparatus/environment state;
- loss/recapture probability;
- trajectory/control record.

### `CoherentBranchInventory`
- single physical inventory identity;
- branch amplitudes/probabilities if supported;
- coherence/entanglement witness;
- no double-booking of mass or resources across branches.

### `FundamentalConstraintContext`
- electric charge balance;
- relevant particle/quantum-number balances;
- Standard Model vs explicit BSM hypothesis;
- MSTC/NIDEC reference where nuclear/particle transformations occur;
- energy-resource ledger;
- causality/classical-communication requirement.

## Claim promotion states

`THEORETICAL_PROTOCOL`
`SIMULATED_PROCESS`
`EXPERIMENTAL_STATE_TRANSFER`
`EXPERIMENTAL_ENTANGLEMENT_DISTRIBUTION`
`EXPERIMENTAL_PHYSICAL_TRANSPORT`
`EXPERIMENTAL_PAIR_CREATION`
`EXPERIMENTAL_ANTIMATTER_GRAVITY_MEASUREMENT`
`OUT_OF_SCOPE_OR_UNSUPPORTED`

No state automatically promotes to another.

## Required fail-closed gates

1. Quantum-state teleportation must never be recorded as rest-mass transport.
2. A destination physical carrier must pre-exist for ordinary teleportation protocols unless separate particle-creation evidence exists.
3. Perfect unknown-state duplication with the source intact fails the no-cloning gate.
4. Classical communication/feed-forward required by the protocol cannot be omitted or replaced by an FTL claim.
5. Entanglement-distribution distance is not physical-material transport distance.
6. Logical teleportation in a neutral-atom processor is not atom teleportation.
7. Physical shuttling and state teleportation inside one apparatus must produce separate receipts.
8. A coherent spatial superposition must not be booked as duplicated material inventory.
9. Single-atom micrometre transport must not transfer to arbitrary solids, species, temperatures, or macroscopic payloads.
10. ALPHA-g evidence must not be promoted to antigravity propulsion or exact high-precision equivalence.
11. Strong-field theory/simulation must remain theory/simulation until experimental evidence exists.
12. Pair creation must preserve the complete particle/antiparticle inventory and delegate energy/quantum-number accounting to MSTC.
13. Ordinary planning must not silently invoke baryon/lepton-number violation; an explicit evidence/model class is required.
14. Quantum nonlocal correlations must not be converted into controllable superluminal signalling.
15. Every experimental claim must bind apparatus, scale, particle species, environment, evidence source, and uncertainty.

## Candidate Project OM integration

QSPTC should sit between high-level Brahma planning and MSTC/EAC/AFOG:

`Intent -> QSPTC operation classifier -> {state-transfer path | physical-transport path | entanglement path | coherent-tunnelling path | MSTC particle-creation path} -> MTUCC measurement verification -> ALVEC claim disposition`

For a future fabrication plan, Brahma should prefer ordinary physical transport/manipulation when a known carrier must move. Quantum-state teleportation should only be considered when the target is explicitly a quantum-information state and the required entangled/classical resources exist.

## Candidate simulation implementation after Phase-1 trust gates

Build a deterministic mock quantum/transport simulator containing:
- persistent physical carrier IDs;
- qubit state tokens that cannot be duplicated if marked unknown;
- entangled-pair resources with consumption semantics;
- explicit classical-message events;
- physical trajectories for atom motion;
- coherent-superposition branches that share one physical inventory;
- state fidelity/loss parameters;
- mock `PAIR_CREATION` records delegated to MSTC without enabling physical particle execution.

Validation should deliberately inject semantic attacks that swap state-transfer and matter-transfer labels while preserving superficially plausible numbers.

## Project-state boundary

This note is a research/implementation specification only. Project OM has **not** demonstrated quantum teleportation, physical single-atom transport, entanglement distribution, pair creation, antimatter free-fall measurement, strong-field vacuum breakdown, or any quantum-hardware capability. Physical execution remains unauthorized. The moving Phase-1 trust candidate remains separate and untouched.
