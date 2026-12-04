# Project OM Research Pass — Isotope identity, nuclear-data provenance, and energy accounting

Date: 2026-09-13
Status: RESEARCH / IMPLEMENTATION SPECIFICATION ONLY
Execution authorization: simulation-only; no isotope-enrichment, reactor, accelerator, radiological, or physical process execution is authorized by this document.

## Why this pass exists

Project OM now has a Matter Source & Transmutation Contract (MSTC), but a remaining scientific gap is how Brahma should represent *which isotope is present*, whether a nuclear datum is directly measured versus evaluated/modelled, how library revisions and covariance affect calculations, how enrichment claims are verified, and how nuclear/reaction energy is kept separate from real process energy.

The central correction from this pass is:

> **Nuclide identity, sample isotopic composition, nuclear reaction probability, reaction Q-value, isotope-separation performance, and facility/process energy are different evidence objects. They must never be collapsed into one scalar “matter/energy” value.**

A second correction is equally important:

> **“Evaluated nuclear data” is not synonymous with “directly measured data.” Evaluated libraries combine measurements, models, normalization choices, covariance treatment, and in some cases explicit estimates/extrapolations.**

This pass intentionally uses benign/stable-isotope examples for separation semantics and does not derive operational enrichment recipes for sensitive nuclides.

---

## Evidence reviewed

### 1. AME2020 atomic-mass evaluation — evaluated masses and covariance

**Primary sources**

- Huang W.J., Wang M., Kondev F.G., Audi G., Naimi S. *The AME 2020 atomic mass evaluation (I). Evaluation of input data, and adjustment procedures.* Chinese Physics C 45, 030002 (2021). DOI: 10.1088/1674-1137/abddb0.
- Wang M., Huang W.J., Kondev F.G., Audi G., Naimi S. *The AME 2020 atomic mass evaluation (II). Tables, graphs and references.* Chinese Physics C 45, 030003 (2021). DOI: 10.1088/1674-1137/abddaf.
- Atomic Mass Data Center distribution: https://amdc.impcas.ac.cn/web/masseval.html

**Method / what was actually done**

AME2020 evaluates accepted and rejected mass-related experimental input and performs a global least-squares adjustment. Part I reports 1304 primary masses constrained by 2201 equations and explicitly evaluates the quality/consistency of the input network. Part II publishes recommended atomic masses, uncertainties, derived reaction/separation energies, and the influence of input data. The machine-readable distribution includes a covariance file for primary nuclides.

**Demonstrated / authoritative capability**

- Recommended atomic mass values and uncertainties for experimentally constrained nuclides.
- Reaction and separation energies derived from the evaluated mass network.
- Covariance information for primary nuclides, which matters when propagating uncertainty into combinations such as Q-values.

**Constraint for Brahma**

A Q-value computed from multiple masses must record a common mass-evaluation version and use covariance when available. Treating mass uncertainties as independent by default can be wrong because AME is a coupled adjustment network.

**Evidence class**: EVALUATED_PRIMARY_REFERENCE; input measurements are primary experimental evidence but the published recommended values are evaluated products.

---

### 2. NUBASE2020 — measured and estimated nuclear properties coexist

**Primary source**

Kondev F.G., Wang M., Huang W.J., Naimi S., Audi G. *The NUBASE2020 evaluation of nuclear physics properties.* Chinese Physics C 45, 030001 (2021). DOI: 10.1088/1674-1137/abddae.

**Method / what was actually done**

NUBASE2020 critically evaluates nuclear properties including masses, isomeric excitation energies, half-lives, spin/parity and decay modes. Crucially, the paper states that when no experimental data are available, trends in neighbouring nuclei are examined and estimated values may be proposed.

**Constraint for Brahma**

A value from NUBASE must carry a provenance/status field such as `EXPERIMENTALLY_CONSTRAINED`, `EVALUATED`, or `ESTIMATED_FROM_SYSTEMATICS`. A recommended table value is not automatically a direct experimental observation.

**Evidence class**: EVALUATED_REFERENCE_WITH_EXPLICIT_ESTIMATES.

---

### 3. ENDF/B-VIII.1 — versioned evaluated reaction library with covariance and integral validation

**Primary / authoritative sources**

