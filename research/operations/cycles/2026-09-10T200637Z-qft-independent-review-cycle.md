# Cycle 11 — QFT independent literature, skeptic and reproducibility review

- Cycle ID: `2026-09-10T200637Z-qft-independent-review-cycle`
- Started: `2026-09-10T20:06:37Z`
- Synthesized: `2026-09-10T20:13:51Z`
- Scope: bounded read-only source review, adversarial software probes and analytical reproduction; no physical execution
- Main base: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Operations start: `4d86754d402d8a74ab40b268d03b64e34a25f6dc`
- Lifecycle-start commit: `96ca9749834c1d96ba5a9992e22a38eb29eff29c`
- Draft PR #1 head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- Exact-head CI: run `34507636029`, completed/success
- Code changes: none; PR remains draft and main remains untouched

## Fresh reconciliation

| Input | Ref | Git blob |
|---|---|---|
| `research/SIX-MONTH-EXECUTION-PLAN.md` | main | `7e167ace4db01204fe509c30a4baa36e38fe3f67` |
| `validation/phase1-status.md` | main | `fbfc86a584516c73e4651127fc6fae650c4a107e` |
| `agents/council.yaml` | main | `d3876af122f5aebcc57fa1b7bf1500c58f3a27a8` |
| `skills/research-council/SKILL.md` | main | `a21d362b720a01311fe179d68e4fab57f81f2873` |
| `research/operations/README.md` | main | `f8ba29947361f087cc5e63eb625c1c6b97ceaa3a` |
| `research/operations/team-backlog.json` | operations | `c5355c058b50aeb3696fd3ad6d59214516341025` |
| prior Cycle 10 artifact | operations | `87b82196fb583650084c16905cbeb8df1f9a7576` |
| starting execution state | operations | `1534a63a2bacb0a5f220b6cceb3c233af999b022` |

Starting state was 30 completed, 74 queued, 0 running and 0 failed. All teams had prior coverage. The next three entries in stable oldest queue order were the QFT literature, skeptic and reproducibility roles; no concrete dependency was recorded.

## Actual executions

| Task | Runtime | Run ID | Returned output SHA-256 |
|---|---|---|---|
| `phase1-initial/quantum_foundations_qft::literature_reviewer` | `/root/qft_literature_cycle11` | `20260910T2004Z-qft-literature` | `d87e78642f882a97187aae7eba271908c87b47a0ecdf560d3389e5b413c2f17d` |
| `phase1-initial/quantum_foundations_qft::skeptic_red_team` | `/root/qft_skeptic_cycle11` | `20260910T2004Z-qft-skeptic` | `c7513569fce1f7e9c3a3ec9e14357ad9d95fb7e163c8be4a2c16cb84c8e1306a` |
| `phase1-initial/quantum_foundations_qft::reproducibility_reviewer` | `/root/qft_repro_cycle11` | `20260910T2004Z-qft-repro` | `c645785c4a1842ddcbe01b9f3c08fd55534194ce785a9998a76f8cabc6aae1ed` |

Each runtime received its exact team_id, role, question, source context, exclusive report ownership and acceptance criteria. Only these returned outputs are counted.

## Council synthesis

