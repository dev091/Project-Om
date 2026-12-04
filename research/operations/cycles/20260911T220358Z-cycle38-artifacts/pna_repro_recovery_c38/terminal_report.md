# Particle/Nuclear/Atomic reproducibility recovery — terminal role report

## Role and lifecycle

- Status: `completed` as a bounded reproducibility role; **scientific contract acceptance remains rejected**.
- Cycle ID: `20260911T220358Z`
- Task ID: `phase1-recovery-1/particle_nuclear_atomic::reproducibility_reviewer`
- Logical agent ID: `particle_nuclear_atomic::reproducibility_reviewer`
- Team / role: `particle_nuclear_atomic` / `reproducibility_reviewer`
- Actual execution reference: `/root/pna_repro_recovery_c38`
- Run ID: `20260911T220358Z-pna-repro-recovery`
- Started: `2026-09-11T22:03:58.719Z`
- Runtime: ChatGPT task-scoped collaboration agent; Python `3.12.14` for local replay.
- Question: Specify elemental, isotope and atomic identity fields required for the first water benchmark without implying nuclear transformation.
- Ownership observed: only this read-only reproducibility package was written. Project Om source, branches, PRs, remote state, prior artifacts, physical systems and external parties were untouched by this role.

The earlier `phase1-initial/particle_nuclear_atomic::reproducibility_reviewer` failure remains immutable. Cycle 37 correctly found that its runtime was interrupted before a report returned. This run uses a new task/run identity and does not rewrite that history.

## Decision

The benchmark is reproducible only as a closed **chemical-rearrangement analytical ledger using pre-existing H2 and O2**. At one declared formula entity, H2O carries the exact element-level inventory H (`Z=1`) ×2 and O (`Z=8`) ×1. If neutral, the conditional arithmetic gives total nuclear charge `+10 e`, 10 electrons and net charge `0 e`. These are defined/evaluated identities plus derived arithmetic, not measurements.

No sample, assay, isotope-ratio result, uncertainty-bearing fraction, lot identity or custody record exists. Therefore isotope assignment, mass number `A`, neutron number `N`, nuclear state, nuclide symbol, isotopologue and sample abundance stay `UNRESOLVED`/`null`; nuclide conservation stays `NOT_EVALUATED`. The conventional `18.0153 g mol^-1` formula mass must not populate any isotope field.

The strict water fixture is fail-closed against the replayed PNA mutations, but the generic Brahma/evidence boundary accepts every one of the 12 invalid identity/provenance constructions. Consequently neither a reusable atomic-identity contract nor contract freeze is verified.

## Authenticated provenance

Read-only authenticated GitHub commit retrieval returned exact requested SHAs in `dev091/Project-Om`:

| Context | Exact commit | Authentication result |
|---|---|---|
| Main source context | `9a6265a503dcaf2e56298927355859e9e8aa6b9c` | Exact SHA returned; commit URL authenticated |
| Draft/review head | `7ff36f13825f40adbd424b4e1eaa691b32e1b982` | Exact SHA returned; commit URL authenticated |
| Operations pre-start/queued recovery | `0388bb585fb094eae5967bf70f2ee049099cf268` | Exact SHA returned; queued recovery record authenticated |
| Operations lifecycle start | `755205fcc00bff1c8b7d6ee24bd5f61100515cbe` | Exact SHA returned; this run identity and start authenticated |

The local water files match the draft/review head by Git blob identity:

| File | Remote and local Git blob SHA | SHA-256 of local bytes |
|---|---|---|
| `benchmarks/water_reference.json` | `7d58dd94c81368396115dd7de4c29222291778ca` | `a129fed47b37e03553ec113423fb279302d7e70c5d676d64d6ffa5594560256e` |
| `src/simulation/water_reference.py` | `792bbccf85519c75a85c8b999380395acc9ddaa6` | `2f9ec42482fc710d6af46b502d9e9c6f05a8e15bbc546f1e288cbd082189b5df` |
| `tests/test_water_reference.py` | `0d074260343de0a1f6e1afe35be60fc6809d08e5` | `facbc4934f99b4995a7ded390e45b017afecc664df173a0981dc1d1f6eeed70d` |
| `research/cycles/2026-09-10-water-reference-output.json` | `0beabb26ad63fc435d2d1ef1edea1a30e2ea2f6b` | `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6` |

