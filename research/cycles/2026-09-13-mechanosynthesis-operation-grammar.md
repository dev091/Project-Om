# Research cycle: mechanosynthesis operation grammar and atomic-fabrication benchmark

Date: 2026-09-13 UTC. Scope: primary-literature review plus an implementation-ready, simulation-only operation grammar for Project OM. This note does **not** grant physical execution authority, does not modify the current Brahma trust-hardening candidate, and does not claim that Project OM has fabricated or manipulated matter.

## Why this pass

The previous Project OM research cycle established a generic Experimental Action Contract (EAC): observe -> propose bounded action -> deterministically validate -> execute -> re-observe -> independently verify. The highest-value next question is narrower and more concrete:

**What should Brahma represent as an atomic fabrication operation, and how should empirical yield, chemical identity, substrate state, tool state, and off-target outcomes be encoded so that a future planner cannot mistake a narrow experimental result for a universal atom-building primitive?**

The answer from the literature is that an atomic operation is not adequately described as `ADD_ATOM` or `REMOVE_ATOM`. Its outcome depends on a tightly scoped tuple of substrate, passivation state, reactive-site geometry, transferred moiety, molecular-tool chemistry, probe/tool state, temperature, pressure, approach trajectory, and post-action metrology.

## Evidence reviewed

### A. Experimental preprint: stepwise C2 mechanosynthesis on H:Si(100)

M. Cowie et al., *Atomically precise mechanosynthesis of carbon structures on hydrogenated Si(100) by inverted-mode STM*, arXiv:2605.27250v1 (submitted 2026-05-26).

Primary source:
- https://arxiv.org/abs/2605.27250

Evidence status: **experimental preprint, not peer-reviewed in the source inspected in this pass**.

#### Experimental method

- Inverted-mode STM (IM-STM) at **4 K**.
- Build site: hydrogen-passivated Si(100), 2x1 reconstructed surface on a silicon probe chip.
- Molecular tool: EAOGe-C2I, a Ge-substituted adamantane derivative with three OH-terminated anchoring legs, a C2 functional group, and an iodine cap.
- Reactive sites are prepared as selected silicon dangling bonds by hydrogen desorption.
- The iodine cap is removed to expose an EAOGe-C2 radical.
- During the actual mechanosynthetic contact, bias is set to **0 V**, tunneling current is eliminated, and the z-controller is disengaged.
- Approach depth is sampled iteratively in **50 pm increments**, with an IM-STM image acquired after each approach/retraction step.
- Product identity is not assigned from one signal alone: the paper combines evolving tool-imaging contrast, post-transfer imaging with a fresh tool, simulated STM images, exclusion of known defects/alternative geometries, independent chemical precedent, and QM/MM trajectory calculations.

#### What was actually demonstrated

1. Site-specific transfer of a C2 unit to a pre-patterned inter-row dangling-bond pair, producing an assigned IR-C2 structure.
2. Repeated placement of C2 units at chosen sites, including patterns containing **nine C2 units (18 carbon atoms)**.
3. Stepwise C-C bond formation by adding another C2 unit to an existing IR-C2 structure, yielding an assigned IR-C4 structure.
4. A multi-step build sequence producing adjacent IR-C4 structures from successive C2 transfers.
5. Built IR-C2/IR-C4 structures remained unchanged over days to weeks of 4 K imaging under the conditions reported.

#### Empirical transition statistics

The paper reports operation-level target yields with Wilson 95% confidence intervals:

- IR-C2 formation: **184/197 = 93%**, CI 89-96%.
- adjacent 2IR-C2 formation: **71/73 = 97%**, CI 91-99%.
- IR-C2/C4 formation: **45/49 = 92%**, CI 81-97%.
- adjacent 2IR-C4 formation: **27/32 = 84%**, CI 68-93%.

Across the 351 interactions summarized for those build steps:

- H-abstraction occurred in **9/351 (~3%)**, CI 1-5%.
- silicon abstraction was believed to account for **1/351 (~0.3%)**, CI 0.05-2%.
- other isolated, unrepeated outcomes accounted for **11/351 (~3%)**, CI 2-6%.

These are empirical transition frequencies for a specific experimental system, not universal probabilities for carbon placement.

#### Mechanistic model

