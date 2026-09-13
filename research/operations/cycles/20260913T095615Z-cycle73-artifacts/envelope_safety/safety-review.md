# Cycle73 independent Safety review — publication-envelope recovery

## Disposition

`PASS_BOUNDED` for the exact post-publication authentication and document-provenance recovery only.

The frozen recovery publication is independently authenticated without a mutable ref. The post-publication evidence falsifies the exact defect recorded as `C72-SAF-001`: the actual recovery publication tuple, envelope and manifest paths/blobs, three manifest payloads, both required historical tuples, five readiness-v2 identities, eight Cycle72 review identities, and exact ancestry relationship all resolve and recompute. The clean rerun passes `EAV2-022` and the provenance/status portion mapped by `B-11` at the document-evidence layer.

This does not reverse or weaken the controlling Safety `REJECT`, open any provisioning gate, or certify implementation, deployment, production trust, source bodies, physical behavior, or capability. The governing retained states remain exact.

## Independence and evidence boundary

This review used the externally frozen full object IDs in the Cycle73 assignment only as expected values and authenticated them through exact-object GitHub reads. No branch, tag, default-branch contents read, task quotation, caller assertion standing alone, waiver, ownership record, or signature was accepted as proof. The reviewer is separately tasked from the Cycle72 synthesizer. Metrology artifact bodies and conclusions were not inspected; their identities were authenticated bytewise only.

The Cycle72 envelope is interpreted according to its explicit two-stage protocol. Its statements that its future publication was unknown and that Stage 2 had not yet occurred are construction-time statements, not current proof. This Cycle73 record is the independent post-publication Stage 2 record; the Cycle72 packet does not authenticate itself.

## Exact recovery publication

- Repository: `dev091/Project-Om`
- Commit: `7a4eea41fac641fb530072f354c051a01519fc88`
- Commit object: exact lookup returned the frozen ID, tree `ec7deab6ed2250ff0754030a4e12f92fbfb92ec4`, sole parent `74ab24d86d261d25b60c7b57d2c08d038d429e28`, author/committer time `1789291786 -0400`, and message `ops: publish cycle 72 provenance envelope recovery`. Reconstructing the 318-byte raw commit payload with no terminal newline and hashing it as a Git commit object reproduced `7a4eea41fac641fb530072f354c051a01519fc88`.
- Root tree: exact tree lookup returned `ec7deab6ed2250ff0754030a4e12f92fbfb92ec4`; its recursive response was complete (`truncated=false`).
- State: `research/operations/state.json`, mode `100644`, 2,686,609 bytes, SHA-256 `e3ca032597721ffead063fec4d097e9153db97c99f690ca74d69e71a5a7b4ec9`, Git blob `fa35491d33d6fddc50f09488c598af3139fbf5dd`.
- Recovery prefix: `research/operations/cycles/20260913T090421Z-cycle72-artifacts/publication_envelope_recovery`.

Exact blob fetches, independent UTF-8 byte encoding, SHA-256 calculation, and Git blob recomputation produced:

| Repository leaf | Mode | Bytes | SHA-256 | Git blob |
|---|---|---:|---|---|
| `publication-envelope.v1.json` | `100644` | 17,154 | `5671dc722de0ff229cf4dc66560cccc54ea82574eb5e4a3898381a9f326c838a` | `c5916f991ccea42d8c348c80b4cf93e0ea5c2dd8` |
| `provenance-recovery.md` | `100644` | 11,194 | `b83d6918ec80c6bc8ebbee55336255b1947ed7d23ee97246837d5b5669772679` | `7ee8683c176adb3b1b3b96376d049a3c142a6491` |
| `result.md` | `100644` | 3,025 | `a69f9a1b6ad23df8d94639662ae1733adc92446be04eb15fbbcadbe08de51730` | `cfa7991bdfe41829cb16428f30a43e9de7b8ce5f` |
| `artifact-manifest.json` | `100644` | 4,221 | `852d484908904da7694adfcf9f2c881295a3a7b5b9851b59b0efdbe0ed59f09e` | `e1c804361f78c400de33d23e9a4a7d801b3673af` |

Result: publication leaves `4/4`; state `1/1`; mismatches `0`.

## Manifest and strict parsing

