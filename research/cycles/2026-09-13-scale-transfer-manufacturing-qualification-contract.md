# Research cycle: scale transfer, manufacturing, and qualification

Date: 2026-09-13 UTC. Scope: primary-literature and authoritative-source review plus an implementation-ready, simulation-only Project OM contract for translating a demonstrated laboratory process into preparative, pilot, production, or qualified use without silently transferring claims across scale. This note does **not** authorize chemical synthesis, biological processing, photovoltaic fabrication, additive manufacturing, robotic execution, production deployment, or any physical process. It does not claim that Project OM has manufactured, scaled, certified, or qualified any physical product.

## Why this pass

The cumulative Project OM research branch already separates chemical-reaction evidence (CRNC), realized material state (MSRDC), hierarchical self-assembly (HSAC), autonomous-laboratory evidence (ALVEC), metrology (MTUCC), and bounded atomistic/fabrication evidence. A remaining implementation gap is **scale transfer**.

A result can be valid at one scale and fail after changing reactor volume, active area, thermal mass, residence-time distribution, transport distances, feedstock lot, equipment, work-up, batch duration, or control architecture. Likewise, a controlled process variable is not automatically a qualified product property, and an exact-sample certification does not certify a whole manufacturing line.

The evidence in this pass supports a new architectural rule:

`LabOrDiscoveryEvidence -> ScaleContext -> ProcessAndEquipmentState -> ScaleTransferPlan -> InProcessEvidence -> RealizedBatchOrPart -> PostProcessCharacterization -> ApplicationPerformance -> QualificationDisposition`

Brahma must preserve every boundary in that chain.

## Primary and authoritative evidence reviewed

### A. Autonomous perovskite discovery/manufacturing: demonstrated scale-up, but not scale invariance

D. Gao et al., *Autonomous closed-loop framework for reproducible perovskite solar cells*, **Nature 653, 707-714 (2026)**. DOI: 10.1038/s41586-026-10482-y.

Evidence status: **peer-reviewed experimental autonomous materials discovery and device fabrication with a mini-module demonstration**.

The system combined active-learning/quantum-modelling molecular discovery with Bayesian-optimization/symbolic-regression fabrication. The discovered passivation molecule 5ANI produced 0.05 cm² cells at 27.22% PCE, with certified MPPT efficiency of 27.18%, while 21.4 cm² mini-modules reached 23.49% PCE. The active-area change is 428-fold, yet the reported PCE is not invariant across those scales. The automated platform also reported nearly fivefold better efficiency reproducibility than manual fabrication under the study's comparison.

Devices retained 98.7% of initial efficiency after 1,200 h under ISOS-L-1I. The primary paper makes its datasets available in the article/supplement and on GitHub, with a Zenodo archive (10.5281/zenodo.18803626), giving comparatively strong computational/data reproducibility.

#### What was actually demonstrated

- autonomous closed-loop discovery/fabrication in the reported perovskite workflow;
- high-efficiency small cells and a substantially larger mini-module using the selected chemistry;
- an exact certified MPPT result for a small device;
- a 1,200 h intrinsic light-soaking stability result under the specified ISOS-L-1I conditions;
- improved process reproducibility relative to the manual comparator in the paper.

#### Hard boundaries

The small-cell PCE does not transfer unchanged to the mini-module. The certified 27.18% value applies to the certified sample/measurement, not to every device or the whole manufacturing line. The stability protocol is not a field-lifetime certificate. “Nearly five times reproducibility” is not five times average efficiency and cannot be transferred to unrelated fabrication systems.

### B. ISOS stability consensus: a stability protocol is not a qualification standard

M. V. Khenkin et al., *Consensus statement for stability assessment and reporting for perovskite photovoltaics based on ISOS procedures*, **Nature Energy 5, 35-49 (2020)**. DOI: 10.1038/s41560-019-0529-5.

Evidence status: **authoritative field consensus/guidance**, not a device experiment by itself.

The consensus explicitly states that ISOS procedures are intended to standardize stability assessment and failure-mode understanding, **not replace existing qualification standards**. ISOS-L-1I is an intrinsic photo-stability test at room temperature in an inert atmosphere and therefore represents a bounded single-stressor context. The paper also warns that ISOS testing does not directly provide expected operational lifetime; acceleration factors require a validated physical relation to real-world operation.

This is a direct guardrail against promoting a 1,200 h controlled laboratory result into a 20-25 year field-life claim.

### C. Autonomous electrochemical optimization: analytical optimum required preparative validation

E. Rial-Rodríguez et al., *Electrochemical self-optimization for the synthesis of densely functionalized molecules*, **Chem 12, 102952 (2026)**. DOI: 10.1016/j.chempr.2026.102952.

