# Cycle 30 metrology literature review — runtime, reproducibility, and first-water acceptance

## Identity and terminal decision

- Team: `metrology_verification`
- Role: `literature_reviewer`
- Task: `phase1-initial/metrology_verification::literature_reviewer`
- Run: `20260911T140455Z-metrology-literature`
- Runtime agent: `/root/metrology_lit_c30`
- Runtime observation: `2026-09-11T14:14:42Z`
- Asserted PR head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- Asserted main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Revision limitation: `Project-Om/.git` is absent. Both revisions are supplied context, not locally authenticated.
- Scope: literature and digital verification only; zero physical actions, samples, instruments, HIL, package installs, external mutations, or paid services.

**Terminal decision: `REJECT_CONTRACT_FREEZE_AND_PHASE_PROGRESSION`. Council runtime is `BOUNDED_TASK_EXECUTION_OBSERVED / CONTINUOUS_READINESS_NOT_ESTABLISHED`. Vishnu is `REJECT`; Mahesh is `DIGITAL_ONLY`.**

The first-water package passes only as a narrow deterministic analytical/reference-ledger regression. It is not a metrologically traceable Project Om measurement, an uncertainty-aware conformity result, a simulation validation, a physical replication, or evidence of water production. Root-authenticated operations state demonstrates durable progress and three bounded Cycle 30 starts, but not continuous 104-worker readiness. Freeze remains blocked by unauthenticated local revision identity, non-archived external source bytes, unlocked dependencies, missing FastAPI/jsonschema, incomplete uncertainty/coverage/covariance, absent fitness specification and decision rule, eight inherited fail-open semantic-validator cases, unimplemented Vishnu rules, and no current green exact-head full gate.

## What must be true before the benchmark may be called accepted

The terms are intentionally separated.

1. **Computationally reproducible:** a second executor must obtain consistent results from the same immutable input data, code, methods, and analysis conditions. National Academies Conclusion 3-1 uses this same-data/code/method/conditions boundary. For freeze, Project Om must bind exact source snapshots, manifest, evaluator, expected output, command, authenticated revision, dependencies, interpreter/toolchain/OS or container, canonicalization method, and every digest; then record at least one independent successful replay and negative-case behavior.
2. **Metrologically traceable:** only a *measurement result* may carry this claim, and only through a documented unbroken calibration chain to a stated reference, each calibration contributing uncertainty. NIST and VIM 2.41 also warn that traceability alone does not establish fitness. The current package contains no local measurement result; its correct status is `NOT_APPLICABLE / DO_NOT CLAIM`, not `PASS BY CITING NIST`.
3. **Uncertainty-aware:** define each measurand and measurement/analytical model; identify input estimates, distributions, Type A/B evaluations, sensitivity coefficients, units, degrees of freedom where used, covariance/correlation, combined standard uncertainty, expanded uncertainty, coverage factor and coverage probability. JCGM 100:2008 clauses 4–8 apply; the 2026 amendment requires higher-order or Monte Carlo treatment if nonlinearity is significant. This one-mole arithmetic is linear, but the missing source uncertainty semantics remain missing.
4. **Conforming:** predeclare intended use and specification/tolerance limits, then predeclare the decision rule, acceptance interval, guard band and consumer/producer risk treatment. JCGM 106:2012 clauses 7–9 make those distinct. The current `0.0001 g` and `0.000001 kJ` thresholds are regression tolerances; they are not uncertainty-derived acceptance intervals or guard bands.
5. **Contract-freeze eligible:** all freeze-required rows in `acceptance_matrix.csv` must be `PASS`; exact-head full gate and Vishnu must be green; unresolved unknowns must force `NOT_EVALUATED` or rejection; result classes must be structurally non-promotable; source bodies and software/data provenance must be immutable and verifiable. Any future physical claim additionally needs sample/batch/custody, method, instrument/configuration/firmware, calibration hierarchy, repeatability/reproducibility evidence, uncertainty, conformity rule, and separate Mahesh approval.

## Result-class boundary

