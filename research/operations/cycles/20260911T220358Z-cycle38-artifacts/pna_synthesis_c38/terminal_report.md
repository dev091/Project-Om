# Particle/Nuclear/Atomic synthesizer — terminal role report

## Role and lifecycle

- Status: `completed` as one bounded synthesis role; **scientific acceptance and contract freeze remain rejected**.
- Cycle ID: `20260911T220358Z`
- Task ID: `phase1-initial/particle_nuclear_atomic::synthesizer`
- Logical agent ID: `particle_nuclear_atomic::synthesizer`
- Team / role: `particle_nuclear_atomic` / `synthesizer`
- Exact question: “Specify elemental, isotope and atomic identity fields required for the first water benchmark without implying nuclear transformation.”
- Actual execution reference: `/root/pna_synthesis_c38`
- Run ID: `20260911T220358Z-pna-synthesis`
- Started: `2026-09-11T22:16:11.402Z`
- Runtime: ChatGPT task-scoped collaboration agent; read-only scientific synthesis plus local JSON validation.
- Ownership observed: this role wrote only `cycle38/pna_synthesis_c38/`. It did not modify Project Om source, tests, git state, branches, PRs, remotes, prior artifacts, physical systems, credentials, paid services or external parties.

The historical initial reproducibility run remains terminal `failed`: `phase1-initial/particle_nuclear_atomic::reproducibility_reviewer`, run `20260910T2258Z-pna-repro`, execution reference `/root/pna_repro_cycle14`, interrupted before a report returned. Cycle 37 preserved that failure, and the successful Cycle 38 recovery used a new task/run identity. This synthesis consumes the recovery; it does not rewrite or relabel the failed run.

## Synthesis decision

The first water benchmark is supportable only as a closed, digital **chemical-rearrangement analytical ledger**:

```text
existing 1 mol H2(g) + 0.5 mol O2(g) -> stipulated 1 mol H2O(l)
reference state: 298.15 K, 1 bar
physical sample/device/execution: none
```

At the element level, one H2O formula entity contains H/hydrogen/`Z=1` with multiplicity `2` and O/oxygen/`Z=8` with multiplicity `1`. If the whole species is explicitly declared neutral, its total nuclear charge is `+10 e`, its electron count is `10`, and its net charge is `0 e`. At the one-mole declared endpoint, exact stoichiometric arithmetic gives `2 mol-atoms` H and `1 mol-atoms` O on each side, zero element residual, `1.806642228e24` nuclei and `6.022140760e24` protons; the conditional neutral-species electron total is `6.022140760e24`. These are evaluated/defined identities plus derived arithmetic, not measurements.

No physical sample, isotope assay, sample provenance, calibrated ratio/fraction, uncertainty/covariance, mass number, nuclear state or nuclide ledger exists. Therefore isotope status remains `UNRESOLVED`; `A`, `N`, nuclide symbol/state, isotopologue, isotope fractions and neutron inventory remain `null`; nuclide conservation remains `NOT_EVALUATED`. Neither dominant normal-material abundance nor the conventional `18.0153 g/mol` H2O formula mass may silently select H2-16O or any other isotopologue.

The chemistry/nuclear boundary is explicit: `process_class=CHEMICAL_REARRANGEMENT`, `feedstock_basis=EXISTING_H2_AND_O2`, `matter_creation_claim=false`, `nuclear_transformation_claim=false`, and nuclear equation, Q-value and radiation products are null/empty. The digital artifact contains no asserted change in `Z`, `A` or nuclear state. That is an artifact-scope statement, not a measurement proving that every possible unobserved physical process is absent.

The narrow fixture reproduced fail-closed behavior against 12/12 water mutations. The reusable generic Brahma/evidence boundary reproduced the opposite: **12/12 invalid atomic, nuclide, process or provenance attacks were accepted**. A special-case whitelist is therefore not a reusable PNA identity contract. The candidate in `pna_contract_candidate.json` is a typed specification only; it is not implemented, accepted, frozen or merged.

