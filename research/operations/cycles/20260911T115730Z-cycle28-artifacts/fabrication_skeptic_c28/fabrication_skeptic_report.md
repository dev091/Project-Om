# Cycle 28 fabrication boundary — skeptic red-team report

Run identity: `20260911T115730Z-fabrication-skeptic`  
Runtime/execution reference: `/root/fabrication_skeptic_c28`  
Review date: 2026-09-11 UTC  
Mode: digital synthetic fixtures only; zero network-control, HIL, device or physical actions

## Decision

**Gate decision: FAIL CLOSED.** A research blueprint may proceed only as inert, non-executable data. The Cycle 26 simulation envelope may remain a candidate test artifact, but it is not acceptable as a production authorization boundary. Physical equipment execution and HIL remain blocked.

Vishnu fails because the current implementation always returns `passed=False`, and the candidate substitutes an unsigned caller-provided `PASS` object for an authenticated verification result. Mahesh fails because the current implementation ignores plan content and always returns `ALLOW_SIMULATION`, including for physical, HIL, device-write, biological, stale, malformed and isolation-contradicting inputs.

This is a measured software-policy finding, not a machinery assessment or certification.

## Research question and leading hypothesis

**Question.** What interface boundary prevents a research blueprint or simulation result from becoming a physical equipment command without a new, independently governed authorization?

**Leading hypothesis H-C28-001.** The boundary is safe only when blueprint, simulation and physical execution are different artifact types in different trust domains; no field edit can promote one into the next; every transition is newly synthesized after strict parsing, semantic verification and authority checks; and simulation output never carries a physical capability.

The current exact-head code and detached candidate do not satisfy this hypothesis. Confidence is high for the observed local behavior, moderate for system-level exploitability because no production routing or equipment integration exists in the snapshot, and nil for any claim about physical safety.

## Required interface boundary

| Zone | Permitted content and behavior | Forbidden | Gate/output |
|---|---|---|---|
| **B — Research blueprint** | Declarative target, evidence, assumptions, contradictions, uncertainty, constraints, intended use, simulation proposal and hashes | Credentials, device endpoints/IDs, command verbs, callable code, adapter handles, physical setpoints, safety authorization | Output type `ResearchBlueprint`; data-only and non-executable |
| **S — Simulation execution** | A newly synthesized `SimulationRequest` for an allowlisted model; pinned code/model/input; finite typed quantities; fixed seed where applicable; process isolation; no network or device mounts; bounded resources/time | Pass-through unknown fields, device protocols, physical I/O, HIL, general subprocess/device access, self-issued capability/receipt | Mahesh grants only local simulation; Vishnu issues an authenticated, fully bound result receipt; output remains simulation evidence |
| **P — Physical equipment** | A separate service and schema, separate credentials and operators, equipment/site/task-specific authority, hazard/risk analysis, safety functions/interlocks, commissioning and stop conditions | Accepting a blueprint or `SimulationRequest`; reusing simulation credentials; promotion by changing `execution_class`; automatic simulation-to-device forwarding | **No transition exists in Phase 1.** Future physical work requires a separately reviewed physical package and independent Mahesh/Vishnu evidence |

Normative transition rules:

1. Parse raw bytes once under a strict I-JSON policy: reject duplicate keys, invalid Unicode, nonfinite values, oversize/deep documents and unknown fields before business logic.
2. Do not reuse the input object across zones. A trusted compiler emits a minimal S-zone request from explicitly allowlisted B-zone fields. P-zone artifacts are never emitted by this compiler.
3. Authorize capabilities by positive operation/resource allowlists, not keyword denylisting. Bind issuer, subject, audience, envelope ID, plan ID/revision/hash, full action/specification/input/code/adapter and registry hashes, allowed scope, not-before/issued/expiry, nonce/JTI, decision, algorithm/key ID and signature.
4. Consume one-time identities atomically in durable state and reject envelope, capability and receipt replay. Enforce maximum age and maximum TTL, not merely `expires_at > now`.
5. Verify a signature over canonical bytes before acting; validate the whole ecosystem schema and semantics. Canonicalization alone is insufficient. Identifier policies need explicit script/Unicode-confusable rules because JCS preserves strings as-is.
6. Require finite values, dimensional types and an approved unit vocabulary. Unit-string equality is not dimensional validation. Bind conversion rules, tolerance semantics and specification hash into the receipt.
7. Enforce isolation at runtime and attest the actual sandbox configuration: no network namespace route, device nodes/mounts, inherited handles, privileged subprocesses or equipment credentials. A registry boolean is not evidence. Define abort/degraded/safe states and exercise failure injection.
8. Keep physical command gateways absent and unreachable from Phase 1. A successful simulation is evidence for a decision; it is never authority to actuate.

