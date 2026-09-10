# Research cycle: Phase 1 water accounting benchmark

Date: 2026-09-10 UTC. Role actually executed: one literature/theory reviewer covering chemistry and thermodynamics. Sources were retrieved and a Decimal calculation was executed during this cycle. No physical experiment, quantum solver, or persistent background researcher ran as part of this review. Independent skeptical/reproducibility review is a separate task; this document does not claim that review has passed.

## Research question and decision

What is the smallest reproducible computational benchmark that can test Brahma's decomposition, evidence handling, and resource/energy accounting for water?

**Recommendation:** a one-mole, standard-state reaction ledger for existing hydrogen and oxygen forming liquid water. This is an analytical reference calculation, not a reaction simulation or a physical creation capability. It is sufficient for an initial evidence/accounting integration test; it cannot satisfy the later real-solver gate by itself.

Hypothesis: given explicit species, quantities, phases, reference conditions, source values, and sign convention, Brahma can produce a source-traceable, atom-balanced and approximately mass-balanced ledger with the correct standard enthalpy change; it rejects a missing-feedstock or phase-mismatched request.

## Evidence sources actually accessed

All successful retrievals below occurred on 2026-09-10. NIST is the authoritative publisher of these evaluated data; the records cite underlying reviews, not a newly performed experiment.

