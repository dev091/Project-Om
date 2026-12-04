# Research cycle: water reference versioning and isotope/mass semantics

Date: 2026-09-13 UTC. Scope: literature/data review plus a bounded implementation specification for the Phase 1 safe-water benchmark. This note intentionally does **not** modify the currently reviewed Brahma candidate or its accepted/rejected evidence. It is a companion research artifact for a later, separately reviewed implementation.

## Why this pass

The Phase 1 safe-water benchmark currently pins a reproducible legacy reference calculation around one mole of water and correctly keeps physical execution forbidden. The highest-value scientific question in this pass was narrower: **are the benchmark's exact mass and thermochemical numbers being represented with the right epistemic semantics, and how should a future source adapter handle newer evaluated data without silently moving the benchmark?**

Decision: keep the existing pinned benchmark output as a versioned regression fixture, but do not treat its exact molecular-mass arithmetic as a sample-specific physical truth. Add explicit reference-version semantics before any future evidence promotion. A newer authoritative thermochemical evaluation should be recorded as a cross-check/new candidate reference, not silently substituted into the frozen regression.

## Primary/authoritative evidence reviewed

### A. NIST Chemistry WebBook / CODATA legacy reference

NIST Chemistry WebBook SRD 69 lists liquid-water `Delta_f H° = -285.830 ± 0.040 kJ/mol`, attributed to the CODATA review of Cox, Wagman, et al. (1984), and also lists `-285.83 kJ/mol` from Chase's 1998 NIST-JANAF compilation.

Source: https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2

Classification: authoritative evaluated reference data, not a new Project OM measurement. It remains a valid pinned regression source when the exact source/version is declared.

### B. Active Thermochemical Tables, current released thermochemical network

The current ATcT website identifies Thermochemical Network version 1.222 as the latest released version. Its water page reports for `H2O (cr,l)` at 298.15 K:

- `Delta_f H° = -285.803 ± 0.022 kJ/mol`
- relative molecular mass `18.01528 ± 0.00033`
- the thermochemical value is a network result with distributed provenance; 317 contributors are required to account for 90% of the provenance on the displayed page.
- a historically important direct water-formation determination in the network is `1/2 O2(g) + H2(g) -> H2O(cr,l)`, `Delta_r H°(298.15 K) = -285.8261 ± 0.040 kJ/mol`.

Sources:
- https://atct.anl.gov/
- https://atct.anl.gov/Thermochemical%20Data/version%201.222/species/?species_number=24

Methodological basis cited by ATcT includes Ruscic et al., *Introduction to Active Thermochemical Tables: Several “Key” Enthalpies of Formation Revisited*, J. Phys. Chem. A 108, 9979-9997 (2004), DOI 10.1021/jp047912y, and later ATcT methodology/uncertainty work.

Classification: authoritative evaluated/network thermochemistry. It is not an independent physical experiment performed by Project OM and does not by itself prove kinetics, apparatus, yield, or controllability.

### C. IUPAC/CIAAW atomic-weight semantics

CIAAW's current Standard Atomic Weights table (2024) gives interval values for normal materials:

- hydrogen: `[1.00784, 1.00811]`
- oxygen: `[15.99903, 15.99977]`

The IUPAC 2021 technical report explains why hydrogen and oxygen are interval elements: natural isotopic-composition variation is larger than a single fixed-value uncertainty for normal materials. It also states that a particular value inside an interval is not inherently more representative than another. The abridged single values are intended when a single value is needed for general use, not as a sample-specific isotopic measurement.

Sources:
- https://www.ciaaw.org/atomic-weights.htm
- Prohaska et al., *Standard atomic weights of the elements 2021 (IUPAC Technical Report)*, Pure Appl. Chem. 94 (2022), DOI 10.1515/pac-2019-0603.

Classification: authoritative standards/evaluated literature.

## New calculation and contradiction check

Using the CIAAW interval endpoints only as a conservative arithmetic envelope for unspecified normal material:

`2 * A_r(H) + A_r(O)` gives a water formula-mass interval of:

- lower bound: `18.01471`
- upper bound: `18.01599`

The legacy benchmark's `18.01528 g/mol` falls inside this envelope. Therefore this pass did **not** find a numerical contradiction that invalidates the old regression value. It did find a semantic problem that must be guarded against: with `isotope/sample identity = UNRESOLVED`, `18.01528 g` for one mole must not be represented as an exact sample-specific measured mass.

The current CIAAW abridged values (`H = 1.0080`, `O = 15.999`) give `18.0150` for the simple formula sum. This difference is not evidence that one source is “wrong”; it reflects different reference conventions/representations and natural isotope variability. A benchmark must declare which convention/data product it uses.

## Thermochemical version drift finding

The pinned NIST/CODATA value `-285.830 ± 0.040 kJ/mol` and current ATcT 1.222 network value `-285.803 ± 0.022 kJ/mol` differ by `0.027 kJ/mol`. That difference is smaller than the legacy `±0.040 kJ/mol` uncertainty label and therefore is not a direct contradiction at that scale. It is nevertheless large compared with the benchmark's arithmetic tolerance, so silently replacing one with the other would break deterministic replay and falsely look like a code regression.

**Implementation consequence:** scientific reference updates and software regression baselines must be separate concepts.

