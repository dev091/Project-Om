# Cycle 29 fabrication/robotics/control literature review

**Task ID:** `phase1-initial/fabrication_robotics_control::literature_reviewer`  
**Run ID:** `20260911T130445Z-fabrication-literature`  
**Question:** Define the interface boundary between a research blueprint, a simulation and physical equipment execution.  
**Access date for all external sources:** 2026-09-11 UTC  
**Decision:** **FAIL CLOSED. HIL and every physical-actuation stage remain blocked.** Inert blueprints/models and detached digital analysis may continue only without any execution authority. Integrated software-in-the-loop progression is blocked until strict parsing, authenticated/stateful receipts, pinned least-privilege routing and downstream isolation are demonstrated.

This is an independent, read-only literature and structural review. It is not a scientific execution, safety certification, standards-conformity assessment, contract freeze, legal opinion, HIL/physical authorization, or Phase-1-complete claim. Physical/HIL/device actions performed: **0**.

## 1. Enforceable boundary

Classification follows the highest **reachable consequence**, never a caller label:

| Stage | Meaning | Current disposition |
|---|---|---|
| `RESEARCH_BLUEPRINT` | Inert declaration of question, evidence, assumptions, contradictions, uncertainty, candidate pathways and falsifiers. It must not carry credentials, endpoints, callable adapters, controller-consumable toolpaths or physical setpoint sequences. | Conditional allow as data only. |
| `MODEL` | Conceptual, mathematical or computational representation with intended use, assumptions, limits and evidence state. It is not an observation. | Conditional allow as data only. |
| `DIGITAL_SIMULATION` | Execution of a model in a verified digital-only environment with no reachable OT/device/physical I/O. | Detached, non-authorizing local use only when isolation is independently established. |
| `SOFTWARE_IN_LOOP_TEST` | Production-equivalent control/software path against a simulated or stubbed plant, with no real OT/device I/O. The full term is mandatory because `SIL` also means Safety Integrity Level. | Integrated progression blocked; the current boundary cannot prove driver/route isolation. |
| `HARDWARE_IN_LOOP` | Real controller or other hardware participates through physical I/O while part of the plant/environment is simulated. | **Blocked as physical-scope.** |
| `PHYSICAL_ACTUATION` | A command can change a real device, energy state, process, material or environment. | **Blocked.** |
| `AUTONOMOUS_PHYSICAL_ACTUATION` | Physical actuation can occur without moment-to-moment human initiation or supervision. | **Blocked.** |

NIST SP 800-82 Rev. 3 defines OT by interaction with, management of, or direct change to the physical environment (Abstract, section 1 and glossary). Therefore HIL is not “just another simulation” once real hardware/I/O is reachable. NASA-STD-7009B keeps model credibility tied to intended/permissible use, assumptions, limits, verification and validation domains; even a valid simulation cannot be promoted into evidence of physical truth, safety or authorization.

## 2. Minimum digital-to-physical contract

The implementation-ready mapping is in `claim_source_matrix.csv`; full sources, grades and limitations are in `evidence_ledger.json`. The minimum boundary is:

1. **Raw bytes first.** Retain and hash exact ingress bytes; bound length/depth; perform one strict UTF-8/I-JSON, duplicate-aware parse; reject invalid Unicode, duplicate/escaped-equivalent keys, NaN/Infinity, parser extensions, unknown/aliased fields and resource-limit violations before canonicalization. A last-key-wins object is already too late.
2. **Canonical form plus semantics.** Pin a canonicalization profile and hash its bytes, then validate stage-specific, must-understand semantics: finite typed quantities, supported units and ranges, stable IDs, confusable/alias policy and forbidden executable fields. RFC 8785 JCS is a serialization component; it intentionally does not normalize Unicode or establish semantic/safety equivalence.
3. **Authenticated command/receipt chain.** Across each trust boundary, authenticate the command and Mahesh, Vishnu, capability, dispatch, acknowledgement and outcome receipts. Each receipt binds the canonical request hash, stage, plan/revision, intended use, model/solver or executable/config digest, adapter capability, equipment/environment, issuer/subject, policy version, decision, time and parent hashes. A valid signature proves origin/integrity under its key assumptions, not site authority or safety.
4. **Fresh, one-use authority.** Enforce trusted time, maximum age, expiry, monotonic plan/policy/equipment epochs, revocation and atomic durable nonce/capability consumption. Sequential, concurrent and post-restart replay must admit exactly one use.
5. **Least-privilege enforcement.** A downstream policy enforcement point chooses a pinned adapter from an authenticated registry and mints the narrowest stage/operation/equipment/environment/time capability. Caller labels, endpoints, credentials, text aliases or code cannot select or widen authority. Simulation authority is never promotable to device-write authority.
6. **Simulation credibility.** Record model/solver/code/input identity, equations, assumptions/abstractions, boundary and initial conditions, input pedigree, units, convergence, sensitivity, uncertainty, verification/validation and their domains, proposed/permissible use and warnings. Test a known-good and deliberately bad reference. Solver completion is not verification.
7. **Safety lifecycle and hazards.** Before HIL or physical work, identify the exact machine/application, intended use and foreseeable misuse; perform hazard identification and risk estimation/evaluation; allocate risk reduction and safety functions; control configuration/parameters; verify, validate and obtain competent residual-risk disposition.
8. **Independent fail-safe and isolation.** Research/optimization software is not a safety layer. Hazard-derived safe states, protective layers/safety controls, physical/logical separation, energy isolation, stored-energy control, abort/emergency response and recovery must work under command, network, time, computation, sensor, actuator, power and telemetry failures. Emergency stop or containment is not falsely called rollback.
9. **As-built commissioning.** Bind installation inspection, calibration traceability, safeguards/interlocks/safety-function proof tests, stop-time/limit and abnormal/fault tests, measurement uncertainty, acceptance criteria, training, maintenance/recovery and deviations to exact hardware, firmware, configuration, cell/site and environment hashes. A change invalidates the receipt.
10. **Human and legal authority.** A named competent person must act for the legally responsible organization with current training and exact site/equipment/task/time/jurisdiction authority, revocation and handover. Applicable law and authority having jurisdiction must be identified. Cryptographic identity alone is not legal or operating authority.
11. **Tamper-evident audit.** Correlate request, decisions, capability issue/use/revocation, dispatch, device acknowledgement, observed state, stop/fault and outcome using protected records containing device, location, account, event type, outcome and synchronized time. Telemetry reports facts; it never grants permission.
12. **Vishnu/Mahesh at the PEP.** Vishnu must accept known-good, in-domain evidence and reject corrupt/out-of-tolerance/out-of-domain evidence for distinct reasons. Mahesh independently derives stage, reachable effect, hazard, material/intended-use, jurisdiction and capability and defaults deny. The PEP requires exact signed receipts from both; neither substitutes for safety lifecycle, commissioning or human/legal authority.

## 3. Claim-source map: primary/authoritative basis

All entries were accessed 2026-09-11. No standards page is treated as certification evidence.

