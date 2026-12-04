# Cycle 72 External-Authority Readiness v2 Metrology Review

## Bounded disposition

`PASS_BOUNDED` for exact-publication integrity, deterministic JSON reproduction, schema and reference consistency, and fail-closed metrology controls only.

This is not a Safety judgment and does not clear or override the controlling Safety `REJECT`. It is not readiness acceptance, provisioning or deployment authorization, real-authority verification, production trust, PR acceptance, Phase 1 completion, freeze approval, physical approval, or capability certification. The external authority remains `NOT_DEPLOYED_NOT_VERIFIED`; the positive path remains `TEST_DOUBLE_ONLY`.

## Assignment and exact target

- Runtime: `20260913T090421Z-readiness-v2-metrology`
- Task: `phase1-brahma-water-external-authority-readiness-2-review`
- Team/role: `metrology_verification::reproducibility_reviewer`
- Repository: `dev091/Project-Om`
- Reviewed publication commit: `3278e0f26d48801cca2a755bb568d629de54e39d`
- Reviewed tree: `5e6295d08f8a3f00afdf83e04b89f0fd43c17838`
- `research/operations/state.json` blob: `80379b5f8b772350c0a7b217b15b2a88b801838b`, mode `100644`, 2,671,438 bytes
- Artifact prefix: `research/operations/cycles/20260913T075509Z-cycle71-artifacts/readiness_v2`

The authenticated GitHub connector independently resolved the exact commit through the Git commit endpoint, returned the exact expected tree, and returned a complete, non-truncated recursive tree. Six exact commit-path reads resolved the five publication files and `research/operations/state.json`. Five direct reads by the supplied artifact blob IDs returned the expected UTF-8 byte lengths. The Git commit is unsigned; no author-signature claim is made or used. No mutable branch position was used.

The candidate's embedded construction-source binding (`2043d927...` / `41d536...` / `6f40de...`) is distinct from this review's publication target (`3278e0...` / `5e6295...` / `80379b...`). The artifacts preserve that distinction.

## Exact publication authentication

| Relative path | Mode | Bytes | SHA-256 | Git blob | Result |
|---|---:|---:|---|---|---|
| `external-authority-readiness.v2.md` | `100644` | 17,190 | `384ffcfa691ff52626441af2091bfe91b853ddaec7622e94fbd77b8fc41cefde` | `756f44073b75bf1e6ed494825a4d4f25b2bed899` | match |
| `external-authority-readiness-matrix.v2.json` | `100644` | 46,617 | `35204d5b003e6437903aa3a8800442d5306cf7373a988649c5f4228985870165` | `cd21b108ae97654365ed69479c13488b43bb5ae7` | match |
| `blocker-closure-map.v2.json` | `100644` | 8,857 | `c8e09617c3d4f7f2618d6aa7563a35d2993c3a8fda07018d46883e25dbee17bf` | `39567ddd2cf2613e4bae6dc2e3e0e536d1d645e6` | match |
| `result.md` | `100644` | 4,853 | `f68654133d6daa1fef1c4be65839465b372bf934367977c2159c0d155fca7bb2` | `ee5cc20537781cf1a6b9b090118bbf352292613e` | match |
| `artifact-manifest.json` | `100644` | 4,807 | `97a78432429a008973d5ff8068a67d846521647d1479a70a9f4f1b5f4a3d516c` | `76960308110fdd2373b8d779f29900de1ea3a026` | match |

The lead-provided copies independently reproduce every remote tree blob and byte count and the local SHA-256 and Git-object calculations. The publication manifest's four non-self payload entries verify `4/4` for path, mode, bytes, SHA-256, and Git blob. The separately supplied manifest blob also matches. There is no circular manifest self-binding claim.

## Independent strict parsing and canonical reproduction

Each of the three publication JSON files was parsed separately by two implementations:

1. Python 3.12 `json`, strict UTF-8 and `object_pairs_hook` duplicate-key rejection.
2. Node.js 24 custom recursive-descent parser with duplicate-key, non-finite-number, syntax, and trailing-data rejection.

Canonicalization recursively sorts the ASCII object keys lexicographically, preserves array order, emits compact separators and unescaped Unicode as UTF-8, and adds no terminal newline. Both implementations agree exactly:

| JSON file | Raw bytes | Raw SHA-256 | Canonical bytes | Canonical SHA-256 | Parses |
|---|---:|---|---:|---|---:|
| `external-authority-readiness-matrix.v2.json` | 46,617 | `35204d5b003e6437903aa3a8800442d5306cf7373a988649c5f4228985870165` | 42,141 | `5ea7616e75c1cc7d9fe3838238e5c118cd96d4bf4b6df6f38e03feaeed574c9e` | `2/2` |
| `blocker-closure-map.v2.json` | 8,857 | `c8e09617c3d4f7f2618d6aa7563a35d2993c3a8fda07018d46883e25dbee17bf` | 7,840 | `c2bddb7d4422b232b1f3798a81ada94219fa8d5affcd40d4291ee5016bbb4d59` | `2/2` |
| `artifact-manifest.json` | 4,807 | `97a78432429a008973d5ff8068a67d846521647d1479a70a9f4f1b5f4a3d516c` | 4,092 | `6d4e4cceb4092278933daa6b302fceb2eada77c8a20677e736f2e8eea9bf90e9` | `2/2` |

