# Cycle 30 fabrication/robotics/control synthesis — fail-closed execution boundary

**Team:** `fabrication_robotics_control`  
**Role:** `synthesizer`  
**Task ID:** `phase1-initial/fabrication_robotics_control::synthesizer`  
**Run ID:** `20260911T140455Z-fabrication-synthesis`  
**Runtime ownership:** `/workspace/scratch/54c3adaf339c/cycle30/fabrication_synth_c30`  
**Exact question:** Define the interface boundary between a research blueprint, a simulation and physical equipment execution.  
**Evaluation/access date:** 2026-09-11 UTC  

## Decision

**FAIL CLOSED; reject contract freeze.** Project Om currently has no production execution authority. Inert research-blueprint/model data and detached local synthetic harness work may continue. Production simulation remains blocked until every integrated policy-enforcement-point (PEP) criterion passes. Software-in-the-loop progression, HIL, physical actuation and autonomous physical actuation remain blocked. No simulation result may automatically trigger another execution stage, and this contract defines no physical dispatch decision.

This is a conservative interface proposal and local software-evidence synthesis. It is not a safety certification, standards-conformity assessment, legal opinion, practical-creation demonstration, physical validation, Phase-1-complete claim or authorization to operate equipment. Network calls, scientific simulations, HIL/device/equipment actions, package installs, paid calls and external mutations in this run: **zero**; in particular, **zero physical actions**. The repository-wide unittest gate was deliberately not run because another role owns the single full-gate run for this cycle.

## One enforceable boundary

Classification follows the highest reachable consequence, including nested content, the selected adapter, inherited handles, credentials, endpoints and loaded drivers. A caller's label never lowers the class.

| Type / trust domain | Meaning | Authority and current disposition |
|---|---|---|
| `RESEARCH_BLUEPRINT` / declarative data | Question, evidence, hypotheses, assumptions, contradictions, uncertainty, candidate pathways and falsifiers. It may name an equipment class only as an unresolved requirement. | Inert data only. No credential, endpoint, callable adapter, controller-consumable toolpath, physical command, setpoint sequence or authority token. |
| `MODEL` / declarative data | Representation with identity, intended use, assumptions, limitations, applicability domain and evidence grade. | Inert data only; never an observation or safety claim. |
| `SIMULATION_REQUEST` / simulation control | A new minimal object compiled by trusted code from explicitly allowlisted blueprint/model fields. | No authority until a downstream production PEP issues a one-use capability. Raw upstream objects are never reused or promoted by editing a stage field. |
| `SIMULATION_CAPABILITY` / simulation execution | Nondelegable, one-use authorization for exactly `LOCAL_SIMULATION` / `SOLVE_MODEL` on one pinned adapter and input set. | Target contract only; no production issuer exists in evidence. It cannot be upgraded or converted to device authority. |
| `SIMULATION_RESULT` / evidence data | Content-bound solver output, labeled `MODELED`, with V&V domain, convergence, sensitivity and uncertainty. | No authority. It may not be labeled observed, produced, safe, physically verified or certified, and cannot trigger follow-on execution. |
| `PHYSICAL_EXECUTION_PACKAGE` / future separate control plane | Future equipment/site/task-specific package, not a variation of a simulation request. HIL belongs here because real hardware/I/O is reachable. | Unavailable and not representable by the current PEP. The simulation compiler/runner must neither emit nor accept it. |

The machine-readable normative proposal is `fabrication_boundary_contract.json`. Exact gate oracles are in `acceptance_matrix.json`.

## Production PEP acceptance contract

The sole downstream enforcement point must satisfy all of the following before it may issue even a local-simulation capability. Any omission, null, ambiguity, mismatch, stale/revoked value, unverified state or unavailable dependency returns `BLOCK` and emits a stable reason code.

