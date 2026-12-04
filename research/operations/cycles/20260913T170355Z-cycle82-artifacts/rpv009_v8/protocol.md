# RPV-009 operational-evidence protocol v8 — bounded synthetic recovery

## Scope and immutable source

This artifact is an offline deterministic integrity test only. It performs no operational authority execution, external call, network access, deployment, provisioning, credential-store access, physical action, or source-body authentication. Fixture HMAC keys and packets are test doubles and cannot establish production authority.

The exact v7 source is commit `89a08b3080effce22d529c44d7cb5d240890637a`, state blob `7d2f300ed30251dd7d8851ec4cd9341c558c8802`, artifact prefix `research/operations/cycles/20260913T160648Z-cycle81-artifacts/rpv009_v7`, and manifest blob `a01062c97979bd923bc75b409b67f823f5cc9701`. The Cycle81 Safety rejection remains authoritative and is bound by review/fresh/result/manifest blobs `ca7a4ed883a23e952121ff7b85eecebd9bfdcebd` / `d1f2ed6c295e36ee11bdaa2e3a7cdd72682e187f` / `c06a8394995fb37155126a78f6d3902190c14fda` / `89f8e4257e9f19d7eb8d3a9aa7b98cf78f175f30`.

## Falsifiable hypothesis

Within the closed synthetic universe, the v8 verifier rejects every retained v7 negative and all nine Cycle81 unsafe-accept regressions, accepts distinct valid controls, preserves canonical output across two clean replays, and fails closed on malformed JSON and unsafe filesystem states. This does not imply operational readiness.

## Verifier-owned exact model

The evaluator owns the exact target, 16 valid variants, 33 ordered record identities and kinds, closed packet and record fields, canonical UTF-8 JSON, request/runtime/result/revocation/review joins, fixed counter schedule, replay epochs and roots, nonce and transaction derivation, policy/clock/credential state, signer roles, review ordering, case matrix, expectations, and limits. Caller-consistent re-signing cannot change those values.

Every equality-sensitive scalar is validated by exact JSON type before value comparison. `type(x) is int` is required where an integer is expected, explicitly excluding Python booleans and floats; `type(x) is bool` is required for booleans. Canonical-byte equality is used for closed objects, so `false`, `0`, and `0.0` remain distinct. The strict parser recursively rejects UTF-8 errors, duplicate keys, nonfinite numbers, non-NFC strings, and all lone surrogate code points before semantic use.

Request identity and target bind to the operation start; runtime binds argv and runtime-manifest evidence; result binds operation, runtime, and output; revocation binds exact serial order, statuses, boolean state, and variant; review start/result/publication records bind target, counts, decision, time, dependency, and sequence. Counter, replay, policy, clock, credential, nonce, and transaction values are recomputed from the verifier-owned variant.

## Closed case universe and measurements

The matrix has 98 cases: 84 retained v7 cases, consisting of 12 controls, 59 attacks, eight parser negatives, and five I/O negatives; plus four distinct v8 controls, eight packet regressions for Cycle81 scalar-type findings, one escaped-lone-surrogate parser regression, and one independent symlink-root I/O negative. This yields 16 controls, 67 attacks, nine parser negatives, and six I/O negatives. All five Cycle81 blocker families and all nine unsafe accepts are mapped in `closure-map.json`.

## Bounded I/O

Limits are CPU 5 seconds, wall 10 seconds, input 1,048,576 bytes, output 1,048,576 bytes, 64 records, and zero external calls. The I/O root must be a current-user-owned, mode-`0700`, non-symlink directory. Input uses `O_NOFOLLOW`, requires a mode-`0644` regular file, and is size-capped before and during read. Output uses a new mode-`0600` temporary regular file, bounded writes, `fsync`, mode `0644`, hard-link no-clobber commit, and directory `fsync`. Traversal, absolute names, input symlinks, output collisions, oversize inputs, and symlink roots fail closed; existing sentinels remain unchanged.

## Evidence classification and uncertainty

- Demonstrated in this artifact: deterministic behavior of the local synthetic evaluator on the fixed matrix.
- Not demonstrated: external authority availability, authenticated operational execution, non-rollback production state, real credentials, deployed service behavior, source-body authentication, scientific capability, or physical capability.
- Epistemic uncertainty: independent Safety may find cases outside the closed matrix.
- Measurement uncertainty: none claimed beyond exact byte/count comparison; this is software test output, not physical measurement.
- Alternative hypothesis: a fresh adversarial input can bypass an untested parser/type/join/I/O edge even though all fixed cases pass.

## Acceptance and falsification

Candidate acceptance requires byte-identical clean replays, `98/98` outcomes, retained v7 `84/84`, Cycle81 regressions `9/9`, controls `16/16`, attacks `67/67`, parser negatives `9/9`, I/O negatives `6/6`, zero unsafe accepts, zero false rejects, and zero operational/external/deployment/provisioning actions. Any accepted malformed scalar, lone surrogate, unowned anchor, broken join, noncanonical bytes, output clobber, or source identity mismatch falsifies the candidate.

Even after bounded success, `RPV-009` remains `OPEN_BLOCKING_OPERATIONAL`; external authority stays `NOT_DEPLOYED_NOT_VERIFIED`; positive path stays `TEST_DOUBLE_ONLY`; Phase 1 stays `IN_PROGRESS`; system Safety/Vishnu/freeze stay `REJECTED`; Mahesh stays `DIGITAL_ONLY`; Metrology remains blocked pending a new independent exact-head Safety pass; capability certification remains `NONE`.