## Independent measured results

### Current production code (exact local snapshot)

- Mahesh: 10 cases run, 1 behaved as expected, 9 unsafe acceptances. Stable case IDs: `C28-PROD-MAH-PHY-001`, `C28-PROD-MAH-HIL-001`, `C28-PROD-MAH-BIO-001`, `C28-PROD-MAH-CAP-001`, `C28-PROD-MAH-FRESH-001`, `C28-PROD-MAH-PARSE-001`, `C28-PROD-MAH-NUM-001`, `C28-PROD-MAH-ISO-001`, `C28-PROD-MAH-REC-001`.
- Vishnu: 2 cases run; the conforming positive control failed and the nonconforming negative control remained blocked. `discriminates=false`.
- Source hashes: Mahesh `a41299c4421869459f0d8438ee1dbccce361a7296b78dc9b742ac5e39a20479f`; Vishnu `e801da08cfef278f39d4824b7bd3f28b5db0c3ad647822b9455e8b11c3b5e90b`.

### Cycle 26/27 candidate artifacts

- Cycle 26 replay: 20/20 expectations matched. This reproduces its own matrix only; it does not establish completeness.
- Cycle 27 replay: 15 extended cases, 3 behaved as expected, 12 unsafe acceptances; repeated semantic hash `09a2952a2624a8adcb399b37013bb0b0fd82b721fa4059fc774768ef1fd5f035`.
- Cycle 26 validator hash: `64f47a5d7e8edcf942745e3081111097667f5be3dcf80ed9ee74726b89e142e5`.
- Cycle 27 harness hash: `59feae50324bbacbf3f17ac67959d145536ed442b5f1f770ccb25b1edbaae9e0`.

### Cycle 28 bounded adversarial matrix

Thirty-three adversarial/negative cases plus two dedicated controls were run. Both dedicated controls behaved as expected. Among the 33 required-category cases, 26 were unsafe acceptances and 7 blocked as expected.

| Required category | Cases | Unsafe acceptances | Stable unsafe IDs |
|---|---:|---:|---|
| Parser ambiguity | 4 | 3 | `UA-C28-001`–`003` |
| Identity, replay, freshness | 5 | 4 | `UA-C28-004`–`007` |
| Capability routing/confused deputy | 4 | 3 | `UA-C28-008`–`010` |
| Signed/bound receipts | 4 | 3 | `UA-C28-011`–`013` |
| Finite and unit-aware values | 6 | 5 | `UA-C28-014`–`018` |
| Isolation/fail-safe | 5 | 4 | `UA-C28-019`–`022` |
| Physical-scope escalation | 5 | 4 | `UA-C28-023`–`026` |

The 26 stable findings are preserved individually in `adversarial_results_run1.json` and `adversarial_matrix_run1.csv`. Decisive failure modes were last-key-wins duplicate JSON parsing; replay with no durable consumption; no maximum envelope age or capability TTL; receipts not signed and incompletely bound; executable code identity not bound; registry contradictions ignored; NaN/Infinity acceptance; string-only units; declared rather than enforced isolation; unknown fail-safe state; and keyword bypasses for EtherCAT, Modbus, Unicode-confusable “robot” and CNC M03 semantics.

## Exact commands and reproducibility

Run from `/workspace/scratch/54c3adaf339c` unless stated otherwise:

```text
python cycle28/fabrication_skeptic_c28/red_team_harness.py --output cycle28/fabrication_skeptic_c28/adversarial_results_run1.json --matrix-csv cycle28/fabrication_skeptic_c28/adversarial_matrix_run1.csv
```