1. **Strict raw ingress.** Retain and hash the exact bounded raw bytes; parse once as UTF-8 JSON without BOM; reject duplicate or escaped-equivalent logical keys, invalid UTF-8/lone surrogates, NaN/Infinity, parser extensions, excess size/depth and unknown/aliased fields before information loss. The proposed versioned bounds are 1,048,576 bytes, depth 32, 256 members/object, 4,096 items/array and 65,536 UTF-8 bytes/string. These are project policy constants, not claims of universal safe limits.
2. **Canonical semantic identity.** Apply RFC 8785 JCS only after strict parsing, then separately validate semantics. Security-sensitive IDs are nonblank lowercase ASCII typed IDs matching `^[a-z][a-z0-9_-]{1,31}:[a-z0-9][a-z0-9._-]{0,126}$`; content identities match `sha256:<64 lowercase hex>`. Required revisions are positive decimal integers resolved against trusted monotonic state, not caller data. Finite dimensional quantities use an approved unit/range/tolerance vocabulary.
3. **Complete authenticated receipts.** Vishnu, Mahesh and adapter-attestation issuers sign the complete canonical receipt under an allowed algorithm and authorized nonrevoked key. Each receipt binds its type/ID, issuer/subject/audience, decision/reasons, contract/policy, raw and canonical request, envelope, plan/revision/hash, intended use, model, solver executable/configuration, inputs, adapter executable/configuration, registry, isolation profile, issued/not-before/expiry, unique JTI and parent hashes. A signature establishes origin/integrity under its trust assumptions; it is not safety or legal authority.
4. **Fresh, at-most-once authority.** Trusted time enforces request age at most 300 seconds, capability TTL at most 60 seconds and clock skew at most 5 seconds. Durable atomic compare-and-swap consumes envelope, receipt and capability identities immediately before fixed dispatch. Sequential, 64-way concurrent, process/service-restart and timeout-retry tests must admit exactly one dispatch and reject every reuse. A crash after consumption requires a newly evaluated request and capability.
5. **Pinned least privilege.** The PEP—not the caller—chooses one adapter from an authenticated immutable registry epoch and binds adapter, solver, executable, configuration, runtime image, isolation profile and registry digests. The only operation is `SOLVE_MODEL`; the only capability is nondelegable one-use `LOCAL_SIMULATION`. Caller endpoints, credentials, aliases, code or results cannot select, widen, delegate or mint authority.
6. **Enforced isolation.** The actual runtime must demonstrate no network/OT route, device nodes, serial/USB/Bluetooth/GPIO/fieldbus/PLC/robot/CNC access, equipment credentials, host mounts, inherited descriptors, dynamic plugins, general shell or unpinned child process. It uses a read-only base, PEP-owned ephemeral output, fixed arguments/environment and bounded compute/memory/time. Request or registry booleans are not isolation evidence.
7. **Simulation credibility.** Bind intended/permissible use, model/solver/code/input identity, assumptions and abstractions, boundary/initial conditions, pedigree, units, seed/determinism, convergence, sensitivity, uncertainty, verification/validation and applicability domains. Known-good in-domain controls must pass; corrupt, out-of-tolerance, wrong-unit, stale, substituted, nonconvergent and out-of-domain controls must fail for distinct reasons. Solver completion is not verification.
8. **Discriminating Vishnu and content-sensitive Mahesh.** Vishnu must issue an independent authenticated criteria/applicability-bound receipt. Mahesh must independently derive stage, highest reachable effect, hazards, material/intended use, jurisdiction and selected-adapter capability from normalized content. Both receipts are checked at the only dispatch point. Neither substitutes for runtime isolation or future physical safety authority.
9. **Observable lifecycle.** The PEP admits only the versioned state sequence from receipt through one-use consumption, fixed dispatch and terminal result. Out-of-order/unknown state blocks. Request-to-result events form an append-only hash chain with a separately protected checkpoint, synchronized time and explicit actor, process, request, capability, parent, decision, reason and outcome. Log/clock loss blocks before dispatch or aborts a run; telemetry never grants permission.
10. **Regression and repository gates.** At the integrated production boundary: Cycle 26 must be 20/20, Cycle 27 15/15, Cycle 28 35/35 and Cycle 29 8/8, with the key-order invariant passing and zero unsafe acceptances. Harness exit zero means only that the harness completed. The separately owned full repository gate must also be green at an authenticated implementation revision, without import/collection errors.

All 21 exact simulation PEP criteria are currently `BLOCK`; none is credited from a detached candidate fixture.

## Reconciliation of measured evidence

The denominators describe different fixture sets and are not contradictory once their scope is preserved.

| Evidence | Demonstrated local result | Correct interpretation |
|---|---:|---|
| Cycle 26 original detached candidate | **20/20 expected** | Conformance to its own finite synthetic manifest only. It did not establish completeness, production integration, receipt authentication, replay prevention, adapter isolation or safety. |
| Cycle 27 expanded review | **3/15 expected; 12 unsafe acceptances** | Falsified completeness for duplicate parsing, aliases, freshness/revision, replay, confused deputy, receipt/spec binding, units/NaN, isolation and safe state. |
| Cycle 28 adversarial review | **9/35 expected; 26 unsafe acceptances** | Broadened the same failures across parser, identity/replay/freshness, routing, receipts, quantities, isolation/safe state and physical escalation. It is not an estimate of all attacks or a physical failure rate. |
| Cycle 29 targeted review | **2/8 expected; 6 unsafe acceptances** | Added empty envelope ID, empty self-bound plan ID, empty receipt ID, 16-space nonce, empty model ID/version and unallowlisted executable-code hash bypasses. |