| Class | Current evidence | Permitted conclusion |
|---|---|---|
| Evaluated reference data | NIST SRD 69 directly displays `ΔfH°liquid = -285.830 ± 0.040 kJ/mol`; molecular weights H2O `18.0153`, H2 `2.01588`, O2 `31.9988` | Transcribed reference values only; no local measurement or coverage interpretation |
| Historical primary measurement | Rossini/NBS 1931, Table 5 and conclusion: 9+9 combustion experiments; `285890 ± 40 absolute J/mol` at `25 °C`, `1 atm` | Independent historical sign/liquid-phase/scale support; not exact modern value or current replication |
| Local analytical output | Fraction/Decimal balance and enthalpy ledger; 37 focused tests; two CLI digests equal golden | Deterministic analytical-accounting regression only |
| Simulation | None; manifest says `quantum_or_dynamic_solver=none` | No solver accuracy, convergence, sensitivity, or validation claim |
| Physical measurement | None; `physical_experiment=none`, `physical_device_present=false` | No sample, instrument, calibration, yield, purity, production, or replication claim |

Deterministic bytes establish only a bounded software result. RFC 8785 explains why canonical representation helps repeatable hashing; it does not turn bytes into physical evidence. W3C PROV identifies entities, activities, agents, derivations and provenance-of-provenance; a hash string unverified against preserved bytes is not a complete provenance record.

## Current water quantities and unknowns

Pinned reaction and state:

`H2(g) + 0.5 O2(g) -> H2O(l)`, extent `1 mol`, `298.15 K`, `1 bar`, existing H2/O2 feedstock, ideal-gas standard-state convention, constant-pressure pressure-volume-work-only boundary, heat positive into the reacting system.

Independent calculation, without evaluator import:

| Quantity | Result |
|---|---:|
| Hydrogen atom residual | `0` |
| Oxygen atom residual | `0` |
| Total feed mass | `18.01528 g` |
| Conventional water mass | `18.0153 g` |
| Product-minus-feed rounding residual | `+0.00002 g` |
| System enthalpy change | `-285.830 kJ` |
| Heat into surroundings | `+285.830 kJ` |
| Minimum electricity | `null` |
| Upstream/process energy | `null` |

The reported NIST interval `0.040 kJ/mol` is `40,000` times the arithmetic regression tolerance `0.000001 kJ`. No coverage factor, coverage probability, component budget, sensitivity model or covariance was established from the inspected NIST record, so it is not converted into a standard/expanded uncertainty or used for conformity.

Isotope composition stays `UNRESOLVED`. CIAAW 2024 gives interval standard atomic weights H `[1.00784, 1.00811]` and O `[15.99903, 15.99977]` for normal materials, reflecting natural isotopic variation. Conventional formula mass cannot identify an actual sample. Conversion, rate, yield, purity, apparatus, device efficiency, heat recovery, reversible work/minimum electricity, feedstock production, separation, compression and all upstream energy remain unknown.

## Council runtime: measured evidence versus configuration

- **Configured/static main snapshot:** `agents/council.yaml` defines 13 teams and eight roles per team. The local `phase1-initial` file contains 104 logical roster entries and 104 tasks, all `queued`, with `running=0`, `completed=0`, `failed=0`. This is static main/local commissioning state, not authoritative current operations state.
- **Authoritative pre-cycle operations state (root-authenticated private repository):** `om-research-operations` head `9faaf28f901643c86fab5f4c372768c3c03f9339`, execution-state blob `ee77e2db1a505409688599a5ac82306a52447fd7`; `completed=84`, `queued=17`, `failed=3`, `running=0`.
- **Cycle 30 lifecycle start (root-authenticated private repository):** commit `b332556fbb982f1532a84ff46bc70ffb903ed43a`, execution-state blob `87aff1004b126afcc1af2d031ba7a67ff1503979`; `completed=84`, `queued=14`, `failed=3`, `running=3`. The delta binds three task starts to a durable state transition.
- **Direct current observation:** the collaboration runtime listed `/root` and three running specialists: `/root/fabrication_synth_c30`, `/root/metrology_lit_c30`, `/root/metrology_skeptic_c30`. This is real session-scoped execution, not a durable heartbeat or proof of a 104-worker fleet.
- **Private Cycle 29 evidence:** this role's public retrieval path returned HTTP `404` in both direct web access and curl. Root separately authenticated the artifact through the connected private-repository GitHub tool. The 404 is therefore an access limitation, not evidence that the artifact is absent; this role did not inspect or hash its private body.
- **Schedule/continuity boundary:** local static `activation.json` says scheduler enabled but `first_scheduled_run_verified=false`. Root-authenticated operations commits demonstrate actual durable progression, but the evidence provided to this role does not establish uninterrupted hourly execution, heartbeat/uptime, scheduler origin for every transition, or 104 simultaneous/persistent workers.
- **API/dependencies:** CPython `3.12.14` and PyYAML `6.0.3` are present; FastAPI and jsonschema are absent. `requirements.txt` uses version ranges, not an exact environment lock.

