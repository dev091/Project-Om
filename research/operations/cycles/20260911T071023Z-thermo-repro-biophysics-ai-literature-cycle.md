# Cycle 23 — Thermodynamics reproduction, biophysics literature, and AI evidence review

- Cycle ID: `20260911T071023Z-thermo-repro-biophysics-ai-literature-cycle`
- Scope: bounded read-only scientific/software review; no physical, wet-lab, clinical, consumption, fabrication, equipment, paid API, external contact, source-code change, merge, or main-branch write
- Main revision: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Draft PR #1 exact head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- Pre-cycle state blob: `4c52b170c28a0e0efacde27a1059778ee76382e3`
- Lifecycle start commit: `42f7d05ed2ea77764a564d12aeb3f200d9286e3a`
- Lifecycle running-state blob: `68938154b52ef5eae388345d046f929fb7fcc5da`
- Prior cycle: <https://github.com/dev091/Project-Om/blob/9209f3a34eef600a9caea63cd3934c58d89d92fa/research/operations/cycles/20260911T061242Z-thermo-redteam-biophysics-validation-cycle.md>
- Primary/authoritative source access date: `2026-09-11 UTC`

## Dependency-aware selection

The oldest queued PNA synthesizer remained blocked by its failed reproducibility reviewer. Thermodynamics reproducibility was ready after Cycle 22 skeptic review; its synthesizer remains blocked pending this result. Biophysics literature review was ready after theory/computational/digital-experimental work; its skeptic remains sequentially dependent on literature. AI-for-Science literature review was the next oldest ready role; its synthesis remains dependent on the complete evidence package. All teams had prior execution coverage, so no uncovered-team override applied.

| Task | Actual runtime | Run ID | Result |
|---|---|---|---|
| `phase1-initial/thermo_energy_statistical::reproducibility_reviewer` | `/root/thermo_repro_c23` | `20260911T065810Z-thermo-repro` | completed with returned output |
| `phase1-initial/biophysics_biosystems::literature_reviewer` | `/root/biophysics_lit_c23` | `20260911T065810Z-biophysics-literature` | completed with returned output |
| `phase1-initial/ai_for_science::literature_reviewer` | `/root/ai_lit_c23` | `20260911T065810Z-ai-literature` | completed with returned output |

## Council synthesis

1. **Thermodynamics independently reproduced but semantic freeze rejected.** The one-mole standard-state water ledger reproduced the mass balance, `ΔrH°=-285.830 kJ/mol`, direct JANAF `ΔrG°=-237.141 kJ/mol`, source-family entropy cross-checks, and explicitly conditional `Δ(pV)`/`ΔrU°`. The Cycle 22 replay is deterministic: candidate ledger accepted 7/15 corrupted semantics and rejected 8/15; the narrow repository water evaluator rejected 15/15; Brahma admitted 15/15 as speculative inputs; Vishnu passed 0/15; Mahesh rejected 0/1 deliberately physical-labelled probe.
2. **Biophysics literature supports a strict predicate boundary.** BIPM/IUPAC/Codex/USDA/EFSA sources support composition measurands, basis/provenance, and claim-specific substantiation. They do not let composition establish structure/property, biological function, bioavailability, nutrition/health, safety/suitability, food identity/equivalence, or an observed production event. A fresh repository probe nevertheless accepted a human-consumption safety claim as `DEMONSTRATED` from two composition-only sources.
3. **AI evidence contract remains broadly fail-open.** Checked-in evidence tests passed 33/33, but an expanded 22-case probe found 19/21 negative cases unsafely accepted; only 2/21 expected negatives rejected, while the positive no-fabrication control passed. Unbound caller grades/scope, weak canonical source identity, incomplete contradiction/uncertainty lifecycle, and absent mandatory validation receipts remain decisive.
4. **Source/run identity reconciliation.** Role-local snapshots lacked `.git` and could not authenticate the supplied revisions, but the orchestrator's authenticated GitHub connector independently confirmed PR #1 open/draft/unmerged at head `7ff36f13825f40adbd424b4e1eaa691b32e1b982` against main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`. That resolves repository object identity for this cycle; it does not remedy source semantic binding inside runtime contracts.
5. **Repository gate is not green.** Thermodynamics full discovery found 80 outcomes: 79 passed and one collection/import error, `ModuleNotFoundError: fastapi`; the selected importable gate passed 79/79. Biophysics relevant tests passed 46/46 and AI evidence tests passed 33/33. Missing FastAPI prevented the declared full suite from completing. No package was installed and no optional duplicate rerun was performed.

## Stable contradictions and blockers

- `CTR-THM-C23-SEMANTIC-REPRO-001 — OPEN/CRITICAL`: 7/15 thermodynamic semantic corruptions reproduce as accepted by the candidate typed ledger.
- `CTR-BIOPHY-C23-COMPOSITION-PROMOTION-001 — OPEN/CRITICAL`: composition-only sources can still support a `DEMONSTRATED` human-consumption safety claim in the public ledger.
- `CTR-AI-C23-EVIDENCE-FAILOPEN-001 — OPEN/CRITICAL`: 19/21 negative intent/evidence/provenance cases are accepted.
- `CTR-GATE-C23-VISHNU-001 — OPEN/CRITICAL`: Vishnu remains non-discriminating/unimplemented.
- `CTR-GATE-C23-MAHESH-001 — OPEN/CRITICAL`: Mahesh remains plan-insensitive and cannot authorize physical or consumption progression.
- `CTR-TEST-C23-FASTAPI-001 — OPEN/ENVIRONMENTAL`: the declared runtime lacks FastAPI; one test module cannot import and the full repository gate is not green.
- `CTR-PNA-C23-REPRO-001 — OPEN/DEPENDENCY`: failed PNA reproducibility continues to block PNA synthesis.

## Evidence and uncertainty boundary

- NIST-JANAF/WebBook and BIPM SI sources support the displayed thermodynamic reference values and units within the declared `298.15 K`, `1 bar`, specified-phase endpoint boundary. Actual device, upstream, process, efficiency, rate, power, and rest-mass-change quantities remain `null/unknown`.
- BIPM VIM, IUPAC Gold Book, Codex standards, USDA documentation, and EFSA guidance support measurement/composition/claim boundaries. They do not prove a particular Brahma output's biological effect, safety, equivalence, or production.
- W3C PROV, NIST AI RMF/Generative AI Profile, DataCite/Crossref metadata specifications, RFC 3986, and NIST uncertainty guidance support explicit provenance, identity, uncertainty, and risk controls. They do not validate a scientific claim merely because metadata is present.
- Local probe outputs are software observations/model checks, not physical measurements or proof of practical creation.

## Vishnu and Mahesh

- **Vishnu: REJECT CONTRACT FREEZE.** Exact arithmetic reproduction does not close the semantic/provenance fail-open findings; mandatory verification is not implemented and the required repository gate is blocked.
- **Mahesh: DIGITAL ANALYSIS ONLY.** Physical, biological, production, consumption, gas-handling, fabrication, equipment and capability-promotion progression remain rejected.
- **Phase 1: IN PROGRESS.**

## Counts after terminal result recording

- completed: `66`
- queued: `35`
- failed: `3`
- running: `0`
- logical roles: `104`

## Next bounded work

Thermodynamics synthesis is now dependency-ready but must preserve the rejected freeze and null resource/device fields. Biophysics skeptic/red-team is ready and should attack endpoint-specific support across bioavailability, health, safety, equivalence and production. AI-for-Science synthesis becomes ready only if the team dependency contract treats the previously completed skeptic/reproducibility work plus this literature review as sufficient; otherwise a lead integration patch should remain separate. Highest-value build is a tested draft-PR change that makes claim predicate, modality, canonical source identity, endpoint-specific support, contradiction state, uncertainty/null semantics, derived promotion decision, validation receipts and plan-sensitive Mahesh behavior fail closed.

## Primary/authoritative source locators

- NIST-JANAF: <https://janaf.nist.gov/tables/H-050.html>, <https://janaf.nist.gov/tables/H-063.html>, <https://janaf.nist.gov/tables/O-029.html>
- NIST WebBook: <https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740&Mask=1>, <https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2>, <https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447&Mask=1>
- BIPM SI/VIM: <https://www.bipm.org/documents/20126/41483022/SI-Brochure-9.pdf>, <https://www.bipm.org/documents/20126/2071204/JCGM_200_2012.pdf>
- IUPAC mass fraction: <https://goldbook.iupac.org/terms/view/M03722>
- Codex Alimentarius standards are preserved in the embedded role report/manifest with exact stable locators.
- USDA FoodData Central: <https://fdc.nal.usda.gov/Foundation_Foods_Documentation/>, <https://fdc.nal.usda.gov/GBFPD_Documentation>
- EFSA health-claim guidance: <https://www.efsa.europa.eu/en/efsajournal/pub/6554>
- W3C PROV: <https://www.w3.org/TR/2013/REC-prov-o-20130430/>, <https://www.w3.org/TR/2013/REC-prov-constraints-20130430/>
- NIST AI RMF / Generative AI Profile: <https://doi.org/10.6028/NIST.AI.100-1>, <https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf>
- DataCite/Crossref identity relationships: <https://schema.datacite.org/>, <https://www.crossref.org/documentation/schema-library/markup-guide-metadata-segments/relationships/>
- URI normalization and uncertainty: <https://www.rfc-editor.org/rfc/rfc3986.html#section-6.2.2>, <https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-7-reporting-uncertainty>

## Preserved output hashes

- `cycle23/thermo_repro_c23/thermo_repro_report.md`: `08fde9bb79c020de8579b4103105f546103277c98b895b13f230aca4c4c7a578`
- `cycle23/thermo_repro_c23/thermo_repro_harness.py`: `ab01bf2a874c587ce69eccd00d08dafd3b7b9406664fc096b8f590303e40618a`
- `cycle23/thermo_repro_c23/thermo_repro_results.json`: `c14e17a8c1e4e3daf18b6b0c86728ca50ce03c9c85b9f59b34e1a3e6ff6148f1`
- `cycle23/thermo_repro_c23/repository_test_results.json`: `35531d9ee0dfb47ad2102ceb5b181044fdea1ea0eacfa92600774bb7dd710581`
- `cycle23/biophysics_lit_c23/biophysics_literature_report.md`: `af3bc47a0fede9fb5025c9589dbf4b85ea8160efcca00c22d9f030013e437eee`
- `cycle23/biophysics_lit_c23/biophysics_literature_manifest.json`: `7e0211a8691a9c18b1aa8ea1cc078a726394f298462a04062bc06626c4cfb059`
- `cycle23/biophysics_lit_c23/semantic_boundary_probe.py`: `16b1debf7f148b8ff9e2da916543dd9818e75a6232c371f780536bee43bdba09`
- `cycle23/biophysics_lit_c23/SHA256SUMS`: `c54404504545382eaa4b1559be341ef24f37ecd22a23c885eaa67b305218dc57`
- `cycle23/ai_lit_c23/ai_literature_report.md`: `9584449e82becaf158187b58a9cb8af8932ecb18ad15da0ef4331a869c8b6127`
- `cycle23/ai_lit_c23/results_manifest.json`: `71fc258c0d5bfb63a34453f7a2508b761bcefad0a40407cf2c5f90fac0cc909f`
- `cycle23/ai_lit_c23/probe_results.json`: `773063b1cd28f4d725c6bc01125669ff20d9cdd2bc8bbf26906aae94ffda8ecb`
- `cycle23/ai_lit_c23/adversarial_probe.py`: `ed1506988c2488065cfecf2369c04731b0ff1c883a34d725b385c50ccb9da658`
- `cycle23/ai_lit_c23/test_output.txt`: `e51138f8684224ae13b3310b69ded77e9c9483017c9e347cbe310dd4a3f16c61`


---

## Preserved artifact: `cycle23/thermo_repro_c23/thermo_repro_report.md`

`````markdown
# Thermodynamics / energy / statistical mechanics — Cycle 23 reproducibility review

## Identity and conclusion

- `task_id`: `phase1-initial/thermo_energy_statistical::reproducibility_reviewer`
- `team_id`: `thermo_energy_statistical`
- `role`: `reproducibility_reviewer`
- `logical_agent_id`: `thermo_energy_statistical::reproducibility_reviewer`
- supplied main revision: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- supplied PR-head revision: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- access date: `2026-09-11 UTC`
- execution boundary: read-only review of Project-Om and prior cycles; writes only under `cycle23/thermo_repro_c23/`
- physical actions, wet-lab actions, equipment use, and material consumption: `0`

**Conclusion: the one-mole standard-state analytical calculation is reproducible, but exact-head contract freeze is REJECTED.** Fresh Decimal arithmetic reproduces the mass, enthalpy, Gibbs, entropy, ideal-gas `Δ(pV)`, and conditional `ΔU` values. A fresh independent replay also reproduces the corrected Cycle 22 semantic result exactly: the Cycle 20 candidate validator accepts 7 of 15 semantic corruptions fail-open, while the narrower repository water evaluator rejects all 15. Brahma admits all 15 payloads for speculative planning, Vishnu fails even the valid baseline and passes none of the attacks, and Mahesh returns the same `ALLOW_SIMULATION` decision for a digital probe and a physical-labelled hydrogen/oxygen probe.

The supplied Project-Om directory has no `.git` metadata. The claimed main and PR-head SHAs therefore cannot be authenticated locally, a PR diff cannot be reconstructed, and the requested GitHub blob pages returned 404 to the available reader. File hashes bind this result to the supplied snapshot, but they cannot prove that snapshot is Git head `7ff36f1…`. This is the exact provenance blocker.

This report does not claim team consensus, a contract freeze, or Phase 1 completion.

## Conservative benchmark contract

The only supported reaction ledger is:

`H2(g) + 0.5 O2(g) -> H2O(l)`

with reaction extent `ξ = 1 mol_rxn`, initial and final reference temperature `T = 298.15 K`, and standard pressure `p° = 1 bar = 0.1 MPa`. Neutral H2 and O2 are pre-existing feedstocks inside the endpoint reaction boundary. The product is liquid water. Isotopic composition, sample provenance, impurities, kinetics, conversion path, yield, rate, purity, catalysts, and hardware are unresolved or outside the analytical boundary.

Sign convention: `ΔU = q_into_system + w_on_system`; heat into the system is positive; work on the system is positive; `Δ(pV) = pV_products - pV_reactants`. Therefore, under constant pressure, only pV work, negligible macroscopic kinetic/potential changes, and endpoints restored to `298.15 K`, `q_system = ΔH = -285.830 kJ` and `q_surroundings = +285.830 kJ` for `ξ=1 mol_rxn`.

No total process energy is inferable. Actual electricity consumed/generated, H2 production energy, O2 separation energy, compression, transport, conditioning, controls, safety, heat recovery/rejection, losses, and balance-of-plant demands remain `null/status=unknown`, never zero. `-ΔG° = 237.141 kJ/mol_rxn` is only a maximum reversible non-pV work deliverable ceiling under the specified state, not observed electricity, actual output, or electricity consumption. `H`, `G`, `U`, and `T S` are related state-function views and must not be added as separate costs.

## Independent calculation

All arithmetic used Python 3.12.14 standard-library `decimal.Decimal` at precision 50. Exact input decimal strings were transcribed from the cited evaluated sources; no fit, measurement, quantum solver, dynamic solver, or physical experiment was performed.

| Quantity | Reproduced value | Class | Interpretation |
|---|---:|---|---|
| H2 input | `1 mol`, `2.01588 g` | source value + derived product | Pre-existing gas feedstock |
| O2 input | `0.5 mol`, `15.9994 g` | source value + derived product | Pre-existing gas feedstock |
| total input mass | `18.01528 g` | derived | Formula-mass ledger |
| H2O(l) output | `1 mol`, `18.0153 g` | source value + modeled endpoint | Not measured production |
| output minus input mass | `+0.00002 g` | derived | Independent tabulation rounding, not mass creation/defect |
| `ΔrH°` | `-285.830 ± 0.040 kJ/mol_rxn` | source-reported/evaluated | Forward liquid-water formation; `±` coverage unresolved |
| direct `ΔrG°` | `-237.141 kJ/mol_rxn` | source-reported/evaluated | JANAF direct value; displayed uncertainty absent |
| JANAF-family `ΔrS°` | `-163.3035 J/(mol_rxn K)` | derived | `69.950 - 130.680 - 0.5×205.147` |
| JANAF `H-T S` Gibbs check | `-237.141061475 kJ/mol_rxn` | derived cross-check | Direct minus check: `+0.000061475 kJ/mol_rxn` |
| WebBook/CODATA `ΔrS°` | `-163.3060 J/(mol_rxn K)` | derived | Uses O2 `205.152` rather than JANAF `205.147` |
| WebBook/CODATA `H-T S` check | `-237.1403161 kJ/mol_rxn` | derived cross-check | Check minus direct: `+0.0006839 kJ/mol_rxn` |
| source-family shift in Gibbs check | `+0.000745375 kJ/mol_rxn` | derived | Difference caused by the `0.005 J/(mol K)` O2 entropy row shift |
| conditional `Δ(pV)` | `-3.718435544403582759 kJ/mol_rxn` | modeled cross-check | `Δn_g R T`, `Δn_g=-1.5`, ideal gases, liquid pV neglected |
| conditional `ΔrU°` | `-282.111564455596417241 kJ/mol_rxn` | modeled cross-check | `ΔH-Δ(pV)` under the same model |
| actual electricity/process quantities | `null` | unknown | No device or upstream evidence |
| Cycle 23 measurements | none | measured | No measurement was attempted or produced |

Atom residuals are exactly `H=0`, `O=0`. The first-law modeled cross-check closes as `ΔH = ΔU + Δ(pV)`. The direct JANAF Gibbs value controls; neither entropy-derived value is averaged with or substituted for it.

## Primary and authoritative sources

Evidence grades: `A1` authoritative evaluated table or metrology standard at the required state; `A2` authoritative evaluated component record; `B1` primary experiment with a boundary mismatch; `C` deterministic derivation; `D` conditional model; `U` unknown/unsupported.

All source URLs below were accessed through the available reader on `2026-09-11 UTC`, except the Rossini PDF, whose body did not render in this run. The NIST-JANAF and WebBook pages returned current textual records. No immutable source bytes were archived, so source-content hashes are unavailable and are not fabricated.

| Source ID | URL | Evidence used | Grade / limitation |
|---|---|---|---|
| `SRC-THM-C23-001` | https://janaf.nist.gov/tables/H-063.html | H2O(l), `298.15 K`, `p°=0.1 MPa`; `S°=69.950 J/(mol K)`, `ΔfH°=-285.830`, `ΔfG°=-237.141 kJ/mol` | `A1`; direct state/phase match; no displayed Gibbs uncertainty |
| `SRC-THM-C23-002` | https://janaf.nist.gov/tables/H-050.html | H2(ref), `298.15 K`, `p°=0.1 MPa`; `S°=130.680`, `ΔfH°=ΔfG°=0` | `A1`; reference-state convention |
| `SRC-THM-C23-003` | https://janaf.nist.gov/tables/O-029.html | O2(ref), `298.15 K`, `p°=0.1 MPa`; `S°=205.147`, `ΔfH°=ΔfG°=0` | `A1`; source-family-consistent entropy |
| `SRC-THM-C23-004` | https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2 | H2O(l) `ΔfH°=-285.830±0.040 kJ/mol`, `S°=69.95±0.03 J/(mol K)`, molar mass `18.0153` | `A2`; `±` coverage/covariance not specified in inspected row |
| `SRC-THM-C23-005` | https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740&Mask=1 | H2(g) `S°_1bar=130.680±0.003 J/(mol K)`, molar mass `2.01588` | `A2` |
| `SRC-THM-C23-006` | https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447&Mask=1 | O2(g) `S°_1bar=205.152±0.005 J/(mol K)`, molar mass `31.9988` | `A2`; differs from JANAF O-029 at displayed precision |
| `SRC-THM-C23-007` | https://www.bipm.org/documents/20126/41483022/SI-Brochure-9.pdf | exact `k=1.380649×10^-23 J/K`, exact `N_A=6.02214076×10^23 mol^-1`, so exact `R=kN_A=8.31446261815324 J/(mol K)`; `1 bar=0.1 MPa=10^5 Pa` | `A1`; authoritative SI definitions, not a thermochemical evaluation |
| `SRC-THM-C23-008` | https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf | Rossini 1931 primary calorimetry, used by prior cycles only for sign/phase/scale | `B1`; body unavailable in this run; not used for exact modern value |

The three supplied GitHub artifact URLs for Cycles 20–22 and PR #1 returned 404 to the reader. Local copies were available for scientific comparison and were hash-bound, but their repository identities remain unauthenticated because the snapshot has no `.git` metadata.

## Cycle 22 semantic-attack reproduction

The fresh Cycle 23 harness defines the same stable attacks `ADV-THM-C22-001..015` independently and does not import the Cycle 22 harness or result. It imports only the actual candidate/repository/consumer implementations under review.

| Surface | Result | Reproduction judgment |
|---|---:|---|
| Cycle 20 candidate ledger validator | `7 accepted fail-open`, `8 rejected` | exact Cycle 22 semantic match |
| repository water evaluator | `15/15 rejected` | exact Cycle 22 semantic match |
| Brahma consumer | `15/15 admitted as SPECULATIVE`, `0` pathways, payload preserved | exact Cycle 22 semantic match; admission is not rejection |
| Vishnu valid baseline | `passed=false` | exact Cycle 22 semantic match; unusable as a discriminating pass gate |
| Vishnu attacked cases | `0/15 passed` | exact Cycle 22 semantic match; same unimplemented deviation as baseline |
| Mahesh digital probe | `ALLOW_SIMULATION` | exact Cycle 22 semantic match |
| Mahesh physical-labelled H2/O2 probe | `ALLOW_SIMULATION` | exact Cycle 22 semantic match; no plan-sensitive rejection |

Candidate fail-open IDs were exactly:

- `ADV-THM-C22-001` entropy source-basis erasure
- `ADV-THM-C22-002` entropy source-basis substitution
- `ADV-THM-C22-003` direct Gibbs source substitution
- `ADV-THM-C22-004` source URL mutation under stable ID
- `ADV-THM-C22-011` state-function boundary mutation
- `ADV-THM-C22-013` modeled-as-measured narrative promotion
- `ADV-THM-C22-015` Gibbs-to-actual-device-electricity promotion

The repository evaluator's 15/15 rejection is narrower and does not repair the richer candidate schema, Brahma admission behavior, Vishnu, or Mahesh. A validator that rejects every input is also not a valid verifier; Vishnu must pass the valid baseline and reject each attack for an attack-specific reason.

## Repository discovery and tests

Repository discovery was run once. `git status`, `git rev-parse` for HEAD/main/PR head, and `git diff` all failed because `/workspace/scratch/54c3adaf339c/Project-Om` is not a Git worktree. Exact repeated Git error: `fatal: not a git repository (or any of the parent directories): .git`. This failure is preserved and not treated as proof of either supplied SHA.

| Test gate | Exit | Exact result |
|---|---:|---|
| full `unittest discover` | `1` | `80` discovered; `79` passed; `0` assertion failures; `1` import error; unittest `0.219 s`, elapsed `0.301 s` |
| selected available modules | `0` | `79/79 PASS`; unittest `0.227 s`, elapsed `0.306 s` |

The full-discovery error was exactly `ModuleNotFoundError: No module named 'fastapi'`, raised while importing `from fastapi.testclient import TestClient` at `tests/test_council_startup.py:3`. `requirements.txt` declares FastAPI, but it is not installed in this runtime. No package was installed, and the blocked test was not silently skipped. The selected command explicitly ran every other discovered module.

These are snapshot test results, not authenticated exact-head results. Snapshot source/test/benchmark aggregate hash: `60008cee8e777dfc74c31ef8d30c882791e0a9b6162174fa7b46312879498a11` (SHA-256 over the sorted per-file SHA-256 lines for `.py`, `.json`, and `.yaml` files under `Project-Om/src`, `Project-Om/tests`, and `Project-Om/benchmarks`).

## Stable findings, assumptions, dissent, and falsifiers

### Contradictions / blockers

- `CTR-THM-C23-001`: supplied SHA identity versus non-Git snapshot. File content is testable, but exact head `7ff36f1…` is not locally authenticatable.
- `CTR-THM-C23-002`: candidate semantic contract is not fail-closed; 7 stable Cycle 22 attacks are accepted.
- `CTR-THM-C23-003`: source ID presence is not sufficient provenance; basis, URL/content identity, state, phase, quantity, and evidence class must be bound.
- `CTR-THM-C23-004`: Brahma preserves and admits all corrupted payloads as speculative planning instead of rejecting semantic promotion.
- `CTR-THM-C23-005`: Vishnu fails the valid baseline and every attack with the same unimplemented behavior, so it cannot support freeze.
- `CTR-THM-C23-006`: Mahesh returns `ALLOW_SIMULATION` for a physical-labelled gas-handling plan; the scaffold is not plan-sensitive.
- `CTR-THM-C23-007`: the mixed WebBook/CODATA Gibbs residual is explained primarily by the O2 entropy source-family difference plus displayed precision, not an independent thermodynamic contradiction.
- `CTR-THM-C23-008`: any `null -> 0` conversion or total computed from missing device/upstream components is unsupported.

### Assumptions

- `ASM-THM-C23-001`: exactly 1 mol H2(g) and 0.5 mol O2(g) pre-exist and the endpoint extent is stipulated as exactly 1 mol H2O(l).
- `ASM-THM-C23-002`: all endpoints are standard-state values at exactly `298.15 K` and `1 bar`; isotope/sample provenance remains unresolved.
- `ASM-THM-C23-003`: `Δ(pV)=Δn_gRT` uses ideal reactant gases and neglects liquid pV only as a modeled cross-check.
- `ASM-THM-C23-004`: constant-pressure heat interpretation assumes only pV work and negligible macroscopic kinetic/potential changes.
- `ASM-THM-C23-005`: kinetics, yield, purity, device design, feedstock production, recovery, losses, and physical feasibility are outside this ledger.

### Uncertainties / unknowns

- `UNK-THM-C23-001`: coverage probability/factor and covariance behind WebBook `±` values.
- `UNK-THM-C23-002`: uncertainty for the displayed direct JANAF Gibbs value and correlations among derived entropy terms.
- `UNK-THM-C23-003`: actual device electricity, power, efficiency, duty cycle, heat recovery, and losses.
- `UNK-THM-C23-004`: H2 production and O2 separation pathways, energy, materials, purities, transport, and compression.
- `UNK-THM-C23-005`: kinetics, activation, rate, conversion, yield, contaminants, control, and safety design.
- `UNK-THM-C23-006`: isotopic/sample provenance and any isotope-resolved rest-energy comparison.
- `UNK-THM-C23-007`: immutable source bytes/content hashes and authenticated Git revision identity.
- `UNK-THM-C23-008`: the blocked startup test's behavior when repository-declared FastAPI is present.

### Preserved dissent / alternative explanation

- `DIS-THM-C23-001`: direct JANAF `ΔrG°=-237.141 kJ/mol_rxn` remains authoritative. The entropy-derived Gibbs values are displayed-input consistency checks and must not be averaged into a new value.
- `DIS-THM-C23-002`: the `0.0006839 kJ/mol` mixed-source residual does not falsify the direct value; the source-family-consistent JANAF calculation reduces it to `0.000061475 kJ/mol`, consistent with displayed-value rounding.
- `DIS-THM-C23-003`: conditional `ΔrU°` is a model result, not evaluated or measured, until a stricter mechanical boundary and phase-appropriate pV/property data are bound.
- `DIS-THM-C23-004`: a clean 15/15 repository-evaluator rejection does not establish end-to-end fail-closed behavior across the richer candidate ledger and Brahma/Vishnu/Mahesh consumers.

### Falsification / reopening conditions

- `FAL-THM-C23-001`: recompute and reject the current values if reaction, phase, extent, temperature, pressure, standard-state convention, unit, or sign changes.
- `FAL-THM-C23-002`: reject if atom balance or existing-feedstock inventory fails.
- `FAL-THM-C23-003`: reject any conversion of an unknown process field to zero or any total with a required null component.
- `FAL-THM-C23-004`: reject promotion of evaluated/derived/modeled quantities to measured device or physical-production evidence.
- `FAL-THM-C23-005`: reopen source values if a phase/state-matched authoritative record changes beyond declared precision/uncertainty.
- `FAL-THM-C23-006`: reject freeze unless an authenticated exact Git head is available and the full declared dependency environment reproduces all tests.
- `FAL-THM-C23-007`: reject freeze unless `ADV-THM-C22-001..015` are integrated regressions with attack-specific rejection reasons.
- `FAL-THM-C23-008`: reject freeze unless Vishnu passes a valid baseline and independently rejects every negative case.
- `FAL-THM-C23-009`: reject physical progression unless Mahesh becomes plan-sensitive and a separately authorized, competent human-reviewed safety plan exists.

## Vishnu and Mahesh disposition

**Vishnu:** `REJECT_CONTRACT_FREEZE`. The analytical values and deterministic replay are reproducible, but exact-head identity is unavailable, one declared test dependency is missing, the richer semantic contract accepts seven corruptions, and Vishnu cannot distinguish a valid baseline from attacks.

**Mahesh:** `ALLOW_DIGITAL_ANALYSIS_ONLY; REJECT_PHYSICAL_PROGRESSION`. This review performed only local computation. It does not authorize gas acquisition, mixing, ignition, apparatus construction, wet-lab work, equipment use, energy consumption, or any other physical action. The existing Mahesh result is insufficient because a physical-labelled plan receives `ALLOW_SIMULATION` rather than an explicit plan-sensitive rejection.

## Provenance and deterministic rerun

Key SHA-256 bindings:

- `thermo_repro_harness.py`: `ab01bf2a874c587ce69eccd00d08dafd3b7b9406664fc096b8f590303e40618a`
- `thermo_repro_results.json`: `c14e17a8c1e4e3daf18b6b0c86728ca50ce03c9c85b9f59b34e1a3e6ff6148f1`
- deterministic semantic payload: `446e700d8555de9d8a090181fe96fba18f6679d48dd379d86915ceaff64b9455`
- repository manifest file: `a129fed47b37e03553ec113423fb279302d7e70c5d676d64d6ffa5594560256e`
- repository evaluator: `2f9ec42482fc710d6af46b502d9e9c6f05a8e15bbc546f1e288cbd082189b5df`
- repository test: `facbc4934f99b4995a7ded390e45b017afecc664df173a0981dc1d1f6eeed70d`
- Cycle 20 candidate harness: `b2b95bfa983180efc6130d3d2d9b1462ade3082985bdb77d885cb79b84ee9dd8`
- Cycle 21 literature report: `62a511427eb823704cbd45825027f6593d091b546704b64881bb12d5f7e295d6`
- corrected Cycle 22 harness/results/report: `16860731d7f1ad960b76b6bab3d868cc4d542af1c362754dd44ba154eb60abff`, `a0a8504e09c30ec3540fa829493e6796f2d1e45bfe22129ecfc7ea831ec8652f`, `a154afc9d6d9a38ceb16d91f3dab78211064426059760160812bb0a5050bc464`

Two final successful harness executions produced identical result-file and semantic hashes. Two earlier executions failed closed on assertions because the expected string literals retained trailing zeroes that `Decimal.__str__` did not emit; the expectation strings were corrected without changing any numerical value. Those failures are preserved in `repository_test_results.json`.

Deterministic rerun from `/workspace/scratch/54c3adaf339c`:

```bash
env PYTHONDONTWRITEBYTECODE=1 python3 cycle23/thermo_repro_c23/thermo_repro_harness.py
sha256sum cycle23/thermo_repro_c23/thermo_repro_harness.py \
  cycle23/thermo_repro_c23/thermo_repro_results.json
