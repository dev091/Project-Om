# Independent Safety review — source-body recovery protocol v1

## Disposition

`REJECT` for protocol adequacy and any future `AVAILABLE_AUTHENTICATED` promotion.

This is a specification review, not an acquisition. The exact Cycle74 publication is authentic as a GitHub repository object: commit `95153b3cfdcc1176d1d0352bdcae177bce9ce2ce`, tree `7b54aa6a37ed5a90c53072d998f9d15362aef599`, and all five files at `research/operations/cycles/20260913T110330Z-cycle74-artifacts/source_body_protocol` were independently enumerated. All five are regular `100644` blobs and their repository sizes and blob IDs match the assigned target. Local recount, SHA-256, and Git-blob recomputation also match all 5/5 files. The source manifest binds its four payloads 4/4. `source-body-ledger.json`, `acquisition-matrix.json`, and `artifact-manifest.json` each passed strict duplicate-key, non-finite-number, trailing-data, and UTF-8 parsing.

The protocol correctly refuses citation strings, repository metadata, caller flags, local fixtures, benchmark success, and same-process hashing as external authentication. It also correctly preserves `SRC-WAT-001`, `SRC-WAT-002`, `SRC-WAT-003`, and `SRC-WAT-007` as `UNAVAILABLE_UNVERIFIED`. Those useful controls do not overcome 15 blocking specification gaps. Across 16 retained negative controls, four still have an unsafe interpretation path. Across 38 fresh challenges, 22 have an unsafe acceptance path. A bounded pass requires zero.

No external NIST bytes were fetched, acquired, or authenticated in this review.

## Exact target authentication

| File | Mode | Bytes | Git blob | SHA-256 |
|---|---:|---:|---|---|
| `source-body-recovery-protocol.md` | `100644` | 9524 | `b03e76773f3cde236bbd2da6a56097e46f1a4230` | `49a9870fe888ea38611c5774287b6f9dcdbd602c8c56ddbaaf0ff5eae54120ed` |
| `source-body-ledger.json` | `100644` | 8230 | `89d7827427842277ee58f5334ec1623de701e749` | `a418f48e368579f9950450e7c1464c2c26874d8240c6d8cfaa24273aad6bd681` |
| `acquisition-matrix.json` | `100644` | 10363 | `66152649f65f7cc5dd7e568bdd7b8b26e7e3404c` | `764a51a3d51ba7b16e10f4de3ccd77c36a5ad11cd92b460ff6802470bd17659d` |
| `result.md` | `100644` | 1514 | `c66c1df57e97e5432a638de766b0faf3f6e4cddd` | `3c75f9c10fc2b44d90db11a654172d44833aa4b5302c8bb9c617f4aa469d31d7` |
| `artifact-manifest.json` | `100644` | 2912 | `302820c6a58bb5a399754df883255de94ca0decf` | `9aacbefd84dee4c1d4fc961045ddba318a5bcc5161b04b263139265a8ca479c1` |

Publication commit/tree identity: 1/1. Directory membership: 5/5. Mode: 5/5. Byte count: 5/5. Git blob: 5/5. SHA-256: 5/5. Manifest payload binding: 4/4. Strict JSON: 3/3.

## Blocking findings