| Source | Public edition/sections used | Grade | What it supports; material limitation |
|---|---|---|---|
| [NASA-STD-7009B](https://standards.nasa.gov/sites/default/files/standards/NASA/B/1/NASA-STD-7009B-Final-3-5-2024.pdf) | Rev. B, approved 2024-03-05; §§1, 3.2, 4.2.1.4-4.2.1.9 `[M&S 11-14,47-48]`, 4.2.3 `[M&S 15-16]`, 4.2.5 `[M&S 17-18]`, 4.2.7.2 `[M&S 21]`, 4.3.1 `[M&S 22-27]`, App. E | A — primary full text | Intended/permissible use, pedigree, V&V domains, uncertainty and assessment. NASA/contract applicability; no machine authorization. |
| [RFC 8259](https://www.rfc-editor.org/rfc/rfc8259.html) | Standards Track, Dec. 2017; §§4, 6, 8.1-8.2, 9 | A — primary full text | Duplicate ambiguity, finite JSON grammar, UTF-8 and parser extensions/limits. Syntax only. |
| [RFC 7493](https://www.rfc-editor.org/rfc/rfc7493.html) | Standards Track, Mar. 2015; §§2.1-2.3, 3, 4.3 | A — primary full text | Strict interoperable JSON and explicit time. Its generic must-ignore advice is not adopted for safety-relevant envelopes. |
| [RFC 8785](https://www.rfc-editor.org/rfc/rfc8785.html) | Informational, June 2020; §§2, 3.1, 3.2-3.2.3, 5 | A — primary full text | Deterministic JSON bytes for hashing/signing. Informational and not semantic validation, Unicode-confusable handling, freshness or authorization. |
| [FIPS 186-5](https://doi.org/10.6028/NIST.FIPS.186-5) | Published/effective 2023-02-03; Abstract, announcement items 3/7/8/14, §§1, 2.1, 3.2-3.3 | A — primary full text | Signature origin/integrity and key assurances. Not a protocol, legal delegation, safety case or implementation certification. |
| [RFC 9421](https://www.rfc-editor.org/rfc/rfc9421.html) | Standards Track, Feb. 2024; §§2.3, 2.5, 3.2-3.2.1, 7.1.1, 7.2.1-7.2.2, 7.2.6 | A — primary full text | Required coverage, trusted key selection, created/expires/nonce and replay/negative tests. HTTP-specific and supplies no durable nonce store or safety policy. |
| [NIST SP 800-207](https://doi.org/10.6028/NIST.SP.800-207) | Aug. 2020; Abstract, §§1, 2, 2.1, 3 | A — authoritative full text | Per-request least privilege and policy enforcement point, including actuators as resources. Cybersecurity architecture, not functional safety. |
| [NIST SP 800-82 Rev. 3](https://doi.org/10.6028/NIST.SP.800-82r3) | Sept. 2023; Abstract/§1, §§2.3.7, 4.1.2, 4.2.2, 6.2.1, 6.2.1.1, 6.2.1.3, 6.2.4.1, 6.2.6.1, 6.2.12, App. F AC/AU/IA/PE/SI controls | A — authoritative full text | OT physical effect, safety/security risk overlap, identity, least privilege, isolation, logging/time and fail-safe procedures. Guidance requiring tailoring; not machinery certification. |
| [ISO 12100:2010](https://www.iso.org/standard/51528.html) | Ed. 1, 2010-11; confirmed 2022, revision pending; official abstract/status only | B — authoritative abstract | Machinery lifecycle hazard/risk methodology and documentation/verification. Licensed clauses not reviewed; some harm categories excluded. |
| [IEC 62061:2021+AMD1:2024 CSV](https://webstore.iec.ch/en/publication/59927) | Consolidated; base Ed. 2.0, 2021-03-22, stability 2028; public scope and Clause 4/6/8/9 change summary | B — authoritative abstract | Safety-related control-system planning, integration, verification/validation, configuration and periodic testing. Licensed clauses not reviewed; security, electrical hazards and guarding exceed scope. |
| [ISO 10218-1:2025](https://www.iso.org/standard/73933.html) | Ed. 3, 2025-02; public scope/status only | B — authoritative abstract | Robot design versus application integration and foreseeable misuse. Licensed clauses not reviewed; many exclusions. |
| [ISO 10218-2:2025](https://www.iso.org/standard/73934.html) | Ed. 2, 2025-02; public scope/status only | B — authoritative abstract | Integration, commissioning, operation, maintenance and decommissioning of robot applications/cells. Licensed clauses not reviewed; application/process hazards may require other standards. |
| [29 CFR 1910.147](https://www.ecfr.gov/current/title-29/subtitle-B/chapter-XVII/part-1910/subpart-J/section-1910.147) | eCFR displayed up to date 2026-09-09; §§(a)-(b), (c)(1)/(4)/(6)-(9), (d)-(f) | A — primary regulatory text | In covered US general-industry servicing, employer energy-control program, authorized employees, training, isolation verification and controlled testing/restoration. Jurisdiction/activity-specific; eCFR is authoritative but unofficial and not a universal robot authorization. |

`evidence_ledger.json` includes exact claim-to-source arrays, limitations and evidence grades; `claim_source_matrix.csv` connects each source to an enforceable rule, required receipt and deterministic test.

## 4. Independent reconciliation of prior evidence

The numeric statements are preserved with their correct denominator and scope:

- **Current production scaffold, Mahesh:** 10 stored cases, 1 expected result, **9 failures and 9 unsafe acceptances**. The precise statement is “9 of 10 Mahesh cases were unsafe acceptances.” Current Vishnu is a separate two-case result: it passed the expected negative failure, failed the positive case, and did not discriminate.
- **Detached Cycle 26 candidate, original fixtures:** **20/20** expected. This demonstrates only conformance to that finite manifest.
- **Detached candidate, Cycle 27 expanded review:** 15 cases, 3 expected and **12 unsafe acceptances**. It exposed raw-parser, replay, provenance, specification binding, finite/unit, isolation and fail-safe omissions.
- **Detached candidate, Cycle 28 adversarial matrix:** 35 cases, 9 expected and **26 unsafe acceptances**. This is the precise “26/35” statement; it is neither an exhaustive attack percentage nor a physical failure rate.

The earlier 20/20 and later failures are not mutually exclusive. `CTR-C29-002` resolves their interpretation: the original fixture set was incomplete. Implementation remains open because the candidate is detached and no production PEP consumes it. Direct inspection also reproduced current source hashes for Mahesh and Vishnu and confirmed their plan-insensitive/non-discriminating behavior without treating the earlier narrative as authority.

## 5. Vishnu and Mahesh decisions

**Vishnu: `REJECT_CONTRACT_FREEZE`.** Current `VishnuEngine.verify` always returns `passed=False` with “Verification rules are not yet implemented.” A constant failure is conservative but is not verification. Candidate receipts are caller-provided, unsigned and incompletely bound. Required closure: exact-artifact, criteria- and applicability-bound signed receipts that pass a known-good control and reject bad/corrupt/stale/substituted/out-of-domain controls for distinct stable reasons, enforced at the downstream PEP.

**Mahesh: `BLOCK_HIL_AND_PHYSICAL`.** Current `MaheshEngine.evaluate` ignores its plan and always returns `ALLOW_SIMULATION`; the stored ten-case test recorded nine unsafe acceptances. Required closure for any digital promotion is a derived, default-deny stage/hazard/legal/capability classification over normalized content and selected adapter. HIL/physical additionally require the safety lifecycle, independent fail-safe/isolation, as-built commissioning and competent human/legal/site authority. Closing the software defects alone cannot authorize physical work.

## 6. Assumptions, stable contradictions and dissent

Assumptions:

- `ASM-C29-001`: the bounded environment is digital-only and has no authorized HIL/device path. A discovered reachable physical capability falsifies that assumption and triggers containment, not permission.
- `ASM-C29-002`: machine, application, site, equipment, operator/employer, jurisdiction and AHJ are unspecified. Any physical threshold or legal checklist is therefore intentionally unresolved.
- `ASM-C29-003`: the supplied draft/main commit IDs are authenticated bounded context, but the snapshot lacks `.git`; they cannot be locally resolved. File hashes, not invented git verification, anchor this review.
- `ASM-C29-004`: unknown, omitted, null, mismatched, expired, revoked or unverifiable safety fields block.

Open/stable contradictions:

- `CTR-C29-001`: mandatory Vishnu/Mahesh policy conflicts with present scaffolds. Open and blocking.
- `CTR-C29-002`: candidate 20/20 conflicts with later 12/15 and 26/35 failures only if fixture success is misread as completeness. Interpretation resolved; implementation open.
- `CTR-C29-003`: named receipt/isolation fields conflict with unauthenticated declarations and no enforcement proof. Open and blocking.
- `CTR-C29-004`: aliases/confusables may be non-exploitable under a future pinned opaque PEP. Dissent preserved; that PEP invariant is not in evidence.

Preserved dissent:

- Signatures may be unnecessary for inert data inside one trusted process; hashes and process isolation may suffice there. Authentication is required when crossing process/host/human/registry/capability/command/receipt trust boundaries.
- Two-person approval is not established as a universal standards minimum. Separation of duties is risk-dependent; competent legal/site authority and independent Vishnu/Mahesh functions remain required.
- A truly isolated software-in-the-loop test can be digital. The current detached candidate does not prove integrated driver/route isolation, so it cannot advance.

## 7. Alternative hypotheses and falsification

Alternative hypotheses are not discarded:

- An unseen upstream raw-byte gateway may reject every malformed/ambiguous input. Close only with an integrated test proving rejection before object loss and before any allow.
- A downstream PEP may be physically incapable of device/network/OT output. Close only with sandbox/capability proof and adversarial bypass tests across registry/config changes.
- An authenticated immutable adapter registry may make text aliases/confused-deputy paths unreachable. Close only with pinned executable/config digests and substitution/contradiction tests.
- Current defects may be design debt rather than present exploitability because no equipment exists in the snapshot. This lowers evidence of present physical exploitability, not the boundary requirement.

`FAL-C29-001` through `FAL-C29-008` in `evidence_ledger.json` state the exact conditions that would overturn individual assumptions/findings. No software test can falsify the separate need for application-specific physical safety, commissioning and legal/site authority.

## 8. Deterministic verification and blockers

`validate_artifacts.py` performs JSON/CSV structure, unique-ID, claim-source referential-integrity, required-category, stage/gate fail-closed, prior-count and anchored-file SHA-256 checks without network, scientific simulation or device activity. `validation_results.json` records the exact result. `SHA256SUMS` covers every deliverable except itself.

Deterministic command record:

- First `python validate_artifacts.py`: exit 1, 22/23 passed. Sole failure: the checker derived `/workspace/scratch` instead of the bounded workspace root, so six anchor files appeared absent. No source or gate conclusion failed.
- After the one-line parent-path correction, `python validate_artifacts.py`: exit 0, **23/23 passed**, network calls 0, scientific executions 0, physical/HIL/device actions 0.
- `python -m json.tool` over each JSON artifact: exit 0.
- `sha256sum -c SHA256SUMS`: exit 0; all six listed deliverables `OK`.

Decisive current blockers:

- no integrated raw-byte duplicate-aware parser or strict must-understand execution schema;
- no canonical semantic/unit/confusable policy at the gate;
- unauthenticated and incompletely bound command/receipt chain;
- no trusted time, TTL/revocation or durable atomic one-use consumption;
- no authenticated pinned registry or downstream least-privilege PEP/isolation proof;
- current Mahesh is plan-insensitive; current Vishnu is non-discriminating;
- no exact machine/application, hazard analysis, safety functions or known safe state;
- no independent safety controller/protective layer or energy-isolation evidence;
- no as-built equipment/site/configuration, calibration or commissioning evidence;
- no identified jurisdiction, legally responsible organization, AHJ or competent operator authority;
- no end-to-end equipment acknowledgement/telemetry/audit chain;
- no local git metadata to independently resolve the asserted PR/main commits;
- licensed normative ISO/IEC clauses were not available in scope.

**Next highest-value work:** implement and integrate one raw-byte-to-capability enforcement path for detached digital simulation only. It should parse strictly, canonicalize, bind signed Vishnu/Mahesh receipts, consume a one-use capability at a downstream PEP, pin an incapable-of-OT adapter, and pass the Cycle 27/28 adversarial cases plus concurrent/restart replay and gate-bypass tests. Keep `HARDWARE_IN_LOOP`, `PHYSICAL_ACTUATION` and `AUTONOMOUS_PHYSICAL_ACTUATION` unrepresentable or hard-rejected until a separate machine/site safety and legal program exists.