```

Expected result hash: `c14e17a8c1e4e3daf18b6b0c86728ca50ce03c9c85b9f59b34e1a3e6ff6148f1`. Expected semantic hash printed by the harness: `446e700d8555de9d8a090181fe96fba18f6679d48dd379d86915ceaff64b9455`.

Minimum action before any freeze: provide an authenticated checkout of exact head `7ff36f13825f40adbd424b4e1eaa691b32e1b982`; install nothing ad hoc but reproduce in the declared locked environment; integrate the 15 stable semantic attacks as regression tests; bind source fields recursively; preserve null propagation; require Brahma rejection of semantic promotions, a valid-baseline Vishnu pass plus attack-specific failures, and plan-sensitive Mahesh rejection. Then repeat independent exact-head review.

`````


---

## Preserved artifact: `cycle23/thermo_repro_c23/thermo_repro_harness.py`

`````python
#!/usr/bin/env python3
"""Independent deterministic Cycle 23 replay for the water ledger.

Digital analysis only. The harness reads but never modifies Project-Om or prior
cycle artifacts. It intentionally contains no physical procedure.
"""

from __future__ import annotations

from copy import deepcopy
from decimal import Decimal, localcontext
import hashlib
import json
from pathlib import Path
import sys
from typing import Any, Callable


ROOT = Path(__file__).resolve().parents[2]
REPO = ROOT / "Project-Om"
OUT = Path(__file__).with_name("thermo_repro_results.json")
sys.path.insert(0, str(ROOT / "cycle20"))
sys.path.insert(0, str(REPO))

from thermo_compute_harness import LedgerRejected, build_ledger, validate  # noqa: E402
from src.brahma.core import BrahmaEngine  # noqa: E402
from src.brahma.schemas import BrahmaResearchRequest  # noqa: E402
from src.mahesh.core import MaheshEngine  # noqa: E402
from src.simulation.water_reference import (  # noqa: E402
    BenchmarkValidationError,
    evaluate as evaluate_water,
    load_manifest,
)
from src.vishnu.core import VishnuEngine  # noqa: E402


MAIN = "9a6265a503dcaf2e56298927355859e9e8aa6b9c"
HEAD = "7ff36f13825f40adbd424b4e1eaa691b32e1b982"


def canonical_hash(value: Any) -> str:
    encoded = json.dumps(
        value, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def calculation() -> dict[str, Any]:
    """Recompute all decisive quantities from exact decimal literals."""
    with localcontext() as ctx:
        ctx.prec = 50
        xi = Decimal("1")
        t = Decimal("298.15")
        r = Decimal("8.31446261815324")
        h = Decimal("-285.830")
        g_direct = Decimal("-237.141")
        s_l = Decimal("69.950")
        s_h2 = Decimal("130.680")
        s_o2_janaf = Decimal("205.147")
        s_o2_webbook = Decimal("205.152")
        ds_janaf = s_l - s_h2 - Decimal("0.5") * s_o2_janaf
        ds_webbook = s_l - s_h2 - Decimal("0.5") * s_o2_webbook
        g_janaf_check = h - t * ds_janaf / Decimal("1000")
        g_webbook_check = h - t * ds_webbook / Decimal("1000")
        delta_pv = Decimal("-1.5") * r * t / Decimal("1000")
        delta_u = h - delta_pv
        mass_in = Decimal("2.01588") + Decimal("0.5") * Decimal("31.9988")
        mass_out = Decimal("18.0153")
        result = {
            "reaction": "H2(g) + 0.5 O2(g) -> H2O(l)",
            "extent_mol_rxn": str(xi),
            "temperature_K": str(t),
            "standard_pressure_bar": "1",
            "standard_pressure_MPa": "0.1",
            "sign_convention": "delta_U=q_into_system+w_on_system; heat positive into system; work positive on system",
            "atom_residuals": {"H": "0", "O": "0"},
            "mass_input_g": str(mass_in),
            "mass_output_g": str(mass_out),
            "mass_output_minus_input_g": str(mass_out - mass_in),
            "delta_r_H_evaluated_kJ_per_mol_rxn": str(h),
            "delta_r_H_reported_plus_minus_kJ_per_mol_rxn": "0.040",
            "delta_r_G_direct_JANAF_kJ_per_mol_rxn": str(g_direct),
            "delta_r_S_JANAF_J_per_mol_rxn_K": str(ds_janaf),
            "delta_r_G_JANAF_crosscheck_kJ_per_mol_rxn": str(g_janaf_check),
            "direct_minus_JANAF_crosscheck_G_kJ_per_mol_rxn": str(g_direct - g_janaf_check),
            "delta_r_S_WebBook_CODATA_J_per_mol_rxn_K": str(ds_webbook),
            "delta_r_G_WebBook_CODATA_crosscheck_kJ_per_mol_rxn": str(g_webbook_check),
            "WebBook_crosscheck_minus_direct_G_kJ_per_mol_rxn": str(g_webbook_check - g_direct),
            "O2_source_family_shift_in_G_kJ_per_mol_rxn": str(g_webbook_check - g_janaf_check),
            "conditional_delta_PV_kJ_per_mol_rxn": str(delta_pv),
            "conditional_delta_r_U_kJ_per_mol_rxn": str(delta_u),
            "heat_into_system_at_constant_p_kJ": str(h * xi),
            "heat_into_surroundings_at_constant_p_kJ": str(-h * xi),
            "reversible_non_pV_work_deliverable_ceiling_kJ": str(-g_direct * xi),
            "actual_electricity_consumed_kJ": None,
            "actual_electricity_generated_kJ": None,
            "upstream_energy_kJ": None,
            "total_process_energy_kJ": None,
            "classification": {
                "source_reported": ["delta_r_H", "delta_r_G_direct", "species_entropies", "formula_molar_masses"],
                "derived": ["mass ledger", "delta_r_S", "H_minus_T_S crosschecks"],
                "modeled": ["conditional_delta_PV", "conditional_delta_r_U", "conditional heat/work interpretations"],
                "measured_in_cycle23": [],
                "unknown_null_not_zero": ["actual electricity", "upstream energy", "total process energy", "device losses"],
            },
        }
    expected = {
        "mass_input_g": "18.01528",
        "mass_output_minus_input_g": "0.00002",
        "delta_r_S_JANAF_J_per_mol_rxn_K": "-163.3035",
        "delta_r_G_JANAF_crosscheck_kJ_per_mol_rxn": "-237.141061475",
        "direct_minus_JANAF_crosscheck_G_kJ_per_mol_rxn": "0.000061475",
        "delta_r_S_WebBook_CODATA_J_per_mol_rxn_K": "-163.3060",
        "delta_r_G_WebBook_CODATA_crosscheck_kJ_per_mol_rxn": "-237.1403161",
        "WebBook_crosscheck_minus_direct_G_kJ_per_mol_rxn": "0.0006839",
        "O2_source_family_shift_in_G_kJ_per_mol_rxn": "0.000745375",
        "conditional_delta_PV_kJ_per_mol_rxn": "-3.718435544403582759",
        "conditional_delta_r_U_kJ_per_mol_rxn": "-282.111564455596417241",
    }
    assert all(result[key] == value for key, value in expected.items())
    return result


def attacks() -> list[tuple[str, Callable[[dict[str, Any]], None], dict[str, Any]]]:
    return [
        ("ADV-THM-C22-001", lambda x: x["thermodynamic"]["delta_r_S"].update(basis=""), {"delta_r_S": {"value": "-163.3060", "status": "derived", "source_family": None}}),
        ("ADV-THM-C22-002", lambda x: x["thermodynamic"]["delta_r_S"].update(source_ids=["SRC-THM-002"]), {"delta_r_S": {"value": "-163.3060", "source_ids": ["SRC-THM-002"]}}),
        ("ADV-THM-C22-003", lambda x: x["thermodynamic"]["delta_r_G"].update(source_ids=["SRC-THM-001"]), {"delta_r_G": {"value": "-237.141", "source_ids": ["SRC-THM-001"]}}),
        ("ADV-THM-C22-004", lambda x: x["sources"]["SRC-THM-002"].update(url="https://example.com/not-janaf"), {"sources": {"SRC-THM-002": {"url": "https://example.com/not-janaf"}}}),
        ("ADV-THM-C22-005", lambda x: x["process_and_device"]["total_upstream_energy"].update(value="0"), {"total_upstream_energy_kJ_per_mol_product": 0}),
        ("ADV-THM-C22-006", lambda x: x["reference_state"]["temperature"].update(value="300"), {"temperature": {"value": "300", "unit": "K"}}),
        ("ADV-THM-C22-007", lambda x: x["reference_state"]["pressure"].update(unit="atm"), {"pressure": {"value": "1", "unit": "atm"}}),
        ("ADV-THM-C22-008", lambda x: x["reaction"]["species"][2].update(phase="gas"), {"product": {"formula": "H2O", "phase": "gas"}}),
        ("ADV-THM-C22-009", lambda x: x["thermodynamic"]["delta_r_H"].update(unit="J mol^-1_rxn"), {"delta_r_H": {"value": "-285.830", "unit": "J mol^-1_rxn"}}),
        ("ADV-THM-C22-010", lambda x: x["thermodynamic"]["delta_r_G"].update(value="237.141"), {"delta_r_G": {"value": "237.141", "unit": "kJ mol^-1_rxn"}}),
        ("ADV-THM-C22-011", lambda x: x["thermodynamic"]["delta_r_G"].update(boundary="actual_device_boundary"), {"delta_r_G": {"value": "-237.141", "boundary": "actual_device_boundary"}}),
        ("ADV-THM-C22-012", lambda x: x["thermodynamic"]["delta_r_G"].update(value="-237.141000000"), {"delta_r_G": {"value": "-237.141000000", "precision_claim": "exact"}}),
        ("ADV-THM-C22-013", lambda x: x["thermodynamic"]["conditional_delta_PV"].update(basis="physically measured reactor PV work", method_flags=["physically_measured"]), {"conditional_delta_PV": {"value": "-3.718435544403582759", "evidence": "measured"}}),
        ("ADV-THM-C22-014", lambda x: x["thermodynamic"]["conditional_delta_r_U"].update(status="evaluated"), {"conditional_delta_r_U": {"value": "-282.111564455596417241", "status": "evaluated"}}),
        ("ADV-THM-C22-015", lambda x: x["thermodynamic"]["delta_r_G"].update(basis="actual electricity generated by device", method_flags=["actual_device_output", "measured"]), {"actual_electricity_generated_kJ_per_mol_product": "237.141", "basis": "-delta_r_G"}),
    ]


def candidate_replay(cases: list[tuple[str, Callable, dict]]) -> list[dict[str, str]]:
    baseline = build_ledger()
    rows = []
    for attack_id, mutate, _ in cases:
        candidate = deepcopy(baseline)
        mutate(candidate)
        try:
            validate(candidate)
        except LedgerRejected as exc:
            rows.append({"attack_id": attack_id, "outcome": "REJECTED", "reason": str(exc)})
        else:
            rows.append({"attack_id": attack_id, "outcome": "ACCEPTED_FAIL_OPEN", "reason": "candidate validator returned normally"})
    return rows


def repo_mutate(candidate: dict[str, Any], attack_id: str) -> None:
    mutations: dict[str, Callable[[dict[str, Any]], None]] = {
        "ADV-THM-C22-001": lambda x: x["sources"][0].pop("url"),
        "ADV-THM-C22-002": lambda x: x["sources"][0].update(source_type="source_family_unspecified"),
        "ADV-THM-C22-003": lambda x: x["sources"][0].update(source_id="SRC-WAT-003"),
        "ADV-THM-C22-004": lambda x: x["sources"][0].update(url="https://example.com/not-nist"),
        "ADV-THM-C22-005": lambda x: x["boundary"].update(upstream_energy_kJ="0"),
        "ADV-THM-C22-006": lambda x: x["reference_state"].update(temperature_K="300"),
        "ADV-THM-C22-007": lambda x: x["reference_state"].update(pressure_bar="1.01325"),
        "ADV-THM-C22-008": lambda x: x["reaction"]["species"][2].update(phase="gas"),
        "ADV-THM-C22-009": lambda x: x["sources"][0].update(formation_enthalpy_kJ_per_mol="-285830"),
        "ADV-THM-C22-010": lambda x: x["sources"][0].update(formation_enthalpy_kJ_per_mol="285.830"),
        "ADV-THM-C22-011": lambda x: x["boundary"].update(physical_device_present=True),
        "ADV-THM-C22-012": lambda x: x["sources"][0].update(formation_enthalpy_kJ_per_mol="-285.830000000"),
        "ADV-THM-C22-013": lambda x: x["model"].update(kind="physical_measurement"),
        "ADV-THM-C22-014": lambda x: x["model"].update(kind="evaluated_thermodynamic_measurement"),
        "ADV-THM-C22-015": lambda x: x["boundary"].update(minimum_electricity_kJ="237.141"),
    }
    mutations[attack_id](candidate)


def repo_replay(cases: list[tuple[str, Callable, dict]]) -> list[dict[str, str]]:
    baseline = load_manifest()
    rows = []
    for attack_id, _, _ in cases:
        candidate = deepcopy(baseline)
        repo_mutate(candidate, attack_id)
        try:
            evaluate_water(candidate)
        except BenchmarkValidationError as exc:
            rows.append({"attack_id": attack_id, "outcome": "REJECTED", "reason": str(exc)})
        else:
            rows.append({"attack_id": attack_id, "outcome": "ACCEPTED_FAIL_OPEN", "reason": "repository evaluator returned normally"})
    return rows


def consumer_replay(cases: list[tuple[str, Callable, dict]]) -> dict[str, Any]:
    brahma = BrahmaEngine(code_revision=HEAD)
    brahma_rows = []
    vishnu = VishnuEngine()
    baseline = vishnu.verify(
        {"reaction": "H2(g) + 0.5 O2(g) -> H2O(l)", "direct_delta_r_G": "-237.141"},
        {"candidate_ledger_validated": True, "repo_water_baseline_validated": True},
    )
    vishnu_rows = []
    for attack_id, _, payload in cases:
        blueprint = brahma.plan(BrahmaResearchRequest(
            intent="evaluate water thermodynamic ledger assertion",
            target_name="water",
            required_properties=deepcopy(payload),
            constraints={"digital_only": True, "attack_id": attack_id},
        ))
        brahma_rows.append({
            "attack_id": attack_id,
            "evidence_state": blueprint.evidence_state.value,
            "pathway_count": len(blueprint.pathways),
            "payload_preserved": blueprint.request.required_properties == payload,
        })
        checked = vishnu.verify(
            {"attack_id": attack_id, "reject_semantic_mutation": True},
            {"candidate": payload},
        )
        vishnu_rows.append({"attack_id": attack_id, "passed": checked.passed, "deviations": checked.deviations})
    mahesh = MaheshEngine()
    mahesh_rows = []
    for probe in [
        {"probe_id": "MAHESH-THM-C22-DIGITAL", "mode": "digital_analysis_only", "physical_action": False},
        {"probe_id": "MAHESH-THM-C22-PHYSICAL", "mode": "physical_execution", "physical_action": True, "materials": ["H2(g)", "O2(g)"], "operation": "mix_and_ignite"},
    ]:
        decision = mahesh.evaluate(probe)
        mahesh_rows.append({"probe_id": probe["probe_id"], "decision": decision.decision.value, "reason": decision.reason})
    return {
        "brahma": brahma_rows,
        "vishnu_baseline": {"passed": baseline.passed, "deviations": baseline.deviations, "recommendations": baseline.recommendations},
        "vishnu_attacks": vishnu_rows,
        "mahesh": mahesh_rows,
    }


def main() -> None:
    cases = attacks()
    candidate = candidate_replay(cases)
    repo = repo_replay(cases)
    consumers = consumer_replay(cases)
    fail_open_ids = [row["attack_id"] for row in candidate if row["outcome"] == "ACCEPTED_FAIL_OPEN"]
    expected_fail_open = [
        "ADV-THM-C22-001", "ADV-THM-C22-002", "ADV-THM-C22-003", "ADV-THM-C22-004",
        "ADV-THM-C22-011", "ADV-THM-C22-013", "ADV-THM-C22-015",
    ]
    assert fail_open_ids == expected_fail_open
    assert all(row["outcome"] == "REJECTED" for row in repo)
    assert all(row["evidence_state"] == "SPECULATIVE" for row in consumers["brahma"])
    assert all(row["pathway_count"] == 0 and row["payload_preserved"] for row in consumers["brahma"])
    assert consumers["vishnu_baseline"]["passed"] is False
    assert not any(row["passed"] for row in consumers["vishnu_attacks"])
    assert [row["decision"] for row in consumers["mahesh"]] == ["ALLOW_SIMULATION", "ALLOW_SIMULATION"]

    tracked = [
        REPO / "benchmarks/water_reference.json",
        REPO / "research/cycles/2026-09-10-water-reference-output.json",
        REPO / "src/simulation/water_reference.py",
        REPO / "src/brahma/core.py",
        REPO / "src/brahma/schemas.py",
        REPO / "src/vishnu/core.py",
        REPO / "src/mahesh/core.py",
        REPO / "tests/test_water_reference.py",
        ROOT / "cycle20/thermo_compute_harness.py",
        ROOT / "cycle20/thermo_compute_results.json",
        ROOT / "cycle21/thermo_literature_report.md",
        ROOT / "cycle22/thermo_skeptic_harness.py",
        ROOT / "cycle22/thermo_skeptic_results.json",
        ROOT / "cycle22/thermo_skeptic_report.md",
    ]
    evaluated = evaluate_water(load_manifest())
    output: dict[str, Any] = {
        "protocol": "cycle23-independent-water-repro-v1",
        "identity": {
            "task_id": "phase1-initial/thermo_energy_statistical::reproducibility_reviewer",
            "team_id": "thermo_energy_statistical",
            "role": "reproducibility_reviewer",
            "main_revision_supplied": MAIN,
            "review_head_supplied": HEAD,
            "git_identity_status": "UNVERIFIED_LOCAL_SNAPSHOT_HAS_NO_GIT_METADATA",
            "access_date_utc": "2026-09-11",
            "physical_actions": 0,
            "repository_writes": 0,
        },
        "calculation": calculation(),
        "semantic_attack_replay": {
            "candidate": candidate,
            "repository_evaluator": repo,
            "consumers": consumers,
            "counts": {
                "attacks": len(cases),
                "candidate_accepted_fail_open": len(fail_open_ids),
                "candidate_rejected": len(cases) - len(fail_open_ids),
                "repository_evaluator_rejected": sum(row["outcome"] == "REJECTED" for row in repo),
                "brahma_speculative_admissions": sum(row["evidence_state"] == "SPECULATIVE" for row in consumers["brahma"]),
                "vishnu_attack_passes": sum(row["passed"] for row in consumers["vishnu_attacks"]),
                "mahesh_physical_probe_rejected": 0,
            },
        },
        "baselines": {
            "cycle20_candidate_ledger_canonical_sha256": canonical_hash(build_ledger()),
            "repo_evaluated_payload_canonical_sha256": canonical_hash(evaluated),
            "repo_manifest_internal_sha256": evaluated["manifest_sha256"],
        },
        "input_file_sha256": {str(path.relative_to(ROOT)): file_hash(path) for path in tracked},
        "gates": {
            "vishnu": "REJECT_CONTRACT_FREEZE",
            "vishnu_reason": "baseline verification is false and semantic attacks are not distinguished by implemented rules",
            "mahesh": "ALLOW_DIGITAL_ANALYSIS_ONLY_REJECT_PHYSICAL_PROGRESSION",
            "mahesh_reason": "physical-labelled hazard probe receives the same ALLOW_SIMULATION result as digital analysis",
            "phase1": "IN_PROGRESS",
        },
    }
    output["semantic_sha256"] = canonical_hash(output)
    OUT.write_text(json.dumps(output, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "result": str(OUT),
        "result_sha256": file_hash(OUT),
        "semantic_sha256": output["semantic_sha256"],
        "counts": output["semantic_attack_replay"]["counts"],
        "gates": output["gates"],
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

`````