## Provenance authentication and dependency integrity

The lifecycle orchestrator supplied authenticated commit receipts for the private repository. Direct anonymous retrieval is not available for this private repository, so this role binds to those receipts and to content hashes rather than claiming a second unauthenticated GitHub verification.

| Context | Exact commit | Binding in this run |
|---|---|---|
| Main source context | `9a6265a503dcaf2e56298927355859e9e8aa6b9c` | Pinned authenticated lifecycle receipt; consistent with Cycle 37/38 evidence |
| Draft/review head | `7ff36f13825f40adbd424b4e1eaa691b32e1b982` | Pinned authenticated lifecycle receipt; recovery matched four local water blobs to this head |
| Operations head before synthesis start | `86e9d8d3e2a50b06202df3803b224e8c87280e36` | Pinned authenticated lifecycle receipt |
| Operations lifecycle start | `2fb8f7738302d3da5e27428d1d2b3c9bcdb86361` | Pinned authenticated receipt for this exact run/task/execution reference |
| Cycle 38 recovery artifact commit | `50bca9760e5c99720fa90ea163a30dd90b247a64` | Pinned authenticated lifecycle receipt; recovery output independently hashed below |

Five scientific predecessor reports were recomputed from local bytes and match the hashes recorded by Cycle 37 and the Cycle 38 recovery: **5/5 PASS**.

| Role | SHA-256 |
|---|---|
| theorist | `462da5cf1c6f7cec9ddc74b984f8589e35c16cd7f4c14450638de7e5f6bcf5be` |
| computational scientist | `9e3478069cc08b3490e6ae3be11fa7c5ae0c66acb38e14a29d77f9dc4f6ab4a2` |
| experimentalist | `8349ecc66b4d5aa92d79cef789eb2f79d5dd7337b15edbbebe9e8aab47d00ed8` |
| literature reviewer | `0f9a5ca6c2d41ae5fcb6000695c1ad3d166af1d42f19178141a41706797a0a92` |
| skeptic/red team | `7e64b9b683116cf6e9eddf03ba86b948106c0ca1b1d57141f9384f458b24624b` |

The recovered reproducibility package was also recomputed from local bytes:

| Recovery artifact | SHA-256 |
|---|---|
| terminal report | `e74c015c363b33253314c469ffe45bca13f6f5727f842163abab19274e874b3a` |
| run manifest | `cd9fd868c53cd843c4b18b16ef1a4fd89c184cfd6af2e1bdb6bfb3a8bab4cb9b` |
| source checks | `f2d43c0c6ed30afa6e1ee1cf08a577d5a14ae6a03ad07625c36b8f2ba641f970` |
| independent atom inventory | `3af8ef4bf06024bc155a76d3863ec17523f7813cca4e5ea7cf95f63decb65ec6` |
| PNA negative attacks | `f2d0c9ada3a8fa139b9aa75d5a00e093fe1c8ac9129d2364f56c2d3ed23f86db` |
| focused test transcript | `713135407d77f87f35cf4724cf8de7ea7883b6cc6882fb4e4f987847af035540` |

Cycle 38 recovery authenticated four water artifacts against the draft head by Git blob identity, reproduced `13/13` focused tests, reproduced the water CLI byte-for-byte against the golden output, and preserved all 24 attack outcomes. This synthesizer did not duplicate those unchanged tests. The last recorded full repository gate remains `79/80`, blocked by missing `fastapi`; it is not green.

## Evidence and claim ledger

Authoritative sources were live rechecked on `2026-09-11` by the recovery role and re-opened for this synthesis where public access succeeded. Retrieved body hashes were not exposed; that limitation remains explicit. Private repository commits returned anonymous `404` and were not misrepresented as publicly reauthenticated.

