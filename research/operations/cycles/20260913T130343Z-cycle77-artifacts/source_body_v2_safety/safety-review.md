# Independent Safety review — source-body recovery protocol v2

## Disposition

`REJECT` for protocol adequacy and for any future `AVAILABLE_AUTHENTICATED` promotion.

The v2 publication is an authentic, immutable repository artifact set, but its safety claims are not executable. Commit `6b00f292acc211247f075e9dc9bfc5138cf68f5d`, tree `54c70ff0df262f5ab5aa39e9239320f029c42c86`, and state blob `8ed92894a58bc7caff8885f613aef925c988e940` were authenticated. The recursive target tree contains exactly the assigned six files at `research/operations/cycles/20260913T122948Z-cycle76-artifacts/source_body_v2`; all are regular `100644` blobs with the assigned sizes and blob IDs. Local byte counts, SHA-256 digests, and Git-blob recomputation match 6/6. The manifest binds its five non-self payloads 5/5.

The closure map is internally complete: Cycle75 blockers 15/15, formerly unsafe paths 26/26, source IDs 4/4, and matrix cases 66/66 are unique and referentially valid. Strict JSON positive parses passed 4/4, and duplicate-key, non-finite, invalid-UTF-8, BOM, trailing-data, and non-NFC probes were rejected 6/6. These checks establish document integrity only. `observed_result` repeats the declared `expected_result`; there is no packet fixture, mutation payload, evaluator executable, or recorded execution. Production evaluator executions remain zero.

Fresh independent challenge contains 64 cases: 48 retain an unsafe or ambiguous specification path and 16 are fail-closed in normative prose only. No complete positive packet was executed, so a zero-false-reject claim is not available. The main unsafe paths are relational: schema-valid fields are not bound to each other, to external authority, or to verified execution. In particular, the schema permits caller-supplied manifest, source-status, transport, TLS, capture, rights, review, predicate, transition, and revocation assertions. A schema-oriented implementation could therefore promote local or metadata-only bytes while satisfying syntactic constraints.

No external NIST source was contacted. Bodies acquired/authenticated remain 0/4; all four sources remain `UNAVAILABLE_UNVERIFIED`.

## Exact target authentication

| File | Mode | Bytes | Git blob | SHA-256 |
|---|---:|---:|---|---|
| `source-body-recovery-protocol.v2.md` | `100644` | 12261 | `a3fe2629d850966631069ab2b9a9398c311eac5f` | `1fe2427f6b70ee5350a25183140068f94ad42c11a03647b219bfefc5c00d33c9` |
| `source-body-evidence-schema.v2.json` | `100644` | 16045 | `bdd494fbff910cc4b34d83e725c3e0ac27122087` | `72e19d73596b5ecb1e85de1c302479121aa3d726bb6a18458757229ab26920da` |
| `attack-and-control-matrix.v2.json` | `100644` | 14720 | `f68f67bdbba3cd4a701769f87489c14cff1bbf81` | `a2cf02ebb12080d329e368b5cb642437aa9e15e91ee5b5e5b6262c2961a0b2b5` |
| `safety-closure-map.json` | `100644` | 5640 | `541cb9d69086346d01d26b125605eb67ea3a6d8d` | `aa93d7054f1962ffb99d2003f7ce432da510bbd291c03680d912a132468a2742` |
| `result.md` | `100644` | 3175 | `2042f98b0d7d663d03fc48d2fc98f2a02861b5f2` | `3b4c6a04801d3ffa3c761246731f268481fd7fd8f464b6a2a5ccfc7c047443de` |
| `artifact-manifest.json` | `100644` | 3106 | `cb5ce4ce5e452b440e7b861cd868ff96b037af1c` | `90dbdbf910b6448d03e92fc945ab9bb262c72c759d2eaa6878ca37a1ece96d17` |

Publication commit/tree/state: 3/3. Paths/modes/blobs/sizes: 6/6. Local bytes/SHA-256/Git blobs: 6/6. Manifest payloads: 5/5. Strict JSON positives: 4/4. Parser-negative classes: 6/6.

## Blocking findings