Evidence status: **peer-reviewed experimental autonomous flow-chemistry optimization plus preparative translation**.

The platform prepared 256 μL reaction slugs, used online UHPLC-DAD, and completed a closed-loop iteration in roughly 20-25 min. For a nickel-electrocatalyzed C-N coupling, Bayesian optimization increased analytical yield from a literature-translated 10% to 60% after ten optimization iterations. The optimized conditions were then translated to continuous flow, producing 56% isolated yield during an 8 h preparative run—a reported 50-fold scale increase relative to the slug experiment.

Other demonstrated preparative translations included a protected-amino-acid transformation at 57% isolated yield in an 11 h run and a quinine functionalization at 47% isolated yield in an 8 h run. The system required an engineering gas-release module for anodic operation. The authors provide platform code publicly and relevant procedures/data in the supplement, with additional data available from the lead contact.

#### What was actually demonstrated

- automated small-volume optimization in three electrochemical case studies;
- explicit transfer from analytical optimization to preparative continuous flow in the tested reactions;
- isolated product yields after scale translation;
- a concrete example where engineering hardware, not chemistry alone, was needed for robust automation.

#### Hard boundaries

Analytical yield and isolated yield are different observables. A 50-fold successful transfer for one reaction does not justify linear extrapolation to 1,000-fold scale, a different reactor, or a different chemistry. The authors themselves identify expansion to additional reactors/scales as future work.

### D. AP-Lab: pilot-scale optimization and a production-line demonstration remain domain-specific

Z.-L. Wang et al., *AP-Lab: An AI-Driven Autonomous Pilot-Scale Platform Bridging Materials Discovery and Industrial Manufacturing*, **Advanced Science (2026)**. DOI: 10.1002/advs.74293.

Evidence status: **peer-reviewed experimental pilot-scale optimization and subsequent scale-up in one magnetic-nanoparticle/reagent application domain**.

The platform used proprietary industrial datasets and an application-level PCR cycle-threshold metric while optimizing magnetic nanoparticles and extraction reagents. The reported pilot-scale target corresponded to 50,000 tests per batch and was reached within about three weeks. A subsequent production line used 500 g/batch magnetic-nanoparticle modification and 400 L reagent preparation, corresponding to roughly one million tests per batch.

The scale-up study reports four production batches, each subdivided for downstream extraction/PCR evaluation, with reported consistency of the application metric. The paper identifies critical process nodes such as particle-size monitoring by DLS, zeta potential as a surface-functionalization proxy, and tightly controlled reagent weighing. Data availability is weaker than fully open studies: supporting data are available from the corresponding author upon reasonable request.

#### What was actually demonstrated

- domain-specific autonomous pilot-scale optimization;
- a subsequent much larger production line for the same product family;
- application-level validation over a limited number of production batches;
- explicit use of critical process nodes during scale transfer.

#### Hard boundaries

Four batches are meaningful empirical evidence but not universal statistical-process-capability evidence. DLS/zeta potential remain proxies for specific material attributes and cannot stand in for every product property. Application-level Ct performance does not prove exact microscopic identity of every particle. A successful scale-up in this MNP/reagent workflow does not establish general transferability to arbitrary materials.

### E. Large-format additive manufacturing: closed-loop setpoint control is not part qualification

D. O'Brien et al., *Autonomous layer time optimization in large-format additive manufacturing through machine vision and feedback control*, **Additive Manufacturing 128, 105360 (2026)**. DOI: 10.1016/j.addma.2026.105360.

Evidence status: **peer-reviewed experimental closed-loop process control on a large-format manufacturing platform**.

The Big Area Additive Manufacturing experiment used six radiometric cameras, computer vision, and a PI controller with IMC tuning to regulate substrate temperature through feedrate. The controller recovered from about 20 °C below setpoint and achieved 124.3 ± 1.8 °C against a 125 °C target. As the build's thermal mass increased, the controller reduced feedrate from 57% to 52% without recalibration to preserve the thermal target.

#### What was actually demonstrated

- layer-synchronous machine-vision feedback during a large-format build;
- recovery from a substantial thermal disturbance;
- adaptation to evolving part thermal mass while maintaining the temperature setpoint.

#### Hard boundaries

A temperature-control result is not direct evidence of final mechanical strength, defect population, dimensional conformity, or part qualification. The changing thermal mass shows why process dynamics themselves evolve during manufacturing; a nominally unchanged recipe is not a stationary physical system.

### F. NIST qualification guidance: process evidence, property evidence, and qualification are separate

Authoritative sources: NIST *Qualification for Additive Manufacturing Materials, Processes, and Parts*; NIST *Additive Manufacturing Part Qualification*; NIST AMS 100-54 on process-structure-property data alignment.

Evidence status: **authoritative measurement-science guidance**.