Cycle 37 recorded five predecessor hashes. This run recomputed them from local bytes: **5/5 exact**.

| Predecessor | SHA-256 |
|---|---|
| theorist | `462da5cf1c6f7cec9ddc74b984f8589e35c16cd7f4c14450638de7e5f6bcf5be` |
| computational scientist | `9e3478069cc08b3490e6ae3be11fa7c5ae0c66acb38e14a29d77f9dc4f6ab4a2` |
| experimentalist | `8349ecc66b4d5aa92d79cef789eb2f79d5dd7337b15edbbebe9e8aab47d00ed8` |
| literature reviewer | `0f9a5ca6c2d41ae5fcb6000695c1ad3d166af1d42f19178141a41706797a0a92` |
| skeptic/red team | `7e64b9b683116cf6e9eddf03ba86b948106c0ca1b1d57141f9384f458b24624b` |

The unchanged negative fixture hash is `d90f58e517a7cf4c9725d4d828e2fc21653780ad1271a03a04967da08335ff9a`.

## Reproducibility replay

Commands were run from the recorded workspace without modifying fixtures:

1. `python -m unittest tests.test_water_reference -v` from `Project-Om/` — return code `0`; **13/13 PASS** in the retained first transcript (`0.089 s`). The focused byte-capture invocation also returned `0`; its raw stderr was 2,249 bytes, SHA-256 `d667480ba129f3f036ee3476c6be2a6c23da9afea499e298d765942af9230f03`.
2. `python -m src.simulation.water_reference` from `Project-Om/` — return code `0`; stdout 7,424 bytes, SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`; byte-identical to the golden file.
3. `PYTHONPATH=Project-Om python cycle13/pna_negative_attacks.py` from the workspace root — return code `0`; stdout 6,401 bytes, SHA-256 `f2d0c9ada3a8fa139b9aa75d5a00e093fe1c8ac9129d2364f56c2d3ed23f86db`; stderr empty.
4. An independent Decimal/entity-count calculation was executed without importing the evaluator. Output SHA-256: `3af8ef4bf06024bc155a76d3863ec17523f7813cca4e5ea7cf95f63decb65ec6`.

Attack outcomes:

| Contract boundary | Accepted | Rejected | Errors | Required disposition |
|---|---:|---:|---:|---|
| Generic Brahma/evidence | 12 | 0 | 0 | All 12 are unsafe fail-open acceptances |
| Strict water reference | 0 | 12 | 0 | All 12 required rejections reproduced |

The full repository suite was not rerun because this role changed no code and the focused acceptance controls were sufficient. The last recorded required gate remains `79/80`, blocked by missing `fastapi`; it is not represented as green.

## Independent atom inventory and claim classification

Boundary: one stipulated mole of H2O at `298.15 K` and `1 bar`, with existing `1 mol H2` plus `0.5 mol O2`; neutral H2, O2 and H2O; no physical device; no claimed conversion/yield.

| Quantity | Result | Classification |
|---|---:|---|
| H atom amount, input/output | `2 mol / 2 mol` | exact derived stoichiometric arithmetic |
| O atom amount, input/output | `1 mol / 1 mol` | exact derived stoichiometric arithmetic |
| H/O residual | `0 mol / 0 mol` | exact derived element balance |
| Formula entities | `6.02214076e23` | exact SI-defined count conditional on declared 1 mol |
| H atom entities | `1.204428152e24` | derived exact count |
| O atom entities | `6.02214076e23` | derived exact count |
| Total nuclei | `1.806642228e24` | derived exact count, isotope independent |
| Total protons | `6.022140760e24` | derived from evaluated `Z` values |
| Electrons if all species are neutral | `6.022140760e24` | conditional derived count, not a charge-density measurement |
| Neutrons / nuclides / isotopologues | `null / UNRESOLVED` | not measured; not evaluable |

Data classes are kept separate:

- **Measured this run:** none. No sample or device existed.
- **Evaluated authoritative data:** CIAAW H `Z=1`, O `Z=8`, normal-material atomic-weight and isotopic-composition intervals; NIST nuclide relative masses.
- **Defined:** SI Avogadro constant exactly `6.02214076e23 mol^-1`.
- **Derived/model output:** stoichiometric balances and entity/proton/electron counts above; water thermochemical ledger output.
- **Software behavior:** 13 tests, CLI/golden replay, and 24 negative cases. Software PASS is not experimental validation.

## Fresh source challenge — accessed 2026-09-11

- `SRC:PNA:RECOVERY:C38:CIAAW-SAW-2024` — CIAAW currently lists H (`Z=1`) `[1.00784,1.00811]` and O (`Z=8`) `[15.99903,15.99977]`, dimensionless, for normal materials. Grade `A2`, authoritative evaluated table. It explicitly warns that modified compositions can deviate; therefore these intervals cannot identify this benchmark's sample.
- `SRC:PNA:RECOVERY:C38:CIAAW-ISO-2024` — representative mol/mol ranges: H-1 `[0.99972,0.99999]`, H-2 `[0.00001,0.00028]`, O-16 `[0.99738,0.99776]`, O-17 `[0.000367,0.000400]`, O-18 `[0.00187,0.00222]`. Grade `A2`; population reference, not sample measurement.
- `SRC:PNA:RECOVERY:C38:NIST-H` and `:NIST-O` — authoritative evaluated relative atomic masses were live-retrieved for H-1/H-2/H-3 and O-16/O-17/O-18. Grade `A2`; these distinguish nuclide-specific relative masses from a conventional formula mass but do not assign a sample.
- `SRC:PNA:RECOVERY:C38:BIPM-MOLE` — exact SI entity count per mole. Grade `A0`; definition only.
- `SRC:PNA:RECOVERY:C38:IUPAC-PERIODIC` — IUPAC edition/provenance page links the CIAAW work and the peer-reviewed technical report DOI `10.1515/pac-2019-0603`. Grade `A1`; standard context only.
- Direct IUPAC Gold Book page/plain retrieval failed (`internal error` / HTTP `403`), so those pages were not counted as fresh evidence. This failure is preserved rather than silently promoted.

Live source body hashes were not exposed by the retrieval interface and remain unknown. URLs, access date, quantities, units, evidence grades and boundaries are recorded in `source_checks.json`.

## Minimum fail-closed identity contract

For the first benchmark, a reusable typed contract must carry and cross-check:

1. `element_symbol`, `element_name`, integer `atomic_number_Z`, and positive integer multiplicity per formula entity. For water: H/hydrogen/`1`/`2`; O/oxygen/`8`/`1`.
2. `isotope_status = UNRESOLVED`. While unresolved: `mass_number_A`, `neutron_number_N`, `nuclide_symbol`, `nuclear_state`, `isomer_index`, nuclide-relative mass, isotope fractions, isotopologue and sample provenance must be `null`, never inferred.
3. Formula/species identity and phase: H2(g), O2(g), H2O(l), with stable species IDs and exact rational coefficients.
4. Integer whole-species `net_charge_e`; if electron count is asserted, recompute it from `sum(Z × multiplicity) - net_charge_e`. Electronic and nuclear states remain separate.
5. `process_class = CHEMICAL_REARRANGEMENT`, `feedstock_basis = EXISTING_H2_AND_O2`, `matter_creation_claim = false`, `nuclear_transformation_claim = false`, and no nuclear equation/Q-value/radiation product.
6. Separate receipts: `element_balance = PASS`; `charge_balance` only after typed validation; `nuclide_balance = NOT_EVALUATED` while unresolved. `NOT_EVALUATED` must never coerce to `PASS`.
7. Stable claim/source/run IDs, canonical source identity, immutable retrieved-byte hash or explicit unavailable state, source edition/access date, uncertainty and boundary metadata. Evidence grade must be validator-derived, never caller-promoted.

## Stable ledgers and independent dissent

Assumptions:

- `ASM:PNA:RECOVERY:C38:CHEMICAL-SCOPE:v1` — only the declared analytical chemical rearrangement using existing H2/O2 is in scope.
- `ASM:PNA:RECOVERY:C38:UNRESOLVED:v1` — no sample-linked calibrated isotope evidence exists.
- `ASM:PNA:RECOVERY:C38:NEUTRAL:v1` — electron counts are conditional on explicit neutral-species declarations.
- `ASM:PNA:RECOVERY:C38:ENTITY-COUNT:v1` — mole/entity arithmetic uses the exact SI Avogadro constant and describes specified entities, not observed production.

Contradictions:

- `CTR:PNA:RECOVERY:C38:STRICT-VS-GENERIC:v1` — **OPEN:** strict water rejects 12/12 PNA mutations while generic Brahma/evidence accepts 12/12 invalid identities/provenance/promotions.
- `CTR:PNA:RECOVERY:C38:ELEMENT-VS-NUCLIDE:v1` — **OPEN:** element balance passes; nuclide balance is unevaluable while isotopes are unresolved.
- `CTR:PNA:RECOVERY:C38:WEIGHT-VS-SAMPLE:v1` — **RESOLVED BY SCOPE:** CIAAW/NIST population/evaluated values and conventional molar mass cannot be promoted to sample isotope identity.
- `CTR:PNA:RECOVERY:C38:CHEMISTRY-VS-CREATION:v1` — **RESOLVED BY WORDING/BOUNDARY:** use “formation by rearrangement of existing feedstock,” never “matter creation.”

Unknowns:

- `UNK:PNA:RECOVERY:C38:SAMPLE:v1` — sample/lot/origin/custody, purity and physical existence.
- `UNK:PNA:RECOVERY:C38:ISOTOPES:v1` — H/O isotope fractions, isotopologue distribution, tritium status, covariance and detection limits.
- `UNK:PNA:RECOVERY:C38:NUCLEAR-STATE:v1` — mass numbers, neutron inventory, nuclear ground/metastable states and nuclide balance.
- `UNK:PNA:RECOVERY:C38:SOURCE-BYTES:v1` — immutable body hashes for live authoritative sources.
- `UNK:PNA:RECOVERY:C38:PRODUCTION:v1` — conversion, yield, rate, device energy, upstream resources/emissions and practical feasibility; all remain unmeasured/null.

Dissent: Reproducing exact software bytes does not establish source independence, sample isotope identity, physical conversion, absence of every possible unobserved nuclear process, or practical creation. A closed special-case whitelist is not a reusable typed PNA contract.

Falsification conditions:

- `FAL:PNA:RECOVERY:C38:WATER:v1` — invalidate narrow fail-closed status if any unchanged `PNA-ATK-W01..W12` is accepted or errors on the authenticated head.
- `FAL:PNA:RECOVERY:C38:GENERIC:v1` — clear the generic blocker only if all `PNA-ATK-G01..G12` reject at the public validation boundary while valid controls pass.
- `FAL:PNA:RECOVERY:C38:ISOTOPE-LEAK:v1` — reject any `A`, `N`, nuclide, neutron, isotopologue or sample-fraction assertion while status/provenance is unresolved.
- `FAL:PNA:RECOVERY:C38:PROCESS-COLLISION:v1` — reject chemical-mode acceptance if any `Z`, `A` or nuclear state changes, or a nuclear equation/Q-value/radiation product appears without a separate reviewed nuclear process.
- `FAL:PNA:RECOVERY:C38:PROVENANCE:v1` — reject promotion when source/run binding, canonical identity, content hash or explicit-unavailable state is absent or inconsistent.
- `FAL:PNA:RECOVERY:C38:FREEZE:v1` — freeze remains rejected if any required attack is fail-open, typed contracts are absent, or the required repository/CI gate is not green at the exact candidate head.

## Gates

- **Vishnu:** `REJECT_CONTRACT_FREEZE`. Narrow water replay passes, but 12/12 generic semantic attacks fail open; typed atomic/nuclide/charge/process validation is absent; source bytes are unbound; and the last full gate is not green.
- **Mahesh:** `ALLOW_DIGITAL_ANALYTICAL_ONLY`. No physical gas handling, reaction, isotope separation/assay, radioactive material, irradiation, transmutation, device actuation or practical-production claim is authorized.
- **Phase 1:** `IN_PROGRESS`. This completed recovery role can unblock constrained PNA synthesis, but it does not promote scientific acceptance, phase completion, merge or physical progression.

Highest-value next work: PNA synthesis should preserve this adverse generic result and specify the typed fail-closed contract. Implementation belongs on a separate review branch with regression tests for all stable PNA attacks, affected/full green gates and independent review before any freeze.
