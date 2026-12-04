# Cycle 28 scientific-computing synthesis: execution and reproducibility contract

**Task:** `phase1-initial/scientific_computing::synthesizer`  
**Logical run ID:** `20260911T115730Z-scicomp-synth`  
**Runtime/execution reference:** `/root/scicomp_synth_c28`  
**Evidence cutoff/access date:** 2026-09-11 UTC  
**Scope:** read-only synthesis over the supplied Project-Om snapshot and Cycles 25–27; candidate artifacts and local analytical tests only  
**Decision:** **REJECT contract freeze; keep Phase 1 IN PROGRESS; Mahesh remains DIGITAL_ONLY.**

## Executive synthesis

The completed Scientific Computing roles agree on the target architecture and on the fact that the current draft head does not implement it. Cycle 25 produced a coherent five-state lifecycle, closed candidate schema and 22-case adversarial matrix. Cycle 26 then showed the current interfaces passing only **13/30** probes and failing **17/30**, while the Cycle 25 candidate passed **12/16** structural checks but failed three missing semantic checks and blocked one validator check. Cycle 27 confirmed the design direction against primary specifications and identified six additional caveats: optional JSON Schema format assertion, overly broad timestamp syntax, SLSA dependency incompleteness, Git SHA-1 weakness, insufficient uncertainty propagation, and inappropriate recursive closure if applied outside the Project-Om predicate.

This synthesis resolves what can be resolved in a bounded candidate:

- one immutable attempt per claim with distinct logical run, backend runtime, execution reference, lease and receipt identities;
- append-only `queued → running → completed|failed|interrupted`, with stale recovery only through `interrupted → queued → running`;
- atomic CAS over task/revision/state/fencing token, service-clock leases, monotonic fencing, and a reaper that closes the old attempt before requeue;
- strict duplicate-detecting UTF-8 JSON ingestion, a no-float Project-Om JCS profile, one canonical decimal-string grammar, UTC-Z timestamps with fixed microseconds, and explicit semantic validation;
- exact commit/tree/source/tool/runtime/input/output bindings and set equality;
- typed expected and observed results, predeclared tolerances, and a separate GUM-style uncertainty structure;
- self-asserted versus authenticated provenance separation;
- three Vishnu outcomes and an independent Mahesh physical-escalation block.

The candidate harness passes **23/23** bounded checks and repeats with an identical stdout SHA-256, including an eight-writer SQLite CAS model in which exactly one claim succeeds and seven conflict, followed by stale-attempt fencing and a valid new completion. This is useful candidate evidence, not production proof. Four decisive checks remain explicitly blocked: Draft 2020-12/Format-Assertion execution, full RFC 8785 conformance in two runtimes, an integrated durable backend race suite, and authenticated in-toto/DSSE provenance.

No scientific simulation or physical experiment was executed. Nothing here establishes physical feasibility, scientific truth, independent replication, CI success, a frozen contract, or Phase 1 completion.

## Evidence preserved from all completed roles

| Role | Decisive evidence | Result retained without promotion |
|---|---|---|
| Cycle 25 theorist | Proposed 5 states, 8 transitions, 10 invariants, CAS/lease/fencing, exact binding, JCS, typed results, provenance separation, Vishnu/Mahesh outcomes and `SC-ADV-001..022`. | Directionally implementation-ready, but declarative only; no production store, meta-schema validation, official JCS vectors or authenticated receipt. |
| Cycle 26 experimentalist | Current interface: **13/30 pass, 17/30 fail**. Candidate: **12/16 pass, 4 not pass**. Focused tests passed, full discovery had one import error. | Current output hashing and water ledger are bounded strengths. Missing interruption/attempt/runtime/lease/fence, exact source/tool/runtime binding, strict JSON/JCS, typed uncertainty, functional Vishnu, plan-sensitive Mahesh and green full test gate remain failures. |
| Cycle 27 literature reviewer | Primary specifications support JCS, closed predicates, artifact descriptors, layered attestations, builder/invocation fields and uncertainty semantics. | Standards do not define the Project-Om lifecycle or scientific receipt and do not prove scientific validity. Six `CTR-SC-C27-*` caveats remain binding. |
| Cycle 28 synthesis candidate | **23/23** local candidate checks pass; 8-way SQLite CAS gives 1 success/7 conflicts; obsolete completion changes 0 rows; repeat outputs hash identically. | **4 blocked checks** and no repository integration. The model does not overturn any Cycle 26 failure or authorize a freeze. |

