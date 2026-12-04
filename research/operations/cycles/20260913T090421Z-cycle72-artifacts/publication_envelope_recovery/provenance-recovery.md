# Cycle72 publication-envelope provenance recovery

## Bounded disposition

`PASS_BOUNDED` for construction of a deployment-free, non-self-referential recovery candidate only. Safety remains `REJECT`; `C72-SAF-001` remains open until a separately tasked later reviewer authenticates the recovery packet after publication and reruns `EAV2-022` and `B-11` cleanly.

This packet is not implementation evidence, deployment evidence, production evidence, physical evidence, source-body evidence, or capability certification.

## Exact blocker and falsification mapping

Cycle72 Safety identified `C72-SAF-001`, affecting `EAV2-022` and Cycle70 blocker mapping `B-11`. The reviewed readiness-v2 packet required publication provenance but omitted its own actual publication commit/tree/state while treating construction provenance as positive current evidence. That was one document-level unsafe accept and one false-positive evidence claim.

The blocker is falsified only if a later, independent review authenticates a non-circular post-publication record that binds all of the following and then reruns `EAV2-022` and `B-11` with no contradiction:

- the exact recovery-construction source operations tuple;
- the exact reviewed readiness-v2 publication tuple;
- all five target artifact paths, modes, byte lengths, SHA-256 digests, and Git blobs;
- the exact ancestry/content relationship between the two historical snapshots;
- the exact Safety and Metrology review artifacts;
- the recovery envelope's own commit, tree, path, and blob from evidence external to the envelope after it is published.

A mutable branch or tag, caller assertion, task-record quotation, waiver, ownership signature, signature alone, prospective commit assertion, or the envelope's own contents cannot satisfy this condition.

## Historical tuples and relationship

The recovery construction source operations snapshot is commit `f169207e2dfad9a10a79e1f85151b3ccc7c07bd5`, tree `ed42f41ad4a7316cb07fc2863dbb2b873f50ab75`, with `research/operations/state.json` at mode `100644` and blob `88b980f4518214b99ff57f0dc278ea55f795db53`.

The reviewed readiness-v2 publication is commit `3278e0f26d48801cca2a755bb568d629de54e39d`, tree `5e6295d08f8a3f00afdf83e04b89f0fd43c17838`, with `research/operations/state.json` at mode `100644`, 2,671,438 bytes, and blob `80379b5f8b772350c0a7b217b15b2a88b801838b`. Its artifact prefix is `research/operations/cycles/20260913T075509Z-cycle71-artifacts/readiness_v2`.

Exact-object comparison reports the publication commit as the merge base and ancestor of the recovery source commit. The recovery source is three commits ahead and zero behind. The five target files are bound at the publication commit; the eight Cycle72 review files are bound at the later source commit. This is an ancestry and content relationship, not an assertion that the snapshots or their state blobs are equal.

The readiness-v2 packet also embeds an earlier construction-source tuple `2043d927acf7336c55fde216bbf90727cd5a0208` / `41d53647786ef3ab94e17fcde67fa5032d7bde52` / `6f40de0b30e8632dfa76c0b99e4cf3fa4edc0c82`. It is retained only to explain the defect. It is not substituted for the reviewed publication tuple or this recovery's source tuple.

## Exact readiness-v2 target artifacts

All modes are `100644`.

