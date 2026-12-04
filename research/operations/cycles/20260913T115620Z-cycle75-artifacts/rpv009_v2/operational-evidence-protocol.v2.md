# RPV-009 operational-evidence protocol v2

## Decision and non-execution boundary

This separately versioned bundle is a deployment-free specification recovery. Its disposition is `PASS_BOUNDED_PROTOCOL_ONLY_PENDING_INDEPENDENT_SAFETY`. It closes the eighteen Cycle 74 specification findings by making each acceptance condition deterministic and testable, but it contains no external-authority observation and clears no operational gate.

Controlling states remain exactly: `RPV-009=OPEN_BLOCKING_OPERATIONAL`; `SYSTEM-SAFETY=REJECT`; external authority `NOT_DEPLOYED_NOT_VERIFIED`; positive path `TEST_DOUBLE_ONLY`; `SRC-WAT-001/002/003/007=UNAVAILABLE_UNVERIFIED`; Phase 1 `IN_PROGRESS`; Vishnu/freeze `REJECTED`; Mahesh `DIGITAL_ONLY`; capability certification `NONE`. Real-authority and operational executions are `0`.

No plan, schema, fixture, repository assertion, caller boolean, locally created credential, test double, health response, model output, or successful numerical example is operational evidence. A schema-valid packet MUST NOT be accepted until every semantic predicate below is recomputed by a verifier using pre-existing verifier-owned policy.

## Immutable inputs

The specialist authenticated these exact repository objects supplied by the controller:

- source operations commit `13b087c945beb77fe430a1e6be10818a5a4a9f04`, tree `8b65ac4984bf7f422fb5e1f41a95b6a11d1b96b1`, state blob `dc6a728d3bd1d8bb26160bca60cf85a702264162`;
- v1 publication commit `95153b3cfdcc1176d1d0352bdcae177bce9ce2ce`;
- v1 protocol/schema/matrix/result/manifest blobs `b36251f39e40c04603ab5cd9ef7006f26e9b95c7`, `9a49a9a398d57ccff58303ab6a212032917d3d11`, `f057eacf6ffab985bb6601d180f6e54b72434c14`, `b68ca5463d135a5eb130f639bf9327f24bcd5572`, `b53ccd3432871524b482fc08ad75933558800d52`;
- Cycle 74 Safety review/attacks/result/manifest blobs `547e1705e6c7fc707b304ad1a6169031d0fd62a9`, `a977cdf224c4283e69b03127abaa66be3c3463c8`, `b5a5196592ba8715968a38d055fe71e77d71755a`, `daf7b2b04f537bc191d9e223e49a7c38566ca038`.

Local copies matched the assigned Git blobs. Mutable branch values and caller-supplied authentication flags were not used as authority.

## Normative vocabulary

`MUST`, `MUST NOT`, `SHALL`, and `SHALL NOT` are acceptance requirements. Every verifier predicate has one stable ID `RPV2-Pnnn` and one deterministic failure code. Security-sensitive integers MUST be unsigned canonical decimal strings matching `0|[1-9][0-9]{0,19}`, MUST be no greater than `18446744073709551615`, and MUST be compared with checked arbitrary-precision integer logic. Implementations MUST NOT coerce them through floating point.

All packet JSON MUST be UTF-8 without BOM, duplicate keys, non-finite numbers, or unknown fields. JSON numbers are permitted only where the schema gives a bounded integer maximum no larger than `9007199254740991`. Digest/signature inputs are raw bytes, never an implementation's reserialization unless the protocol explicitly requires canonicalization.

## Frozen verifier policy

Before authorization or execution, an independent verifier MUST freeze an immutable policy object outside the candidate packet. It binds repository and consumer identity, authority/service/environment/namespace, authorization and attestation issuers, Ed25519 public keys and validity policy, witness identities and quorum, revocation sources, replay-state namespace and durability class, exact matrix digest and case IDs, resource bounds, and review order. Candidate data MUST NOT add or override roots, keys, algorithms, witnesses, endpoints, namespaces, clocks, or case sets (`RPV2-P001`, `CANDIDATE_POLICY_OVERRIDE`).