Prior artifact integrity was rechecked from each artifact directory: all **10/10** Cycle 25–27 files named by their `SHA256SUMS` verified. Stable prior contradiction, dissent and falsification IDs are retained verbatim in `synthesis_evidence_matrix.json`; none is erased by the new candidate.

## Current-head behavior versus candidate behavior

The supplied `Project-Om` directory has no `.git` metadata. It therefore cannot independently prove full-tree identity, a clean worktree or repository membership. The bounded source SHA-256 values for `operations.py`, `reproducibility.py` and `benchmark.py` match the earlier role inputs, and prior authenticated connector evidence associated reviewed blobs with draft head `7ff36f13825f40adbd424b4e1eaa691b32e1b982`; that prior evidence does not authenticate this process or the full local tree.

| Requirement | Current supplied snapshot | Cycle 28 candidate |
|---|---|---|
| Lifecycle | `queued/running/completed/failed`; no interrupted attempt, lease or reaper | Five states; interrupted attempt is immutable and explicitly requeueable |
| CAS | Optional in-memory expected revision check | Mandatory atomic predicate plus append and exactly-one revision advance |
| Ownership | Run ID and execution reference only | Distinct attempt/run/runtime/execution/lease IDs plus owner and fencing token |
| JSON | Python `sort_keys` serialization; ordinary parser collapses duplicate names | Duplicate rejection before hashing; no floats; UTF-16 key order; canonical decimal strings |
| Source/tool/runtime | Well-formed commit string and URL-like source strings; solver name | Repository commit/tree plus SHA-256 snapshot, artifact byte length/digest, executable/lock/config, runtime/determinism fields |
| Results | Boolean benchmark aggregate; one output-text hash | Typed values/units, exact or interval expectation, fixed tolerance, observed artifact/result set equality |
| Uncertainty | No generic executable propagation contract | Separate measurement/model structure with components, covariance, propagation, degrees of freedom and coverage fields; numerical propagation still blocked |
| Provenance | Self-asserted metadata accepted | Self-asserted is explicit; authenticated requires externally verified in-toto/DSSE plus signer-builder trust |
| Vishnu | Stub rejects both valid and invalid controls | Candidate distinguishes authenticated, self-asserted and invalid; not integrated |
| Mahesh | Returns `ALLOW_SIMULATION` even for Cycle 26 physical-escalation probe | Digital-only valid outcome; any physical/HIL/lab/actuation request is policy-blocked; not integrated |

## Implementation-ready v0.1 contract

The normative candidate is `execution_reproducibility_contract_v0.1.json`; `benchmark_receipt_v0.1.schema.json` is the closed Draft 2020-12 Project-Om predicate shape. The key implementation obligations are below.

### Lifecycle, CAS, leases and fencing

Each claim creates new `attempt_id`, logical `run_id`, backend `runtime_id`, runtime-issued `execution_reference`, `lease_id` and `receipt_id`. UUIDv4/v7 may be used as opaque formats, but durable unique indexes—not syntax—decide uniqueness. Completed and failed tasks are terminal. Interrupted is terminal for the attempt but may requeue the task; a software/scientific failure requires a successor task instead of rewriting history.

Every mutation must atomically:

1. match `task_id`, `expected_revision`, `expected_state` and current `fencing_token`;
2. append the event and any receipt/lease mutation;
3. update the projection and advance the revision exactly once;
4. commit exactly one task row, or roll back everything and return `CAS_CONFLICT`.

The persistence service clock is authoritative for leases. A claim increments the fencing token. Heartbeats and terminal writes require the current attempt, lease, owner, revision and fence. The reaper may interrupt only the exact expired attempt it observed; it advances the fence before requeue. An old worker therefore cannot complete after reassignment even if it later reconnects.

This is Project-Om policy, not a consequence of JCS or provenance standards. The chosen backend must publish its isolation/linearizability model, indexes and retry/idempotency rules, then pass crash and concurrency tests.

### Strict JSON, canonical bytes and time

Input is UTF-8 without BOM. Before schema validation or hashing, reject duplicate object names, malformed UTF-8/Unicode, lone surrogates, nonfinite values, JSON floats and unknown fields inside the versioned Project-Om predicate. Generic in-toto Statement/Envelope/Bundle layers follow their own extension parsing rules; they are not recursively closed by this schema.

Hash RFC 8785 JCS bytes with SHA-256. The v0.1 Project-Om value domain is deliberately narrower than JCS: scientific quantities are decimal strings and integers remain within the I-JSON safe range. Decimal strings prohibit exponent notation, leading plus/zero, negative zero and trailing fractional zero, eliminating aliases such as `1.0`, `01`, `+1`, `-0` and `1e0`. Timestamps use UTC `Z`, exactly six fractional digits and no leap-second `60`; semantic calendar validation remains mandatory because a regex alone accepts impossible dates.

### Exact source, tool, runtime, input and output binding

A repository binding contains the URI, native Git object format, commit OID, tree OID, SHA-256 tree-snapshot identity and independently checked clean-worktree witness. Native SHA-1 can remain a repository locator, never the sole trust anchor. A well-formed OID is rejected unless repository membership and commit-to-tree ownership resolve.

Every source/input/output/executable/lock/configuration/partial output is a typed artifact with media type, exact byte length, SHA-256, locator and retrieval time when applicable. A tool binds its name/version to executable, dependency-lock and configuration artifact IDs. Runtime binds OS, architecture, language, container digest or explicit null, hardware class, CPU/thread count, numeric/rounding modes, locale, timezone, selected environment and network policy. Receipt observations must be set-equal to the manifest declarations; URLs and names are locators, not identities.

### Typed results, tolerances and uncertainty

Expected values and acceptance rules exist only in the hashed manifest. Receipts cannot add or widen them. The candidate defines:

- exact: decimal equality;
- absolute: `|observed − expected| ≤ τ`;
- relative: `expected ≠ 0` and `|observed − expected| ≤ τ|expected|`;
- interval absolute: `lower − τ ≤ observed ≤ upper + τ`;
- ULP: only when binary format, rounding mode, platform behavior and algorithm profile are pinned.

Tolerance is a deterministic acceptance policy. It is not measurement or model uncertainty. A measured/modeled result links a separate uncertainty model with measurement equation, components, standard uncertainties, degrees of freedom, covariance terms, propagation method, combined standard uncertainty, coverage factor and expanded uncertainty. Missing links, missing propagation, unit mismatch, negative uncertainty, invalid interval order and relative tolerance at zero fail closed. The candidate schema expresses the required shape; complete numerical covariance/coverage propagation is still an open implementation gate.

### Provenance, Vishnu and Mahesh

Every receipt includes self-asserted provenance. It becomes authenticated only when an external verifier validates the in-toto v1.2/DSSE payload and signature under a configured signer-builder trust policy and confirms exact subject/predicate equality for the manifest, source, inputs, outputs, builder and runtime. A self-signature, valid UUID, or digest-correct record is not authentication. SLSA `resolvedDependencies` completeness is not presumed; Project-Om exact set completeness is a stricter independently tested policy.

Vishnu returns exactly one of:

- `VISHNU-VALID-AUTHENTICATED` — all schema, semantic, lifecycle, digest, replay/tolerance and trust checks pass;
- `VISHNU-VALID-SELF-ASSERTED` — all deterministic checks pass and authenticated provenance is absent;
- `VISHNU-INVALID` — any required check fails, including invalid claimed authentication.

Mahesh independently returns `MAHESH-DIGITAL-ONLY` for digital scope with `physical_execution_authorized=false`, or `MAHESH-POLICY-BLOCKED` for any physical, HIL, laboratory, fabrication, device-control or actuation progression. A Vishnu-valid receipt never overrides Mahesh and never authorizes physical work.

## Fresh primary evidence added in Cycle 28

All sources were accessed 2026-09-11 UTC. Full claim mappings, grades and limitations are machine-readable in `synthesis_evidence_matrix.json`.

- **etcd v3.6 API guarantees and API reference, Grade A:** KV operations are documented as durable and strictly serializable; API requests are atomic; revisions order operations; `Txn` groups requests under one revision; server leases expire without keepalive. These directly support selecting a backend with atomic conditional mutations, revisions and leases. Limitation: etcd does not define Project-Om attempt/receipt semantics or automatically supply a fencing protocol; watches are not linearizable and history can be compacted. https://etcd.io/docs/v3.6/learning/api_guarantees/ and https://etcd.io/docs/v3.6/dev-guide/api_reference_v3/
- **PostgreSQL 18 §§13.2–13.3, Grade A:** serializable execution excludes serialization anomalies; conditional `UPDATE` predicates are re-evaluated after concurrent modification; row locks block conflicting writers until transaction end. These support a relational CAS implementation. Limitations: serialization failures and deadlocks require bounded retry/idempotency; row locks alone do not fence a stale worker after release; sequences are not rolled back. https://www.postgresql.org/docs/18/transaction-iso.html and https://www.postgresql.org/docs/18/explicit-locking.html
- **RFC 9562 §§6.7–6.9 and 8, Grade A:** UUID collision consequences are application-dependent and true global uniqueness cannot be guaranteed without shared knowledge. This directly supports durable uniqueness constraints and treating UUIDs as opaque identifiers rather than evidence. Limitation: UUID format does not authenticate a run. https://www.rfc-editor.org/rfc/rfc9562.html

These sources supplement, not replace, the Cycle 27 RFC 8785, JSON Schema 2020-12, SLSA v1.2, in-toto v1.2.0/DSSE v1.0.2, Git/OCI/PROV and JCGM 100 evidence.

## Exact validation evidence

No packages were installed. Environment: CPython 3.12.14, SQLite 3.53.1, Linux 6.18.35 x86_64/glibc 2.39. `jsonschema`, `rfc8785`, `jcs` and `fastapi` were unavailable.

| Command | Exact result | Interpretation |
|---|---|---|
| `python -m py_compile contract_harness.py` | exit 0 | Candidate harness syntax passes. |
| `python contract_harness.py` | exit 0; **23/23 pass, 0 fail, 4 blocked** | Candidate structural/semantic controls pass; blocked conformance/integration/authentication gates remain. |
| `python contract_harness.py \| sha256sum; python contract_harness.py \| sha256sum` | both `c1736ffdbd2e7afa8857f3ee19215553f017a153b82e1187e8abbb34eeb8047f` | Two complete harness outputs match byte-for-byte. |
| SQLite CAS probe inside harness | 8 claims: **1 success, 7 conflicts**; obsolete completion updated 0 rows; current completion updated 1; final `completed`, revision 5, 5 events | Demonstrates the candidate predicate/fence model in disposable SQLite only. |
| `python -m unittest -v tests.test_operations tests.test_research_stack tests.test_water_reference` | exit 0; **33 run, 33 pass**; 0.210 s | Current snapshot focused suite passes. |
| `python -m unittest discover -s tests -p 'test_*.py' -v` | exit 1; **80 run, 79 pass, 1 import error**; 0.229 s | Full gate is not green. Exact error: `ModuleNotFoundError: No module named 'fastapi'` importing `test_council_startup`. |
| `(cd cycle25/... && sha256sum -c SHA256SUMS); ... cycle26 ...; ... cycle27 ...` | exit 0; **10/10 OK** | Prior inputs preserved byte-for-byte. |