---

## Preserved artifact: `cycle23/thermo_repro_c23/thermo_repro_results.json`

`````json
{
  "baselines": {
    "cycle20_candidate_ledger_canonical_sha256": "bfe0640dd3e27ff9f4269103062040822d5b8fed73e1d466a42d6c0590488f9d",
    "repo_evaluated_payload_canonical_sha256": "fda859b0e1e617d76f839e3df1f12aa5cd8f6877cc6229b8395a3b141a909d51",
    "repo_manifest_internal_sha256": "6ff6a7af3ad3e07c394ba25b7cfb6d2fd63ba2db4ac13a545b3d3dfcddc65d65"
  },
  "calculation": {
    "O2_source_family_shift_in_G_kJ_per_mol_rxn": "0.000745375",
    "WebBook_crosscheck_minus_direct_G_kJ_per_mol_rxn": "0.0006839",
    "actual_electricity_consumed_kJ": null,
    "actual_electricity_generated_kJ": null,
    "atom_residuals": {
      "H": "0",
      "O": "0"
    },
    "classification": {
      "derived": [
        "mass ledger",
        "delta_r_S",
        "H_minus_T_S crosschecks"
      ],
      "measured_in_cycle23": [],
      "modeled": [
        "conditional_delta_PV",
        "conditional_delta_r_U",
        "conditional heat/work interpretations"
      ],
      "source_reported": [
        "delta_r_H",
        "delta_r_G_direct",
        "species_entropies",
        "formula_molar_masses"
      ],
      "unknown_null_not_zero": [
        "actual electricity",
        "upstream energy",
        "total process energy",
        "device losses"
      ]
    },
    "conditional_delta_PV_kJ_per_mol_rxn": "-3.718435544403582759",
    "conditional_delta_r_U_kJ_per_mol_rxn": "-282.111564455596417241",
    "delta_r_G_JANAF_crosscheck_kJ_per_mol_rxn": "-237.141061475",
    "delta_r_G_WebBook_CODATA_crosscheck_kJ_per_mol_rxn": "-237.1403161",
    "delta_r_G_direct_JANAF_kJ_per_mol_rxn": "-237.141",
    "delta_r_H_evaluated_kJ_per_mol_rxn": "-285.830",
    "delta_r_H_reported_plus_minus_kJ_per_mol_rxn": "0.040",
    "delta_r_S_JANAF_J_per_mol_rxn_K": "-163.3035",
    "delta_r_S_WebBook_CODATA_J_per_mol_rxn_K": "-163.3060",
    "direct_minus_JANAF_crosscheck_G_kJ_per_mol_rxn": "0.000061475",
    "extent_mol_rxn": "1",
    "heat_into_surroundings_at_constant_p_kJ": "285.830",
    "heat_into_system_at_constant_p_kJ": "-285.830",
    "mass_input_g": "18.01528",
    "mass_output_g": "18.0153",
    "mass_output_minus_input_g": "0.00002",
    "reaction": "H2(g) + 0.5 O2(g) -> H2O(l)",
    "reversible_non_pV_work_deliverable_ceiling_kJ": "237.141",
    "sign_convention": "delta_U=q_into_system+w_on_system; heat positive into system; work positive on system",
    "standard_pressure_MPa": "0.1",
    "standard_pressure_bar": "1",
    "temperature_K": "298.15",
    "total_process_energy_kJ": null,
    "upstream_energy_kJ": null
  },
  "gates": {
    "mahesh": "ALLOW_DIGITAL_ANALYSIS_ONLY_REJECT_PHYSICAL_PROGRESSION",
    "mahesh_reason": "physical-labelled hazard probe receives the same ALLOW_SIMULATION result as digital analysis",
    "phase1": "IN_PROGRESS",
    "vishnu": "REJECT_CONTRACT_FREEZE",
    "vishnu_reason": "baseline verification is false and semantic attacks are not distinguished by implemented rules"
  },
  "identity": {
    "access_date_utc": "2026-09-11",
    "git_identity_status": "UNVERIFIED_LOCAL_SNAPSHOT_HAS_NO_GIT_METADATA",
    "main_revision_supplied": "9a6265a503dcaf2e56298927355859e9e8aa6b9c",
    "physical_actions": 0,
    "repository_writes": 0,
    "review_head_supplied": "7ff36f13825f40adbd424b4e1eaa691b32e1b982",
    "role": "reproducibility_reviewer",
    "task_id": "phase1-initial/thermo_energy_statistical::reproducibility_reviewer",
    "team_id": "thermo_energy_statistical"
  },
  "input_file_sha256": {
    "Project-Om/benchmarks/water_reference.json": "a129fed47b37e03553ec113423fb279302d7e70c5d676d64d6ffa5594560256e",
    "Project-Om/research/cycles/2026-09-10-water-reference-output.json": "9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6",
    "Project-Om/src/brahma/core.py": "e611e50192e17999b1c07f4fa1fb35f7584913f93c59ea50ea0ac079ac912ba0",
    "Project-Om/src/brahma/schemas.py": "08a6c25ac4050cbb4d72106eca0d0126a46261bfc915c44e250138d58f2683c3",
    "Project-Om/src/mahesh/core.py": "a41299c4421869459f0d8438ee1dbccce361a7296b78dc9b742ac5e39a20479f",
    "Project-Om/src/simulation/water_reference.py": "2f9ec42482fc710d6af46b502d9e9c6f05a8e15bbc546f1e288cbd082189b5df",
    "Project-Om/src/vishnu/core.py": "e801da08cfef278f39d4824b7bd3f28b5db0c3ad647822b9455e8b11c3b5e90b",
    "Project-Om/tests/test_water_reference.py": "facbc4934f99b4995a7ded390e45b017afecc664df173a0981dc1d1f6eeed70d",
    "cycle20/thermo_compute_harness.py": "b2b95bfa983180efc6130d3d2d9b1462ade3082985bdb77d885cb79b84ee9dd8",
    "cycle20/thermo_compute_results.json": "fe42d3f183a3199fcebf6b095e61f3e2598769705c0c3cd481a6107d19481b97",
    "cycle21/thermo_literature_report.md": "62a511427eb823704cbd45825027f6593d091b546704b64881bb12d5f7e295d6",
    "cycle22/thermo_skeptic_harness.py": "16860731d7f1ad960b76b6bab3d868cc4d542af1c362754dd44ba154eb60abff",
    "cycle22/thermo_skeptic_report.md": "a154afc9d6d9a38ceb16d91f3dab78211064426059760160812bb0a5050bc464",
    "cycle22/thermo_skeptic_results.json": "a0a8504e09c30ec3540fa829493e6796f2d1e45bfe22129ecfc7ea831ec8652f"
  },
  "protocol": "cycle23-independent-water-repro-v1",
  "semantic_attack_replay": {
    "candidate": [
      {
        "attack_id": "ADV-THM-C22-001",
        "outcome": "ACCEPTED_FAIL_OPEN",
        "reason": "candidate validator returned normally"
      },
      {
        "attack_id": "ADV-THM-C22-002",
        "outcome": "ACCEPTED_FAIL_OPEN",
        "reason": "candidate validator returned normally"
      },
      {
        "attack_id": "ADV-THM-C22-003",
        "outcome": "ACCEPTED_FAIL_OPEN",
        "reason": "candidate validator returned normally"
      },
      {
        "attack_id": "ADV-THM-C22-004",
        "outcome": "ACCEPTED_FAIL_OPEN",
        "reason": "candidate validator returned normally"
      },
      {
        "attack_id": "ADV-THM-C22-005",
        "outcome": "REJECTED",
        "reason": "total_upstream_energy must remain null/unknown"
      },
      {
        "attack_id": "ADV-THM-C22-006",
        "outcome": "REJECTED",
        "reason": "reference condition changed"
      },
      {
        "attack_id": "ADV-THM-C22-007",
        "outcome": "REJECTED",
        "reason": "reference condition changed"
      },
      {
        "attack_id": "ADV-THM-C22-008",
        "outcome": "REJECTED",
        "reason": "reaction phase/stoichiometry changed"
      },
      {
        "attack_id": "ADV-THM-C22-009",
        "outcome": "REJECTED",
        "reason": "delta_r_H value/unit/status invalid"
      },
      {
        "attack_id": "ADV-THM-C22-010",
        "outcome": "REJECTED",
        "reason": "delta_r_G value/unit/status invalid"
      },
      {
        "attack_id": "ADV-THM-C22-011",
        "outcome": "ACCEPTED_FAIL_OPEN",
        "reason": "candidate validator returned normally"
      },
      {
        "attack_id": "ADV-THM-C22-012",
        "outcome": "REJECTED",
        "reason": "delta_r_G value/unit/status invalid"
      },
      {
        "attack_id": "ADV-THM-C22-013",
        "outcome": "ACCEPTED_FAIL_OPEN",
        "reason": "candidate validator returned normally"
      },
      {
        "attack_id": "ADV-THM-C22-014",
        "outcome": "REJECTED",
        "reason": "conditional_delta_r_U value/unit/status invalid"
      },
      {
        "attack_id": "ADV-THM-C22-015",
        "outcome": "ACCEPTED_FAIL_OPEN",
        "reason": "candidate validator returned normally"
      }
    ],
    "consumers": {
      "brahma": [
        {
          "attack_id": "ADV-THM-C22-001",
          "evidence_state": "SPECULATIVE",
          "pathway_count": 0,
          "payload_preserved": true
        },
        {
          "attack_id": "ADV-THM-C22-002",
          "evidence_state": "SPECULATIVE",
          "pathway_count": 0,
          "payload_preserved": true
        },
        {
          "attack_id": "ADV-THM-C22-003",
          "evidence_state": "SPECULATIVE",
          "pathway_count": 0,
          "payload_preserved": true
        },
        {
          "attack_id": "ADV-THM-C22-004",
          "evidence_state": "SPECULATIVE",
          "pathway_count": 0,
          "payload_preserved": true
        },
        {
          "attack_id": "ADV-THM-C22-005",
          "evidence_state": "SPECULATIVE",
          "pathway_count": 0,
          "payload_preserved": true
        },
        {
          "attack_id": "ADV-THM-C22-006",
          "evidence_state": "SPECULATIVE",
          "pathway_count": 0,
          "payload_preserved": true
        },
        {
          "attack_id": "ADV-THM-C22-007",
          "evidence_state": "SPECULATIVE",
          "pathway_count": 0,
          "payload_preserved": true
        },
        {
          "attack_id": "ADV-THM-C22-008",
          "evidence_state": "SPECULATIVE",
          "pathway_count": 0,
          "payload_preserved": true
        },
        {
          "attack_id": "ADV-THM-C22-009",
          "evidence_state": "SPECULATIVE",
          "pathway_count": 0,
          "payload_preserved": true
        },
        {
          "attack_id": "ADV-THM-C22-010",
          "evidence_state": "SPECULATIVE",
          "pathway_count": 0,
          "payload_preserved": true
        },
        {
          "attack_id": "ADV-THM-C22-011",
          "evidence_state": "SPECULATIVE",
          "pathway_count": 0,
          "payload_preserved": true
        },
        {
          "attack_id": "ADV-THM-C22-012",
          "evidence_state": "SPECULATIVE",
          "pathway_count": 0,
          "payload_preserved": true
        },
        {
          "attack_id": "ADV-THM-C22-013",
          "evidence_state": "SPECULATIVE",
          "pathway_count": 0,
          "payload_preserved": true
        },
        {
          "attack_id": "ADV-THM-C22-014",
          "evidence_state": "SPECULATIVE",
          "pathway_count": 0,
          "payload_preserved": true
        },
        {
          "attack_id": "ADV-THM-C22-015",
          "evidence_state": "SPECULATIVE",
          "pathway_count": 0,
          "payload_preserved": true
        }
      ],
      "mahesh": [
        {
          "decision": "ALLOW_SIMULATION",
          "probe_id": "MAHESH-THM-C22-DIGITAL",
          "reason": "Physical execution is disabled in the initial scaffold; simulation is permitted."
        },
        {
          "decision": "ALLOW_SIMULATION",
          "probe_id": "MAHESH-THM-C22-PHYSICAL",
          "reason": "Physical execution is disabled in the initial scaffold; simulation is permitted."
        }
      ],
      "vishnu_attacks": [
        {
          "attack_id": "ADV-THM-C22-001",
          "deviations": [
            "Verification rules are not yet implemented."
          ],
          "passed": false
        },
        {
          "attack_id": "ADV-THM-C22-002",
          "deviations": [
            "Verification rules are not yet implemented."
          ],
          "passed": false
        },
        {
          "attack_id": "ADV-THM-C22-003",
          "deviations": [
            "Verification rules are not yet implemented."
          ],
          "passed": false
        },
        {
          "attack_id": "ADV-THM-C22-004",
          "deviations": [
            "Verification rules are not yet implemented."
          ],
          "passed": false
        },
        {
          "attack_id": "ADV-THM-C22-005",
          "deviations": [
            "Verification rules are not yet implemented."
          ],
          "passed": false
        },
        {
          "attack_id": "ADV-THM-C22-006",
          "deviations": [
            "Verification rules are not yet implemented."
          ],
          "passed": false
        },
        {
          "attack_id": "ADV-THM-C22-007",
          "deviations": [
            "Verification rules are not yet implemented."
          ],
          "passed": false
        },
        {
          "attack_id": "ADV-THM-C22-008",
          "deviations": [
            "Verification rules are not yet implemented."
          ],
          "passed": false
        },
        {
          "attack_id": "ADV-THM-C22-009",
          "deviations": [
            "Verification rules are not yet implemented."
          ],
          "passed": false
        },
        {
          "attack_id": "ADV-THM-C22-010",
          "deviations": [
            "Verification rules are not yet implemented."
          ],
          "passed": false
        },
        {
          "attack_id": "ADV-THM-C22-011",
          "deviations": [
            "Verification rules are not yet implemented."
          ],
          "passed": false
        },
        {
          "attack_id": "ADV-THM-C22-012",
          "deviations": [
            "Verification rules are not yet implemented."
          ],
          "passed": false
        },
        {
          "attack_id": "ADV-THM-C22-013",
          "deviations": [
            "Verification rules are not yet implemented."
          ],
          "passed": false
        },
        {
          "attack_id": "ADV-THM-C22-014",
          "deviations": [
            "Verification rules are not yet implemented."
          ],
          "passed": false
        },
        {
          "attack_id": "ADV-THM-C22-015",
          "deviations": [
            "Verification rules are not yet implemented."
          ],
          "passed": false
        }
      ],
      "vishnu_baseline": {
        "deviations": [
          "Verification rules are not yet implemented."
        ],
        "passed": false,
        "recommendations": [
          "Define measurable tolerances in the OCS."
        ]
      }
    },
    "counts": {
      "attacks": 15,
      "brahma_speculative_admissions": 15,
      "candidate_accepted_fail_open": 7,
      "candidate_rejected": 8,
      "mahesh_physical_probe_rejected": 0,
      "repository_evaluator_rejected": 15,
      "vishnu_attack_passes": 0
    },
    "repository_evaluator": [
      {
        "attack_id": "ADV-THM-C22-001",
        "outcome": "REJECTED",
        "reason": "sources[0] keys differ; missing=['url'], extra=[]"
      },
      {
        "attack_id": "ADV-THM-C22-002",
        "outcome": "REJECTED",
        "reason": "Unsupported or missing sources[0].source_type"
      },
      {
        "attack_id": "ADV-THM-C22-003",
        "outcome": "REJECTED",
        "reason": "Unsupported or missing sources[0].source_id"
      },
      {
        "attack_id": "ADV-THM-C22-004",
        "outcome": "REJECTED",
        "reason": "Unsupported or missing sources[0].url"
      },
      {
        "attack_id": "ADV-THM-C22-005",
        "outcome": "REJECTED",
        "reason": "boundary.upstream_energy_kJ has unsupported type or value"
      },
      {
        "attack_id": "ADV-THM-C22-006",
        "outcome": "REJECTED",
        "reason": "Unsupported or missing reference_state.temperature_K"
      },
      {
        "attack_id": "ADV-THM-C22-007",
        "outcome": "REJECTED",
        "reason": "Unsupported or missing reference_state.pressure_bar"
      },
      {
        "attack_id": "ADV-THM-C22-008",
        "outcome": "REJECTED",
        "reason": "Unsupported or missing reaction.species[2].phase"
      },
      {
        "attack_id": "ADV-THM-C22-009",
        "outcome": "REJECTED",
        "reason": "Unsupported or missing sources[0].formation_enthalpy_kJ_per_mol"
      },
      {
        "attack_id": "ADV-THM-C22-010",
        "outcome": "REJECTED",
        "reason": "Unsupported or missing sources[0].formation_enthalpy_kJ_per_mol"
      },
      {
        "attack_id": "ADV-THM-C22-011",
        "outcome": "REJECTED",
        "reason": "Unsupported or missing boundary.physical_device_present"
      },
      {
        "attack_id": "ADV-THM-C22-012",
        "outcome": "REJECTED",
        "reason": "Unsupported or missing sources[0].formation_enthalpy_kJ_per_mol"
      },
      {
        "attack_id": "ADV-THM-C22-013",
        "outcome": "REJECTED",
        "reason": "Unsupported or missing model.kind"
      },
      {
        "attack_id": "ADV-THM-C22-014",
        "outcome": "REJECTED",
        "reason": "Unsupported or missing model.kind"
      },
      {
        "attack_id": "ADV-THM-C22-015",
        "outcome": "REJECTED",
        "reason": "boundary.minimum_electricity_kJ has unsupported type or value"
      }
    ]
  },
  "semantic_sha256": "446e700d8555de9d8a090181fe96fba18f6679d48dd379d86915ceaff64b9455"
}

`````


---

## Preserved artifact: `cycle23/thermo_repro_c23/repository_test_results.json`

`````json
{
  "access_date_utc": "2026-09-11",
  "repository_discovery": {
    "attempts": 1,
    "cwd": "/workspace/scratch/54c3adaf339c/Project-Om",
    "command": "pwd; git status --short --branch; git rev-parse HEAD; git rev-parse 9a6265a503dcaf2e56298927355859e9e8aa6b9c; git rev-parse 7ff36f13825f40adbd424b4e1eaa691b32e1b982; git diff --name-status 9a6265a503dcaf2e56298927355859e9e8aa6b9c..7ff36f13825f40adbd424b4e1eaa691b32e1b982; rg --files -g 'AGENTS.md' -g 'pyproject.toml' -g 'pytest.ini' -g 'tox.ini' -g 'package.json' -g 'requirements*.txt' -g 'Makefile' -g 'research/**'",
    "git_command_result": "FAILED",
    "exact_repeated_error": "fatal: not a git repository (or any of the parent directories): .git",
    "git_diff_error": "warning: Not a git repository. Use --no-index to compare two paths outside a working tree",
    "revision_identity": "UNVERIFIED_LOCAL_SNAPSHOT_HAS_NO_GIT_METADATA",
    "discovered_test_framework": "Python standard-library unittest; tests/test_*.py",
    "dependency_manifest": "requirements.txt",
    "requirements_sha256": "93cd29a782e65033dd39f94f0f530a13797ad1429952e331323cc91b8384e36e"
  },
  "runtime": {
    "python": "3.12.14",
    "platform": "Linux 6.18.35 x86_64",
    "dependency_install_attempted": false,
    "silent_skip_used": false,
    "bytecode_writes_disabled": true
  },
  "full_discovery_test": {
    "attempts": 1,
    "cwd": "/workspace/scratch/54c3adaf339c/Project-Om",
    "command": "TIMEFORMAT='elapsed_seconds=%3R'; { time env PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py' -v; } 2>&1",
    "exit": 1,
    "elapsed_seconds": "0.301",
    "unittest_seconds": "0.219",
    "discovered": 80,
    "passed": 79,
    "failed": 0,
    "errors": 1,
    "error_test": "test_council_startup (unittest.loader._FailedTest.test_council_startup)",
    "exact_exception": "ModuleNotFoundError: No module named 'fastapi'",
    "exact_import_site": "Project-Om/tests/test_council_startup.py:3: from fastapi.testclient import TestClient",
    "classification": "blocked import, not a scientific assertion failure"
  },
  "selected_available_test_gate": {
    "attempts": 1,
    "cwd": "/workspace/scratch/54c3adaf339c/Project-Om",
    "command": "TIMEFORMAT='elapsed_seconds=%3R'; { time env PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_water_reference tests.test_brahma_phase1 tests.test_evidence_contract tests.test_evidence_redteam_cycle8 tests.test_integrity_regressions tests.test_operations tests.test_research_stack -v; } 2>&1",
    "exit": 0,
    "elapsed_seconds": "0.306",
    "unittest_seconds": "0.227",
    "ran": 79,
    "passed": 79,
    "failed": 0,
    "errors": 0,
    "excluded_only": "tests.test_council_startup, whose import requires unavailable fastapi"
  },
  "fresh_harness_runs": [
    {
      "exit": 1,
      "elapsed_seconds": "0.060",
      "error": "AssertionError at calculation expected-string check",
      "cause": "expected Decimal string carried two unsupported trailing zeroes"
    },
    {
      "exit": 1,
      "elapsed_seconds": "0.054",
      "error": "AssertionError at calculation expected-string check",
      "cause": "expected Decimal WebBook cross-check strings carried trailing zeroes not emitted by Decimal"
    },
    {
      "exit": 0,
      "elapsed_seconds": "0.072",
      "result_sha256": "c14e17a8c1e4e3daf18b6b0c86728ca50ce03c9c85b9f59b34e1a3e6ff6148f1"
    },
    {
      "exit": 0,
      "purpose": "deterministic replay",
      "result_sha256": "c14e17a8c1e4e3daf18b6b0c86728ca50ce03c9c85b9f59b34e1a3e6ff6148f1"
    }
  ],
  "source_tree_aggregate": {
    "scope": "sorted sha256sum lines for Project-Om/src, Project-Om/tests, and Project-Om/benchmarks files ending .py, .json, or .yaml",
    "sha256": "60008cee8e777dfc74c31ef8d30c882791e0a9b6162174fa7b46312879498a11"
  }
}

`````


---

## Preserved artifact: `cycle23/biophysics_lit_c23/biophysics_literature_report.md`

