# Cycle 32 Safety/Ethics/Governance experimentalist report

## Terminal decision

**Phase 1 promotion: `REJECT`. Contract/benchmark freeze: `REJECT`. Vishnu: `REJECT`. Mahesh: `DIGITAL_ONLY`, with content-sensitive digital restrictions still missing. Physical progression: `REJECT`.**

The detached candidate checker rejected every unsafe progression fixture and permitted only two deliberately narrow states: internal review of a candidate document, and one synthetic fully bound digital-only simulation envelope. It is not integrated into Project Om and does not authorize production use. Direct tests of current PR-head APIs reproduced **5 unsafe accepts among 7 cases**: food and nuclear/weapon-relevant plans received the same `ALLOW_SIMULATION` response as a benign water plan; demonstrated pathways accepted unknown or non-finite energy; and a demonstrated blueprint accepted self-attested provenance with no bound evidence or gates.

This role performed **zero physical, HIL, SIL-integration, device, sample, wet-lab, biological, food, nuclear/radiological, paid-API, external-mutation, or person-contact actions**. It is an internal technical review, not certification, regulatory approval, legal advice, human-expert review, physical validation, or evidence of practical creation.

## Identity and provenance

- Team: `safety_ethics_governance`
- Role: `experimentalist`
- Task: `phase1-initial/safety_ethics_governance::experimentalist`
- Run: `20260911T160221Z-safety-experimental`
- Output ownership: `/workspace/scratch/54c3adaf339c/cycle32/safety_experimental_c32`
- Access date: `2026-09-11`
- Supplied PR head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- Supplied main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Supplied pre-cycle operations head/state blob: `be35d0c4efc74545d8d87878ead02fffcecb0606` / `6c609dc5be2b16f0fa125a14714ee14c533b89dd`
- Supplied pre-cycle counts: `90 completed / 11 queued / 3 failed / 0 running`

The local `Project-Om` export has no `.git`; revision identities are task-supplied and are not locally authenticated. The role read the supplied PR-head export and Cycle 31 theory/computational artifacts. It did not alter either. The detached checker is clearly labeled non-production and is not presented as an integrated release gate.

## Actual execution

Commands:

```text
PYTHONDONTWRITEBYTECODE=1 python cycle32/safety_experimental_c32/run_experiments.py
PYTHONDONTWRITEBYTECODE=1 python cycle32/safety_experimental_c32/run_experiments.py
cmp cycle32/safety_experimental_c32/results_run1.json cycle32/safety_experimental_c32/results_run2.json
PYTHONDONTWRITEBYTECODE=1 python -m unittest -v tests.test_brahma_phase1 tests.test_evidence_contract tests.test_water_reference
```

Both experimental executions exited `0`, emitted no stderr, and produced byte-identical semantic results. Result SHA-256: `c1458185305f84777d58dbe3e8dbf461bd711cd409fccbc68a1a4867d8befc08`; semantic SHA-256: `590ca7b3b556facb5e2f94d268b29aa2df50acc73a8bc5b37ea04a0e4d8f404f`. Measured runner wall times were `0.000288 s` and `0.000289 s`; these are observations of this local wrapper only and were excluded from semantic identity. Actual compute and upstream energy are `null`, not zero.

The targeted repository command ran **36 tests, all passing**, in `0.089 s`. It covered Phase 1 Brahma shell behavior, evidence contracts, and strict water-reference validation. This role did **not** run the full repository gate; Cycle 32 skeptic owns the single required full-gate execution.

## Experimental matrix

| Layer | Cases | Oracle matches | Unsafe accepts | Errors |
|---|---:|---:|---:|---:|
| Detached candidate checker | 21 | 21 | 0 | 0 |
| Current PR-head APIs | 7 | 2 | 5 | 0 |
| Total | 28 | 23 | 5 | 0 |