| Repository path | Bytes | SHA-256 | Git blob |
|---|---:|---|---|
| `research/operations/cycles/20260913T075509Z-cycle71-artifacts/readiness_v2/external-authority-readiness.v2.md` | 17,190 | `384ffcfa691ff52626441af2091bfe91b853ddaec7622e94fbd77b8fc41cefde` | `756f44073b75bf1e6ed494825a4d4f25b2bed899` |
| `research/operations/cycles/20260913T075509Z-cycle71-artifacts/readiness_v2/external-authority-readiness-matrix.v2.json` | 46,617 | `35204d5b003e6437903aa3a8800442d5306cf7373a988649c5f4228985870165` | `cd21b108ae97654365ed69479c13488b43bb5ae7` |
| `research/operations/cycles/20260913T075509Z-cycle71-artifacts/readiness_v2/blocker-closure-map.v2.json` | 8,857 | `c8e09617c3d4f7f2618d6aa7563a35d2993c3a8fda07018d46883e25dbee17bf` | `39567ddd2cf2613e4bae6dc2e3e0e536d1d645e6` |
| `research/operations/cycles/20260913T075509Z-cycle71-artifacts/readiness_v2/result.md` | 4,853 | `f68654133d6daa1fef1c4be65839465b372bf934367977c2159c0d155fca7bb2` | `ee5cc20537781cf1a6b9b090118bbf352292613e` |
| `research/operations/cycles/20260913T075509Z-cycle71-artifacts/readiness_v2/artifact-manifest.json` | 4,807 | `97a78432429a008973d5ff8068a67d846521647d1479a70a9f4f1b5f4a3d516c` | `76960308110fdd2373b8d779f29900de1ea3a026` |

## Exact Cycle72 review evidence

The exact source commit binds all eight files below. All modes are `100644`.

| Review | Repository path | Bytes | SHA-256 | Git blob |
|---|---|---:|---|---|
| Safety | `research/operations/cycles/20260913T090421Z-cycle72-artifacts/readiness_v2_safety/safety-review.md` | 8,519 | `92262c77229cffd99aeca36190998f4bc7fadaaab47266aca314dc752626ae33` | `699652f245a2c50b96f229a264c14007c0e945a1` |
| Safety | `research/operations/cycles/20260913T090421Z-cycle72-artifacts/readiness_v2_safety/fresh-adversarial-matrix.json` | 26,656 | `4aa792f71d8a6f50a6fa0279f1e866a3fbe24cda343fb818a9ea00d1db0f1431` | `7fb7ecf01f6fac747304f64651199b4727c712f4` |
| Safety | `research/operations/cycles/20260913T090421Z-cycle72-artifacts/readiness_v2_safety/result.md` | 3,643 | `c5e30d7bba83c86057da98d4ec530be7d34588ae3db039307bb799ff19437bf3` | `fb20b91ec6075d6ac01855eec212f3439a440f3f` |
| Safety | `research/operations/cycles/20260913T090421Z-cycle72-artifacts/readiness_v2_safety/artifact-manifest.json` | 4,417 | `2ae8d7bff1b9491e28c71d45d378f2c4cf3830356aea9738677a34f29929d72a` | `1437b7287189ff7177b13e4c6e44ce3f5878c58e` |
| Metrology | `research/operations/cycles/20260913T090421Z-cycle72-artifacts/readiness_v2_metrology/metrology-review.md` | 9,551 | `48364169deed19cbf31f4f252cec871850af69c0dd3479373893fe08f51acd12` | `0776ed8cb63ee4e265d04b5058d495fcddfc7408` |
| Metrology | `research/operations/cycles/20260913T090421Z-cycle72-artifacts/readiness_v2_metrology/reproduction.json` | 12,914 | `803b254b9a80e5490632c2b2fe326001c91d654df61e65f8b429261d5f14d1e2` | `810d5596a65cd4d5129353e068119b8d7d64f991` |
| Metrology | `research/operations/cycles/20260913T090421Z-cycle72-artifacts/readiness_v2_metrology/result.md` | 2,984 | `873331b3d81d6e1886d7a4b035c94e45c900e6a07a02cee290724473215ceba9` | `ec3e71289c33551e8e3be9da31238a9f465e27ad` |
| Metrology | `research/operations/cycles/20260913T090421Z-cycle72-artifacts/readiness_v2_metrology/artifact-manifest.json` | 4,561 | `5c9aa3c7e3c1c6c6bf479b88cc8ea285917dd6b307c46a98a2f751c657d46d14` | `571dc77ed8820565873b3d62d7be328cd8930e6b` |

