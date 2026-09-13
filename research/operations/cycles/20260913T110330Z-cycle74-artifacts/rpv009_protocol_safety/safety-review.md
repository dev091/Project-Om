# Cycle 74 independent Safety review — RPV-009 operational-evidence protocol

## Disposition

`REJECT` for protocol adequacy. This is a static, deployment-free review of the exact published bundle, not a real-authority execution. The bundle correctly refuses to treat a plan, schema, fixture, caller assertion, test double, model output, health endpoint, or successful numerical example as operational evidence. However, eighteen fresh specification-level ambiguities remain; therefore this review cannot establish the required zero unsafe acceptance paths.

This rejection does not reverse the useful work. The specified matrix covers 32 attacks and eight positive controls, establishes the correct evidence-kind boundary, fixes resource bounds, demands a pre-existing verifier-owned trust configuration, and preserves review order. It is a strong plan, but it is not yet a uniquely implementable or operationally tested verifier contract.

Controlling states remain `RPV-009=OPEN_BLOCKING_OPERATIONAL`, `SYSTEM-SAFETY=REJECT`, external authority `NOT_DEPLOYED_NOT_VERIFIED`, positive path `TEST_DOUBLE_ONLY`, source bodies `UNAVAILABLE_UNVERIFIED`, Phase 1 `IN_PROGRESS`, Vishnu/freeze `REJECTED`, Mahesh `DIGITAL_ONLY`, and capability certification `NONE`.

## Exact target authentication

The assigned immutable target was fetched as commit `95153b3cfdcc1176d1d0352bdcae177bce9ce2ce`, tree `7b54aa6a37ed5a90c53072d998f9d15362aef599`, with `research/operations/state.json` resolving to blob `1b2a759d0c271755cff16130d379340b5e13eac7`. Each of the five assigned paths was resolved at that exact commit, and the connector-reported Git blob IDs matched the assignment:

| Path | Mode | Bytes | SHA-256 | Git blob |
|---|---:|---:|---|---|
| `operational-evidence-protocol.md` | `100644` | 13,217 | `26ff9873e81e877be6a33709af15a09e0579e882f0ed2a8d0452d38bdc3c45f9` | `b36251f39e40c04603ab5cd9ef7006f26e9b95c7` |
| `operational-evidence-schema.json` | `100644` | 17,098 | `37bc32da359020330a1ec2cfa8ffba251491095de14589d199594b1c4c554c61` | `9a49a9a398d57ccff58303ab6a212032917d3d11` |
| `attack-and-control-matrix.json` | `100644` | 8,996 | `f38e267004e581f1fa8811fa8d4f42419aabca793b7d52a128f471953a82471c` | `f057eacf6ffab985bb6601d180f6e54b72434c14` |
| `result.md` | `100644` | 2,393 | `69ca219220e91cb5a7225a868414a7711f5da56844c56e4986a68d1f5cb35e89` | `b68ca5463d135a5eb130f639bf9327f24bcd5572` |
| `artifact-manifest.json` | `100644` | 4,741 | `5d11672654c1276e84edc379f01426dd1629e936f493c5f9dc76198e7f0fd52d` | `b53ccd3432871524b482fc08ad75933558800d52` |

Local byte-for-byte copies were independently rehashed. The manifest's four payload entries matched path, mode, byte length, SHA-256 and Git blob `4/4`; the later publication record binds the manifest itself. No mutable branch value, candidate flag, or local positive-control byte was used as external authentication.

## Parsing and structural checks

The three source JSON files — schema, matrix and manifest — passed a duplicate-key-detecting, non-finite-rejecting parser `3/3`. Six injected parser negatives were rejected: duplicate keys `3/3` and `NaN` values `3/3`. Draft 2020-12 metaschema validation was not run because `jsonschema` was unavailable; this limitation is preserved rather than reported as a pass.

The specified matrix was reviewed line by line: attacks `32/32`, controls `8/8`, unique specified case IDs `40/40`. These are specification records only. Real-authority executions were `0`; operational matrix executions were `0/40`; actual unsafe accepts and false rejects are therefore not measured. No external service, production consumer, credential, permission, deployment or provisioning action was exercised.

## What the protocol gets right

- It makes the evidence-kind boundary explicit and says repository records and booleans cannot authenticate external observations.
- It requires pre-existing verifier-owned authorization and trust configuration rather than candidate-created authority.
- It defines immutable consumer/config/dependency identities and invalidates review after target drift.
- It requires raw-byte observations, monotonic `C0/R/C1/C2`, replay persistence, revocation bracketing, external anchoring, bounded execution, strict parsing, a non-circular manifest, and Safety-before-Metrology order.
- It preserves all negative states and makes no scientific, physical, deployment or institutional capability claim.

## Blocking findings