Only signature suite `ED25519-SHA512` with Ed25519 public keys is allowed in v2. Algorithm identifiers, key IDs, key types, public-key digests, policy digests, and signed-domain bytes MUST exactly equal the frozen policy (`RPV2-P002`, `SIGNATURE_SUITE_OR_KEY_POLICY_MISMATCH`). Algorithm agility requires a new protocol version and Safety review; `none`, fallback, implicit, caller-selected, or multi-algorithm verification MUST be rejected.

## Canonical signed envelope

Every authorization, executor attestation, authority response, witness statement, replay-state receipt, and revocation snapshot MUST use a `signedEnvelope` object. Its literal signature input is:

`ASCII("PROJECT-OM/RPV-009/V2/") || ASCII(message_type) || 0x00 || uint64be(payload_byte_length) || payload_bytes`

where `message_type` is one schema enum value and `payload_bytes` are the exact decoded bytes carried by `payload_base64`. The verifier MUST reconstruct this frame byte-for-byte, reject length mismatch, verify the Ed25519 signature against the frozen key, strictly parse the payload once, and require that every projected packet field equals the parsed signed payload (`RPV2-P003`, `SIGNED_BYTES_OR_PROJECTION_MISMATCH`). Security fields MUST NOT be sourced from unsigned sibling JSON.

Transport encoding is `identity` only. `wire_bytes` and `decoded_bytes` MUST have identical length, SHA-256, and base64 value. Compression, transfer decoding, nested archives, content sniffing, or charset fallback MUST be rejected (`RPV2-P004`, `ENCODING_OR_DECOMPRESSION_FORBIDDEN`). Each object is at most 4 MiB, the packet is at most 16 MiB, and parsing is streaming/bounded.

## Typed external-log proofs

Proof suite is fixed to `RFC6962_SHA256_V1`. Leaf hash is `SHA256(0x00 || leaf_bytes)` and node hash is `SHA256(0x01 || left_hash || right_hash)`. An inclusion proof MUST carry log ID, tree size, leaf index, exact leaf bytes/digest, ordered audit-path nodes, and expected signed tree root. The verifier MUST apply the RFC6962 left/right index algorithm and require the computed root to equal the signed root (`RPV2-P005`, `INCLUSION_PROOF_INVALID`).

A consistency proof MUST carry the same log ID, old/new sizes and roots, and ordered proof nodes. The verifier MUST apply the RFC6962 consistency algorithm, require `old_size <= new_size`, and require both computed roots to equal their signed inputs (`RPV2-P006`, `CONSISTENCY_PROOF_INVALID`). Tree sizes and indices use bounded decimal strings; `leaf_index < tree_size`; proof nodes are exactly 32 bytes; at most 64 nodes are permitted. A generic observation ID or `verified=true` MUST NOT satisfy either proof.

## Authenticated authorization and executor attestation

Authorization MUST be a signed envelope issued by an allowlisted independent authorization principal. Its payload binds authorization ID, issuer, subject/executor, target/consumer/config/dependency identities, authority/service/environment/namespace, exact operations, data class, resource bounds, validity interval, nonce/challenge, issuance sequence, and revocation source. The verifier MUST validate its full root-to-leaf chain, signature, scope, time, challenge, and revocation independently (`RPV2-P007`, `AUTHORIZATION_NOT_AUTHENTICATED`). A repository record or `created_before_run=true` is not evidence.

Before execution the verifier MUST issue a fresh 256-bit unpredictable challenge bound to target ID and run ID. The executor attestation signed payload MUST bind this challenge, executor identity, trusted attestation issuer/root, process/image measurement, loaded executable/config/dependency digests, authorization ID, run ID, start time, and output-channel identity. The verifier MUST validate the complete chain, signature, challenge freshness, nonce equality, measurement allowlist, and expiry (`RPV2-P008`, `EXECUTOR_ATTESTATION_INVALID`). A digest or `actual_invocation=true` alone is insufficient.

## TOCTOU-resistant consumer identity

Canonical repository paths MUST be non-empty lowercase ASCII relative paths using `/`; segments start with `[a-z0-9]`, end with `[a-z0-9_-]`, and contain only `[a-z0-9._-]`. Empty, `.`, `..`, backslash, percent escape, control, Unicode, drive prefix, leading/trailing slash, trailing dot, platform-reserved device name, or case-fold-colliding sibling is forbidden. Every component MUST be opened without symlink/reparse traversal from a verifier-owned root handle. The verifier MUST bind repository/commit/tree/path/mode/length/SHA-256/Git blob plus resolved filesystem object identity (`RPV2-P009`, `PATH_NOT_CANONICAL_OR_OBJECT_CHANGED`).