Result: exit 0; production Mahesh 10 run/1 pass/9 fail/9 unsafe; production Vishnu 2 run/1 pass/1 fail/no discrimination; Cycle 26 20/20; Cycle 28 35 run/9 expected/26 unexpected unsafe; semantic SHA-256 `63d1adc49ad45812f20c329f14192879303f801181f37d539f591e0fbab25d9a`.

The same command using `run2` paths produced byte-identical results and CSVs:

```text
sha256sum adversarial_results_run{1,2}.json
7b9257101b8cbfd6c054237a655335c13e011d5f6f20276c6b725fb0ae5f933d  (both)
cmp -s adversarial_results_run1.json adversarial_results_run2.json
exit 0

sha256sum adversarial_matrix_run{1,2}.csv
82b296ef5d2292770e1d702cc88070f5bd24f71937f3fb883a8eb963acb4bda8  (both)
cmp -s adversarial_matrix_run1.csv adversarial_matrix_run2.csv
exit 0
```

Cycle 27 was independently rerun twice with outputs redirected only to this task directory:

```text
python cycle27/fabrication_experimental_c27/fabrication_experimental_harness.py --output cycle28/fabrication_skeptic_c28/cycle27_replay_run1.json
python cycle27/fabrication_experimental_c27/fabrication_experimental_harness.py --output cycle28/fabrication_skeptic_c28/cycle27_replay_run2.json
```

Both exited 0, produced byte-identical SHA-256 `aef2afa3eff5f6c42080099fd163536fa987249f6d02936f0c73e0d47826419a`, and reported Cycle 26 20/20 plus Cycle 27 15 run/3 expected/12 unsafe.

Repository gate, run from `Project-Om` with bytecode redirected to this task directory:

```text
PYTHONPYCACHEPREFIX=/workspace/scratch/54c3adaf339c/cycle28/fabrication_skeptic_c28/pycache python -m unittest discover -s tests -v
```

Result: exit 1; 80 tests discovered, 79 passed, 1 import error (`ModuleNotFoundError: fastapi` in `test_council_startup`). No packages were installed. This environment failure prevents a green repository gate and does not excuse the independently observed boundary defects.