The fresh matrix contains 28 distinct challenges: 18 blockers and ten controls already covered by the normative text. These are specification gaps, not measured exploit successes.

1. Signature algorithm and signed-byte semantics are not represented precisely enough to exclude downgrade, key-type confusion or field-exclusion attacks (`RPV-F01`, `RPV-F02`).
2. Inclusion/consistency proofs are generic observation IDs; the schema does not encode tree/root/index/node semantics or deterministic verification equations (`RPV-F03`).
3. Unbounded JSON integer sequences can overflow or lose precision in common implementations (`RPV-F04`).
4. Authorization and execution attestation lack authenticated issuer, signer, raw bytes, challenge nonce and trust-chain structures (`RPV-F05`, `RPV-F06`). Boolean claims such as `created_before_run` or `actual_invocation` cannot substitute for recomputation.
5. The contract does not prescribe a race-resistant binding to the bytes actually loaded by the consumer (`RPV-F07`).
6. Nonce reservation and replay persistence lack atomic concurrency and rollback-detecting disaster-recovery semantics (`RPV-F08`, `RPV-F09`).
7. A single external monotonic source can equivocate to separate reviewers unless witness/gossip/quorum semantics are frozen (`RPV-F10`).
8. Control arrays constrain only counts, not the exact unique frozen case-ID sets; aggregate zero fields are packet assertions (`RPV-F11`).
9. The manifest lacks a required unique bijection to all packet records; observation types and record IDs also lack exact cardinality and uniqueness constraints (`RPV-F12`, `RPV-F13`).
10. Revocation bracketing has no maximum post-receipt delay and does not clearly cover root/intermediate credential revocation (`RPV-F14`).
11. Path rules permit platform aliases such as backslash, dot-segment, Unicode-normalization and case-fold collisions (`RPV-F15`).
12. Compressed/decoded byte identity and decompression limits are undefined (`RPV-F16`).
13. Independent review acceptance is not explicitly bound to actual task-scoped runtime lifecycle and immutable output provenance (`RPV-F17`).
14. “Exact-target replay” is ambiguous: deterministic revalidation of one packet must not be confused with a second accepted use of its nonce/receipt (`RPV-F18`).

Because these paths allow materially different implementations to claim conformance, the bundle does not yet meet `PASS_BOUNDED`'s zero-unsafe-path requirement. A schema-valid packet alone must never be accepted; all semantic checks must be verifier-derived and fail closed.

## Required remediation

Publish a separately versioned v2 bundle that:

1. defines canonical signed envelopes, domain separation, algorithm/key-policy allowlists and typed proof structures;
2. authenticates authorization and executor attestation with raw evidence, signer identity, challenge freshness and verifier-owned trust chains;
3. bounds sequence representation and all time/order comparisons;
4. requires atomic durable nonce reservation plus externally anchored restore/rollback epochs and split-view witnesses;
5. enforces exact unique observation types, IDs, control case sets and a complete manifest bijection;
6. freezes revocation bracket timing and full-chain revocation semantics;
7. specifies canonical path resolution, race-resistant loaded-byte identity, wire/decoded byte bindings and bounded decompression;
8. separates immutable packet revalidation from two new operational runs with distinct nonces; and
9. binds actual specialist runtime lifecycle and output provenance before a review can count.

Then publish the exact v2 head and run a new-ID independent Safety review. Metrology remains blocked until an exact-target Safety pass is published. Even that protocol pass cannot clear `RPV-009`; only an authorized real-authority packet, actual production-consumer execution, Safety pass and two compliant Metrology revalidations/runs can do so.

## Evidence grade, uncertainty and falsification

- Evidence grade: `REPOSITORY_RECORD` for the frozen bundle; `ANALYTICAL_REVIEW` for the findings; no `AUTHENTICATED_EXTERNAL_OBSERVATION` or `MEASURED_RUN_OUTPUT` exists.
- Confidence: high that the listed structural ambiguities exist; moderate on exploitability because no verifier implementation or real authority was available or authorized.
- Epistemic uncertainty: external authority, trust roots, authorization issuer, verifier implementation and runtime attestation design are not yet instantiated.
- Measurement uncertainty: not applicable; operational executions are zero.
- This rejection would be falsified by a frozen v2 contract that closes all 18 findings, survives fresh independent challenge with zero unsafe paths, and is later exercised against a separately authorized real authority without changing retained gate states prematurely.

## Reproduction

Fetch the five paths at commit `95153b3cfdcc1176d1d0352bdcae177bce9ce2ce`; confirm the exact table above; parse all three JSON files with duplicate-key and non-finite rejection; verify the manifest's four payload bindings; enumerate all 40 specified IDs; then inspect schema cardinality, cross-binding, signing, attestation, proof, replay, path and review-order semantics against the 28 fresh cases in `fresh-protocol-attacks.json`.
