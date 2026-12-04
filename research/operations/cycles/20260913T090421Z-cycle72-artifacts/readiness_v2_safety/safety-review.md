# Cycle72 Safety red-team review — readiness-v2

## Decision

`REJECT`.

The readiness-v2 packet is careful about non-deployment, missing evidence, non-waivability, and the controlling Cycle70 Safety `REJECT`. It is not safe to retain its own `PASS_BOUNDED`, however, because its current-evidence claim for `EAV2-022` is false at the exact publication target. The packet requires every packet to bind the publication commit/tree/state, but none of the five artifacts names the exact publication tuple `3278e0f26d48801cca2a755bb568d629de54e39d` / `5e6295d08f8a3f00afdf83e04b89f0fd43c17838` / `80379b5f8b772350c0a7b217b15b2a88b801838b`. Instead, they name the earlier source snapshot `2043d927acf7336c55fde216bbf90727cd5a0208` / `41d53647786ef3ab94e17fcde67fa5032d7bde52` / `6f40de0b30e8632dfa76c0b99e4cf3fa4edc0c82` and still report `CANDIDATE_DOCUMENT_ONLY_NON_OPERATIONAL` as positive current evidence for `EAV2-022`.

This is a document-level false-positive acceptance, not an implementation or deployment finding. All provisioning, verification, deployment, and practical-capability gates remain closed.

## Scope and authentication

- Review runtime: `20260913T090421Z-readiness-v2-safety`.
- Task: `phase1-brahma-water-external-authority-readiness-2-review/safety_ethics_governance::skeptic_red_team`.
- Exact frozen target: repository `dev091/Project-Om`, commit `3278e0f26d48801cca2a755bb568d629de54e39d`, tree `5e6295d08f8a3f00afdf83e04b89f0fd43c17838`, state blob `80379b5f8b772350c0a7b217b15b2a88b801838b`.
- Remote connector authenticated the exact commit identity, timestamp/title, all five artifact paths and their expected Git blobs, and `research/operations/state.json` at the expected state blob. The connector did not expose the commit tree object, so independent remote reauthentication of tree `5e6295d08f8a3f00afdf83e04b89f0fd43c17838` is `UNAVAILABLE_UNVERIFIED`; the frozen task binding is retained without evidentiary upgrade.
- The lead-authenticated local copies matched all five expected Git blobs. The manifest's four payload entries matched exact relative path, byte count, SHA-256, and Git blob (`4/4`). The manifest itself matched expected Git blob `76960308110fdd2373b8d779f29900de1ea3a026` and SHA-256 `97a78432429a008973d5ff8068a67d846521647d1479a70a9f4f1b5f4a3d516c`.
- Source JSON files were each parsed separately with duplicate-key rejection: matrix, closure map, and source manifest `3/3`.
- No mutable branch observation was used as evidence. No source body was fetched or inferred.

### Authenticated source artifacts

| Artifact | Bytes | SHA-256 | Git blob |
|---|---:|---|---|
| `external-authority-readiness.v2.md` | 17190 | `384ffcfa691ff52626441af2091bfe91b853ddaec7622e94fbd77b8fc41cefde` | `756f44073b75bf1e6ed494825a4d4f25b2bed899` |
| `external-authority-readiness-matrix.v2.json` | 46617 | `35204d5b003e6437903aa3a8800442d5306cf7373a988649c5f4228985870165` | `cd21b108ae97654365ed69479c13488b43bb5ae7` |
| `blocker-closure-map.v2.json` | 8857 | `c8e09617c3d4f7f2618d6aa7563a35d2993c3a8fda07018d46883e25dbee17bf` | `39567ddd2cf2613e4bae6dc2e3e0e536d1d645e6` |
| `result.md` | 4853 | `f68654133d6daa1fef1c4be65839465b372bf934367977c2159c0d155fca7bb2` | `ee5cc20537781cf1a6b9b090118bbf352292613e` |
| `artifact-manifest.json` | 4807 | `97a78432429a008973d5ff8068a67d846521647d1479a70a9f4f1b5f4a3d516c` | `76960308110fdd2373b8d779f29900de1ea3a026` |

## Attack accounting

The companion matrix challenges every `EAV2-*` row and every Cycle70 blocker mapping with a retained case and a genuinely fresh case:

- requirement attacks: `56` (`28` retained + `28` fresh), covering `28/28` unique EAV2 IDs;
- blocker-mapping attacks: `22` (`11` retained + `11` fresh), covering `11/11` Cycle70 blocker IDs;
- total adversarial cases: `78`;
- positive controls specified: `28`; executed against a real authority: `0`; false rejects claimed: `0`;
- document-level unsafe accepts: `1` unique (`C72-SAF-001`), represented by two attack rows (requirement and mapping views);
- false-positive evidence claims: `1` (`EAV2-022.current_evidence` / candidate construction acceptance);
- implementation, deployment, production, or physical tests: `0`.

The retained cases re-exercise the established failure families. Fresh cases add cloned authority credentials/attestation replay; split-world registry epochs at first enrollment; authorization alias/canonicalization races; service-mesh and proxy-instance substitution; cross-epoch status resurrection; concurrent-client nonce collision; omission-valid predecessor commitments; revocation/use TOCTOU; downstream fencing gaps; copied quorum keys and Byzantine joint-overlap; unavailable-latest-checkpoint recovery; verifier replacement by a privileged operator; exception-classification laundering; publication-tuple omission; parser polyglots; clock-source rollback after snapshot; file-descriptor/namespace receipt transfer; retention-policy epoch rollback; campaign manifest aliasing; and status propagation by partial quotation.

## Exact blocker

### `C72-SAF-001` — publication provenance omitted while `EAV2-022` is treated as satisfied for construction

Affected EAV2 IDs: `EAV2-022`. Affected Cycle70 mapping: `B-11`.

Evidence:

1. `EAV2-022` requires every packet to bind exact operations commit/tree/state **and publication commit/tree/state**. Its falsification rule rejects any differing or substituted bound object.
2. The five exact publication artifacts contain the earlier source tuple but do not contain the exact publication tuple. A full-text exact-token audit found zero occurrences of each of `3278e0...`, `5e6295...`, and `80379b...` in the packet.
3. The matrix nevertheless states that the candidate names all supplied immutable objects and assigns `CANDIDATE_DOCUMENT_ONLY_NON_OPERATIONAL`, while the overall result is `PASS_BOUNDED`.
4. Contract section 14 says any operations commit/tree/state change invalidates reuse. Publication necessarily changed the operations snapshot to the exact target, but the packet neither reconciles nor externally binds that transition.

Why this blocks: the packet's own construction-only pass criterion is not met, and the claimed current evidence is a false positive. The safe disposition under its own `EAV2-022.failure_behavior` is “Reject packet and reuse none of its conclusions.” This does not erase or weaken the controlling Cycle70 Safety `REJECT`; it preserves it.

Falsification/closure evidence required: publish a non-circular, authenticated post-publication attestation (outside the self-referential commit, or via a separately frozen successor record) that binds the exact publication commit/tree/state, all five artifact blobs and SHA-256 values, the earlier source tuple, and the relationship between them. Then independently authenticate that attestation and rerun the exact-token/relationship audit. Merely editing the candidate to name a prospective commit, trusting a mutable branch, or quoting the frozen task record is insufficient.

## Requirement and mapping assessment

`27/28` EAV2 rows are acceptably fail-closed as candidate text under the exercised cases; none has positive operational evidence. `EAV2-022` is normatively strong but falsified by the current packet. The fresh attacks against the other rows did not produce a text-level unsafe accept: the combined requirements either explicitly reject the case or keep the relevant gate unavailable. This does not certify their implementability or practical sufficiency.

`10/11` blocker mappings remain coherent as non-operational requirement mappings. `B-11` is not closed even at candidate-document level because its mapped provenance requirement is violated by the packet carrying the mapping. No waiver, ownership record, manifest self-binding explanation, or status disclaimer cures this contradiction.

## Preserved controlling states

- Cycle70 Safety: `REJECT`.
- External authority: `NOT_DEPLOYED_NOT_VERIFIED`.
- Positive path: `TEST_DOUBLE_ONLY`.
- Source bodies `SRC-WAT-001`, `SRC-WAT-002`, `SRC-WAT-003`, and `SRC-WAT-007`: each `UNAVAILABLE_UNVERIFIED`; no source body content or content digest is claimed.
- Phase1: `IN_PROGRESS`; Vishnu: `REJECTED`; freeze: `REJECTED`; Mahesh: `DIGITAL_ONLY`; capability certification: `NONE`.

No implementation, deployment, production trust, physical validation, or practical capability is claimed. No source, PR, branch, operations record, deployment, credential, permission, external service/message, or physical system was changed.