## Required architecture changes before evidence promotion

### 1. Reference identity must be first-class

Every source-derived numerical quantity should carry, directly or via its authenticated receipt:

- `source_authority` (for example `NIST_SRD69`, `ATCT`)
- `source_record_id` / stable URL
- `source_release_or_version` (for example `ATcT TN 1.222`)
- `accessed_at`
- `source_body_sha256` once trusted source bytes are actually captured
- `value`, `unit`, `uncertainty_text`, and `uncertainty_semantics`
- `phase`, `temperature`, `pressure/reference-state` where applicable

No source may self-promote from URL/text metadata alone to authenticated source-body evidence.

### 2. Separate regression reference from scientific-current reference

Introduce two explicit roles rather than one mutable “truth” value:

- `REGRESSION_REFERENCE`: immutable value used to prove deterministic software replay.
- `SCIENTIFIC_REFERENCE_CANDIDATE`: newer evaluated value that can replace the scientific default only after independent evidence, compatibility, and migration review.

For the current benchmark, `-285.830 ± 0.040 kJ/mol` may remain the regression reference. ATcT 1.222 `-285.803 ± 0.022 kJ/mol` should enter as a separately identified candidate/cross-check, not overwrite the regression fixture.

### 3. Add mass-semantics typing

A future resource schema should distinguish at least:

- `TABULATED_RELATIVE_MOLECULAR_MASS`
- `ATOMIC_WEIGHT_INTERVAL_DERIVED`
- `ABRIDGED_ATOMIC_WEIGHT_DERIVED`
- `SAMPLE_SPECIFIC_MEASUREMENT`

With unresolved isotope/sample identity, the first three can support analytical bookkeeping; only a properly evidenced sample-specific measurement may claim the last type. Exact-looking decimals must not imply exact physical sample identity.

### 4. Preserve current energy boundary

Reaction enthalpy is a state-function reference for the declared chemical endpoints. It is not a device electricity requirement. The existing policy of leaving minimum electricity/upstream energy unknown is scientifically safer than substituting `|Delta H|`. A future work/electricity field needs a Gibbs/free-energy and device/boundary model plus efficiency/irreversibility assumptions; no such result was established in this pass.

### 5. Source-body authentication remains a hard gate

This literature pass accessed authoritative public pages, but the current Brahma trust model requires repository/authenticated source-body bytes before `SOURCE_TRANSCRIPTION` promotion. Therefore these findings should remain research guidance/candidate evidence until the trusted source-ingestion path captures and binds the exact bytes. Do not relabel the existing `UNAVAILABLE_UNVERIFIED` source-body state based on this memo.

## Acceptance tests for a future implementation

1. **Version-pinning test:** the same regression source/version/bytes must reproduce the same benchmark output even if a newer scientific reference exists.
2. **No silent update test:** changing `source_release_or_version` without an explicit migration must fail the regression manifest.
3. **Isotope semantics test:** `isotope_status=UNRESOLVED` must reject `SAMPLE_SPECIFIC_MEASUREMENT` mass semantics.
4. **Interval containment test:** a conventional/tabulated mass may be checked against an authenticated CIAAW-derived interval, but interval containment must not be mislabeled as a sample measurement.
5. **Thermochemical cross-check test:** NIST/CODATA legacy and ATcT-current values may coexist with distinct IDs; the engine must not average them automatically.
6. **Uncertainty semantics test:** do not treat NIST's displayed `±0.040` and ATcT's stated uncertainty as interchangeable statistical objects unless their coverage semantics are explicitly authenticated. ATcT documents its listed uncertainties as estimated 95% confidence limits; the inspected NIST page does not establish the same interpretation for the CODATA display.
7. **Energy-category test:** `REACTION_ENTHALPY` cannot populate `MINIMUM_ELECTRICITY`, `UPSTREAM_ENERGY`, or practical process-energy fields.

## Reproducibility record for this pass

Arithmetic used exact decimal inputs from the displayed CIAAW intervals:

- `2 * 1.00784 + 15.99903 = 18.01471`
- `2 * 1.00811 + 15.99977 = 18.01599`
- `2 * 1.0080 + 15.999 = 18.0150`
- legacy tabulated value `18.01528` lies `0.00057` above the lower interval sum and `0.00071` below the upper interval sum.

No physical experiment, quantum dynamics calculation, reaction-rate prediction, or device simulation was performed.

## Evidence status and next action

- NIST/CODATA liquid-water formation enthalpy: **literature/authoritative evaluated data**.
- ATcT 1.222 water thermochemistry: **literature/authoritative evaluated network result**.
- CIAAW atomic-weight intervals: **authoritative standard/evaluated data**.
- Formula-mass interval arithmetic in this memo: **model output**, reproducible from cited interval endpoints.
- Proposed schema/test changes: **engineering proposal**, not yet accepted production behavior.
- Physical water creation capability: **not demonstrated by Project OM**.

Highest-value next action: after the current Phase 1 trust candidate is no longer moving, implement the reference-identity and mass-semantics fields on a separate direct-child feature branch, then subject that exact head to Safety and Metrology. In parallel, build a trusted source-body ingestion mechanism capable of pinning NIST/CIAAW/ATcT bytes without relying on caller-supplied authentication flags.