NIST describes three broad qualification approaches—statistical, equivalence-based, and model-based—and emphasizes that model-based qualification still requires experimental validation. It also notes that minor process changes can trigger requalification. For AM parts, robust post-process measurement/NDT and understanding of mechanical performance remain central. NIST's process-structure-property data-alignment work further shows that signals from process monitoring, layer imaging, microstructure, and mechanical testing live in different coordinate systems and must be registered before they can support downstream qualification.

This supports a Project OM rule that in-process control may contribute evidence, but cannot independently promote a part to `QUALIFIED`.

## Cross-paper synthesis

The new evidence supports eight distinct semantics that Brahma must not collapse:

1. **Scale is vector-valued.** Area, volume, mass, flow rate, residence time, batch size, throughput, run duration, geometry, thermal mass, and number of parallel units can change independently.
2. **Same nominal recipe is not same process state.** Transport, heat transfer, mixing, gas evolution, interfaces, and residence-time distributions can change with equipment and scale.
3. **Optimization metric is not final product evidence.** Online analytical yield, temperature setpoint, DLS size, zeta potential, or a proxy can guide control without proving all final properties.
4. **Champion performance is not process capability.** The best device/part and the population distribution are different evidence objects.
5. **Analytical and isolated yields are different.** Work-up, separation, loss, and purity enter only at preparative/product scale.
6. **Scale-up success is domain-specific.** A 50-fold or million-test transfer demonstrates the tested route, not a universal scaling law.
7. **Stability testing is not field lifetime unless an acceleration model has been validated.**
8. **Certification and qualification are exact-scope claims.** Certifying authority, sample, metric, standard, process window, equipment state, and validity conditions must remain attached.

## Architecture change: STMQC v0.1

Add a simulation-only **Scale Transfer, Manufacturing & Qualification Contract (STMQC)** downstream of CRNC/MSRDC/HSAC/ALVEC/MTUCC.

### 1. `ScaleContext`

Required fields:
- scale class: analytical, lab, preparative, pilot, production;
- length/area/volume/mass dimensions relevant to the process;
- batch size or continuous throughput;
- flow rate/residence-time domain where relevant;
- run duration;
- geometry and thermal mass;
- number of parallel units;
- explicit source and target scale.

A single scalar called `scale` is insufficient.

### 2. `ProcessEquipmentIdentity`

Tracks:
- machine/reactor/tool identity and version;
- capacity and geometry;
- control mode/controller version;
- sensor suite and calibration state;
- work-up/separation equipment;
- configuration changes since prior validation.

Changing equipment invalidates any qualification or transfer claim that was bound to the old equipment unless equivalence is separately established.

### 3. `CriticalProcessParameter`

For every claimed critical node:
- parameter and physical meaning;
- target/window;
- sensor/measurement method;
- uncertainty;
- evidence linking it to downstream quality;
- expected scale dependence;
- alarm/action semantics.

A proxy remains labelled as a proxy.

### 4. `ScaleTransferPlan`

Required before extrapolation:
- source and target scale vectors;
- claimed invariants;
- variables expected to change;
- similarity assumptions/model;
- expected transport/thermal/mixing changes;
- equipment changes;
- validation endpoints;
- acceptance criteria;
- explicitly unresolved scale risks.

Without this object, transfer defaults to `REVALIDATION_REQUIRED`.

### 5. `InProcessControlReceipt`

Stores:
- actuator command;
- realized measured process state;
- setpoint and error trajectory;
- disturbances;
- controller/model version;
- sensor calibration;
- time synchronization;
- intervention/recovery events.

A command is never substituted for a measured field/state.

### 6. `BatchOrPartIdentity`

Immutable identity for each realized unit/batch:
- feedstock/reagent lot identities;
- equipment/configuration;
- complete process history;
- deviations/rework;
- operator/autonomous-run identity;
- sample-to-test mapping.

### 7. `ReproducibilityEvidence`

Separately stores:
- number of batches/parts;
- champion result;
- central tendency and spread;
- within-batch and between-batch variation;
- failures/scrap/rework;
- temporal drift;
- missing/censored results.

The best result cannot replace the distribution.

### 8. `PropertyAndApplicationEvidence`

Evidence remains typed as:
- direct property measurement;
- proxy/process metric;
- analytical yield;
- isolated yield/purity;
- device/part performance;
- application-level performance;
- bounded stability/ageing result;
- model-inferred property.

Cross-type promotion requires an explicit validated relation.

### 9. `CertificationOrQualificationEvidence`

Required fields:
- authority/body;
- exact sample/part/process identity;
- metric or use case;
- standard/protocol;
- measurement uncertainty where available;
- process/equipment scope;
- validity window;
- requalification triggers;
- any excluded conditions.

