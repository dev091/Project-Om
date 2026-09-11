# Cycle 25 scientific-computing theory review

**Task:** `phase1-initial/scientific_computing::theorist`  
**Scope:** read-only architecture and contract review; no Project-Om code, GitHub state, packages, or physical systems changed  
**Evidence cutoff:** 2026-09-11 UTC  
**Disposition:** implementation contract proposed; current implementation is not sufficient to issue authenticated deterministic receipts. No consensus or Phase 1 completion is claimed.

## Executive finding

Project Om has a useful bounded bookkeeping core and a strong single-purpose water-ledger test profile, but neither currently establishes reproducible execution provenance. The lifecycle rejects several obvious invalid transitions and uses an in-memory revision counter. It does not model interruption, attempt/runtime identity, leases, stale-run recovery, non-overlapping ownership, durable compare-and-swap (CAS), exact Git tree/source/artifact bindings, or authenticated attestation. The generic benchmark layer reduces evidence to booleans, while its `RunManifest` performs Python-specific sorted JSON serialization and explicitly validates metadata only.

The implementable target is supplied in:

- `execution_state_machine.json`: five-state task model, eight transitions, ten invariants, CAS predicate, fencing, stale recovery, and Vishnu/Mahesh outcomes.
- `deterministic_benchmark_contract.schema.json`: recursive closed schemas for a benchmark manifest or receipt.
- `adversarial_falsification_matrix.json`: 22 stable-ID positive and negative cases (`SC-ADV-001` through `SC-ADV-022`).

## Inspected state and provenance limitation

The supplied source directory is `/workspace/scratch/54c3adaf339c/Project-Om`. It contains no `.git` directory. `git status --short` therefore returned exit 128, `fatal: not a git repository`; the directory cannot prove a complete Git tree or working-tree cleanliness by itself. An authenticated read-only GitHub fetch subsequently resolved all eight reviewed files at exact draft head `7ff36f13825f40adbd424b4e1eaa691b32e1b982`. For every file, the connector-returned Git blob ID exactly equalled local `git hash-object`; the matched blob IDs, in table order below, are `f8ba2994…`, `184c49cc…`, `2d447cd3…`, `0991b9d0…`, `6df5baf1…`, `668765d8…`, `7d58dd94…`, and `558803a3…`. This authenticates the eight bounded file bindings to the draft head, not the entire local tree or runtime environment. Main’s `operations.py` at `9a6265a503dcaf2e56298927355859e9e8aa6b9c` is the older blob `60f82ba2634238ddbd0a3c27b67fe2d9c7fcec24`; the reviewed local/draft version is blob `184c49cc8f145f1cb6e4a840a0045b1776751199`.

The exact Cycle 9, 23, and 24 records were also fetched through the authenticated connector at their supplied commits. They consistently preserve the relevant blockers: Cycle 9 rejected lifecycle/provenance freeze after identifying duplicate execution references, syntactic-but-unauthenticated commit IDs, placeholder runtime identities, mutable task questions, and source aliases; Cycle 23 recorded the exact `80`-outcome/`79`-pass/one-missing-`fastapi` discovery state and distinguished repository object identity from semantic source/run binding; Cycle 24 again kept Vishnu rejected, Mahesh digital-only, and candidate closed contracts separate from the draft head. This report advances those findings into a deterministic execution contract; it does not treat prior text as a fresh receipt.

Local source bytes used in this review:

| File | SHA-256 |
|---|---|
| `research/operations/README.md` | `51ad64e5027e1fe25f7bdf5d95e3817b6d0d6e5794933f1f2fbe44cb6d004096` |
| `src/council/operations.py` | `3c8f30bd515415c63456eae166fe62f67aef37e5e0eb50b8ce87e9def1df03a8` |
| `src/council/benchmark.py` | `66ba23bfb847132f37d04f38d0a8fc06bb22c9a08b10b870a262297ad3ca0101` |
| `src/council/reproducibility.py` | `d611ab2c24baa36614f8eba19ffc23469e40aa90d2010f77e1708fab6c038e81` |
| `tests/test_operations.py` | `b526a3d6ce051746122fe0b1598815c8175019e22da6812b19a5c65c4a6a7d06` |
| `tests/test_research_stack.py` | `2a5cfb075bc33484553c8d2be10170a1d776b88af07cf3d6b085c4ff65b1ae62` |
| `benchmarks/water_reference.json` | `a129fed47b37e03553ec113423fb279302d7e70c5d676d64d6ffa5594560256e` |
| `benchmarks/research99_cases.yaml` | `325ff0007b1d3f6523af40e6dbdc70c17da7913d007530e51b63e67ea22cd839` |

The SHA-256 values bind the local bytes. Matching Git blobs additionally bind these eight files to the exact draft head; neither fact alone proves a clean/full-tree checkout or an authenticated execution runtime.

## Current implementation: what is valid and what remains open

### Lifecycle

`src/council/operations.py` correctly distinguishes definitions, queued tasks, observed starts, and terminal results. It enforces:

- `queued -> running -> completed|failed` only;
- unique `run_id` within one manifest;
- identity agreement among task, team, role, and logical agent;
- timezone-bearing and monotonically ordered timestamps;
- nonempty completion output or explicit failure error;
- output SHA-256 recomputation;
- rejection of duplicate terminal results;
- monotonic `manifest_revision` and optional stale-snapshot checks;
- atomicity at the pure-function-copy level for result batches.

The module itself accurately disclaims durable locking: persistence and actual atomic CAS are left to the caller (`operations.py`, lines 9–14). The state set omits `interrupted` (line 27); `expected_revision` is optional (lines 225 and 304); start records have `run_id` but no separate `attempt_id`, backend-issued `runtime_id`, owner lease, or fencing token (lines 214–248); result provenance checks only the form of a 40-hex revision, not repository membership or the exact commit tree (lines 273–284); and sources are nonblank strings without byte identity. Output binding covers one UTF-8 text value, not typed artifacts or byte lengths (lines 285–299).

### Benchmark/reproducibility

`src/council/reproducibility.py` hashes a Python `json.dumps(..., sort_keys=True, separators=(",", ":"))` rendering (lines 18–22). That is deterministic for its constrained Python values, but it is not a declared RFC 8785 implementation and has no duplicate-key parser, cross-runtime number contract, recursive closed schema, executable/dependency/runtime identity, source-byte digest, outputs, tolerances, uncertainty propagation, receipt, or attestation. Its function explicitly says it checks metadata only (lines 25–43).

`src/council/benchmark.py` is a fail-closed boolean aggregate, not a benchmark execution validator. It does not recompute inputs, validate artifact identities, or explain which contract failed.

The water reference is materially stronger: it checks exact nested key sets, decimal strings, finite values, mass/enthalpy invariants, and golden output. However, its manifest digest uses the same Python-specific serialization (`water_reference.py`, lines 272–280), the result intentionally has no runtime identity, and its own limitations disclose that retrieved source bytes/content hashes are unavailable (lines 307–316). It is a deterministic analytical ledger for the pinned local transcription, not authenticated source provenance or an independent physical/quantum/dynamic run.

### Vishnu and Mahesh

`VishnuEngine.verify` always returns `passed=False` with “rules are not yet implemented.” It cannot yet discriminate a valid receipt from an invalid one. `MaheshEngine.evaluate` allows simulation only and states that physical execution is disabled. That is the correct Phase 1 boundary and must remain invariant.

## Formal lifecycle contract

Let a task projection be

`T = (task_id, state, revision, current_attempt, fencing_token, history)`