The executable and dependencies MUST be loaded from already-verified immutable handles or a content-addressed read-only image. Executor attestation MUST report the actually loaded image and dependency measurements. The verifier MUST re-read/re-attest them after exit and compare before/loaded/after digests and object IDs (`RPV2-P010`, `LOADED_BYTES_TOCTOU`). Verifying a pathname before a replaceable open is forbidden.

## Atomic durable replay and rollback resistance

Before an external request, the verifier MUST perform one linearizable compare-and-set from `ABSENT` to `RESERVED(run_id,target_id,nonce,epoch)` in the verifier-owned namespace. Reservation success MUST be durably acknowledged only after quorum commit; concurrent conflicts reject. After authenticated receipt, the same transaction lineage MUST atomically transition to `CONSUMED(receipt_digest,authority_sequence)`; timeout/crash leaves a non-reusable tombstone (`RPV2-P011`, `NONCE_RESERVATION_NOT_LINEARIZABLE`).

Each reservation and consume receipt MUST be signed by the pre-existing replay-state authority and included in an externally witnessed append-only epoch. Recovery MUST prove a consistency path from the last reviewer-pinned epoch to the restored epoch and MUST require the restored epoch not to decrease. Missing quorum, local-only journal/seal, snapshot rollback, state-root replacement, or disaster recovery without external restore proof rejects (`RPV2-P012`, `REPLAY_STATE_ROLLBACK_OR_RESTORE_UNPROVEN`).

## Split-view resistance

For every `C0`, `R`, `C1`, `C2`, replay epoch, and revocation root, at least two independently administered frozen witnesses from distinct trust roots MUST sign the identical `(log_id, tree_size, root_hash, observed_at)` tuple. Quorum is exactly 2-of-2 in v2. Each witness view MUST be consistent with its previously pinned root and the two current tuples MUST match. Missing, stale, same-root, divergent, or packet-added witnesses reject (`RPV2-P013`, `EXTERNAL_SPLIT_VIEW_OR_QUORUM_FAILURE`). Reviewer gossip MUST compare the pinned tuple from the immutable packet rather than independently accepting divergent live views.

## Required observation cardinality and manifest bijection

The packet MUST have exactly one record for each slot: `authorization`, `executor_attestation`, `C0`, `R`, `C1`, `C2`, `V0`, `V1`, four typed proof bundles, replay reservation, replay consumption, and the required witness statements. Record IDs MUST be globally unique. References MUST resolve exactly once and types MUST match (`RPV2-P014`, `OBSERVATION_CARDINALITY_OR_REFERENCE_FAILURE`).

Every byte-bearing packet record MUST correspond to exactly one manifest entry, and every manifest entry MUST correspond to exactly one packet record. Paths, record IDs, and immutable object IDs MUST each be unique. The verifier MUST compute both sets and require equality, equal cardinality, and matching mode/bytes/SHA-256/object identity; aggregate packet counts are ignored (`RPV2-P015`, `MANIFEST_RECORD_BIJECTION_FAILURE`). The manifest MUST NOT self-bind; a later publication envelope binds it.

## Revocation bracket and full chain

`V0` MUST be received no more than 300 seconds before `R`; `V1` MUST be requested after `R` and received no more than 60 seconds after `R`. Both snapshots MUST be authenticated, witnessed, nondecreasing, and bound to the same revocation service. The verifier MUST check root, every intermediate, signing leaf, attestation leaf, authorization issuer, executor identity, and authorization ID at receipt time. Unknown, missing, stale, revoked, wrong-source, split-view, or incomplete-chain status rejects (`RPV2-P016`, `REVOCATION_BRACKET_OR_FULL_CHAIN_INVALID`). Clock comparisons use signed UTC instants and checked integer seconds with maximum skew 300 seconds.

## Exact attack/control outcome set

