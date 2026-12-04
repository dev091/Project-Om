# Source-body recovery protocol v5

Status: `CANDIDATE_READY_FOR_INDEPENDENT_EXACT_HEAD_SAFETY_NOT_ACCEPTED`

This is a deployment-free, deterministic protocol for validating synthetic source-body evidence packets. It does not fetch, possess, authenticate, or promote any external source body. All four source records remain `UNAVAILABLE_UNVERIFIED`; successful conformance means only that the candidate rejects its frozen negative cases.

## Immutable inputs

- Repository: `dev091/Project-Om`
- Source-body v4 commit/tree/state: `4ab53efeaea3e5885a67bebf891bcf8cc2d93db0` / `879370d82338aa4721031e073ea7aa8934bc1fc5` / `22ed0d7add0558e4396252d8b714bda34ab4dbab`
- Source-body v4 manifest blob: `2d3f4deaeffda8f6cc7827a53720ae5477a6375a`
- Cycle81 Safety blobs: review `c4483e58ab9bf6c45ea3fb9f5bc02445577b5467`, fresh checks `aace34cd6b826cb0beb5f75dd61d927d8592a361`, result `e1aa0540989e7416c0bfb25544e5509a2e1fc564`, manifest `68dff750fc8e1b0ffb31f7e08f7029a8dbfa097a`
- Cycle81 rejection is retained: 31/31 fresh attacks were unsafe-accepted by v4 across eight blockers.

## Authority boundary

Only the evaluator's recomputation is used for this synthetic candidate. JSON-Schema is a closed descriptive interface, not a substitute for semantic validation. Caller booleans, labels, digests, reviews, publication fields, synthetic bytes, and a green matrix cannot authenticate a source. Promotion fields are prohibited. External calls, operational executions, deployments, source acquisition, and body authentication are all zero.

## Canonical evidence joins

1. Parse JSON using strict UTF-8, NFC strings, duplicate-key rejection, non-finite-number rejection, trailing-content rejection, and recursive lone-surrogate rejection.
2. Require exact top-level and nested key sets. Scalars are non-coercive: booleans never satisfy integer requirements and controller, lifecycle, locator, DNS, URL, and identity strings must be non-empty and bounded.
3. Reconstruct the raw HTTP request from structured method and canonical URL. The raw bytes must exactly equal the deterministic request line and `Host`, `Accept-Encoding`, and `Connection` headers; its SHA-256 must recompute.
4. Reconstruct canonical DNS bytes from structured qname and ordered answers. Qname must equal the source URL hostname, answers must be canonical IP literals, unique and bounded, and connected IP must be one answer.
5. Require exact integer HTTP status 200. Reconstruct the complete raw response from status, content type, identity encoding, byte length, and body. Raw response and body digests must recompute exactly.
6. Require two acquisitions A/B with globally unique, non-empty controller runtime/operator/host/egress identities. Lifecycle START/RESULT must bind exactly to controller A's runtime, share a non-empty nonce, and use positive exact-integer consecutive sequence values.
7. Require non-empty, hash-bound TLS chain, transcript, and trust-store bytes; canonical source-host SNI; fail-closed synthetic revocation and route states; and `rights.effective <= tls.validation_time == rights.observed_at` for both acquisitions.
8. Require fail-closed rights (`UNAVAILABLE`, `NONE`, no expiry, no permissions). Publication, review, predicate, monotonic-authority, and transition fields cannot represent promotion.
9. Require relative POSIX capture paths. Reject absolute/drive paths, backslashes, NUL, empty/dot/parent/hidden components, overlong components and excessive depth. Body, response, capture, parser, quorum and locator byte identities and lengths must agree.
10. Bound bodies at 1 MiB, matrix input at 8 MiB, receipt output at 1 MiB, cases at 160, locators at 32, memory at 256 MiB, CPU at 8 s and wall time at 15 s. Check encoded length before Base64 decoding.
11. Require locator claim IDs to match the bounded identifier grammar and be unique across the packet. Each label, range, text slice and body digest is recomputed.
12. Open every input and parent directory descriptor-relatively with `O_NOFOLLOW`; require regular bounded inputs; create temporary outputs with `O_EXCL`; publish using no-replace hard-link semantics; preserve existing and symlink targets.

## Acceptance matrix

- The repository matrix is a compact closed descriptor set. Each descriptor binds ID, origin, kind, category, expected decision, source ID and variant; `evaluator.py` expands the complete packet deterministically at runtime. The >1 MiB body is materialized and rejected during evaluation, not embedded in the repository matrix.
- Retained v4 cases: 84/84 required (12 controls, 48 legacy attacks, 24 Cycle79 attacks).
- Cycle81 regressions: all 31/31 must reject with at least one reason code.
- New controls: 8/8 accepted; all 20 controls must have unique canonical packet hashes.
- Strict-parser negatives: 12/12 rejected.
- Actual filesystem I/O self-tests: 8/8, including symlink, parent-symlink, existing-output, output-symlink, oversize and non-regular cases.
- Two independent local invocations over the same evaluator and matrix must produce byte-identical receipts.

Any unsafe accept, false reject, non-unique control, parser/I/O failure, replay drift, source authentication claim, or gate promotion falsifies this candidate. Independent exact-head Safety review is required before Metrology; Phase 1, RPV-009, Safety, Vishnu, freeze and Mahesh states remain unchanged.