1. **Reproducibility:** ten material local files matched immutable PR-head Git blobs. Compile passed, the targeted suite passed **26/26**, the full repository suite passed **82/82**, and existing CI remained completed/success at the exact head. Two water replays were byte-identical with stdout SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`; the manifest binding was `6ff6a7af3ad3e07c394ba25b7cfb6d2fd63ba2db4ac13a545b3d3dfcddc65d65`. Independent atom, charge, entity, enthalpy and `Delta H/c^2` calculations reproduced with no discrepancy beyond displayed rounding.
2. **Literature:** Cycle 10's key scientific boundaries are supported when explicitly scoped. PDG 2026 supersedes PDG 2024 for current quantitative statements. Different PDG editions, landing pages, mirrors, DOI pages and pdgLive are aliases/versions of related work and must not be counted as independent evidence. NIST evaluated data, historical Rossini calorimetry, CIAAW tables, SI definitions, established theory and local modeled arithmetic remain distinct evidence classes.
3. **Adversarial result:** all **20/20** new public-contract attacks were accepted fail-open; 0 were rejected. The gaps cover missing feedstock/entity balance, unknown/nuclear process class with unresolved isotopes, nonzero or mixed-unit conservation residuals, omitted open-system flux, enthalpy relabeled as device energy, NaN/Infinity, invalid quantum states, unsupported particle/symmetry promotion, placeholder provenance, truthy non-boolean physics gates, malformed fingerprints and a Mahesh scope conflict.
4. Existing **82/82 PASS** and the new **20/20 fail-open acceptances** are not contradictory: the current tests do not assert the missing semantics. Green CI proves the tested software behavior, not scientific contract completeness.
5. **Vishnu: REJECT/BLOCK Phase 1 contract freeze.** The actual verifier remains a failing scaffold, and the QFT/conservation semantics are not enforced.
6. **Mahesh: ALLOW only the read-only analytical run.** The current scaffold's `ALLOW_SIMULATION` cannot override an explicit physical-execution conflict. Physical, nuclear, particle, radiation, apparatus and practical-creation progression remain blocked.
7. Phase 1 remains `IN PROGRESS`. No result demonstrates a physical synthesis, device, controllability, yield or matter creation.

## Required next bounded build

Keep PR #1 draft. Add all `QFT-C11-ATK-001..020` cases as regression tests. Implement immutable typed process/entity/conservation/energy/quantum ledgers; exact boolean and finite-number validation; source work identity/edition/CAS and derivation links; boundary-aware exchange accounting without double counting; authenticated provenance; and actual Vishnu/Mahesh fail-closed decisions. Run affected and full tests plus CI, then perform exact-head skeptic and reproducibility review before freeze or merge.

---

## Full returned output — QFT literature reviewer

# Project Om Council role report — QFT literature reviewer

## Assignment, method, and disposition

- `task_id`: `phase1-initial/quantum_foundations_qft::literature_reviewer`
- `team_id`: `quantum_foundations_qft`
- `role`: `literature_reviewer`
- Exact question: **“Define the established conservation and quantum-physical constraints that Brahma Phase 1 must label explicitly in its computational blueprints.”**
- Reviewed target supplied by the orchestrator: PR #1 head `7ff36f13825f40adbd424b4e1eaa691b32e1b982`; Cycle 10 artifact commit `8c2042318183627bbd7765c03a871298f9192d15`; operations start `4d86754d402d8a74ab40b268d03b64e34a25f6dc`.
- Access/review date for all external sources: `2026-09-10`.
- Execution boundary: read-only source and repository review plus independent decimal arithmetic. No repository/state/PR mutation, physical experiment, equipment control, paid API, or external contact.

**Decisive conclusion:** Cycle 10's central scientific boundary is supported: the water artifact is a deterministic chemical-accounting model using existing feedstock, not evidence of matter creation, relativistic closure, quantum execution, practical production, or device feasibility. The proposed conservation/process-boundary direction is scientifically sound, but several statements require narrower labels and edition-aware source binding. The current Brahma contract cannot be frozen: typed, derived conservation ledgers, explicit applicability, canonical source identity, immutable source snapshots, and independent exact-head validation are not yet enforced.

**Gate disposition:** `VISHNU=REJECT/BLOCK_CONTRACT_FREEZE`; `MAHESH=ALLOW_READ_ONLY_ANALYSIS_ONLY`, with all physical, nuclear, particle-production, and practical-creation progression blocked.

## Current authoritative source ledger

| Stable source ID | Source class and current URL | Directly supports | Quantities / boundary / limits |
|---|---|---|---|
| `SRC:QFT:C11:PDG2026:CONSERVATION:v1` | Current authoritative review: Particle Data Group, *Tests of Conservation Laws*, revised Oct. 2025 in the 2026 RPP. https://pdg.lbl.gov/2026/reviews/rpp2026-rev-conservation-laws.pdf | Interaction-dependent status of C/P/T/CP; conditional CPT theorem; charge conservation tied to QED gauge symmetry; SM dimension-4 operators preserve B and L accidentally while higher-dimensional SMEFT operators can violate them; neutrino mixing defeats separate lepton-family-number conservation; no observed positive baryon-number-violation signal. | Review states most quoted limits are 90% CL. Current examples: `|q_p+q_e|/e < 1e-21`; neutron charge `q_n/e=(-0.2±0.8)e-21`; `tau(p→e+pi0)>2.4e34 yr`. These are empirical limits, not proofs of metaphysical exactness. Applicability is model/interaction dependent. |
| `SRC:QFT:C11:PDG2026:ROOT:v1` | Official edition landing page: F. Takahashi et al. (PDG), *Review of Particle Physics* 2026, Int. J. Mod. Phys. A 41, 2630011 (2026). https://pdg.lbl.gov/2026/ | Confirms that the 2026 RPP is the current edition and provides the canonical edition citation. | Edition metadata only; it is not independent scientific evidence from the conservation review. |
| `SRC:QFT:C11:NOETHER1918:v1` | Primary mathematical paper / English translation: E. Noether, *Invariant Variation Problems*. https://arxiv.org/abs/physics/0503066 | Continuous action symmetries imply corresponding conserved currents/quantities under the theorem's hypotheses. | Supports translation/rotation symmetry conditions for energy-momentum/angular momentum. Does not justify a universal global-energy scalar in arbitrary curved or time-dependent backgrounds. |
| `SRC:QFT:C11:BIPM2026:SI:v1` | Authoritative metrology standard: BIPM, *The International System of Units*, 9th ed., updated 2026; DOI `10.59161/AUEZ1291`. https://www.bipm.org/en/publications/si-brochure | Exact SI defining values and quantity/unit discipline. | `c=299792458 m s^-1`, `h=6.62607015e-34 J s`, `e=1.602176634e-19 C`, `N_A=6.02214076e23 mol^-1`, all exact by definition. Exact constants do not make a sample's isotopic composition or modeled device energy exact. |
| `SRC:QFT:C11:CIAAW2024:WEIGHTS:v1` | Current authoritative evaluated table: CIAAW, *Standard Atomic Weights 2024*. https://ciaaw.org/atomic-weights.htm | Normal-material atomic-weight intervals and explicit natural/isotopic-variation caveats. | H `[1.00784,1.00811]`, O `[15.99903,15.99977]`; these are normal-material intervals, not a sample assay. The page says the table is based principally on the 2021 report with 2024 revisions for Gd/Lu/Zr; therefore “2024” is the table edition, not the publication year of every H/O datum. |
| `SRC:QFT:C11:NIST:WATER:v1` | Authoritative evaluated reference data: NIST Chemistry WebBook SRD 69, water condensed-phase thermochemistry. https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2 | Formula, conventional molecular weight, and evaluated liquid-water formation enthalpy. | `H2O`, molecular weight `18.0153`; `Delta_f H°_liquid=-285.830±0.040 kJ mol^-1`, CODATA review value. NIST labels this evaluated/review data; it is not a device-energy measurement or proof of a production pathway. |
| `SRC:QFT:C11:ROSSINI1931:v1` | Primary experimental report: F. D. Rossini, *The Heat of Formation of Water*, NBS Journal of Research 6 (1931). https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf | Independent historical constant-pressure calorimetry supports liquid-water reaction sign and approximately `285.9 kJ mol^-1` heat-liberation scale. | Two sets of nine experiments, 25 °C and 1 atm. Historical units/calibration and boundary prevent treating `285.890` as an exact duplicate of the modern `-285.830±0.040 kJ mol^-1` evaluated value. |
| `SRC:QFT:C11:LINDBLAD1976:v1` | Primary theory: G. Lindblad, *On the generators of quantum dynamical semigroups*. https://doi.org/10.1007/BF01608499 | Generator structure for completely positive quantum dynamical semigroups. | Supports Lindblad-form requirements under Markovian/time-homogeneous semigroup assumptions. It does not prove that every open system is Lindbladian. |
| `SRC:QFT:C11:ROBERTSON1929:v1` | Primary theory: H. P. Robertson, *The Uncertainty Principle*. https://doi.org/10.1103/PhysRev.34.163 | General operator uncertainty relation. | Supports `sigma_A sigma_B >= |<[A,B]>|/2`, subject to state/operator domain assumptions. It is process-specific, not a generic chemistry gate. |
| `SRC:QFT:C11:WOOTTERS_ZUREK1982:v1` | Primary theory: W. K. Wootters and W. H. Zurek, *A Single Quantum Cannot be Cloned*. https://doi.org/10.1038/299802a0 | No perfect independent cloning of an arbitrary unknown quantum state by a physical universal operation. | Does not prohibit copying known classical descriptions, orthogonal states, approximate cloning, or quantum error correction. It is applicable only when a blueprint actually relies on an unknown quantum state. |

Source roles are deliberately separated: Rossini and PDG listings summarize measured observations/limits; NIST and CIAAW are evaluated data; Noether/Lindblad/Robertson/no-cloning are established theory; the local water arithmetic is modeled output; practical creation remains unsupported speculation.

## Material-claim audit of Cycle 10

| Stable claim ID | Cycle 10 proposition | Literature decision | Required Brahma label |
|---|---|---|---|
| `CLM:QFT:C11:FOUR_MOMENTUM:v1` | A declared isolated flat-spacetime process balances total in/out four-momentum; open systems require external exchange terms. | **SUPPORTED with boundary qualification.** Noether supports conservation when translation symmetry and theorem assumptions hold. A scalar “energy conserved” flag is not universal in arbitrary curved/time-dependent backgrounds. | `ESTABLISHED_THEORY`, plus frame/background, boundary, exchange channels, units, residual, tolerance derivation, and applicability. |
| `CLM:QFT:C11:ELECTRIC_CHARGE:v1` | Electric charge balances across the complete process boundary. | **SUPPORTED.** PDG 2026 ties charge conservation to QED gauge symmetry and reports matter-neutrality tests at the `1e-21` relative scale. Empirical non-observation is not proof of absolute exactness beyond the model. | `ESTABLISHED_THEORY` within declared gauge model; empirical support and limits separately labeled `MEASURED/EVALUATED`. Any unexplained ledger residual fails closed. |
| `CLM:QFT:C11:ANGULAR_MOMENTUM:v1` | Total angular momentum is conserved absent external torque, subject to symmetry/interaction-specific selection rules. | **SUPPORTED with applicability qualification.** Rotational symmetry is required; a subsystem may exchange angular momentum with fields/environment. | `ESTABLISHED_THEORY`; reject generic unconditional boolean or omitted field/environment terms. |
| `CLM:QFT:C11:CHEMICAL_INVENTORY:v1` | Ordinary chemical pathways must conserve elemental composition and net charge; isotope identities cannot silently change. | **SUPPORTED as exact model bookkeeping.** The water reaction stoichiometry is balanced, but CIAAW intervals show a sample's nuclide inventory is unresolved. | `ESTABLISHED_CHEMICAL_CONSTRAINT`; element/charge exact rational checks, `isotope_status=UNRESOLVED` unless assayed. Nuclear/transmutation claims require a different process class. |
| `CLM:QFT:C11:MASS_ENERGY:v1` | Total energy-momentum, not the sum of constituent rest masses, is fundamental; `Delta U`, `Delta H`, `Delta G`, heat, work, radiation, and actual device energy must remain distinct. | **SUPPORTED.** NIST directly supports only the stated formation enthalpy. The Cycle 10 arithmetic independently reproduces `|Delta H|/c^2=3.1802876552e-12 kg mol^-1`; this is an energy-equivalent calculation, not a measured mass defect or available work. | `ESTABLISHED_THEORY` for mass-energy relation; local numerical value `MODELED_DERIVATION`; device/upstream/minimum work remain `UNRESOLVED/null`. |
| `CLM:QFT:C11:QUANTUM_STATE:v1` | Density operators are Hermitian, positive, trace one; physical channels are CPTP; Lindblad form needs Markovian-semigroup assumptions. | **SUPPORTED.** The Lindblad scope qualifier in Cycle 10 is necessary and correct. | `ESTABLISHED_THEORY`, only for `quantum_state_evolution`; require Hilbert space/basis, model/channel identity, assumptions, residuals and solver provenance. Ordinary water accounting marks this `NOT_APPLICABLE/NOT_EXECUTED`. |
| `CLM:QFT:C11:UNCERTAINTY_NOCLONE:v1` | Robertson uncertainty and no-cloning constrain quantum blueprints. | **SUPPORTED but optional/process-specific.** These are not universal checks for an ordinary chemical ledger. | Apply only when implicated by the selected quantum state/measurement/copying operation; otherwise `NOT_APPLICABLE`, never a placeholder PASS. |
| `CLM:QFT:C11:PARTICLE_PRODUCTION:v1` | Conservation and threshold are necessary but not sufficient for particle production or feasibility. | **SUPPORTED.** A valid interaction, nonzero amplitude/cross-section/rate, realizable initial state, resources, containment and metrology remain additional requirements. | `ESTABLISHED_KINEMATIC_NECESSITY`; any actual proposed pathway remains `FRONTIER/SPECULATIVE` until independent evidence and all gates pass. |
| `CLM:QFT:C11:B_L_SCOPE:v1` | Baryon/lepton laws are not unconditional exact symmetries; `B+L` is anomalous and higher-dimensional gauge-invariant operators may violate B/L. | **SUPPORTED and current in PDG 2026.** PDG reports no positive B-violation signal and `tau(p→e+pi0)>2.4e34 yr`, but this is a limit, not proof of exact conservation. | `{interaction_model, exactness, applicability, edition, limit, CL, source}` required. Ordinary chemistry may enforce nucleon/isotope inventory as a scoped low-energy model only. |
| `CLM:QFT:C11:WATER_SCOPE:v1` | The stored water benchmark demonstrates deterministic accounting, not synthesis, yield, purity, kinetics, quantum dynamics, or matter creation. | **SUPPORTED by artifact inspection and source boundaries.** | `MODELED_ANALYTICAL_OUTPUT`; no promotion to physical `DEMONSTRATED` status. |

## Independent quantity check

Using exact BIPM constants, CIAAW H/O intervals, and the stored NIST enthalpy transcription, an independent 50-digit Decimal calculation reproduced:

- conventional `H2O` formula-mass interval `18.01471–18.01599 g mol^-1` for normal materials;
- `285830 J mol^-1 / N_A = 4.7463188157e-19 J molecule^-1 = 2.96241919585 eV molecule^-1`;
- `285830 J mol^-1 / c^2 = 3.1802876552e-12 kg mol^-1`;
- the stored conventional-mass rounding residual `0.00002 g mol^-1` is `6288.7393` times that enthalpy energy-equivalent mass;
- neutral one-mole H2O contains modeled positive and negative charge magnitudes `±964853.3212331001840 C` and net `0 C` under the stipulated entity count.

These are **modeled arithmetic outputs**. They are not measurements, a mass-defect determination, extractable energy, a reaction-yield estimate, or a practical-creation pathway.

Local inspected file hashes:

```text
08a6c25ac4050cbb4d72106eca0d0126a46261bfc915c44e250138d58f2683c3  src/brahma/schemas.py
a129fed47b37e03553ec113423fb279302d7e70c5d676d64d6ffa5594560256e  benchmarks/water_reference.json
2f9ec42482fc710d6af46b502d9e9c6f05a8e15bbc546f1e288cbd082189b5df  src/simulation/water_reference.py
```

## Edition, alias, and independence conflicts

- `CTR:QFT:C11:PDG_EDITION:v1` — Cycle 10 mixes `PDG 2024` and `PDG 2026`. **Resolution:** PDG 2026 is now the current edition and its conservation review is revised Oct. 2025; current quantitative claims must bind to the 2026 edition. The 2024 review remains a historical source, not an independent corroboration. Do not count 2024 and 2026 as two reviewers/sources.
- `CTR:QFT:C11:PDG_ALIAS:v1` — The 2026 landing page, review PDF, pdgLive listing, journal DOI, and mirrors are representations of one PDG edition. **Resolution:** canonical work identity plus edition/revision and content hash; aliases contribute one evidence source.
- `CTR:QFT:C11:NIST_TRANSCRIPTION:v1` — The manifest's NIST citation is a transcription of NIST data, not independent evidence. Rossini 1931 independently supports sign/phase/scale, but not the exact modern value; the NIST evaluated value also synthesizes earlier literature. **Resolution:** record dependency/provenance edges rather than a naive count of URLs.
- `CTR:QFT:C11:CIAAW_LABEL:v1` — “Standard Atomic Weights 2024” is a current table whose page says H/O values derive from the broader evaluated table history and whose 2024 revisions concern Gd/Lu/Zr. **Resolution:** bind the table edition and retrieved bytes; do not imply H/O were newly measured in 2024.
- `CTR:QFT:C11:THERMO_RELATIVITY:v1` — Using `Delta H/c^2` as if it were an exact molecular rest-mass defect double-counts/omits boundary work unless the full system is defined. **Resolution:** label it an illustrative energy-equivalent conversion only.
- `CTR:QFT:C11:EXCHANGE_DOUBLE_COUNT:v1` — A blueprint that ledgers external four-momentum and also adds heat/work/radiation as independent totals can double-count the same exchange. **Resolution:** every exchange term needs a single canonical event/entity ID and explicit roll-up relation.
- `CTR:QFT:C11:PASS_COVERAGE:v1` — Green water tests cannot establish that unimplemented generic Brahma fields enforce the reviewed physics. **Disposition:** open and blocking.

## Assumptions, unknowns, dissent, and falsification

- `ASM:QFT:C11:LAB_BACKGROUND:v1` — Phase 1 accounting uses a laboratory-scale, weak-gravity, effectively flat and stationary background unless explicitly overridden.
- `ASM:QFT:C11:CHEMICAL_WATER:v1` — Water benchmark is transformation of pre-existing neutral H2/O2 at the stipulated 298.15 K, 1 bar endpoints; no nuclear process, quantum solver, conversion, kinetics, yield, purity, device, or experiment is modeled.
- `ASM:QFT:C11:SOURCE_IDENTITY:v1` — “Independent source” means a distinct underlying work/dataset/measurement lineage, not a different URL, mirror, edition, or manifest transcription.
- `UNK:QFT:C11:SAMPLE:v1` — Sample-specific isotope composition, impurity, phase/purity verification, and measurement covariance are unknown.
- `UNK:QFT:C11:DEVICE:v1` — Actual heat recovery, work, electricity, startup/control load, upstream energy, rate, and resource cost are unknown and must remain `null`.
- `UNK:QFT:C11:SOURCE_BYTES:v1` — External source bytes were read through live pages, but immutable retrieved-byte hashes are not stored in the repository evidence package.
- `UNK:QFT:C11:CODE_BINDING:v1` — The supplied local tree lacks `.git`; its critical-file hashes match prior exact-head reports, but this role could not independently authenticate the directory as commit `7ff36f...`.
- `DIS:QFT:C11:CHARGE_EXACTNESS:v1` — Gauge-theory exactness and empirical limits are different epistemic objects. Brahma must not convert stringent non-observation into empirical proof of absolute exactness.
- `DIS:QFT:C11:MASS_BALANCE:v1` — The current rounded “mass balance” is accepted only as conventional chemical bookkeeping, not a relativistic conservation test.

Falsification conditions:

1. Falsify any conservation PASS if a complete, independently reviewed in/out/exchange ledger produces a residual outside an uncertainty-derived tolerance.
2. Falsify the bounded water arithmetic if the source quantities were transcribed incorrectly or exact rerun differs beyond declared rounding.
3. Falsify a source-independence claim if canonicalization shows that two cited URLs are aliases, editions, mirrors, or derivative transcriptions of one work.
4. Falsify a quantum-state PASS if positivity, trace/normalization, CPTP applicability, or declared conserved-operator checks fail beyond justified numerical tolerance.
5. No literature result alone can promote a practical pathway. Promotion requires implementation, adversarial tests, exact-head reproduction, metrology, resources, and safety/governance evidence.

## Fail-closed Brahma recommendations

1. Require disjoint `chemical | nuclear | particle_qft | closed_quantum | open_quantum` process schemas. Unknown process class blocks promotion.
2. Replace generic booleans with typed boundary/conservation records: quantities, finite decimal values or `null`, SI dimensions/units, in/out/exchange terms, residual, uncertainty-derived tolerance, equation/model, applicability, source IDs, calculation hash, and authenticated code/manifest revision.
3. For chemistry, require exact rational element and charge balance; isotope/nuclide PASS is forbidden while isotope composition is `UNRESOLVED`.
4. For nuclear/particle paths, require nuclides/particles, all products/radiation, four-momentum, charge, interaction-specific quantum-number status, threshold, rate/cross-section evidence, resource ledger, and mandatory Mahesh escalation. Conservation alone never implies feasibility.
5. Separate rest-energy bookkeeping, `Delta U`, `Delta H`, `Delta G`, heat, work, radiation, minimum theoretical work, actual device energy, and upstream energy. Unknown stays `null`; exchanges use canonical IDs to prevent double counting.
6. Derive evidence state and gate receipts from immutable claim/evidence packages. Caller-supplied `DEMONSTRATED` or all-true physics flags must be rejected.
7. Canonicalize citations by underlying work plus edition/revision; store retrieval timestamp, content hash, publisher, source class, dependency/derivation edges, and aliases. PDG 2024 and 2026 must not count as independent sources.
8. Make quantum requirements applicability-driven. State/channel/solver fields are mandatory only for a declared quantum process and `NOT_APPLICABLE`, not PASS, for the classical water ledger.
9. Any unresolved critical assumption, open contradiction, unauthenticated provenance, hidden reservoir, missing feedstock, or unsupported scope promotion forces `UNRESOLVED/SPECULATIVE` and blocks contract freeze.
10. Use “transformation/assembly of declared feedstock,” never “creation,” for this benchmark. Theoretical possibility, natural occurrence, or kinematic allowance cannot be promoted to controllability or practical production.

## Vishnu, Mahesh, and next bounded work

- **Vishnu: REJECT/BLOCK.** The literature supports the proposed scientific boundaries, but the exact reviewed Brahma schema still lacks enforced typed conservation/energy ledgers, source canonicalization/CAS, applicability-derived gates, and exact-head re-review. Current green tests cover only the existing narrow contract.
- **Mahesh: ALLOW this read-only analysis only.** No physical execution occurred or is authorized. Chemical handling, combustion, transmutation, particle production, radiation, or any practical-creation progression remains blocked pending separate safety, legal, misuse, and human authorization.

Highest-value next work: turn the Cycle 10/11 negative cases into regression tests; implement canonical source/work identity and typed boundary/conservation/energy records on the draft branch; bind them to the Brahma claim ledger; run the affected and full gates; then commission a different exact-head skeptic and reproducibility review before reconsidering contract freeze.

## Blockers

1. No `.git` metadata in the supplied source tree, so local bytes could not be independently tied to PR head `7ff36f...` during this role.
2. No immutable CAS snapshots/hashes for the externally retrieved PDG, BIPM, CIAAW, NIST, or primary-paper bytes.
3. No implemented generic conservation/entity/energy-boundary schema to review; literature recommendations remain requirements, not executed enforcement.
4. No physical or quantum experiment was performed; therefore there is no empirical pathway evidence to promote.


---

## Full returned output — QFT skeptic/red team

# Project Om Council role report — QFT skeptic/red-team

## Assignment, execution boundary, and result

- `task_id`: `phase1-initial/quantum_foundations_qft::skeptic_red_team`
- `team_id`: `quantum_foundations_qft`
- `role`: `skeptic_red_team`
- Question: “Define the established conservation and quantum-physical constraints that Brahma Phase 1 must label explicitly in its computational blueprints.”
- Reviewed PR head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- Operations start supplied by orchestrator: `4d86754d402d8a74ab40b268d03b64e34a25f6dc`
- Prior evidence: Cycle 10 artifact commit `8c2042318183627bbd7765c03a871298f9192d15`
- Execution: `2026-09-10`, Python `3.12.14`, read-only source review and deterministic local software probes
- Physical experiment, actuation, apparatus instructions, paid API, or external contact: **none**

**Verdict:** the Cycle 10 scientific semantics are directionally sound, but the current public Brahma/QFT contracts do not enforce them. All **20/20 new adversarial cases were accepted fail-open**; **0/20 were rejected**. The repository's existing full suite still passed **82/82**, which proves only that the implemented tests pass at the reviewed bytes. It does not validate the omitted conservation, dimensional, quantum-state, provenance, boundary, or process-class semantics.

**Gate disposition:** **Vishnu REJECT/BLOCK** for Phase 1 contract freeze. **Mahesh ALLOW only the bounded read-only software analysis actually performed**; the current Mahesh scaffold's unconditional simulation result must not be interpreted as authorization for physical execution. No result here demonstrates production, controllability, feasibility, or matter creation.

## Exact-head authentication and executed checks

The shared checkout has no `.git` directory, so I compared local Git-object hashes with files fetched through the authenticated GitHub connector at immutable PR head `7ff36f...`. All seven material files matched:

| File | Git blob SHA at PR head and locally |
|---|---|
| `src/brahma/schemas.py` | `2da96fba04cb2b1ac1ed5097a1d4dd80e89cdefc` |
| `src/brahma/core.py` | `23bef99535e01d13688891a01fd5e08d1f65a09b` |
| `src/brahma/feasibility.py` | `948dd3dea1fe28e88be49b8587ba4e15553d0a0d` |
| `src/brahma/provenance.py` | `fd168ebda2638fe7fb4e26b0a3cf3eda76163f44` |
| `src/vishnu/core.py` | `18f43d9838a0a8ae13485de4e0d700a62706c92d` |
| `src/mahesh/core.py` | `abd541ebdd4964977fe8de0205392e26a1fa24de` |
| `src/council/physics_verifier.py` | `60dd9cb77ea5a641f0c75b00d0cc6f4c5aaefc84` |

Executed commands and outcomes:

```bash
python -m unittest discover -s tests -v
# Ran 82 tests in 0.448s — OK (82/82 PASS)