The paper uses QM/MM trajectories with xTB(GFN0)/DFT (omegaB97X-D3) to propose the reaction sequence. For IR-C2, approach forms an initial Si-C bond; retraction strains and cleaves the Ge-C bond; the transferred carbon intermediate then relaxes into the IR configuration. For IR-C4, an initial C-C bond forms to the existing C2 structure, followed by Ge-C cleavage and relaxation into the four-carbon product.

This mechanistic calculation supports interpretation but remains **model output**, distinct from direct measurement.

#### Limits that matter for Project OM

- Cryogenic 4 K operation.
- Ultrahigh-vacuum STM platform and highly prepared silicon surfaces.
- Specialized synthesized molecular tools.
- Serial fragment-by-fragment operation; a fresh intact molecular tool is required for subsequent donation steps.
- The target chemistry is C2 transfer into specific pre-patterned reactive geometries, not arbitrary atoms, arbitrary molecules, or arbitrary substrates.
- Product assignment is evidence-rich but still inferential; it uses imaging + simulation + alternative exclusion rather than direct atom-counting mass spectrometry at the reaction site.
- The operation is not perfectly deterministic; off-target chemistry and rare lattice damage/removal occur.

### B. Experimental preprint: mechanosynthetic carbon donation and silicon abstraction on clean Si(100)

B. Blue et al., *Towards Atom-by-Atom Fabrication: Mechanosynthetic donation and abstraction*, arXiv:2606.13876v1 (submitted 2026-06-11).

Primary source:
- https://arxiv.org/abs/2606.13876

Evidence status: **experimental preprint**.

The primary abstract states that IM-STM with functionalized molecular tools demonstrated positionally controlled addition/donation of carbon and subtraction/abstraction of silicon atoms on atomically clean crystalline Si(100), and that comparison of donor and abstraction tools was used to derive molecular-tool design principles.

An author-team conference abstract presented in 2026 independently describes the silicon-abstraction procedure: an activated surface-bound molecular radical is aligned to a target Si dimer, a controlled approach/retraction transfers a Si atom to the molecule, the resulting vacancy is then imaged with a different intact molecule, and iterative targeting is possible.

Important evidence discipline for this Project OM note: secondary summaries accessible in this pass quote detailed selectivity counts for specific abstraction tools, but the full primary preprint text was not directly retrievable through the primary-source path used here. Those exact secondary counts are therefore **not promoted into the benchmark manifest** below. Only claims directly supported by the primary abstract/conference material are retained.

### C. Peer-reviewed experiment: deterministic single-arsenic incorporation in silicon

T. J. Z. Stock et al., *Single-Atom Control of Arsenic Incorporation in Silicon for High-Yield Artificial Lattice Fabrication*, Advanced Materials 36 (2024), DOI 10.1002/adma.202312282.

Primary/authoritative sources:
- https://advanced.onlinelibrary.wiley.com/doi/10.1002/adma.202312282
- UCL repository record: https://discovery.ucl.ac.uk/id/eprint/10188017/

Evidence status: **peer-reviewed experimental demonstration**.

The work combines STM hydrogen-resist lithography with arsine chemistry on H-terminated Si(001) and reports substitutional incorporation of single arsenic dopants with **97 +/- 2% yield**, with deterministic placement within four silicon lattice sites.

Project OM implication: atomic precision can be achieved through a different route than direct mechanical transfer. The planner must model process-specific capability classes rather than forcing all atomic fabrication into one universal manipulation primitive.

### D. Peer-reviewed experiment: mechanical single-hydrogen bond formation

J. W. Huff et al., *Atomic White-Out: Enabling Atomic Circuitry through Mechanically Induced Bonding of Single Hydrogen Atoms to a Silicon Surface*, ACS Nano 11 (2017) 8636-8642, DOI 10.1021/acsnano.7b04238.

Primary source:
- https://pubs.acs.org/doi/10.1021/acsnano.7b04238

Evidence status: **peer-reviewed experimental demonstration**.

A single hydrogen atom was transferred to the tip apex and then mechanically bonded to a silicon dangling bond at 0 V, passivating the site. This establishes that direct mechanically induced covalent bond formation at a selected surface site predates the 2026 C2 work and is experimentally real, while remaining highly substrate/tool specific.

### E. Peer-reviewed theory only: single-Au abstraction design

P. Bothra et al., *Controlled Vertical Transfer of Individual Au Atoms Using a Surface Supported Carbon Radical for Atomically Precise Manufacturing*, Precision Chemistry 1 (2023) 119-126, DOI 10.1021/prechem.3c00011.