- Nobre G.P.A. et al. *ENDF/B-VIII.1: Updated Nuclear Reaction Data Library for Science and Applications.* Nuclear Data Sheets 210, 1–224 (2026). DOI: 10.1016/j.nds.2026.04.001.
- Official release DOI: https://doi.org/10.11578/endf/2571019
- NNDC library: https://www.nndc.bnl.gov/endf-library/

**Method / what was actually done**

ENDF/B-VIII.1 is the newest CSEWG-recommended evaluated library, released in 2024 and described in the peer-reviewed 2026 Nuclear Data Sheets paper. It incorporates re-evaluated reaction files, adopted international evaluations, covariance improvements, and validation against integral experiments. The official release is distributed in ENDF-6 and GNDS formats and has a release checksum.

**Demonstrated / authoritative capability**

- Versioned evaluated reaction cross sections and related nuclear data suitable for transport/application calculations.
- Uncertainty/covariance information for many evaluations.
- Integral validation showing that changes can reduce or alter benchmark bias.

**Constraint for Brahma**

The reaction-data record must pin at least: library name/version, evaluation identifier, exact target/projectile/reaction channel, data format, retrieval date, source file/checksum when available, energy domain, and covariance availability. “Latest ENDF” is not an immutable source identity.

**Evidence class**: PEER_REVIEWED_EVALUATED_LIBRARY + AUTHORITATIVE_RELEASE.

---

### 4. EXFOR — experimental reaction data is a different evidence layer

**Authoritative source**

IAEA Nuclear Data Services, Experimental Nuclear Reaction Data (EXFOR): https://nucleus.iaea.org/Pages/experimental-nuclear-reaction-data.aspx

**What it contains**

EXFOR compiles numerical experimental nuclear-reaction data and experimental descriptions from journal articles, laboratory reports and other sources, with quality control through the international Nuclear Reaction Data Centres network. The IAEA page describes more than 20,700 experiments.

**Constraint for Brahma**

EXFOR/primary measurements and ENDF-style evaluated curves are not interchangeable. A cross-section claim should preserve whether it is `EXPERIMENTAL_POINT_SET`, `EVALUATED_CURVE`, `MODEL_PREDICTION`, or `DERIVED_QUANTITY`. Evaluated curves may be informed by many experiments and models, but they are not raw measurements.

**Evidence class**: EXPERIMENTAL_DATABASE / PRIMARY-SOURCE COMPILATION.

---

### 5. CIAAW 2024 isotopic compositions — “natural abundance” is not a sample assay

**Authoritative source**

CIAAW, *Isotopic Compositions of the Elements 2024*: https://www.ciaaw.org/isotopic-abundances.htm

**What it actually means**

CIAAW publishes representative isotopic compositions and explicitly notes that geological/biological variation and modified/fractionated commercial materials can fall outside simple representative values. For several elements the composition is a range rather than one exact constant.

**Constraint for Brahma**

A representative natural isotopic composition may initialize a prior or broad reference range, but it cannot certify the composition of a specific feedstock, enriched sample, biological sample, or commercially processed material.

**Evidence class**: AUTHORITATIVE_REFERENCE_DISTRIBUTION, not SAMPLE_MEASUREMENT.

---

### 6. Stable-isotope selective photoionization — experimental zinc case

**Primary source**

Waso F.J., Steenkamp C.M. *Polarization-based selective photoionization of 67Zn in a weak external magnetic field.* Applied Optics 64, C119–C126 (2025). DOI: 10.1364/AO.546750.

**Method / demonstrated result**

The experiment used resonance-ionization selectivity with polarization control in a weak external magnetic field. Starting from natural zinc containing about 4% 67Zn, the reported ion sample reached about 90% 67Zn. The experimental results were supported by a vector model and rate equations.

**What this does not establish**

The abstract-level evidence does not establish bulk collected-product throughput, complete mass recovery, full energy consumption, industrial scalability, or transferability to unrelated elements/isotopes. The demonstrated quantity is isotope selectivity/enrichment in the reported laboratory ion sample.

**Evidence class**: PEER_REVIEWED_EXPERIMENTAL_STABLE_ISOTOPE_SELECTIVITY.

---

### 7. Carbon-13 scale-up failure mode — throughput and selectivity are coupled

**Primary source**

Wan T.J. et al. *Selectivity decline at high pulse repetition rates in laser isotope separation of carbon-13 due to energy accumulation.* Optics Express 33, 17914–17927 (2025). DOI: 10.1364/OE.555109.