| ID | Accessed source | Claim supported |
|---|---|---|
| E1 | [NIST Water: condensed thermochemistry](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2) | Formula H2O; listed molecular weight 18.0153; liquid standard formation enthalpy −285.830 ± 0.040 kJ/mol, CODATA review attributed to Cox, Wagman, et al. (1984). Independent listed Chase (1998) compilation gives −285.83 kJ/mol, without establishing independent underlying measurements. |
| E2 | [NIST Hydrogen](https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740) | Formula H2; listed molecular weight 2.01588. |
| E3 | [NIST Oxygen](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447) | Formula O2; listed molecular weight 31.9988. |
| E4 | [NIST Water: gas thermochemistry](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=1) | Gas standard formation enthalpy −241.826 ± 0.040 kJ/mol; phase-specific comparator. |
| E5 | [NIST Chemistry WebBook guide](https://webbook.nist.gov/chemistry/guide/) | Database organization, data provenance context, and unit-selection conventions. |

Retrieval limitation: attempts to open the H2/O2 gas-data URLs with `Units=SI&Mask=1` returned tool retrieval errors. The base species records E2/E3 were successfully accessed and suffice for the formula/molecular-weight claims. No failed retrieval is treated as evidence. Original CODATA book pages were not independently inspected.

## Assumptions and boundaries

1. Reference calculation at 298.15 K and standard pressure 1 bar; use pure liquid product and reference-state H2(g), O2(g). The gas standard state is idealized. Temperature must be stored explicitly; “standard” alone does not specify it.
2. Model reaction extent is exactly 1 mol of water. Stoichiometry is `H2(g) + 0.5 O2(g) -> H2O(l)`. Reference-state elemental formation enthalpies are assigned zero by convention.
3. Existing feedstock is inside the accounting boundary. Upstream hydrogen production, oxygen separation, transport, losses, startup, kinetics, and equipment are outside it and marked **not estimated**, never zero-cost.
4. Energy comparison assumes constant pressure, only pressure-volume work, negligible changes of macroscopic kinetic and potential energy, and endpoints restored to the reference temperature. Heat is positive into the reacting system.
5. Use ordinary chemical atom accounting and rounded conventional molar masses. The tiny relativistic mass-energy contribution is outside this chemical-precision mass test; no claim of exact relativistic rest-mass equality is made.
6. Conversion is a stipulated endpoint for the analytical ledger, not a predicted rate, yield, process design, or guaranteed operating state.

## Governing equations and dimensional check

For reaction extent `xi` in mol, signed coefficients are `nu = {-1, -0.5, +1}` for H2, O2, H2O. The element-composition matrix `A` must satisfy `A nu = 0`: two hydrogen atoms and one oxygen atom per formula amount occur on each side.

`n_i(final) = n_i(initial) + nu_i * xi`, with no negative final inventory.

`m_in = xi * M(H2) + 0.5 * xi * M(O2)` and `m_out = xi * M(H2O)`; `mol * g/mol = g`.

`Delta_r H° = sum_i nu_i * Delta_f H_i°`; units are kJ/mol of reaction as written.

`Delta H = xi * Delta_r H°`; `mol * kJ/mol = kJ`.

Under assumption 4, the first law `Delta U = Q - p Delta V` together with `H = U + pV` gives `Q_system = Delta H` and `Q_surroundings = -Q_system`. These identities are the reviewer-derived analytical model. The numerical formation enthalpy is supplied by E1, not derived from first principles here.

## Calculation performed and classification

Python standard-library `decimal.Decimal` arithmetic was run with the source values above and `xi = Decimal('1')`.

| Output | Result | Meaning |
|---|---:|---|
| H2 feed | 1 mol, 2.01588 g | Required modeled input using E2 |
| O2 feed | 0.5 mol, 15.9994 g | Required modeled input using E3 |
| Total feed mass | 18.01528 g | Calculated sum |
| Liquid water endpoint | 1 mol, 18.0153 g | Modeled endpoint using E1 |
| Output-minus-input mass | 0.00002 g | Residual from independently rounded tabulations |
| System enthalpy change | −285.830 kJ | Calculated from E1 and reference convention |
| Heat into surroundings | +285.830 kJ | Conditional analytical heat accounting |

**Measured versus modeled:** NIST supplies evaluated physical-property reference data. This cycle observed successful source retrieval and arithmetic output only. The table is a model calculation; it is not a newly measured yield or energy output. No material was created, collected, or rearranged by this code.

## Two benchmark assertions

1. **Inventory and atom balance:** with inputs of 1 mol H2 and 0.5 mol O2, permit the stipulated endpoint of 1 mol H2O, require exact stoichiometric element balance, and require `abs(m_out - m_in) <= 0.0001 g`. This mass tolerance covers the displayed rounding of E1–E3 and is a numerical/accounting tolerance, not experimental uncertainty. Zero H2 feed must reject positive water extent; energy availability cannot replace that missing chemical inventory in this model.
2. **Energy, phase, and units:** for the specified liquid endpoint return `Q_system = -285.830 kJ` at `xi=1 mol`, using an arithmetic comparison tolerance of `1e-6 kJ`; retain the source's `±0.040 kJ/mol` separately. Substituting the gas value must fail a liquid-reference comparison. Omitting product phase, temperature, pressure, feedstock, or energy sign convention must leave the claim incomplete rather than silently assuming a process cost.

## Uncertainty, alternatives, and challenge

- Reference uncertainty: preserve the publisher's ±0.040 kJ/mol label. Its statistical coverage and uncertainty correlations were not established from the inspected record; do not call it a 95% interval or combine it as a known one-sigma quantity.
- Numerical uncertainty: Decimal arithmetic makes the recorded decimal operations reproducible. That does not improve physical accuracy.
- Epistemic/model uncertainty: practical resource demand, rate, device efficiency, attainable purity, and upstream energy remain unestimated. Enthalpy release alone does not establish minimum electrical work; a reversible-work calculation would need a Gibbs-energy/entropy model and appropriate boundaries.
- Alternative benchmark: an isothermal reference-state phase comparison `H2O(l) -> H2O(g)` gives `Delta H° = -241.826 - (-285.830) = +44.004 kJ/mol` using E1/E4. This isolates phase handling without changing atom inventory. It describes a standard-state enthalpy difference, not an assertion that pure steam at 298.15 K and 1 bar is a stable attainable endpoint. Do not present it as the enthalpy at the normal boiling point.
- Adversarial checks proposed for independent review: reverse the heat sign; use vapor data for liquid; multiply mol by a per-kilogram quantity; omit hydrogen inventory; call table lookup an ab-initio prediction. Each should be rejected or explicitly reclassified.
- Contradictions/dissent: no numerical contradiction among the inspected liquid values at their displayed precision. A same-database agreement is not an independent experimental replication. The reviewer recommends keeping this benchmark small; a quantum solver is a later independent capability gate.

## Reproducibility and next action

Persist species identifiers, phases, `xi`, T, p, source URLs, accessed date, selected numerical values, units, source uncertainty labels, assumptions, arithmetic tolerance, and model version in a run manifest. Recompute the equations above with Decimal, then independently recompute using exact stoichiometric fractions and ordinary numerical arithmetic. Preserve both outputs and any review finding. The checked source values should be pinned so a later page change is detected rather than silently changing the expected result.

The highest-value next computation is integration into Brahma with the two assertions and their negative cases, followed by the separate skeptical/reproducibility review. This cycle supplies evidence and a benchmark specification; it does not assert the integration or release gate has already passed.

Evidence grade: established reference chemistry and thermodynamics; engineering-feasible computational accounting. Confidence is high in the stated conditional arithmetic and source transcription, limited for any process extrapolation. Falsification conditions include a reproducible source transcription error, an unbalanced element ledger, a result outside the declared numeric tolerance, or a breached boundary assumption. Safety classification: computational-only research; no laboratory procedure or physical progression authorized by this document.