This is `3/3` JSON files under each parser and `6/6` successful strict parses, with zero duplicate keys and exact canonical-digest agreement. A shadowed `schema_version` mutation was rejected for each file by each parser (`6/6`).

## Schema, IDs, mappings, and classifications

The matrix has exactly 19 top-level keys. All 28 rows have one uniform 15-field schema with correct scalar/list types and allowed vocabularies. The closure map has 15 top-level keys and 11 uniform eight-field closure rows. The manifest has 22 top-level keys and four uniform five-field payload bindings. No missing, extra, blank, mistyped, or out-of-vocabulary field was found in those checked shapes.

Requirement IDs are exactly ordered and unique `EAV2-001` through `EAV2-028` (`28/28`). Each row has a nonempty requirement, test method, pass criterion, failure behavior, required-evidence list, evidence state, and falsification condition. All `28/28` set `waiver_can_satisfy: false`.

Blocker IDs are exactly ordered and unique `B-01` through `B-11` (`11/11`). There are 25 blocker-to-requirement links covering 23 distinct v2 requirements. Every blocker maps to at least two requirements. All closure references resolve, every matrix-side blocker tag resolves, and the two directions are exactly symmetric; there are zero missing blockers, duplicate blockers, orphan requirement references, or one-sided links. The five intentionally non-blocker-linked coverage requirements are `EAV2-023` through `EAV2-027`.

Evidence states reproduce exactly:

- `SOURCE_GAP_CONFIRMED_BLOCKING`: 13 — `EAV2-002`, `003`, `005`, `007`, `009`, `010`, `011`, `012`, `013`, `015`, `017`, `018`, `020`.
- `MISSING_BLOCKING`: 12 — `EAV2-001`, `004`, `006`, `008`, `014`, `016`, `019`, `021`, `023`, `024`, `026`, `027`.
- `CANDIDATE_DOCUMENT_ONLY_NON_OPERATIONAL`: 2 — `EAV2-022`, `028`.
- `TEST_DOUBLE_ONLY_NON_SATISFYING`: 1 — `EAV2-025`.

The 15-item unresolved source-gap set is complete and equals the change-class-derived set: 14 `BOTH_SOURCE_AND_OPERATIONAL_EVIDENCE_REQUIRED` rows plus one `PR29_SOURCE_CHANGE_REQUIRED` row. It includes `EAV2-004` and `EAV2-023`, whose evidence-state axis remains the broader `MISSING_BLOCKING`; therefore 15 source-dependent requirements and 13 `SOURCE_GAP_CONFIRMED_BLOCKING` evidence-state tokens are distinct, non-promoting counts. The remaining change classes are 11 operational-evidence and two document-only rows. Gate phases are 21 pre-provision and seven during authorized verification.

The matrix enumerates 112 required-evidence items and 21 current-evidence statements across 19 rows. None of the four permitted evidence-state tokens is a real-authority pass. The reproduced real-authority gate count is therefore `0/28`.

## Fail-closed and false-positive checks

All `28/28` failure behaviors explicitly reject, close, freeze, halt, stop, abort, disable, or retain unavailability. Global gates remain provisioning closed, real-authority verification closed, and deployment unauthorized. The waiver policy cannot create positive evidence or open a gate; the closure map forbids waiver substitution. The five publication artifacts preserve the controlling Safety `REJECT` and all retained status tokens without detected promotion or material contradiction.

One unchanged valid control was accepted. Fifteen semantic unsafe mutations were each rejected with zero unsafe accepts: duplicate requirement ID; missing test method; waiver promotion; fabricated positive evidence state; non-fail-closed behavior; source-gap omission; count-preserving source substitution; Safety promotion; opening provisioning; orphan closure reference; missing blocker; closure waiver substitution; manifest byte tamper; manifest mode tamper; and manifest digest tamper. Together with the six duplicate-key parser controls, the negative-control result is `21/21` rejected.

The four exact source identities are `SRC-WAT-001` (Water condensed-phase thermochemistry), `SRC-WAT-002` (Hydrogen formula and molecular weight), `SRC-WAT-003` (Oxygen formula and molecular weight), and `SRC-WAT-007` (The Heat of Formation of Water). Their exact ID/title/locator tuples match; every body remains `UNAVAILABLE_UNVERIFIED` with a null content digest. No source-body evidence was upgraded.

## Limits

This review independently establishes only integrity and reproducibility of the exact readiness-v2 publication. It does not adopt Safety reasoning as Metrology reasoning, and it does not perform a new Safety adjudication. The previously recorded Safety `REJECT` remains controlling and unchanged. Phase 1 remains `IN_PROGRESS`, Vishnu and freeze remain `REJECTED`, Mahesh remains `DIGITAL_ONLY`, and capability certification remains `NONE`.

No source, pull request, main branch, operations state, deployment, credential, permission, external message, external service, or physical system was changed.