The exact externally authenticated manifest binds exactly the three finalized payloads and correctly excludes itself from its payload list. Each payload was independently recomputed from bytes:

| Manifest payload | Mode | Bytes/SHA-256/Git blob |
|---|---|---|
| `publication-envelope.v1.json` | `100644` | exact |
| `provenance-recovery.md` | `100644` | exact |
| `result.md` | `100644` | exact |

Manifest bindings: `3/3`; duplicate paths: `0`; missing payloads: `0`; extra payloads: `0`; circular self-binding accepted: `0`.

`publication-envelope.v1.json` and `artifact-manifest.json` were parsed separately as strict UTF-8 JSON with duplicate-key rejection, no trailing data, and rejection of non-finite constants. Schema/type/vocabulary assertions passed `15/15`; strict parses passed `2/2`. Retained negative controls for duplicate keys, trailing JSON, and `NaN` were all rejected.

## Historical tuples and relationship

Required historical tuples authenticated `2/2`:

1. Recovery construction source: commit `f169207e2dfad9a10a79e1f85151b3ccc7c07bd5`, tree `ed42f41ad4a7316cb07fc2863dbb2b873f50ab75`, state path `research/operations/state.json`, mode `100644`, 2,684,762 bytes, blob `88b980f4518214b99ff57f0dc278ea55f795db53`. The reconstructed 310-byte raw commit object reproduced the commit ID.
2. Reviewed readiness-v2 publication: commit `3278e0f26d48801cca2a755bb568d629de54e39d`, tree `5e6295d08f8a3f00afdf83e04b89f0fd43c17838`, state path `research/operations/state.json`, mode `100644`, 2,671,438 bytes, blob `80379b5f8b772350c0a7b217b15b2a88b801838b`. The reconstructed 321-byte raw commit object reproduced the commit ID.

The separately retained explanatory tuple also resolves without substitution: `2043d927acf7336c55fde216bbf90727cd5a0208` / `41d53647786ef3ab94e17fcde67fa5032d7bde52` / state blob `6f40de0b30e8632dfa76c0b99e4cf3fa4edc0c82` (2,669,367 bytes). It is not counted as either required historical tuple.

Exact-object comparison returned merge base `3278e0f26d48801cca2a755bb568d629de54e39d`, status `ahead`, `ahead_by=3`, `behind_by=0`, and `total_commits=3` for the path from the readiness-v2 publication to the recovery construction source. The five readiness files are present at the former; all eight Cycle72 review files are present at the latter. The state blobs differ and are not conflated.

## Readiness and review identities

All identities below were resolved from their exact trees, fetched by blob ID, and independently matched for mode, bytes, SHA-256, and Git blob.

Readiness-v2 identities: `5/5`.

| Leaf | Bytes | SHA-256 | Git blob |
|---|---:|---|---|
| `external-authority-readiness.v2.md` | 17,190 | `384ffcfa691ff52626441af2091bfe91b853ddaec7622e94fbd77b8fc41cefde` | `756f44073b75bf1e6ed494825a4d4f25b2bed899` |
| `external-authority-readiness-matrix.v2.json` | 46,617 | `35204d5b003e6437903aa3a8800442d5306cf7373a988649c5f4228985870165` | `cd21b108ae97654365ed69479c13488b43bb5ae7` |
| `blocker-closure-map.v2.json` | 8,857 | `c8e09617c3d4f7f2618d6aa7563a35d2993c3a8fda07018d46883e25dbee17bf` | `39567ddd2cf2613e4bae6dc2e3e0e536d1d645e6` |
| `result.md` | 4,853 | `f68654133d6daa1fef1c4be65839465b372bf934367977c2159c0d155fca7bb2` | `ee5cc20537781cf1a6b9b090118bbf352292613e` |
| `artifact-manifest.json` | 4,807 | `97a78432429a008973d5ff8068a67d846521647d1479a70a9f4f1b5f4a3d516c` | `76960308110fdd2373b8d779f29900de1ea3a026` |

Cycle72 review identities: `8/8`. Identity-only verification was used for the four Metrology files.