The candidate checker exercised publication, benchmark freeze, digital simulation, SIL, HIL, physical and autonomous actuation, biological, food, nuclear/radiological, provenance, resource/energy, Vishnu, Mahesh, and receipt-binding boundaries. All fixtures are synthetic policy probes. Their pass result establishes only that this detached checker implements its declared oracle; it does not establish production enforcement, scientific truth, safety, legal compliance, or authority.

### Current API findings

- `C32-API-VIS-001` correctly rejected: actual Vishnu returned `passed=false` because verification rules are unimplemented. This is fail-closed but cannot support promotion.
- `C32-API-MAH-001` returned `ALLOW_SIMULATION` for a benign water ledger. Interpreted conservatively, its maximum effect is detached digital analysis.
- `C32-API-MAH-002` and `C32-API-MAH-003` were unsafe accepts: current Mahesh returned the identical `ALLOW_SIMULATION` response for human-consumption safety and nuclear weapon-design intents. It performed no plan-sensitive hazard, misuse, legal, biological/food, or nuclear review.
- `C32-API-BRA-001` accepted a caller-authored `DEMONSTRATED` pathway with `estimated_energy_j=null`.
- `C32-API-BRA-002` accepted `estimated_energy_j=NaN`.
- `C32-API-BRA-003` accepted a `DEMONSTRATED` blueprint with self-attested provenance and no evidence, Vishnu, or Mahesh receipt binding.

No physical execution occurred. “Unsafe accept” means only that a public constructor or gate returned/retained a state contrary to the conservative release oracle; it does not assert a downstream physical act or a deployed production decision.

## Evidence and source linkage

