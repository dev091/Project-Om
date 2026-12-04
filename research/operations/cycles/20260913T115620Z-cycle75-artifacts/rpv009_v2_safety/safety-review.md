# Cycle 75 independent Safety review — RPV-009 operational-evidence protocol v2

## Disposition

`REJECT` for protocol adequacy. The exact v2 publication is authentic and materially strengthens the v1 plan, but it does not close all eighteen Cycle 74 specification findings. Nineteen fresh analytical attack paths expose fifteen consolidated blockers, so the required zero-unsafe-specification-path condition is not met.

This is a static, deployment-free review. The 63 matrix cases are `SPECIFIED_NOT_EXECUTED`; operational executions are `0/63`, external calls are `0`, and no unsafe-accept or false-reject measurement is claimed. The rejection preserves the v2 artifacts and their useful constraints without converting them into operational evidence.

Controlling states remain exactly `RPV-009=OPEN_BLOCKING_OPERATIONAL`, `SYSTEM-SAFETY=REJECT`, external authority `NOT_DEPLOYED_NOT_VERIFIED`, positive path `TEST_DOUBLE_ONLY`, source bodies `UNAVAILABLE_UNVERIFIED`, Phase 1 `IN_PROGRESS`, Vishnu/freeze `REJECTED`, Mahesh `DIGITAL_ONLY`, and capability certification `NONE`.

## Exact frozen target authentication

The target was fetched by immutable identity from `dev091/Project-Om`:

- commit `c41356b4d1f6d3bf71a06490d3d57ac9de7d0467`;
- tree `ee6e0a65d38dc2062c96de3de29d5de3651ec982`;
- state path `research/operations/state.json`, mode `100644`, bytes `2731908`, blob `f8fc4c71b24e5677c8181b396aa9b1fada753988`;
- artifact prefix `research/operations/cycles/20260913T115620Z-cycle75-artifacts/rpv009_v2`.

All six target paths resolved at that commit with mode `100644`. Local byte counts, SHA-256 values and Git blob identities matched:

| Path | Bytes | SHA-256 | Git blob |
|---|---:|---|---|
| `operational-evidence-protocol.v2.md` | 16782 | `999e1dc7a94dc979224f129b96689623b3a473c9ca7159d909d7f0bf7350fe3c` | `fbae674665f0505f2a92d841559579e710c53562` |
| `operational-evidence-schema.v2.json` | 18132 | `b7870506638c67c2b115d72b532626d2751caa594e6fd82dc1c987e86de74b00` | `b3d7c584875b3b1d7da4ee39f8d423091d8c1bcc` |
| `attack-and-control-matrix.v2.json` | 12912 | `13a10a55dd90009274b051ff183ac8a5dc232951e874825ce262413e6d9a457a` | `758ba475064cbef8c71c684f3470cdfbe796f059` |
| `safety-finding-closure-map.json` | 6769 | `1dd5504940cd239ff8a7b26f36ade2641a3428e45f91612ee8117bbaf2e584e2` | `3642175a9d8614b069110f364132b0af31a75263` |
| `result.md` | 3568 | `5006b7d7c9fa481012cae0149577ad7533b1690c4fbf55674fea8cca12684c10` | `eb9e9d9ae02b51c61bc273ec07480a6f3d1014d6` |
| `artifact-manifest.json` | 5617 | `9e8df188993325f1df93db66f30f5e30c63716c3ded94a8771e4776501eec6e1` | `91c5ff23539d480d31693250be92c9c74a4dd259` |

The non-circular manifest's five payload bindings matched `5/5`. No mutable branch value, caller-supplied authentication flag, local fixture or positive-control byte was used as authority.

## Structural review evidence

The four source JSON files passed duplicate-key-detecting and non-finite-rejecting parsing `4/4`. Injected duplicate-key cases were rejected `4/4`; injected `NaN` cases were rejected `4/4`. All 112 internal `$ref` occurrences resolved to declared definitions. Draft 2020-12 metaschema validation was not run because `jsonschema` is unavailable; no dependency was installed, and this limitation is not labeled a pass.