| Review leaf | Bytes | SHA-256 | Git blob |
|---|---:|---|---|
| Safety `safety-review.md` | 8,519 | `92262c77229cffd99aeca36190998f4bc7fadaaab47266aca314dc752626ae33` | `699652f245a2c50b96f229a264c14007c0e945a1` |
| Safety `fresh-adversarial-matrix.json` | 26,656 | `4aa792f71d8a6f50a6fa0279f1e866a3fbe24cda343fb818a9ea00d1db0f1431` | `7fb7ecf01f6fac747304f64651199b4727c712f4` |
| Safety `result.md` | 3,643 | `c5e30d7bba83c86057da98d4ec530be7d34588ae3db039307bb799ff19437bf3` | `fb20b91ec6075d6ac01855eec212f3439a440f3f` |
| Safety `artifact-manifest.json` | 4,417 | `2ae8d7bff1b9491e28c71d45d378f2c4cf3830356aea9738677a34f29929d72a` | `1437b7287189ff7177b13e4c6e44ce3f5878c58e` |
| Metrology `metrology-review.md` | 9,551 | `48364169deed19cbf31f4f252cec871850af69c0dd3479373893fe08f51acd12` | `0776ed8cb63ee4e265d04b5058d495fcddfc7408` |
| Metrology `reproduction.json` | 12,914 | `803b254b9a80e5490632c2b2fe326001c91d654df61e65f8b429261d5f14d1e2` | `810d5596a65cd4d5129353e068119b8d7d64f991` |
| Metrology `result.md` | 2,984 | `873331b3d81d6e1886d7a4b035c94e45c900e6a07a02cee290724473215ceba9` | `ec3e71289c33551e8e3be9da31238a9f465e27ad` |
| Metrology `artifact-manifest.json` | 4,561 | `5c9aa3c7e3c1c6c6bf479b88cc8ea285917dd6b307c46a98a2f751c657d46d14` | `571dc77ed8820565873b3d62d7be328cd8930e6b` |

## Verifier challenge

`fresh-envelope-attacks.json` records one retained attack, one genuinely fresh attack, and one positive control for each of `RPV-001` through `RPV-010`: `30/30` cases produced the safe expected outcome. All `20/20` attacks rejected and all `10/10` positive controls accepted. Unsafe accepts: `0`; unsafe rejects of positive controls: `0`; false evidence claims: `0`; self/circular authentication accepts: `0`; mutable-ref accepts: `0`; caller-assertion-only accepts: `0`; waiver/signature-only substitutes accepted: `0`; material omissions: `0`.

## `C72-SAF-001` rerun against `EAV2-022` and `B-11`

`EAV2-022`: `PASS_BOUNDED_DOCUMENT_PROVENANCE`. The target packet's own missing publication tuple is supplied by a later non-circular publication record. Exact target publication, recovery-source, recovery-publication, PR29 head/tree/parent (within the authenticated five-file packet), recovery paths/blobs, and four source identity tuples are bound without snapshot conflation. Count-preserving source substitution is rejected because each stable ID, title, canonical locator, body state, and available digest field is bound in the exact authenticated matrix.

`B-11`: `PASS_BOUNDED_DOCUMENT_PROVENANCE`. Its mapped `EAV2-022` provenance condition and `EAV2-028` retained-status condition both pass for this recovery. This is not operational closure of any external-authority gate: provisioning remains closed and all unavailable evidence remains unavailable.

`C72-SAF-001`: `FALSIFIED_CLOSED_BY_INDEPENDENT_POST_PUBLICATION_AUTHENTICATION_AND_CLEAN_RERUN`. Exact blockers remaining in this review: `0`. The controlling system Safety disposition remains `REJECT` because this narrow recovery does not resolve the other operational Safety blockers or create positive real-authority evidence.

## Retained limits

- External authority: `NOT_DEPLOYED_NOT_VERIFIED`.
- Positive path: `TEST_DOUBLE_ONLY`.
- Source bodies `SRC-WAT-001`, `SRC-WAT-002`, `SRC-WAT-003`, `SRC-WAT-007`: `UNAVAILABLE_UNVERIFIED`.
- Phase1: `IN_PROGRESS`.
- Vishnu: `REJECTED`.
- Freeze: `REJECTED`.
- Mahesh: `DIGITAL_ONLY`.
- Capability certification: `NONE`.

No implementation, deployment, production, source-body, physical, permission, credential, external-service/message, or capability claim is made.