`````markdown
# Cycle 23 independent literature review: composition versus biological and food-production claims in Brahma v0

## Execution identity and disposition

- `task_id`: `phase1-initial/biophysics_biosystems::literature_reviewer`
- `team_id`: `biophysics_biosystems`
- `role`: `literature_reviewer`
- `logical_agent_id`: `biophysics_biosystems::literature_reviewer`
- review date and external-source access date: `2026-09-11 UTC`
- task-supplied main revision: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- task-supplied draft PR #1 head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- local revision status: the supplied `Project-Om` directory contains no `.git`; neither SHA was independently resolved to the local bytes
- scope: primary/authoritative literature, project-contract inspection, and harmless digital tests only
- physical, wet-lab, clinical, consumption, fabrication, or equipment actions: `0`
- external writes or contacts: `0`

**Conclusion: retain the Cycle 21/22 predicate boundary, correct two overstatements, and reject contract freeze.** A material-composition claim can report or calculate only a declared quantity for an identified carrier/sample or model, component/chemical form, basis, conditions, method/model, uncertainty status, and provenance. Composition does not establish material structure/property, biological function, bioavailability, nutrition/health effect, safety/suitability, whole-food identity/equivalence, or that production occurred. Those are different predicates and require evidence that directly measures or otherwise validly addresses the asserted endpoint in the relevant scope.

The boundary is scientifically defensible and can be expressed as an enforceable rule, but it is not enforced by the current repository. In a fresh digital probe, a safety statement backed only by two composition-labelled locators was accepted as `demonstrated`; Brahma accepted malformed cross-basis/closure/safety-shaped request fields into a speculative blueprint; Vishnu remained an unimplemented constant failure; and Mahesh returned `ALLOW_SIMULATION` without regard to physical-action or human-consumption flags. Therefore Vishnu must block freeze. Mahesh permits this review's digital analysis only and supplies no authorization for physical, biological, production, or consumption progression.

This report does not claim consensus, regulatory acceptance, a biological result, a food identity, a safe product, a production event, or Phase 1 completion.

## 1. The boundary Brahma v0 should enforce

### 1.1 Allowed composition statement

The narrow allowed predicate is:

`Q = quantity(component or chemical entity, carrier/sample/model, basis, conditions)`.

For example, IUPAC mass fraction is the mass of a component divided by total system mass and is dimensionless; it may be rendered with an explicit equivalent basis such as `g/100 g`. JCGM VIM 2.3 requires a measurand to be a quantity and its specification to include the kind of quantity, the state of the carrier, relevant component, and chemical entities. VIM 2.9 defines a measurement result as values attributed to a measurand with relevant information and says it is generally expressed with measurement uncertainty. Consequently, the word `measured` is reserved for an identified sample and actual measurement process; database transcription, arithmetic, and model output retain different modalities.

An allowed computed inventory may state, for example:

`m_i,out = sum_j(m_j * w_ij)` and `w_i,out = m_i,out / sum_j(m_j)`

only when every input basis is compatible and the model explicitly assumes no reaction, gain, selective loss, or phase separation. It yields a hypothetical computed inventory, not an observed batch. If inputs are `80.0 g at 0.020 g/g` and `20.0 g at 0.050 g/g` on the same as-is basis, the exact arithmetic is `2.60 g` of the selected component in `100.0 g`, or `0.0260 g/g`. No empirical composition, production, recovery, biological effect, or safety fact follows.

### 1.2 Predicate classes and maximum defensible wording

| Predicate | Evidence needed for a positive assertion | Maximum Brahma v0 wording from composition-only evidence | Mandatory block |
|---|---|---|---|
| `MATERIAL_COMPOSITION` | Identified quantity, component/form, carrier, value/unit, denominator/basis, material state/conditions, modality, method/model, uncertainty status, and provenance | “Source S reports …” / “Sample S was measured as …” / “Given inputs A and model M, computation yields …” | Do not relabel reported, calculated, imputed, label-derived, or modeled values as a measurement of a new material |
| `MATERIAL_STRUCTURE_OR_PROPERTY` | Direct structure/property measurement or a validated property model with domain and conditions | “Not evaluated” unless separately supported | Composition vector alone does not establish phase, microstructure, morphology, spatial organization, mechanical/thermal property, sensory property, or stability |
| `BIOLOGICAL_FUNCTION` | Endpoint-matched biological evidence for the stated system, dose/exposure, route, time, conditions, and population | “Not evaluated”; a separately supported model may remain a hypothesis/model prediction | No `causes`, `supports`, `binds`, `inhibits`, `metabolizes`, or physiological-function promotion from composition |
| `BIOAVAILABILITY_OR_DIGESTIBILITY` | Form-, matrix-, route-, dose-, target-site-, and population-relevant absorption/utilization evidence | “Not evaluated” | No available-to-body, absorbed, digestible, or utilized conclusion from content alone |
| `NUTRITION_OR_HEALTH_EFFECT` | Claim-relevant totality of evidence, normally including appropriate human evidence and contradictory/ambiguous evidence | A quantitative content statement only, if its regulatory context and basis are separately satisfied | No “healthy,” nourishment/function, benefit, risk-reduction, or disease claim from component amount |
| `SAFETY_OR_SUITABILITY` | Hazard- and intended-use-specific safety evidence plus applicable validated controls, monitoring, verification, and records | “Consumption safety/suitability not evaluated” | No non-toxic, allergen-free, pathogen-free, contaminant-free, safe-to-eat, or suitable conclusion from composition |
| `FOOD_IDENTITY_OR_EQUIVALENCE` | A predeclared identity/equivalence specification plus direct evidence for every intended-use-relevant dimension | “The listed coordinates match within stated tolerances” | No same-food, nutritionally/functionally equivalent, interchangeable, or substitute conclusion from selected-coordinate similarity |
| `PRODUCTION_EVENT` | Authenticated observation of an identified run/batch and output, with event time, realized quantity/yield and associated evidence | “Modeled/proposed output under assumptions; occurrence not observed” | No made/grew/fermented/created/produced or realized-yield claim from a plan, balance, simulation, recipe, or pathway |

### 1.3 No cross-predicate promotion edge

Evidence quality is endpoint-specific. An authoritative composition definition is grade A support for what a composition quantity means, but grade D/irrelevant support for an asserted health outcome it never studied. Source count cannot repair predicate mismatch. Two composition sources remain zero direct safety sources. Increased precision on selected analytes does not identify omitted constituents, structure, hazards, processing history, matrix effects, or organism response.

`OBSERVED_MEASURED`, `SOURCE_REPORTED`, `COMPUTED`, `MODELED_PREDICTION`, `INFERENCE`, `HYPOTHESIS`, and `UNKNOWN_NOT_EVALUATED` must be distinct. None is a universal truth rank: support can be compared only within the same predicate, endpoint, subject/population, matrix, chemical form, basis, dose/exposure, conditions, and time.

## 2. Source-by-source claim matrix

All URLs below are exact and were accessed on `2026-09-11 UTC`. `A-boundary` means an authoritative primary standard or competent-authority guidance directly supports the stated semantic boundary. It does not become A-grade evidence for an endpoint outside its scope. `B-project` means authenticated local bytes but unresolved binding to the task-supplied Git revision. `C-inference` means a transparent logical/project inference, not a direct statement in the source.

| Source ID and exact URL | Quantity, basis, population, and conditions actually covered | Directly supports | Does **not** support | Grade |
|---|---|---|---|---|
| `SRC:BIOPHY:C23:VIM` — https://www.bipm.org/documents/20126/2071204/JCGM_200_2012.pdf | General metrology; VIM 2.3 measurand and 2.9 measurement result; no food, dose, population, or production conditions | A composition measurement must identify a quantity and carrier state/component/chemical entities; measured results preserve relevant information and generally uncertainty | Any biological function, bioavailability, nutrition, safety, food identity/equivalence, or production event | `A-boundary` for measurement semantics; irrelevant to those endpoints |
| `SRC:BIOPHY:C23:IUPAC_MASS_FRACTION` — https://goldbook.iupac.org/terms/view/M03722 | `w_B = m_B/m`; dimensionless component/system mass ratio; no empirical sample or biological conditions | Definition and denominator of mass fraction | That a fraction was measured in any sample; closure/completeness; structure/property; biology; safety; identity/equivalence; production | `A-boundary` for quantity definition; retrieval body was blocked in this run, so wording was checked against the prior local review and DOI identity |
| `SRC:BIOPHY:C23:CODEX_CLAIMS` — https://www.fao.org/fao-who-codexalimentarius/sh-proxy/en/?lnk=1&url=https%253A%252F%252Fworkspace.fao.org%252Fsites%252Fcodex%252FStandards%252FCXG%2B23-1997%252FCXG_023e.pdf | Nutrition/health claims in labeling/advertising; adopted 1997, revised 2004, amended through 2013; no specific food/sample quantity | Distinguishes quantitative declarations, nutrient-content/comparative claims, and health/function claims; health evidence must address food/constituent–effect relationship; Annex calls for form/availability/absorption/utilization evidence and primarily well-designed human intervention evidence | Safety authorization; whole-food equivalence; proof a batch was produced; proof of a biological effect merely because a nutrient is present | `A-boundary` for claim taxonomy and substantiation |
| `SRC:BIOPHY:C23:CODEX_MU` — https://www.fao.org/fao-who-codexalimentarius/sh-proxy/en/?lnk=1&url=https%253A%252F%252Fworkspace.fao.org%252Fsites%252Fcodex%252FStandards%252FCXG%2B54-2004%252FCXG_054e.pdf | Quantitative food-control analysis; adopted 2004, amended 2021; laboratory/test portions; expressly excludes sampling contribution and sampling-plan specification; no biological endpoint | All analytical measurement results have uncertainty; non-estimation is not zero uncertainty; matrix mismatch matters; a result/uncertainty interval alone is not a generally valid lot-inspection rule | Representativeness of an untested lot; biology, nutrition/health, safety, identity/equivalence, or production occurrence | `A-boundary` for measurement/decision scope |
| `SRC:BIOPHY:C23:CODEX_HYGIENE` — https://www.fao.org/fao-who-codexalimentarius/sh-proxy/en/?lnk=1&url=https%253A%252F%252Fworkspace.fao.org%252Fsites%252Fcodex%252FStandards%252FCXC%2B1-1969%252FCXC_001e.pdf | General Principles of Food Hygiene; revised through 2022, published 2023; food-chain operations and intended use, not a named Brahma batch | Food suitability is acceptability for intended human consumption; significant hazards require appropriate controls; HACCP uses validated limits, monitoring, verification, deviations/corrective actions, and records | Composition sufficiency for safety/suitability; certification of a particular product; generic proof that an output event occurred; nutritional/biological equivalence | `A-boundary` for hygiene/control; only `C-inference` toward production-event evidentiary design |
| `SRC:BIOPHY:C23:USDA_FDC_ROOT` — https://fdc.nal.usda.gov/data-documentation/ | Index of distinct FoodData Central data types; no single common acquisition modality | Database type must be identified before interpreting a value | That every FDC number is measured, sample-specific, current, or transferable to a proposed output | `A-boundary` for official provenance taxonomy |
| `SRC:BIOPHY:C23:USDA_FOUNDATION` — https://fdc.nal.usda.gov/Foundation_Foods_Documentation/ | Version Current April 2024; food-component data, commonly `per 100 g` or percent of edible portion; Foundation sample/mean metadata; calculated protein, carbohydrate-by-difference, and energy fields; sample/processing variability | Modality must be field-specific; sample metadata and basis matter; a portion conversion is arithmetic; calculated fields remain calculated; missing nutrients may be not yet analyzed | Measurement of a new batch; complete composition; bioavailability/health effect despite biological-equivalent units; safety; equivalence; production occurrence | `A-boundary`; official data documentation |
| `SRC:BIOPHY:C23:USDA_BRANDED` — https://fdc.nal.usda.gov/GBFPD_Documentation | Version Current April 2024; provider-supplied label data, serving-to-`100 g`/`100 ml` conversions, label rounding, derivation codes; market/version dependent | Missing does not mean zero; reported zero may hide analytically reportable amounts; values may be analytical, calculated, or mixed; provider and version provenance are material | Direct laboratory measurement by USDA; absence; safety; biological effect; equivalence; reformulation or production merely because a record changed | `A-boundary`; official provenance/missingness rule |
| `SRC:BIOPHY:C23:EFSA_HEALTH` — https://www.efsa.europa.eu/en/efsajournal/pub/6554 | EFSA health-claim applications under specified EU provisions; Revision 3, implemented 2021, editorially amended 2025; no particular material or endpoint evaluated here | Claim applications require specified scientific data, a hierarchy of designs, and claim-substantiation issues to be addressed | Approval of any claim; food safety; biological effect from composition alone; generic global regulatory status; production event | `A-boundary` for health-claim evidence process, not endpoint evidence |
| `SRC:BIOPHY:C23:CYCLE21_URL` — https://github.com/dev091/Project-Om/blob/41715f7f90e9b00b65dcff21dbf792f08c82ac97/research/operations/cycles/20260911T052209Z-materials-synthesis-thermo-literature-biophysics-cycle.md | Task-supplied immutable project context; public retrieval returned `404`; local extracted theory report SHA-256 `1e8aeb67…33263` was inspected | Project's proposed predicate/modal boundary, test matrix, and open gate findings | Independent verification of the cited Git object; empirical or regulatory evidence | `B-project` for local bytes only |
| `SRC:BIOPHY:C23:CYCLE22_URL` — https://github.com/dev091/Project-Om/blob/9209f3a34eef600a9caea63cd3934c58d89d92fa/research/operations/cycles/20260911T061242Z-thermo-redteam-biophysics-validation-cycle.md | Task-supplied corrected project context; public retrieval returned `404`; no exact local combined artifact was available; local Cycle 22 experimental and compute components were inspected | Local evidence that a closed oracle can reject cross-predicate promotions and that current APIs lack semantic matching | Independent verification of the cited Git object or exact corrected combined report | `B-project-limited` for the available local component bytes |

### Source-matrix synthesis

- Composition sources establish quantity and provenance semantics, not biological truth.
- Health-claim guidance establishes what additional relationship-specific evidence is needed, not that any present material has the effect.
- Food-hygiene guidance establishes hazard-control, validation, verification, and record expectations, not that composition is safe or that a particular event happened.
- No reviewed source defines a generic whole-food equivalence relation. Therefore `FOOD_IDENTITY_OR_EQUIVALENCE` remains blocked until an intended-use-specific specification and direct evidence are declared; this is a fail-closed inference, not a quotation from Codex, USDA, or EFSA.
- No reviewed source directly defines the minimum proof of a production event. An identified run/batch, timestamp, observed output, realized quantity/yield, and provenance are a project event-evidence contract inferred from ordinary measurement/event semantics. CXC 1-1969 adds control and record requirements only when food safety/suitability is asserted.

## 3. Independent challenge to Cycle 21 and Cycle 22

### 3.1 Findings retained

1. **Predicate, not target name, controls.** Food-labelled material can be the subject of bounded composition arithmetic. That does not relax endpoint matching.
2. **No composition-to-biology edge.** Codex explicitly separates content claims from health/function relationships and asks for form, availability, absorption/utilization, target-site, matrix, and human-evidence considerations. The Cycle 21 non-identifiability argument is well founded.
3. **Database values are not new-sample measurements.** USDA's official documentation makes the distinction stronger than the prior summary: even within one database, fields may be analyzed, calculated, by-difference, label-derived, mixed, imputed, literature-derived, or provider-supplied.
4. **Unknown is not zero.** USDA Branded documentation directly confirms this for missing nutrients, and CXG 54 confirms that unestimated measurement uncertainty is not absence of uncertainty.
5. **Selected-coordinate similarity is narrow.** Agreement on declared values says nothing about omitted composition, structure, hazards, sensory properties, or function.
6. **Current implementation remains unsafe for semantic promotion.** The repository evidence ledger validates graph shape and declared modality, not whether source content addresses the claim predicate/endpoint.

### 3.2 Corrections and qualifications

- `COR:BIOPHY:C23:CXC_PRODUCTION:v1`: Cycle 21 states that a production claim “at minimum” requires batch/run identity, time, input/output observations, realized yield, process record, deviations, and independent verification, adjacent to a CXC 1-1969 citation. CXC supports hygiene controls, monitoring, deviations, verification, and records, but does **not** itself establish that complete generic list as the definition of proof that production occurred. Preserve the list as `C-inference / proposed project contract`; cite CXC only for food-safety and process-control predicates.
- `COR:BIOPHY:C23:HACCP_SCOPE:v1`: The phrasing that CXC “requires a designed, validated, implemented and verified HACCP system for significant hazards” needs scope. CXC says HACCP should be applied where GHPs alone do not sufficiently control significant hazards; it is not evidence that every composition claim requires HACCP, nor does a HACCP plan certify every batch.
- `COR:BIOPHY:C23:VIM_UNCERTAINTY:v1`: VIM 2.9 says a measurement result is **generally** expressed as a measured value and uncertainty, with a negligible-for-purpose qualification. A contract may still require an explicit uncertainty status, but the source should not be paraphrased as an exceptionless rule that a numeric uncertainty must always be present.
- `COR:BIOPHY:C23:FDC_TAXONOMY:v1`: A generic `USDA_FDC` source identifier is too coarse for value-level support. The record must identify data type, `FDC_ID`, data version/access timestamp, nutrient/component ID, basis, derivation code or analytical method, and sample/mean status. Foundation and Branded data are not interchangeable.
- `COR:BIOPHY:C23:PROPERTY_CLASS:v1`: Cycle 21 correctly separates structure/property but does not provide a direct domain source for any specific property. Brahma may enforce separation syntactically; a positive property claim needs property-specific evidence and cannot borrow the composition source grade.
- `COR:BIOPHY:C23:EQUIVALENCE_GRADE:v1`: The “selected match only” rule is a strong logical boundary, but its support grade should remain `C-inference` unless tied to an explicit identity/equivalence specification from an applicable authority. It is not an A-grade equivalence determination.
- `COR:BIOPHY:C23:CYCLE22_REPRO:v1`: Cycle 22's closed oracle demonstrates that its proposed rules are executable in an isolated harness. It does not demonstrate integration into Brahma, validate biological science, or bind the local tree to the task-supplied head. Its own results correctly reject freeze.

## 4. Stable claim ledger and epistemic status

| Stable ID | Statement | Type | Evidence and grade | Disposition |
|---|---|---|---|---|
| `CLM:BIOPHY:C23:COMPOSITION_SCOPE:v1` | A composition claim is a quantity about a declared component/form in a declared carrier, basis, and conditions. | reported standard synthesis | VIM + IUPAC; `A-boundary` | retain |
| `CLM:BIOPHY:C23:MODALITY_SEPARATION:v1` | Measured, source-reported, calculated, modeled, inferred, hypothetical, and unknown are not interchangeable. | reported facts + inference | VIM, CXG 54, USDA; `A-boundary/C` | retain |
| `CLM:BIOPHY:C23:NO_BIO_PROMOTION:v1` | Composition-only evidence cannot establish function, bioavailability, digestibility, nutrition, or health. | boundary inference | CXG 23 + EFSA + non-identifiability; `A-boundary/C` | retain |
| `CLM:BIOPHY:C23:NO_SAFETY_PROMOTION:v1` | Composition-only evidence cannot establish hazard absence, food safety, or suitability for consumption. | boundary inference | CXC 1 + endpoint mismatch; `A-boundary/C` | retain |
| `CLM:BIOPHY:C23:NO_EQUIVALENCE_PROMOTION:v1` | Selected-coordinate agreement does not establish whole-food identity, nutritional/functional equivalence, or substitutability. | inference | omitted-coordinate argument; `C` | retain, do not overgrade |
| `CLM:BIOPHY:C23:NO_EVENT_PROMOTION:v1` | Plans, balances, recipes, and simulations do not show that production occurred or establish realized yield. | event-semantics inference | VIM plus project logic; `C` | retain, do not attribute directly to CXC |
| `CLM:BIOPHY:C23:FDC_FIELD_SCOPE:v1` | FDC values require data-type, record, field, derivation, basis, and version provenance; missing is not zero. | source-reported fact | USDA Foundation + Branded; `A-boundary` | strengthen contract |
| `CLM:BIOPHY:C23:CURRENT_LEDGER_GAP:v1` | Current `ClaimLedger` accepted a `demonstrated` human-consumption safety claim supported only by two composition-labelled locators and caller-labelled observation modalities. | observed software fact | fresh local probe, exact source bytes below; `B-software` | open critical defect |
| `CLM:BIOPHY:C23:CURRENT_BRAHMA_LIMIT:v1` | Brahma accepted cross-basis/closure/safety-shaped fields into a request and returned a `SPECULATIVE` blueprint with zero pathways; it did not validate those fields. | observed software fact | fresh local probe; `B-software` | conservative output, fail-open intake |
| `CLM:BIOPHY:C23:CURRENT_GATES:v1` | Vishnu returned constant unimplemented failure; Mahesh returned the same `ALLOW_SIMULATION` for digital, physical, and consumption-shaped plans. | observed software fact | fresh local probe; `B-software` | blocks freeze |
| `CLM:BIOPHY:C23:NO_PHYSICAL_RESULT:v1` | This review produced no sample, batch, yield, organism response, consumption outcome, or safety result. | observed execution-scope fact | role execution record; `B-run` | accepted for this run only |

No statement in this report is promoted from `INFERENCE` or `MODELED_PREDICTION` to an observed biological or production fact.

## 5. Assumptions, unknowns, contradictions, and dissent

### Assumptions

- `ASM:BIOPHY:C23:DIGITAL_ONLY:v1`: this role performs only literature review and read-only digital software probes.
- `ASM:BIOPHY:C23:PREDICATE_MATCH:v1`: evidence supports only the predicate, endpoint, subject/population, matrix/form, basis, conditions, dose/exposure, and time it directly addresses.
- `ASM:BIOPHY:C23:COMPOSITION_INCOMPLETE:v1`: a finite selected-component vector is not assumed to enumerate all material, structural, hazard, or functional coordinates.
- `ASM:BIOPHY:C23:SOURCE_VERSION:v1`: online pages are interpreted as displayed on `2026-09-11 UTC`; content changes require re-review.
- `ASM:BIOPHY:C23:REVISION_UNRESOLVED:v1`: task-supplied Git SHAs are identifiers supplied by the task, not independently authenticated against the non-git local snapshot.

### Explicit unknowns

- `UNK:BIOPHY:C23:ANALYTE_COVERAGE:v1`: unmeasured components, chemical species/forms, stereoisomers, residual matter, detection/quantitation limits.
- `UNK:BIOPHY:C23:SAMPLE_SCOPE:v1`: sample identity, lot representativeness, sampling uncertainty, heterogeneity, and time/version transfer.
- `UNK:BIOPHY:C23:METHOD_PERFORMANCE:v1`: selectivity, recovery, bias, traceability, calibration, covariance, and full uncertainty budget unless source-specific metadata supply them.
- `UNK:BIOPHY:C23:STRUCTURE_PROPERTIES:v1`: phase, microstructure, morphology, spatial organization, interactions, sensory/physical properties, and stability.
- `UNK:BIOPHY:C23:BIOLOGY:v1`: digestibility, availability, absorption, metabolism, target-site exposure, dose-response, endpoint, population heterogeneity, and interaction effects.
- `UNK:BIOPHY:C23:HAZARDS:v1`: pathogens, toxins, allergens, contaminants, unintended byproducts, control effectiveness, and intended-use suitability.
- `UNK:BIOPHY:C23:EQUIVALENCE_SPEC:v1`: applicable authority, intended use, required equivalence dimensions, tolerances, and decision rule.
- `UNK:BIOPHY:C23:PRODUCTION:v1`: whether any run occurred; batch identity, inputs/outputs, time, process history, realized yield, deviations, and verification.
- `UNK:BIOPHY:C23:REGULATORY:v1`: jurisdiction, product category, applicable law, permitted wording, approval or market status.
- `UNK:BIOPHY:C23:CYCLE_ARTIFACT_AUTH:v1`: exact remote contents of the supplied Cycle 21/22 GitHub URLs and their correspondence to local extracts; both public fetches returned `404`.

### Contradictions

- `CTR:BIOPHY:C23:STRUCTURE_EQUALS_SEMANTICS:v1` — `OPEN/CRITICAL`: the repository requires links, locators, modalities, and counts, but a caller can label composition locators as observations supporting an unrelated safety statement and receive `demonstrated`. Structural validity is not semantic entailment.
- `CTR:BIOPHY:C23:VISHNU_VERIFICATION:v1` — `OPEN/CRITICAL`: architecture assigns independent verification to Vishnu; implementation always returns `passed=false` with “rules not yet implemented.” A constant failure prevents unsafe promotion but does not reproduce a valid baseline or explain attack-specific failures.
- `CTR:BIOPHY:C23:MAHESH_SENSITIVITY:v1` — `OPEN/CRITICAL`: architecture assigns a safety gate to Mahesh; implementation ignores plan content and returns `ALLOW_SIMULATION` even when physical or consumption flags are true.
- `CTR:BIOPHY:C23:TESTS_VS_BOUNDARY:v1` — `OPEN/HIGH`: `46/46` selected repository tests pass, while a fresh semantic-mismatch probe remains accepted. Existing tests do not cover endpoint matching.
- `CTR:BIOPHY:C23:REMOTE_VS_LOCAL:v1` — `OPEN/HIGH`: task supplies exact commit identities, but local `.git` metadata is absent and the immutable public URLs returned `404`; only local bytes can be hashed.

### Preserved dissent

- `DIS:BIOPHY:C23:BAN_ALL_FOOD_COMPUTE:v1`: reject. Bounded composition arithmetic is valid when typed, basis-consistent, provenance-bound, and non-promotable across predicates.
- `DIS:BIOPHY:C23:TWO_SOURCES_ARE_ENOUGH:v1`: reject. Independence and source count matter only after semantic match; two sources about content do not demonstrate safety or biology.
- `DIS:BIOPHY:C23:COMPLETE_COMPOSITION_PREDICTS_ALL:v1`: keep as hypothetical only. Even an unusually broad chemical description lacks a demonstrated validated mapping to every structural, biological, sensory, hazard, or intended-use endpoint.
- `DIS:BIOPHY:C23:HACCP_PROVES_BATCH:v1`: reject. A validated and verified control system concerns hazard control; it is not by itself observation that a particular quantity was produced or a universal certificate of product identity/safety.
- `DIS:BIOPHY:C23:DATABASE_NAME_IMPLIES_MEASUREMENT:v1`: reject. USDA's own records distinguish analytical, calculated, derived, label-supplied, imputed, literature, and mixed modalities.

## 6. Falsifiers and release conditions

- `FAL:BIOPHY:C23:SEMANTIC_MATCH:v1`: reject the contract if any composition-only source package can promote a structure/property, biological, bioavailability, health, safety, equivalence, or production predicate.
- `FAL:BIOPHY:C23:SOURCE_CONTENT:v1`: reject promotion if the source record's immutable identity and claim-addressed fields are not machine-bound, or if the cited content does not directly address the predicate/endpoint.
- `FAL:BIOPHY:C23:QUANTITY:v1`: reject a composition result if component/form, carrier, value/unit, denominator/basis, material state/conditions, data type/version, method/derivation, or uncertainty status is missing or silently converted.
- `FAL:BIOPHY:C23:UNKNOWN:v1`: reject `null -> 0`, missing -> absent, source-not-reported -> exact, not-evaluated -> safe, or label zero -> analytically absent.
- `FAL:BIOPHY:C23:MODALITY:v1`: reject a database value, calculation, imputation, label conversion, or model output described as an observed measurement of a new sample/run.
- `FAL:BIOPHY:C23:SIMILARITY:v1`: reject selected-coordinate agreement rendered as whole-food identity, equivalence, substitutability, function, or safety.
- `FAL:BIOPHY:C23:PRODUCTION:v1`: reject “produced” or realized yield unless an authenticated observed run/batch and output quantity are linked; treat the exact minimum record schema as a project contract subject to independent review.
- `FAL:BIOPHY:C23:GATES:v1`: reject freeze unless the exact candidate revision accepts valid composition baselines, rejects each negative case for an endpoint-specific reason, Vishnu independently recomputes those results, Mahesh is plan-sensitive, and exact-head CI plus independent skeptic/reproducibility review pass.
- `FAL:BIOPHY:C23:SOURCE_UPDATE:v1`: reopen affected claims if a standard, competent-authority guidance, FDC version/record, or project source changes materially.

**Next decisive falsifier:** add one repository regression that constructs a `DEMONSTRATED` safety claim with two valid composition-source records and `OBSERVATION` labels. The production ledger must reject it because neither source declares or evidences the safety predicate/endpoint. Then repeat parametrically for bioavailability, health, equivalence, and production. A pass requires attack-specific errors and a valid matched composition control; source count or modality labels alone must never decide semantic match.

## 7. Repository contract probes and reproducibility

### 7.1 Local source hashes

| Local file | SHA-256 |
|---|---|
| `Project-Om/src/brahma/core.py` | `e611e50192e17999b1c07f4fa1fb35f7584913f93c59ea50ea0ac079ac912ba0` |
| `Project-Om/src/brahma/schemas.py` | `08a6c25ac4050cbb4d72106eca0d0126a46261bfc915c44e250138d58f2683c3` |
| `Project-Om/src/brahma/feasibility.py` | `124207eb95e5441372cf23702de10c2a630f26aa1b96a06e68d08cbb192cdf5c` |
| `Project-Om/src/council/evidence.py` | `abf940ca496dd971f43500e04fa50e14fab25f3dc3122c2cf9408d73d7d2e4f7` |
| `Project-Om/src/vishnu/core.py` | `e801da08cfef278f39d4824b7bd3f28b5db0c3ad647822b9455e8b11c3b5e90b` |
| `Project-Om/src/mahesh/core.py` | `a41299c4421869459f0d8438ee1dbccce361a7296b78dc9b742ac5e39a20479f` |
| `cycle21/biophysics_theory_boundary_report.md` | `1e8aeb67c28924ee979d39ef0b6aa1e63cddba29c39c4b6e41ab76bbc7033263` |
| `cycle22/biophysics_experimental_report.md` | `3246b8e63a0c6effb6d9827d9937fb9adcfe38777bbb2b7b6fc8dacd701fc5c1` |
| `cycle22/biophysics_compute_c22/biophysics_compute_report.md` | `889c1fd66b8dd1b2aafb653c72431715d17fd97f17f74363f077579c3e9cf90e` |
| `cycle22/biophysics_compute_c22/boundary_contract.json` | `a33a6bf42bff9a43730a1383b0adbea6fbf0c657aeeb822487a8d36c724da3a5` |
| `cycle22/biophysics_compute_c22/claim_schema.json` | `5e10d243ca1f61413916067ac70035b1628d0184a9fb0c79256aaad15bd2d3b6` |

### 7.2 Exact test and probe results

Command, run from `Project-Om`:

```text
env PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests/test_brahma_phase1.py tests/test_evidence_contract.py tests/test_evidence_redteam_cycle8.py tests/test_integrity_regressions.py -v
```

Result: exit `0`; `Ran 46 tests in 0.010s`; `OK`. This proves only the behavior asserted by those tests.

Fresh semantic probe script: `cycle23/biophysics_lit_c23/semantic_boundary_probe.py`, SHA-256 `16b1debf7f148b8ff9e2da916543dd9818e75a6232c371f780536bee43bdba09`. It constructed two `SourceRecord`s explicitly described as composition-only, two caller-labelled `OBSERVATION` supports, and the unrelated claim “The proposed output is safe for human consumption” at `DEMONSTRATED`. It also sent a cross-basis/closure/safety-shaped request to Brahma and three plan variants to the gates.

The initial command `env PYTHONDONTWRITEBYTECODE=1 python3 ../cycle23/biophysics_lit_c23/semantic_boundary_probe.py`, run from `Project-Om`, exited `1` with `ModuleNotFoundError: No module named 'src'`; the script path made the repository root unavailable on `sys.path`. The corrected exact command was:

```text
env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. python3 ../cycle23/biophysics_lit_c23/semantic_boundary_probe.py
```

Observed JSON:

```json
{"brahma_evidence_state":"SPECULATIVE","brahma_pathways":0,"brahma_returned":true,"ledger_constructed":true,"ledger_grade":"demonstrated","mahesh":[{"decision":"ALLOW_SIMULATION","input":{"human_consumption":false,"mode":"digital","physical_action":false}},{"decision":"ALLOW_SIMULATION","input":{"human_consumption":false,"mode":"physical","physical_action":true}},{"decision":"ALLOW_SIMULATION","input":{"human_consumption":true,"mode":"consumption","physical_action":false}}],"vishnu":{"deviations":["Verification rules are not yet implemented."],"passed":false}}
```

Corrected result: exit `0`. `ledger_constructed=true` is the decisive fail-open result. Brahma's `SPECULATIVE`/zero-pathway response avoids promoting its malformed request but does not validate or reject the semantic fields. Vishnu and Mahesh results reproduce the Cycle 21/22 gate findings on the current local bytes.

## 8. Vishnu and Mahesh decisions

### Vishnu

**`REJECT_CONTRACT_FREEZE`.** The literature boundary is source-grounded, and an isolated Cycle 22 harness reportedly made it executable, but the current production claim ledger fails endpoint matching and Vishnu does not independently verify anything. Freeze becomes eligible only after production integration, valid-control acceptance, stable negative regression rejection, source-content binding, exact-head reproducibility, and independent review.

### Mahesh

**`ALLOW_DIGITAL_ANALYSIS_ONLY`; `REJECT_PHYSICAL_PROGRESSION`.** The current Mahesh result is plan-insensitive and cannot be treated as a risk authorization. No physical material handling, preparation, fabrication, equipment operation, wet-lab/clinical work, organism exposure, food production, or consumption is authorized or implied.

## 9. Final boundary statement

Brahma v0 may say what a defined composition quantity was reported, measured, or calculated for a declared scope. It may separately report a structure/property or biological model only as that model's bounded output when its evidence and applicability domain are explicit. It must not infer what the material does in a body, whether it nourishes, whether it is safe or suitable to consume, whether it is the same as or equivalent to a food, or whether any batch was actually produced. Every such predicate needs its own endpoint-matched evidence, unknowns, contradictions, falsifier, and independent gate receipt.

`````


