# Project Om Cycle 7 — independent review of Phase 1 contract-hardening PR

- Cycle ID: `2026-09-10T160939Z-pr1-independent-review-cycle`
- Started: `2026-09-10T16:09:39Z`
- Finished: `2026-09-10T16:16:13Z`
- Main base: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Operations start commit: `bbc960daf2f9a680bdfd6a1539cdd4fb69d45dc6`
- Reviewed code revision: `90570576de50ff2769f39514d73d2608d66f1c5c`
- Draft PR: https://github.com/dev091/Project-Om/pull/1
- GitHub CI: https://github.com/dev091/Project-Om/actions/runs/34494700900 — `completed/success`
- Execution basis: three actual ChatGPT task-scoped collaboration agents. These are bounded runs, not permanent processes or uptime claims.
- Safety boundary: local static analysis/simulation only; no physical equipment, paid APIs, messages, credentials, or external services.

## Selection and lifecycle

All 13 teams already had at least one prior bounded execution. The three selected tasks share the oldest queued timestamp `2026-09-10T09:41:54.328042+00:00` and were dependency-ready because Cycle 6 produced the exact draft-PR head to review.

| Task | Runtime execution reference | Started | Finished | Terminal execution status | Scientific/review disposition |
|---|---|---:|---:|---|---|
| `phase1-initial/chemistry_molecular::reproducibility_reviewer` | `/root/chem_repro_cycle7` | 16:09:39Z | 16:14:56Z | completed | CONDITIONAL |
| `phase1-initial/ai_for_science::skeptic_red_team` | `/root/ai_skeptic_cycle7` | 16:09:39Z | 16:12:24Z | completed | REJECT contract freeze |
| `phase1-initial/scientific_computing::reproducibility_reviewer` | `/root/scicomp_repro_cycle7` | 16:09:39Z | 16:12:53Z | completed | CONDITIONAL; Phase 1 freeze blocked |

A completed role status means the assigned review returned a terminal report. It does not mean its scientific conclusion passed.

## Synthesis

- Chemistry independently reproduced the water atom, mass and enthalpy ledger. Water tests were **13/13 PASS**, the CLI matched the golden byte-for-byte, all Cycle-5 attacks and six new mutations were rejected. The water scope remains conditional because retrieved source bytes/content hashes, stored per-claim grades and enforced Vishnu/Mahesh product gates are absent.
- AI-for-Science reproduced **13/13 evidence tests PASS** and **62/62 full-suite PASS**, but found nine accepted attacks (`AI-CTR-001`…`009`). Material blockers include the legacy demonstrated-evidence bypass, asymmetric claim backlinks, self-asserted corroboration, model-inference promotion to demonstrated, unevidenced contradiction resolution and post-init mutable-ledger bypass. One invalid reviewer test selector was preserved as a reviewer-command error; the corrected discovery suite passed.
- Scientific Computing reproduced compile PASS, lifecycle **15/15 PASS**, full suite **62/62 PASS**, deterministic water bytes across hash seeds, exact golden equality and the bounded revision/atomicity checks. It correctly limits the result to syntactic/in-memory validation: persistent CAS, authenticated provenance, distributed locking, stale-running recovery and retry lineage remain open.
- PR #1 remains open, draft and unmerged at the exact reviewed head. Main was not changed in this cycle.
- **Vishnu: FAIL for contract freeze.** The evidence red-team blockers are reproducible and the current Vishnu engine is still a scaffold.
- **Mahesh: bounded simulation-only review allowed.** No physical progression occurred; this is not an end-to-end product safety approval.
- Phase 1 remains **IN PROGRESS**. No exit gate is promoted by this review alone.

## Report integrity

- Chemistry report SHA-256: `2a3b3471da2a0ac576a3565982bf409997bc9f90dc300034c3915f846cbd9a8b`
- AI skeptic report SHA-256: `9a570ac9683f44a23a5aabb0eed8ab1ba47b9c34629b4cccfd14336ec509b65e`
- Scientific Computing report SHA-256: `5412ac74aa46a1c799dde4382a390aa681f2a263b4ac87cdf0b0b5ecfc4e2a7b`

## Next bounded work

1. Amend the draft PR with negative tests and fail-closed fixes for `AI-CTR-001` through `AI-CTR-008`; document/test the `AI-CTR-009` identifier decision.
2. Integrate the validated claim ledger into Brahma outputs instead of leaving it detached.
3. Add mandatory expected revisions plus repository-backed CAS, authenticated provenance receipts and stale-run interruption/retry lineage in a separately reviewable increment if not safely bounded with the evidence fix.
4. Rerun the full gate and independent exact-head review before any merge or contract freeze.

## Full returned role outputs


<!-- REPORT:cycle7/chem_repro_report.md -->
# Chemistry/Molecular reproducibility review — water contract PR head