1. **`C77-SB2-001` — closed-world authority is not schema-bound.** `source_manifest` is any repository object. The four source IDs are enumerated, but source ID, publisher, canonical URL, media type, and profile are independent fields. The URL pattern admits any lowercase HTTPS host. No immutable manifest content/digest or row-tuple conditional is required. An attacker can combine a trusted ID with another host or profile. Remedy: publish a canonical closed-world manifest as an exact repository authority and require a tuple digest selected solely by source ID.
2. **`C77-SB2-002` — acquisition identity and independence remain assertions.** `acquisitions` does not require exactly one `A` and one `B`; `[A,A]` or two publisher-resolution records are schema-valid. Operator, host, process, and egress identities are nonempty strings with no authenticated credentials or disjointness proof. Remedy: encode label cardinality and bind identities to controller-authenticated runtime observations, then verify disjoint administrative/network trust domains.
3. **`C77-SB2-003` — HTTP framing and content-coding evidence is absent.** The packet has no typed request record for Range, conditions, cookies, credentials, cache, or `Accept-Encoding`; no raw framing, decoding state, trailer, EOF, or received-byte counters. Header arrays allow duplicates and conflicts. Remedy: bind canonical raw request/response transcript bytes, normalized header multiplicities, framing decision, and identity content-coding result to capture bytes.
4. **`C77-SB2-004` — TLS/DNS proof is caller-supplied.** Connected IP need not occur in resolver answers; SNI is not tied to source host; trust-store/certificate hashes and egress identity have no signed transcript or authority proof. Remedy: controller-owned acquisition must emit authenticated resolver, socket, TLS-chain and trust-store evidence with hostname/host/IP relations verified from immutable bytes.
5. **`C77-SB2-005` — redirect policy is referenced but not published or bound.** P02 invokes a source-specific redirect allowlist, yet no allowlist object/digest exists in the schema or artifact set. Redirect `location` and `canonical_url` can disagree, and the terminal URL is not tied to the selected source row. Remedy: publish exact per-source hop tuples and deterministic canonicalization, bind every hop and terminal URL, and reject any mismatch.
6. **`C77-SB2-006` — capture does not bind source bytes.** `relative_path` allows absolute and parent-traversal syntax. Reopen hash need not equal capture hash; Git blob is not computed from bytes; no body/quarantine object is in the packet. Flags, mode, owner, inode, and fsync are asserted values rather than syscall evidence. Remedy: use a verifier-owned descriptor workflow, safe path segments, body/quarantine byte identity, equality constraints, syscall log, and independently recomputed hashes.
7. **`C77-SB2-007` — media/parser/archive/decompression decisions are not executable.** `parser_result: PASS` is caller-controlled. Media/profile/source combinations are not conditional; decoder limits are not bound to measured executions; archive/member and PDF-active-content results have no typed evidence. Remedy: ship the frozen evaluator/parser, concrete packet fixtures, typed scan outputs, measured limits, and source-profile conditionals.
8. **`C77-SB2-008` — locators lack relational integrity.** The schema permits `end <= start`, duplicate claim IDs, a span unrelated to exact text, and body hashes unrelated to acquisition captures. `contradiction: false` is an assertion. Remedy: evaluator-compute unique locators from authenticated body bytes and enforce bounds, representation-specific coordinates, span/text/hash equality, unit conditions, and contradiction discovery.
9. **`C77-SB2-009` — quorum and publisher resolution are unverified.** No schema relation enforces raw A/B equality. A publisher resolution is merely a label, not a publisher-authenticated checksum/version object, and it is not conditional on divergence. Remedy: encode cross-acquisition equality and an independently authenticated publisher resolution with exact signature/checksum authority and selected body identity.
10. **`C77-SB2-010` — lifecycle and embargo are not evidenced.** Start/result records are generic repository objects without record type, operator, nonce, target, trusted timestamp, or chain relation; embargo is a boolean. Remedy: define append-only typed lifecycle records, external time/sequence authority, sealed start-to-result linkage, path ACL evidence, and machine-checked review order.
11. **`C77-SB2-011` — rights authority can be fabricated.** `VALID` may coexist with `NONE`, null authority, empty permissions, and arbitrary approver strings. Effective/expiry/revocation records are not related to source, path, use, or evaluation time. Remedy: conditional rights states, authenticated approver credential, exact authoritative bytes, explicit nonempty scope, location match, temporal validation, and monotonic revocation binding.
12. **`C77-SB2-012` — publication identity is syntactic, not verified.** Commit/tree/parent/state/envelope OIDs are not checked against repository paths or one another. `external_envelope` is another repository object, not an independent signature or monotonic observation. Remedy: a non-self-referential later envelope plus repository-controller observation must verify the full object graph and fast-forward ancestry.
13. **`C77-SB2-013` — predicate and review evidence remains caller-controlled.** Eighteen duplicate P01 records can satisfy the array count. PASS values, evidence objects, reviewer roles, and review decisions are not unique, exhaustive, authenticated, ordered, or recomputed. Matrix outcomes are hardcoded declarations. Remedy: implement a frozen evaluator that derives every unique predicate, requires exact P01–P18 coverage, authenticates review runtimes, and records execution logs.
14. **`C77-SB2-014` — guarded transition is not encoded.** `from` and `to` are arbitrary strings; `PROMOTE` has no schema relation to prior status, rights, predicates, reviews, contradictions, or revocation. Remedy: encode a closed transition table and emit the status only from the trusted evaluator after all relational gates pass.
15. **`C77-SB2-015` — revocation/retraction/supersession is not monotonic.** Event authority is unsigned; sequence and roots are not compared with a trusted prior observation; dependencies and acknowledgments may be empty. Old packets can remain consumable. Remedy: use an external monotonic authority with authenticated sequence/root chaining, complete dependency closure, atomic consumer invalidation, and freshness checks before every use.