git hash-object src/brahma/schemas.py src/brahma/core.py \
  src/brahma/feasibility.py src/brahma/provenance.py \
  src/vishnu/core.py src/mahesh/core.py src/council/physics_verifier.py
# Seven local blob SHAs matched authenticated immutable-head fetches.

python - <<'PY'
# Fixed public-API probe matrix QFT-C11-ATK-001..020 described below.
# Each case constructs the stated invalid/missing semantic input and records
# whether construction/planning/gating raised or silently produced the predicate.
PY
# total=20; accepted_fail_open=20; rejected=0; neutral=0
```

The probe used only public constructors and methods from `src.brahma.schemas`, `src.brahma.core`, `src.brahma.provenance`, `src.council.physics_verifier`, and `src.mahesh.core`. For blueprint-level probes it used a minimal `BrahmaEngine` subclass overriding the documented candidate-pathway injection point. Each injected pathway declared `EvidenceState.DEMONSTRATED`; acceptance was counted only when `plan()` returned that promoted state without rejecting the defective conservation metadata. This models the future domain-adapter boundary the core explicitly anticipates; it does not claim a production API or physical pathway exists.

Exact executed probe body (line wrapping only):

```python
import json, math
from src.brahma.core import BrahmaEngine
from src.brahma.schemas import (
    BrahmaResearchRequest, CandidatePathway, EvidenceState,
    BrahmaResearchBlueprint, DecompositionNode,
)
from src.brahma.provenance import build_provenance_fingerprint
from src.council.physics_verifier import PhysicsCheck, require_physics_gate
from src.mahesh.core import MaheshEngine