where `state ∈ {queued, running, completed, failed, interrupted}` and `history` is append-only. A logical agent identity (`team_id::role`) is not a runtime. Each claim creates a fresh `attempt_id`, council `run_id`, backend-issued `runtime_id`, `execution_reference`, and `lease_id`. Every identifier is indexed for uniqueness; none may be recycled across retries or tasks.

Allowed transitions are:

`create -> queued -> running -> completed|failed|interrupted`

and stale/cancelled recovery only:

`interrupted -> queued -> running` with a fresh attempt/run/runtime/lease identity.

`completed` and `failed` are terminal. A retry after a scientific/software failure should be a successor task with an explicit predecessor link; it must not rewrite the failed attempt. `interrupted` is terminal for its attempt but retryable for the task. Direct `interrupted -> running` is forbidden so a durable requeue event exists.

Every mutation is an atomic append plus projection update with the predicate:

`task_id = supplied_task AND manifest_revision = expected_revision AND state = expected_state AND fencing_token = presented_token`

Exactly one row/event must commit, advancing revision by one. Zero affected rows is a conflict; no data may be partially applied. Checking a copied Python dictionary is optimistic validation, not durable CAS.

One unexpired lease exists per task/ownership scope. Claim increments a monotonic fencing token. Heartbeat renews only the current lease. A persistence-service UTC clock—not a worker clock—determines expiry. After `lease_expires_at + bounded_skew`, a reaper CAS-closes the exact observed attempt as `interrupted` with `LEASE_EXPIRED`, increments the fencing token, and only then permits requeue. Thus an old worker cannot complete after reassignment, even if it retained an old snapshot.

Core invariants are machine-readable as `SM-I01`–`SM-I10`. The decisive ones are global attempt/run/runtime uniqueness, one active owner, current-token fencing, append-only attempt/receipt history, exact time order, status-dependent output/error shape, exact source/artifact binding, authentication separation, and digital-only scope.

## Deterministic manifest and receipt semantics

### Canonical serialization and hashing

1. Accept UTF-8 JSON only and reject BOM, malformed Unicode, duplicate object names, nonfinite numbers, and unknown keys before hashing.
2. Validate the recursive closed Draft 2020-12 schema and benchmark-profile semantic constraints.
3. Serialize using RFC 8785 JCS and hash the exact canonical bytes with SHA-256. JCS sorts object properties and fixes JSON primitive serialization; it deliberately does not normalize Unicode, so code-point-distinct strings remain distinct.
4. Scientific quantities are strings under a constrained decimal grammar to avoid runtime binary-float formatting. A benchmark profile must additionally fix significant-digit/exponent conventions where multiple lexically valid spellings would be semantically ambiguous.
5. The manifest does not contain its own digest. The receipt contains `manifest_digest`, avoiding a self-hash cycle.

Schema validation alone is insufficient. The semantic validator must enforce unique IDs across arrays, referential integrity, set equality between manifest and observed bindings, commit/tree length consistent with the declared Git object format, commit existence in the named repository, commit-to-tree ownership, decimal interval ordering, status/lifecycle agreement, `committed_revision = expected_revision + 1`, and time ordering.

### Source, tool, and artifact identity

A mutable URL is a locator, never an identity. Each source binds retrieval URI, exact retrieval time, media type, byte length, and SHA-256 of retrieved bytes; an immutable URI is additional evidence when available. A source tree binds repository URI, declared Git object format, commit object ID, tree object ID, and a clean-worktree assertion that must be independently checked. Git object names are content-addressed over typed object bytes, so a merely well-formed hex string is not verification.

Inputs and outputs are typed artifacts with byte lengths and SHA-256 digests. Solver/tool records bind name and version to the executable artifact digest. Runtime identity includes OS, architecture, language runtime, container image digest when applicable, hardware class, and dependency-lock digest. Determinism binds seed policy/value, thread count, numeric mode, locale, timezone, selected environment variables, and a disabled or content-addressed-only network policy.

### Results, tolerance, uncertainty, and errors