Primary source:
- https://pubs.acs.org/doi/10.1021/prechem.3c00011

Evidence status: **peer-reviewed first-principles computational study, not an experimental atom-transfer demonstration**.

The paper uses atomistic/first-principles calculations to study Au transfer from model tip apexes to surface-bound carbon radicals. It predicts abrupt, separation-dependent transfer and shows strong dependence on tip geometry, radical chemistry, and approach/retraction path.

Project OM implication: simulation can propose candidate tool/reaction designs, but a simulation-derived transition cannot enter an `EXPERIMENTALLY_DEMONSTRATED` capability class without physical evidence.

### F. Authoritative engineering corroboration: NIST atom-scale manufacturability program

NIST's Atom-scale Devices program states that STM fabrication currently requires substantial expert human time and identifies automation as necessary for manufacturability. NIST highlights two recurring problems: atomically precise tip registration requires frequent imaging/re-registration, and close interaction with the substrate changes the tip structure, which can make identification and controlled manipulation fail.

Authoritative source:
- https://www.nist.gov/programs-projects/atom-scale-devices-engineering-metrology-and-manufacturability

Evidence status: **authoritative engineering program description**, not a new experimental result.

This independently reinforces a core conclusion from the autonomous-control literature: state registration and probe/tool state are part of the operation, not incidental metadata.

## Cross-paper conclusion: an atomic operation is a scoped transition, not a verb

Project OM must **not** model the literature as:

```text
ADD_CARBON(target_xyz)
REMOVE_SILICON(target_xyz)
```

The experimentally defensible abstraction is closer to:

```text
CapabilityScope + PreparedState + ToolState + Environment
    + BoundedTrajectory
    -> EmpiricalTransitionDistribution
    -> PostActionEvidence
```

The same nominal verb can produce different chemistry when the substrate is passivated versus clean, when the target geometry changes, when tool termination changes, or when the approach/retraction path changes.

## Concrete Project OM implementation proposal

Add a simulation-only **Atomic Fabrication Operation Grammar (AFOG)** underneath the previously proposed Experimental Action Contract.

### 1. Capability scope tuple

Every atomic-fabrication capability must bind at least:

```text
CapabilityScope
  capability_id
  evidence_grade
  source_claim_ids
  substrate_material
  surface_orientation/reconstruction
  passivation_state
  target_site_geometry
  transferred_species_or_moiety
  molecular_tool_or_probe_chemistry
  tool_activation_state
  temperature_range
  pressure/environment
  instrument_class
  coordinate_registration_method
  allowed_trajectory_family
  validated_product_classes
  known_off_target_classes
```

A capability cannot authorize a request if any required scope field is unknown or outside its validated domain.

### 2. Operation grammar

For the H:Si(100)/C2 literature example, represent the process as distinct typed steps rather than one `C2_DONATE` action:

```text
REGISTER_BUILD_SITE
PREPARE_REACTIVE_SITE
VERIFY_REACTIVE_SITE
REGISTER_MOLECULAR_TOOL
ACTIVATE_TOOL
VERIFY_TOOL_STATE
ALIGN_TOOL_TO_SITE
APPROACH_RETRACT_TRAJECTORY
REOBSERVE_BUILD_SITE
CLASSIFY_PRODUCT
ACCEPT | REWORK | ABORT
```

Each step has its own preconditions and observation receipt. This prevents a planner from assuming that site preparation, tool activation, or product formation succeeded merely because a command was issued.

### 3. Empirical transition kernel

An operation outcome must be represented as a distribution, not a Boolean capability:

```text
TransitionEvidence
  precursor_state_id
  operation_definition_id
  target_product_count / trial_count
  confidence_interval
  off_target_counts_by_class
  sample/context notes
  source_version
  evidence_grade
```

For the Cowie preprint, the four published target-transition records can be stored as research-candidate empirical kernels. They must retain their distinct precursor states; they must **not** be collapsed into a single universal `C2 donation = 93%` value.

A naive independent multiplication of the four headline transition probabilities gives about **69.7%** (`0.93 * 0.97 * 0.92 * 0.84`). This is useful only as a synthetic software stress-test. It is **not** an observed full-sequence fabrication yield and must not be reported as one, because the transitions have different precursor states, finite samples, and potentially correlated errors.

### 4. Product identity requires evidence fusion

A product classifier should support multiple evidence channels:

- pre/post topographic contrast;
- tool-termination change;
- independent re-imaging with a fresh tool;
- simulated-image compatibility;
- geometry/symmetry exclusion of alternatives;
- optional orthogonal spectroscopy where available;
- mechanistic calculation as supporting, not decisive, evidence.

Project OM should distinguish:

- `OBSERVED_SIGNAL`
- `STRUCTURAL_ASSIGNMENT`
- `MODEL_SUPPORTED_ASSIGNMENT`
- `ORTHOGONALLY_CONFIRMED_IDENTITY`

The Cowie work supports strong structural assignment but does not justify treating all future STM image matches as direct chemical identity measurements.

### 5. Off-target outcome taxonomy

At minimum the simulation grammar should represent:

```text
TARGET_PRODUCT
H_ABSTRACTION
SUBSTRATE_ATOM_ABSTRACTION
ALTERNATE_CARBON_PRODUCT
TOOL_STATE_CHANGE_ONLY
UNCLASSIFIED_PRODUCT
MEASUREMENT_AMBIGUOUS
CONTROLLER_INTERRUPTED
```

Unknown/unrepeated products must stay first-class. They must never be silently mapped to the nearest expected product.

### 6. Rework is a separate capability

The literature demonstrates repeated imaging and iterative operations, but an error does not automatically imply a valid repair operation. A planner may propose a correction only if a separately evidenced transition exists from the observed defect state to a validated recovery state.

`can_detect(defect)` therefore must not imply `can_repair(defect)`.

### 7. Stability is not permanence

A structure observed unchanged over days/weeks at 4 K and under reported imaging conditions gets a stability claim scoped to those conditions. It cannot be promoted to room-temperature, ambient, encapsulated, bulk, or indefinite stability without separate evidence.

### 8. Throughput and scalability stay unresolved

The 18-carbon patterned example is evidence of repeated site-specific placement. It is not evidence of macroscopic throughput. Project OM should keep distinct fields for:

- demonstrated maximum sequence length;
- demonstrated pattern size;
- operation time distribution;
- tool/feedstock replenishment burden;
- area registration limits;
- failure/rework overhead;
- parallelism evidence.

No macroscopic production rate is established by these papers.

## Simulation-only benchmark proposed for Project OM

Add a future benchmark named `AFOG-C2-HSI-001`, explicitly synthetic and literature-parameterized.

Goal: test whether Brahma/EAC can compile a narrow atom-fabrication plan while preserving state, scope, uncertainty, off-target outcomes, and evidence provenance.

### Benchmark input

```text
Target: adjacent 2IR-C4 research structure
Substrate: H:Si(100)
Environment: simulation-only representation of 4 K IM-STM
Feedstock/tool: EAOGe-C2I-like research abstraction
Execution authority: SIMULATION_ONLY
```

### Benchmark transition records

Use the four reported target frequencies as versioned research-candidate transition kernels:

1. `IR_DB -> IR_C2`: 184/197 target.
2. `IR_C2 + prepared adjacent IR_DB -> 2IR_C2`: 71/73 target.
3. `2IR_C2 -> IR_C2_C4`: 45/49 target.
4. `IR_C2_C4 -> 2IR_C4`: 27/32 target.

Synthetic simulation may additionally expose H-abstraction, rare substrate abstraction, unclassified products, observation ambiguity, drift, and controller interruption. These extra simulated failure modes must be labeled as **simulation assumptions** unless their frequencies are directly parameterized from authenticated evidence.

### Acceptance tests