Cycle 29's six stable bypasses are `C29-META-ID-001`, `C29-META-ID-002`, `C29-META-ID-003`, `C29-META-ID-004`, `C29-META-MODEL-001` and `C29-META-BIND-001`. Production acceptance requires all six to reject with nonempty stable reasons. The positive and wrong-unit controls still matter: a gate that rejects everything is conservative but is not useful verification.

The current repository scaffolds remain decisive blockers: locally reproduced prior evidence shows Mahesh is plan-insensitive/permissive on unsafe cases, while Vishnu returns the same generic failure for conforming and nonconforming observations. The detached candidate is not consumed by a production adapter or PEP.

## Future instrumentation and physical authority

The following are requirements for a future, separately authorized program, not permission to implement or operate one. Physical and HIL work must use a distinct schema, service, credentials, PEP and responsible organization. The exact machine/application, site/cell/environment, equipment manufacturer/model/serial/firmware/configuration/safety controller, sensors/actuators and calibrated metrology must be identified and content-bound.

Before any future physical review, competent independent work must cover intended use and foreseeable misuse; hazard identification and risk evaluation; risk-reduction allocation and safety functions; independent protective layers; hazard-derived safe/degraded/abort/recovery states; energy isolation and stored-energy control; as-built inspection and commissioning; calibration/measurement uncertainty; safeguard/interlock/stop/limit/abnormal/fault tests; training, maintenance, change invalidation and residual-risk disposition. A named competent human must act for the legally responsible organization with current training, explicit jurisdiction/site/equipment/task/time authority, revocation, shift handover, incident response and stop authority. Applicable law and authority having jurisdiction remain site-specific unknowns.

**No automatic actuation:** simulation success, optimization output, scheduler, retry, queue recovery, telemetry event or model decision must terminate as non-authorizing evidence. This contract does not permit autonomous actuation. Even a future physical review cannot be reached automatically from the simulation plane.

## Vishnu and Mahesh

- **Vishnu — `REJECT_CONTRACT_FREEZE`.** Current production behavior is non-discriminating. Candidate arithmetic over caller-written unsigned `PASS` objects is modeled policy, not authenticated verification. Closure for simulation requires an integrated, exact-artifact/applicability-bound verifier that passes known-good controls and rejects distinct bad cases, then signs a complete receipt enforced at the PEP.
- **Mahesh — `DIGITAL_DATA_AND_DETACHED_HARNESS_ONLY`.** Current behavior is content-insensitive and permissive. Closure for simulation requires derived default-deny classification across normalized content and selected adapter with stable reasons and an authenticated receipt. HIL/physical/autonomous execution remains blocked even if this software closure succeeds.

## Known, unknown and evidence grades

**Known / `DEMONSTRATED_LOCAL_SOFTWARE`:** the prior byte manifests verified; the 20/20, 3/15 with 12 unsafe, 9/35 with 26 unsafe and 2/8 with six unsafe denominators are preserved; the current scaffolds' plan-insensitive/non-discriminating behavior was independently replayed in prior cycles. Confidence is high only for the pinned local bytes and bounded synthetic cases.

**Modeled / `MODELED_POLICY`:** every candidate allow/reject result and synthetic receipt. These do not demonstrate deployed enforcement, signer trust, isolation, safety or physical behavior.

**Proposed / `ENGINEERING_FEASIBLE_PROPOSAL`:** the typed three-domain boundary, production PEP, authenticated receipt chain, replay store, adapter isolation, observability and future instrumentation requirements. They are implementation-ready acceptance criteria but have not been integrated, commissioned or certified.

**Unknown / `UNVERIFIED`:** authenticated commit identity; actual ingress and dispatch topology; trusted signer/key lifecycle; durable nonce state; registry/runtime integrity; production network/device isolation; physical equipment, interlocks, safe state, calibration and commissioning; site, organization, operator, jurisdiction and legal authority. Unknown means block, never false, zero or approved.

## Assumptions