`CERTIFIED_METRIC_FOR_EXACT_SAMPLE` is distinct from `QUALIFIED_FOR_EXACT_USE_CASE` and from manufacturing-line certification.

### 10. `ScaleTransferDisposition`

Allowed promotion states include:
- `LAB_SCALE_DEMONSTRATED`;
- `PREPARATIVE_SCALE_TRANSLATED`;
- `PILOT_SCALE_DEMONSTRATED`;
- `PRODUCTION_SCALE_DEMONSTRATED`;
- `PROCESS_WINDOW_VALIDATED_AT_SCALE`;
- `APPLICATION_PERFORMANCE_VERIFIED_AT_SCALE`;
- `CERTIFIED_METRIC_FOR_EXACT_SAMPLE`;
- `QUALIFIED_FOR_EXACT_USE_CASE`;
- `GENERAL_MANUFACTURABILITY_UNSUPPORTED`;
- `SCALE_TRANSFER_REQUIRES_REVALIDATION`.

No state automatically implies the next.

## Integration with existing Project OM contracts

- **CRNC** supplies reaction identity, conditions, analytical/isolated evidence, and work-up semantics; STMQC owns cross-scale transfer.
- **MSRDC** supplies realized material state; STMQC records whether that state is preserved across batches/scales.
- **HSAC** supplies product/defect distributions for self-assembly; STMQC prevents yield/quality distributions from being silently assumed invariant at larger batch size.
- **ALVEC** governs autonomous execution evidence; STMQC distinguishes successful execution from production reproducibility/qualification.
- **MTUCC** supplies calibration, uncertainty, traceability, and conformity decisions for process and product measurements.
- **ASEAC** can supply simulation evidence for transport/thermal/process models, but model-based transfer remains simulation evidence until validated against target-scale measurements.

## Candidate simulation-only implementation experiments

1. **Surface/volume transfer adversary.** Two processes with identical nominal formulation diverge after scale-up because heat/mass-transfer time constants scale differently.
2. **Champion-versus-distribution adversary.** Two processes produce the same best part but very different failure rates and process capability.
3. **Setpoint-versus-property latent-state model.** A controller holds temperature perfectly while an unobserved feedstock or cooling-history variable changes final strength/property.
4. **Scale-transfer covariate-shift test.** A surrogate calibrated at lab scale becomes overconfident at pilot scale; the planner must return `REVALIDATION_REQUIRED`.
5. **Proxy-node adversary.** DLS/zeta-like proxy measurements remain in tolerance while an unmonitored surface/composition variable causes application performance to fail.
6. **Qualification invalidation graph.** A machine, lot, controller, or post-process step changes; dependent qualifications are invalidated unless explicit equivalence evidence exists.
7. **Stability-to-lifetime refusal test.** A bounded accelerated/stability protocol cannot be converted into field lifetime without a validated acceleration model and matching degradation mechanism.

These are software simulations only and do not operate physical equipment.

## Implementation priority

The next safe engineering sequence is:

`typed STMQC schemas -> vector scale representation -> immutable batch/part/process receipts -> cross-scale domain-shift checks -> process-window validator -> champion/distribution statistics -> qualification-scope graph -> revalidation invalidation engine -> simulation-only scale-transfer planner`

The most important design behavior is fail-closed: if target-scale transport, equipment identity, process window, or downstream property evidence is unknown, Brahma should return `SCALE_TRANSFER_REQUIRES_REVALIDATION`, not extrapolate.

## Prioritized next research questions

1. Which dimensionless similarity groups and reduced-order transport models are sufficiently general to help Brahma detect scale-transfer risk without pretending to predict every manufacturing process?
2. How should process-capability evidence be represented when batch counts are initially small and distributions drift over time?
3. What minimum post-process/property evidence is needed before in-process sensing may contribute to model-based qualification?
4. How should Brahma encode equipment equivalence and requalification triggers across machine maintenance, controller changes, sensor replacement, and feedstock-lot changes?
5. Which manufacturing domains provide open multi-scale datasets with both process histories and end-use properties, enabling blinded STMQC validation?

## Claim boundary

**Literature-backed facts:** the cited external studies demonstrate scoped autonomous optimization, scale translation, pilot/production examples, and closed-loop process control under their reported conditions.

**Authoritative guidance:** NIST and the ISOS consensus support the separation of process monitoring, product properties, lifetime inference, and formal qualification.

**Project OM hypothesis/design:** STMQC is an evidence-governance architecture derived from those findings. Its usefulness and correctness still require software validation.

**Simulation:** the proposed experiments are software-only adversarial tests.

**Experimentally demonstrated by Project OM:** **none in this pass**. Project OM has not demonstrated physical scale-up, manufacturing, certification, part qualification, chemical production, photovoltaic fabrication, or additive manufacturing.