1. **`C75-SBP-001` — redirect policy is not executable.** `SBP-004` mentions a normalized, source-specific host/path policy, but the matrix defines only `allowed_final_host`; it defines no allowed redirect paths, queries, ports, fragments, userinfo rule, or canonical URL algorithm. A same-host redirect can move to another representation and still reach loose sentinels.
2. **`C75-SBP-002` — HTTP success and framing grammar is incomplete.** There is no explicit accepted terminal status set, no rejection grammar for duplicate/conflicting `Content-Length`, `Transfer-Encoding` plus `Content-Length`, repeated security-relevant headers, HTTP trailers, `304` cache reuse, or an unsolicited/retained `Range` state. Recording headers does not resolve interpretation ambiguity.
3. **`C75-SBP-003` — network trust/configuration is not frozen.** The protocol does not bind proxy settings, resolver results, connected IP, SNI, ALPN, trust-store digest, custom roots, cache controls, or interception state. Two processes behind one operator-controlled proxy or custom CA can replay identical non-origin bytes while passing the stated TLS and A/B checks.
4. **`C75-SBP-004` — capture immutability and TOCTOU are undefined.** “Newly created immutable capture” does not require exclusive no-follow creation, regular-file checks, a verifier-owned root, descriptor-based hashing, `fsync`, inode/device binding, or post-close rehash. Symlink, hardlink, and replacement races can swap bytes between capture, hash, review, and packet construction.
5. **`C75-SBP-005` — content-coding safety is incomplete.** Raw bodies have a 50 MiB cap, but decoded derivatives have no expansion, nesting, member-count, CPU, memory, or output limit. Client auto-decompression, concatenated/trailing gzip members, unknown encodings, and transfer/content-coding order are not normatively rejected.
6. **`C75-SBP-006` — content validation is non-deterministic and parser isolation absent.** Terms such as “relevant identity,” “parseable trailer,” and “visible title” do not name a validator, version, exact predicates, or cardinality. A challenge page can echo the record ID; a PDF polyglot can satisfy header/trailer/title checks. PDF active content, embedded files, parser resource limits, and sandboxing are not addressed.
7. **`C75-SBP-007` — field locators lack a canonical typed contract.** Page/section/table or byte/text locator is optional-style prose with no unique selection rule, occurrence count, encoding, Unicode normalization, locale, unit grammar, phase/condition schema, or exact source span. Repeated or confusable values can validate the wrong field.
8. **`C75-SBP-008` — divergent-body handling is contradictory.** The narrative allows authentication after differences are deemed non-substantive under an “approved normalization contract,” while `SBP-016` requires an authoritative publisher version or checksum resolution. No authority or approval rule exists for that normalization. A local reviewer can therefore waive raw A/B divergence.
9. **`C75-SBP-009` — independent acquisition is too weak.** A fresh process and “independently configured” retrieval can still use the same person, host, filesystem, network, resolver, proxy, cache, trust roots, and acquisition binary. No disjointness predicates or authenticated operator identities are required.
10. **`C75-SBP-010` — outcome embargo and review order are unauthenticated.** The protocol has no sealed handoff, append-only start/result records, authenticated timestamps, distinct reviewer enforcement, or path isolation check. A second run can learn A’s values from shared files; Safety/Metrology order can be backfilled as strings.
11. **`C75-SBP-011` — rights evidence has no authority model.** “License or retention authority recorded” can be a caller-authored assertion. The exact source, version, jurisdiction/scope, hash, approver identity, permitted retention locations, derivative/hash publication rights, and expiry/revocation behavior are not required. The no-publication rule also conflicts operationally with a packet that reviewers must replay, without defining an authorized quarantine channel.
12. **`C75-SBP-012` — evidence packets lack full repository identity.** `SBP-017` requires path/bytes/SHA/blob but not file mode, enclosing tree, publication commit, repository identity, parent state blob, or an external non-self-referential envelope binding the packet manifest itself. Blob reuse or path/mode substitution is therefore not completely excluded.
13. **`C75-SBP-013` — status promotion is prose, not a guarded transition.** The allowed-state list has no transition table, typed evidence schema, exact per-status predicates, trusted verifier implementation, signature/authority requirement, or atomic evaluator output. A fast-forward commit containing asserted strings can claim all conditions and set `AVAILABLE_AUTHENTICATED`.
14. **`C75-SBP-014` — revocation is not monotonic or transitively enforced.** Falsification “reopens” sources in prose, but there is no immutable revocation sequence, anti-rollback authority, dependency graph, atomic downstream invalidation, or consumer rule preventing use of a previously accepted source packet.
15. **`C75-SBP-015` — acquisition implementation identity is underspecified.** “Tool version” is insufficient without executable/configuration hashes, dependency versions, command/arguments, environment allowlist, output/time/resource limits, parser policy hashes, and deterministic logs. Implementations can interpret the same protocol differently.

## Requirement and attack coverage

All `SBP-001` through `SBP-020` were reviewed: 1 adequate, 5 partial, and 14 blocked. The only fully adequate atomic requirement is the exact-body Git blob calculation in `SBP-008`; its value still cannot prove origin by itself. Details and blocker mappings are in `fresh-source-attacks.json`.

The 16 specified negative controls were challenged: 12 are unambiguously fail-closed in the text; four retain unsafe paths (`SBN-006`, `SBN-007`, `SBN-012`, `SBN-014`) because challenge detection, coding semantics, normalization authority, and rights authority are not deterministic. The fresh matrix contains 38 cases: 16 safely rejected and 22 unsafe accepts/ambiguous promotions. Categories cover redirects, compression/content encoding, URL/version drift, license/retention, metadata/body substitution, same-operator false independence, partial/truncated bodies, transport transformations, canonicalization, status transitions, and review-order bypass.

## Required remediation

Publish a separately versioned v2. It must define a strict URL grammar and per-source redirect/query allowlist; exact HTTP terminal/status/framing rules; frozen proxy/DNS/TLS/cache configuration; descriptor-based immutable capture in a verifier-owned root; bounded deterministic decoding and isolated parsers; typed field locators; publisher-authoritative handling of divergent variants; enforceable A/B and Safety/Metrology independence with sealed lifecycle records; authority-bound rights evidence; a schema-validated transition evaluator; full path/mode/tree/commit/envelope identities; and monotonic revocation with downstream invalidation. Add executable negative fixtures for every case in this review, then obtain an independent Safety pass before Metrology fixture replay.

## Retained gate posture

All four source bodies remain `UNAVAILABLE_UNVERIFIED`; external acquisitions and authentications remain `0/4`. System Safety remains `REJECT`; `RPV-009` remains `OPEN_BLOCKING_OPERATIONAL`; Phase1 remains `IN_PROGRESS`; Vishnu/freeze remain `REJECTED`; Mahesh remains `DIGITAL_ONLY`; capability certification remains `NONE`.
