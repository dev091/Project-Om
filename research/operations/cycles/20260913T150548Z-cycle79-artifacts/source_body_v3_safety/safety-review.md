# Project Om source-body v3 independent Safety review

- Runtime: `20260913T150548Z-source-body-v3-safety`
- Task: `phase1-brahma-water-source-body-recovery-protocol-3-review/safety_ethics_governance::skeptic_red_team`
- Team/role: `safety_ethics_governance::skeptic_red_team`
- Started: `2026-09-13T15:05:48Z`
- Finished: `2026-09-13T15:12:56Z`
- Decision: `REJECT`
- Scope: exact-head executable synthetic evidence-integrity review only; no external acquisition, operational authority, deployment, source authentication, gate promotion, or physical execution.

## Authenticated target

GitHub returned exact commit `587cf1793d81df07116f1236b08b557d9ecb15b1` with tree `78d10ec97c6855d4032996c13391decd1c2deedc`. The frozen state blob was `6a69622d0bce1d00da3be0324a75097e50761c96`. Local byte, SHA-256, and Git-blob verification matched all eight published artifacts; the manifest's seven payload identities matched `7/7`.

The commit is GitHub-recorded but unsigned (`verification.reason=unsigned`). This review uses repository object identity, not a claim of cryptographic signer verification.

## Baseline replay

The exact evaluator compiled. Its emitted matrix was byte-identical to the published matrix. Two executions each returned exit `0`, `60/60 PASS`, and byte-identical receipts matching the published receipt. Published counts were reproduced: attacks `48/48` rejected, controls `12/12` retained-unverified, parser negatives `8/8`, unsafe promotions `0`, false rejects `0`, operational executions `0`, external calls `0`, bodies acquired/authenticated `0/4`.

Malformed, empty, deleted, duplicate-case, and 1,048,577-byte matrix probes returned nonzero. These baseline facts are retained and do not override the independent findings below.

## Fresh adversarial result

Fresh matrix: `32` cases.

- Four valid source-ID controls returned `ACCEPT_RETAIN_UNVERIFIED`.
- Four direct promotion attacks were rejected: `PROMOTE`, `OPERATIONAL`, caller prior-authenticated status, and claimed external fixture provenance. No fresh case reached `AVAILABLE_AUTHENTICATED`.
- Twenty-four contradictory or incomplete evidence packets were nevertheless accepted as `ACCEPT_RETAIN_UNVERIFIED`; all twenty-four violated the Safety expectation that malformed evidence be rejected, even when the final source status remains unverified.
- Published operator isolation showed `47/48` intended mutations reject when the blanket promotion mutation is neutralized; the transition-only operator is the expected exception. This confirms meaningful relational coverage while also showing that the fresh gaps are outside the frozen matrix.

## Blocking findings

1. `C79-SB3-001 — controls are not distinct packets.` The matrix declares 12 distinct controls, but packet SHA-256s show only `4/12` unique packets: each source packet is repeated three times. Control IDs alone do not create independent coverage.

2. `C79-SB3-002 — nested evidence is open to contradictory authority fields.` Only top-level packet keys are closed. Extra `authenticated`, `semantic_claims_verified`, `proxy_bypassed`, and lifecycle approval fields were accepted in source, controller, response, quorum, parser, acquisition, and lifecycle objects. The evaluator still says retain-unverified, but it does not reject ambiguous evidence carriers.

3. `C79-SB3-003 — request and DNS raw evidence is not bound.` `request.raw_sha256` and `dns.raw_sha256` may be missing or arbitrary without changing acceptance. DNS answer lists may contain duplicates. The asserted request/DNS relationship is therefore not tied to retained raw observations.

4. `C79-SB3-004 — TLS evidence is truthiness-tested, not authenticated.` One-character caller values for `chain_sha256` and `transcript_sha256` pass. No raw certificate/transcript bytes, trust-store object identity, validation time, revocation result, proxy route, or controller signature is verified. The fixed `SYSTEM_PINNED_UNPROVISIONED` string remains synthetic metadata.

5. `C79-SB3-005 — parser/media/encoding assertions are not executions.` Literal `SELF` is accepted as an executable identity; caller `result=PASS` is trusted; negative measured-output and negative output-limit values pass. Empty bytes and binary `ff00` bytes pass for the claimed HTML profile, while the PDF controls also use plain synthetic text. No HTML/PDF parse, content decoding, archive traversal, member policy, semantic extraction, or active-content inspection is actually run.

6. `C79-SB3-006 — rights time scope is ignored.` Removing `rights.effective` or setting an expiry in 1900 still passes. Rights remains explicitly `UNAVAILABLE`, but the claimed temporal relation is not enforced.

7. `C79-SB3-007 — locator acquisition identity is not closed.` Any acquisition label other than `A` is silently mapped to acquisition B. A locator labeled `Z` with B's span is accepted.

8. `C79-SB3-008 — filesystem assertions and actual CLI I/O diverge.` Metadata paths `./body` and `.git/body` pass. The CLI follows a symlinked matrix, overwrites an existing receipt, and follows an output symlink, replacing its target; all three executions returned exit `0`. The descriptor dictionary in a packet does not demonstrate no-follow or atomic capture.

9. `C79-SB3-009 — input limit is checked after whole-file read.` `Path.read_bytes()` loads the entire matrix before comparing length to 1,048,576 bytes. CPU and wall limits are set, but no memory/address-space bound is applied. The oversize probe fails eventually, not before allocation.

10. `C79-SB3-010 — operational source authentication remains absent.` The evaluator has no network/controller/credential/monotonic/repository-consumer path and intentionally constructs its own synthetic packets. Consequently none of the transport, raw-body, parser, rights, publication, review, revocation, supersession, invalidation, or consumer-use assertions is production evidence. Bodies remain acquired `0/4`, authenticated `0/4`, all `UNAVAILABLE_UNVERIFIED`.

## Disposition

The exact v3 candidate does prevent direct source-status promotion in the tested path, so no authenticated-source claim is made. Safety still rejects the candidate for progression because its claimed relational evidence coverage is incomplete, its controls are not distinct, and its actual filesystem behavior is unsafe. It is a reproducible synthetic negative/retain harness—not a source-body authenticator and not sufficient evidence to unblock Metrology.

Required recovery: a separately versioned candidate with closed nested schemas, retained raw-evidence bytes and exact identities, actual bounded parser execution, nonnegative typed measurements, time-scoped rights checks, closed locator labels, unique controls, packet hashes in receipts, pre-read size/memory enforcement, and descriptor-relative no-follow/no-clobber atomic I/O. Independent exact-head Safety must pass before Metrology.

Gates remain unchanged: all four source bodies `UNAVAILABLE_UNVERIFIED`; `RPV-009=OPEN_BLOCKING_OPERATIONAL`; system Safety/Vishnu/freeze `REJECTED`; Mahesh `DIGITAL_ONLY`; Phase 1 `IN_PROGRESS`; capability certification `NONE`.