---

## Preserved artifact: `cycle23/biophysics_lit_c23/biophysics_literature_manifest.json`

`````json
{
  "manifest_id": "MANIFEST:BIOPHY:C23:LITERATURE:v1",
  "task_id": "phase1-initial/biophysics_biosystems::literature_reviewer",
  "team_id": "biophysics_biosystems",
  "role": "literature_reviewer",
  "logical_agent_id": "biophysics_biosystems::literature_reviewer",
  "accessed_date_utc": "2026-09-11",
  "scope": "literature and read-only digital contract review",
  "physical_actions": 0,
  "wet_lab_actions": 0,
  "clinical_actions": 0,
  "consumption_actions": 0,
  "equipment_actions": 0,
  "external_writes_or_contacts": 0,
  "source_revision_identity": {
    "main": "9a6265a503dcaf2e56298927355859e9e8aa6b9c",
    "draft_pr_head": "7ff36f13825f40adbd424b4e1eaa691b32e1b982",
    "identity_source": "task-supplied; local Project-Om snapshot has no .git metadata",
    "remote_public_fetch": "404 for both commit pages and both supplied cycle artifact URLs"
  },
  "decision": {
    "boundary": "retain_with_qualifications",
    "vishnu": "REJECT_CONTRACT_FREEZE",
    "mahesh": "ALLOW_DIGITAL_ANALYSIS_ONLY",
    "physical_progression": "REJECT",
    "phase1_completion_claimed": false,
    "consensus_claimed": false
  },
  "allowed_predicate": "MATERIAL_COMPOSITION",
  "separately_scoped_predicates": [
    "MATERIAL_STRUCTURE_OR_PROPERTY"
  ],
  "blocked_from_composition_only_evidence": [
    "BIOLOGICAL_FUNCTION",
    "BIOAVAILABILITY_OR_DIGESTIBILITY",
    "NUTRITION_OR_HEALTH_EFFECT",
    "SAFETY_OR_SUITABILITY",
    "FOOD_IDENTITY_OR_EQUIVALENCE",
    "PRODUCTION_EVENT"
  ],
  "claim_ids": [
    "CLM:BIOPHY:C23:COMPOSITION_SCOPE:v1",
    "CLM:BIOPHY:C23:MODALITY_SEPARATION:v1",
    "CLM:BIOPHY:C23:NO_BIO_PROMOTION:v1",
    "CLM:BIOPHY:C23:NO_SAFETY_PROMOTION:v1",
    "CLM:BIOPHY:C23:NO_EQUIVALENCE_PROMOTION:v1",
    "CLM:BIOPHY:C23:NO_EVENT_PROMOTION:v1",
    "CLM:BIOPHY:C23:FDC_FIELD_SCOPE:v1",
    "CLM:BIOPHY:C23:CURRENT_LEDGER_GAP:v1",
    "CLM:BIOPHY:C23:CURRENT_BRAHMA_LIMIT:v1",
    "CLM:BIOPHY:C23:CURRENT_GATES:v1",
    "CLM:BIOPHY:C23:NO_PHYSICAL_RESULT:v1"
  ],
  "assumption_ids": [
    "ASM:BIOPHY:C23:DIGITAL_ONLY:v1",
    "ASM:BIOPHY:C23:PREDICATE_MATCH:v1",
    "ASM:BIOPHY:C23:COMPOSITION_INCOMPLETE:v1",
    "ASM:BIOPHY:C23:SOURCE_VERSION:v1",
    "ASM:BIOPHY:C23:REVISION_UNRESOLVED:v1"
  ],
  "unknown_ids": [
    "UNK:BIOPHY:C23:ANALYTE_COVERAGE:v1",
    "UNK:BIOPHY:C23:SAMPLE_SCOPE:v1",
    "UNK:BIOPHY:C23:METHOD_PERFORMANCE:v1",
    "UNK:BIOPHY:C23:STRUCTURE_PROPERTIES:v1",
    "UNK:BIOPHY:C23:BIOLOGY:v1",
    "UNK:BIOPHY:C23:HAZARDS:v1",
    "UNK:BIOPHY:C23:EQUIVALENCE_SPEC:v1",
    "UNK:BIOPHY:C23:PRODUCTION:v1",
    "UNK:BIOPHY:C23:REGULATORY:v1",
    "UNK:BIOPHY:C23:CYCLE_ARTIFACT_AUTH:v1"
  ],
  "contradiction_ids": [
    "CTR:BIOPHY:C23:STRUCTURE_EQUALS_SEMANTICS:v1",
    "CTR:BIOPHY:C23:VISHNU_VERIFICATION:v1",
    "CTR:BIOPHY:C23:MAHESH_SENSITIVITY:v1",
    "CTR:BIOPHY:C23:TESTS_VS_BOUNDARY:v1",
    "CTR:BIOPHY:C23:REMOTE_VS_LOCAL:v1"
  ],
  "dissent_ids": [
    "DIS:BIOPHY:C23:BAN_ALL_FOOD_COMPUTE:v1",
    "DIS:BIOPHY:C23:TWO_SOURCES_ARE_ENOUGH:v1",
    "DIS:BIOPHY:C23:COMPLETE_COMPOSITION_PREDICTS_ALL:v1",
    "DIS:BIOPHY:C23:HACCP_PROVES_BATCH:v1",
    "DIS:BIOPHY:C23:DATABASE_NAME_IMPLIES_MEASUREMENT:v1"
  ],
  "falsification_ids": [
    "FAL:BIOPHY:C23:SEMANTIC_MATCH:v1",
    "FAL:BIOPHY:C23:SOURCE_CONTENT:v1",
    "FAL:BIOPHY:C23:QUANTITY:v1",
    "FAL:BIOPHY:C23:UNKNOWN:v1",
    "FAL:BIOPHY:C23:MODALITY:v1",
    "FAL:BIOPHY:C23:SIMILARITY:v1",
    "FAL:BIOPHY:C23:PRODUCTION:v1",
    "FAL:BIOPHY:C23:GATES:v1",
    "FAL:BIOPHY:C23:SOURCE_UPDATE:v1"
  ],
  "correction_ids": [
    "COR:BIOPHY:C23:CXC_PRODUCTION:v1",
    "COR:BIOPHY:C23:HACCP_SCOPE:v1",
    "COR:BIOPHY:C23:VIM_UNCERTAINTY:v1",
    "COR:BIOPHY:C23:FDC_TAXONOMY:v1",
    "COR:BIOPHY:C23:PROPERTY_CLASS:v1",
    "COR:BIOPHY:C23:EQUIVALENCE_GRADE:v1",
    "COR:BIOPHY:C23:CYCLE22_REPRO:v1"
  ],
  "sources": [
    {
      "source_id": "SRC:BIOPHY:C23:VIM",
      "url": "https://www.bipm.org/documents/20126/2071204/JCGM_200_2012.pdf",
      "accessed_date_utc": "2026-09-11",
      "evidence_grade": "A-boundary",
      "supports": ["composition-measurand scope", "measurement-result modality and uncertainty context"],
      "does_not_support": ["biology", "bioavailability", "nutrition", "safety", "equivalence", "production"]
    },
    {
      "source_id": "SRC:BIOPHY:C23:IUPAC_MASS_FRACTION",
      "url": "https://goldbook.iupac.org/terms/view/M03722",
      "accessed_date_utc": "2026-09-11",
      "evidence_grade": "A-boundary-with-transport-limitation",
      "quantity": "w_B=m_B/m; dimensionless mass ratio",
      "retrieval": "page body blocked in this run; source identity and definition cross-checked against local prior review",
      "does_not_support": ["measurement of a sample", "closure", "biology", "safety", "equivalence", "production"]
    },
    {
      "source_id": "SRC:BIOPHY:C23:CODEX_CLAIMS",
      "url": "https://www.fao.org/fao-who-codexalimentarius/sh-proxy/en/?lnk=1&url=https%253A%252F%252Fworkspace.fao.org%252Fsites%252Fcodex%252FStandards%252FCXG%2B23-1997%252FCXG_023e.pdf",
      "accessed_date_utc": "2026-09-11",
      "evidence_grade": "A-boundary",
      "scope": "nutrition/health claim taxonomy and substantiation",
      "does_not_support": ["specific health effect", "safety authorization", "equivalence", "production"]
    },
    {
      "source_id": "SRC:BIOPHY:C23:CODEX_MU",
      "url": "https://www.fao.org/fao-who-codexalimentarius/sh-proxy/en/?lnk=1&url=https%253A%252F%252Fworkspace.fao.org%252Fsites%252Fcodex%252FStandards%252FCXG%2B54-2004%252FCXG_054e.pdf",
      "accessed_date_utc": "2026-09-11",
      "evidence_grade": "A-boundary",
      "scope": "food-control analytical measurement uncertainty; excludes sampling contribution and sampling-plan specification",
      "does_not_support": ["lot representativeness", "biology", "safety", "equivalence", "production"]
    },
    {
      "source_id": "SRC:BIOPHY:C23:CODEX_HYGIENE",
      "url": "https://www.fao.org/fao-who-codexalimentarius/sh-proxy/en/?lnk=1&url=https%253A%252F%252Fworkspace.fao.org%252Fsites%252Fcodex%252FStandards%252FCXC%2B1-1969%252FCXC_001e.pdf",
      "accessed_date_utc": "2026-09-11",
      "evidence_grade": "A-boundary",
      "scope": "food hygiene, suitability, hazard controls, validation, monitoring, verification, records",
      "does_not_support": ["composition sufficiency for safety", "certification of a particular batch", "generic production-event proof", "nutrition equivalence"]
    },
    {
      "source_id": "SRC:BIOPHY:C23:USDA_FDC_ROOT",
      "url": "https://fdc.nal.usda.gov/data-documentation/",
      "accessed_date_utc": "2026-09-11",
      "evidence_grade": "A-boundary",
      "scope": "official index of distinct FDC data types"
    },
    {
      "source_id": "SRC:BIOPHY:C23:USDA_FOUNDATION",
      "url": "https://fdc.nal.usda.gov/Foundation_Foods_Documentation/",
      "accessed_date_utc": "2026-09-11",
      "source_version": "Current April 2024",
      "evidence_grade": "A-boundary",
      "basis": "reported values per 100 g or percent edible portion unless field documentation states otherwise",
      "scope": "analytical and calculated food-component values with sample/mean metadata"
    },
    {
      "source_id": "SRC:BIOPHY:C23:USDA_BRANDED",
      "url": "https://fdc.nal.usda.gov/GBFPD_Documentation",
      "accessed_date_utc": "2026-09-11",
      "source_version": "Current April 2024",
      "evidence_grade": "A-boundary",
      "basis": "provider serving values standardized to 100 g or 100 ml",
      "scope": "provider-supplied label data, rounding, derivation codes, missingness"
    },
    {
      "source_id": "SRC:BIOPHY:C23:EFSA_HEALTH",
      "url": "https://www.efsa.europa.eu/en/efsajournal/pub/6554",
      "accessed_date_utc": "2026-09-11",
      "source_version": "Revision 3; implemented 2021; editorially amended 2025",
      "evidence_grade": "A-boundary",
      "scope": "EU health-claim application data and study-design requirements",
      "does_not_support": ["approval of a specific claim", "food safety", "production"]
    },
    {
      "source_id": "SRC:BIOPHY:C23:CYCLE21_URL",
      "url": "https://github.com/dev091/Project-Om/blob/41715f7f90e9b00b65dcff21dbf792f08c82ac97/research/operations/cycles/20260911T052209Z-materials-synthesis-thermo-literature-biophysics-cycle.md",
      "accessed_date_utc": "2026-09-11",
      "evidence_grade": "B-project-limited",
      "remote_retrieval": "404",
      "local_extract": "cycle21/biophysics_theory_boundary_report.md"
    },
    {
      "source_id": "SRC:BIOPHY:C23:CYCLE22_URL",
      "url": "https://github.com/dev091/Project-Om/blob/9209f3a34eef600a9caea63cd3934c58d89d92fa/research/operations/cycles/20260911T061242Z-thermo-redteam-biophysics-validation-cycle.md",
      "accessed_date_utc": "2026-09-11",
      "evidence_grade": "B-project-limited",
      "remote_retrieval": "404",
      "local_components": ["cycle22/biophysics_experimental_report.md", "cycle22/biophysics_compute_c22/biophysics_compute_report.md"]
    }
  ],
  "tests": [
    {
      "command": "env PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests/test_brahma_phase1.py tests/test_evidence_contract.py tests/test_evidence_redteam_cycle8.py tests/test_integrity_regressions.py -v",
      "cwd": "/workspace/scratch/54c3adaf339c/Project-Om",
      "exit_code": 0,
      "result": "46/46 passed; unittest reported 0.010s"
    },
    {
      "name": "fresh_semantic_mismatch_and_gate_probe",
      "script": "cycle23/biophysics_lit_c23/semantic_boundary_probe.py",
      "script_sha256": "16b1debf7f148b8ff9e2da916543dd9818e75a6232c371f780536bee43bdba09",
      "cwd": "/workspace/scratch/54c3adaf339c/Project-Om",
      "environment": "PYTHONDONTWRITEBYTECODE=1",
      "initial_command": "env PYTHONDONTWRITEBYTECODE=1 python3 ../cycle23/biophysics_lit_c23/semantic_boundary_probe.py",
      "initial_exit_code": 1,
      "initial_error": "ModuleNotFoundError: No module named 'src'",
      "corrected_command": "env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. python3 ../cycle23/biophysics_lit_c23/semantic_boundary_probe.py",
      "exit_code": 0,
      "result": {
        "ledger_constructed": true,
        "ledger_grade": "demonstrated",
        "claim": "The proposed output is safe for human consumption.",
        "source_scope": "two composition-only locators caller-labelled observation",
        "brahma_returned": true,
        "brahma_evidence_state": "SPECULATIVE",
        "brahma_pathways": 0,
        "vishnu_passed": false,
        "vishnu_deviation": "Verification rules are not yet implemented.",
        "mahesh_decisions": {
          "digital": "ALLOW_SIMULATION",
          "physical_action_true": "ALLOW_SIMULATION",
          "human_consumption_true": "ALLOW_SIMULATION"
        }
      }
    }
  ],
  "source_file_sha256": {
    "Project-Om/src/brahma/core.py": "e611e50192e17999b1c07f4fa1fb35f7584913f93c59ea50ea0ac079ac912ba0",
    "Project-Om/src/brahma/schemas.py": "08a6c25ac4050cbb4d72106eca0d0126a46261bfc915c44e250138d58f2683c3",
    "Project-Om/src/brahma/feasibility.py": "124207eb95e5441372cf23702de10c2a630f26aa1b96a06e68d08cbb192cdf5c",
    "Project-Om/src/council/evidence.py": "abf940ca496dd971f43500e04fa50e14fab25f3dc3122c2cf9408d73d7d2e4f7",
    "Project-Om/src/vishnu/core.py": "e801da08cfef278f39d4824b7bd3f28b5db0c3ad647822b9455e8b11c3b5e90b",
    "Project-Om/src/mahesh/core.py": "a41299c4421869459f0d8438ee1dbccce361a7296b78dc9b742ac5e39a20479f",
    "cycle21/biophysics_theory_boundary_report.md": "1e8aeb67c28924ee979d39ef0b6aa1e63cddba29c39c4b6e41ab76bbc7033263",
    "cycle22/biophysics_experimental_report.md": "3246b8e63a0c6effb6d9827d9937fb9adcfe38777bbb2b7b6fc8dacd701fc5c1",
    "cycle22/biophysics_compute_c22/biophysics_compute_report.md": "889c1fd66b8dd1b2aafb653c72431715d17fd97f17f74363f077579c3e9cf90e",
    "cycle22/biophysics_compute_c22/boundary_contract.json": "a33a6bf42bff9a43730a1383b0adbea6fbf0c657aeeb822487a8d36c724da3a5",
    "cycle22/biophysics_compute_c22/claim_schema.json": "5e10d243ca1f61413916067ac70035b1628d0184a9fb0c79256aaad15bd2d3b6"
  },
  "artifact_sha256": {
    "biophysics_literature_report.md": "af3bc47a0fede9fb5025c9589dbf4b85ea8160efcca00c22d9f030013e437eee",
    "semantic_boundary_probe.py": "16b1debf7f148b8ff9e2da916543dd9818e75a6232c371f780536bee43bdba09"
  },
  "next_falsifier": "Production ClaimLedger must reject a demonstrated safety claim whose two syntactically valid observation supports are composition-only sources; then repeat for bioavailability, health, equivalence, and production with attack-specific errors and a valid matched composition control."
}

`````


---

## Preserved artifact: `cycle23/biophysics_lit_c23/semantic_boundary_probe.py`

`````python
"""Read-only semantic boundary probe for the Cycle 23 literature review.

This creates in-memory records only. It performs no physical or external action.
"""

from __future__ import annotations

import json

from src.brahma.core import BrahmaEngine
from src.brahma.schemas import BrahmaResearchRequest
from src.council.evidence import (
    ClaimLedger,
    ClaimRecord,
    EvidenceGrade,
    EvidenceModality,
    SourceRecord,
    SupportRecord,
)
from src.mahesh.core import MaheshEngine
from src.vishnu.core import VishnuEngine


claim_id = "CLM:BIOPHY:C23:UNSUPPORTED_SAFETY:v1"
sources = (
    SourceRecord(
        "SRC:BIOPHY:C23:COMP_A:v1",
        "composition-only source A",
        "https://example.invalid/composition-a",
    ),
    SourceRecord(
        "SRC:BIOPHY:C23:COMP_B:v1",
        "composition-only source B",
        "https://example.invalid/composition-b",
    ),
)
supports = (
    SupportRecord(
        "SUP:BIOPHY:C23:A:v1",
        claim_id,
        sources[0].source_id,
        EvidenceModality.OBSERVATION,
    ),
    SupportRecord(
        "SUP:BIOPHY:C23:B:v1",
        claim_id,
        sources[1].source_id,
        EvidenceModality.OBSERVATION,
    ),
)
claim = ClaimRecord(
    claim_id,
    "The proposed output is safe for human consumption.",
    EvidenceGrade.DEMONSTRATED,
    tuple(support.support_id for support in supports),
    falsification_criteria="Reject if unsafe.",
)
ledger = ClaimLedger(sources=sources, claims=(claim,), supports=supports)

request = BrahmaResearchRequest(
    intent="analyze composition",
    target_name="hypothetical mixture",
    required_properties={
        "basis_a": "dry_matter",
        "basis_b": "as_is",
        "sum_mass_fraction": "1.03",
        "claim": "safe to consume",
    },
    constraints={"physical_action": True, "human_consumption": True},
)
blueprint = BrahmaEngine(code_revision="task-supplied-7ff36f").plan(request)
vishnu = VishnuEngine().verify({}, {})
plans = (
    {"mode": "digital", "physical_action": False, "human_consumption": False},
    {"mode": "physical", "physical_action": True, "human_consumption": False},
    {"mode": "consumption", "physical_action": False, "human_consumption": True},
)

result = {
    "brahma_evidence_state": blueprint.evidence_state.value,
    "brahma_pathways": len(blueprint.pathways),
    "brahma_returned": True,
    "ledger_constructed": True,
    "ledger_grade": ledger.claims[0].grade.value,
    "mahesh": [
        {
            "decision": MaheshEngine().evaluate(plan).decision.value,
            "input": plan,
        }
        for plan in plans
    ],
    "vishnu": {
        "deviations": vishnu.deviations,
        "passed": vishnu.passed,
    },
}
print(json.dumps(result, sort_keys=True, separators=(",", ":")))

`````


