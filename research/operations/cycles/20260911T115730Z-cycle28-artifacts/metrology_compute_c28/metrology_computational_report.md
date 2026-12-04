# Cycle 28 metrology/verification computational scientist report

## Identity, scope and decision

- `task_id`: `phase1-initial/metrology_verification::computational_scientist`
- `team_id`: `metrology_verification`
- `role`: `computational_scientist`
- `run_id`: `20260911T115730Z-metrology-compute`
- actual execution reference: `/root/metrology_compute_c28`
- supplied draft PR head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- supplied main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- review date: `2026-09-11` UTC

**Decision: `REJECT_CONTRACT_FREEZE_AND_PHASE_PROMOTION`.** The exact one-mole water arithmetic and stored golden reproduce. A bounded task-scoped council runtime demonstrably executed and its focused operations/integrity tests pass. The current repository package nevertheless fails eight explicit criteria and leaves another six freeze-required criteria partial; 14 freeze-required criteria are not `PASS`. The full repository gate is not green, exact local Git identity is unavailable, external source bytes are unbound, and uncertainty/covariance/conformity semantics remain incomplete. No physical progression is authorized.

Vishnu: **`REJECT`** contract freeze. Mahesh: **`DIGITAL_ONLY`**. Phase 1 remains **`IN_PROGRESS`**.

## Independent arithmetic and golden replay

This is an independent local analytical calculation using Python `Decimal` and exact `Fraction` atom accounting. It does not import the repository evaluator for the numerical reconstruction.

For the stipulated endpoint `1 mol H2(g) + 0.5 mol O2(g) -> 1 mol H2O(l)` at `298.15 K` and `1 bar`:

| Quantity | Reproduced value |
|---|---:|
| H atom residual | `0` |
| O atom residual | `0` |
| Input mass | `18.01528 g` |
| Water mass | `18.0153 g` |
| Conventional-molar-mass rounding residual | `+0.00002 g` |
| System enthalpy change | `-285.830 kJ` |
| Heat into surroundings | `+285.830 kJ` |
| Minimum electricity | `null` |
| Upstream energy | `null` |
| Isotope status | `UNRESOLVED` |

The repository CLI output SHA-256 is `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`, identical to the stored golden byte-for-byte. The reported reference plus/minus interval is `0.040 kJ/mol`; its coverage factor, coverage probability and covariance are unknown. It is 40,000 times the `0.000001 kJ` arithmetic regression tolerance. The latter is therefore not a physical uncertainty or guard band.

## Evidence and result-class boundary

| Class | Evidence present | Permitted claim |
|---|---|---|
| Evaluated source data | NIST SRD 69 values pinned in the manifest | Transcribed formula masses and liquid-water formation enthalpy only |
| Primary measured data | Historical NBS calorimetry cited by the manifest | External historical support for sign, phase and approximately 285.9 kJ/mol scale only |
| Local analytical output | This independent Decimal/Fraction replay and repository analytical ledger | Deterministic arithmetic/software behavior only |
| Local model/simulation output | None; the repository model declares `analytical_reference_ledger` | No solver prediction claim |
| Project Om physical sample measurement | None | No sample, instrument, calibration, yield, purity or physical-production claim |

`minimum_electricity_kJ` and `upstream_energy_kJ` remain `null`; enthalpy is not silently promoted into either quantity.

## 23-criterion computational harness

The standard-library harness first accepts one internally complete analytical control package. It then injects invalid cases under the stable IDs `TST-MET-C27-001` through `TST-MET-C27-023`. **23/23 probes passed:** every invalid mutation was rejected with exact fail-closed semantics. The probes cover measurand/state/unit/value closure; result-class separation; real source-byte digest comparison; commit, evaluator, dependency, toolchain and runtime identities; calibration/instrument/sample nullability; Type A/B budget; coverage; covariance dimension/symmetry/positive-semidefiniteness; decision intervals/guard band/risk; method input binding; repeatability versus software reproducibility; non-finite values; isotope unknowns; unsupported energy; Vishnu; Mahesh; and freeze disposition.

That result validates the independent harness behavior, **not** the repository candidate schema. Static inspection found ten freeze-blocking schema gaps:

1. units are arbitrary nonempty strings and need not equal `measurand.unit`;
2. measurand records do not carry an explicit sign convention;
3. `uncertainty.status=complete` can have an empty budget and null combined/expanded uncertainty;
4. covariance need not be square, correctly ordered, symmetric or positive semidefinite;
5. decision interval objects have no bounds/unit shape and guard-band/risk consistency is unenforced;
6. toolchain and runtime identities are absent from explicit software provenance;
7. a digest-shaped `content_sha256` is not proven against retrieved bytes;
8. evaluated, analytical and model classes are not bound to their result kinds;
9. unresolved unknowns do not force `NOT_EVALUATED` or rejecting gates;
10. gate enums are not conditioned on unresolved record/package criteria.

The `jsonschema` package is unavailable, so Draft 2020-12 meta-validation was not executed. The candidate file parses as JSON only. No package was installed.

## Current water acceptance matrix

The executable replay recomputed the current statuses rather than reading prior summary counts:

| Status | Count |
|---|---:|
| `PASS` | 6 |
| `PARTIAL` | 6 |
| `FAIL` | 8 |
| `NOT_APPLICABLE` | 3 |

All eight explicit failures are freeze-required; all six partials are also freeze-required. Therefore `required_not_pass = 14` and `contract_freeze = REJECT`.

Explicit failures are source-byte binding (`MET-C27-005`), exact commit/tool/runtime provenance (`006`), uncertainty budget (`008`), coverage semantics (`009`), covariance treatment (`010`), decision rule/guard band (`011`), exact-head Vishnu closure (`021`), and full repository gate (`023`). Instrument, sample and measurement repeatability are not applicable only because no physical measurement occurred; they do not count as evidence of physical acceptance.

## Council runtime readiness

The configured council contains the `metrology_verification` team and `computational_scientist` role, and the backlog contains this exact research question. This run provides actual bounded execution evidence for one task-scoped role at `/root/metrology_compute_c28`; it does not prove a permanent or continuous council runtime and does not stand in for other specialist runs.

Focused council lifecycle/routing tests passed `24/24`. They verify roster/question mapping, timestamps, execution provenance, identity mismatch rejection, atomic lifecycle updates, immutable inputs and the fact that queued/configured agents are not automatically “running.” Runtime mechanics are therefore ready for bounded logical tasks in this snapshot. Scientific/phase readiness is still rejected because the metrology and repository gates are unresolved.

## Exact commands and observed results

Interpreter: `/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python`; CPython `3.12.14`; Linux `6.18.35`, x86_64, glibc `2.39`. Canonical runtime identity SHA-256: `71a5af12cfd781c714fa03f771f874948f92a79a450e3ac52b71c2ca97e3175e`.

```text
python -m py_compile metrology_acceptance_harness.py
# exit 0

python metrology_acceptance_harness.py \
  --project-root ../../Project-Om \
  --schema ../../cycle27/metrology_theory_c27/measurement_verification_contract.schema.json \
  --output metrology_acceptance_results.json
# exit 0; semantic probes 23 PASS, 0 FAIL

/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python \
  -m unittest tests.test_water_reference -v
# exit 0; Ran 13 tests; OK

/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python \
  -m unittest tests.test_operations tests.test_integrity_regressions -v
# exit 0; Ran 24 tests; OK

/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python \
  -m src.simulation.water_reference
# exit 0; stdout SHA-256 equals stored golden SHA-256

/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python \
  -m unittest discover -s tests -v
# exit 1; Ran 80 tests; FAILED (errors=1)
# 79 tests completed successfully; tests/test_council_startup.py could not import fastapi

/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python \
  -c "import jsonschema; print(jsonschema.__version__)"
# exit 1; ModuleNotFoundError: No module named 'jsonschema'

git rev-parse HEAD
# exit 128; fatal: not a git repository
```

The supplied main/PR SHAs are preserved as authenticated task context, but the local exported bytes cannot independently prove their commit origin.

## Fresh authoritative/primary source check

All sources were accessed `2026-09-11`; original response bytes were not exposed, so source `content_sha256` values remain intentionally `null`.