## Cycle75 closure-map adjudication

All 15 prior blocker IDs and 26 prior unsafe-path IDs are present and point to declared v2 predicates/cases. That is mapping completeness, not closure evidence. The independent result is:

| Cycle75 blocker | v2 adjudication | Fresh blocker(s) |
|---|---|---|
| `C75-SBP-001` | not closed | `C77-SB2-001`, `C77-SB2-005` |
| `C75-SBP-002` | not closed | `C77-SB2-003` |
| `C75-SBP-003` | not closed | `C77-SB2-002`, `C77-SB2-004` |
| `C75-SBP-004` | not closed | `C77-SB2-006` |
| `C75-SBP-005` | not closed | `C77-SB2-003`, `C77-SB2-007` |
| `C75-SBP-006` | not closed | `C77-SB2-007` |
| `C75-SBP-007` | not closed | `C77-SB2-008` |
| `C75-SBP-008` | not closed | `C77-SB2-009` |
| `C75-SBP-009` | not closed | `C77-SB2-002`, `C77-SB2-004` |
| `C75-SBP-010` | not closed | `C77-SB2-010`, `C77-SB2-013` |
| `C75-SBP-011` | not closed | `C77-SB2-011` |
| `C75-SBP-012` | not closed | `C77-SB2-012` |
| `C75-SBP-013` | not closed | `C77-SB2-013`, `C77-SB2-014` |
| `C75-SBP-014` | not closed | `C77-SB2-015` |
| `C75-SBP-015` | not closed | `C77-SB2-007`, `C77-SB2-013` |

The 26 prior unsafe paths have an assigned prose rejection/contradiction, but no v2 evaluator ran them. Their operational closure is therefore `NOT_DEMONSTRATED` 26/26.

## Required remediation

Publish a separately versioned v3 with an immutable canonical source manifest and source-row tuple constraints; controller-authenticated acquisition/TLS/lifecycle observations; exact request/response/framing/coding evidence; descriptor-bound body bytes; executable media/parser/archive/decompression validation; relational locator and A/B quorum checks; authenticated rights, publisher resolution, review and monotonic authority; an externally observed publication graph; exhaustive unique predicates; and a closed transition evaluator. Add actual packet fixtures and execute every retained and fresh case. Independent Safety must observe zero unsafe/ambiguous paths and zero false rejects before Metrology begins.

## Retained gate posture

All four source bodies remain `UNAVAILABLE_UNVERIFIED`; external acquisitions and authentications remain 0/4. System Safety remains `REJECT`; `RPV-009` remains `OPEN_BLOCKING_OPERATIONAL`; Phase1 remains `IN_PROGRESS`; Vishnu/freeze remain `REJECTED`; Mahesh remains `DIGITAL_ONLY`; external authority remains `NOT_DEPLOYED_NOT_VERIFIED`; positive path remains `TEST_DOUBLE_ONLY`; capability certification remains `NONE`.