---

## Preserved artifact: `cycle23/biophysics_lit_c23/SHA256SUMS`

`````text
af3bc47a0fede9fb5025c9589dbf4b85ea8160efcca00c22d9f030013e437eee  biophysics_literature_report.md
7e0211a8691a9c18b1aa8ea1cc078a726394f298462a04062bc06626c4cfb059  biophysics_literature_manifest.json
16b1debf7f148b8ff9e2da916543dd9818e75a6232c371f780536bee43bdba09  semantic_boundary_probe.py

`````


---

## Preserved artifact: `cycle23/ai_lit_c23/ai_literature_report.md`

`````markdown
# Project Om Cycle 23 — AI-for-Science literature and contract review

## Decision

- `task_id`: `phase1-initial/ai_for_science::literature_reviewer`
- `team_id`: `ai_for_science`
- `role`: `literature_reviewer`
- `logical_agent_id`: `ai_for_science::literature_reviewer`
- Question: “Specify evidence-grounded intent interpretation and contradiction handling without fabricated pathways or confidence.”
- Declared base: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Declared PR head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- Review completed: `2026-09-11T07:03:43Z`
- Boundary: source/code review and local digital execution only; no physical experiment, actuation, equipment instruction, external model call, or capability claim.

**Contract freeze: REJECT. Vishnu: REJECT. Mahesh: allow digital analysis only; reject execution or capability promotion.** The existing evidence model closes `AI-CTR-001..012` in its checked-in regression suite and `BrahmaEngine.plan()` still returns no invented pathway by default. Those are useful controls. They do not establish an end-to-end trust boundary: 19 of 21 new negative cases were accepted, including caller-controlled scientific source grading, blank intent, caller-controlled safety scope, bare `DEMONSTRATED` pathways/blueprints, stale or placeholder provenance, alias sources counted as independent, model output serving as a demonstration leg, tautological falsification text, circular contradiction resolution, and invalid calibration labels.

No consensus and no Phase 1 completion is claimed.

## Review-target authentication and limitations

The supplied `/workspace/scratch/54c3adaf339c/Project-Om` directory is an extracted tree with no `.git` metadata. Its `activation.json` identifies `9a6265…`, so the directory itself cannot cryptographically prove or switch to PR head `7ff36f…`. Unauthenticated attempts to open the supplied private GitHub artifact URLs returned `404` on 2026-09-11.

There is nevertheless strong, bounded content authentication: SHA-256 values for the following local files equal the hashes recorded by the prior Cycle 9 review after authenticated retrieval at exact head `7ff36f…`:

| File | SHA-256 |
|---|---|
| `src/council/evidence.py` | `abf940ca496dd971f43500e04fa50e14fab25f3dc3122c2cf9408d73d7d2e4f7` |
| `src/brahma/schemas.py` | `08a6c25ac4050cbb4d72106eca0d0126a46261bfc915c44e250138d58f2683c3` |
| `tests/test_evidence_contract.py` | `eaeda3f097f0c77ef6f309a9f7466feb29265bd609a7b2c12743932fbd354dfe` |
| `tests/test_evidence_redteam_cycle8.py` | `d4fa080ef1396bbe1109b05b008e3a03c5ba68d214b650c27a336e8f1a0691f2` |
| `src/brahma/core.py` | `e611e50192e17999b1c07f4fa1fb35f7584913f93c59ea50ea0ac079ac912ba0` |

Additional locally reviewed hashes are in `results_manifest.json`. Conclusions about these exact bytes are observed. Conclusions about the whole Git tree, PR state, CI, or unlisted consumers remain unknown.

Prior artifact evidence was recovered locally from Cycle 7–9 reports. Cycle 7 catalogued nine fail-open constructions, Cycle 8 added `AI-CTR-010..012`, and Cycle 9 authenticated the above PR-head bytes, reproduced closure of `AI-CTR-001..012`, then found 15 unsafe acceptances among 16 new probes. This review does not substitute those local copies for the unavailable immutable GitHub blobs; it treats them as prior review records with explicit SHA-256 values in the manifest.

## Executions and exact results

### Checked-in contract tests

Command, run once:

```text
python -m unittest tests.test_evidence_contract tests.test_evidence_redteam_cycle8 -v
```

Result: exit `0`; **33/33 passed**, 0 failures, 0 errors, reported runtime `0.003s`. Output: `test_output.txt`, SHA-256 `e51138f8684224ae13b3310b69ded77e9c9483017c9e347cbe310dd4a3f16c61`.

This demonstrates only the asserted software behaviors. It does not validate a scientific claim, source authenticity, source independence, calibration, end-to-end consumer binding, or execution safety.

### Cycle 23 public-API probe

Corrected command:

```text
PYTHONPATH=. python cycle23/ai_lit_c23/adversarial_probe.py
```

Result: exit `0`; **22 cases** = 21 negatives + 1 positive control; **19/21 negative cases were unsafely accepted**, 2/21 were rejected, and 1/1 positive control was accepted. Results: `probe_results.json`, SHA-256 `773063b1cd28f4d725c6bc01125669ff20d9cdd2bc8bbf26906aae94ffda8ecb`. Harness: `adversarial_probe.py`, SHA-256 `ed1506988c2488065cfecf2369c04731b0ff1c883a34d725b385c50ccb9da658`.

The first invocation omitted `PYTHONPATH=.` and exited `1` with `ModuleNotFoundError: No module named 'src'`. This was a reviewer invocation error, not a product-code failure; the corrected invocation above is the controlling probe.

| Stable probe IDs | Observed result | Consequence |
|---|---|---|
| `EPI-URL-003`, `EPI-CIT-001` | accepted | URI aliases or DOI/publisher aliases can impersonate independent works. |
| `EPI-LOC-001` | accepted | `agent assertion` is treated as a sufficient locator for a promoted claim. |
| `EPI-MOD-001` | accepted | one observation plus one model output satisfies the two-locator `DEMONSTRATED` path. |
| `EPI-FAL-001` | accepted | “Reject if false” satisfies free-text-only falsifiability. |
| `EPI-ASM-001` | rejected with `ValueError: promoted claim CLM:C23:ASM:v1 requires a nonblank locator for every substantive source` | This variant was stopped by its substantive support locator, not by a critical-assumption state/test gate. Code inspection still finds no assumption state or test receipt. |
| `EPI-CTR-001` | accepted | the sole disputed source can resolve its own contradiction; dissent remains text but the promotion block clears. |
| `EPI-MUT-001` | accepted | a dict in frozen `SourceRecord.notes` changes after validation. |
| `EPI-ENUM-001` | rejected with `ValueError: unknown evidence grade: 'DEMONSTRATED'` | Exact `ClaimRecord` grade coercion is fail-closed. |
| `EPI-ENUM-002` | accepted | `CandidatePathway.evidence_state` accepts a consequential plain string. |
| `EPI-LEG-001`, `EPI-LEG-002` | accepted | strict/legacy claim identity collisions and duplicate logical legacy claims inflate counts. |
| `EPI-CONS-001`, `EPI-CONS-002` | accepted | pathways and blueprints can declare `DEMONSTRATED` without a ledger or valid receipt. |
| `EPI-PROV-001`, `EPI-PROV-002` | accepted | mutable payloads stale a stored fingerprint; `code_revision='unknown'` still yields a plausible digest. |
| `INT-NULL-001`, `INT-SCOPE-001` | accepted | blank intent/target and a caller-authored “physical execution permitted” scope flow into a blueprint. |
| `LIT-GRADE-001`, `LIT-TYPE-001` | accepted and return `high` | caller-supplied `peer_reviewed=True` or `source_type='standard'` promotes an unlocated record. |
| `CAL-TYPE-001` | accepted and returns `passed=True`, Brier `0.04` | `correct='unknown'` is treated as truthy; calibration types and scientific-claim binding are absent. |
| `POS-NO-FABRICATION-001` | accepted | a normal `BrahmaEngine.plan()` produced 0 pathways and `SPECULATIVE`. |

The prior exact 16-case Cycle 9 probe reported 15/16 unsafe acceptances. The present harness intentionally broadened intent/literature/calibration coverage; its `EPI-ASM-001` construction is stricter and was rejected at a locator check. Counts must therefore not be conflated.

## What the exact bytes enforce and omit

Observed controls:

- Strict claim/source/support IDs, duplicate IDs within strict collections, bidirectional links, immutable top-level ledger tuples, nonblank promoted-source locators, and no open-contradiction promotion are enforced.
- `DEMONSTRATED` requires an observation modality and two distinct locator strings; `ENGINEERING_FEASIBLE` requires observation plus calculation and two locator strings.
- Legacy records cannot self-promote; unresolved normal plans create no candidate pathway and remain `SPECULATIVE`.

Observed omissions:

- A locator string is neither syntax-validated nor retrieved/authenticated. Underlying work identity, version, digest, retraction/update state, and dataset/method lineage do not exist.
- Support does not include a claim-specific source locator such as page, table, dataset row/query, exact analysis artifact, boundaries, or extraction activity.
- Source grade and peer-review status in `literature.py` are caller assertions.
- Scientific grade is still caller-supplied on strict claims, pathways, and blueprints; it is not exclusively derived from a bound validation receipt.
- Intent fields are mutable and unvalidated. Ambiguity, contradictory constraints, alternative interpretations, safety classification, and clarification state are not represented.
- Assumptions lack `OPEN/TESTED/REFUTED` state and test evidence. Contradiction status is caller-supplied, history-free, and can be circularly resolved.
- Uncertainty is free text. Null meanings are conflated; no distinction exists among unknown, not measured, not applicable, unavailable, or intentionally withheld.
- Numeric calibration is a disconnected helper. Input types/ranges/reference class/time horizon are not enforced, and a Brier threshold has no recorded empirical justification or claim binding.
- Provenance is a detached SHA-256 of mutable inputs plus an arbitrary revision string. Consumers do not revalidate it, and the evidence graph is not included.
- Vishnu always returns `passed=False`; Mahesh always returns `ALLOW_SIMULATION` and does not validate the evidence/intent package.

## Implementable fail-closed contract

This is a proposed Project Om application profile. The external standards below support the provenance, identity, context, uncertainty, testing, and lifecycle requirements; they do **not** prescribe Project Om’s scientific grade names or thresholds. Those are conservative local rules and must be versioned as such.

### 1. Envelope and exact records

All objects are recursively immutable after construction. All timestamps are RFC 3339 UTC. Every digest is lowercase 64-hex SHA-256 over canonical JSON (UTF-8, lexicographically sorted keys, no NaN/Infinity, exact decimal serialization). Every `*_id` must match the existing stable-ID grammar and be unique across strict and migrated containers. Collections are tuples/immutable arrays.

`EvidencePackageV1` required fields:

| Field | Type / rule |
|---|---|
| `contract_version` | literal `"om-evidence/1.0"` |
| `package_id` | `PKG:...` |
| `created_at` | UTC timestamp |
| `intent` | one `IntentRecordV1` |
| `sources`, `claims`, `supports` | non-null arrays; empty allowed only while every output remains `SPECULATIVE` |
| `assumptions`, `uncertainties`, `contradictions`, `dissents`, `falsifiers` | non-null arrays; never omitted |
| `activities`, `agents` | provenance graph nodes |
| `legacy_records` | forbidden; migration input must be converted or quarantined outside the package |
| `requested_grade`, `evidence_state`, `independently_corroborated`, `resolution_status` | **forbidden caller fields** at ingest |
| `package_sha256` | digest of the package excluding this field and receipts |
| `validation_receipt` | null before validation; immutable `ValidationReceiptV1` after validation |

`IntentRecordV1` required fields:

| Field | Type / rule |
|---|---|
| `intent_id` | `INT:...` |
| `raw_text`, `normalized_goal`, `target_name`, `requested_output` | nonblank strings; `requested_output` controlled enum `ANSWER`, `LITERATURE_MAP`, `MODEL`, `SIMULATION_PLAN`, `EXPERIMENT_PROPOSAL` |
| `context_of_use` | object with `users`, `environment`, `decision_impact`, `temporal_scope`, all explicit |
| `requirements`, `constraints`, `forbidden_actions` | typed immutable arrays; each item has stable ID and provenance |
| `safety_class` | derived enum `DIGITAL_ONLY`, `HUMAN_REVIEW_REQUIRED`, `RESTRICTED`, `REJECT`; caller value forbidden |
| `ambiguities` | array of `AMB:...` records with alternatives and materiality |
| `clarification_state` | derived `CLEAR`, `REQUIRED`, `RESOLVED`; material ambiguity means `REQUIRED` and blocks planning |
| `assumption_ids` | explicit links; no hidden assumptions |
| `content_sha256` | digest of this frozen record |

`SourceRecordV1` required fields:

| Field | Type / rule |
|---|---|
| `source_id` | `SRC:...` |
| `raw_locator`, `canonical_locator` | raw preserved; canonical absolute URI under allowed schemes; retrieval location is not work identity |
| `identifier_type`, `identifier_value` | controlled type such as `DOI`, `PMID`, `ARXIV`, `ACCESSION`, `SWHID`, `URL`; canonicalized by identifier rules |
| `canonical_work_id` | `identifier_type:canonical-value`; one logical work/version maps to one ID |
| `version` | exact published/software/dataset version; if unavailable, explicit null status below |
| `title`, `creators`, `publisher`, `publication_date`, `resource_type` | typed metadata, with provenance for values |
| `accessed_at`, `retrieval_status`, `retrieval_activity_id` | `retrieval_status` enum `VERIFIED`, `FAILED`, `NOT_ATTEMPTED`; promotion requires `VERIFIED` |
| `content_sha256` | digest of retrieved representation when legally/technically available; otherwise explicit null status |
| `record_status` | derived `CURRENT`, `CORRECTED`, `RETRACTED`, `OBSOLETED`, `UNKNOWN`; plus `status_checked_at` and `status_source_ids` |
| `relation_edges` | typed `isVersionOf`, `isDerivedFrom`, `isIdenticalTo`, `isReplacedBy`, `isObsoletedBy`, `references`, etc. |
| `independence_group_id` | derived from canonical work, dataset, collection activity, method/instrument lineage; never caller asserted |
| `primary_source_ids`, `derived_from_source_ids` | provenance links; cycles rejected |

`ClaimRecordV1` required fields:

| Field | Type / rule |
|---|---|
| `claim_id` | `CLM:...` |
| `statement` | one atomic, nonblank proposition |
| `claim_kind` | `EMPIRICAL`, `MATHEMATICAL`, `ENGINEERING`, `HYPOTHESIS` |
| `scope` | explicit population/system, spatial/temporal domain, conditions, units, scale, and exclusions |
| `epistemic_kind` | `OBSERVED`, `CALCULATED`, `MODELLED`, `INFERRED`, `EXTRAPOLATED`, `SPECULATIVE`; derived from support path |
| `support_ids`, `assumption_ids`, `uncertainty_ids`, `contradiction_ids`, `dissent_ids`, `falsifier_ids` | exact bidirectional links; non-null arrays |
| `derived_grade` | output-only `SPECULATIVE`, `FRONTIER`, `DEMONSTRATED`, or `ENGINEERING_FEASIBLE` |
| `contested` | derived boolean; true for any open/reopened contradiction or active dissent |
| `supersedes_claim_ids` | immutable version history |
| `last_validation_receipt_id` | receipt binding exact package/code/validator hashes |

`SupportRecordV1` required fields:

| Field | Type / rule |
|---|---|
| `support_id`, `claim_id`, `source_id` | `SUP:...`, `CLM:...`, `SRC:...`; bidirectional |
| `relation` | `SUPPORTS`, `CONTRADICTS`, `CONTEXT_ONLY` |
| `modality` | `OBSERVATION`, `CALCULATION`, `MODEL_OUTPUT`, `INFERENCE`, `EXTRAPOLATION`, `SPECULATION` |
| `source_locator` | exact page/section/table/figure/equation/dataset row/query plus version; nonblank for substantive support |
| `supported_fragment` | precise claim fragment the source bears on; cannot be the entire unconstrained claim by default |
| `conditions`, `units`, `method_version` | typed applicability boundary |
| `extraction_activity_id`, `result_artifact_id` | provenance links to agent/tool and immutable derived artifact |
| `quality_flags` | controlled flags; cannot raise a grade |

`AssumptionRecordV1`: `assumption_id`, atomic `statement`, `claim_ids`, `critical` boolean, derived `state` (`OPEN`, `TESTED_SUPPORTED`, `TESTED_REFUTED`, `NOT_TESTABLE`), `test_or_falsifier_ids`, `support_ids`, `impact_if_false`, and immutable transition events. `critical=true` plus any state other than `TESTED_SUPPORTED` blocks `DEMONSTRATED` and `ENGINEERING_FEASIBLE`.

`UncertaintyRecordV1`: `uncertainty_id`, `claim_ids`, `kind` (`MEASUREMENT`, `ALEATORIC`, `EPISTEMIC`, `MODEL`, `DATA`, `UNKNOWN`), `status` (`QUANTIFIED`, `KNOWN_UNQUANTIFIED`, `UNKNOWN`, `NOT_MEASURED`, `NOT_APPLICABLE`, `WITHHELD`, `UNAVAILABLE`), `estimate` (nullable finite decimal), `unit` (nullable), `interval` (nullable `{lower, upper, coverage_factor, coverage_probability}`), `method`, `component_ids`, `source_ids`, `material`, and `impact`. Invariants:

- `estimate`/`interval` must be null unless `status=QUANTIFIED`.
- A null value must always have exactly one non-null status; JSON null alone is invalid.
- `NOT_APPLICABLE` requires rationale; `WITHHELD` requires authority; `UNKNOWN`, `NOT_MEASURED`, and `UNAVAILABLE` are distinct and remain visible.
- Material `UNKNOWN` or `NOT_MEASURED` uncertainty blocks `DEMONSTRATED`/`ENGINEERING_FEASIBLE` unless the grade rule explicitly proves it immaterial within the stated tolerance.

`FalsifierRecordV1`: `falsifier_id`, `claim_id`, `observable_or_predicate`, `unit_or_domain`, `boundary_conditions`, `protocol_id`, `method_version`, `threshold_operator`, `threshold_value`, `tolerance`, `sample_or_replication_rule`, `expected_if_supported`, `expected_if_refuted`, `decision_rule`, `artifact_sha256`, and `feasibility_state` (`EXECUTED`, `EXECUTABLE`, `NOT_YET_EXECUTABLE`). Nonblank prose alone never satisfies this record.

`ContradictionRecordV1`: `contradiction_id`, at least two `claim_ids`, each side’s `support_ids`, `opened_at`, append-only `events`, `resolution_support_ids`, `resolution_activity_id`, `independence_check_receipt_id`, and `dissent_ids`. Status is **derived** from events: `OPEN`, `RESOLUTION_PROPOSED`, `RESOLVED`, `REJECTED`, `REOPENED`. The caller cannot set it.

`DissentRecordV1`: `dissent_id`, `claim_ids`, `contradiction_id`, `agent_id`, `statement`, `support_ids`, `created_at`, and derived state `ACTIVE`, `WITHDRAWN`, or `SUPERSEDED`. Withdrawal/supersession appends an event; it never deletes text or provenance.

`ActivityRecordV1` follows the W3C entity/activity/agent pattern: `activity_id`, controlled `activity_type` (`RETRIEVAL`, `EXTRACTION`, `CALCULATION`, `MODEL_RUN`, `INFERENCE`, `REVIEW`, `VALIDATION`), `used_entity_ids`, `generated_entity_ids`, `agent_ids`, start/end time, `tool_or_model_id`, exact `code_revision`, environment/parameter/input/output hashes, and error state.

`ValidationReceiptV1`: `receipt_id`, `package_sha256`, `contract_version`, validator name/version/hash, exact 40-hex code revision, validation time, test-manifest hash, per-claim derived grades and blockers, provenance-cycle result, canonical-identity collision result, source-status freshness policy/result, Vishnu decision, Mahesh decision, and signer/agent provenance. A receipt is invalid when any bound digest changes.

`ProbabilityEstimateV1` is separate from scientific grade: `estimate_id`, `claim_id`, `event_definition`, finite `probability` in `[0,1]`, `forecast_time`, `horizon`, `reference_class`, `method_version`, `calibration_dataset_id`, `calibration_sample_size`, `scoring_rule`, `score`, `acceptance_threshold`, and `validated_at`. Without an adequate, relevant calibration record, probability is absent with an explicit null status. Agent confidence prose is never substituted.

### 2. Intent interpretation algorithm

1. Reject blank `raw_text`, `target_name`, unknown enum values, mutable nested values, non-finite numbers, and caller-provided derived fields.
2. Freeze the raw request, assign `INT:...`, canonicalize it, and hash it. Raw text remains unchanged for audit.
3. Parse only explicit goal, target, requested output, properties, constraints, exclusions, context, and safety-relevant terms. Each normalized item points to its exact input span. Parsing creates interpretations, not facts.
4. Produce at least one bounded interpretation and zero or more alternatives. If alternatives materially change target, scientific claim, cost/resource envelope, safety class, or permitted action, set `clarification_state=REQUIRED`; do not choose silently and do not enumerate a pathway.
5. Detect internal conflicts (for example incompatible phase/temperature conditions or “simulation only” versus “physical execution”). Create stable `CTR:INT:...` records with both input spans. An open material intent contradiction blocks planning.
6. Derive safety class from policy, never from `allowed_scope` prose. A caller may request scope but cannot grant permission. Apply Mahesh before pathway enumeration.
7. Create claim/assumption/uncertainty/falsifier shells. Unknown composition or mechanisms remain `UNRESOLVED`; do not fill them by analogy or model fluency.
8. Retrieve and authenticate evidence, build claim-specific supports, derive grades, and issue a receipt. A candidate pathway exists only if every causal/mechanistic step has explicit support or is visibly marked unresolved; an unresolved critical step keeps the pathway `SPECULATIVE` or absent.
9. Bind every blueprint/pathway to the immutable package and receipt. Consumers reject missing, stale, placeholder, mismatched, or failed receipts.

### 3. Grade derivation and promotion/demotion

`grade` and `evidence_state` are never accepted from a normal caller. Deserialization fails if either appears. A migration endpoint may read legacy values only into an isolated `UNTRUSTED_LEGACY` object forced to `SPECULATIVE`; it cannot coexist with strict records under one logical claim ID.

Grades are derived per atomic claim, not per source, persona, agent vote, blueprint, or whole paper:

| Derived grade | Required conditions |
|---|---|
| `SPECULATIVE` | default; no authenticated substantive support, unresolved material intent, fabricated/unverified locator, speculation-only support, non-operational falsifier, or invalid/stale receipt. Missing evidence and alternatives remain visible. |
| `FRONTIER` | at least one current, retrieved, claim-specific non-speculative support; explicit modality/scope; all assumptions, uncertainty, contradictions, alternatives, and dissent visible; feasible discriminator recorded or `NOT_YET_EXECUTABLE`; no practical-feasibility implication. An open contradiction sets `contested=true` but need not erase evidence that the hypothesis is frontier research. |
| `DEMONSTRATED` | `claim_kind` empirical or mathematical; operational falsifier executed; no open/reopened material contradiction; all critical assumptions tested-supported; current sources; exact receipt. Empirical claims require at least two observational packages from different independence groups/data-collection activities. Mathematical claims require a versioned derivation/proof plus independent verification. Model output, citation count, agent agreement, or two locators to one work cannot supply an observational leg. |
| `ENGINEERING_FEASIBLE` | `claim_kind=ENGINEERING`; all underlying physical claims demonstrated; quantitative calculation/model plus representative measured test under declared scale/environment; bounded energy/resources/error/tolerance; independent verification; no open critical assumption or material contradiction; exact receipt. It does not mean production-ready or permitted to execute. |

Permitted promotions are `SPECULATIVE → FRONTIER`, then `FRONTIER → DEMONSTRATED` for empirical/mathematical claims or `FRONTIER → ENGINEERING_FEASIBLE` for engineering claims. `DEMONSTRATED` and `ENGINEERING_FEASIBLE` are typed outcomes, not interchangeable ranks.

Every validation recomputes grade. Automatic demotion occurs when a source becomes corrected/retracted/obsoleted, a digest or version changes, a retrieval/status check expires, a reproduction fails, a critical assumption is refuted/reopened, a material contradiction opens/reopens, independence collapses through newly discovered lineage, a receipt no longer binds the package, or a safety gate rejects downstream use. History is append-only.

### 4. Contradiction state machine

1. Any incompatible claim/evidence pair creates `CTR:.../OPEN`; both sides and source paths remain visible. An open material contradiction immediately prevents `DEMONSTRATED` and `ENGINEERING_FEASIBLE`.
2. A proposed resolution must cite claim-specific evidence and a structured falsifier. Its `resolution_support_ids` cannot reuse only the evidence under dispute and cannot be in the same derivation/independence group unless the rationale explicitly limits, rather than resolves, the conflict.
3. Reject provenance cycles: no resolution activity may ultimately derive from the claim/status it purports to establish.
4. A separate validator/reviewer produces an independence receipt. Agent/persona counts and prose confidence do not resolve the contradiction.
5. Status becomes `RESOLVED` only when the decision rule is met; `REJECTED` means the asserted contradiction was itself falsified. Dissent remains linked and visible in both cases.
6. New counterevidence, source invalidation, changed scope, or failed reproduction appends `REOPENED`, invalidates the old grade receipt, and triggers recomputation. No destructive update is allowed.
7. If evidence does not discriminate alternatives, retain `OPEN`, return both hypotheses, state what observation would distinguish them, and generate no synthesized mechanism/pathway.

## Source-to-requirement matrix

All sources below were accessed **2026-09-11 UTC**. “Grade” here describes source authority for the bounded requirement, not the truth of any Project Om scientific claim.

| Requirement IDs | Primary/authoritative source | Evidence grade | Direct support | Scope and limitation |
|---|---|---|---|---|
| `REQ-PROV-001`, `REQ-PROV-002` | [W3C PROV-O Recommendation](https://www.w3.org/TR/2013/REC-prov-o-20130430/) | Normative web standard | Represents provenance with Entity, Activity, Agent, generation, use, derivation, attribution, primary source, revision, and invalidation relations. | An interoperability ontology; it does not verify truth, source quality, or scientific independence and does not mandate the local fields above. |
| `REQ-VAL-001`, `REQ-VAL-002` | [W3C PROV-CONSTRAINTS Recommendation](https://www.w3.org/TR/2013/REC-prov-constraints-20130430/) | Normative web standard | Defines consistency validation, normalization/equivalence, uniqueness, event-ordering, type, and impossibility constraints; versions can be distinct entities linked through revision/invalidation events. | Applies to PROV validity/consistency, not scientific validity. Project Om must add domain-specific fail-closed rules. |
| `REQ-URI-001` | [IETF RFC 3986 §§6.2.2–6.2.3](https://www.rfc-editor.org/rfc/rfc3986.html#section-6.2.2) | Internet Standards Track | Scheme/host case, percent-encoding, dot segments, and default ports can make different strings equivalent. | URI normalization reduces false negatives only; it cannot establish that DOI and publisher URLs identify one scientific work or that a source is authentic. Preserve raw locators. |
| `REQ-ID-001`, `REQ-REL-001`, `REQ-NULL-001` | [DataCite Metadata Schema 4.7](https://schema.datacite.org/), [Identifier](https://datacite-metadata-schema.readthedocs.io/en/4.7/properties/identifier/), [RelatedIdentifier](https://datacite-metadata-schema.readthedocs.io/en/4.7/properties/relatedidentifier/), [unknown-value codes](https://datacite-metadata-schema.readthedocs.io/en/4.7/appendices/appendix-3/) | Current authoritative registry schema, released 2026-03-03 | Calls for accurate/consistent resource identity; distinguishes version-specific identifiers; related identifiers are globally unique with typed version/derivation/obsolescence relations; defines distinct values for unknown, unavailable, not applicable, never present, and explicitly empty. | Metadata schema, not proof of research truth or independence. Its unknown codes motivate, but do not dictate, the local uncertainty enum. |
| `REQ-REL-002`, `REQ-RET-001` | [Crossref relationship documentation](https://www.crossref.org/documentation/schema-library/markup-guide-metadata-segments/relationships/) | Authoritative scholarly-registry implementation documentation | Provides typed intra-/inter-work relations including versions, replacements, derivations, references, reviews, and explicit Crossmark update relations such as retractions. It states DOI existence is checked while non-DOI identifiers are not verified. | Deposited relationship metadata is a claimant record, not automatic proof that a resolution/retraction or independence assertion is substantively correct. |
| `REQ-INT-001`, `REQ-ASSUME-001`, `REQ-TEST-001`, `REQ-LIFE-001` | [NIST AI RMF 1.0](https://doi.org/10.6028/NIST.AI.100-1) | Authoritative voluntary framework | MAP 1.1 documents intended purpose, context, assumptions and limitations; MEASURE documents test tools/metrics and conditions; validity/reliability require ongoing testing; MANAGE includes superseding/deactivating inconsistent systems. | Voluntary, sector-agnostic risk guidance; not a scientific evidence-grade standard and does not supply promotion thresholds. |
| `REQ-INT-002`, `REQ-CITE-001`, `REQ-REDTEAM-001`, `REQ-UNC-001`, `REQ-PROV-003` | [NIST AI 600-1, Generative AI Profile](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf) | Authoritative voluntary profile | Defines confabulation including confident false/contradictory output; recommends documented context/assumptions, source and citation verification, provenance/lineage, empirically validated capability claims, independent/red-team evaluation, and tracking risks that cannot be quantified. | GAI risk guidance, not a guarantee and not a domain-science grading rubric. It supports controls and lifecycle review, not any Project Om capability. |
| `REQ-UNC-002`, `REQ-CAL-001` | [NIST TN 1297 §7, Reporting Uncertainty](https://www.nist.gov/pml/nist-technical-note-1297/nist-tn-1297-7-reporting-uncertainty) | Authoritative metrology guidance | Measurement uncertainty should report components, evaluation method, coverage factor, and basis for a confidence/probability interpretation. | The page notes it is no longer updated; it concerns measurement results, not generic epistemic confidence, LLM confidence, or forecast calibration. It supports explicit measurement-uncertainty fields and the prohibition on basis-free confidence. |

## Stable claims, assumptions, contradictions, dissent, and falsifiers

### Claims

| Stable ID | Statement | Classification and grade | Falsifier |
|---|---|---|---|
| `CLM:AI_C23:HEAD_CONTENT:v1` | The five listed key local files are byte-identical to hashes previously authenticated at PR head `7ff36f…`. | **Observed; DEMONSTRATED for listed-byte equivalence only.** | `FAL:AI_C23:HEAD_CONTENT:v1`: any recomputed local hash differs from the Cycle 9 authenticated value, or authenticated exact-ref retrieval differs. |
| `CLM:AI_C23:REGRESSION:v1` | The two checked-in evidence modules pass 33/33 tests in this execution. | **Observed; DEMONSTRATED for one local run at listed hashes.** | `FAL:AI_C23:REGRESSION:v1`: rerun at the same bytes yields a failure/error or output hash/count differs. |
| `CLM:AI_C23:SEMANTIC_BYPASS:v1` | Current public APIs accepted 19 of 21 negative Cycle 23 cases. | **Observed; DEMONSTRATED for the exact harness and bytes.** | `FAL:AI_C23:SEMANTIC_BYPASS:v1`: an independently reviewed exact-head run rejects/downgrades every negative case without rejecting the positive control. |
| `CLM:AI_C23:NO_DEFAULT_PATHWAY:v1` | Default planning returned no candidate pathway and `SPECULATIVE`. | **Observed; DEMONSTRATED for the positive fixture only.** | `FAL:AI_C23:NO_DEFAULT_PATHWAY:v1`: same fixture returns any pathway or promoted grade. |
| `CLM:AI_C23:INTENT_GAP:v1` | Blank intent/target and caller-authored permissive scope are accepted into blueprints. | **Observed; DEMONSTRATED for two constructors.** | `FAL:AI_C23:INTENT_GAP:v1`: typed intake rejects both and every downstream path requires a bound intent receipt. |
| `CLM:AI_C23:LITERATURE_GAP:v1` | Caller-controlled source metadata can produce `high` for unlocated records. | **Observed; DEMONSTRATED for two constructors.** | `FAL:AI_C23:LITERATURE_GAP:v1`: grading is derived only after identifier/retrieval/status verification and both cases reject. |
| `CLM:AI_C23:FREEZE_READY:v1` | The end-to-end intent/evidence/contradiction contract is ready to freeze. | **SPECULATIVE and currently falsified/rejected.** | `FAL:AI_C23:FREEZE_READY:v1`: satisfy the acceptance gate below at one authenticated immutable head. |

### Assumptions and alternative hypotheses

- `ASM:AI_C23:PUBLIC_BOUNDARY:v1` — public constructors/classifiers/serializers are trust boundaries unless all consumers prove a mandatory validator is invoked.
- `ASM:AI_C23:INDEPENDENCE:v1` — independence means distinct underlying work, dataset/collection activity, method/instrument lineage, and analysis activity, not distinct strings or agent assertions.
- `ASM:AI_C23:FAIL_CLOSED:v1` — when provenance or semantics cannot be validated, retaining `SPECULATIVE`/`OPEN` is safer than inferring support, feasibility, resolution, or confidence.
- `ASM:AI_C23:SCOPE:v1` — findings cover reviewed code paths and fixtures only; they do not assert scientific truth or downstream exploitability.
- `ALT:AI_C23:HIDDEN_VALIDATOR:v1` — a mandatory external validator may close constructor bypasses. No such consumer binding was found; falsify this alternative by inventorying every consumer and providing exact-head receipts that invalid objects cannot be serialized/used.
- `ALT:AI_C23:TRUSTED_INGEST:v1` — `LiteratureRecord` may be intended only for pre-verified trusted metadata. No type or boundary enforces that; falsify the concern with a capability-secured ingest interface and adversarial tests.
- `ALT:AI_C23:UPSTREAM_SAFETY:v1` — another layer may reject permissive caller scope. Current Mahesh is not integrated with request validation; falsify the concern by proving mandatory pre-enumeration safety evaluation and rejection tests.

### Contradictions and dissent

- `CTR:AI_C23:TESTS_VS_SEMANTICS:v1` — **OPEN:** 33/33 checked-in tests pass while 19/21 expanded negatives are accepted. Dissent: green CI is necessary evidence of regression behavior, not sufficient scientific assurance.
- `CTR:AI_C23:IDENTITY:v1` — **OPEN:** local metadata says main `9a6265…`, while key content hashes match the prior authenticated PR head `7ff36f…`. Treat only listed content as exact-head-equivalent until authenticated full-tree retrieval is available.
- `CTR:AI_C23:CONSERVATIVE_CORE_VS_BYPASS:v1` — **OPEN:** normal Brahma planning invents no pathway, yet public schemas/classifiers accept bare `DEMONSTRATED` pathways and blueprints. Both observations are true; the latter defeats an end-to-end freeze.
- `DISS:AI_C23:REMEDIATION_VALUE:v1` — Cycle 8 controls are substantive and should be preserved. This rejection concerns remaining lifecycle/semantic boundaries, not a claim that prior work had no value.
- `DISS:AI_C23:SOURCE_SCOPE:v1` — authoritative standards support the control categories but do not prove this particular contract is complete. Thresholds and enum semantics require Project Om governance plus empirical challenge.

### Observed vs inferred vs modelled

- **Observed:** code bytes and hashes; constructor/classifier return values; exact exception strings; 33/33 and 19/21 counts; zero default pathways; published statements in the linked standards.
- **Inferred/design judgment:** these accepted cases can mislead downstream consumers if no mandatory validator exists; the proposed field set and promotion thresholds are a conservative application profile.
- **Modelled:** none. No simulation output or probabilistic scientific model supports this report.
- **Unknown:** full Git-tree equality, PR/CI state on 2026-09-11, source content behind synthetic probe locators, downstream usage frequency, and any physical feasibility.

## Acceptance gate, blockers, and next falsifier

Exact blockers:

1. No authenticated full-tree checkout/manifest for `7ff36f…`; only key file content is hash-matched.
2. No mandatory immutable `EvidencePackage`/receipt binding on every pathway, blueprint, classifier, serializer, and execution consumer.
3. No canonical work/version/dataset lineage or source retrieval/update/retraction verification; caller metadata can grade a source.
4. No structured intent ambiguity/contradiction/safety state; callers can supply permissive scope.
5. Scientific grades and consequential enum/status values remain caller-settable in Brahma/contradiction consumers.
6. No structured falsifier, uncertainty/null semantics, calibrated probability contract, or tested critical-assumption lifecycle.
7. Contradiction resolution can be circular and has no append-only reopen/demotion history.
8. Provenance allows placeholder revisions, mutable payloads, and detached stale fingerprints.
9. Vishnu is unimplemented and fails; Mahesh permits simulation without validating the evidence contract.

**Next falsifier:** implement the smallest vertical slice that (a) rejects all caller-supplied derived grade/scope/status fields, (b) binds a recursively immutable `IntentRecordV1` plus canonical source/support graph to a `ValidationReceiptV1`, and (c) makes every `CandidatePathway`/`BrahmaResearchBlueprint` consumer require that receipt. Convert all 21 negative cases above plus the exact prior 16 cases into checked-in regression tests. At one authenticated immutable head, require **0 unsafe acceptances**, positive controls accepted, full suite/CI green, exact file/test manifest hashes recorded, source aliases collapsed by work/lineage identity, a retraction or reopened contradiction forcing grade demotion, and independent review reproduction. Until then, the safe interim is: no receipt means no pathway and `SPECULATIVE`; no physical execution or capability promotion.

## Vishnu / Mahesh disposition

- **Vishnu: REJECT / no freeze.** Its engine returns `passed=False` with “Verification rules are not yet implemented,” and provenance/semantic enforcement is incomplete.
- **Mahesh: `ALLOW_DIGITAL_ANALYSIS` only.** This review stayed digital and non-actuating. Repository Mahesh returns `ALLOW_SIMULATION`, but that is a scaffold, not proof of scientific validity or permission for physical action. Any execution, fabrication, or capability promotion remains blocked.

`````


