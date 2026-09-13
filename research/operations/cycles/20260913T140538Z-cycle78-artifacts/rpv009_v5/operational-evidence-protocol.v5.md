# RPV-009 operational-evidence protocol v5 — closed synthetic verifier

## Scope and disposition

This is a separately versioned, deployment-free recovery candidate for the exact Cycle 77 RPV-009 v4 Safety rejection. It is a deterministic **synthetic test evaluator only**. It performs zero operational executions and zero external-authority calls. Fixture keys, observations, reviews, proofs, timestamps, and results are not production evidence. Therefore `RPV-009` remains `OPEN_BLOCKING_OPERATIONAL`; system Safety remains `REJECT`; Phase 1 remains `IN_PROGRESS`; Vishnu/freeze remain `REJECTED`; Mahesh remains `DIGITAL_ONLY`; the positive path remains `TEST_DOUBLE_ONLY`.

The frozen inputs are operations commit `2bf2fbdce10acf31e9797b9408b884b97826ea4c`, tree `ac3a67e437f141b78693ff4fe73761b09791f431`, state blob `005d7e777667712ae9835f65c4f18dd6eca36c4b`, and v4 target commit/tree/state `788e05bdda28468fa2b8a62598fb9ffa7b213a7e` / `216857fe4441b5cdd628297078201773ac00f5f8` / `e15f928942890ba8998dab1af5fb84e2d9f2325c`. Exact v4 Safety blobs are bound in the evaluator and matrix.

## Closed case universe

The evaluator owns the entire matrix: 12 materially distinct controls, 23 exact Cycle 77 regressions, and 8 parser negatives. `fixture-matrix.v5.json` must equal the evaluator-generated canonical bytes exactly. The equality binds source SHA-256 and Git blob, frozen provenance, case IDs, groups, operators, expected results, and limits. Empty, incomplete, extended, reordered, duplicate-ID, provenance-altered, limit-altered, undefined-operator, and caller-relabelled matrices are rejected before a case executes. Expectations are evaluator-owned and cannot be supplied independently by a caller.

The controls use twelve distinct branches, nonces, transactions, counters, timestamps, request/output hashes, replay roots, revocation roots, proof hashes, and review test counts. Each remains a complete 25-record packet and exercises the full acceptance path. Diversity is measured as 12/12 unique canonical packet hashes.

## Packet and evidence closure

Every accepted packet has exactly the fixed 25-record ID/kind set, sorted exactly, with a manifest bijection. Every record has a closed wrapper, declared byte length, SHA-256, URL-safe unpadded base64 body, canonical UTF-8/NFC JSON bytes, and an exact kind. Extra, missing, duplicate, non-NFC, unused, contradictory, or kind-substituted records fail closed.

Every signed envelope has exactly `kind`, `key_id`, `payload`, `signature_b64u`, and `signer_id`. The signer and key ID must match a verifier-pinned synthetic key and the Ed25519 signature must verify over domain-separated canonical bytes. The root states `SYNTHETIC_TEST_ONLY` and `production_acceptance=false`; these fields are closed. Fixture keys cannot enter a production path because no production acceptance state exists in the schema or verifier.

The operation joins the exact start and result record digests, source SHA-256, target revision/tree/path/mode/blob/bytes, credential IDs, nonce, transaction, replay records/root, proofs, revalidations, reviews, and supersession state. Runtime evidence binds source, branch, argv digest, runtime-manifest digest, platform label, timestamp, counter, and `external_calls=0`. Start, runtime, and result times are strictly ordered.

Replay contains reserve, consume, and restore transitions with consecutive epochs, digest-shaped chained roots, nonce/transaction binding, and two distinct witness signatures over every transition. Six proof records must exist: restore inclusion, replay consistency, and four revocation non-inclusion proofs. Proof IDs resolve to records and bind roles, roots, subjects, counters, and proof digests. This validates only the synthetic chain; an externally monotonic nonrollback root is still absent.

Revalidation has three closed signed records. Clock revalidation binds evidence digest, trusted-fixture observation time, counter, and target. Revocation revalidation binds the selected chain, statuses, proof IDs, revocation root, counter, and target. Policy revalidation binds the current policy digest, supersession record, counter, and target. The supersession record binds current/prior policy digests and requires no successor.

Safety and Metrology each have separately signed start, result, and publication records. Start/result hashes resolve to exact records. Role, signer/key, decision, target, test count, sequence, and publication content are closed; start < result < publication and Safety publication < Metrology publication.

## Safe bounded I/O

The only executable interface is relative to an explicitly supplied owned directory that must be a non-symlink directory, owned by the effective user, mode `0700`. Basenames are allowlisted; slash traversal is impossible. Inputs use descriptor-relative `O_NOFOLLOW`, must be regular mode-`0644` files, are size-checked with `fstat` before reading, and remain capped while reading. Outputs use a descriptor-relative `O_EXCL|O_NOFOLLOW` temporary regular file, fsync, mode `0644`, and an atomic hard-link commit that refuses any existing destination. Symlink input and output probes are executed. Existing files are never overwritten.

Limits are fixed at 1,048,576 input bytes, 1,048,576 output bytes, 64 packet records, 5 CPU seconds, 10 wall seconds, and zero external calls. The matrix bytes bind these values. The receipt records every case's expected/actual result and exact counts.

## Cycle 77 blocker closure

1. `C77-RPV4-001`: closed canonical matrix equality and eight matrix regressions.
2. `C77-RPV4-002`: exact record set/kinds/wrappers, canonical UTF-8 NFC bodies, closed payloads, no unused records.
3. `C77-RPV4-003`: two verified witness signatures per transition, chained digest roots, six resolving proof records.
4. `C77-RPV4-004`: full clock/revocation/policy evidence and supersession bindings, not counters alone.
5. `C77-RPV4-005`: signer/key pins, immutable start/result digest joins, closed review payloads, strict time and sequence order.
6. `C77-RPV4-006`: twelve distinct complete controls; each executes every acceptance branch.
7. `C77-RPV4-007`: descriptor-relative no-follow reads, pre-read bounds, atomic no-clobber output, input/output symlink probes.
8. `C77-RPV4-008`: synthetic-only domain, closed scope flags, fixture-key pins, no production acceptance state, zero external calls.

`v4-safety-closure-map.json` maps all 8 blockers and all 23 fresh paths one-to-one to exact v5 tests.

## Falsification and next gate

This candidate is falsified for bounded synthetic acceptance if any canonical control rejects, any attack/parser/I/O negative is accepted or returns a result other than the evaluator-owned expectation, any replay is nondeterministic, any output overwrites an existing path, any source/matrix/manifest identity differs, or an undeclared file exists in the artifact set.

Independent Safety must challenge the exact published candidate head. Metrology remains blocked until that review passes. Even a bounded Safety and Metrology pass cannot close `RPV-009` without separately authorized, independently administered external authority, nonrollback service, observed runtime, production consumer, and real source-body evidence.
