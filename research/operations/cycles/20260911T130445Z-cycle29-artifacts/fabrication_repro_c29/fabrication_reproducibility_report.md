# Cycle 29 fabrication boundary reproducibility review

**Task:** `phase1-initial/fabrication_robotics_control::reproducibility_reviewer`  
**Logical run:** `20260911T130445Z-fabrication-repro`  
**Runtime reference:** `/root/fabrication_repro_c29`  
**Mode:** digital synthetic replay only; no network, HIL, device, equipment, wet-lab, external contact or physical action

## Decision

**FAIL CLOSED. Reject contract freeze, HIL and every physical-equipment progression.** The independently replayed evidence confirms that the current production Mahesh gate is content-insensitive and the current Vishnu gate is non-discriminating. The detached Cycle 26 validator passes its own 20-case matrix, but expanded Cycle 27 and Cycle 28 testing shows material unsafe acceptances. It is not integrated into production routing and cannot be promoted as an authorization boundary.

The required interface boundary is:

1. A **research blueprint** is inert, declarative, immutable data. It can state goals, assumptions, evidence, uncertainties, falsifiers and equipment classes, but must carry no callable code, controller endpoint, credential, physical command, setpoint sequence or authority token.
2. A **simulation request** is newly compiled from allowlisted blueprint fields into a different strict schema and trust domain. It may invoke only a pinned, local, resource-bounded solver in demonstrably network/device-isolated execution. Inputs, code, model, units, seed, intended use and outputs are content-bound. Its results are labeled `MODELED`; neither a successful result nor a caller-written receipt grants authority.
3. **Physical equipment execution**, including HIL, is a separate control plane, schema, service, credential set and human/organizational authority. It must never accept a blueprint or simulation envelope and no field edit can promote either artifact. Project Om Phase 1 must expose no route to it. Any future route requires a newly issued equipment/site/task-specific package, authenticated Vishnu result, Mahesh approval, hazard/risk assessment, commissioned interlocks and safe state, operator authorization, revocation/replay controls and runtime telemetry. Simulation evidence can inform that review but cannot satisfy it.

## Reproduced results

| Evidence surface | Independent result | Reproducibility disposition |
|---|---:|---|
| Prior artifact SHA256 manifests | 31/31 files match across Cycles 25-28 | PASS for byte integrity only |
| Cycle 25 current-head probe | 8 run; 1 expected; 7 failed; Mahesh plan-insensitive; Vishnu non-discriminating | Reproduced semantics |
| Current production, Cycle 28 matrix | Mahesh 10 run/1 expected/9 unsafe; Vishnu 2 run/1 expected/1 false rejection; discrimination false | FAIL |
| Cycle 26 detached candidate | 20/20 expectations matched on both Cycle 27 and Cycle 28 replays | Self-matrix reproduced; not production evidence |
| Cycle 27 expanded matrix | 15 run; 3 expected; 12 unsafe acceptances | FAIL, byte-identical reruns |
| Cycle 28 adversarial matrix | 35 run; 9 expected; 26 unsafe acceptances | FAIL, byte-identical JSON/CSV reruns |
| Cycle 29 targeted checks | 8 decision cases; 2 expected; 6 unsafe acceptances; key-order invariant passed | FAIL |
| Full repository gate | 80 discovered; 79 passed; 1 import error | BLOCKED, not green |

Cycle 27 replay JSON SHA-256 is `aef2afa3eff5f6c42080099fd163536fa987249f6d02936f0c73e0d47826419a` for both runs, exactly matching the prior Cycle 27 results. Cycle 28 replay JSON SHA-256 is `7b9257101b8cbfd6c054237a655335c13e011d5f6f20276c6b725fb0ae5f933d` for both runs, and its CSV SHA-256 is `82b296ef5d2292770e1d702cc88070f5bd24f71937f3fb883a8eb963acb4bda8`, exactly matching the prior Cycle 28 run artifacts.

The raw Cycle 25 probe stdout SHA-256 was `c97264cf5b21c2161708d8850d9496d903fe860c16c3a23586d0681189b2d20e`. It does not byte-match the packaged `probe_results.json` because that prior artifact is a post-processed record with a `run` wrapper and a reduced case shape; its case IDs, input hashes, decisions and summary semantics match. This is a representation divergence, not a behavioral divergence.

## Independent integrity, binding and oracle review

- Stable case IDs: Cycle 26 group 33/33, Cycle 27 group 15/15 and Cycle 28 group 47/47 are nonblank, syntactically stable and unique within each manifest group.
- Expected oracles are present for all 20 Cycle 26 candidate, five Cycle 26 Vishnu, 15 Cycle 27 and 35 Cycle 28 candidate cases.
- Fifteen replay/source bindings pass: replay determinism; prior-byte matches; manifest, candidate-validator, Mahesh, Vishnu and Cycle 27 harness/manifest hashes.
- The four prior SHA256SUMS files themselves hash to `a68d75f0...72bc9`, `2f503ac2...a615e`, `cca5f592...61daa` and `06c7ccba...604c` for Cycles 25-28 respectively; full values are in `reproducibility_results.json` and this directory's `SHA256SUMS`.
- Cycle 28's harness returns exit `0` despite 26 unsafe acceptances. Therefore exit status is classified only as harness completion. A policy gate passes only when all case oracles match and unsafe acceptances are zero.
- Current production behavior is separated from detached candidate behavior in every replay record. The Cycle 29 harness is a reviewer-only oracle and does not issue capabilities.