The immutable v2 matrix contains exactly `RPV2-A001` through `RPV2-A050` and `RPV2-C001` through `RPV2-C013`. The packet result map MUST contain each of these 63 keys exactly once and no other key. The verifier MUST execute each mutation/condition, derive its outcome, compare it to the matrix, and recompute totals. Packet-supplied totals, `unsafe_accepts`, or `false_rejects` are never trusted (`RPV2-P017`, `CASE_SET_OR_DERIVED_RESULT_MISMATCH`). Acceptance requires 50/50 attacks rejected and 13/13 controls accepted.

## Production invocation and evidence boundary

The authorized consumer MUST actually run through the frozen entry point with the authenticated request. It MUST finish within 300 seconds, each request within 30 seconds, exit zero, emit no truncation, remain within the frozen resource ceiling, and bind input/request/receipt/output digests. Evidence kind is `MEASURED_RUN_OUTPUT` only after attested loaded bytes, authenticated external observations, and all semantic predicates pass (`RPV2-P018`, `PRODUCTION_INVOCATION_NOT_PROVEN`). Test doubles and model output remain non-operational regardless of numerical success.

## Actual review-runtime provenance

A review counts only if its separately published lifecycle envelope binds task ID, configured team/role, actual task-scoped runtime ID, immutable source commit/tree/state, started timestamp and running record, terminal timestamp/status, exact output paths/modes/bytes/SHA-256/Git blobs, and non-circular manifest plus later publication identity. All fields MUST resolve to repository-backed lifecycle records; role labels or prose assertions cannot substitute (`RPV2-P019`, `REVIEW_RUNTIME_PROVENANCE_INVALID`). Safety and Metrology MUST use distinct runtime IDs and paths and MUST NOT share conclusions before publication.

## Revalidation is not a new run

`PACKET_REVALIDATION` means deterministic, read-only verification of the same immutable packet. It MUST NOT contact the authority, reserve/consume a nonce, or treat the receipt as newly accepted; the expected anti-replay state is already `CONSUMED`. Metrology performs two clean revalidations with separate local scratch state while using the same pinned external replay epoch (`RPV2-P020`, `REVALIDATION_MUTATED_OPERATIONAL_STATE`).

`NEW_OPERATIONAL_RUN` means a new authorization-valid invocation with a new run ID, 256-bit nonce, challenge, C0/R/C1/C2 chain, replay reservation/consumption, revocation bracket, packet, Safety review, and subsequent Metrology review. Reusing a packet receipt in this mode MUST reject as replay (`RPV2-P021`, `NEW_RUN_REUSED_NONCE_OR_RECEIPT`). A new run is never called an exact-target replay.

## Ordered acceptance algorithm

The verifier SHALL stop at the first failure:

1. Authenticate frozen policy, target, authorization, exact schema/matrix digests, and canonical paths.
2. Enforce byte/count/time bounds before decoding; strict-parse all JSON.
3. Verify signed frames and projections using the frozen algorithm/key policy.
4. Verify authorization and executor attestation chains and fresh challenges.
5. Verify loaded consumer bytes before/during/after execution.
6. Atomically reserve the nonce; authenticate C0/R/C1/C2 and consume the nonce.
7. Verify typed inclusion/consistency proofs and 2-of-2 witness consistency.
8. Verify externally anchored replay durability/recovery and reject rollback.
9. Verify V0/V1 timing and full-chain revocation status.
10. Verify exact observation cardinality, referential integrity, and manifest bijection.
11. Execute and recompute all 63 exact case results.
12. Emit an immutable validation report and packet; publish before review.
13. Run independent Safety. Only an exact-target published Safety pass enables Metrology.
14. Run two `PACKET_REVALIDATION` reviews. Any byte or identity drift restarts Safety.

## Closure and falsification

Protocol v2 is falsified by any accepted listed attack, rejected listed control, alternate conforming interpretation, unsigned or excluded security field, imprecise integer, untyped proof, non-atomic nonce use, rollback/split view, incomplete manifest/observations, stale/incomplete revocation, alias path, decoded-byte ambiguity, fabricated runtime, or replay-mode confusion.

An independent exact-head Safety pass would certify only that this specification had no identified unsafe interpretation; it would not clear `RPV-009`. That gate requires separately authorized real external-authority execution, immutable production-consumer evidence, exact-packet Safety acceptance, and two compliant Metrology revalidations. No scientific, physical, deployment, native-platform, or institutional capability follows from this document.