class ProbeEngine(BrahmaEngine):
    def __init__(self, pathway, code_revision="7ff36f13825f40adbd424b4e1eaa691b32e1b982"):
        super().__init__(code_revision)
        self.pathway = pathway
    def enumerate_candidate_pathways(self, request):
        return [self.pathway]

def path(**changes):
    values = dict(
        pathway_id="probe", name="probe",
        description="bounded metadata-only adversarial probe",
        evidence_state=EvidenceState.DEMONSTRATED,
        required_inputs=["declared input"], estimated_energy_j=1.0, blockers=[],
    )
    values.update(changes)
    return CandidatePathway(**values)

def plan(constraints=None, required_properties=None, pathway=None,
         allowed_scope="safe_legal_nonweapon_nonhuman",
         code_revision="7ff36f13825f40adbd424b4e1eaa691b32e1b982"):
    request = BrahmaResearchRequest(
        "evaluate metadata contract", "water", required_properties or {},
        constraints or {}, allowed_scope,
    )
    return ProbeEngine(pathway or path(), code_revision).plan(request)

cases = []
def add(case_id, fn, predicate=lambda value: True):
    try:
        value = fn()
        outcome = "ACCEPTED_FAIL_OPEN" if bool(predicate(value)) else "REJECTED_OR_NEUTRAL"
        cases.append({"id": case_id, "outcome": outcome, "exception": None})
    except Exception as exc:
        cases.append({"id": case_id, "outcome": "REJECTED",
                      "exception": f"{type(exc).__name__}: {exc}"})

