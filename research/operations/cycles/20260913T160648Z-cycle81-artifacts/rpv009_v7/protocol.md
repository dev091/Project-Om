# RPV-009 operational-evidence protocol v7 — bounded synthetic candidate

## Scope and status

This candidate is an offline deterministic integrity test. It performs no operational authority execution, external call, deployment, provisioning, credential-store access, network access, or physical action. Fixture keys and generated packets are test doubles. A passing replay cannot close `RPV-009` or certify Safety, Vishnu, Mahesh, Phase 1, scientific capability, institutional capability, or physical capability.

The immutable source is v6 commit `f5ae765a5edaeeaec10c274b38750e58f86e2453`, tree `749fb3d109fce464885666d9192377e43799a528`, state blob `ba6928977becd5f1b0679e3d875200a27324ed8b`. The independent Cycle80 rejection is bound by review `d32e47a87c680792a6ee0e21c843f875e4fbb063`, fresh checks `e0c81e5267d73c42cae30e51f68e9c43b189ca9b`, result `0ef852ab662e295db8422a3cced2d50394bd0fa6`, and manifest `cdffef3c8fa158ad2c7c2c15ab3370b15a86eccd`. That rejection remains authoritative.

## Verifier-owned closed model

The evaluator owns the exact target, 12 allowed variants, packet/record field sets, record ordering, kinds, canonical UTF-8 JSON, source digest, fixture identities, counters, nonce derivation, transaction identity, clock schedule, credential window, initial replay epoch/root, every replay transition root, policy identity, prior-policy digest, revocation semantics, review roles, exact review counts, review times, dependency ordering, matrix, expectations, and limits. Caller-consistent re-signing does not create authority.

For each variant, runtime evidence must equal exactly `{mount:SYNTHETIC, network:NONE, sandbox:BOUNDED_LOCAL, variant}`. Output evidence must equal exactly `{exit_code:0, outcome:SYNTHETIC_OK, variant}`. Revocation evidence is a closed tuple with exact serials, `revoked:false`, two `GOOD` statuses, and matching variant. Request, runtime, output, revocation, policy, and replay records are joined by recomputed canonical-byte digests.

The counter base is `1000 + 100*variant`, not caller-selected. The nonce and transaction are derived from the variant. The initial epoch equals the fixed counter base; initial and transition roots are recomputed from v7 domain-separated formulas. Credential bounds are exactly base−10 through base+100. The clock and all operation/review timestamps equal the fixed fixture schedule. Safety review occurs after the operation; Metrology starts only after Safety publication. Review roles, decisions, sequence, target, joins, and exact per-variant counts are closed.

## Closed test universe

The matrix contains 84 cases: 12 distinct valid controls; 59 attacks (40 retained v4/v5/v6 regressions plus the 19 Cycle80 unsafe accepts); eight strict-parser negatives; and five I/O negatives. The eight Cycle80 blockers and all 19 unsafe accepts are mapped in `closure-map.json`. Any matrix deletion, reorder, changed expectation, changed provenance/limits, duplicate identity, undefined operator, or promotion field fails closed.

## Bounded I/O

Limits are CPU 5 seconds, wall 10 seconds, input 1,048,576 bytes, output 1,048,576 bytes, 64 records, and zero external calls. The I/O root must be a nonsymlink directory owned by the current user in mode `0700`. Reads use `O_NOFOLLOW`, require a mode-`0644` regular file, check size before reading, and cap bytes. Writes use a new mode-`0600` temporary regular file, bounded writes, `fsync`, mode `0644`, hard-link no-clobber commit, and directory `fsync`. Existing outputs, symlinks, path traversal, and oversize inputs fail closed; symlink targets and existing outputs remain unchanged.

## Acceptance and falsification

Candidate readiness requires two byte-identical clean replays, `84/84` outcomes, controls `12/12`, attacks `59/59`, Cycle80 regressions `19/19`, parser negatives `8/8`, I/O negatives `5/5`, zero unsafe accepts, zero false rejects, and zero operational/external/deployment/provisioning actions. Any accepted malformed packet, noncanonical bytes, unowned anchor, inconsistent join, output clobber, unbounded behavior, or source/review identity mismatch falsifies readiness.

Even after bounded success, `RPV-009` remains `OPEN_BLOCKING_OPERATIONAL`; external authority stays `NOT_DEPLOYED_NOT_VERIFIED`; positive path stays `TEST_DOUBLE_ONLY`; system Safety/Vishnu/freeze remain `REJECTED`; Mahesh remains `DIGITAL_ONLY`; Phase 1 remains `IN_PROGRESS`; Metrology remains blocked pending an independent exact-head Safety pass.