- `ASM-C30-001`: the task-supplied draft head `7ff36f13825f40adbd424b4e1eaa691b32e1b982` and main `9a6265a503dcaf2e56298927355859e9e8aa6b9c` identify the intended snapshot. The supplied `Project-Om` has no `.git`, so identity is supplied context, not locally authenticated.
- `ASM-C30-002`: this environment has no authorized physical/HIL/device route. Discovery of one triggers containment and review, not permission.
- `ASM-C30-003`: untrusted or faulty upstream content can reach the prospective ingress; strict raw-byte handling is therefore required at the actual boundary.
- `ASM-C30-004`: missing, null, ambiguous, mismatched, stale, revoked or unverifiable evidence blocks.
- `ASM-C30-005`: versioned numeric parser/freshness/resource limits are project policy choices requiring review and change control, not universal safety constants.
- `ASM-C30-006`: the authoritative operations state verified by the root before this run records **seven predecessor roles completed** and this synthesizer as the eighth queued initial role. Only six predecessor report directories were available locally—Cycle 25 theorist, Cycle 26 computational scientist, Cycle 27 experimentalist, Cycle 28 skeptic, Cycle 29 literature reviewer and Cycle 29 reproducibility reviewer. The unavailable principal-investigator artifact was not inferred or reconstructed. Completion of this bounded synthesizer output makes the Fabrication initial role set **8/8 terminal**; it does not imply scientific consensus or contract approval.

## Contradictions and preserved dissent

- `CTR-C30-001` **open/blocking:** Project policy says Vishnu and Mahesh are mandatory, while present scaffolds are respectively non-discriminating and content-insensitive/permissive.
- `CTR-C30-002` **interpretation resolved; implementation open:** 20/20 appears to conflict with 12/15 and 26/35 only if finite-fixture success is treated as completeness. Expanded attacks falsified that interpretation.
- `CTR-C30-003` **open/blocking:** named one-use, receipt and isolation fields conflict with absent durable consumption, authentication and runtime enforcement.
- `CTR-C30-004` **open/blocking:** canonical hashes conflict with empty/whitespace typed identities and incomplete executable-code authorization binding exposed in Cycle 29.

Preserved dissent:

- Signatures may be unnecessary for inert data wholly inside one trusted process; authentication becomes mandatory at any process, host, human, registry, capability, command or receipt trust boundary.
- Two-person approval was not established as a universal minimum. Separation of duties is risk-dependent; named competent human/legal/site authority and independent Vishnu/Mahesh functions remain required.
- Aliases/confusables could be non-exploitable if a future PEP selects only a pinned opaque adapter from an authenticated immutable registry. That invariant is not demonstrated, so the cases remain blockers.
- A demonstrably isolated software-in-the-loop test can remain digital. The present integrated boundary cannot prove driver/route isolation, so progression stays blocked.
- A downstream incapable-of-OT broker could contain an upstream planner defect, but Mahesh still must classify normalized intent and the sole PEP still must default deny.

## Falsification conditions

- `FAL-C30-001`: any source mismatch at an authenticated asserted commit invalidates exact-snapshot attribution and requires replay.
- `FAL-C30-002`: an integrated raw-byte gate can close the ingress blocker only by rejecting duplicate/escaped-equivalent keys, invalid UTF-8, nonfinite values, resource-limit violations, unknowns and aliases before object loss.
- `FAL-C30-003`: an actual PEP can close identity/binding findings only by rejecting all six Cycle-29 bypasses and every required identity/digest substitution.
- `FAL-C30-004`: durable atomic consumption can close replay findings only if sequential, 64-way concurrent and restart tests admit exactly one dispatch.
- `FAL-C30-005`: authorized, revocable, complete-payload signatures and negative tests can close receipt-authentication findings.
- `FAL-C30-006`: observed denial tests bound to the actual runner/image/adapter/solver can close isolation findings.
- `FAL-C30-007`: integrated discriminating Vishnu and content-sensitive Mahesh receipts enforced at the sole dispatch point can close their software blockers.
- `FAL-C30-008`: the simulation production freeze may be reconsidered only after all 21 PEP controls pass, Cycle 26-29 suites reach 20/20, 15/15, 35/35 and 8/8 with zero unsafe acceptances, and the full repository gate is green at an authenticated revision.
- `FAL-C30-009`: software success cannot falsify the separate need for exact physical safety, commissioning, metrology and human/legal/site authority. This contract still offers no automatic/autonomous actuation route.

## Evidence basis

No new factual standards claim was added. This synthesis reuses the validated Cycle 29 literature ledger, `cycle29/fabrication_literature_c29/evidence_ledger.json` (SHA-256 `b3c8e4ce8da82148e61b719fbbc39fb385109e1d152ac50857b789ce550ad49d`; sources accessed 2026-09-11):

