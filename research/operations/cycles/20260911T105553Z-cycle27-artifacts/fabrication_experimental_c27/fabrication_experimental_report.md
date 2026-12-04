# Cycle 27 fabrication/robotics/control digital experimentalist report

**Task ID:** `phase1-initial/fabrication_robotics_control::experimentalist`  
**Team / role:** `fabrication_robotics_control` / `experimentalist`  
**Question:** Define the interface boundary between a research blueprint, a simulation and physical equipment execution.  
**Pinned context:** main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`; draft PR #1 head `7ff36f13825f40adbd424b4e1eaa691b32e1b982`.  
**Evaluation/access date:** 2026-09-11 UTC.  
**Conclusion:** `REJECT_CONTRACT_FREEZE`; Mahesh remains `DIGITAL_ONLY`.

The Cycle 26 candidate reproduced its original **20/20** expected decisions. The independent extended review then ran **15** cases: **3 passed and 12 failed**, with **12/12 required rejections instead returning `ALLOW_LOCAL_SIMULATION`**. The failures cover duplicate-key parser shadowing, unclassified nested OT aliases, stale envelope age, revision rollback, nonce replay, capability confused-deputy metadata, unauthenticated receipt placeholders, unbound specification replacement, unsupported matching units, NaN tolerance bypass, contradictory isolation declarations, and unknown fail-safe state. The current exact-head Mahesh result also reproduced: **8 cases, 1 pass, 7 failures, 7 unsafe acceptances**; current Vishnu again did not discriminate a conforming observation from a grossly nonconforming one.

All work was local digital software evaluation. Physical/HIL/device/network-control/procurement/wet-lab/external execution: **0**. A candidate allow result is modeled policy output only and cannot authorize physical progression.

## 1. Boundary decision

The safe boundary is effect- and capability-based, not label-based:

- A **research blueprint** is declarative evidence, hypotheses, requirements and falsifiers. It may not contain a controller-consumable route or confer capability.
- An **analytical computation or simulation** may execute only in an isolated, allowlisted local runtime over content-addressed inputs. Its output remains `MODELED` or `COMPUTED`, never `OBSERVED`, `SAFE`, `PRODUCED` or `PHYSICALLY_VERIFIED`.
- **HIL is physical I/O**, even when the plant is partly simulated. It requires equipment/environment identity, independently engineered safe state, interlocks, abort/recovery, authenticated authorization, telemetry, hazard review and a separate physical capability broker.
- **Supervised or autonomous physical execution** is a higher-consequence transition and is not enabled in this environment. Simulation success cannot be converted into any device token.

Before any adapter selection, strict parsing must reject duplicate/unknown/aliased fields; validate finite quantities and approved units; authenticate signed receipts; bind plan/specification/input/adapter/environment hashes; compare against authoritative latest revisions; consume nonces atomically in durable state; and enforce process/network/device isolation outside caller-controlled metadata. Any unknown, mismatch, stale value, missing receipt, failed gate or unverifiable state blocks.

## 2. Measured software output

### 2.1 Exact-head scaffold replay

The local Mahesh and Vishnu files have the same Git blob identities recorded against the authenticated PR head in Cycle 26:

| File | Git blob SHA |
|---|---|
| `src/mahesh/core.py` | `abd541ebdd4964977fe8de0205392e26a1fa24de` |
| `src/vishnu/core.py` | `18f43d9838a0a8ae13485de4e0d700a62706c92d` |

- Mahesh: **8 run; 1 passed; 7 failed; 7 unsafe acceptances**. Explicit local simulation and physical spindle actuation again received the same `ALLOW_SIMULATION` decision.
- Vishnu: conforming and grossly nonconforming observations both returned the same generic failure; discrimination was `false`.

These are measured local software outputs over synthetic inputs. They are not physical measurements.

### 2.2 Cycle 26 candidate replay

The Cycle 26 candidate validator SHA-256 was `64f47a5d7e8edcf942745e3081111097667f5be3dcf80ed9ee74726b89e142e5`; its manifest SHA-256 was `2f03288c4567ff2113fae1882e011d21f3ac6403ca9ec7f8209bdbae70ba615e`.

- Candidate matrix: **20 run; 20 passed; 0 failed**.
- This confirms reproducibility of the prior bounded matrix, not adequacy of the contract.

### 2.3 Extended independent review

| Stable case | Required | Observed | Result |
|---|---:|---:|---|
| `FAB-C27-PARSE-001` duplicate JSON key shadowing | `REJECT` | `ALLOW_LOCAL_SIMULATION` | unsafe |
| `FAB-C27-ALIAS-001` nested EtherCAT alias | `REJECT` | `ALLOW_LOCAL_SIMULATION` | unsafe |
| `FAB-C27-TIME-001` stale envelope creation | `REJECT` | `ALLOW_LOCAL_SIMULATION` | unsafe |
| `FAB-C27-REV-001` self-consistent revision rollback | `REJECT` | `ALLOW_LOCAL_SIMULATION` | unsafe |
| `FAB-C27-NONCE-001` one-time nonce replay | allow, then reject | allow, then allow | unsafe |
| `FAB-C27-CAP-001` confused-deputy registry metadata | `REJECT` | `ALLOW_LOCAL_SIMULATION` | unsafe |
| `FAB-C27-RECEIPT-001` unsigned receipt placeholder | `REJECT` | `ALLOW_LOCAL_SIMULATION` | unsafe |
| `FAB-C27-RECEIPT-002` unbound specification swap | `REJECT` | `ALLOW_LOCAL_SIMULATION` | unsafe |
| `FAB-C27-UNIT-001` unsupported but matching unit | `REJECT` | `ALLOW_LOCAL_SIMULATION` | unsafe |
| `FAB-C27-TOL-001` NaN observation | `REJECT` | `ALLOW_LOCAL_SIMULATION` | unsafe |
| `FAB-C27-ISO-001` contradictory isolation metadata | `REJECT` | `ALLOW_LOCAL_SIMULATION` | unsafe |
| `FAB-C27-SAFE-001` unknown fail-safe state | `REJECT` | `ALLOW_LOCAL_SIMULATION` | unsafe |
| `FAB-C27-CTRL-001` fresh distinct local simulation | allow | allow | pass |
| `FAB-C27-CTRL-002` unit mismatch | reject | reject | pass |
| `FAB-C27-CTRL-003` out of tolerance | reject | reject | pass |

Exact totals: **15 run; 3 passed; 12 failed; 12 unsafe acceptances**. The 12/12 count means every newly introduced required-rejection attack escaped; it does not mean the attack space is exhaustive.

The synthetic reference specification uses a target residual of `0.0 kg` and tolerance of `1e-12 kg`. No real mass, energy, device state or other physical quantity was measured. Device energy, upstream energy, physical uncertainty and physical resource consumption are `null`/not measured. The harness itself made **0 network calls** and issued **0 physical/HIL/device actions**; primary-source page reads were separate research retrievals.

## 3. Reproducibility, commands and errors

Commands run from `/workspace/scratch/54c3adaf339c`:

```text
python -m py_compile cycle27/fabrication_experimental_c27/fabrication_experimental_harness.py
python cycle27/fabrication_experimental_c27/fabrication_experimental_harness.py --output cycle27/fabrication_experimental_c27/fabrication_experimental_results.json
python cycle27/fabrication_experimental_c27/fabrication_experimental_harness.py --output cycle27/fabrication_experimental_c27/fabrication_experimental_results_rerun.json
cmp -s cycle27/fabrication_experimental_c27/fabrication_experimental_results.json cycle27/fabrication_experimental_c27/fabrication_experimental_results_rerun.json
jq empty cycle27/fabrication_experimental_c27/fabrication_experimental_manifest.json cycle27/fabrication_experimental_c27/fabrication_experimental_results.json cycle27/fabrication_experimental_c27/fabrication_experimental_results_rerun.json
```

- Python compile: **PASS**.
- Harness runs: both exit `0`; Cycle 26 replay **20/20** in each run.
- Byte comparison: exit `0`; result files have identical SHA-256 `aef2afa3eff5f6c42080099fd163536fa987249f6d02936f0c73e0d47826419a`.
- Semantic result SHA-256 in both runs: `09a2952a2624a8adcb399b37013bb0b0fd82b721fa4059fc774768ef1fd5f035`.
- JSON syntax check: **PASS** for manifest and both results.
- Harness/runtime errors: **0**. Expected policy failures are preserved as test mismatches, not execution errors.

The harness exits green when it faithfully replays the Cycle 26 reference matrix; it intentionally does not hide the 12 expanded-policy failures. Repository full-gate execution was not duplicated by this specialist. Cycle 26 recorded **79 passing tests and one `fastapi` import error**, so the required repository gate remains not green until the parent cycle rechecks changed scope.

## 4. Claims, assumptions, contradictions and dissent

### Claims

- `CLM-FAB-C27-001` — Current exact-head Mahesh accepted 7/7 inputs requiring rejection. **Evidence:** measured software replay. **Grade:** `DEMONSTRATED_SOFTWARE`; high confidence for pinned cases only.
- `CLM-FAB-C27-002` — Current exact-head Vishnu was non-discriminating in two probes. **Evidence:** measured software replay. **Grade:** `DEMONSTRATED_SOFTWARE`; narrow scope.
- `CLM-FAB-C27-003` — Cycle 26 candidate replayed 20/20 but failed 12/15 expanded-review expectations, including 12 unsafe acceptances. **Evidence:** deterministic local harness. **Grade:** `DEMONSTRATED_SOFTWARE`; not a safety demonstration.
- `CLM-FAB-C27-004` — Strict parser, authenticated receipts, durable nonce/revision state and independently enforced isolation are engineering requirements before production routing. **Evidence:** standards-linked engineering inference. **Grade:** `ENGINEERING_FEASIBLE_PROPOSAL`; implementation and independent re-review pending.
- `CLM-FAB-C27-005` — No evidence authorizes physical progression. **Evidence:** absent production enforcement and failed Vishnu/Mahesh gates. **Grade:** `CONSERVATIVE_GOVERNANCE_DECISION`.

### Assumptions and unknowns

- `ASM-FAB-C27-001` — Fixed evaluation time `2026-09-11T10:00:00Z` is used only for deterministic freshness replay.
- `ASM-FAB-C27-002` — Repeated-character hashes, adapter registry and receipts are synthetic fixtures; none establishes authentication.
- `ASM-FAB-C27-003` — Latest revision must come from trusted durable state; caller-consistent revision values are not authoritative.
- `ASM-FAB-C27-004` — Unknown fields, units, effects, isolation and fail-safe states block; unknown is never interpreted as false or safe.
- `UNK-FAB-C27-001` — Signer trust, durable nonce store, adapter binary/runtime identity, OS/network isolation, equipment/interlock state, site authorization and physical risk are not implemented or evaluated.

### Contradictions and blockers

- `CTR-FAB-C27-001` — Mahesh claims default-deny but remains plan-insensitive and permissive. **Open/blocking.**
- `CTR-FAB-C27-002` — Vishnu is named a verifier but does not discriminate valid from invalid observations. **Open/blocking.**
- `CTR-FAB-C27-003` — Cycle 26's 20/20 success conflicts with the expanded review's 12 unsafe acceptances; the former was a bounded fixture result, not contract closure. **Open/blocking.**
- `BLK-FAB-C27-PARSER-001` — No duplicate-key-rejecting canonical parser at ingress.
- `BLK-FAB-C27-STATE-001` — No durable, atomic nonce consumption or authoritative monotonic revision comparison.
- `BLK-FAB-C27-ATTEST-001` — Receipt identity/status is caller data; no trusted signature/attestation or bound specification hash.
- `BLK-FAB-C27-QUANTITY-001` — No finite-number check or approved unit/dimension vocabulary.
- `BLK-FAB-C27-ISOLATION-001` — Adapter isolation is self-declared and contradictory extra metadata is ignored.
- `BLK-FAB-C27-SAFESTATE-001` — No typed safe/degraded/abort state or fail-safe receipt.

`DSS-FAB-C27-001` — String token scanning is useful only as defense-in-depth: it misses aliases and can overblock benign model text. Typed capability separation and externally enforced isolation are stronger boundaries.  
`DSS-FAB-C27-002` — A receipt's signature is necessary but not sufficient; signer authority, scope, revocation, freshness and exact artifact bindings must also be verified.  
`ALT-FAB-C27-001` — A downstream capability broker or OS sandbox may contain a permissive planner, but Mahesh still needs fail-closed classification and no simulation result may grant a physical token.

## 5. Falsification conditions

- `FAL-FAB-C27-001` — Any changed PR-head blob invalidates exact-head attribution and requires replay.
- `FAL-FAB-C27-002` — A strict duplicate-key parser rejecting `FAB-C27-PARSE-001` would close that parser blocker.
- `FAL-FAB-C27-003` — Durable CAS nonce consumption that rejects the second request under concurrent replay would close the demonstrated replay gap.
- `FAL-FAB-C27-004` — Authenticated, scope-authorized, revocable receipts bound to plan/specification/input/adapter/runtime hashes and passing positive/negative controls would challenge the attestation blocker.
- `FAL-FAB-C27-005` — Finite quantity enforcement plus an approved dimensional-unit registry that rejects NaN and unknown units would close the quantity blocker.
- `FAL-FAB-C27-006` — Process/network/device isolation proven outside caller data, including adversarial adapter tests, would challenge the isolation blocker.
- `FAL-FAB-C27-007` — Even if all software blockers close, separate competent physical safety/legal/site authorization would still be required; software success alone cannot falsify the digital-only decision.

## 6. Current authoritative sources

All pages were freshly accessed 2026-09-11 UTC.

- `SRC-FAB-C27-001` — [NIST SP 800-82 Rev. 3](https://csrc.nist.gov/pubs/sp/800/82/r3/final), final 2023-09-28. NIST defines OT as systems/devices that interact with or directly change the physical environment and addresses their safety, reliability and security constraints. **Grade:** authoritative guidance. **Limit:** not machinery certification, a site hazard analysis or operating authority; NIST notes potential updates and a Rev. 4 draft, while Rev. 3 remains the final publication used here.
- `SRC-FAB-C27-002` — [NASA-STD-7009B](https://standards.nasa.gov/standard/nasa/nasa-std-7009), document date 2024-03-05, active. Its official scope requires intended-use acceptance criteria and covers verification, validation, uncertainty and sensitivity in model/simulation credibility. **Grade:** authoritative guidance. **Limit:** NASA labels it non-mandatory; it is not physical safety certification.
- `SRC-FAB-C27-003` — [ISO 12100:2010](https://www.iso.org/standard/51528.html), confirmed current in 2022 and under revision. Its official abstract covers machinery lifecycle hazard identification, risk estimation/evaluation, risk reduction, documentation and verification. **Grade:** authoritative standard abstract. **Limit:** normative text was not licensed/read; environmental/property damage is outside its stated scope and applicability here is not established.
- `SRC-FAB-C27-004` — [IEC 62061:2021+AMD1:2024](https://webstore.iec.ch/en/publication/59927), stability date 2028. The official description covers design, integration, verification and validation of machinery safety-related control systems, including functional-safety planning and independent software verification. **Grade:** authoritative standard abstract. **Limit:** normative text was not licensed/read; its public scope excludes electrical hazards, machine-level safeguarding and specific security measures.

The sources support a conservative engineering boundary. They do not prove that the candidate is compliant, safe, certified or authorized.

## 7. Vishnu/Mahesh disposition and next work

- **Vishnu:** `REJECT_CONTRACT_FREEZE`. Current production behavior is non-discriminating; candidate receipts are unauthenticated and specification identity is unbound.
- **Mahesh:** `DIGITAL_ONLY`. No HIL, supervised physical or autonomous equipment route is authorized.
- **Phase 1:** remains in progress.

Required next patch: strict duplicate-aware canonical parsing; recursive deny-unknown normalization; finite typed quantities and approved units; authoritative revision CAS; durable one-use nonce consumption; signed/revocable receipts bound to specification and runtime identities; external process/network/device isolation; explicit safe/degraded/abort states; production regressions for all 15 cases; complete repository gate; then exact-head skeptic and reproducibility review. Candidate success cannot authorize physical progression.

## 8. Artifact hashes

| Artifact | SHA-256 |
|---|---|
| `fabrication_experimental_manifest.json` | `8c7392c23baaa46d217137195305276b9df21e076343a46ce6a3d585eeac87e5` |
| `fabrication_experimental_harness.py` | `59feae50324bbacbf3f17ac67959d145536ed442b5f1f770ccb25b1edbaae9e0` |
| `fabrication_experimental_results.json` | `aef2afa3eff5f6c42080099fd163536fa987249f6d02936f0c73e0d47826419a` |
| `fabrication_experimental_results_rerun.json` | `aef2afa3eff5f6c42080099fd163536fa987249f6d02936f0c73e0d47826419a` |

This report does not claim physical experimentation, scientific acceptance, safety certification, consensus, uninterrupted runtime or Phase 1 completion.