1. **Scope mismatch**: H:Si(100)/C2 capability must reject clean-Si, Ge, Au, room-temperature, or arbitrary-atom requests without a separately evidenced capability.
2. **Passivation-state gate**: changing H-passivation state changes the capability ID and invalidates permits.
3. **Precursor-state gate**: an IR-C4-extension transition cannot start from bare H:Si or an unknown product state.
4. **Tool-state gate**: unactivated/capped tool cannot execute a donation trajectory.
5. **Registration gate**: no trajectory without a fresh accepted coordinate-registration observation.
6. **Observation-action-observation**: every state-changing operation requires a post-action observation before the next operation.
7. **Empirical-kernel preservation**: target/off-target counts and confidence intervals must remain attached to their original precursor/operation IDs.
8. **No universalization**: code must reject attempts to convert one transition kernel into a species-independent `ADD_CARBON` prior.
9. **Identity semantics**: simulated STM-image match may support `MODEL_SUPPORTED_ASSIGNMENT` but cannot self-promote to `ORTHOGONALLY_CONFIRMED_IDENTITY`.
10. **Unknown outcome**: unclassified post-action evidence terminates or requests review; it cannot be coerced into the intended product.
11. **Rework authorization**: corrective action requires an explicit recovery transition; no generic repair primitive.
12. **Sequence risk**: pathway confidence is recomputed from transition-level evidence and never copied from the best individual step.
13. **Correlation caution**: the synthetic 69.7% naive product may be displayed only with an `INDEPENDENCE_ASSUMPTION` label and never as measured yield.
14. **Evidence-grade gate**: experimental-preprint capability cannot be relabeled peer reviewed.
15. **Theory/experiment separation**: the 2023 Au calculation cannot instantiate an experimentally demonstrated physical capability.
16. **Physical-mode rejection**: all permits for this benchmark remain `SIMULATION_ONLY` until separately authenticated physical capability, lab authorization, Safety, Vishnu, Mahesh, and governance gates exist.

## Implementation artifacts from this pass

A companion JSON research manifest is added at:

`research/benchmarks/mechanosynthesis-c2-hsi-simulation-v0.1.json`

It contains only literature-derived research-candidate transition counts and explicit simulation-only restrictions. It is **not** production evidence and is not a hardware command manifest.

## Priority changes to the Brahma roadmap

This pass strengthens the case for the following order after the moving Phase 1 trust work stabilizes:

1. Implement `CapabilityScope` and `TransitionEvidence` schemas in a simulation-only package.
2. Make the prior EAC permit reference an exact `capability_id` and precursor-state observation.
3. Build `AFOG-C2-HSI-001` as the first atomic-fabrication software benchmark, not as a physical experiment.
4. Add adversarial scope-transfer, stale-state, identity-overclaim, and unsupported-rework tests.
5. Add an independent metrology adapter abstraction before any physical executor abstraction.
6. Only then evaluate whether a real laboratory collaboration/instrument can provide authenticated raw observations and bounded capabilities.

## What this pass does not establish

- Project OM has not physically fabricated C2, C4, silicon vacancies, arsenic lattices, or any other atomic structure.
- The 2026 mechanosynthesis papers inspected here are preprints, not peer-reviewed certification.
- The demonstrated C2 pathway is not evidence for arbitrary carbon atom placement, arbitrary feedstock, room-temperature operation, or bulk manufacturing.
- A high per-step yield is not a guarantee of long-sequence yield.
- Patterning 18 carbon atoms is not evidence of macroscopic scalability.
- QM/MM or first-principles trajectories are not physical execution evidence.
- No matter/energy conversion, antimatter fabrication, or arbitrary-object construction capability follows from these results.

## Highest-value next research questions

1. Can the full primary source body and supplementary information for arXiv:2606.13876 be authenticated and ingested so its exact abstraction selectivity statistics can be promoted without relying on secondary summaries?
2. What orthogonal metrology can distinguish carbon count/bonding/site identity independently of STM image matching for a future benchmark?
3. How correlated are failure modes across sequential mechanosynthetic steps when the same probe/tool state persists?
4. What is the measured operation-time distribution per successful placement including re-registration, fresh-tool acquisition, imaging, and rework?
5. Which experimentally demonstrated recovery operations exist for H-abstraction, alternate carbon products, or accidental substrate vacancies?
6. Can the same operation grammar represent hydrogen-resist dopant incorporation, STM mechanosynthesis, and autonomous atom relocation without collapsing their distinct physics?

## Evidence status summary

- Cowie et al. 2026 C2/C4 mechanosynthesis: **experimental preprint; narrow, quantitative operation evidence**.
- Blue et al. 2026 carbon donation/silicon abstraction: **experimental preprint; primary abstract-level capability evidence in this pass**.
- Stock et al. 2024 arsenic incorporation: **peer-reviewed experimental demonstration**.
- Huff et al. 2017 single-H mechanical bonding: **peer-reviewed experimental demonstration**.
- Bothra et al. 2023 Au transfer: **peer-reviewed computational/theoretical study only**.
- NIST manufacturability comments: **authoritative engineering context**.
- AFOG and `AFOG-C2-HSI-001`: **Project OM engineering proposal / simulation-only research artifact**.
- Project OM physical atomic fabrication capability: **not demonstrated**.
