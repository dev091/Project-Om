# Source-body recovery protocol v3 — specialist result

- Runtime: `20260913T140538Z-source-body-v3`
- Team/role: `epistemology_frontier::literature_reviewer`
- Decision: `PASS_BOUNDED_SYNTHETIC_EVALUATOR_PENDING_INDEPENDENT_SAFETY`
- Scope: deployment-free protocol/evaluator recovery; no external acquisition or authentication

## Input authentication

The assigned Cycle 76 v2 candidate was authenticated locally against its exact published Git blobs: protocol `a3fe2629d850966631069ab2b9a9398c311eac5f`, schema `bdd494fbff910cc4b34d83e725c3e0ac27122087`, matrix `f68f67bdbba3cd4a701769f87489c14cff1bbf81`, closure map `541cb9d69086346d01d26b125605eb67ea3a6d8d`, result `2042f98b0d7d663d03fc48d2fc98f2a02861b5f2`, and manifest `cb5ce4ce5e452b440e7b861cd868ff96b037af1c` — 6/6 match.

The assigned Cycle 77 Safety artifacts also match 4/4: review `e126742c6172b6c773d1d62943029429decb818a`, attacks `9592a3b288b6b11c7696f84a014a9fb47f09c196`, result `ce732da719d131b47dff167cc8aecae1da35546f`, manifest `e552ccd6aec68a813ffca2acd183e7349134586d`.

Target publication authority supplied by the parent: operations commit/tree/state blob `2bf2fbdce10acf31e9797b9408b884b97826ea4c` / `ac3a67e437f141b78693ff4fe73761b09791f431` / `005d7e777667712ae9835f65c4f18dd6eca36c4b`. This specialist did not mutate repository state.

## Implemented recovery

- Cycle 77 blockers mapped `15/15`; fresh unsafe/ambiguous paths mapped one-to-one `48/48` with 48 distinct mutation operators.
- Frozen four-source universe binds source ID, publisher, canonical HTTPS URL, media type, parser profile, row digest and manifest digest.
- Bounded evaluator recomputes cross-field relations for acquisition cardinality/independence, URL/redirect/DNS/TLS/request/response framing, raw capture bytes and descriptor path, parser/media/archive/decompression limits, A/B quorum, locators, rights, lifecycle/embargo, publication/reviews, monotonic state and closed transitions.
- Caller metadata, caller authentication strings and local fixture bytes cannot establish external authenticity. Synthetic valid controls can only return `ACCEPT_RETAIN_UNVERIFIED`.
- Operational promotion remains unavailable unless a future externally provisioned controller, trust anchor, repository observation and monotonic authority are independently verified.

## Exact execution evidence

Commands executed on the candidate directory:

1. `python3 -m py_compile c78_source_body_v3/verify_source_body_v3.py` → exit 0.
2. `python3 .../verify_source_body_v3.py emit-matrix --out .../attack-and-control-matrix.v3.json` → exit 0.
3. Two independent `execute` invocations against the emitted matrix → exit 0 each; receipts byte-identical by `cmp`.
4. Positive strict JSON parse checks → 4/4; closure-map identity checks → blockers 15/15 and unique paths 48/48.
5. Deleted-case and empty-matrix attacks → both nonzero with `ValueError: matrix is not the frozen evaluator-generated matrix`.

Recorded receipt: 60/60 case decisions correct; attacks rejected 48/48; controls retained-unverified 12/12; strict-parser negatives rejected 8/8; unsafe accepts 0; false rejects 0. Limits: 1,048,576 input bytes, 1,048,576 output bytes, 128 records, 5 CPU seconds and 10 wall seconds. External calls 0; operational executions 0; bodies acquired 0; bodies authenticated 0.

Evaluator SHA-256 `ab113a555581eab469c87a271f7579eb50b361b75beff46cbe2b21f856e68986`; matrix SHA-256 `59b13f844460e200ce041e53399aecef4a11c0bd53d2d126a5440fad31170832`; frozen source-manifest digest `d21d35a402e0d3f388bb0860437f38c0979a8b8e8613f550eaee2abab2fbee09`.

## Retained gates and next dependency

All four sources remain `UNAVAILABLE_UNVERIFIED`. System Safety remains `REJECT`; `RPV-009` remains `OPEN_BLOCKING_OPERATIONAL`; Phase 1 remains `IN_PROGRESS`; Vishnu/freeze remain `REJECTED`; Mahesh remains `DIGITAL_ONLY`; external authority remains `NOT_DEPLOYED_NOT_VERIFIED`; capability certification remains `NONE`.

This result is a candidate implementation result, not independent acceptance. The next valid dependency is an exact-publication-head `safety_ethics_governance::skeptic_red_team` challenge. Metrology must remain blocked until Safety returns an independently verified disposition.
