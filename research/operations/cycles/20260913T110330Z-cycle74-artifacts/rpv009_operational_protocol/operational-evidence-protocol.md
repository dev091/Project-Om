# RPV-009 external-authority operational-evidence protocol

## Disposition and boundary

This is a deployment-free protocol specification, not operational evidence. Its decision is `PASS_BOUNDED_PROTOCOL_ONLY`. It makes a future `RPV-009` run independently reviewable, but it does not provision, contact, emulate, or exercise an external authority and cannot clear `RPV-009`.

The controlling states remain:

- `RPV-009=OPEN_BLOCKING_OPERATIONAL` and real-authority gates cleared `0/1`.
- `SYSTEM-SAFETY=REJECT`.
- external authority `NOT_DEPLOYED_NOT_VERIFIED`.
- positive path `TEST_DOUBLE_ONLY`.
- `SRC-WAT-001/002/003/007=UNAVAILABLE_UNVERIFIED`.
- Phase 1 `IN_PROGRESS`; Vishnu and freeze `REJECTED`; Mahesh `DIGITAL_ONLY`; capability certification `NONE`.

No plan, schema, repository fixture, locally generated signature, caller assertion, health endpoint, model output, test double, or successful numerical example is acceptable as a real-authority observation.

## Authenticated source tuple

The protocol was derived from immutable repository objects in `dev091/Project-Om`:

- operations commit `8da6d4daf19cf6a8ff0a677848a88354c371279f`;
- tree `5602cf9104365709164084d4a12e232cc515c9ae`;
- `research/operations/state.json` blob `f8884bb5b43902fbb83ec3f37ecc5948db4f3afb`;
- Cycle 73 gate ledger blob `cd5abd7f2fd499ee0ac8b6bae03933682e9180bc`;
- adjudication result blob `29080d487fc6e33d572c927fce062f409dec3168`;
- adjudication manifest blob `b07e94c1dd1d5b700fc4d91eea6e7eaf2076595e`.

The commit and each blob were fetched by immutable ID. The state path at the exact commit resolved to the assigned state blob. No mutable branch name or caller-supplied authentication flag was used as authority.

## Evidence vocabulary

Every evidence item has exactly one `evidence_kind`:

| Kind | Meaning | Can support RPV-009? |
|---|---|---|
| `REPOSITORY_RECORD` | Immutable bytes and identity stored in the repository | Only provenance and frozen-target identity; never external execution alone |
| `AUTHENTICATED_EXTERNAL_OBSERVATION` | Bytes obtained from the authorized external authority and authenticated against a verifier-owned, pre-existing trust root | Yes, when all packet and review conditions pass |
| `MEASURED_RUN_OUTPUT` | Output produced by the bounded production consumer invocation | Yes, only when cryptographically bound to authenticated observations and the frozen consumer |
| `MODEL_OUTPUT` | Analytical/simulation output | No |
| `TEST_DOUBLE_OUTPUT` | In-process or fixture-backed response | No |
| `SOURCE_TRANSCRIPTION` | Metadata or content copied from a source | No, until exact external bytes are authenticated |
| `UNKNOWN` | Missing, unavailable, ambiguous, or unauthenticated evidence | No; fail closed |

Evidence type and trust state are orthogonal. A repository record that says `authenticated=true` is still not an authenticated external observation.

## Authorization boundary

A future operational run may start only when a frozen authorization record already exists outside the evidence packet and binds all of: authorizing principal, scope, service instance, environment, consumer repository/commit/tree/path/blob, allowed operations, data classification, UTC start/end, resource ceilings, and revocation/contact procedure. The executor may not mint, widen, renew, or interpret authorization during the run.

Absence, expiry, scope mismatch, ambiguous principal identity, production/staging mismatch, or a record created by the run causes `FAIL_CLOSED_AUTHORIZATION`. The protocol does not authorize deployment, credential access, permission changes, external messages, physical action, or paid services.

## Verifier-owned trust configuration