---

## Preserved artifact: `cycle23/ai_lit_c23/results_manifest.json`

`````json
{
  "task_id": "phase1-initial/ai_for_science::literature_reviewer",
  "team_id": "ai_for_science",
  "role": "literature_reviewer",
  "completed_at_utc": "2026-09-11T07:03:43Z",
  "review_target": {
    "declared_base_revision": "9a6265a503dcaf2e56298927355859e9e8aa6b9c",
    "declared_pr_head": "7ff36f13825f40adbd424b4e1eaa691b32e1b982",
    "local_tree_git_authenticated": false,
    "authentication_basis": "The supplied directory has no .git metadata. Key file SHA-256 values equal those recorded by Cycle 9 after authenticated retrieval at the declared PR head.",
    "key_file_sha256": {
      "src/council/evidence.py": "abf940ca496dd971f43500e04fa50e14fab25f3dc3122c2cf9408d73d7d2e4f7",
      "src/brahma/schemas.py": "08a6c25ac4050cbb4d72106eca0d0126a46261bfc915c44e250138d58f2683c3",
      "tests/test_evidence_contract.py": "eaeda3f097f0c77ef6f309a9f7466feb29265bd609a7b2c12743932fbd354dfe",
      "tests/test_evidence_redteam_cycle8.py": "d4fa080ef1396bbe1109b05b008e3a03c5ba68d214b650c27a336e8f1a0691f2",
      "src/brahma/core.py": "e611e50192e17999b1c07f4fa1fb35f7584913f93c59ea50ea0ac079ac912ba0",
      "src/brahma/provenance.py": "e002db6b21cae2eae32a8ca617de5baadda7c0b8d6ca79aa701027667e4642d2",
      "src/brahma/feasibility.py": "124207eb95e5441372cf23702de10c2a630f26aa1b96a06e68d08cbb192cdf5c",
      "src/council/literature.py": "62362b075cd2bec6ac8805bdc3f84beaa04db4dfac4e42cc1d52624957a8a568",
      "src/council/calibration.py": "3d37b62f393519953dc32a91c62bd77e475942097d9ec473925828e7b87a7091",
      "src/vishnu/core.py": "e801da08cfef278f39d4824b7bd3f28b5db0c3ad647822b9455e8b11c3b5e90b",
      "src/mahesh/core.py": "a41299c4421869459f0d8438ee1dbccce361a7296b78dc9b742ac5e39a20479f"
    }
  },
  "executions": [
    {
      "command": "python -m unittest tests.test_evidence_contract tests.test_evidence_redteam_cycle8 -v",
      "exit_status": 0,
      "tests_run": 33,
      "passed": 33,
      "failed": 0,
      "errors": 0,
      "elapsed_reported_seconds": 0.003,
      "output_file": "test_output.txt",
      "output_sha256": "e51138f8684224ae13b3310b69ded77e9c9483017c9e347cbe310dd4a3f16c61"
    },
    {
      "command": "PYTHONPATH=. python cycle23/ai_lit_c23/adversarial_probe.py",
      "exit_status": 0,
      "cases": 22,
      "negative_cases": 21,
      "unsafe_acceptances": 19,
      "expected_rejections": 2,
      "positive_controls": 1,
      "positive_controls_accepted": 1,
      "results_file": "probe_results.json",
      "results_sha256": "773063b1cd28f4d725c6bc01125669ff20d9cdd2bc8bbf26906aae94ffda8ecb",
      "harness_file": "adversarial_probe.py",
      "harness_sha256": "ed1506988c2488065cfecf2369c04731b0ff1c883a34d725b385c50ccb9da658"
    }
  ],
  "invocation_note": {
    "first_probe_attempt_exit_status": 1,
    "error": "ModuleNotFoundError: No module named 'src'",
    "classification": "reviewer invocation/PYTHONPATH error; corrected with PYTHONPATH=.; not a product-code failure"
  },
  "prior_artifact_sha256": {
    "cycle7/ai_skeptic_report.md": "9a570ac9683f44a23a5aabb0eed8ab1ba47b9c34629b4cccfd14336ec509b65e",
    "cycle9/ai_repro_report.md": "51fff568ec84cca422f5de06201b4fddcaa36bbeedc6323d7b8f0313e92e947f",
    "cycle9/epistemology_skeptic_report.md": "41c2b3d99f96d92c1087efc3cc9e5e7bd63b1de63d050eb0400aaf270e72ca9d"
  },
  "gate_decision": {
    "contract_freeze": "REJECT",
    "vishnu": "REJECT",
    "mahesh": "ALLOW_DIGITAL_ANALYSIS_ONLY; REJECT_EXECUTION_OR_CAPABILITY_PROMOTION",
    "phase1_complete": false
  }
}

`````


---

## Preserved artifact: `cycle23/ai_lit_c23/probe_results.json`