**Method / demonstrated result**

The authors experimentally varied process repetition rate and found that increasing repetition rate to increase production rate could sharply reduce carbon-13 selectivity because energy accumulates in the irradiated region, changing thermal excitation and collisional/vibrational energy-transfer pathways. Their tests show that local thermal/transport state materially changes separation selectivity.

**Constraint for Brahma**

Separation performance is a multidimensional function of throughput, thermal state, collision environment, source refresh, instrument state, feed composition and assay method. A low-throughput selectivity measurement must not be linearly extrapolated to high-throughput production.

**Evidence class**: PEER_REVIEWED_EXPERIMENTAL_SCALE-DEPENDENCE.

---

### 8. Erbium-168 “production” study — a useful simulation-vs-experiment boundary

**Primary source**

Suryanarayana M.V. *Laser isotope enrichment of 168Er.* Scientific Reports 15, 10543 (2025). DOI: 10.1038/s41598-024-80936-8.

**Method / what was actually done**

The paper uses density-matrix formalism to numerically integrate a three-step photoionization model and studies the effects of atomic/source/laser parameters. It reports a *calculated/derived system configuration* and a projected production capability.

**Critical semantic correction**

The paper is peer reviewed, but the production rate is a model-derived projection, not a demonstrated industrial production run. Brahma must label this as `MODELLED_PROCESS_PERFORMANCE`, not `EXPERIMENTALLY_DEMONSTRATED_THROUGHPUT`.

**Evidence class**: PEER_REVIEWED_MODEL/SIMULATION STUDY.

---

### 9. Isotope-ratio metrology — reference artifacts and calibration-model bias

**Authoritative / primary sources**

- NIST SRM 3328 Lead (Pb) Isotopic Standard Solution, released 2024: https://www.nist.gov/news-events/news/2024/01/lead-isotopic-standard-instrument-calibration
- Vogl J. et al. / recent isotope-ratio metrology work is consistent with the broader metrology principle that traceable isotope measurements depend on calibrated reference materials and explicit uncertainty models.
- B. Yang / NRC metrology example: *Determination of the Isotopic Composition of Indium by MC-ICP-MS Using an Improved Measurement Model for the Gravimetric Isotope Mixture Method.* Analytical Chemistry (2025), DOI: 10.1021/acs.analchem.5c00878.

**What was demonstrated**

NIST SRM 3328 exists specifically because high-precision isotope-ratio measurements require artifact traceability and mass-bias correction. The 2025 indium study reports that a conventional calibration approach can introduce composition-dependent bias and demonstrates an improved measurement model with substantially reduced uncertainty.

**Constraint for Brahma**

A claimed product enrichment must carry an assay method, calibration/reference-material chain, uncertainty, batch/sample identity and measurement date. “Expected enrichment from process settings” is not a metrological measurement.

**Evidence class**: METROLOGICAL_TRACEABILITY / PEER_REVIEWED_PRIMARY_MEASUREMENT.

---

## Architecture proposal: NIDEC v0.1

**Name:** Nuclide Identity, Nuclear Data & Energy Contract (NIDEC)

NIDEC extends MSTC without changing MSTC’s current physical-execution prohibition.

### A. `NuclideIdentity`

Required fields:

- `Z`
- `A`
- `isomer_state` (`GROUND`, explicit isomer, or `UNKNOWN`)
- `charge_state`
- `chemical_carrier_or_matrix`
- `sample_id`
- `batch_id`
- `isotope_amount_fraction_or_UNKNOWN`
- `isotope_ratio_or_UNKNOWN`
- `composition_basis` (`MEASURED_SAMPLE`, `CERTIFIED_REFERENCE`, `REPRESENTATIVE_NATURAL_RANGE`, `MODELLED`, `UNKNOWN`)
- `metrology_traceability`

Rule: element identity alone (`O`, `C`, `Zn`) is insufficient whenever nuclear/transmutation or isotope-sensitive reasoning is requested.

### B. `NuclearDatum`

Required provenance:

- `datum_type`: `ATOMIC_MASS`, `HALF_LIFE`, `SPIN_PARITY`, `DECAY_MODE`, `CROSS_SECTION`, `Q_VALUE`, etc.
- `evidence_layer`: `DIRECT_EXPERIMENT`, `EXPERIMENTAL_COMPILATION`, `EVALUATED_LIBRARY`, `MODEL_PREDICTION`, `SYSTEMATICS_ESTIMATE`, `DERIVED`
- `source_name`
- `source_version`
- `source_record_id`
- `source_revision_or_checksum`
- `retrieved_at`
- `value`
- `units`
- `uncertainty`
- `covariance_reference_or_NONE`
- `valid_domain`

### C. `ReactionEvidence`

Required fields:

- exact target nuclide and state
- projectile and state
- reaction channel/products
- incident-energy domain
- experimental point set references
- evaluated-library references
- model references, if used
- covariance/uncertainty
- temperature/material/state assumptions where relevant
- validation class (`DIFFERENTIAL`, `INTEGRAL`, `NONE`)

Rule: no reaction probability can be inferred from a single scalar “cross section” without its energy/state domain.

### D. `IsotopeSeparationEvidence`

Required fields:

- target stable/radioisotope identity
- feed composition + assay basis
- product composition + assay basis
- separation factor/selectivity definition
- recovery/mass balance or `UNKNOWN`
- throughput or `UNKNOWN`
- measured process energy or `UNKNOWN`
- thermal/environmental state
- instrument/process identity
- scale class (`ION_SAMPLE`, `MICROGRAM`, `MILLIGRAM`, `GRAM`, `BULK`, `UNKNOWN`)
- evidence class (`EXPERIMENTAL`, `MODELLED`, `PROJECTED`)

Rule: enrichment %, recovery %, throughput and process energy are separate dimensions. None can be invented from another.

### E. `EnergyLedger`

Keep these terms separate:

1. `NUCLEAR_Q_VALUE` — rest-mass/reaction-energy difference from a pinned mass evaluation.
2. `THERMODYNAMIC_MINIMUM_SEPARATION_WORK` — theoretical lower bound for an explicitly defined mixture/state, if calculated.
3. `EXCITATION_IONIZATION_ENERGY` — microscopic interaction energy where relevant.
4. `SOURCE_PREPARATION_ENERGY` — heating, vaporization, dissociation, chemical preparation, etc.
5. `SEPARATION_DEVICE_ENERGY` — measured device electrical/optical/mechanical input.
6. `VACUUM_PUMPING_COOLING_ENERGY`.
7. `COLLECTION_PURIFICATION_RECYCLE_ENERGY`.
8. `FACILITY_OVERHEAD`.
9. `WASTE_RADIATION_CONTAINMENT_COST_OR_UNKNOWN`.

Rule: a favourable nuclear Q-value does **not** imply low process energy; a thermodynamic lower bound does **not** equal actual facility energy.

### F. `UncertaintyGraph`

For any derived value, store dependency IDs and correlations/covariance. Do not default to independent-error propagation when sources originate from a coupled evaluation such as AME.

---

## Fail-closed requirements

1. Reject `ELEMENT_ONLY` identity for isotope-sensitive calculations.
2. Reject sample-composition claims derived only from CIAAW representative natural abundance when the actual material may be enriched/fractionated/biological/commercial.
3. Reject NUBASE estimated/systematics values labelled as direct measurements.
4. Reject EXFOR experimental points and ENDF evaluated curves being treated as the same evidence object.
5. Reject reaction cross sections without an incident-energy/state domain.
6. Reject ENDF data without a pinned library/version/evaluation identity.
7. Reject Q-value uncertainty propagation that ignores known covariance availability.
8. Reject “90% enriched” without distinguishing ion-sample composition from recovered bulk-product yield.
9. Reject process throughput extrapolation from low-rate selectivity when scale-dependent data are absent.
10. Reject projected 168Er production figures as experimentally demonstrated throughput.
11. Reject process energy being inferred from Q-value alone.
12. Reject separation process energy being inferred from the thermodynamic lower bound alone.
13. Reject enrichment claims lacking assay method + uncertainty + sample identity.
14. Reject physical/enrichment execution solely because a literature pathway exists.
15. For safety-sensitive isotope-separation requests, the research layer may retain high-level scientific evidence but must not synthesize or optimize operational enrichment parameters.

---

## Candidate simulation-only benchmark

Benchmark ID: `NIDEC-ISOTOPE-DATA-001`

The benchmark should test:

- evaluated-vs-measured-vs-modelled evidence separation;
- AME version/covariance binding;
- NUBASE estimate labels;
- ENDF/B-VIII.1 release/version/checksum binding;
- EXFOR/ENDF evidence-layer separation;
- representative-natural abundance vs actual sample assay;
- experimental 67Zn ion-sample enrichment semantics;
- carbon-13 scale-dependent selectivity as a non-linear scaling counterexample;
- modelled 168Er production semantics;
- metrological traceability for product composition;
- energy-ledger separation among Q-value, theoretical minimum, device energy and facility energy;
- a safety gate preventing operational enrichment optimization for sensitive nuclides.

No wet-lab, isotope-production, accelerator, reactor or enrichment execution is part of this benchmark.

---

## Integration with current Project OM build

The current moving Phase-1 trust-hardening candidate remains separate and untouched. NIDEC should not enter production Brahma code until the current evidence/source-authentication gates are independently accepted.

After Phase-1 trust freeze, recommended dependency order is:

1. implement `NuclideIdentity` and `NuclearDatum` as typed simulation-only records;
2. add exact source-version/checksum binding using the same authenticated source-body framework required by Phase 1;
3. implement uncertainty/covariance graph semantics;
4. implement `ReactionEvidence` reader against immutable fixture snapshots, not live mutable endpoints;
5. implement isotope-assay provenance records;
6. implement EnergyLedger with explicit `UNKNOWN` rather than zero defaults;
7. run adversarial benchmark `NIDEC-ISOTOPE-DATA-001`;
8. only then connect NIDEC to MSTC pathway selection.

---

## What is literature-backed vs hypothetical

### Literature-backed / authoritative

- AME2020 is a global evaluated mass network with recommended masses, uncertainties and covariance resources.
- NUBASE2020 may include estimated values when direct experimental data are unavailable.
- ENDF/B-VIII.1 is the current CSEWG-recommended evaluated nuclear-data release and includes covariance and integral-validation work.
- EXFOR is a quality-controlled compilation of experimental reaction data and is semantically distinct from an evaluated library.
- CIAAW natural isotopic composition is a reference distribution/range, not a specific-sample assay.
- 67Zn isotope-selective photoionization experimentally enriched a reported ion sample from ~4% to ~90%.
- 13C laser separation shows that increasing throughput-related repetition rate can change thermal/collisional state and reduce selectivity.
- High-precision isotope-ratio metrology depends on reference standards, calibration models and uncertainty accounting.

### Modelled / projected

- The 2025 168Er study’s production-rate result is based on density-matrix/process modelling rather than a demonstrated bulk production run.
- Any Project OM separation or nuclear pathway that has not been physically executed by Project OM remains a simulation/research candidate.

### Hypothetical / not demonstrated

- Arbitrary isotope acquisition on demand without feedstock/process constraints.
- Universal transfer of one isotope-separation method or performance figure across elements, isotopes, scales or apparatus.
- Deriving real facility energy from nuclear Q-values or ideal thermodynamic minima.
- Project OM performing isotope enrichment, nuclear transmutation or physical isotope production.

---

## Prioritized next research questions

1. **Authenticated machine-readable nuclear-data ingestion:** bind AME/NUBASE/ENDF fixture bytes, release checksums and semantic record IDs to Project OM evidence receipts.
2. **Covariance-aware derived quantities:** define one harmless validation example demonstrating that correlated inputs change uncertainty propagation versus an independence assumption.
3. **Assay provenance:** compare certified-reference-material, gravimetric-mixture and isotope-ratio mass-spectrometry uncertainty semantics.
4. **Cross-library disagreement:** study one non-sensitive reaction where ENDF/B-VIII.1, JEFF and JENDL differ, and represent disagreement without forced consensus.
5. **Energy provenance:** build a generic, non-operational separation-energy ledger that distinguishes reversible minimum work from measured apparatus/facility consumption.
6. **Safety classifier integration:** formally block operational enrichment optimization for sensitive nuclides while permitting high-level scientific provenance and benign stable-isotope validation cases.

## Bottom line

Project OM should not ask “what is the energy/cross section/abundance?” as though each were a universal scalar. It should ask: **for which nuclide, sample, state, library version, experiment/evaluation, energy domain, assay, uncertainty model, covariance structure and process scale is this claim valid?** That semantic discipline is required before Brahma can make scientifically defensible nuclear/isotope decisions.