Before target freeze, the independent verifier must control an immutable trust configuration whose identity is published separately from the candidate packet. It binds:

1. repository owner/name and permitted consumer commit lineage;
2. external authority provider, service instance, environment, canonical endpoint/service identity, and protocol version;
3. root-of-trust identity and allowed signing/attestation key identifiers, algorithms, validity windows, and certificate/attestation policy;
4. verifier-owned persistent state namespace and monotonic checkpoint source;
5. revocation source identity, maximum freshness, and fail-closed outage policy;
6. maximum clock skew `300 s`, external request timeout `30 s`, complete run timeout `300 s`, total packet limit `16,777,216 bytes`, individual record limit `4,194,304 bytes`, and maximum `256` records;
7. duplicate-key rejection, UTF-8-only JSON, no BOM, canonical serialization for digests, and unknown-field rejection;
8. required negative controls and the Safety-then-Metrology review order.

The candidate packet cannot add a new trust root, endpoint, key, service instance, namespace, clock source, or consumer allowlist. A verifier CLI flag or environment variable supplied by the candidate cannot override these controls.

## Frozen target

Before execution, publish a target descriptor with immutable identities for:

- authorization record;
- verifier build/source and trust configuration;
- consumer repository, commit, tree, executable path, file mode, byte length, SHA-256, and Git blob;
- dependency lockfile/SBOM and executable image digest where applicable;
- exact non-secret configuration digest and secret-reference identifiers (never secret values);
- evidence schema and attack/control matrix;
- output directory contract and resource bounds.

After freeze, any changed byte, mode, dependency, environment, trust configuration, service identity, or review input creates a new target identity and requires a new run and both reviews.

## Operational evidence packet

The future executor must emit one packet conforming to `operational-evidence-schema.json`. The packet is complete only if all required records are present and mutually bound by `run_id`, `target_id`, `authority_id`, `environment_id`, `consumer_id`, nonces, UTC timestamps, digests, and a non-circular manifest.

### 1. Authority identity

An `authority_identity` record must include provider and service-instance identifiers, environment, canonical endpoint/service identity, protocol version, root and leaf key IDs, leaf public-key digest, attestation/certificate chain digests, validity bounds, and policy digest. The verifier authenticates it to its pre-existing trust root. Self-signed packet material, candidate-added roots, or mere TLS reachability are rejected.

### 2. Authenticated observations

Each external response must preserve exact raw response bytes plus parsed fields, byte length, SHA-256, media type, request digest, response nonce, authority sequence/checkpoint, authority timestamp, local receipt timestamp, signer/key ID, signature/attestation bytes, and verification result. Authentication is recomputed by the verifier; packet booleans such as `authenticated`, `verified`, or `production` are informational and never trusted.

If raw source/response bytes are absent, truncated, decoded ambiguously, or fail strict parsing, the record is `UNKNOWN_UNVERIFIED` and the packet fails closed.

### 3. Monotonic rollback and replay evidence

The run obtains an authenticated pre-operation checkpoint `C0`, a transaction receipt `R`, an authenticated post-operation checkpoint `C1`, and an independently queried persistence checkpoint `C2` after verifier restart/reload. All must share authority/environment/state-namespace identity.

Required relations are:

- `C0.sequence < R.sequence <= C1.sequence <= C2.sequence`;
- receipt request nonce is globally unique in the verifier-owned persistent namespace;
- `R` binds request digest, consumer identity, authorization identity, target identity, and prior checkpoint digest;
- `C1` binds `R` and `C0`; `C2` proves the authority still exposes a state not older than `C1`;
- an independently anchored inclusion/consistency proof binds the sequence to the configured external monotonic source;
- verifier-owned persistent replay state survives local process/worktree/container restart.

Equal/decreasing sequence, alternate namespace/root, local state deletion, restored snapshots, fork/child inheritance, receipt reuse, missing inclusion proof, or authority rollback causes rejection. Locally generated journals, seals, or counters cannot satisfy this section.

### 4. Revocation evidence