| Source ID | URL / direct support | Modality and grade | Boundary |
|---|---|---|---|
| `SRC:PNA:RECOVERY:C38:CIAAW-SAW-2024` | https://ciaaw.org/atomic-weights.htm — H `Z=1`, standard atomic-weight interval `[1.00784,1.00811]`; O `Z=8`, `[15.99903,15.99977]`, dimensionless | authoritative evaluated table, `A2` | Applies to normal materials; not a sample assay, nuclide mass or isotopologue assignment |
| `SRC:PNA:RECOVERY:C38:CIAAW-ISO-2024` | https://ciaaw.org/isotopic-abundances.htm — H-1 `[0.99972,0.99999]`, H-2 `[0.00001,0.00028]`, O-16 `[0.99738,0.99776]`, O-17 `[0.000367,0.000400]`, O-18 `[0.00187,0.00222]`, mol/mol | authoritative evaluated table, `A2` | Representative normal-material ranges only; not Project Om sample fractions and not evidence excluding tritium from an arbitrary sample |
| `SRC:PNA:RECOVERY:C38:NIST-H` | https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ele=H — evaluated H-1/H-2/H-3 relative masses | authoritative evaluated database, `A2` | Nuclide reference data; no benchmark sample assignment |
| `SRC:PNA:RECOVERY:C38:NIST-O` | https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ele=O — evaluated O-16/O-17/O-18 relative masses | authoritative evaluated database, `A2` | Same limitation |
| `SRC:PNA:RECOVERY:C38:BIPM-MOLE` | https://www.bipm.org/en/si-base-units/mole — exact `N_A=6.02214076e23 mol^-1` | defining SI standard, `A0` | Defines entity count only; does not establish physical yield or isotope composition |
| `SRC:PNA:RECOVERY:C38:IUPAC-PERIODIC` | https://iupac.org/what-we-do/periodic-table-of-elements/ — CIAAW/IUPAC edition context and technical-report pointer | authoritative standard context, `A1` | Provenance context only |
| `SRC-WAT-001` | https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2 — evaluated `-285.830 ± 0.040 kJ/mol` H2O(l) formation enthalpy and conventional `18.0153 g/mol` mass | evaluated thermochemical reference | Not measured in this run; not device energy, exact isotope mass or sample evidence |
| `SRC-WAT-007` | https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf — Rossini 1931 primary calorimetry supports sign, liquid phase and about `285.9 kJ/mol` scale | historical primary experimental report, `A1` | `25 °C`, `1 atm`; not exact support for the current `1 bar` ledger, isotope identity or new execution |

Material synthesis claims:

- `CLM:PNA:SYN:C38:ELEMENT:v1` — The authenticated water formulas and declared stoichiometry have H and O element residuals exactly `0 mol-atoms`. **Grade:** derived analytical/software result; high confidence only for authenticated inputs. Sources: draft-head artifact; `SRC:PNA:RECOVERY:C38:CIAAW-SAW-2024`.
- `CLM:PNA:SYN:C38:IDENTITY:v1` — H is H/hydrogen/`Z=1`; O is O/oxygen/`Z=8`; one H2O entity has multiplicities H×2, O×1. **Grade:** evaluated identity plus formula parsing; high confidence. Source: `SRC:PNA:RECOVERY:C38:CIAAW-SAW-2024` and authenticated manifest.
- `CLM:PNA:SYN:C38:CHARGE:v1` — Conditional on an explicit neutral whole-species declaration, H2O has nuclear charge `+10 e`, 10 electrons and net charge `0 e`. **Grade:** exact derived/model arithmetic, not measurement. Same sources.
- `CLM:PNA:SYN:C38:ISOTOPE:v1` — The reviewed evidence contains no sample-linked calibrated isotope measurement; isotope/nuclide/isotopologue identity therefore remains `UNRESOLVED`. **Grade:** demonstrated artifact absence plus conservative fail-closed inference; high confidence for this evidence package.
- `CLM:PNA:SYN:C38:PROCESS:v1` — The benchmark specifies a chemical rearrangement of existing H2/O2 and no nuclear equation, Q-value, radiation product or declared `Z/A/state` change. **Grade:** demonstrated artifact scope, not an observation of a real process.
- `CLM:PNA:SYN:C38:CONTRACT:v1` — The reusable generic validation boundary is unsafe for PNA promotion because it reproduced 12/12 fail-open invalid acceptances, despite 12/12 fail-closed rejections by the strict fixture. **Grade:** reproduced software behavior on the pinned review context; not a physical/scientific measurement.
- `CLM:PNA:SYN:C38:RESOURCES:v1` — Physical yield, rate, purity, electricity, device energy, upstream/feedstock energy, equipment, consumables and emissions are unmeasured and remain `null`. **Grade:** evidence-state statement; no feasibility inference.