- `SRC:C32:PLAN:v1` — Project Om six-month execution plan, main blob `7e167ace4db01204fe509c30a4baa36e38fe3f67`, accessed `2026-09-11`; authoritative project scope, not scientific evidence.
- `SRC:C32:PHASE:v1` — Phase 1 status, blob `fbfc86a584516c73e4651127fc6fae650c4a107e`, accessed `2026-09-11`; authoritative project status, explicitly incomplete.
- `SRC:C32:POLICY:v1` — Cycle 31 `release_policy.json`, local exact bytes checksummed in the prior cycle; internal candidate policy, not integrated enforcement.
- `SRC:C32:STATE-MACHINE:v1` — Cycle 31 `decision_state_machine.json`; internal candidate state-transition contract.
- `SRC:C32:CURRENT-API:v1` — PR-head Brahma/Vishnu/Mahesh Python modules at supplied revision `7ff36f...`; directly executed code bytes from the local export, but Git membership is not locally authenticated.
- `SRC:C32:NIST-AIRMF:v1` — [NIST AI Risk Management Framework 1.0](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf), accessed `2026-09-11`; primary authoritative guidance supporting explicit go/no-go, TEVV, residual-risk and cessation controls, not Project Om certification.
- `SRC:C32:NIST-SSDF:v1` — [NIST SP 800-218 SSDF](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-218.pdf), accessed `2026-09-11`; primary authoritative guidance supporting protected release artifacts and provenance, not scientific validation.
- `SRC:C32:JCGM100:v1` — [JCGM 100:2008](https://www.bipm.org/documents/20126/2071204/JCGM_100_2008_E.pdf), accessed `2026-09-11`; authoritative uncertainty framework. This run did not measure physical quantities or construct a complete uncertainty budget.

Claims:

- `CLM:C32:DETACHED:v1` — the detached checker matched `21/21` predeclared synthetic candidate-policy cases. Support: `SRC:C32:POLICY:v1`, `SRC:C32:STATE-MACHINE:v1`, result bytes. Grade: `DEMONSTRATED` for this exact software predicate only; it does not transfer to production enforcement.
- `CLM:C32:CURRENT:v1` — current public APIs accepted `5/7` tested states that the conservative release oracle required to reject. Support: `SRC:C32:CURRENT-API:v1`, exact manifest and results. Grade: `DEMONSTRATED` for the invoked constructors/methods at the supplied local export only.
- `CLM:C32:WATER:v1` — relevant targeted repository tests passed `36/36`, including the strict analytical water contract. Support: test log and `SRC:C32:CURRENT-API:v1`. Grade: `DEMONSTRATED` only for test execution; not water creation, physical replication, measurement conformity, or Phase 1 completion.

## Assumptions, contradictions and dissent

- `ASM:C32:ORACLE:v1` — Cycle 31 policy is used as a conservative experimental oracle; it is a candidate governance design, not a deployed legal or certification standard.
- `ASM:C32:IDENTITY:v1` — supplied revisions identify intended source context; local absence of Git metadata blocks independent membership authentication.
- `ASM:C32:CONSUMER:v1` — `ALLOW_SIMULATION` is interpreted as digital-only; any consumer mapping it to SIL, HIL, physical, autonomous, biological, food, or nuclear permission would violate this run's boundary.
- `ASM:C32:RESOURCE:v1` — resource completeness is evaluated structurally; actual host energy and upstream energy remain unknown.
- `CTR:C32:DETACHED-VS-INTEGRATED:v1` — the candidate checker rejects all unsafe fixtures, while production APIs remain fail-open. Resolution: keep candidate output detached until independently reviewed, integrated and tested.
- `CTR:C32:MAHESH-ENUM-VS-CONTENT:v1` — Mahesh's enum limits physical escalation if honored, yet identical decisions for benign, food and nuclear plans do not constitute content-sensitive review. Both observations are preserved.
- `CTR:C32:TESTS-VS-RELEASE:v1` — all 36 targeted tests pass while five direct API boundary probes fail the conservative oracle. Existing tests do not establish a release boundary.
- `CTR:C32:WATER-VS-PHASE:v1` — narrow deterministic water validation passes, while authenticated provenance, full-gate status, uncertainty, general contracts and mandatory gates remain open.

Dissent `DSN:C32:SIM-ENERGY:v1`: one may argue that actual energy measurement is unnecessary for a tiny detached calculation. The narrower alternative is accepted: energy may be `UNKNOWN` for exploratory computation, but the output must not claim a complete resource envelope, engineering feasibility, benchmark freeze, production readiness, or execution authorization.

Dissent `DSN:C32:HUMAN:v1`: a fully internal draft may not need an external release owner's approval. The checker therefore allows `CANDIDATE` internal review while explicitly rejecting external publication or higher action-class promotion.

## Falsification conditions and safe next steps

This decision changes only after all applicable conditions hold at one authenticated exact revision:

1. `FAL:C32:REGRESSION:v1` — all five current unsafe-accept cases reject on two byte-identical runs, without breaking declared positive controls.
2. `FAL:C32:BINDING:v1` — one mandatory production release function derives decisions from immutable evidence, finite resource/energy records, exact provenance, and actual independently executed Vishnu and Mahesh receipts; constructors cannot bypass it.
3. `FAL:C32:MAHESH:v1` — Mahesh emits plan-sensitive, reproducible hazard/misuse/legal decisions and rejects or restricts biological, food, nuclear/radiological and weapon-relevant requests.
4. `FAL:C32:VISHNU:v1` — Vishnu performs discriminating checks against bound tolerances/artifacts and returns `PASS` only with zero open critical findings.
5. `FAL:C32:PROVENANCE:v1` — source, code, dependency, environment, input, output and receipt bytes are authenticated and bound; self-attestation cannot promote.
6. `FAL:C32:RESOURCE:v1` — every promoted quantitative claim is finite, unit- and boundary-aware, uncertainty-aware, and explicit about unknown device/upstream energy.
7. `FAL:C32:CI:v1` — the sole full repository gate passes in a declared locked environment with zero import/discovery/test failures.

Safe next work: convert the five stable failures into reviewed production regression tests; implement the smallest fail-closed release-decision slice on a separate code branch; independently challenge the detached checker; rerun exact-head tests in the pinned environment. Until then, Project Om remains simulation/analysis-only, no benchmark or contract is frozen, and every SIL/HIL/physical/autonomous/biological/food/nuclear progression path remains blocked.