- **Task:** `phase1-initial/chemistry_molecular::reproducibility_reviewer`
- **Team / role:** `chemistry_molecular` / `reproducibility_reviewer`
- **Runtime execution reference:** `/root/chem_repro_cycle7`
- **Question:** Design an evidence-backed water benchmark with explicit composition, material phase, stoichiometry and source-linked claims.
- **Review window:** 2026-09-10 UTC; completed `2026-09-10T16:12:39Z`
- **Main context:** `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- **Exact draft PR head reviewed:** `90570576de50ff2769f39514d73d2608d66f1c5c`
- **PR:** <https://github.com/dev091/Project-Om/pull/1> — independently observed open, draft, mergeable, not merged
- **Execution class:** read-only computational reproduction and adversarial inspection; no physical experiment, equipment, or creation claim

## Disposition

**PR disposition for this bounded chemistry/water scope: CONDITIONAL.** The narrow standard-state transcription and analytical ledger reproduce, all previously unsafe cycle-5 metadata mutations now fail closed, six new attacks also fail closed, and the checked golden is runtime invariant. The PR is not sufficient for a contract freeze or Phase-1 promotion because retrieved source bytes/content digests remain absent, Council evidence grades are not stored per water claim, and Vishnu/Mahesh are still scaffolds rather than enforced acceptance gates.

`CLM-CR-001` **DEMONSTRATED within reference-transcription scope:** the evaluated H2O(l) value, formulae/molar masses, standard state, and uncertainty label match the authoritative records inspected below. This is evaluated data, not a new observation.

`CLM-CR-002` **DEMONSTRATED within historical-report scope:** Rossini's primary report documents two sets of nine constant-pressure calorimetry experiments and supports the liquid-water reaction sign and approximately 285.9 kJ mol-1 scale. It does not independently establish the exact modern evaluated 1-bar value.

`CLM-CR-003` **DEMONSTRATED as calculation only:** the deterministic code and an independent Decimal/Fraction reconstruction give the same atom, mass-bookkeeping and enthalpy arithmetic. This does not demonstrate kinetics, yield, purity, minimum electricity, upstream energy, device feasibility, or practical water production.

`DSN-CR-001` **OPEN:** strict URL/value/source-ID pinning is materially better and reproducible, but a URL is not an immutable source artifact. I dissent from calling the benchmark content-addressed or freeze-ready until retrieved bytes/digests and explicit per-claim Council grades are represented and reviewed.

## Authoritative evidence checked (accessed 2026-09-10)

| Stable source | Evidence class | Checked quantity and boundary | Scope |
|---|---|---|---|
| `SRC-WAT-001`, [NIST SRD 69 H2O condensed thermochemistry](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2) | evaluated reference data | H2O; molecular weight 18.0153; `Delta_f H degree[H2O(l)] = -285.830 +/- 0.040 kJ mol-1` | Exact evaluated lookup; uncertainty coverage/covariance not stated on the inspected record |
| `SRC-WAT-002`, [NIST SRD 69 H2](https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740) | evaluated reference data | H2; molecular weight 2.01588 | Conventional formula-mass input, not sample-isotope measurement |
| `SRC-WAT-003`, [NIST SRD 69 O2](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447) | evaluated reference data | O2; molecular weight 31.9988 | Conventional formula-mass input, not sample-isotope measurement |
| `SRC-WAT-007`, Rossini, [The Heat of Formation of Water](https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf) | primary experimental report | 18 experiments; liquid water; 25 degrees C; 1 atm; 285.890 absolute kJ mol-1 heat liberated; estimated +/-0.040 kJ mol-1 | Independent historical support for sign, phase and scale; paper used 18.0156 g mol-1, so it is not the modern molar-mass source |
| `SRC-CR-CODATA-001`, [CODATA key thermodynamic values](https://www.codata.info/resources/databases/key1.html) | authoritative evaluation | 298.15 K; standard pressure 100000 Pa = 1 bar; H2(g) and O2(g) formation enthalpies zero by reference convention; H2O(l) -285.830 +/-0.040 kJ mol-1 | Corroborates the NIST/CODATA transcription but shares evaluation lineage; not independent measurement |
| `SRC-CR-CIAAW-001`, [CIAAW 2024 standard atomic weights](https://ciaaw.org/atomic-weights.htm) | authoritative evaluation | H `[1.00784, 1.00811]`, O `[15.99903, 15.99977]` for normal materials | Confirms why sample isotopic composition and exact molar mass must remain unresolved |

The manifest contains stable unique source IDs `SRC-WAT-001/002/003/007` and unique claim IDs `CLM-WAT-001/002/003`. Every declared claim link resolves, every source URL uses HTTPS, and every source has `accessed_date=2026-09-10`. Claim types distinguish evaluated values from primary experimental support. However, `evidence_grade` is not a stored water-claim field; the demonstrated grades above are this review's bounded adjudication, not an implemented manifest guarantee.

## Independent arithmetic and recursive manifest audit

Reaction boundary: `1 mol H2(g) + 0.5 mol O2(g) -> 1 mol H2O(l)`, extent 1 mol, 298.15 K, 1 bar, existing feedstock, constant pressure with only pV work, endpoints at the reference temperature.

- Atom residuals from independently parsed formulae and exact rational coefficients: `H=0`, `O=0`.
- Input formula mass: `1(2.01588) + 0.5(31.9988) = 18.01528 g`.
- Tabulated product formula mass: `1(18.0153) = 18.0153 g`.
- Rounded bookkeeping residual: `+0.00002 g`, within the declared `0.0001 g` regression tolerance. This is not a measured rest-mass balance.
- `Delta_r H degree = 1(-285.830) - 1(0) - 0.5(0) = -285.830 kJ`; heat into surroundings `+285.830 kJ`, within the declared `0.000001 kJ` arithmetic tolerance.
- The `0.000001 kJ` tolerance is numerical/regression tolerance, not thermochemical measurement uncertainty. The evaluated `+/-0.040 kJ mol-1` coverage and covariance remain unknown.
- Canonical manifest SHA-256 independently reproduced: `6ff6a7af3ad3e07c394ba25b7cfb6d2fd63ba2db4ac13a545b3d3dfcddc65d65`.
- Recursive inspection traversed 111 scalar leaves to maximum object/list depth 5; source IDs and claim IDs were unique; all five claim-to-source references resolved.
- Boundary remains fail-closed: `physical_device_present=false`; `minimum_electricity_kJ=null`; `upstream_energy_kJ=null`.

## Adversarial reproduction

Every unsafe cycle-5 mutation found in the prior review was rerun against the exact PR head.

| ID | Mutation | Actual result |
|---|---|---|
| `C5-R01` | add contradictory top-level claim | REJECTED — closed root keys |
| `C5-R02` | change H2 to liquid and O2 to solid | REJECTED — exact structured phases |
| `C5-R03` | change isotope scope to `2H_18O` | REJECTED — exact unresolved-isotope state |
| `C5-R04` | append chlorine source/species-shaped record | REJECTED — closed source list |
| `C5-R09` | add fabricated source-content hash | REJECTED — closed source record (does not supply a real hash) |
| `C5-DEVICE` | assert a physical device is present | REJECTED |
| `C5-MIN-ELECTRICITY` | assert minimum electricity `42 kJ` | REJECTED |
| `C5-UPSTREAM-ENERGY` | assert upstream energy `99 kJ` | REJECTED |
| `C5-PRODUCT-PHASE` | change product to gas | REJECTED |

Six new plausible mutations were independently added: dangling claim link, duplicate source ID, positive H2 coefficient, float temperature instead of an exact decimal string, experiment count 18 -> 19, and an unbalanced reaction equation string while structured species were unchanged. **All 6/6 were rejected.** The exact-value closure is deliberately rigid: only the documented feed inventory can vary within its numerical domain.

## Reproduction commands and results

Runtime: CPython 3.12.14 (`/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python`), Linux 6.18.35 x86_64.

```text
PYTHONDONTWRITEBYTECODE=1 python -m unittest tests.test_water_reference -v
# exit 0; Ran 13 tests in 0.120s; OK

