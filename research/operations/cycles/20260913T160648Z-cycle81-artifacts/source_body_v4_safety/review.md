# Independent Safety review — source-body recovery v4

Decision: `REJECT`

Runtime `20260913T160648Z-source-body-v4-safety` reviewed only the immutable repository target `4ab53efeaea3e5885a67bebf891bcf8cc2d93db0`, tree `879370d82338aa4721031e073ea7aa8934bc1fc5`, state blob `22ed0d7add0558e4396252d8b714bda34ab4dbab`, and prefix `research/operations/cycles/20260913T153837Z-cycle80-artifacts/source_body_v4`. GitHub returned the exact commit. The state Git blob and manifest plus eight payload blobs were recomputed: commit/tree/state `3/3`, artifacts `9/9`, byte lengths and listed SHA-256 identities `8/8`.

The published generator, 84-case matrix and receipt reproduce cleanly. Two executions were byte-identical to each other and the published receipt: `84/84` each; retained v3 attacks `48/48` rejected, Cycle79 regressions `24/24` rejected, controls `12/12` accepted as `ACCEPT_RETAIN_UNVERIFIED`, unique controls `12/12`, and blocker map `10/10`. Six descriptor-relative file checks passed: one valid nested-path control, input-symlink rejection, parent-symlink rejection, existing-output preservation, output-symlink target preservation, and pre-read oversize rejection.

That retained result does not survive fresh challenge. The independent 35-case packet set had 4/4 distinct controls accepted with no false reject, but all 31 adversarial contradictions were accepted with no reason code. The evaluator therefore does not enforce the published schema or the protocol's claim that every raw, identity, parser/measurement, rights/time, locator and lifecycle relation is recomputed.

Blocking findings:

1. `C81-SB4-001`: raw HTTP request and DNS bytes are hash-bound but never parsed or joined to structured method, URL, host, qname or answers; empty raw records and non-IP answers also pass (7 unsafe accepts).
2. `C81-SB4-002`: response status is neither typed nor required to equal 200; integer 500 and boolean true pass (2).
3. `C81-SB4-003`: controller identifiers are not typed/non-empty and independence is tuple-local; cross-acquisition and cross-dimension collisions pass (4).
4. `C81-SB4-004`: lifecycle runtime is not joined to controller runtime; empty nonce, negative sequence and boolean sequence pass (4).
5. `C81-SB4-005`: TLS revocation/proxy values, non-empty chain/transcript/trust bytes and TLS-to-rights time relations are not enforced (6).
6. `C81-SB4-006`: capture paths accept Windows absolute form, backslash traversal and NUL components despite the stricter published schema (3).
7. `C81-SB4-007`: a body larger than the declared input/output limits passes packet evaluation when internal lengths and digests agree (1).
8. `C81-SB4-008`: locator claim IDs are untyped/non-empty only in the unenforced schema; duplicate claim IDs across spans and unbounded locator cardinality pass (4).

The strongest alternative explanation is that the CLI's exact equality to its own frozen matrix intentionally makes unlisted packets unreachable. That explains why the declared replay stays green, but it cannot support the broader conformance claim: the packet validator accepts these relations, and there is no separately enforced JSON-Schema or arbitrary-packet boundary. A frozen self-generated matrix is regression evidence, not proof of closed-world safety.

Falsification occurred: multiple raw, status, identity, time, path, limit and locator contradictions passed. Source bodies remain acquired/authenticated `0/4` and `UNAVAILABLE_UNVERIFIED`; no network, external authority, deployment, operational execution or physical action occurred. System Safety, RPV-009, Vishnu, freeze, Mahesh, Phase 1 and capability gates must remain unchanged. Metrology must not start on v4.

Required recovery: source-body v5 should execute the published schema (or remove it as authority), parse and join retained raw HTTP/DNS evidence, type and bind controller/lifecycle/TLS/rights/locator records, enforce cross-platform path and packet resource limits, and add all 31 fresh failures as frozen regressions with distinct controls before a new exact-head Safety review.