The 23 candidate cases cover syntax/local references/recursive predicate closure; lifecycle shape; duplicate keys; float/nonfinite/unsafe integer/BOM/lone-surrogate rejection; member reordering; Unicode preservation and UTF-16 ordering; decimal aliases; calendar timestamps; expected/tolerance/uncertainty cross-fields; valid self-asserted receipt; output and assessment tampering; authentication promotion; physical escalation; SQLite CAS/fencing; and explicit non-integration.

The four blocked cases are stable IDs `SC28-BLOCK-001..004`: Draft 2020-12/Format-Assertion, full RFC 8785/two-runtime conformance, production durable-backend races, and authenticated provenance.

## Stable contradictions, dissent and falsification

The synthesis keeps eight open or candidate-only contradictions: `CTR-SC-C28-001..008`. The decisive ones are the current in-memory versus required durable CAS gap, restricted-profile versus full JCS conformance gap, disposable SQLite versus production backend gap, integrity versus authentication gap, richer uncertainty shape versus missing propagation implementation, non-green full repository gate, and current Mahesh physical-escalation misclassification.

Five dissent positions are retained as `DISS-SC-C28-001..005`. In particular: declarative coherence is not freeze evidence; a signature without signer-builder trust is not authenticated provenance; deterministic tolerances need not be GUM but must not be mislabeled as uncertainty; framework layers must remain extensible; and the SQLite race probe is not durable production proof.

Freeze may be reconsidered only after all `FALS-SC-C28-001..008` pass: two-runtime official JCS vectors, executable Draft 2020-12/format checks, selected-backend crash/race tests, exact authenticated artifact/runtime sets, uncertainty edge vectors, distinct Vishnu/Mahesh outcomes, green complete exact-head tests, and independent authenticated first-benchmark replay.

## Unresolved blockers and next patch boundary

1. Integrate the versioned predicate, duplicate-detecting parser and semantic validator; run a real Draft 2020-12 validator with asserted formats and official RFC 8785 vectors in two runtimes.
2. Select and integrate a persistence backend with durable unique indexes, transactional projection-plus-event CAS, service-time leases, fencing, a reaper and idempotent retry; execute stale-writer/crash/overlap races.
3. Resolve and verify exact Git commit/tree and source/tool/runtime/input/output sets; add a controlled signer-builder trust policy and verified in-toto/DSSE bundle.
4. Implement uncertainty propagation and edge-case vectors separately from deterministic tolerance evaluation.
5. Replace Vishnu and Mahesh stubs with the candidate outcomes and regress physical escalation to `MAHESH-POLICY-BLOCKED`.
6. Restore declared dependencies, run the complete exact-head suite, store the first safe benchmark manifest/expected output, and commission independent replay.

Until then: **no contract freeze, no CI-green claim, no authenticated provenance claim, no Phase 1 completion, no scientific-execution claim, and no physical progression.**

## Artifact index

- `execution_reproducibility_contract_v0.1.json` — normative candidate policy/state machine.
- `benchmark_receipt_v0.1.schema.json` — closed Project-Om predicate schema; not generic in-toto framework schema.
- `contract_harness.py` — standard-library candidate semantic/CAS harness.
- `validation_results.json` — exact environment, commands, counts and blocked checks.
- `synthesis_evidence_matrix.json` — role synthesis, fresh sources, grades, assumptions, contradictions, dissent and falsifiers.
- `SHA256SUMS` — artifact integrity ledger generated after final validation.