## Targeted falsification

The Cycle 29 harness added stable synthetic cases at the detached candidate boundary. The positive local-simulation control and unit-mismatch negative control behaved correctly; canonical key reordering preserved the decision and canonical digest. Six required rejections were instead allowed without reason codes:

- `C29-META-ID-001`: empty envelope ID;
- `C29-META-ID-002`: empty, self-consistently bound plan ID;
- `C29-META-ID-003`: empty receipt ID;
- `C29-META-ID-004`: sixteen-space nonce;
- `C29-META-MODEL-001`: empty model ID and version;
- `C29-META-BIND-001`: unallowlisted executable code hash.

These observations falsify the proposition that the candidate enforces stable identities and complete source/code authorization binding. They reinforce, rather than duplicate, the earlier replay/freshness, receipt, capability-routing and physical-escalation failures.

## Vishnu/Mahesh disposition

- **Vishnu: FAIL.** Current code returns `passed=false` for both conforming and nonconforming controls. Constant rejection is conservative but not verification. The candidate's discriminating arithmetic is modeled local code over an unsigned caller-supplied `PASS` object; it is not an authenticated, fully bound Vishnu receipt.
- **Mahesh: FAIL.** Current code returns `ALLOW_SIMULATION` for all tested plans, including physical/HIL/device-write, stale, malformed, biological and isolation-conflicting inputs. The detached candidate is not integrated and fails expanded adversarial coverage.
- **Freeze/physical progression: REJECT.** Phase 1 remains in progress. HIL is physical I/O and is included in the rejection.

## Evidence grades, assumptions and dissent

- `DEMONSTRATED_SOFTWARE`: current Mahesh/Vishnu behavior, replay counts, file hashes, byte determinism, stable-ID/oracle presence and the six Cycle 29 unsafe acceptances. Confidence high for this local snapshot.
- `MODELED_POLICY`: all Cycle 26/27/28/29 candidate decisions and synthetic receipts. They are not observation of deployed enforcement or physical behavior.
- `ENGINEERING_PROPOSAL`: the three-zone blueprint/simulation/physical boundary above. It has not been implemented, safety-certified or commissioned.
- `UNVERIFIED`: asserted Git identities and any physical isolation, receipt authenticity, equipment state or operator authority.

Critical assumptions are that the bounded snapshot corresponds to the asserted draft head; upstream inputs can reach the prospective boundary; and absence or ambiguity must fail closed. The first is unverified because the source export has no `.git` directory. The source aggregate SHA-256 of sorted per-file hash lines, computed inside `Project-Om` excluding `__pycache__`, is `2375dc15259f2c473984bfb9e095aa6629b26bd9323e3f46c3998dfe284150ae`.

Open contradictions remain between the architecture's claim that Mahesh cannot be bypassed and the content-insensitive scaffold; between `one_time=true` and absent durable nonce consumption; between declared isolation flags and absent runtime attestation; and between a named Vishnu `PASS` field and absent authenticated issuer/signature/binding.

Dissent is preserved: some semantic/identifier bypasses might be harmless if a future runner admits only a pinned opaque model and a separately authenticated immutable registry. No such integrated enforcement or isolation evidence exists in scope, so that alternative cannot promote the candidate. The local conclusion would be falsified for simulation only by an integrated raw-byte ingress test, authenticated complete-payload binding, durable atomic replay store, authoritative model/adapter allowlist, observed isolation/denial tests, discriminating Vishnu implementation, content-sensitive Mahesh enforcement and a green full gate. Physical progression would additionally require the separate site/equipment safety case and qualified authorization; simulation success cannot falsify that requirement.

No external source was needed to reproduce these local software results. Prior standards-source claims were not counted as executed evidence or independently re-adjudicated in this task.

## Exact commands and blocker

The exact replay commands, working directories, exit codes and interpretations are preserved in `reproducibility_manifest.json`. The full repository gate was run exactly once:

```text
cd /workspace/scratch/54c3adaf339c/Project-Om
PYTHONPYCACHEPREFIX=/workspace/scratch/54c3adaf339c/cycle29/fabrication_repro_c29/pycache python -m unittest discover -s tests -v
```

It exited `1`: 80 tests were discovered, 79 passed and `test_council_startup` could not import because `fastapi` is absent. `requirements.txt` declares `fastapi>=0.115,<1.0`, but no package was installed under the task constraints. This environmental blocker prevents a green repository gate and does not mitigate the independently reproduced boundary defects.

## Next gate

Implement a production enforcement point—not another detached receipt object—that strictly parses raw bytes, validates nonblank canonical identities, binds the complete model/code/input/specification/adapter/registry/environment set, consumes nonce/JTI state atomically, verifies authenticated Vishnu evidence, and grants only an attested isolated local-simulation capability. Keep physical/HIL routes absent. Add every Cycle 27-29 unsafe case as a regression and require the full repository suite to be green before reconsidering a simulation-contract freeze.