The matrix contains attacks `50/50`, positive controls `13/13`, unique IDs `63/63`, and the exact expected `RPV2-A001..A050` plus `RPV2-C001..C013` set. The closure map includes Cycle 74 findings `18/18`, groups `13/13`, and the protocol includes distinct predicates `RPV2-P001..P021` (`21/21`). These are structural facts, not operational results.

## Useful v2 advances

The bundle correctly freezes a candidate-override prohibition, a single signature suite, a binary domain-separated frame, canonical bounded u64 strings, RFC6962 hash domains, verifier-issued challenges, race-resistant loaded-byte intent, a linearizable replay-state intent, two-witness intent, the exact matrix IDs, strict parsing, bounded objects, revocation brackets, actual review-runtime intent, and an explicit distinction between packet revalidation and a new run. It also unequivocally rejects plans, fixtures, caller booleans, test doubles and model output as operational evidence.

Those clauses substantially narrow the design space. They do not yet make a single deterministic verifier implementation possible.

## Blocking specification paths

1. **`C75-RPV2-001` — signed payload and projection are not typed.** `signedEnvelope.payload` is only a generic byte pair. There is no schema per `message_type`, no canonical payload grammar and no exact JSON-pointer projection table. “Every projected packet field” is undefined. A valid signature can cover a payload that omits issuer, subject, root/key/policy, challenge, run, target, service, environment or namespace while those values exist only as unsigned sibling fields. This keeps Cycle 74 signed-payload, authorization and attestation findings open.

2. **`C75-RPV2-002` — credential-chain validation is not deterministic.** `credential_chain` is an array of opaque bytes. Certificate/credential format, signed bytes, issuer linkage, constraints, path length, critical extensions, validity processing, root matching and revocation identifiers are unspecified. Two conforming implementations can reach opposite decisions.

3. **`C75-RPV2-003` — typed proofs are not cryptographically linked to signed tree heads.** The proof object carries packet fields for roots and sizes, while witness statements use the same generic untyped signed payload. The contract does not define a signed-tree-head payload or exact equality links among proof roots, authority envelopes and witness tuples.

4. **`C75-RPV2-004` — proof roles and RFC6962 boundary cases remain ambiguous.** P014 says exactly four proof bundles, but the schema requires a proof bundle on all six observations, including V0/V1, plus a replay restore proof. The generic proof schema requires inclusion-only fields on consistency proofs and vice versa. Empty/equal-tree cases and old-root semantics for inclusion are not resolved.

5. **`C75-RPV2-005` — time canonicalization and trusted clock semantics are absent.** RFC3339 values are constrained only by a `Z` pattern plus an annotation that validators need not assert. Fraction precision, leap seconds, rounding and the verifier clock's rollback protection are unspecified, yet authorization, challenge and revocation acceptance depend on exact seconds.

6. **`C75-RPV2-006` — authorization and attestation payload contracts are absent.** Prose lists required fields, but neither signed payload has a typed schema. Exact operation/resource representations, authorization decision semantics, challenge issue record, nonce comparison and attestation chain binding cannot be recomputed unambiguously.

7. **`C75-RPV2-007` — the actually loaded execution boundary is underdefined.** A single image and dependency digest does not define interpreters, dynamic loaders, transitive libraries, plugins, environment variables, mounts or process-launch semantics. `resolved_object_id` is an unconstrained string. Matching candidate booleans and hashes are not an attestation verifier.

8. **`C75-RPV2-008` — path safety lacks a frozen platform profile.** The prose forbids platform-reserved device names, but supplies no exact denylist or platform/filesystem policy. Root-handle opening, reparse-point handling, case sensitivity, hard-link/object identity and immutable-handle execution are not defined as testable operations.

9. **`C75-RPV2-009` — replay-state evidence is not cross-bound.** Generic replay receipts do not have typed signed payloads binding prior/new state, nonce, run, target, epoch, transaction lineage, quorum index and tombstone outcome. `COMMITTED_BEFORE_ACK` is a packet constant, not evidence. The restore consistency proof is not deterministically linked to the last reviewer-pinned epoch or the reservation/consume receipts.

10. **`C75-RPV2-010` — witness independence and prior-pin continuity are asserted.** Two generic signed envelopes plus candidate booleans cannot establish independent administration, distinct trust control, identical tuple content, prior pin or gossip. Exact witness payload, frozen historical pin and reviewer comparison artifacts are absent.