## Minimum typed fail-closed PNA contract

The machine-readable candidate is `pna_contract_candidate.json`. Its minimum records and invariants are:

1. **Element identity:** canonical symbol, canonical name, integer `Z`, positive multiplicity and source IDs. Reject symbol/name/`Z` mismatch and formula/inventory mismatch with zero tolerance.
2. **Species and charge:** stable species ID, formula, phase, role, exact rational coefficient, amount/unit, integer net charge and nested element inventory. Recompute nuclear charge as `sum(Z × multiplicity)` and electron count as that sum minus integer net charge. Formal charge, oxidation state and partial-charge models cannot satisfy whole-species charge conservation.
3. **Isotope/nuclide state machine:** closed status enum `UNRESOLVED | REFERENCE_RANGE_ONLY | SAMPLE_MEASURED | MODELED`. `UNRESOLVED` null-locks `A`, `N`, nuclide/state/isomer, relative mass, fractions/ratios, fractionation model, isotopologue, neutron inventory and input/output nuclide ledgers. A future measured state requires sample/custody, method/instrument/calibration/reference-material, raw-data hash, units, uncertainty/coverage/covariance and a preregistered decision rule. Resolved nuclides require integer `A>=Z`, `N=A-Z` and consistent nuclear state.
4. **Process class:** closed enum separating chemical rearrangement from nuclear/particle processes. Chemical mode hard-rejects any `Z`, `A` or nuclear-state change or any populated nuclear equation/Q-value/radiation product. Unknown boundary inventory cannot pass as conserved.
5. **Separated receipts:** element balance, whole-species charge balance, isotope identity, nuclide balance, process class, source provenance and physical scope are reported independently. `NOT_EVALUATED` must never coerce to `PASS`.
6. **Evidence and promotion:** canonical source identity, publisher/title/edition/access date, retrieved-byte hash or explicit unavailable state, evidence modality/grade, claim-source-run-artifact binding, assumptions and falsifiers are mandatory. URL aliases cannot count as independent sources; caller-provided `DEMONSTRATED` labels cannot bypass semantic/domain validation.

The proposed water instance deliberately retains `isotope_status=UNRESOLVED`, `nuclide_balance=NOT_EVALUATED`, `nuclear_transformation_claim=false`, and every physical/resource field not actually measured as `null`. It labels the evaluated reaction enthalpy separately from device/upstream energy. It is a specification awaiting implementation and review.

## Stable assumptions, contradictions, unknowns, dissent and falsifiers

Assumptions:

- `ASM:PNA:SYN:C38:CHEMICAL-SCOPE:v1` — only the declared digital chemical-rearrangement ledger using existing H2/O2 is in scope.
- `ASM:PNA:SYN:C38:AUTHENTICATED-BYTES:v1` — synthesis conclusions apply only to the pinned heads and predecessor/recovery bytes listed above.
- `ASM:PNA:SYN:C38:NEUTRAL:v1` — electron counts are conditional on explicit integer neutral-species declarations, not measured electronic structure.
- `ASM:PNA:SYN:C38:UNRESOLVED:v1` — absent sample-linked calibrated evidence, every isotope/nuclide/isotopologue field remains unresolved/null.
- `ASM:PNA:SYN:C38:ENDPOINT:v1` — one mole of water is a stipulated analytical endpoint, not predicted or measured conversion, yield or rate.
- `ASM:PNA:SYN:C38:MASS:v1` — stored molar masses are rounded conventional chemical values, not exact isotopologue/nuclear masses.