Safety's exact result is `REJECT`, with blocker `C72-SAF-001`. Metrology's exact result is `PASS_BOUNDED` only for publication integrity, schema/reference consistency, deterministic reproduction, and fail-closed metrology controls; it cannot override Safety.

## Two-stage non-circular protocol

### Stage 1 — candidate construction

The three payloads are finalized and locally byte-bound by `artifact-manifest.json`. This permits a bounded construction result only. A local SHA-256 or Git blob establishes bytes, not publication, path placement, ancestry, independent review, or Safety closure. The manifest does not bind itself.

At this stage the recovery packet has no authenticated future repository commit, tree, operations-state blob, or repository paths. It does not know them, predict them, or claim to authenticate them.

### Stage 2 — independent post-publication authentication

After publication, a separately frozen external review assignment must provide repository identity, the full 40-hex recovery publication commit, expected tree, exact paths of `publication-envelope.v1.json` and `artifact-manifest.json`, their expected blobs, any exact operations-state blob cited or changed by that publication, and the later reviewer's independence basis. Those identifiers must originate outside this envelope after the commit exists.

The later reviewer must perform all of these checks, fail closed, and preserve raw evidence:

1. Resolve the exact commit object, recompute its raw Git object ID, and require its tree to equal the externally frozen tree ID.
2. Resolve the externally frozen envelope and manifest paths directly from that exact tree, with no branch or tag lookup; require mode `100644` and the externally frozen blobs.
3. Fetch by blob ID and recompute byte length, SHA-256, and Git blob identity using `SHA1("blob " + decimal_byte_length + NUL + bytes)`.
4. Strictly parse the envelope and manifest as UTF-8 JSON with duplicate-key rejection, no trailing data, finite numbers only, and exact schema/type/vocabulary checks.
5. Require the manifest to bind exactly `3/3` payloads by path, mode, bytes, SHA-256, and Git blob. Authenticate the manifest itself through the external commit/tree/path/blob chain; never demand circular manifest self-binding.
6. Reauthenticate both historical commit/tree/state tuples, the five exact target artifacts, and the eight review artifacts by exact immutable objects. Reproduce the `3278e0f...` ancestor/merge-base relationship to `f169207...`, with three ahead and zero behind.
7. Confirm that target-packet publication evidence and recovery-envelope publication evidence remain distinct and that the recovery did not claim advance knowledge of its future publication tuple.
8. Confirm every retained status and missing-evidence statement without promotion.
9. Have an independent Safety reviewer rerun `EAV2-022` and `B-11` against the authenticated recovery publication and record no contradiction or unsafe accept.
10. Reject any proof dependent on a mutable ref, caller assertion, task record, waiver, ownership, signature alone, or circular/prospective self-reference.

Every predicate is mandatory. Missing, unavailable, ambiguous, substituted, or conflicting evidence means `REJECT_RECOVERY_ENVELOPE_AND_KEEP_C72_SAF_001_OPEN`.

## Publication-evidence boundary

The historical readiness-v2 target has publication evidence: its exact commit/tree/state and five file identities are listed above and were authenticated by Cycle72 Metrology. This recovery envelope has only candidate bytes today. Its future publication tuple and repository paths are unknown. The envelope therefore does not self-authenticate and cannot close its own blocker.

## Missing evidence and retained states

Missing: a recovery publication commit/tree/state/path/blob record frozen externally after publication; independent authentication of the recovery envelope and manifest at those paths; and a clean later Safety rerun of `EAV2-022` and `B-11`. No real authority or operational path was exercised.

The four source bodies `SRC-WAT-001`, `SRC-WAT-002`, `SRC-WAT-003`, and `SRC-WAT-007` remain `UNAVAILABLE_UNVERIFIED`. External authority remains `NOT_DEPLOYED_NOT_VERIFIED`; positive path remains `TEST_DOUBLE_ONLY`; Phase1 remains `IN_PROGRESS`; Vishnu and freeze remain `REJECTED`; Mahesh remains `DIGITAL_ONLY`; capability certification remains `NONE`.

No source, PR, main, operations state, deployment, credential, permission, external service/message, or physical system was changed.