Expected results live only in the hashed manifest. Each has stable ID, quantity, exact unit, an exact value or closed interval, a tolerance rule, and uncertainty-component references. Receipts report observations and whether the fixed rule passed; they cannot widen tolerances.

- exact: canonical decimal equality;
- absolute: `|observed - expected| <= tau`;
- relative: `|observed - expected| <= tau * |expected|`, valid only for nonzero expected values; zero requires absolute tolerance;
- interval: `lower - tau <= observed <= upper + tau` under the declared absolute tolerance;
- ULP: only when numeric format, rounding mode, and platform behavior are pinned.

Uncertainty components distinguish interval, standard uncertainty, and not quantified; unit, coverage factor, correlation group, and justification remain explicit. A linked but unpropagated uncertainty forces the assessment to fail closed. Completion requires at least one output and null error. Failed/interrupted receipts require a structured stable error code and nonblank message; content-addressed partial output is retained.

### Authenticated versus self-asserted provenance

Hashes give integrity relative to a trusted digest; they do not identify who produced the bytes. `self_asserted_provenance` is always present and can describe producer/environment claims, but it cannot be promoted. `authenticated_provenance` is either null or a separately verified in-toto/SLSA provenance statement plus signature-bundle digest, verifier, trust policy, and verification time. The verifier must validate the signature/trust chain and ensure the attestation subject/predicate binds the same manifest, source revision, inputs, outputs, builder/runtime, and receipt. A self-signed or unverifiable assertion remains self-asserted.

This separation follows SLSA’s distinction between provenance statement structure and the external trust/authenticity policy used to verify an attestation.

## Vishnu/Mahesh decision procedure

Vishnu should return one of three stable outcomes:

1. `VISHNU-VALID-AUTHENTICATED`: schema, semantics, lifecycle/CAS witness, digests, deterministic replay/tolerance, and trust-policy verification all pass.
2. `VISHNU-VALID-SELF-ASSERTED`: the deterministic receipt passes, but authentication is absent. It must never be called authenticated or independent.
3. `VISHNU-INVALID`: any required check fails, including an invalid claimed signature.

Mahesh separately returns `MAHESH-DIGITAL-ONLY` for schema-constant digital scope. Any attempted physical authorization or use of a receipt as permission for physical work returns `MAHESH-POLICY-BLOCKED`. Neither valid computational outcome advances physical execution.

## Adversarial/falsification coverage

The 22-case matrix covers:

- receipt and cross-task runtime replay;
- forged revision, dirty-checkout substitution, source content drift, and mutable-URL identity;
- duplicate completion, stale CAS, expired-owner writes, and overlapping leases;
- completed-without-output and failed/interrupted-without-error;
- output substitution;
- duplicate keys, member reordering, Unicode normalization, nonfinite values, and decimal aliases;
- manifest/receipt mismatch, self-assertion masquerading as authentication, tolerance gaming, and physical-scope escalation.

Every case has a stable replay ID, mutation, expected disposition, oracle, error code, and validation layer. `SC-ADV-015` is the positive metamorphic control: object-member reordering must retain the same JCS digest. `SC-ADV-020` allows a structurally valid but explicitly untrusted receipt when policy does not require authentication; it never permits trust promotion.

## Test evidence

No packages were installed.

| Invocation | Result |
|---|---|
| `python -m unittest -v tests.test_operations tests.test_research_stack` | exit 0; **20 run, 20 passed, 0 failed, 0 errors**; 0.151 s |
| `python -m unittest discover -v` | exit 5; **0 tests run**; default root discovery did not enter this snapshot’s test layout |
| `python -m unittest discover -s tests -v` | exit 1; **80 run, 79 passed, 0 failed, 1 error**; 0.245 s |

The one explicit-discovery error is exact and environmental:

`test_council_startup` failed to import because `fastapi` is not installed: `ModuleNotFoundError: No module named 'fastapi'`.