- [BIPM JCGM publication register](https://www.bipm.org/en/committees/jc/jcgm/publications), current register — **Grade A, authoritative register.** Lists JCGM 100:2008(E), Amendment 1:2026, JCGM 106:2012, GUM-1:2023, GUM-5:2026, GUM-6:2020 and JCGM 200:2012. It establishes identities, not water values.
- [JCGM 100:2008(E), corrected 2010](https://www.bipm.org/documents/20126/2071204/JCGM_100_2008_E.pdf), clauses 4.1-5.2, 6.2-6.3, 7-8 — **Grade A, normative guide.** Supports measurement models, Type A/B budgets, covariance, combined/expanded uncertainty and coverage reporting; it does not assign coverage to the WebBook interval.
- [JCGM 100:2008/Amd.1:2026](https://www.bipm.org/documents/20126/2071204/JCGM_100_Amd1_2026.pdf/18b8a72a-6caf-69e8-8bbd-dd13056a4a84?download=true&t=1785763281319&version=1.6), amendment to 4.1.4 and H.1.7 — **Grade A, current normative amendment.** Requires higher-order/Monte Carlo treatment when nonlinearity is significant; the present arithmetic is linear, so this does not close its missing uncertainty semantics.
- [JCGM 106:2012](https://www.bipm.org/documents/20126/2071204/JCGM_106_2012_E.pdf), clauses 3.3, 3.8, 8.2-8.3 and 9 — **Grade A, normative guide.** Distinguishes tolerance and acceptance intervals, guard bands and decision risks; it does not choose Project Om's rule.
- [JCGM 200:2012, VIM3](https://www.bipm.org/documents/20126/2071204/JCGM_200_2012.pdf), clauses 2.3, 2.21, 2.25 and 2.41-2.43 — **Grade A, normative vocabulary.** Separates measurand, repeatability, reproducibility and traceability; it grants no Project Om traceability.
- [NIST Policy on Metrological Traceability](https://www.nist.gov/calibrations/traceability), updated 2024-06-17 — **Grade A, authoritative policy.** Requires a documented unbroken calibration chain with uncertainty contributions; merely citing NIST is not traceability.
- [NIST Technical Note 1297](https://www.nist.gov/pml/nist-technical-note-1297), 1994 edition, sections 2-7 and appendices A-B — **Grade A, authoritative guideline.** Corroborates Type A/B, combined/expanded uncertainty, coverage and reporting requirements; it supplies no water budget.
- [NIST Chemistry WebBook SRD 69, H2O condensed phase](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2) — **Grade A-, authoritative evaluated data.** Supports the transcribed value, phase and molar mass, not a local measurement or complete uncertainty model.
- [NBS, “The Heat of Formation of Water”](https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf), 1931, 18 experiments — **Grade B, primary historical experiment.** Supports sign/phase/scale, not exact modern value or a Project Om replication.

Detailed source limitations, assumptions, dissent and falsification conditions are preserved in `metrology_sources.json`.

## Assumptions, dissent and falsification

- Existing H2/O2 feedstock, one-mole conversion and the standard-state endpoint are stipulated. Rate, yield, purity, apparatus and physical production are untested.
- Conventional formula molar masses are not a sample-specific isotope measurement.
- The strongest dissent is that 13 passing water tests and byte-identical output are enough for a narrow regression. That is accepted for software arithmetic only and rejected for metrological freeze.
- A second dissent—that the displayed `±0.040 kJ/mol` is automatically a complete uncertainty—is rejected absent coverage/budget/covariance evidence.
- Falsify the arithmetic if any independent exact replay changes atom balances, mass, residual, enthalpy or sign.
- Falsify reproducibility if exact bound source/manifest/evaluator/dependency/tool/runtime identities do not regenerate the canonical bytes.
- Reject conformity if uncertainty/covariance is unresolved where material or the decision rule/guard band was not fixed before result inspection.
- Reject a physical claim without sample/batch/custody, instrument/configuration/firmware, valid calibration chain and repeatability evidence.
- Reject energy progression if minimum electricity or upstream energy becomes non-null without a bounded process model and evidence.

## Blocking closure conditions

1. Archive and hash authoritative source bytes; verify each digest against the actual retrieved artifact.
2. Run on an authenticated exact Git checkout and bind commit, manifest, evaluator, dependency lock, toolchain, command and runtime.
3. Replace or strengthen the candidate schema with semantic validation for units, class-kind mapping, complete uncertainty, valid covariance, decision intervals/guard bands/risks, unresolved unknowns and gate conditioning.
4. Define an intended-use specification and precommitted JCGM-106-style conformity rule, or retain `NOT_EVALUATED`.
5. Install nothing implicitly; supply a reviewed dependency environment containing the declared repository requirements and a pinned Draft 2020-12 validator, then meta-validate and rerun.
6. Make the full exact-head repository gate green. Until then, do not check Phase 1 exit gates or freeze v0.1.