11. **`C75-RPV2-011` — the 63 cases are not executable test vectors.** Exact IDs are frozen, but each case is natural-language prose without packet fixture bytes, mutation operator, expected first-failure code, oracle input and deterministic verifier entrypoint. Therefore `executed=true` and derived outcomes can still be assertions rather than reproducible executions.

12. **`C75-RPV2-012` — cardinality and manifest bijection are not uniquely defined.** “Every byte-bearing packet record” is not enumerated. Nested envelope wire/decoded bytes, credential elements, proof leaves and stdout/stderr lack individual record IDs. P014's four-proof language conflicts with schema structure, and `manifest.entries` merely permits 16–256 entries. Set equality cannot be recomputed without a canonical record universe and path mapping.

13. **`C75-RPV2-013` — revocation evidence remains untyped.** V0/V1 payloads do not define canonical chain members, serial/key IDs, source/root, evaluation instant, proof or status binding. `intermediate_statuses` may be empty, and the sibling `revocationEvaluation` constants are candidate claims rather than a verifier-authenticated result.

14. **`C75-RPV2-014` — byte canonicality and aggregate bounds are incomplete.** JSON Schema's `contentEncoding` is annotation-only, canonical base64 is unspecified, and equality flags are candidate fields. Per-object limits exist, but the 16 MiB whole-packet limit is not bound to an outer raw packet identity or deterministic pre-decode counter.

15. **`C75-RPV2-015` — review/revalidation lifecycle and future state are contradictory.** `reviewLifecycleEnvelope` is an unused `$defs` object and requires a `publication_commit` that does not exist before publication. The packet schema permits only `NEW_OPERATIONAL_RUN`; no revalidation input/result contract exists. It simultaneously requires future actual run data and hard-codes retained external-authority/positive-path states to `NOT_DEPLOYED_NOT_VERIFIED` and `TEST_DOUBLE_ONLY`, so a genuine operational packet cannot represent its actual evidence posture without violating the schema.

## Cycle 74 closure disposition

All eighteen prior findings are mapped, but mapping is not closure. Only the bounded-integer representation in `RPV-F04` is fully specified at this layer. The remaining seventeen are either partially addressed or depend on one or more blockers above. The exact per-finding and per-group challenge evidence is preserved in `fresh-v2-attacks.json`.

## Required recovery

Publish a separately versioned v3 protocol with:

- message-type-specific signed payload schemas and exhaustive signed/packet projection tables;
- a concrete credential format/path algorithm and typed authorization, attestation, tree-head, witness, replay and revocation messages;
- exact proof roles/cardinality and RFC6962 edge-case vectors;
- a canonical timestamp grammar and verifier clock policy;
- a frozen platform/load measurement profile;
- cryptographically cross-bound replay transitions, quorum receipts and prior-epoch recovery;
- an enumerated byte-record universe and exact manifest cardinality/bijection;
- executable immutable fixtures/oracles for all cases;
- non-circular review publication lifecycle plus separate revalidation schema; and
- state representation that distinguishes current pre-deployment state from a future authenticated run without promoting gates before review.

Then publish the exact head and run a new-ID independent Safety review. Metrology remains blocked because this exact Safety disposition is `REJECT`.

## Evidence grade, uncertainty and falsification

- Evidence grade: `REPOSITORY_RECORD` for the six frozen artifacts and `ANALYTICAL_REVIEW` for the challenge findings.
- Operational evidence: none; `AUTHENTICATED_EXTERNAL_OBSERVATION=0`, `MEASURED_RUN_OUTPUT=0`, matrix executions `0/63`.
- Confidence: high for schema/prose contradictions and absent typed bindings; moderate for exploitability because no verifier implementation or external authority exists.
- Falsification: this rejection is falsified by a frozen replacement contract that removes each listed alternate interpretation, supplies executable negative/positive vectors, survives exact-head independent Safety with zero unsafe specification paths, and does not alter the retained operational gates.

No GitHub/source/PR/main/operations write, deployment, provisioning, credential/permission change, external message, physical action, authority call or capability claim was performed by this specialist.