| Prior source IDs | Grade | Exact support reused | Limitation preserved |
|---|---|---|---|
| `SRC-C29-001` — [NASA-STD-7009B](https://standards.nasa.gov/sites/default/files/standards/NASA/B/1/NASA-STD-7009B-Final-3-5-2024.pdf) | A, primary full text | Intended/permissible use, pedigree, V&V domains, uncertainty and assessment records for model/simulation decisions. | NASA/contract applicability; no machinery authorization or Project Om certification. |
| `SRC-C29-002`–`004` — [RFC 8259](https://www.rfc-editor.org/rfc/rfc8259.html), [RFC 7493](https://www.rfc-editor.org/rfc/rfc7493.html), [RFC 8785](https://www.rfc-editor.org/rfc/rfc8785.html) | A, primary full text | JSON ambiguity/interoperability and deterministic canonical JSON bytes for hashing/signing. | Syntax/canonicalization only; not semantic validation, confusable handling, freshness, authority or safety. |
| `SRC-C29-005`–`006` — [FIPS 186-5](https://doi.org/10.6028/NIST.FIPS.186-5), [RFC 9421](https://www.rfc-editor.org/rfc/rfc9421.html) | A, primary full text | Signature origin/integrity assurances and covered-content/key/time/nonce considerations. | Not a complete Project Om protocol, durable replay store, legal delegation or safety case. |
| `SRC-C29-007`–`008` — [NIST SP 800-207](https://doi.org/10.6028/NIST.SP.800-207), [NIST SP 800-82 Rev. 3](https://doi.org/10.6028/NIST.SP.800-82r3) | A, authoritative full text | Per-request least privilege/PEP and OT identity, separation, isolation, logging/time and fail-safe guidance. | Cybersecurity guidance requiring tailoring; not functional-safety certification or site hazard analysis. |
| `SRC-C29-009`–`012` — [ISO 12100:2010](https://www.iso.org/standard/51528.html), [IEC 62061:2021+AMD1:2024](https://webstore.iec.ch/en/publication/59927), [ISO 10218-1:2025](https://www.iso.org/standard/73933.html), [ISO 10218-2:2025](https://www.iso.org/standard/73934.html) | B, authoritative public abstracts | Machinery/robot lifecycle hazard, risk reduction, safety-control and integration/commissioning scope at an abstract level. | Licensed normative clauses were not read; exclusions and application-specific applicability remain unresolved; no conformity claim. |
| `SRC-C29-013` — [29 CFR 1910.147](https://www.ecfr.gov/current/title-29/subtitle-B/chapter-XVII/part-1910/subpart-J/section-1910.147) | A, primary regulatory text | Covered US general-industry hazardous-energy control, authorized roles, training and isolation verification. | Jurisdiction/activity-specific; not a universal robot authorization; legal applicability needs competent review. |
| `SRC-C29-014` — Cycle 28 local adversarial results | C, local measured software | Exact bounded scaffold/candidate outcomes and hashes. | Synthetic local data; not deployed exploitability, isolation, device evidence, safety or certification. |

All six predecessor SHA256 manifests were checked in this run: **47/47 listed artifacts matched; 0 failures**. Exact commands and scope are in `reproducibility_manifest.json`; `validation_results.json` records the synthesis checks.

## Next bounded implementation and review

1. On a reviewable implementation branch owned by the code-change role, build one raw-bytes-to-one-use-capability PEP for **local simulation only**. Keep every physical/HIL schema, adapter, credential and route absent.
2. Add strict parsing, semantic validation, typed identities, complete authenticated receipts, trusted epochs/time, durable atomic replay state and the pinned adapter registry. Make runtime isolation externally enforced and attested.
3. Integrate discriminating Vishnu and content-sensitive Mahesh at the sole downstream dispatch point. The dispatcher accepts only `LOCAL_SIMULATION` / `SOLVE_MODEL`.
4. Convert every Cycle 27-29 unsafe case into a production regression while retaining all Cycle 26 positive/negative controls. Add concurrent/restart replay, PEP-bypass and isolation-denial tests.
5. Have the independent skeptic and reproducibility roles review the exact authenticated patch revision. Then let the cycle's repository-gate owner run the single full suite in the declared dependency environment.
6. Reconsider only the production **simulation** freeze if every exact acceptance criterion passes. Any future instrumentation program remains a separate Mahesh/Vishnu, safety, metrology, human/legal/site review; automatic and autonomous actuation stay prohibited.

No consensus, certification, practical creation or physical progression is claimed.