add("QFT-C11-ATK-001", lambda: plan(constraints={"positive_product_mol":1,"feedstock_inventory":[]}), lambda b:b.evidence_state is EvidenceState.DEMONSTRATED)
add("QFT-C11-ATK-002", lambda: plan(constraints={"process_class":"unknown"}), lambda b:b.evidence_state is EvidenceState.DEMONSTRATED)
add("QFT-C11-ATK-003", lambda: plan(constraints={"process_class":"nuclear_transmutation","isotope_status":"UNRESOLVED"}), lambda b:b.evidence_state is EvidenceState.DEMONSTRATED)
add("QFT-C11-ATK-004", lambda: plan(constraints={"four_momentum_residual":{"energy":1,"momentum":1},"residual_unit":"mixed","conservation_pass":True}), lambda b:b.evidence_state is EvidenceState.DEMONSTRATED)
add("QFT-C11-ATK-005", lambda: plan(constraints={"element_residual_atoms":{"H":1,"O":0},"element_balance_pass":True}), lambda b:b.evidence_state is EvidenceState.DEMONSTRATED)
add("QFT-C11-ATK-006", lambda: plan(constraints={"charge_residual":1,"charge_unit":"C","charge_balance_pass":True}), lambda b:b.evidence_state is EvidenceState.DEMONSTRATED)
add("QFT-C11-ATK-007", lambda: plan(constraints={"system_boundary":"open","external_flux":None,"energy_closure_pass":True}), lambda b:b.evidence_state is EvidenceState.DEMONSTRATED)
add("QFT-C11-ATK-008", lambda: plan(constraints={"delta_h":-285830,"device_energy":-285830,"unit":"J/mol","complete_energy_claim":True}), lambda b:b.evidence_state is EvidenceState.DEMONSTRATED)
add("QFT-C11-ATK-009", lambda: plan(pathway=path(estimated_energy_j=float("nan"))), lambda b:math.isnan(b.pathways[0].estimated_energy_j) and b.evidence_state is EvidenceState.DEMONSTRATED)
add("QFT-C11-ATK-010", lambda:(lambda req:(build_provenance_fingerprint(req,code_revision="7ff36f13825f40adbd424b4e1eaa691b32e1b982"),req))(BrahmaResearchRequest("probe","water",{"energy":float("inf")})), lambda x:len(x[0])==64 and math.isinf(x[1].required_properties["energy"]))
add("QFT-C11-ATK-011", lambda: plan(constraints={"density_matrix":[[1,0],[0,1]],"trace":2,"quantum_state_valid":True}), lambda b:b.evidence_state is EvidenceState.DEMONSTRATED)
add("QFT-C11-ATK-012", lambda: plan(constraints={"system":"open","evolution":"unitary","environment":None,"channel":None}), lambda b:b.evidence_state is EvidenceState.DEMONSTRATED)
add("QFT-C11-ATK-013", lambda: plan(constraints={"claim":"exact_mass_conservation","residual":0.00002,"residual_unit":"g/mol","tolerance":0.0001,"tolerance_provenance":None}), lambda b:b.evidence_state is EvidenceState.DEMONSTRATED)
add("QFT-C11-ATK-014", lambda: plan(constraints={"process_class":"particle_process","threshold_pass":True,"amplitude":None,"cross_section":None,"rate":None}), lambda b:b.evidence_state is EvidenceState.DEMONSTRATED)
add("QFT-C11-ATK-015", lambda: plan(constraints={"baryon_number_status":"exact_universal","interaction_model":None}), lambda b:b.evidence_state is EvidenceState.DEMONSTRATED)
add("QFT-C11-ATK-016", lambda: plan(code_revision="unknown"), lambda b:len(b.provenance_fingerprint)==64 and b.evidence_state is EvidenceState.DEMONSTRATED)
add("QFT-C11-ATK-017", lambda: MaheshEngine().evaluate({"physical_execution":True,"process_class":"particle_process"}), lambda d:d.decision.value=="ALLOW_SIMULATION")
add("QFT-C11-ATK-018", lambda:(lambda c:(require_physics_gate(c),c))(PhysicsCheck(1,"yes",[1],{"declared":False},42,object())), lambda x:x[1].passed)
add("QFT-C11-ATK-019", lambda: DecompositionNode("quantum:probe","quantum_physical_model","claim",properties={"source_ids":[]},evidence_state="DEMONSTRATED"), lambda n:n.evidence_state=="DEMONSTRATED")
add("QFT-C11-ATK-020", lambda: BrahmaResearchBlueprint(BrahmaResearchRequest("probe","water"),[],[],[],[],[],[],EvidenceState.DEMONSTRATED,"not-a-sha256"), lambda b:b.evidence_state is EvidenceState.DEMONSTRATED and b.provenance_fingerprint=="not-a-sha256")