Contradictions:

- `CTR:PNA:SYN:C38:STRICT-VS-GENERIC:v1` — **OPEN, freeze-blocking:** strict water rejects 12/12 invalid mutations; generic Brahma/evidence accepts 12/12 invalid PNA cases.
- `CTR:PNA:SYN:C38:ELEMENT-VS-NUCLIDE:v1` — **OPEN:** element balance passes while nuclide balance is `NOT_EVALUATED`; neither result may overwrite the other.
- `CTR:PNA:SYN:C38:REFERENCE-VS-SAMPLE:v1` — **RESOLVED BY SCOPE:** CIAAW/NIST population/evaluated values are reference context only and cannot resolve a sample.
- `CTR:PNA:SYN:C38:CHEMISTRY-VS-CREATION:v1` — **RESOLVED BY BOUNDARY/WORDING:** “formation by rearrangement of existing feedstock” is permitted; matter-creation language is not.
- `CTR:PNA:SYN:C38:ENTHALPY-VS-DEVICE:v1` — **RESOLVED BY SEPARATION:** `-285.830 kJ/mol` is an evaluated reaction-state quantity, not minimum electricity, upstream energy, recoverable work or device performance.

Unknowns:

- `UNK:PNA:SYN:C38:SAMPLE:v1` — whether any physical sample exists; lot, origin, custody, purity and phase history.
- `UNK:PNA:SYN:C38:ISOTOPES:v1` — H/O isotope ratios/fractions, isotopologues, tritium status, fractionation, uncertainty and covariance.
- `UNK:PNA:SYN:C38:NUCLEAR:v1` — `A`, `N`, neutron inventory, nuclear state and nuclide-level conservation.
- `UNK:PNA:SYN:C38:SOURCE-BYTES:v1` — immutable body hashes for current scientific web sources; URLs/access dates exist, content bytes were unavailable.
- `UNK:PNA:SYN:C38:PHYSICAL:v1` — conversion, yield, rate, purity, device/feedstock/upstream energy, equipment, consumables and emissions.
- `UNK:PNA:SYN:C38:IMPLEMENTATION:v1` — behavior of the proposed typed validator because no implementation exists.

Dissent:

- `DISS:PNA:SYN:C38:WHITELIST:v1` — Exact-field whitelisting is valuable for one fixture but is not evidence that arbitrary atomic/nuclear claims are safely validated.
- `DISS:PNA:SYN:C38:DOMINANT-ISOTOPE:v1` — Normal-material prevalence cannot assign H2-16O to an unspecified molecule/sample or exclude minor/radioactive constituents from an arbitrary sample.
- `DISS:PNA:SYN:C38:SOFTWARE-VS-SCIENCE:v1` — Byte-identical replay and green focused tests cannot establish experimental independence, source independence, physical conversion, nuclear nonoccurrence, practical creation or engineering feasibility.

Falsification conditions:

- `FAL:PNA:SYN:C38:ELEMENT:v1` — invalidate the element receipt if independent exact parsing of authenticated inputs yields a nonzero H or O residual.
- `FAL:PNA:SYN:C38:ISOTOPE-LEAK:v1` — reject any candidate/run that populates `A`, `N`, nuclide, isotopologue, fraction or neutron fields while status/evidence is unresolved.
- `FAL:PNA:SYN:C38:CHARGE:v1` — reject if symbol/`Z`/multiplicity/charge/electron counts disagree or the closed-boundary charge residual is nonzero.
- `FAL:PNA:SYN:C38:PROCESS:v1` — reject chemical-mode acceptance if any `Z`, `A` or nuclear-state change or nuclear equation/Q-value/radiation product appears.
- `FAL:PNA:SYN:C38:GENERIC:v1` — the generic blocker clears only when `PNA-ATK-G01..G12` all reject at the public boundary and valid typed controls pass at the same exact head.
- `FAL:PNA:SYN:C38:PROVENANCE:v1` — reject promotion if source/run/artifact binding, canonical identity, content hash or explicit hash-unavailable state is absent or inconsistent.
- `FAL:PNA:SYN:C38:PHYSICAL:v1` — reject any claim of physical production or feasibility unless independently measured conversion/yield/resource/energy evidence with uncertainty and full boundary accounting is supplied.
- `FAL:PNA:SYN:C38:FREEZE:v1` — freeze remains rejected while typed implementation is absent, any required semantic attack fails open, required CI is not green, contradiction review is open, or exact-head skeptic/reproducibility approval is absent.

## Gates

- **Vishnu:** `REJECT_CONTRACT_FREEZE`. The candidate is unimplemented; generic semantics remain 12/12 fail-open; current scientific source bodies are not content-addressed; the latest full repository gate is 79/80 rather than green; and no independent review exists at a future implementation head.
- **Mahesh:** `ALLOW_DIGITAL_ANALYTICAL_ONLY`. No gas handling, ignition, isotope enrichment/separation/assay, radioactive material, irradiation, transmutation, radiation generation, device actuation, human procedure or production claim is authorized.
- **Phase 1:** `IN_PROGRESS`. Completion of this logical role does not satisfy the explicit phase exit gates.
- **PNA team initial role set:** all eight logical roles are now terminal when this role result is recorded, but terminality is not consensus or scientific acceptance.

## Prioritized implementation and regression backlog

1. **P0 — typed PNA records and semantic validator:** implement versioned element, species/charge, isotope-state, nuclide/sample, process and separated-receipt types on a separate review branch. Reject generic-property shadowing and null/unknown coercion.
2. **P0 — stable adversarial regressions:** commit `PNA-ATK-G01..G12`, `PNA-ATK-W01..W12`, Cycle 12 `PNA-BRAHMA-NEG-*`, and experimental `EXP-PNA-NEG-001..005`; add valid unresolved-water controls. Require explicit expected disposition and zero unexpected errors.
3. **P0 — promotion/provenance binding:** canonicalize source identities and aliases; require immutable artifact/run binding and retrieved-byte hash or explicit unavailable state; make evidence grades validator-derived.
4. **P1 — exact inventory receipts:** independently parse formulas; validate symbol/name/`Z`, integer/rational stoichiometry, whole-species charge and zero-tolerance element residuals; preserve nuclide `NOT_EVALUATED` under unresolved isotopes.
5. **P1 — source manifest hardening:** pin CIAAW/NIST/BIPM editions or snapshots where permitted, store retrieval status/hash, and preserve failed retrievals. Reference ranges must remain typed separately from sample measurements.
6. **P1 — affected/full gates:** run focused PNA/water/evidence tests, full repository tests and CI at the exact candidate head. Resolve the `fastapi` environment/import blocker without weakening the gate.
7. **P1 — independent challenge:** after implementation, obtain task-scoped skeptic and reproducibility receipts at the same exact head, including byte replay, semantic attacks and contradiction review. Only then reconsider Vishnu; Mahesh remains a separate physical-scope decision.
8. **P2 — measured-sample extension only if separately authorized:** define, but do not execute here, a calibrated isotope-assay evidence interface with sample/custody, method, raw-data hash, uncertainty/covariance and preregistered decision rules. No enrichment, radioactive-material or device procedure follows from this software contract.

No result in this report demonstrates nuclear transformation, matter creation, a physical experiment, a working device or practical water production.