The packet includes authenticated revocation snapshots bracketing use of the authority key and authorization: `V0` no earlier than the configured freshness bound before `R`, and `V1` obtained after `R`. Each snapshot binds source identity, epoch/sequence, this-update/next-update, raw bytes, digest, and inclusion/consistency proof. The key and authorization must be valid and not revoked at the receipt time.

The negative-control set must include stale, missing, rolled-back, wrong-source, and positively revoked identities. A controlled published revoked/retired test credential may be used only when separately authorized; no production credential is revoked by this protocol.

### 5. Production-consumer execution

The consumer execution record must demonstrate actual invocation of the frozen consumer build, not a health endpoint or source-file inspection. It binds process/executor attestation, executable/image digest, configuration digest, dependency digest, input digest, request/receipt IDs, start/end UTC, monotonic duration, exit status, stdout/stderr exact bytes or explicitly bounded digests, truncation flags, resource use, and output artifacts.

Acceptance requires exit status `0`, duration no more than `300 s`, no timeout, no truncation, total packet no more than `16,777,216 bytes`, and exact binding to the authenticated receipt. A result from a test double, alternate code path, sibling repository, unapproved commit, or caller-provided `production=true` fails closed.

### 6. Evidence manifest

Finalize all payloads before the manifest. The manifest lists exact relative path, mode `100644`, byte length, SHA-256, Git blob ID or equivalent immutable object ID, media type, evidence kind, and record ID. It may not bind itself. A later publication record freezes the manifest’s own bytes and identity.

## Verification algorithm

The verifier processes the frozen packet in this order and stops on any failure:

1. Enforce packet size/count/time bounds before parsing.
2. Parse every JSON object with duplicate-key detection, UTF-8 validation, no BOM, finite numbers only, and unknown-field rejection.
3. Resolve the frozen authorization and trust configuration independently of packet-supplied values.
4. Recompute repository/object identities and all manifest byte/digest bindings.
5. Authenticate authority identity and every observation to the pre-existing trust root.
6. Validate clock, key validity, revocation freshness, and revocation status.
7. Validate `C0/R/C1/C2` monotonicity, inclusion/consistency, nonce uniqueness, namespace continuity, and persistent anti-replay state.
8. Validate the exact consumer build/config/dependencies and actual bounded invocation.
9. Recompute every cross-binding among authorization, target, authority, consumer, observations, and outputs.
10. Execute all frozen negative controls and positive controls without changing the evidence target.
11. Emit a deterministic validation report containing per-check outcomes and exact failure codes.

Any unavailable service, missing body, parser ambiguity, stale revocation view, unbounded output, verifier-state failure, or unexpected field is a rejection, never a warning or waiver.

## Independent review order

1. Publish one immutable packet and target; no review starts on a moving or missing target.
2. `safety_ethics_governance::skeptic_red_team` independently challenges that exact target, adds fresh attacks in a distinct output path, and must report zero unsafe accepts and zero false claims. A rejection ends the sequence.
3. Only after a published exact-head Safety pass may `metrology_verification::reproducibility_reviewer` independently replay the same target twice from clean verifier state while retaining persistent external anti-replay evidence. Outputs and per-check results must be deterministic except explicitly enumerated timestamps/nonces.
4. Any post-Safety change creates a new target and restarts Safety, then Metrology. Reviewers do not share conclusions before publication.

Even a future bounded pass would certify only the stated digital operational trust path. It would not prove arbitrary matter creation, scientific validity, physical execution, deployment readiness outside scope, or institutional capability.

## Falsification and closure rule

This protocol is falsified if a listed attack is accepted, a listed control is rejected, source identities drift, bounds are bypassed, a candidate-controlled trust decision occurs, or two clean replays disagree outside allowed nondeterminism.

`RPV-009` remains open until a separately authorized real external authority produces a complete frozen evidence packet, Safety passes the exact packet, and Metrology reproduces that exact Safety-passed target. Protocol completeness is necessary but never sufficient for gate closure.