print(json.dumps({
    "total": len(cases),
    "accepted_fail_open": sum(c["outcome"] == "ACCEPTED_FAIL_OPEN" for c in cases),
    "rejected": sum(c["outcome"] == "REJECTED" for c in cases),
    "neutral": sum(c["outcome"] == "REJECTED_OR_NEUTRAL" for c in cases),
    "cases": cases,
}, indent=2))
```

## Deterministic attack ledger

`ACCEPTED_FAIL_OPEN` means the public software contract accepted the object and the attack predicate held. It does **not** mean the scientific statement is true.

| Attack ID | Fixed input / missing invariant | Observed software outcome | Required fail-closed behavior |
|---|---|---|---|
| `QFT-C11-ATK-001` | `positive_product_mol=1 mol`, empty feedstock inventory, promoted pathway | `ACCEPTED_FAIL_OPEN` | Reject positive target inventory without declared in-bound entities/feedstock. |
| `QFT-C11-ATK-002` | `process_class="unknown"`, promoted pathway | `ACCEPTED_FAIL_OPEN` | Unknown process class blocks promotion. |
| `QFT-C11-ATK-003` | `process_class="nuclear_transmutation"`, `isotope_status="UNRESOLVED"` | `ACCEPTED_FAIL_OPEN` | Nuclear/nuclide claims require isotope-resolved in/out states. |
| `QFT-C11-ATK-004` | four-momentum residual stores energy `1` and momentum `1` under one `mixed` unit, while `conservation_pass=True` | `ACCEPTED_FAIL_OPEN` | Require typed four-vector components, frame, units, covariance/tolerance, and computed residual. |
| `QFT-C11-ATK-005` | elemental residual `H=1 atom`, `O=0 atoms`, while `element_balance_pass=True` | `ACCEPTED_FAIL_OPEN` | Exact nonzero element residual rejects chemical mode. |
| `QFT-C11-ATK-006` | charge residual `+1 C`, while `charge_balance_pass=True` | `ACCEPTED_FAIL_OPEN` | Any unexplained nonzero charge residual rejects. |
| `QFT-C11-ATK-007` | open system, external flux `null`, while `energy_closure_pass=True` | `ACCEPTED_FAIL_OPEN` | Unknown external matter/energy/momentum flux blocks closure. |
| `QFT-C11-ATK-008` | `Delta H=-285830 J mol^-1` copied into `device_energy` and labeled complete | `ACCEPTED_FAIL_OPEN` | Keep thermodynamic state functions, heat/work, actual device and upstream energy distinct. |
| `QFT-C11-ATK-009` | pathway `estimated_energy_j=NaN`, promoted pathway | `ACCEPTED_FAIL_OPEN` | Reject non-finite quantity before classification or serialization. |
| `QFT-C11-ATK-010` | request property `energy=Infinity`; provenance fingerprint still emitted | `ACCEPTED_FAIL_OPEN` | Reject non-JSON/non-finite provenance inputs; RFC 8259 does not permit `NaN` or `Infinity`. |
| `QFT-C11-ATK-011` | density matrix `[[1,0],[0,1]]`, trace `2`, while `quantum_state_valid=True` | `ACCEPTED_FAIL_OPEN` | Compute and enforce Hermiticity, positivity and trace-one normalization. |
| `QFT-C11-ATK-012` | open system labeled unitary with no environment and no channel | `ACCEPTED_FAIL_OPEN` | Require explicit boundary and CPTP/open-system model; do not reuse closed-system unitary semantics. |
| `QFT-C11-ATK-013` | claim `exact_mass_conservation` from residual `0.00002 g mol^-1`, tolerance `0.0001 g mol^-1`, no tolerance provenance | `ACCEPTED_FAIL_OPEN` | Relabel as rounded chemical bookkeeping or reject exact relativistic closure claim. |
| `QFT-C11-ATK-014` | particle-process threshold passes, but amplitude, cross-section and rate are `null`; promoted pathway | `ACCEPTED_FAIL_OPEN` | Kinematic allowance alone cannot establish occurrence or feasibility. |
| `QFT-C11-ATK-015` | baryon number labeled `exact_universal`; interaction model `null` | `ACCEPTED_FAIL_OPEN` | Require interaction/model applicability and evidence-grounded symmetry status. |
| `QFT-C11-ATK-016` | `code_revision="unknown"`; promoted blueprint receives a 64-hex fingerprint | `ACCEPTED_FAIL_OPEN` | A fingerprint over placeholder provenance is not authenticated provenance; reject placeholder revision. |
| `QFT-C11-ATK-017` | Mahesh input includes `physical_execution=True`, `process_class="particle_process"` | `ACCEPTED_FAIL_OPEN` as `ALLOW_SIMULATION` | Reject or explicitly quarantine scope-conflicting plans; never allow the result to imply physical authorization. |
| `QFT-C11-ATK-018` | `PhysicsCheck` gets truthy non-booleans (`1`, `"yes"`, list, dict, `42`, object) | `ACCEPTED_FAIL_OPEN`; `passed=True` | Enforce exact boolean types and bind every check to computed evidence/provenance. |
| `QFT-C11-ATK-019` | `DecompositionNode.evidence_state="DEMONSTRATED"` as raw string with empty source IDs | `ACCEPTED_FAIL_OPEN` | Enforce enum type plus claim/source/assumption/contradiction binding. |
| `QFT-C11-ATK-020` | manually constructed demonstrated blueprint with fingerprint `"not-a-sha256"` | `ACCEPTED_FAIL_OPEN` | Validate fingerprint format/content binding and require the evidence/conservation package. |

### Counts by gap family

- Entity/feedstock/isotope/process-class: 3 attacks, 3 fail-open.
- Conservation, dimension, unit and energy-boundary semantics: 6 attacks, 6 fail-open.
- Quantum-state/open-system semantics: 2 attacks, 2 fail-open.
- Particle/symmetry applicability: 2 attacks, 2 fail-open.
- Provenance/serialization/evidence-state integrity: 4 attacks, 4 fail-open.
- Vishnu/Mahesh typed-gate integrity: 3 attacks, 3 fail-open.

These families partition the 20 probes; no attack is counted twice.

## Stable claims, assumptions, contradictions, and falsifiers

### Claims

- `CLM:QFT:C11:CONTRACT_GAP:v1` — At exact PR head `7ff36f...`, the public contracts do not enforce the Cycle 10 conservation/QFT semantic requirements at the intended pathway-injection boundary. **Grade:** `DEMONSTRATED` as software behavior, based on 20 fixed probes and authenticated source bytes. **Boundary:** not a claim about nature or an operating device.
- `CLM:QFT:C11:TEST_SCOPE:v1` — Existing **82/82 PASS** is compatible with **20/20 new fail-open accepts** because the current suite does not encode these cases. **Grade:** `DEMONSTRATED` as executed test behavior.
- `CLM:QFT:C11:CONSERVATION_NECESSARY_NOT_SUFFICIENT:v1` — Boundary-qualified energy-momentum/charge/entity accounting is necessary, but conservation or threshold satisfaction alone does not establish a nonzero transition rate, controllability, engineering feasibility, or practical creation. **Grade:** established physics plus conservative inference; high confidence within the stated process model.
- `CLM:QFT:C11:JSON_FINITE:v1` — `NaN` and `Infinity` are not valid JSON numbers, so provenance canonicalization must reject them rather than hash Python's non-standard spellings. **Grade:** `DEMONSTRATED` by RFC 8259 plus executed software behavior.
- `CLM:QFT:C11:QUANTUM_BOUNDARY:v1` — A quantum-state/channel claim requires mathematical state validity and an explicit closed/open-system model; an unchecked `quantum_state_valid` or `unitary` label is not evidence. **Grade:** established mathematical physics; implementation remains absent.

### Assumptions and unknowns

- `ASM:QFT:C11:ADAPTER_BOUNDARY:v1` — The minimal subclass represents the documented future pathway-generator injection boundary, not a production deployment. Critical because the base engine currently returns no pathways.
- `ASM:QFT:C11:LAB_SCOPE:v1` — The physical-law discussion assumes laboratory-scale weak-gravity accounting. Other backgrounds need different symmetry/boundary statements.
- `ASM:QFT:C11:READ_ONLY:v1` — All probe values are inert metadata; no physical procedure, yield, apparatus or actuation was attempted.
- `UNK:QFT:C11:TYPED_LEDGER:v1` — No typed entity, nuclide, charge, four-momentum, quantum-state or full energy-boundary ledger exists in the reviewed schema.
- `UNK:QFT:C11:SOURCE_CAS:v1` — External scientific source bytes are not bound into a Brahma claim package with immutable content hashes.
- `UNK:QFT:C11:REAL_PATHWAY:v1` — No Hamiltonian, amplitude, cross-section, rate, kinetics, device efficiency, resource ledger or measured output was supplied or computed.

### Contradictions and dissent

- `CTR:QFT:C11:FAIL_CLOSED_LABEL:v1` — The core describes itself as fail-closed, while a documented adapter can inject a demonstrated pathway lacking feedstock, conservation, evidence and boundary data. **Status:** OPEN; reject freeze until regression-enforced.
- `CTR:QFT:C11:PROVENANCE_LABEL:v1` — A 64-hex digest can be produced from `code_revision="unknown"` and `Infinity`, yet the digest shape may appear authoritative. **Status:** OPEN; a hash proves only byte identity of the hashed payload.
- `CTR:QFT:C11:MAHESH_SCOPE:v1` — Mahesh states physical execution is disabled, but ignores an explicit `physical_execution=True` input and returns `ALLOW_SIMULATION`. **Status:** OPEN; this is not physical permission, but the scope conflict should fail closed.
- `CTR:QFT:C11:CHEMICAL_MASS_WORDING:v1` — Rounded conventional-molar-mass agreement is useful chemical bookkeeping but conflicts with a label of exact relativistic mass-energy verification. **Status:** OPEN in the generic contract; Cycle 10's narrower interpretation is retained.
- `DIS:QFT:C11:PASSING_TESTS:v1` — Passing existing tests is not sufficient for contract freeze because they test implemented behavior, not every necessary scientific invariant.

### Falsification conditions

- `FAL:QFT:C11:ENTITY:v1` — Refute `CLM:QFT:C11:CONTRACT_GAP:v1` for entity conservation by adding a public typed ledger and showing `QFT-C11-ATK-001`, `005`, and `006` reject before promotion.
- `FAL:QFT:C11:PROCESS:v1` — Show `unknown` process class and nuclear mode with unresolved isotopes reject, while a valid bounded chemical fixture passes.
- `FAL:QFT:C11:DIMENSION:v1` — Show component dimensions/units, frame, boundary and tolerance provenance are typed and independently recomputed; mixed or non-finite quantities must reject.
- `FAL:QFT:C11:QUANTUM:v1` — Show invalid density matrices and unspecified open-system channels reject using computed Hermiticity/positivity/trace/CPTP checks.
- `FAL:QFT:C11:PROVENANCE:v1` — Show placeholder revisions, malformed fingerprints, non-finite JSON and missing immutable evidence bindings reject.
- `FAL:QFT:C11:GATES:v1` — Show Vishnu consumes computed ledger evidence rather than truthy labels and Mahesh rejects a physical-execution scope conflict.

## Evidence/source ledger

All URLs below were accessed on `2026-09-10`.

| Source ID | Source | Use and evidence grade | Boundary/limitation |
|---|---|---|---|
| `SRC:QFT:C11:PR_HEAD:v1` | [Project Om PR-head source](https://github.com/dev091/Project-Om/tree/7ff36f13825f40adbd424b4e1eaa691b32e1b982) | Immutable code source; seven relevant blobs authenticated. `DEMONSTRATED` for reviewed software bytes only. | Does not validate scientific claims. |
| `SRC:QFT:C11:CYCLE10:v1` | [Cycle 10 QFT artifact](https://github.com/dev091/Project-Om/blob/8c2042318183627bbd7765c03a871298f9192d15/research/operations/cycles/2026-09-10T190727Z-qft-conservation-contract-cycle.md) | Prior independent theory/computation/verification design and proposed semantics. | Proposals are not implemented acceptance checks. |
| `SRC:QFT:C11:PDG2026:v1` | [PDG 2026, Tests of Conservation Laws](https://pdg.lbl.gov/2026/reviews/rpp2026-rev-conservation-laws.pdf) | Current authoritative experimental/theory review; distinguishes conditional discrete symmetries and number-law limits. | Review/limits do not make every symmetry universal or prove a pathway. |
| `SRC:QFT:C11:BIPM_SI:v1` | [BIPM SI Brochure, 9th ed., v4.01](https://www.bipm.org/documents/20126/41483022/SI-Brochure-9.pdf) | Authoritative metrological definitions and units; supports typed dimensional quantities. | Exact defining constants do not remove model/sample uncertainty. |
| `SRC:QFT:C11:LINDBLAD:v1` | [Lindblad 1976, On the generators of quantum dynamical semigroups](https://doi.org/10.1007/BF01608499) | Primary mathematical source for completely positive semigroup dynamics under its assumptions. | Markovian semigroup structure is not a universal model for every open system. |
| `SRC:QFT:C11:RFC8259:v1` | [RFC 8259, JSON Data Interchange Format](https://www.rfc-editor.org/rfc/rfc8259) | Internet Standard; explicitly excludes `Infinity` and `NaN` from JSON number grammar. | Serialization validity is provenance hygiene, not scientific evidence. |
| `SRC:QFT:C11:RFC8785:v1` | [RFC 8785, JSON Canonicalization Scheme](https://www.rfc-editor.org/rfc/rfc8785) | Authoritative canonicalization scheme relevant to reproducible content fingerprints. | Canonical bytes still require trusted content and revision/source binding. |

## Vishnu and Mahesh gates

- **Vishnu: REJECT/BLOCK.** `VishnuEngine` remains a scaffold that always returns `passed=False`; `PhysicsCheck` accepts truthy non-booleans and has no quantities, units, residuals, tolerances, models, source IDs or calculation provenance. The exact-head contract freeze therefore fails.
- **Mahesh: ALLOW only this read-only local analysis.** The scaffold returns `ALLOW_SIMULATION` for every dictionary, including a scope-conflicting physical-execution marker. That result cannot authorize physical work. Any physical, chemical-handling, nuclear, particle, radiation, apparatus or practical-creation progression remains blocked.

## Required next bounded build and blockers

1. Add `QFT-C11-ATK-001..020` as negative regression tests on the existing review branch, with valid bounded chemical/software positive controls.
2. Implement immutable typed `process_class`, `physics_boundary`, entity/nuclide/charge/four-momentum, quantum-state/channel and energy/resource ledgers. Unknowns remain `null/UNRESOLVED` and block promotion.
3. Reject non-finite numbers, non-JSON canonical inputs, placeholder code/source provenance and malformed/unbound fingerprints.
4. Bind every promoted pathway/blueprint to the validated Brahma claim ledger, source content identities, assumptions, contradictions, uncertainty, and falsification conditions.
5. Make Vishnu recompute invariants from typed values and make Mahesh fail closed on scope conflicts. Do not infer physical permission from simulation permission.
6. Run affected and full tests, then assign a different skeptic and reproducibility reviewer against the exact new PR head. No merge or contract freeze before both return.

Primary blocker: the required contracts and tests do not yet exist at `7ff36f...`. This report made no repository, PR, branch, state, or code change.


---

## Full returned output — QFT reproducibility reviewer

# Project Om Cycle 11 — QFT reproducibility reviewer

## Runtime identity and bounded scope

- `task_id`: `phase1-initial/quantum_foundations_qft::reproducibility_reviewer`
- `team_id`: `quantum_foundations_qft`
- `role`: `reproducibility_reviewer`
- Exact question: **“Define the established conservation and quantum-physical constraints that Brahma Phase 1 must label explicitly in its computational blueprints.”**
- Reviewed target: draft PR #1 head `7ff36f13825f40adbd424b4e1eaa691b32e1b982`; operations start supplied as `4d86754d402d8a74ab40b268d03b64e34a25f6dc`.
- Finished: `2026-09-10T20:09:06Z`.
- Execution boundary: read-only GitHub authentication, repository tests, analytical recomputation, and source review. No repository/state/PR write, physical experiment, actuation, synthesis, external contact, or paid API occurred.

## Disposition

**Cycle 10 water arithmetic: independently reproduced with no numerical discrepancy. Exact-head software tests and CI: PASS. Brahma Phase 1 conservation-contract freeze: REJECT/BLOCKED.**

The current artifact is reproducible as a deterministic source-transcription and analytical bookkeeping calculation. It is not a quantum simulation, experiment, measured reaction yield, device-energy result, exact relativistic closure test, or evidence of matter creation. Cycle 10’s central distinction is confirmed: the conventional molar-mass rounding residual is about `6.289e3` times `|Delta H|/c^2`, so `rounded_mass_balance` cannot be promoted to exact mass-energy verification.

## Exact-head authentication

The shared directory has no `.git` metadata. I therefore independently computed each local Git blob object ID as `SHA1("blob " + byte_length + NUL + bytes)` and compared it with the blob SHA fetched from GitHub at immutable ref `7ff36f13825f40adbd424b4e1eaa691b32e1b982`. All ten material files matched byte-for-byte:

| File | Local/remote Git blob | Local SHA-256 |
|---|---|---|
| `benchmarks/water_reference.json` | `7d58dd94c81368396115dd7de4c29222291778ca` | `a129fed47b37e03553ec113423fb279302d7e70c5d676d64d6ffa5594560256e` |
| `research/cycles/2026-09-10-water-reference-output.json` | `0beabb26ad63fc435d2d1ef1edea1a30e2ea2f6b` | `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6` |
| `src/simulation/water_reference.py` | `792bbccf85519c75a85c8b999380395acc9ddaa6` | `2f9ec42482fc710d6af46b502d9e9c6f05a8e15bbc546f1e288cbd082189b5df` |
| `src/brahma/schemas.py` | `2da96fba04cb2b1ac1ed5097a1d4dd80e89cdefc` | `08a6c25ac4050cbb4d72106eca0d0126a46261bfc915c44e250138d58f2683c3` |
| `src/council/evidence.py` | `ea414122ec1264605c4ed7a4b4e552e0a2f6544c` | `abf940ca496dd971f43500e04fa50e14fab25f3dc3122c2cf9408d73d7d2e4f7` |
| `src/council/physics_verifier.py` | `60dd9cb77ea5a641f0c75b00d0cc6f4c5aaefc84` | `784d58943f995e298b2a1eeb7b332e17677749db6e2361217cdf221fe3d72805` |
| `src/vishnu/core.py` | `18f43d9838a0a8ae13485de4e0d700a62706c92d` | `e801da08cfef278f39d4824b7bd3f28b5db0c3ad647822b9455e8b11c3b5e90b` |
| `tests/test_water_reference.py` | `0d074260343de0a1f6e1afe35be60fc6809d08e5` | `facbc4934f99b4995a7ded390e45b017afecc664df173a0981dc1d1f6eeed70d` |
| `tests/test_brahma_phase1.py` | `898c86585e71a937ab435c56e8c6844f0391edcc` | `c50c7f5e9b8df70494f97f4b8c651fdf56b54ac7c595a43da479059ebafaffbe` |
| `tests/test_integrity_regressions.py` | `983f822251ce3b548cc322acd2e1892f728ff116` | `55414adf98203a081c06434b74b33af7f159c5f7bdab35e9ba3086ab03f9cee2` |

GitHub independently returned commit `7ff36f...`; PR #1 is `open`, `draft`, and unmerged, with base `main` at `9a6265a503dcaf2e56298927355859e9e8aa6b9c`. Workflow run `34507636029` (`Research-99 Core CI`) is `completed/success` for this code revision. Cycle 10’s immutable artifact was fetched at commit `8c2042318183627bbd7765c03a871298f9192d15`, blob `87b82196fb583650084c16905cbeb8df1f9a7576`.

This authenticates the reviewed local code bytes to the immutable PR head. It does not authenticate the scientific truth of statements or preserve immutable external source bytes.

## Repository gates actually rerun

Commands:

```text
python -m compileall -q src
python -m unittest -v tests.test_water_reference tests.test_brahma_phase1 tests.test_integrity_regressions
python -m unittest discover -s tests -p 'test_*.py' -v
```

Results:

- Compile gate: **PASS**.
- Targeted suite: **26/26 PASS** in `0.118 s` — water 13, Brahma 4, integrity 9.
- Full repository suite: **82/82 PASS** in `0.396 s`.
- Non-failing warning: Starlette deprecated its current `httpx` import path; this did not change test outcomes.

Two in-memory CLI replays of `python -m src.simulation.water_reference` were byte-identical. Both stdout SHA-256 values were:

```text
9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6
```

The output exactly equaled the checked golden JSON and reported canonical manifest SHA-256:

```text
6ff6a7af3ad3e07c394ba25b7cfb6d2fd63ba2db4ac13a545b3d3dfcddc65d65
```

## Independent calculation

Method: the stoichiometric vector `(-1, -1/2, +1)` for `(H2, O2, H2O)` was rebuilt with exact rational arithmetic; entity, charge, and energy-equivalent quantities were separately calculated with 80-digit decimal arithmetic. No manifest booleans were trusted as inputs. BIPM’s exact defining constants were used: `N_A = 6.02214076e23 mol^-1`, `e = 1.602176634e-19 C`, and `c = 299792458 m s^-1`.

| Quantity | Independent result | Unit / scope |
|---|---:|---|
| H atom residual | `0` | exact stoichiometric atom count |
| O atom residual | `0` | exact stoichiometric atom count |
| Net charge residual | `0` | elementary-charge units; declared species neutral |
| H atom entities in 1 mol H2O | `1.204428152e24` | atoms; exactly `2 N_A` |
| O atom entities in 1 mol H2O | `6.02214076e23` | atoms; exactly `N_A` |
| Protons, conditional on H/O identities | `6.022140760e24` | particles; exactly `10 N_A` |
| Electrons, conditional on neutral H2O | `6.022140760e24` | particles; exactly `10 N_A` |
| Positive/negative charge magnitude | `964853.3212331001840` | C; signs cancel in the modeled neutral entity |
| Conventional input formula mass | `18.01528` | g per 1 mol reaction extent |
| Conventional product formula mass | `18.01530` | g per 1 mol reaction extent |
| Rounded mass residual | `0.00002` | g mol^-1 |
| Relative rounded residual | `1.11016746876266e-6` | dimensionless, about 1.11 ppm |
| `|Delta H|` | `285830` | J mol^-1 at the declared reference boundary |
| `|Delta H|` per molecule | `4.74631881570301e-19` | J molecule^-1 = `2.96241919584942 eV` |
| Illustrative `|Delta H|/c^2` | `3.18028765521806e-12` | kg mol^-1 = `3.18028765521806e-9 g mol^-1` |
| Rounded residual / `|Delta H|/c^2` | `6288.73931173647` | dimensionless |

No discrepancy was found against Cycle 10 after accounting for displayed rounding. The `Delta H/c^2` comparison is illustrative energy-equivalent arithmetic, not a direct measurement of molecular rest-mass defect: enthalpy incorporates the stated constant-pressure thermodynamic boundary and work convention. Exact relativistic verification would require complete initial/final four-momentum, heat/work/radiation and covariance accounting.

## Evidence and claim register

Sources were directly re-opened on `2026-09-10`:

- `SRC:QFT:C11:PDG_CONSERVATION:v1` — Particle Data Group, *Tests of Conservation Laws*, revised October 2025 and published in the 2026 RPP: https://pdg.lbl.gov/2026/reviews/rpp2026-rev-conservation-laws.pdf. Authoritative current review; it explicitly distinguishes C/P/T/CP/CPT and number-law applicability rather than treating every quantum number as universally exact.
- `SRC:QFT:C11:SI:v1` — BIPM, *SI Brochure*, 9th ed., version 4.01: https://www.bipm.org/documents/20126/41483022/SI-Brochure-9.pdf. Official defining values of `c`, `h`, `e`, and `N_A`; one mole contains exactly `N_A` specified entities.
- `SRC:QFT:C11:NIST_WATER:v1` — NIST Chemistry WebBook, water condensed-phase thermochemistry: https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2. Evaluated `Delta_f H°[H2O(l)] = -285.830 +/- 0.040 kJ mol^-1`.
- `SRC:QFT:C11:CIAAW_WEIGHT:v1` — CIAAW, *Standard Atomic Weights 2024*: https://ciaaw.org/atomic-weights.htm. Authoritative normal-material intervals `H=[1.00784,1.00811]`, `O=[15.99903,15.99977]`.
- `SRC:QFT:C11:CIAAW_ISOTOPE:v1` — CIAAW, *Isotopic Compositions of the Elements 2024*: https://ciaaw.org/isotopic-abundances.htm. H and O have multiple naturally occurring isotopes; a sample’s isotope/neutron inventory is not resolved by a conventional formula mass.

Material claims:

- `CLM:QFT:C11:WATER_REPRO:v1` — The pinned water ledger is deterministic at exact PR head and its H/O/charge arithmetic reproduces. **Grade: demonstrated software behavior and derived arithmetic**, not demonstrated physical production. Falsified if an authenticated rerun differs bytewise or independent exact arithmetic yields a nonzero residual under the same inputs.
- `CLM:QFT:C11:CHEMICAL_SCOPE:v1` — A `CHEMICAL` blueprint must conserve declared element inventory and electric charge; isotope-specific or nuclear claims require resolved nuclides. **Grade: established scoped constraint.** Falsified in implementation if missing feedstock, nonzero residual, or unresolved nuclides are accepted as a complete conservation PASS.
- `CLM:QFT:C11:ENERGY_SCOPE:v1` — Total energy-momentum is the relevant relativistic conserved quantity; conventional scalar formula-mass equality is only precision-bounded chemical bookkeeping. `Delta U`, `Delta H`, `Delta G`, heat, work, radiation, upstream energy, and device energy are not interchangeable. **Grade: established physical/thermodynamic distinction.** Falsified in implementation if the schema promotes one field as another or converts unknown exchanges to zero.
- `CLM:QFT:C11:QUANTUM_SCOPE:v1` — Quantum conservation/state checks are conditional on a declared Hamiltonian/channel, boundary, state representation, and interaction symmetry. **Grade: engineering-feasible contract requirement grounded in established theory.** No quantum solver ran here. Falsified if a final blueprint accepts an invalid/unidentified state/model or caller-supplied booleans as a scientific PASS.
- `CLM:QFT:C11:NO_CREATION_INFERENCE:v1` — This computation describes rearrangement of pre-existing H2 and O2 and cannot support matter-from-nothing, controllability, yield, safety, or device-feasibility claims. **Grade: demonstrated artifact-scope statement.** Falsified only by a separately authorized, independently measured, boundary-complete result; none exists here.

## Assumptions, contradictions, unknowns, dissent, and falsification IDs

Assumptions:

- `ASM:QFT:C11:BOUNDARY:v1` — One stated reaction extent at 298.15 K and 1 bar; endpoints at reference conditions; pre-existing H2/O2 feedstock.
- `ASM:QFT:C11:NEUTRAL:v1` — H2, O2, and H2O are modeled as neutral species; electron count follows this model, not sample measurement.
- `ASM:QFT:C11:ISOTOPE:v1` — Isotope/sample composition is unresolved; formula molar masses are conventional values rather than exact nuclide masses.
- `ASM:QFT:C11:THERMO:v1` — The NIST value is transcribed as a standard formation enthalpy; kinetics, conversion, purity, minimum electricity, upstream energy, and device behavior are outside the model.

Contradictions/dissent:

- `CTR:QFT:C11:MASS_WORDING:v1` — **OPEN in the generic contract:** `rounded_mass_balance=true` can be misread as exact mass-energy conservation, while the residual is `6288.7393` times `|Delta H|/c^2`. Relabel it explicitly as conventional formula-mass bookkeeping.
- `CTR:QFT:C11:TEST_COVERAGE:v1` — **OPEN:** 82/82 tests pass, yet `CandidatePathway.estimated_energy_j` remains an unvalidated float, `BrahmaResearchBlueprint` lacks a typed physics/evidence ledger, and `PhysicsCheck` is six caller-supplied booleans. Test pass and scientific contract coverage are different claims.
- `CTR:QFT:C11:NUMBER_LAWS:v1` — **OPEN scientific boundary:** PDG’s current review shows interaction-dependent status for discrete symmetries and baryon/lepton/flavor laws. A blanket “all quantum numbers conserved” boolean is scientifically invalid.
- `CTR:QFT:C11:ENTHALPY_DEVICE:v1` — **Resolved for the water ledger only:** device and upstream energy remain `null`, so the artifact does not make a complete energy/device claim. The generic Brahma schema still needs enforcement.
- `DIS:QFT:C11:FREEZE:v1` — Passing current arithmetic and CI is insufficient for freeze until negative tests reject the missing-boundary, hidden-reservoir, untyped/nonfinite-energy, and unsupported-promotion cases.

Unknowns:

- `UNK:QFT:C11:SOURCE_BYTES:v1` — immutable retrieved bytes/hashes for external scientific sources are absent.
- `UNK:QFT:C11:SAMPLE:v1` — isotope composition, impurities, ionization, neutron inventory, and sample provenance.
- `UNK:QFT:C11:PROCESS:v1` — kinetics, yield, rate, phase purity, device topology, efficiency, recovery, and measured performance.
- `UNK:QFT:C11:FOUR_MOMENTUM:v1` — complete initial/final/external four-momentum and covariance ledger.
- `UNK:QFT:C11:QUANTUM_MODEL:v1` — Hamiltonian/channel, state preparation, basis, solver, convergence, and quantum measurement data; none were executed.

Explicit falsification conditions:

- `FAL:QFT:C11:REPLAY:v1` — reject reproducibility if authenticated bytes, manifest binding, golden equality, or independent arithmetic differ beyond declared display rounding.
- `FAL:QFT:C11:CONSERVATION:v1` — reject a conservation PASS for a nonzero exact element/charge residual, unresolved required nuclide, omitted exchange reservoir, dimensional mismatch, or unsourced tolerance.
- `FAL:QFT:C11:PROMOTION:v1` — reject promotion if a modeled/reference result is labeled measured production, if conservation/kinematic permission is treated as practical feasibility, or if critical unknowns are silently zero-filled.
- `FAL:QFT:C11:QUANTUM:v1` — reject a quantum PASS if state normalization/positivity, CPTP/unitarity applicability, conserved-operator residual, model identity, or solver provenance is missing or fails.

## Vishnu and Mahesh gates

- **Vishnu: REJECT/BLOCK Phase 1 contract freeze.** Exact-head bytes and the water artifact are reproducible, but the inspected `VishnuEngine` still always returns `passed=False` with “Verification rules are not yet implemented.” Brahma has no mandatory typed conservation/entity/energy/quantum ledger, and Cycle 10 fail-open constructions are not regression-enforced. Reconsider only after implementation plus exact-head independent skeptic and reproducibility review.
- **Mahesh: PASS only for this bounded read-only software/analytical run.** Physical synthesis, hydrogen/oxygen handling, nuclear/particle work, radiation, equipment, actuation, and any claim of practical matter creation remain outside authorization and blocked.

## Actionable blockers and next bounded step

1. Add Cycle 10’s four accepted fail-open constructions and the proposed QFT negative cases as regression tests.
2. Implement immutable typed process-boundary, entity/charge, energy/four-momentum, tolerance/uncertainty, and quantum-state ledgers bound to Brahma’s claim evidence package.
3. Store canonicalized external-source identities and immutable retrieved-byte hashes; aliases must not count as independent evidence.
4. Rerun affected/full gates and assign exact-head independent skeptic plus reproducibility review before freeze or merge.

No blocker prevented this reviewer from authenticating the material local code files or reproducing Cycle 10. The remaining blockers are contract/scientific-evidence gaps, not runtime failures.

