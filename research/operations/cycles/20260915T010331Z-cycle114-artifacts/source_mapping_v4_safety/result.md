# Cycle 114 independent Safety review — mapping v4

## Verdict

`REJECT_EXACT_CANDIDATE_AUTHENTICATED_BUT_PUBLIC_GIT_BLOB_RAW_BOUNDARY_UNTYPED`

The review authenticated immutable PR #43 head `f54852a122b43c4d3f50c3d2bb303761a9e69899`, tree `14ce95719408566618fb2739fe6620c3700b60f5`, payload parent/tree, candidate manifest blob and all 23 payload identities. The independently reconstructed 4,745-byte sorted preimage produces root `6ebb0e72b41c436a1f535702bb1fb44a22627f3218658538f8a90fd8c0402bca`, exactly matching the declaration.

## Execution evidence

- Focused mapping suite: 93/93 ×2 PASS (18 unittest methods per run).
- Cycle 111 retained matrix: 17/17 ×2 PASS.
- Cycle 112 frozen Safety matrix: 217/217 ×2 PASS.
- Cycle 113 frozen Safety matrix: 295/295 ×2 PASS.
- Candidate pre-hash probe: 8/8 PASS, no wrong-type SHA-256 calls.
- Repository gate: 59/59 ×2 PASS after reusing an existing supported dependency environment. Earlier missing-`fastapi` failures and a misconfigured recovery invocation are retained in `supplied-replay.json`.
- Fresh independent holdout: 252 cases ×2. Receipts are byte-identical SHA-256 `5023b0672cb799482d424921a1c58c90acd758328356308aadca2ffd7f98a691`.

Fresh results per run: 3 unsafe accepts, 7 untyped errors, 0 false rejects, 10 mismatches, 3 wrong-type hash invocations and FD delta 0. The other 242 cases, including the exact manifest, eligible-set mutations, JSON ambiguity/resource bounds, identity, mapping/bijection, source/body/rights bindings and gate escalation controls, matched expected outcomes.

## Finding C114-SAF-001 — HIGH

The public repository-identity helper `git_blob_sha1(raw)` has no exact built-in-`bytes` guard. It accepts `bytearray`, `memoryview` and a `bytes` subclass, invokes SHA-1, and returns an identity. Seven ordinary wrong types instead escape as raw `TypeError`. This violates the required reject-before-length/hash/parser boundary even though `validate_mapping` itself correctly prechecks its four raw inputs.

Falsification requires an exact `type(raw) is bytes` check at the first line of `git_blob_sha1`, before `len`, concatenation or SHA-1. The frozen 252-case holdout must then run twice with zero unsafe accepts, untyped errors, false rejects, wrong-type hash invocations, outcome drift and FD drift.

## Gate state

This is mapping-only software evidence. Institutional mappings, publisher-authenticated first and independent second acquisitions, and authenticated source bodies remain 0/4. Raw body publication and gate promotions remain zero. Phase 1 remains `IN_PROGRESS`; Metrology is blocked pending a separately versioned remediation and new exact-head independent Safety review.