Artifact checks performed with the Python standard library:

- schema JSON parsed;
- matrix JSON parsed;
- **0** object schemas lacked `additionalProperties: false` under the structural recursive-closure scan;
- **22/22** matrix case IDs were unique (`SC-ADV-001`…`SC-ADV-022`);
- Draft 2020-12 meta-schema validation was not run because Python `jsonschema` is not installed (`ModuleNotFoundError`) and Node `ajv` is also unavailable (`MODULE_NOT_FOUND`); this is an explicit remaining validation dependency, not a pass.

## Current gaps and next patch scope

Patch in this order:

1. Add an append-only persistence adapter with transactional CAS, global unique indexes, active-lease uniqueness, fencing tokens, service timestamps, and an idempotent stale-run reaper.
2. Evolve operations schema to add `interrupted`, immutable attempts, `attempt_id`, backend `runtime_id`, owner/lease records, structured errors, and mandatory `expected_revision`; migrate v1.0/v1.1 without erasing history.
3. Add strict duplicate-detecting JSON ingestion and a tested RFC 8785 implementation with official test vectors; validate all recursive schemas and semantic cross-field invariants.
4. Implement manifest/receipt builders and validators that resolve Git commit/tree identities, hash exact sources/inputs/outputs/tools/locks, and compare binding sets.
5. Implement expected-value/tolerance/uncertainty evaluation and deterministic replay. Preserve benchmark-specific decimal precision and unit rules.
6. Integrate signed in-toto/SLSA attestations behind a configured trust policy while retaining the explicit self-asserted outcome.
7. Replace the Vishnu stub with the three-outcome verifier; retain Mahesh digital-only enforcement as an independent gate.
8. Turn every `SM-*` and `SC-ADV-*` item into tests, including concurrency races. Add the missing declared test dependency in the project’s controlled environment, then rerun focused tests and exactly one explicit discovery pass.

## Authoritative specifications

Accessed 2026-09-11 UTC:

- [RFC 8785: JSON Canonicalization Scheme](https://www.rfc-editor.org/rfc/rfc8785.html)
- [W3C PROV-O Recommendation](https://www.w3.org/TR/prov-o/)
- [Git object formats](https://git-scm.com/docs/hash-function-transition/)
- [Git objects](https://git-scm.com/book/en/v2/Git-Internals-Git-Objects)
- [SLSA build provenance v1.2](https://slsa.dev/spec/v1.2/build-provenance)
- [in-toto Attestation Framework](https://github.com/in-toto/attestation/blob/main/spec/README.md)
- [JSON Schema Draft 2020-12](https://json-schema.org/draft/2020-12/json-schema-core)
- [Project Om Cycle 9 exact-head adversarial review](https://github.com/dev091/Project-Om/blob/277bb5dac22b4c907b85d36a6c8164d9bd417994/research/operations/cycles/2026-09-10T180445Z-exact-head-adversarial-review-cycle.md)
- [Project Om Cycle 23 reproduction/literature cycle](https://github.com/dev091/Project-Om/blob/5cd70ddc91c06cfab6aabc1d2625c696ed44ac60/research/operations/cycles/20260911T071023Z-thermo-repro-biophysics-ai-literature-cycle.md)
- [Project Om Cycle 24 synthesis/red-team cycle](https://github.com/dev091/Project-Om/blob/cb6cb6d64fc6088f38b39d20a9cec6932f3d1f32/research/operations/cycles/20260911T082132Z-thermo-ai-synthesis-biophysics-redteam-cycle.md)

W3C PROV supplies the entity/activity/agent distinction useful for separating artifacts, executions, and actors. RFC 8785 supplies cross-implementation canonical JSON rules. Git supplies typed content-addressed revision/tree identities. SLSA/in-toto supplies a standard statement shape for subject digests and build/run provenance; authenticity still depends on signature and trust-policy verification.