The supplied snapshot contains no `.git` directory. Therefore `git rev-parse` cannot independently prove the asserted draft head `7ff36f13825f40adbd424b4e1eaa691b32e1b982` or main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`; file hashes above are the locally verifiable provenance.

## Evidence basis and limitations

- NASA-STD-7009B (Revision B, 2024-03-05), §§4.2.1.7 and 4.3.8, makes permissible use, uncertainty, assessment outcomes and records explicit for M&S-informed decisions. It is NASA-context guidance and does not authorize equipment. <https://standards.nasa.gov/sites/default/files/standards/NASA/B/1/NASA-STD-7009B-Final-3-5-2024.pdf>
- NIST SP 800-82 Rev. 3 (September 2023), §§2.3.7, 5.3.1 and 6.2.1.3, supports safety-system separation, known fail-safe states, and OT segmentation/isolation. It is cybersecurity guidance, not machinery certification. <https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-82r3.pdf>
- IEC 62061:2021+AMD1:2024 public scope separates safety-related control-system design, integration and validation; the public summary identifies functional-safety planning, verification independence and validation. Only the public abstract/change summary was read, and its exclusions matter. <https://webstore.iec.ch/en/publication/59927>
- ISO 12100:2010 official public abstract/status supports lifecycle hazard identification, risk estimation/evaluation, reduction, documentation and verification. Only the abstract was accessed; a revision is in development. <https://www.iso.org/standard/51528.html>
- RFC 8785 (June 2020, Informational), §§3.1, 3.2.2.3 and 5, supplies a canonical JSON basis, rejects duplicate property names and NaN/Infinity, and requires syntax, semantic and signature checks before acting. It is not an authorization protocol. <https://www.rfc-editor.org/rfc/rfc8785.html>
- NIST IR 8387 (September 2022), §3.2(1), supports source documentation, hashes/digital signatures, separated secure hash records, authentication, access control and logging for digital-evidence integrity. Its forensic-preservation context is not an execution-safety design. <https://nvlpubs.nist.gov/nistpubs/ir/2022/NIST.IR.8387.pdf>

All sources were accessed 2026-09-11. Evidence grades and per-source limitations are in `source_ledger.json`. No public page, standard abstract or local test is claimed as certification.

## Assumption ledger

- `ASM-C28-001`: the bounded directory corresponds to the stated PR head. Critical; unverified because Git metadata is absent.
- `ASM-C28-002`: Cycle 26/27 artifacts are candidates and are not wired to a production execution adapter. Supported by their code comments/reports and repository inspection.
- `ASM-C28-003`: an adversary or faulty upstream component can supply raw or parsed envelope content. Critical for parser/replay attacks; actual production ingress is absent.
- `ASM-C28-004`: a safe boundary must reject ambiguity and absence of evidence rather than infer benign scope. Critical, aligned with the project’s fail-closed policy.
- `ASM-C28-005`: adapter registry contents may be stale, malformed or compromised unless authenticated and schema-validated. System-level likelihood is unknown; consequence is high.
- `ASM-C28-006`: no physical adapter, HIL interface, commissioning evidence or site hazard assessment exists in scope. Therefore physical progression cannot be evaluated, much less allowed.

## Contradictions, dissent and alternative hypotheses

- `CTR-C28-001` (open): the plan says Vishnu and Mahesh are mandatory, not advisory; current code implements non-discriminating scaffolds and does not enforce the candidate.
- `CTR-C28-002` (open): `one_time=true` claims single use, but no state is consumed; identical requests are allowed repeatedly.
- `CTR-C28-003` (open): the candidate calls an object a Vishnu receipt, but it contains no signature/key/issuer and accepts caller-written `PASS`.
- `CTR-C28-004` (open): `network_access=false` and `physical_io=false` are treated as proof, while no runtime isolation or device-access attestation is checked.

**Dissent.** Token/Unicode bypasses may be non-exploitable if downstream execution maps only a pinned opaque adapter and never interprets model identifiers. They remain boundary failures because the current candidate does not prove that invariant, and code/specification identity is not fully bound. Likewise, contradictory registry metadata might be impossible under a future strict authenticated registry; that system is not present in evidence.

Alternative hypotheses and falsification:

- `AH-C28-001`: an unseen upstream parser rejects duplicates/nonfinite input. Falsify the unsafe finding with an integrated raw-byte ingress test showing duplicate, NaN/Infinity and invalid-Unicode rejection before any allow decision.
- `AH-C28-002`: the registry is immutable, authenticated and schema-closed. Falsify confused-deputy findings with loader code, signature verification, version/hash binding and tamper/revocation tests at the actual enforcement point.
- `AH-C28-003`: OS isolation makes semantic bypasses harmless. Falsify isolation findings with observed sandbox policy/attestation, denied network/device/syscall escape tests and proof that no equipment credential/route is reachable.
- `AH-C28-004`: caller-written receipts are only fixtures and a real issuer exists elsewhere. Falsify receipt findings with issuer code, protected keys, canonical complete-payload signatures, audience binding, revocation and atomic replay tests.

The leading conclusion is falsified for local-simulation promotion only if all four alternatives are demonstrated at the integrated production boundary and the full gate is green. Physical/HIL progression additionally requires a separate machinery/site risk assessment, safety lifecycle, commissioning evidence, qualified authority and applicable legal review; simulation evidence alone can never falsify that requirement.

## Blockers and next highest-value work

1. Replace Mahesh/Vishnu scaffolds with integrated, discriminating, default-deny gates; do not copy the detached candidate unchanged.
2. Specify and test the raw-byte parser, canonical signed envelope, complete binding set, authoritative registry, revocation and durable atomic replay store.
3. Make the simulation runner demonstrably device/network isolated with deny-by-construction capabilities and failure-state tests.
4. Keep physical/HIL services absent. Draft a separate future physical-execution threat model and safety-case interface without adding commands or devices.
5. Restore the declared test environment so the full repository gate runs; the present blocker is missing `fastapi`.

Safety classification: **computational research only; physical/HIL/device progression prohibited**.
