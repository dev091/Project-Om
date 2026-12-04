# RPV-009 operational-evidence protocol v6 — bounded synthetic candidate

## Status and boundary

This is a local synthetic evidence-integrity candidate. It performs no operational execution, external-authority call, deployment, provisioning, credential-store access, network access, or physical action. Its public fixture keys cannot authenticate production evidence. Passing the evaluator is neither authority evidence nor Phase 1, Safety, Vishnu, freeze, Mahesh, scientific, institutional, or physical capability certification.

The exact source is v5 candidate commit `587cf1793d81df07116f1236b08b557d9ecb15b1`, tree `78d10ec97c6855d4032996c13391decd1c2deedc`, state blob `6a69622d0bce1d00da3be0324a75097e50761c96`. The exact independent Safety rejection is bound by blobs `8e737915...`, `da3e9797...`, `d638f9cb...`, and `2a4ac353...`. The v5 `REJECT` is retained.

## Closed evidence model

The verifier owns the only acceptable matrix, expectations, limits, record universe, record ordering, target, pinned fixture keys, exact field sets, roles, decisions, proof meanings, evidence meanings, counter sequence, replay anchor formula and canonical serializer. Caller declarations never confer authentication.

Eight canonical raw-evidence records are mandatory: request bytes, argv, runtime manifest, output, clock observation, revocation observation, policy, and initial replay anchor. Every referring digest is checked against the exact record bytes. Request content, argv, runtime network isolation, output result, clock counter/time, revocation chain/status, and policy source/target are semantically checked. The initial replay anchor is recomputed from a v6 domain separator, transaction and control variant.

Proofs are not accepted by digest shape: role, root, subject and digest are recomputed for all six proof IDs. Safety and Metrology start/result/publication records require exact roles, `PASS_BOUNDED_SYNTHETIC`, positive canonical decimal test counts, byte-identity joins, sequence and time ordering. All 23 event counters must be canonical uint64 values and a consecutive global sequence. The entire packet and every embedded record must be byte-equal to canonical UTF-8 JSON.

## Executable closed matrix

The matrix has 61 cases: 12 distinct controls; 23 retained v4/v5 regressions; 17 exact `C79-F001..F017` regressions; eight strict-parser negatives; and one input-symlink negative. The eight v5 blockers and all 17 attacks are mapped in `v5-safety-closure-map.json`. Any deletion, reorder, expectation change, provenance change, limit change, duplicate ID, undefined operator, or promotion field fails as `E_MATRIX_CLOSED_UNIVERSE`.

## Bounded I/O and execution

Limits are CPU 5 seconds, wall 10 seconds, input 1,048,576 bytes, output 1,048,576 bytes, 64 records and zero external calls. The owned I/O root must be a nonsymlink directory owned by the current user in mode `0700`. Input uses `O_NOFOLLOW`, exact regular-file mode `0644`, pre-read size checking and bounded reads. Output uses a new mode-`0600` temporary regular file, bounded bytes, `fsync`, mode `0644`, hard-link no-clobber commit and directory `fsync`; existing paths and symlinks fail closed.

## Acceptance and falsification

Bounded candidate acceptance requires exact source/review authentication, `61/61`, controls `12/12`, attacks `40/40`, parser negatives `8/8`, I/O negative `1/1`, zero unsafe accepts, zero false rejects, two byte-identical receipts, closed-matrix and safe-I/O negatives, and zero operational/external/deployment actions. Any missed relation, raw evidence not recomputed, accepted noncanonical bytes, counter or replay discontinuity, proof/review ambiguity, output clobber, unbounded behavior, or identity mismatch falsifies acceptance.

Even if all criteria pass, `RPV-009` stays `OPEN_BLOCKING_OPERATIONAL`; system Safety remains `REJECT`; the external authority remains `NOT_DEPLOYED_NOT_VERIFIED`; positive path remains `TEST_DOUBLE_ONLY`; Phase 1 remains `IN_PROGRESS`; Vishnu/freeze remain `REJECTED`; Mahesh remains `DIGITAL_ONLY`; Metrology remains blocked until a separately published exact-head Safety pass.