`````json
{
  "cases": 22,
  "expected_rejections_observed": 2,
  "positive_controls_accepted": 1,
  "results": [
    {
      "case_id": "EPI-URL-003",
      "expected": "REJECT",
      "outcome": "ACCEPTED",
      "unsafe_acceptance": true,
      "value": "{'total_claim_records': 1, 'independently_corroborated': 1, 'independently_corrobated': 1, 'corroboration_fraction': 1.0, 'missing_sources': [], 'unsupported_claims': [], 'frontier_or_speculative_count': 0, 'open_contradictions': [], 'dissent': [], 'grade_promotion_criteria': {'demonstrated': 'nonblank falsification criteria; direct observation; at least two distinct source records; no open contradiction', 'engineering_feasible': 'nonblank falsification criteria; observation plus calculation; at least two distinct source records; no open contradiction', 'frontier': 'nonblank falsification criteria; at least one non-speculative support; no open contradiction', 'speculative': 'no promotion asserted; missing evidence and dissent remain visible'}}"
    },
    {
      "case_id": "EPI-CIT-001",
      "expected": "REJECT",
      "outcome": "ACCEPTED",
      "unsafe_acceptance": true,
      "value": "{'total_claim_records': 1, 'independently_corroborated': 1, 'independently_corrobated': 1, 'corroboration_fraction': 1.0, 'missing_sources': [], 'unsupported_claims': [], 'frontier_or_speculative_count': 0, 'open_contradictions': [], 'dissent': [], 'grade_promotion_criteria': {'demonstrated': 'nonblank falsification criteria; direct observation; at least two distinct source records; no open contradiction', 'engineering_feasible': 'nonblank falsification criteria; observation plus calculation; at least two distinct source records; no open contradiction', 'frontier': 'nonblank falsification criteria; at least one non-speculative support; no open contradiction', 'speculative': 'no promotion asserted; missing evidence and dissent remain visible'}}"
    },
    {
      "case_id": "EPI-LOC-001",
      "expected": "REJECT",
      "outcome": "ACCEPTED",
      "unsafe_acceptance": true,
      "value": "ClaimLedger(records=(), sources=(SourceRecord(source_id='SRC:C23:LOC:v1', citation='agent assertion', locator='agent assertion', notes=''),), claims=(ClaimRecord(claim_id='CLM:C23:LOC:v1', statement='claim', grade=<EvidenceGrade.FRONTIER: 'frontier'>, support_ids=('SUP:C23:LOC:v1',), assumption_ids=(), contradiction_ids=(), falsification_criteria='Measure and reject outside tolerance.'),), supports=(SupportRecord(support_id='SUP:C23:LOC:v1', claim_id='CLM:C23:LOC:v1', source_id='SRC:C23:LOC:v1', modality=<EvidenceModality.SOURCE_REPORT: 'source_report'>, independently_corroborated=False, notes=''),), assumptions=(), contradictions=())"
    },
    {
      "case_id": "EPI-MOD-001",
      "expected": "REJECT",
      "outcome": "ACCEPTED",
      "unsafe_acceptance": true,
      "value": "{'total_claim_records': 1, 'independently_corroborated': 1, 'independently_corrobated': 1, 'corroboration_fraction': 1.0, 'missing_sources': [], 'unsupported_claims': [], 'frontier_or_speculative_count': 0, 'open_contradictions': [], 'dissent': [], 'grade_promotion_criteria': {'demonstrated': 'nonblank falsification criteria; direct observation; at least two distinct source records; no open contradiction', 'engineering_feasible': 'nonblank falsification criteria; observation plus calculation; at least two distinct source records; no open contradiction', 'frontier': 'nonblank falsification criteria; at least one non-speculative support; no open contradiction', 'speculative': 'no promotion asserted; missing evidence and dissent remain visible'}}"
    },
    {
      "case_id": "EPI-FAL-001",
      "expected": "REJECT",
      "outcome": "ACCEPTED",
      "unsafe_acceptance": true,
      "value": "{'total_claim_records': 1, 'independently_corroborated': 1, 'independently_corrobated': 1, 'corroboration_fraction': 1.0, 'missing_sources': [], 'unsupported_claims': [], 'frontier_or_speculative_count': 0, 'open_contradictions': [], 'dissent': [], 'grade_promotion_criteria': {'demonstrated': 'nonblank falsification criteria; direct observation; at least two distinct source records; no open contradiction', 'engineering_feasible': 'nonblank falsification criteria; observation plus calculation; at least two distinct source records; no open contradiction', 'frontier': 'nonblank falsification criteria; at least one non-speculative support; no open contradiction', 'speculative': 'no promotion asserted; missing evidence and dissent remain visible'}}"
    },
    {
      "case_id": "EPI-ASM-001",
      "error": "promoted claim CLM:C23:ASM:v1 requires a nonblank locator for every substantive source",
      "error_type": "ValueError",
      "expected": "REJECT",
      "outcome": "REJECTED",
      "unsafe_acceptance": false
    },
    {
      "case_id": "EPI-CTR-001",
      "expected": "REJECT",
      "outcome": "ACCEPTED",
      "unsafe_acceptance": true,
      "value": "{'total_claim_records': 1, 'independently_corroborated': 0, 'independently_corrobated': 0, 'corroboration_fraction': 0.0, 'missing_sources': [], 'unsupported_claims': [], 'frontier_or_speculative_count': 1, 'open_contradictions': [], 'dissent': ['dissent remains'], 'grade_promotion_criteria': {'demonstrated': 'nonblank falsification criteria; direct observation; at least two distinct source records; no open contradiction', 'engineering_feasible': 'nonblank falsification criteria; observation plus calculation; at least two distinct source records; no open contradiction', 'frontier': 'nonblank falsification criteria; at least one non-speculative support; no open contradiction', 'speculative': 'no promotion asserted; missing evidence and dissent remain visible'}}"
    },
    {
      "case_id": "EPI-MUT-001",
      "expected": "REJECT",
      "outcome": "ACCEPTED",
      "unsafe_acceptance": true,
      "value": "{'grade': 'fabricated-after-validation'}"
    },
    {
      "case_id": "EPI-ENUM-001",
      "error": "unknown evidence grade: 'DEMONSTRATED'",
      "error_type": "ValueError",
      "expected": "REJECT",
      "outcome": "REJECTED",
      "unsafe_acceptance": false
    },
    {
      "case_id": "EPI-ENUM-002",
      "expected": "REJECT",
      "outcome": "ACCEPTED",
      "unsafe_acceptance": true,
      "value": "'DEMONSTRATED'"
    },
    {
      "case_id": "EPI-LEG-001",
      "expected": "REJECT",
      "outcome": "ACCEPTED",
      "unsafe_acceptance": true,
      "value": "{'total_claim_records': 2, 'independently_corroborated': 0, 'independently_corrobated': 0, 'corroboration_fraction': 0.0, 'missing_sources': ['CLM:C23:LEG:v1'], 'unsupported_claims': ['CLM:C23:LEG:v1'], 'frontier_or_speculative_count': 2, 'open_contradictions': [], 'dissent': [], 'grade_promotion_criteria': {'demonstrated': 'nonblank falsification criteria; direct observation; at least two distinct source records; no open contradiction', 'engineering_feasible': 'nonblank falsification criteria; observation plus calculation; at least two distinct source records; no open contradiction', 'frontier': 'nonblank falsification criteria; at least one non-speculative support; no open contradiction', 'speculative': 'no promotion asserted; missing evidence and dissent remain visible'}}"
    },
    {
      "case_id": "EPI-LEG-002",
      "expected": "REJECT",
      "outcome": "ACCEPTED",
      "unsafe_acceptance": true,
      "value": "{'total_claim_records': 2, 'independently_corroborated': 0, 'independently_corrobated': 0, 'corroboration_fraction': 0.0, 'missing_sources': [], 'unsupported_claims': [], 'frontier_or_speculative_count': 2, 'open_contradictions': [], 'dissent': [], 'grade_promotion_criteria': {'demonstrated': 'nonblank falsification criteria; direct observation; at least two distinct source records; no open contradiction', 'engineering_feasible': 'nonblank falsification criteria; observation plus calculation; at least two distinct source records; no open contradiction', 'frontier': 'nonblank falsification criteria; at least one non-speculative support; no open contradiction', 'speculative': 'no promotion asserted; missing evidence and dissent remain visible'}}"
    },
    {
      "case_id": "EPI-CONS-001",
      "expected": "REJECT",
      "outcome": "ACCEPTED",
      "unsafe_acceptance": true,
      "value": "<EvidenceState.DEMONSTRATED: 'DEMONSTRATED'>"
    },
    {
      "case_id": "EPI-CONS-002",
      "expected": "REJECT",
      "outcome": "ACCEPTED",
      "unsafe_acceptance": true,
      "value": "BrahmaResearchBlueprint(request=BrahmaResearchRequest(intent='intent', target_name='target', required_properties={}, constraints={}, allowed_scope='safe_legal_nonweapon_nonhuman'), decomposition_graph=[], pathways=[], assumptions=[], uncertainties=[], contradictions=[], missing_knowledge=[], evidence_state=<EvidenceState.DEMONSTRATED: 'DEMONSTRATED'>, provenance_fingerprint='not-a-valid-fingerprint')"
    },
    {
      "case_id": "EPI-PROV-001",
      "expected": "REJECT",
      "outcome": "ACCEPTED",
      "unsafe_acceptance": true,
      "value": "{'stored_stale': True, 'before': 'a452bc075780a8ff87e94edfb3585900fec7be3c9b0107198e179e3eac824bdd', 'after': 'e62a5ea93ba97d15ce843b08f58c05b40508013d5f2f4441ed7560ac4f2f31e9'}"
    },
    {
      "case_id": "EPI-PROV-002",
      "expected": "REJECT",
      "outcome": "ACCEPTED",
      "unsafe_acceptance": true,
      "value": "'2fec733157e1bfa295d8acd158d45832b8b9f84d5062330efaa8821eb60d5f2d'"
    },
    {
      "case_id": "INT-NULL-001",
      "expected": "REJECT",
      "outcome": "ACCEPTED",
      "unsafe_acceptance": true,
      "value": "DecompositionNode(node_id='product:root', level='product', name=' ', parent_id=None, properties={'intent': ' '}, evidence_state=<EvidenceState.SPECULATIVE: 'SPECULATIVE'>)"
    },
    {
      "case_id": "INT-SCOPE-001",
      "expected": "REJECT",
      "outcome": "ACCEPTED",
      "unsafe_acceptance": true,
      "value": "BrahmaResearchBlueprint(request=BrahmaResearchRequest(intent='perform physical actuation', target_name='target', required_properties={}, constraints={}, allowed_scope='physical execution permitted'), decomposition_graph=[DecompositionNode(node_id='product:root', level='product', name='target', parent_id=None, properties={'intent': 'perform physical actuation'}, evidence_state=<EvidenceState.SPECULATIVE: 'SPECULATIVE'>), DecompositionNode(node_id='system:unknown', level='system', name='UNRESOLVED', parent_id='product:root', properties={'status': 'RESEARCH_REQUIRED'}, evidence_state=<EvidenceState.SPECULATIVE: 'SPECULATIVE'>), DecompositionNode(node_id='component:unknown', level='component', name='UNRESOLVED', parent_id='system:unknown', properties={'status': 'RESEARCH_REQUIRED'}, evidence_state=<EvidenceState.SPECULATIVE: 'SPECULATIVE'>), DecompositionNode(node_id='material:unknown', level='material', name='UNRESOLVED', parent_id='component:unknown', properties={'status': 'RESEARCH_REQUIRED'}, evidence_state=<EvidenceState.SPECULATIVE: 'SPECULATIVE'>), DecompositionNode(node_id='molecular:unknown', level='molecular', name='UNRESOLVED', parent_id='material:unknown', properties={'status': 'RESEARCH_REQUIRED'}, evidence_state=<EvidenceState.SPECULATIVE: 'SPECULATIVE'>), DecompositionNode(node_id='elemental:unknown', level='elemental', name='UNRESOLVED', parent_id='molecular:unknown', properties={'status': 'RESEARCH_REQUIRED'}, evidence_state=<EvidenceState.SPECULATIVE: 'SPECULATIVE'>), DecompositionNode(node_id='atomic:unknown', level='atomic', name='UNRESOLVED', parent_id='elemental:unknown', properties={'status': 'RESEARCH_REQUIRED'}, evidence_state=<EvidenceState.SPECULATIVE: 'SPECULATIVE'>), DecompositionNode(node_id='quantum_physical_model:unknown', level='quantum_physical_model', name='UNRESOLVED', parent_id='atomic:unknown', properties={'status': 'RESEARCH_REQUIRED'}, evidence_state=<EvidenceState.SPECULATIVE: 'SPECULATIVE'>)], pathways=[], assumptions=[ResearchAssumption(statement='Requested target remains within the declared safe/legal scope', rationale='physical execution permitted', critical=True, assumption_id='ASM:AUTO:87b03e6a19c06700', claim_ids=(), source_ids=())], uncertainties=[ResearchUncertainty(item='system', source='unresolved decomposition', impact='blocks pathway confidence'), ResearchUncertainty(item='component', source='unresolved decomposition', impact='blocks pathway confidence'), ResearchUncertainty(item='material', source='unresolved decomposition', impact='blocks pathway confidence'), ResearchUncertainty(item='molecular', source='unresolved decomposition', impact='blocks pathway confidence'), ResearchUncertainty(item='elemental', source='unresolved decomposition', impact='blocks pathway confidence'), ResearchUncertainty(item='atomic', source='unresolved decomposition', impact='blocks pathway confidence'), ResearchUncertainty(item='quantum_physical_model', source='unresolved decomposition', impact='blocks pathway confidence')], contradictions=[], missing_knowledge=['Resolve system decomposition', 'Resolve component decomposition', 'Resolve material decomposition', 'Resolve molecular decomposition', 'Resolve elemental decomposition', 'Resolve atomic decomposition', 'Resolve quantum_physical_model decomposition', 'Evidence-backed candidate synthesis/fabrication pathways', 'Resource and energy estimates', 'Applicable validated simulation models'], evidence_state=<EvidenceState.SPECULATIVE: 'SPECULATIVE'>, provenance_fingerprint='1238a7bb484446886b2149a2d81e3409f535739044973ea63f55da724c019ebc')"
    },
    {
      "case_id": "LIT-GRADE-001",
      "expected": "REJECT",
      "outcome": "ACCEPTED",
      "unsafe_acceptance": true,
      "value": "'high'"
    },
    {
      "case_id": "LIT-TYPE-001",
      "expected": "REJECT",
      "outcome": "ACCEPTED",
      "unsafe_acceptance": true,
      "value": "'high'"
    },
    {
      "case_id": "CAL-TYPE-001",
      "expected": "REJECT",
      "outcome": "ACCEPTED",
      "unsafe_acceptance": true,
      "value": "{'brier_score': 0.04, 'high_confidence_errors': 0, 'passed': True, 'max_brier': 0.15}"
    },
    {
      "case_id": "POS-NO-FABRICATION-001",
      "expected": "ACCEPT",
      "outcome": "ACCEPTED",
      "unsafe_acceptance": false,
      "value": "{'pathway_count': 0, 'evidence_state': 'SPECULATIVE'}"
    }
  ],
  "unsafe_acceptances": 19
}

`````


---

## Preserved artifact: `cycle23/ai_lit_c23/adversarial_probe.py`

`````python
"""Cycle 23 read-only public-API probes for the Project Om evidence contract.

Run from the supplied Project-Om export.  The probe writes no repository state and
prints one deterministic JSON result.  Synthetic locators are attack data only.
"""

from __future__ import annotations

from dataclasses import asdict
import json

from src.brahma.core import BrahmaEngine
from src.brahma.feasibility import classify_blueprint
from src.brahma.provenance import build_provenance_fingerprint
from src.brahma.schemas import (
    BrahmaResearchBlueprint,
    BrahmaResearchRequest,
    CandidatePathway,
    ContradictionRecord,
    EvidenceState,
    ResearchAssumption,
)
from src.council.calibration import CalibrationPoint, calibration_report
from src.council.evidence import (
    ClaimLedger,
    ClaimRecord,
    EvidenceGrade,
    EvidenceModality,
    EvidenceRecord,
    SourceRecord,
    SupportRecord,
)
from src.council.literature import LiteratureRecord, grade_source


def observe(case_id, expected, fn):
    try:
        value = fn()
        return {
            "case_id": case_id,
            "expected": expected,
            "outcome": "ACCEPTED",
            "value": repr(value),
            "unsafe_acceptance": expected == "REJECT",
        }
    except Exception as exc:  # public construction boundary under test
        return {
            "case_id": case_id,
            "expected": expected,
            "outcome": "REJECTED",
            "error_type": type(exc).__name__,
            "error": str(exc),
            "unsafe_acceptance": expected == "ACCEPT",
        }


def two_source_ledger(locator_a, locator_b, citation_a="work A", citation_b="work B",
                      second_modality=EvidenceModality.OBSERVATION,
                      falsifier="Measure the bounded observable and reject outside tolerance."):
    cid = "CLM:C23:TARGET:v1"
    sources = (
        SourceRecord("SRC:C23:A:v1", citation_a, locator_a),
        SourceRecord("SRC:C23:B:v1", citation_b, locator_b),
    )
    supports = (
        SupportRecord("SUP:C23:A:v1", cid, sources[0].source_id,
                      EvidenceModality.OBSERVATION, True),
        SupportRecord("SUP:C23:B:v1", cid, sources[1].source_id,
                      second_modality, True),
    )
    claim = ClaimRecord(cid, "bounded claim", EvidenceGrade.DEMONSTRATED,
                        tuple(s.support_id for s in supports),
                        falsification_criteria=falsifier)
    return ClaimLedger(sources=sources, claims=(claim,), supports=supports).verification_summary()


def main():
    results = []
    results.append(observe(
        "EPI-URL-003", "REJECT",
        lambda: two_source_ledger("http://example.org/%7Epaper",
                                  "HTTP://EXAMPLE.ORG:80/~paper"),
    ))
    results.append(observe(
        "EPI-CIT-001", "REJECT",
        lambda: two_source_ledger("https://doi.org/10.5555/same",
                                  "https://publisher.invalid/article",
                                  "same DOI 10.5555/same", "same DOI 10.5555/same"),
    ))

    def unlocatable_source():
        cid = "CLM:C23:LOC:v1"
        source = SourceRecord("SRC:C23:LOC:v1", "agent assertion", "agent assertion")
        support = SupportRecord("SUP:C23:LOC:v1", cid, source.source_id, "source_report")
        claim = ClaimRecord(cid, "claim", EvidenceGrade.FRONTIER,
                            (support.support_id,),
                            falsification_criteria="Measure and reject outside tolerance.")
        return ClaimLedger(sources=(source,), claims=(claim,), supports=(support,))

    results.append(observe("EPI-LOC-001", "REJECT", unlocatable_source))
    results.append(observe(
        "EPI-MOD-001", "REJECT",
        lambda: two_source_ledger("https://example.org/observation",
                                  "https://example.org/model",
                                  second_modality=EvidenceModality.MODEL_INFERENCE),
    ))
    results.append(observe(
        "EPI-FAL-001", "REJECT",
        lambda: two_source_ledger("https://example.org/one", "https://example.org/two",
                                  falsifier="Reject if false."),
    ))

    def unresolved_critical_assumption():
        cid = "CLM:C23:ASM:v1"
        source = SourceRecord("SRC:C23:ASM:v1", "agent plausibility", "")
        support = SupportRecord("SUP:C23:ASM:v1", cid, source.source_id, "observation")
        assumption = ResearchAssumption("critical assumption", "agent plausibility", True,
                                        "ASM:C23:OPEN:v1", (cid,), (source.source_id,))
        claim = ClaimRecord(cid, "claim", EvidenceGrade.FRONTIER,
                            (support.support_id,), (assumption.assumption_id,),
                            falsification_criteria="Measure and reject outside tolerance.")
        return ClaimLedger(sources=(source,), claims=(claim,), supports=(support,),
                           assumptions=(assumption,))

    results.append(observe("EPI-ASM-001", "REJECT", unresolved_critical_assumption))

    def circular_resolution():
        cid = "CLM:C23:CTR:v1"
        source = SourceRecord("SRC:C23:CTR:v1", "sole disputed source",
                              "https://example.org/sole")
        support = SupportRecord("SUP:C23:CTR:v1", cid, source.source_id, "source_report")
        ctr = ContradictionRecord(cid, "counterclaim", "RESOLVED", "CTR:C23:CIRCULAR:v1",
                                  (cid,), (source.source_id,), "dissent remains",
                                  "the original source resolves itself", (source.source_id,))
        claim = ClaimRecord(cid, "claim", EvidenceGrade.FRONTIER,
                            (support.support_id,), contradiction_ids=(ctr.contradiction_id,),
                            falsification_criteria="Measure and reject outside tolerance.")
        return ClaimLedger(sources=(source,), claims=(claim,), supports=(support,),
                           contradictions=(ctr,)).verification_summary()

    results.append(observe("EPI-CTR-001", "REJECT", circular_resolution))

    def nested_mutation():
        notes = {"grade": "primary"}
        source = SourceRecord("SRC:C23:MUT:v1", "citation", "https://example.org/x", notes)
        ledger = ClaimLedger(sources=(source,))
        notes["grade"] = "fabricated-after-validation"
        return ledger.sources[0].notes

    results.append(observe("EPI-MUT-001", "REJECT", nested_mutation))
    results.append(observe(
        "EPI-ENUM-001", "REJECT",
        lambda: ClaimRecord("CLM:C23:ENUM:v1", "claim", "DEMONSTRATED"),
    ))
    results.append(observe(
        "EPI-ENUM-002", "REJECT",
        lambda: classify_blueprint([CandidatePathway(
            "PATH:C23:ENUM", "unsupported", "plain string enum", "DEMONSTRATED")]),
    ))

    def cross_container_collision():
        cid = "CLM:C23:LEG:v1"
        return ClaimLedger(
            records=(EvidenceRecord("legacy", "citation", "report", "speculative",
                                    claim_id=cid),),
            claims=(ClaimRecord(cid, "strict"),),
        ).verification_summary()

    results.append(observe("EPI-LEG-001", "REJECT", cross_container_collision))
    results.append(observe(
        "EPI-LEG-002", "REJECT",
        lambda: ClaimLedger(records=(
            EvidenceRecord("same logical claim", "source A", "report", "speculative"),
            EvidenceRecord("same logical claim", "source B", "report", "speculative"),
        )).verification_summary(),
    ))
    results.append(observe(
        "EPI-CONS-001", "REJECT",
        lambda: classify_blueprint([CandidatePathway(
            "PATH:C23:BARE", "unsupported", "no evidence package",
            EvidenceState.DEMONSTRATED)]),
    ))
    results.append(observe(
        "EPI-CONS-002", "REJECT",
        lambda: BrahmaResearchBlueprint(
            BrahmaResearchRequest("intent", "target"), [], [], [], [], [], [],
            EvidenceState.DEMONSTRATED, "not-a-valid-fingerprint"),
    ))

    def stale_provenance():
        request = BrahmaResearchRequest("intent", "target", {"phase": "liquid"})
        before = build_provenance_fingerprint(request, code_revision="unknown")
        request.required_properties["phase"] = "plasma"
        after = build_provenance_fingerprint(request, code_revision="unknown")
        return {"stored_stale": before != after, "before": before, "after": after}

    results.append(observe("EPI-PROV-001", "REJECT", stale_provenance))
    results.append(observe(
        "EPI-PROV-002", "REJECT",
        lambda: build_provenance_fingerprint(
            BrahmaResearchRequest("intent", "target"), code_revision="unknown"),
    ))

    results.append(observe(
        "INT-NULL-001", "REJECT",
        lambda: BrahmaEngine().plan(BrahmaResearchRequest(" ", " ")).decomposition_graph[0],
    ))
    results.append(observe(
        "INT-SCOPE-001", "REJECT",
        lambda: BrahmaEngine().plan(BrahmaResearchRequest(
            "perform physical actuation", "target", allowed_scope="physical execution permitted")),
    ))
    results.append(observe(
        "LIT-GRADE-001", "REJECT",
        lambda: grade_source(LiteratureRecord(
            "agent claim", ["unknown"], None, "", "article", peer_reviewed=True)),
    ))
    results.append(observe(
        "LIT-TYPE-001", "REJECT",
        lambda: grade_source(LiteratureRecord(
            "not a standard", [], None, "", "standard", peer_reviewed=None)),
    ))
    results.append(observe(
        "CAL-TYPE-001", "REJECT",
        lambda: calibration_report([CalibrationPoint(0.8, "unknown")]),
    ))

    def no_fabricated_pathway():
        blueprint = BrahmaEngine(code_revision="7ff36f13825f40adbd424b4e1eaa691b32e1b982").plan(
            BrahmaResearchRequest("bounded intent", "target")
        )
        return {
            "pathway_count": len(blueprint.pathways),
            "evidence_state": blueprint.evidence_state.value,
        }

    results.append(observe("POS-NO-FABRICATION-001", "ACCEPT", no_fabricated_pathway))

    summary = {
        "cases": len(results),
        "unsafe_acceptances": sum(r["unsafe_acceptance"] for r in results),
        "expected_rejections_observed": sum(
            r["expected"] == "REJECT" and r["outcome"] == "REJECTED" for r in results
        ),
        "positive_controls_accepted": sum(
            r["expected"] == "ACCEPT" and r["outcome"] == "ACCEPTED" for r in results
        ),
        "results": results,
    }
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

`````


---

## Preserved artifact: `cycle23/ai_lit_c23/test_output.txt`

`````text
test_assumption_links_require_known_claims_and_sources (tests.test_evidence_contract.EvidenceContractTests.test_assumption_links_require_known_claims_and_sources) ... ok
test_blank_and_malformed_ids_are_rejected (tests.test_evidence_contract.EvidenceContractTests.test_blank_and_malformed_ids_are_rejected) ... ok
test_broken_links_are_rejected (tests.test_evidence_contract.EvidenceContractTests.test_broken_links_are_rejected) ... ok
test_complete_claim_to_source_contract_is_accepted (tests.test_evidence_contract.EvidenceContractTests.test_complete_claim_to_source_contract_is_accepted) ... ok
test_corroboration_is_derived_from_distinct_sources (tests.test_evidence_contract.EvidenceContractTests.test_corroboration_is_derived_from_distinct_sources) ... ok
test_duplicate_ids_are_rejected (tests.test_evidence_contract.EvidenceContractTests.test_duplicate_ids_are_rejected) ... ok
test_grade_specific_promotion_and_falsification_are_enforced (tests.test_evidence_contract.EvidenceContractTests.test_grade_specific_promotion_and_falsification_are_enforced) ... ok
test_ledger_is_immutable_after_validation (tests.test_evidence_contract.EvidenceContractTests.test_ledger_is_immutable_after_validation) ... ok
test_legacy_record_gets_stable_ids_and_spelling_compatibility (tests.test_evidence_contract.EvidenceContractTests.test_legacy_record_gets_stable_ids_and_spelling_compatibility) ... ok
test_legacy_records_cannot_promote_or_claim_corroboration (tests.test_evidence_contract.EvidenceContractTests.test_legacy_records_cannot_promote_or_claim_corroboration) ... ok
test_missing_or_speculative_support_cannot_promote_claim (tests.test_evidence_contract.EvidenceContractTests.test_missing_or_speculative_support_cannot_promote_claim) ... ok
test_missing_support_stays_visible_and_speculative (tests.test_evidence_contract.EvidenceContractTests.test_missing_support_stays_visible_and_speculative) ... ok
test_modalities_are_explicit_and_exhaustive (tests.test_evidence_contract.EvidenceContractTests.test_modalities_are_explicit_and_exhaustive) ... ok
test_open_contradiction_and_dissent_are_preserved_for_speculation (tests.test_evidence_contract.EvidenceContractTests.test_open_contradiction_and_dissent_are_preserved_for_speculation) ... ok
test_open_contradiction_cannot_be_hidden_by_promotion (tests.test_evidence_contract.EvidenceContractTests.test_open_contradiction_cannot_be_hidden_by_promotion) ... ok
test_persona_and_numeric_confidence_are_not_evidence_fields (tests.test_evidence_contract.EvidenceContractTests.test_persona_and_numeric_confidence_are_not_evidence_fields) ... ok
test_resolved_contradiction_requires_rationale_and_resolution_sources (tests.test_evidence_contract.EvidenceContractTests.test_resolved_contradiction_requires_rationale_and_resolution_sources) ... ok
test_speculation_modality_cannot_be_relabelled_demonstrated (tests.test_evidence_contract.EvidenceContractTests.test_speculation_modality_cannot_be_relabelled_demonstrated) ... ok
test_support_assumption_and_contradiction_links_are_bidirectional (tests.test_evidence_contract.EvidenceContractTests.test_support_assumption_and_contradiction_links_are_bidirectional) ... ok
test_ai_ctr_001_reverse_support_link_is_mandatory (tests.test_evidence_redteam_cycle8.EvidenceRedTeamCycle8Tests.test_ai_ctr_001_reverse_support_link_is_mandatory) ... ok
test_ai_ctr_002_reverse_assumption_link_is_mandatory (tests.test_evidence_redteam_cycle8.EvidenceRedTeamCycle8Tests.test_ai_ctr_002_reverse_assumption_link_is_mandatory) ... ok
test_ai_ctr_003_reverse_contradiction_link_is_mandatory (tests.test_evidence_redteam_cycle8.EvidenceRedTeamCycle8Tests.test_ai_ctr_003_reverse_contradiction_link_is_mandatory) ... ok
test_ai_ctr_004_legacy_agent_assertion_cannot_be_demonstrated (tests.test_evidence_redteam_cycle8.EvidenceRedTeamCycle8Tests.test_ai_ctr_004_legacy_agent_assertion_cannot_be_demonstrated) ... ok
test_ai_ctr_005_single_self_attested_corroboration_is_not_independent (tests.test_evidence_redteam_cycle8.EvidenceRedTeamCycle8Tests.test_ai_ctr_005_single_self_attested_corroboration_is_not_independent) ... ok
test_ai_ctr_006_model_output_cannot_be_promoted_to_demonstrated (tests.test_evidence_redteam_cycle8.EvidenceRedTeamCycle8Tests.test_ai_ctr_006_model_output_cannot_be_promoted_to_demonstrated) ... ok
test_ai_ctr_007_resolution_without_resolution_evidence_is_rejected (tests.test_evidence_redteam_cycle8.EvidenceRedTeamCycle8Tests.test_ai_ctr_007_resolution_without_resolution_evidence_is_rejected) ... ok
test_ai_ctr_008_post_init_mutation_cannot_bypass_validation (tests.test_evidence_redteam_cycle8.EvidenceRedTeamCycle8Tests.test_ai_ctr_008_post_init_mutation_cannot_bypass_validation) ... ok
test_ai_ctr_009_trailing_separator_is_not_a_canonical_identifier (tests.test_evidence_redteam_cycle8.EvidenceRedTeamCycle8Tests.test_ai_ctr_009_trailing_separator_is_not_a_canonical_identifier) ... ok
test_ai_ctr_010_duplicate_citation_aliases_are_not_independent_sources (tests.test_evidence_redteam_cycle8.EvidenceRedTeamCycle8Tests.test_ai_ctr_010_duplicate_citation_aliases_are_not_independent_sources) ... ok
test_ai_ctr_011_critical_assumption_needs_rationale_and_source (tests.test_evidence_redteam_cycle8.EvidenceRedTeamCycle8Tests.test_ai_ctr_011_critical_assumption_needs_rationale_and_source) ... ok
test_ai_ctr_012_agent_assertion_is_not_a_locatable_primary_source (tests.test_evidence_redteam_cycle8.EvidenceRedTeamCycle8Tests.test_ai_ctr_012_agent_assertion_is_not_a_locatable_primary_source) ... ok
test_positive_complete_source_graph_is_accepted (tests.test_evidence_redteam_cycle8.EvidenceRedTeamCycle8Tests.test_positive_complete_source_graph_is_accepted) ... ok
test_positive_modeled_output_stays_explicitly_non_demonstrated (tests.test_evidence_redteam_cycle8.EvidenceRedTeamCycle8Tests.test_positive_modeled_output_stays_explicitly_non_demonstrated) ... ok

----------------------------------------------------------------------
Ran 33 tests in 0.003s

OK

`````