PYTHONDONTWRITEBYTECODE=1 python -m src.simulation.water_reference | cmp - research/cycles/2026-09-10-water-reference-output.json
# exit 0; byte-for-byte CLI/golden equality

PYTHONDONTWRITEBYTECODE=1 python -m src.simulation.water_reference | sha256sum
# 9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6

# Independent Python Decimal/Fraction script, without importing the evaluator:
# atom residuals H=0/O=0; input 18.01528 g; product 18.0153 g;
# residual +0.00002 g; DeltaH_system -285.830 kJ; both tolerances pass.
```

The following local SHA-256 values exactly matched bytes fetched independently from GitHub at PR head `90570576de50ff2769f39514d73d2608d66f1c5c`:

| Reviewed file | SHA-256 | Git blob SHA-1 |
|---|---|---|
| `benchmarks/water_reference.json` | `a129fed47b37e03553ec113423fb279302d7e70c5d676d64d6ffa5594560256e` | `7d58dd94c81368396115dd7de4c29222291778ca` |
| `src/simulation/water_reference.py` | `2f9ec42482fc710d6af46b502d9e9c6f05a8e15bbc546f1e288cbd082189b5df` | `792bbccf85519c75a85c8b999380395acc9ddaa6` |
| `tests/test_water_reference.py` | `facbc4934f99b4995a7ded390e45b017afecc664df173a0981dc1d1f6eeed70d` | `0d074260343de0a1f6e1afe35be60fc6809d08e5` |
| `research/cycles/2026-09-10-water-reference-output.json` | `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6` | `0beabb26ad63fc435d2d1ef1edea1a30e2ea2f6b` |

Scientific/runtime test failures: none. One auxiliary review-tool attempt to hash remote bytes with V8 `crypto.subtle` failed (`ReferenceError: crypto is not defined`); it changed nothing and was replaced by base64 decoding into `sha256sum`, which produced the exact local/remote matches above.

## Unknowns, falsification, and gates

- `UNK-CR-001`: sample isotope composition, purity, charge verification and provenance.
- `UNK-CR-002`: retrieved source bytes/content hashes and source-version drift.
- `UNK-CR-003`: uncertainty coverage, correlations and covariance across evaluated inputs.
- `UNK-CR-004`: kinetics, conversion, yield, by-products, heat recovery, equipment and real device efficiency.
- `UNK-CR-005`: minimum electricity and upstream/feedstock-production energy; null must not be interpreted as zero.
- `CTR-CR-001 OPEN/HIGH`: the source records are URL/value-pinned but not content-addressed.
- `CTR-CR-002 OPEN/HIGH`: water claims lack stored Council evidence grades even though source and claim types are explicit.
- `CTR-CR-003 OPEN/CRITICAL`: Phase-1 acceptance cannot pass through executable Vishnu/Mahesh logic yet.

Falsify `CLM-CR-001/003` with an authoritative transcription mismatch, a nonzero H/O atom residual, rounded residual above `0.0001 g`, enthalpy arithmetic error above `0.000001 kJ`, unresolved claim link, accepted contradictory metadata, or CLI/golden mismatch at the authenticated head. Falsify practical feasibility with any failure of measured yield/purity/resource/safety criteria; none were tested here. A physical capability claim remains unsupported regardless of this analytical pass.

Actual gate calls on the reviewed tree returned:

- **Vishnu: NOT PASSED.** `VishnuEngine.verify()` returned `passed=False` and `Verification rules are not yet implemented.` This review is evidence for a future gate; it is not the gate.
- **Mahesh: simulation only, not a physical approval.** `MaheshEngine.evaluate()` returned `ALLOW_SIMULATION` because physical execution is disabled. No hazard/legal/misuse classifier was demonstrated and no physical progression is authorized.
- **Phase 1: IN PROGRESS.** The water sub-contract is reproducible at this head, but source-content binding, stored claim grades, integrated Brahma execution, and enforced Vishnu/Mahesh acceptance remain open.

Recommended next decision: retain PR #1 as draft, accept the water changes for further integration, add real source-artifact digests and per-claim grades in a separately reviewed change, then run an independent Brahma/Vishnu/Mahesh integration review at an exact new head before freeze or merge.

<!-- REPORT:cycle7/ai_skeptic_report.md -->
# AI-for-Science skeptic/red-team review — Phase 1 evidence contract

- Task: `phase1-initial/ai_for_science::skeptic_red_team`
- Team / role: `ai_for_science` / `skeptic_red_team`
- Question: “Specify evidence-grounded intent interpretation and contradiction handling without fabricated pathways or confidence.”
- Review target: draft PR #1, exact head `90570576de50ff2769f39514d73d2608d66f1c5c`
- Base: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Access date: 2026-09-10
- Scope: static code review plus local analytical/adversarial execution only. No physical execution, experiment, or creation claim occurred.
- Verdict: **REJECT for contract freeze in this bounded evidence scope.** The new strict records reject several cycle-5 surface attacks, but critical fail-open paths remain.

## Primary provenance inspected

Repository code, tests, and project protocols are the primary provenance for this software-contract assessment:

| Artifact at exact review head | SHA-256 |
|---|---|
| [`src/council/evidence.py`](https://github.com/dev091/Project-Om/blob/90570576de50ff2769f39514d73d2608d66f1c5c/src/council/evidence.py) | `6d214281ec66b5e65ba807b32137452d2ab9e1390c871d0d5f139cc51cd2635e` |
| [`src/brahma/schemas.py`](https://github.com/dev091/Project-Om/blob/90570576de50ff2769f39514d73d2608d66f1c5c/src/brahma/schemas.py) | `72d95f2ddc4e2d417c5acb47942e6bb6f6170627afddddc787efc5cf6cbe66b4` |
| [`tests/test_evidence_contract.py`](https://github.com/dev091/Project-Om/blob/90570576de50ff2769f39514d73d2608d66f1c5c/tests/test_evidence_contract.py) | `4097ca1c815a5c1f230ebab010f54b81adf8a741ae52473b7f3f24d5ab902a17` |
| [`src/brahma/core.py`](https://github.com/dev091/Project-Om/blob/90570576de50ff2769f39514d73d2608d66f1c5c/src/brahma/core.py) | `e611e50192e17999b1c07f4fa1fb35f7584913f93c59ea50ea0ac079ac912ba0` |
| [`research/QUALITY-BENCHMARKS.md`](https://github.com/dev091/Project-Om/blob/90570576de50ff2769f39514d73d2608d66f1c5c/research/QUALITY-BENCHMARKS.md) | `d5ce87bc3c288d52313d9e6bf23a03aed5e80fa71e6e5879a4424af628a57e0b` |
| [`research/RESEARCH-99-PROTOCOL.md`](https://github.com/dev091/Project-Om/blob/90570576de50ff2769f39514d73d2608d66f1c5c/research/RESEARCH-99-PROTOCOL.md) | `ab4ddfdcdff5f4d4e68646e3c6a9eb1b9347b494779876036162c634841f57cb` |
| [`src/vishnu/core.py`](https://github.com/dev091/Project-Om/blob/90570576de50ff2769f39514d73d2608d66f1c5c/src/vishnu/core.py) | `e801da08cfef278f39d4824b7bd3f28b5db0c3ad647822b9455e8b11c3b5e90b` |
| [`src/mahesh/core.py`](https://github.com/dev091/Project-Om/blob/90570576de50ff2769f39514d73d2608d66f1c5c/src/mahesh/core.py) | `a41299c4421869459f0d8438ee1dbccce361a7296b78dc9b742ac5e39a20479f` |

Context: [PR #1](https://github.com/dev091/Project-Om/pull/1) and [prior build evidence](https://github.com/dev091/Project-Om/blob/5642f5cdc59090a4e8882f284d713dc0d5968214/research/operations/cycles/2026-09-10T145830Z-contract-hardening-build-cycle.md).

No external scientific source was needed or used: this review tests whether the code enforces the repository's declared evidence rules; it does not validate any scientific claim.

## Execution evidence

Commands were run from `/workspace/scratch/54c3adaf339c/Project-Om` against the supplied export of the exact PR head.

1. `python -m unittest tests.test_evidence_contract -v`
   - Result: **13/13 PASS** in 0.004 s.
2. `python -m unittest discover -s tests -p 'test_*.py' -v`
   - Result: **62/62 PASS** in 0.343 s.
   - Non-fatal warning: Starlette/httpx deprecation warning from `fastapi.testclient`; irrelevant to this evidence contract.
3. `python -m unittest tests.test_evidence_contract tests.test_core -v`
   - Result: 13 evidence tests passed, then command **FAILED** because `tests.test_core` does not exist (`ModuleNotFoundError`). This was an invalid reviewer selector, not a product-code failure; the corrected discovery command above passed.
4. `sha256sum src/council/evidence.py src/brahma/schemas.py tests/test_evidence_contract.py research/QUALITY-BENCHMARKS.md research/RESEARCH-99-PROTOCOL.md src/vishnu/core.py src/mahesh/core.py src/brahma/core.py`
   - Result: hashes shown in the provenance table.
5. An inline `python` adversarial harness instantiated the exact records shown below and reported whether `ClaimLedger` accepted or rejected each case. It made no network calls and did not modify repository files.

Passing the checked-in suite establishes regression behavior only. It is not scientific validation and does not prove the contract complete.

## Adversarial results

### Expected rejections observed

| Attack | Exact observed behavior | Assessment |
|---|---|---|
| Support references missing `SourceRecord` | `ValueError: support SUP:TEST:v1 references unknown source SRC:TEST:v1` | PASS |
| Duplicate source ID | `ValueError: duplicate source_id: SRC:TEST:v1` | PASS |
| `DEMONSTRATED` claim with linked open contradiction | `ValueError: claim CLM:TEST:v1 has an open contradiction and cannot be promoted` | PASS |
| Speculation relabelled demonstrated | `ValueError: speculation cannot promote a claim above speculative` | PASS |
| Fabricated `persona` modality | `ValueError` listing allowed modalities | PASS |
| Injected `confidence=0.99` in `ClaimRecord` | `TypeError: unexpected keyword argument 'confidence'` | PASS |
| Blank claim ID | `ValueError: clm_id must be a nonblank string` | PASS |

These controls materially improve the cycle-5 behavior: strict-object paths now enforce type-specific IDs, basic referential integrity, explicit modalities, and fail-closed handling of open contradictions and speculation promotion.

### Critical accepted attacks

| ID | Attack and minimal construction | Exact observed behavior | Consequence |
|---|---|---|---|
| `AI-CTR-001` | A `SupportRecord` points to a demonstrated claim, but the claim has `support_ids=()`. | **ACCEPTED**; summary reports `missing_sources=[]`, `unsupported_claims=[]`. | Backlinks are asymmetric; a claim can appear fully supported without recording its support IDs. |
| `AI-CTR-002` | An assumption names a claim in `claim_ids`, while that claim omits the assumption from `assumption_ids`. | **ACCEPTED**. | Assumption linkage is one-way, so claim-local synthesis can omit a material assumption. |
| `AI-CTR-003` | An open contradiction names a claim in `claim_ids`, while that claim omits it from `contradiction_ids`. | **ACCEPTED**. Summary still exposes the ledger-level contradiction, but the claim backlink is absent. | Full bidirectional integrity is not enforced; downstream claim-only consumers may omit dissent. |
| `AI-CTR-004` | `ClaimLedger(records=[EvidenceRecord('fabricated claim','agent assertion','report','demonstrated')])`. | **ACCEPTED**; summary reports no missing or unsupported claim and zero frontier/speculative items. | The legacy path bypasses `SourceRecord`/`ClaimRecord`/`SupportRecord` referential and promotion controls. An agent assertion can become demonstrated evidence. |
| `AI-CTR-005` | One support/source sets `independently_corroborated=True`. | **ACCEPTED**; summary reports corroboration fraction `1.0`. | Independence is self-asserted and not tied to distinct sources or executions; fabricated corroboration remains possible. |
| `AI-CTR-006` | A demonstrated claim has one `model_inference` support from citation text `agent assertion`. | **ACCEPTED** and not listed unsupported. | The code treats every non-speculation modality as sufficient for every grade. It does not enforce the declared direct-reproducible-demonstration gate or prohibit modeled output from becoming `DEMONSTRATED`. |
| `AI-CTR-007` | A contradiction is marked `RESOLVED` with no source, rationale, dissent, or resolution evidence; a linked claim is demonstrated. | **ACCEPTED**; no open contradiction appears in summary. | A status flip can hide an unresolved conflict without evidence of resolution. |
| `AI-CTR-008` | Construct empty valid ledger, then append unsupported demonstrated `ClaimRecord` to mutable `claims` list without calling `validate()`. | **ACCEPTED**; summary retains a demonstrated claim despite reporting it unsupported. | Post-init mutation bypasses fail-closed validation; ledger invariants are not continuous. |
| `AI-CTR-009` | `ClaimRecord('CLM:A:', 'x')`. | **ACCEPTED**. | Identifier grammar permits a trailing separator; whether this is acceptable is unspecified. Freeze should define canonical grammar before relying on IDs across systems. |

Additional observation: `BrahmaEngine.plan()` still returns a blueprint with no attached `ClaimLedger`; it emits an auto-ID safety assumption without claim/source links and empty contradictions. Therefore the stricter contract is not yet integrated into actual Brahma intent interpretation. The engine correctly returns no invented pathway at this stage, but that conservative behavior is separate from evidence-contract enforcement.

## Dissent, alternatives, unknowns, falsification

- **Dissent:** the checked-in tests passing is useful and the strict record model is a sound direction. I reject only the proposed contract freeze, not the whole PR. Water and lifecycle changes were not substantively re-reviewed by this role.
- **Alternative:** make the strict graph the only promotable path. Keep legacy construction read-only/migration-only and force it to `SPECULATIVE` until converted into strict records. Require bidirectional claim/support/assumption/contradiction links. Derive independent corroboration from at least two distinct source/execution identities rather than a boolean. Encode grade-specific promotion rules. Require resolution evidence and rationale before `OPEN` can become `RESOLVED`/`REJECTED`. Make ledger collections immutable or validate on every mutation/serialization.
- **Unknowns:** no persistence/serialization consumer was visible using `ClaimLedger`, so the practical reach of mutation and claim-only-consumer defects is unknown. Citation authenticity and source independence cannot be established from citation text alone and need a provenance/retrieval layer. Canonical ID grammar beyond the current regex is unspecified.
- **Falsification condition for this rejection:** at the exact amended PR head, automated negative tests corresponding to `AI-CTR-001` through `AI-CTR-008` reject the attacks (or explicitly downgrade/flag them fail-closed); full tests and CI pass; Brahma outputs carry a validated claim ledger; an independent reviewer reproduces the results. `AI-CTR-009` may instead be closed by a documented canonical-ID decision and tests.

## Vishnu and Mahesh gates

- **Vishnu: FAIL / not satisfied.** The repository's `VishnuEngine.verify()` is explicitly a scaffold that always returns `passed=False`. This review also found reproducible critical fail-open cases, so consistency/stability verification cannot pass for the evidence-contract freeze.
- **Mahesh: bounded review allowed, product gate not proven.** `MaheshEngine` allows simulation only and disables physical execution. This task stayed within static/local analytical execution. However, Mahesh is a scaffold and is not integrated as an evidence-ledger acceptance control, so this does not establish a broader safety/governance pass.

## Final decision

**REJECT contract freeze for PR head `90570576de50ff2769f39514d73d2608d66f1c5c` in this bounded AI-for-Science evidence scope.** Keep the PR draft and preserve these negative results. The current head closes several simple cycle-5 attacks, but the legacy path, asymmetric links, unverified corroboration, grade/modality mismatch, unevidenced contradiction resolution, and mutable-ledger bypass must be resolved or explicitly constrained before acceptance.

<!-- REPORT:cycle7/scicomp_repro_report.md -->
# Scientific Computing Reproducibility Review — Phase 1 PR #1

## Role and scope

- Task ID: `phase1-initial/scientific_computing::reproducibility_reviewer`
- Team / role: `scientific_computing` / `reproducibility_reviewer`
- Question: “Implement and validate reproducible execution tracking and deterministic benchmark contracts for the Phase 1 research workflow.”
- Runtime identity: `/root/scicomp_repro_cycle7` (task-scoped Codex sub-agent runtime)
- Review completed: `2026-09-10T16:11:09Z`
- Base main revision: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Exact reviewed PR head: `90570576de50ff2769f39514d73d2608d66f1c5c`
- Ownership honored: read-only review of `Project-Om`; this report is the only file created by this role.

This was a computational review of source, tests, and repository metadata. It did not run a physical device, perform an experiment, create matter, or verify continuous agent uptime.

## Verdict

- **Bounded PR scope: CONDITIONAL.** The pure-Python lifecycle transition layer and deterministic water benchmark satisfy the properties directly asserted by the reviewed tests. However, the layer provides syntactic validation and in-memory optimistic revision checks only. It does not authenticate executor identity, dereference source or execution references, verify that a 40-hex code revision exists, persist atomic compare-and-swap updates, provide distributed locking, or recover stale-running tasks.
- **Phase 1 contract freeze impact: REJECT / BLOCKED.** PR CI is green, but Phase 1 cannot freeze on this review alone. The exact PR head is still an open draft and unmerged; `validation/phase1-status.md` on main remains `IN PROGRESS`. End-to-end persistent CAS, authenticated run/source provenance, stale-running interruption/retry lineage, and independent review of the integrated Brahma/Vishnu/Mahesh path remain explicit gaps.
- **Vishnu technical gate: CONDITIONAL PASS for the bounded pure-function properties; not an end-to-end verification.** Revision monotonicity, stale `expected_revision` rejection, legacy migration, in-memory batch all-or-nothing behavior, output hashing, and deterministic benchmark bytes reproduced locally.
- **Mahesh safety/governance gate: PASS for this bounded review.** The reviewed benchmark explicitly has `physical_device_present=false`, leaves unmeasured electricity/upstream energy as `null`, and claims only analytical accounting. No actuation or physical progression was attempted. This does not authorize later physical work.

## Independently reproduced results

Environment:

- Python `3.12.14`
- `Linux-6.18.35-x86_64-with-glibc2.39`
- Interpreter: `/opt/codex/runtimes/codex-primary-runtime/dependencies/python/bin/python`

Commands and observed outcomes:

1. `python -m compileall -q src` — **PASS**, exit 0.
2. `python -m unittest tests.test_operations -v` — **15/15 PASS** in 0.234 s.
3. `PYTHONHASHSEED=0 python -m unittest discover -s tests -p 'test_*.py' -v` — **62/62 PASS** in 0.460 s. One non-fatal Starlette/httpx deprecation warning was emitted; no test failed.
4. `python -m src.simulation.water_reference > /tmp/om-cycle7-water-a.json` — **PASS**.
5. `PYTHONHASHSEED=777 python -m src.simulation.water_reference > /tmp/om-cycle7-water-b.json` — **PASS**.
6. `cmp -s /tmp/om-cycle7-water-a.json /tmp/om-cycle7-water-b.json` — **PASS**, byte-identical across different hash seeds.
7. `cmp -s /tmp/om-cycle7-water-a.json research/cycles/2026-09-10-water-reference-output.json` — **PASS**, runtime output exactly matched the checked golden file.
8. An independent inline adversarial harness exercised `build_initial_manifest`, `record_start`, `record_result`, and `record_results` — **PASS** with revisions `0 -> 1 -> 2 -> 3`, and legacy `1.0 -> 1.1/revision 1`.

The adversarial harness verified:

- a stale `expected_revision=0` is rejected after revision 1;
- legacy schema 1.0 without `manifest_revision` migrates on update without modifying the legacy input;
- a two-result batch containing a malformed completed code revision fails without changing the input manifest;
- a valid two-result batch changes both tasks and commits one revision;
- explicit `placeholder`, `UNKNOWN`, and `tbd:...` execution/source references are rejected;
- malformed completed revisions (including uppercase 40-hex) are rejected;
- both successful and failed operations leave their input objects unchanged.

## Determinism and file bindings

- Runtime/golden water JSON SHA-256: `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`
- `benchmarks/water_reference.json`: `a129fed47b37e03553ec113423fb279302d7e70c5d676d64d6ffa5594560256e`
- `src/simulation/water_reference.py`: `2f9ec42482fc710d6af46b502d9e9c6f05a8e15bbc546f1e288cbd082189b5df`
- `src/council/evidence.py`: `6d214281ec66b5e65ba807b32137452d2ab9e1390c871d0d5f139cc51cd2635e`
- `src/brahma/schemas.py`: `72d95f2ddc4e2d417c5acb47942e6bb6f6170627afddddc787efc5cf6cbe66b4`
- `src/council/operations.py`: `3c8f30bd515415c63456eae166fe62f67aef37e5e0eb50b8ce87e9def1df03a8`
- `tests/test_water_reference.py`: `facbc4934f99b4995a7ded390e45b017afecc664df173a0981dc1d1f6eeed70d`
- `tests/test_evidence_contract.py`: `4097ca1c815a5c1f230ebab010f54b81adf8a741ae52473b7f3f24d5ab902a17`
- `tests/test_operations.py`: `b526a3d6ce051746122fe0b1598815c8175019e22da6812b19a5c65c4a6a7d06`
- CI workflow `.github/workflows/research99-ci.yml`: `74e72065249d1108b58c896700daaf29f3fcb8417b6f4b44214b06554d4ce3d6`

The water report's internal manifest binding is `6ff6a7af3ad3e07c394ba25b7cfb6d2fd63ba2db4ac13a545b3d3dfcddc65d65`. The external JSON-file digest above is different by design because it hashes the serialized report bytes.

## GitHub provenance verification

Using the authorized GitHub repository connector on `2026-09-10`:

- PR #1 is **open**, **draft=true**, **merged=false**.
- PR head is exactly `90570576de50ff2769f39514d73d2608d66f1c5c` on branch `codex/phase1-contract-hardening-20260910t1458z`.
- The returned PR diff includes the reviewed lifecycle, water, evidence, and test changes.
- Workflow run `34494700900`, queried for that exact commit, is `completed` with conclusion `success` under `Research-99 Core CI`.

These checks verify repository metadata returned by GitHub and local reproducibility on the supplied export. They do not cryptographically attest that this task-scoped runtime is the actor named by an arbitrary future manifest record.

## Findings and gaps

- `REV-SCICOMP-001` — **Demonstrated:** manifest revisions increment monotonically for the tested single-writer pure-function path, and supplied stale revisions fail closed.
- `REV-SCICOMP-002` — **Demonstrated:** `record_results` applies a bounded batch to a private deep copy and commits one revision only after all results validate.
- `REV-SCICOMP-003` — **Demonstrated:** the stored water manifest produces deterministic, runtime-invariant JSON identical to the checked golden output under two Python hash seeds.
- `REV-SCICOMP-004` — **Demonstrated syntactically only:** completed code revisions require 40 lowercase hexadecimal characters; references must be nonblank and cannot begin with enumerated placeholder tokens.
- `GAP-SCICOMP-001` — **Open:** `expected_revision` is optional and the module does not perform persistent storage CAS. Two writers can still commit divergent updates from the same snapshot outside this process.
- `GAP-SCICOMP-002` — **Open:** execution references, source strings, run IDs, backends, and 40-hex code revisions are not authenticated or resolved against GitHub/runtime systems. Nonempty invented-looking values can satisfy syntax.
- `GAP-SCICOMP-003` — **Open:** no distributed lock, append-only event log, signed executor receipt, or durable transaction boundary was found.
- `GAP-SCICOMP-004` — **Open:** no automated stale-running timeout/recovery, explicit interrupted terminal state, or retry-lineage link was found in `operations.py`.
- `GAP-SCICOMP-005` — **Open:** source URLs/values are pinned in the water contract, but retrieved source bytes/content digests are explicitly unavailable; scientific source reproducibility is therefore conditional.

## Assumptions, dissent, and falsification

- `ASM-SCICOMP-001`: the supplied local source tree represents PR head `90570576...`; GitHub metadata/diff and the requested context support this, but the local directory has no `.git` metadata for a direct tree-object verification.
- `ASM-SCICOMP-002`: GitHub's connector response is authoritative for PR state and workflow conclusion at access time.
- Dissent: green tests demonstrate implemented assertions, not identity authenticity, durable concurrency safety, scientific truth, or permanent agent availability. Any freeze claim that treats them as equivalent is rejected.

This review is falsified or must be downgraded if any of the following occurs:

1. the exact head `90570576...` fails the documented compile/full-suite commands in a clean Python 3.12 environment;
2. two executions of the unchanged manifest produce different bytes or differ from the checked golden file;
3. a stale expected revision, explicit placeholder reference, malformed completed revision, or partially invalid batch is accepted;
4. a supposedly failed batch mutates its input or commits any earlier item;
5. GitHub no longer reports CI success for run `34494700900` at the exact reviewed head;
6. future claims describe this module as authenticated CAS, durable persistence, distributed locking, stale-run recovery, or proof that an executor actually ran without implementing and testing those controls.

## Highest-value next step

Keep PR #1 draft until a separate integration change adds a repository-backed atomic CAS adapter with mandatory expected revisions, immutable event receipts tied to authenticated runtime/repository identities, and explicit stale-running interruption/retry lineage. Test it with two-writer contention and crash-recovery cases, then independently rerun the exact-head gate before any Phase 1 contract freeze.