Therefore the evidence supports **durable operations progression plus bounded current specialist execution**, but not continuous 104-worker runtime readiness, uptime, completion of the full queue, or a live model-backed council service.

## Direct authoritative source verification

All public sources were accessed `2026-09-11`. `claim_source_ledger.json` preserves exact URLs, edition/section, quantities/units, evidence grade, direct-access result, limitations and decoded-response SHA-256. Fifteen of sixteen requested endpoints returned a response body and were hashed. The private Cycle 29 GitHub URL returned `404` only through this role's public path; root authenticated its existence separately, while its body hash remains unknown here. The H2 WebBook page timed out once in the web reader, then succeeded through raw retrieval and exact-text inspection.

Key primary/authoritative records:

- [BIPM JCGM register](https://www.bipm.org/en/committees/jc/jcgm/publications): current register includes JCGM 100:2008, Amendment 1:2026, JCGM 106:2012, GUM-1:2023, GUM-5:2026, GUM-6:2020 and JCGM 200:2012.
- [JCGM 100:2008(E)](https://www.bipm.org/documents/20126/2071204/JCGM_100_2008_E.pdf), corrected 2010, clauses 4–8: model, Type A/B evaluation, covariance, combined/expanded uncertainty, coverage and reporting.
- [JCGM 100:2008/Amd.1:2026](https://www.bipm.org/documents/20126/2071204/JCGM_100_Amd1_2026.pdf/18b8a72a-6caf-69e8-8bbd-dd13056a4a84?download=true&t=1785763281319&version=1.6), 4.1.4 and H.1.7: significant nonlinearity requires higher-order terms or Monte Carlo treatment.
- [JCGM 106:2012](https://www.bipm.org/documents/20126/2071204/JCGM_106_2012_E.pdf), clauses 7–9: tolerance/acceptance intervals, guard bands, decision rules and decision risks.
- [JCGM 200:2012 VIM3](https://www.bipm.org/documents/20126/2071204/JCGM_200_2012.pdf), 2.21, 2.25, 2.40–2.43: repeatability, measurement reproducibility, calibration hierarchy and metrological traceability.
- [NIST traceability policy](https://www.nist.gov/calibrations/traceability), Policy Statement: providers own traceability claims; citing NIST is insufficient; fitness also depends on uncertainty relative to need.
- [NIST TN 1297](https://www.nist.gov/pml/nist-technical-note-1297), 1994 edition, sections 2–7 and appendices A–B: uncertainty classification, combination, expansion and coverage.
- [NIST SRD 69 water](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2), condensed-phase thermochemistry: evaluated liquid formation enthalpy and displayed molecular weight.
- [Rossini 1931](https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf), Table 5 and Section XIII: historical calorimetry.
- [National Academies 2019](https://www.nationalacademies.org/read/25303/chapter/6), Chapter 3 Conclusion 3-1: computational reproducibility versus replication with new data.
- [W3C PROV-DM](https://www.w3.org/TR/prov-dm/), Recommendation 2013: entities, activities, agents, derivation and provenance-of-provenance.
- [RFC 8785](https://www.rfc-editor.org/rfc/rfc8785.html), sections 1 and 3.2: invariant canonical JSON for repeatable hashing; informational, not Standards Track.
- [CIAAW Standard Atomic Weights 2024](https://ciaaw.org/atomic-weights.htm): interval atomic weights and isotope-variation basis.

Response-body digests are known but bodies are not archived in this artifact package. Thus current transcription is independently checked, while freeze-grade source-byte immutability remains failed.

## Reproduction and integrity checks actually run

- Focused tests only: `tests.test_water_reference`, `tests.test_operations`, `tests.test_integrity_regressions` — `37/37` passed in `0.239 s`.
- Full repository unittest: **not run**; explicitly owned by the skeptic this cycle. Prior evidence says it failed one FastAPI import; current probe independently confirms FastAPI absent.
- Water CLI: two runs, each SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`, equal to stored golden.
- Prior artifact integrity: Cycle 27 `4/4`, Cycle 28 `5/5`, Cycle 29 `5/5`; aggregate `14/14` SHA256SUMS entries passed.
- External endpoint retrieval through this role: `15/16` succeeded and were hashed; one public-path `404`, with private existence authenticated separately by root.
- Current acceptance matrix: `32` criteria — `15 PASS`, `6 PARTIAL`, `11 FAIL`; `17` freeze-required criteria are not `PASS`.

## Assumptions, contradictions, dissent, and alternative interpretations

Assumptions retained:

- Existing H2/O2 feedstock and exactly one mole reaction extent are stipulated; no pathway creates matter or replaces inventory with energy.
- Both endpoints are at the stated reference temperature/pressure; only pressure-volume work is considered; macroscopic kinetic/potential changes are neglected.
- Decimal/Fraction arithmetic is exact for the transcribed decimal literals; source/reference uncertainty is separate.
- Local source hashes identify inspected files, but supplied commits are unauthenticated without Git metadata.

Contradictions and dissent:

- `13/13` water tests, two exact CLI replays and a stable golden are sufficient for the narrow analytical regression. They are insufficient for source immutability, an independent new-data replication, physical measurement reproducibility, uncertainty-aware conformity or continuous runtime readiness.
- The NIST `±0.040 kJ/mol` may be a useful evaluated interval, but the inspected record does not say whether it is standard uncertainty, expanded uncertainty, a particular coverage factor or coverage probability. Assigning one would be invented coverage.
- Traceability has two meanings here: W3C-style data/software provenance and VIM metrological traceability. The first is incomplete; the second is inapplicable because no local measurement result exists.
- The historical `285890 ± 40 absolute J/mol` closely supports the modern scale, but its unit realization and evaluation history differ; it must not be substituted as the exact modern value.
- An alternative freeze policy could accept a purely computational reference benchmark without a physical uncertainty budget. Even under that narrower policy, it still requires archived source bytes, authenticated exact revision/environment, strict class enforcement, a declared computational acceptance rule, independent replay and a green exact-head gate. Those conditions are not met.

## Falsifiers and closure conditions

- Falsify arithmetic if any atom residual is nonzero or the pinned results differ from `18.01528 g`, `18.0153 g`, `+0.00002 g`, `-285.830 kJ`, and `+285.830 kJ`.
- Falsify computational reproducibility if immutable bound inputs/code/environment fail to regenerate the asserted output within declared computational precision.
- Reject source binding if a digest is syntactically present but cannot be checked against archived bytes, or archived content lacks cited quantity/unit/state/edition.
- Reject uncertainty completeness if components, distributions, coefficients, covariance, combined uncertainty, coverage or reporting semantics are absent or inconsistent.
- Reject conformity if the result influenced the specification/decision rule, unknowns remain, or the acceptance interval/guard band/risk computation is missing.
- Reject metrological traceability for any measurement lacking defined measurand, sample identity/custody, instrument/configuration, calibration hierarchy and uncertainty contributions.
- Reject physical or energy promotion if simulation/analytical bytes are relabelled as observation, or if minimum electricity/upstream energy becomes non-null without a bounded evidenced process.
- Reject continuous runtime readiness without scheduler-triggered durable start/result records, later run evidence, failure visibility and a verifiable source revision.

Highest-value closure: archive and hash lawful authoritative source snapshots; execute from an authenticated exact checkout with locked environment; unify schema and semantic checks into a record-class-specific fail-closed validator; complete GUM uncertainty/covariance and JCGM-106 decision-rule semantics appropriate to the intended use; implement Vishnu; integrate the benchmark in Brahma; then let the skeptic run the required full gate. No physical progression is authorized.
