# Cycle73 publication-envelope metrology review

## Bounded disposition

`PASS_BOUNDED` for exact immutable publication integrity and deterministic reproducibility only. This result cannot clear Safety, `C72-SAF-001`, external-authority readiness, deployment readiness, or capability.

No integrity contradiction or required-scope omission was found. The protocol contains one real-authority gate, `RPV-009`; this metrology review cleared `0/1` real-authority gates and preserved it as outstanding for an independent Safety reviewer.

## Exact publication tuple

The externally frozen `dev091/Project-Om` publication commit is `7a4eea41fac641fb530072f354c051a01519fc88`. Reconstruction of the 318-byte raw commit body and Git object header reproduced that SHA-1 exactly. Its raw `tree` header is `ec7deab6ed2250ff0754030a4e12f92fbfb92ec4`; reconstruction of the 12-entry root tree object reproduced that tree SHA-1 exactly.

At that exact tree, `research/operations/state.json` resolves with mode `100644`, 2,686,609 bytes, SHA-256 `e3ca032597721ffead063fec4d097e9153db97c99f690ca74d69e71a5a7b4ec9`, and recomputed Git blob `fa35491d33d6fddc50f09488c598af3139fbf5dd`.

The exact prefix `research/operations/cycles/20260913T090421Z-cycle72-artifacts/publication_envelope_recovery` resolves:

| File | Mode | Bytes | SHA-256 | Git blob |
|---|---|---:|---|---|
| `publication-envelope.v1.json` | `100644` | 17,154 | `5671dc722de0ff229cf4dc66560cccc54ea82574eb5e4a3898381a9f326c838a` | `c5916f991ccea42d8c348c80b4cf93e0ea5c2dd8` |
| `provenance-recovery.md` | `100644` | 11,194 | `b83d6918ec80c6bc8ebbee55336255b1947ed7d23ee97246837d5b5669772679` | `7ee8683c176adb3b1b3b96376d049a3c142a6491` |
| `result.md` | `100644` | 3,025 | `a69f9a1b6ad23df8d94639662ae1733adc92446be04eb15fbbcadbe08de51730` | `cfa7991bdfe41829cb16428f30a43e9de7b8ce5f` |
| `artifact-manifest.json` | `100644` | 4,221 | `852d484908904da7694adfcf9f2c881295a3a7b5b9851b59b0efdbe0ed59f09e` | `e1c804361f78c400de33d23e9a4a7d801b3673af` |

All four independently fetched publication blobs reproduce their tree sizes, SHA-256 digests, and Git blob identities. The lead-authenticated local copies reproduce the same byte identities.

## Strict JSON and canonical reproduction

`publication-envelope.v1.json` and `artifact-manifest.json` each pass strict UTF-8 parsing with duplicate-key rejection, no trailing data, finite numbers only, and all 24 explicit schema/type/vocabulary checks. Thus strict parsing is `2/2` and explicit structural checks are `24/24`.

Using UTF-8 JSON minified with lexicographically sorted keys, `ensure_ascii=false`, and finite numbers only:

| JSON | Canonical bytes | Canonical SHA-256 |
|---|---:|---|
| `publication-envelope.v1.json` | 14,428 | `4e47418b79b891d5e3358be7c5e381f1d5dc46e5019d7005add87db495ae2035` |
| `artifact-manifest.json` | 3,630 | `7a955f8e2ef3014733213c89e7bd0ab7c55f829274e8a43c25b91d247041dbc9` |

Both canonicalizations are deterministic under parse/canonicalize/reparse/canonicalize round trip.

The source manifest binds exactly `3/3` finalized payloads by relative path, mode, bytes, SHA-256, and Git blob. It excludes itself. Its own identity is authenticated externally through the frozen commit/tree/path/blob chain, which avoids circular self-binding.

## Historical and artifact reproduction

Both operative historical tuples reproduce exactly:

- Recovery-construction source: commit `f169207e2dfad9a10a79e1f85151b3ccc7c07bd5`, tree `ed42f41ad4a7316cb07fc2863dbb2b873f50ab75`, and state blob `88b980f4518214b99ff57f0dc278ea55f795db53`. The state is mode `100644`, 2,684,762 bytes, SHA-256 `be87a88a84f9f6fb0f0acb9d3792b7bf5d15980ee63a8011168bed6999d05b60`.
- Reviewed readiness-v2 publication: commit `3278e0f26d48801cca2a755bb568d629de54e39d`, tree `5e6295d08f8a3f00afdf83e04b89f0fd43c17838`, and state blob `80379b5f8b772350c0a7b217b15b2a88b801838b`. The state is mode `100644`, 2,671,438 bytes, SHA-256 `5a8efcd6b795aecaa81c4faadb1aa337ea3d0d0b81a669051d2de7721ca94e69`.

Raw commit-object reconstruction and raw root-tree reconstruction reproduce both historical commit and tree IDs. The earlier embedded tuple `2043d927acf7336c55fde216bbf90727cd5a0208` / `41d53647786ef3ab94e17fcde67fa5032d7bde52` / `6f40de0b30e8632dfa76c0b99e4cf3fa4edc0c82` also reproduces independently and remains explanatory only; it was not substituted for either operative tuple.

All `5/5` readiness-v2 target paths and all `8/8` Cycle72 review paths reproduce exact mode, byte length, SHA-256, and Git blob identity. Safety artifact bodies were not interpreted or used for a Safety conclusion; only their byte identities were verified.

Exact-object comparison reproduces the reviewed readiness commit as merge base and ancestor of the recovery-source commit, with source ahead by three and behind by zero. It also reproduces the recovery source as merge base and ancestor of the envelope publication commit, with publication ahead by two and behind by zero.

## Predicate and boundary result

All ten `RPV-001` through `RPV-010` definitions are present, unique, ordered, mandatory, and fail closed. Protocol conformance is `10/10`:

- `RPV-001` through `RPV-008` and `RPV-010` pass their applicable exact-object, strict-parse, manifest, retention, and excluded-evidence checks.
- `RPV-009` passes as a preserved gate but is not operationally cleared: the independent Safety rerun and closure decision are outside metrology scope.

The publication boundary is non-self-referential. The envelope records that its future tuple was unknown at construction time and claims neither future publication knowledge nor self-authentication. This review obtained the recovery publication tuple from the separately frozen external assignment and authenticated the manifest externally. The construction-time statements and post-publication evidence are therefore distinct, not contradictory.

## Negative controls and counts

All `11/11` controls fail closed or diverge as required: duplicate keys, trailing data, non-finite numbers, and invalid UTF-8 are rejected; a one-byte mutation changes both SHA-256 and Git blob; wrong payload count, manifest self-inclusion, wrong commit/tree, and wrong path/blob are rejected; no mutable ref was substituted.

Exact counts: publication commit `1/1`; tree `1/1`; state `1/1`; packet paths `4/4`; source manifest `3/3`; strict JSON `2/2`; schema/type/vocabulary `24/24`; operative historical tuples `2/2`; explanatory tuple `1/1`; target identities `5/5`; review identities `8/8`; ancestry relationships `2/2`; verifier protocol `10/10`; negative controls `11/11`; contradictions `0`; omissions `0`; real-authority gates cleared `0/1`.

## Retained limits

Safety remains `REJECT` and `C72-SAF-001` remains `OPEN_REJECT`. External authority remains `NOT_DEPLOYED_NOT_VERIFIED`; the positive path remains `TEST_DOUBLE_ONLY`; source bodies `SRC-WAT-001`, `SRC-WAT-002`, `SRC-WAT-003`, and `SRC-WAT-007` remain `UNAVAILABLE_UNVERIFIED`; Phase1 remains `IN_PROGRESS`; Vishnu and freeze remain `REJECTED`; Mahesh remains `DIGITAL_ONLY`; capability certification remains `NONE`.

No source, PR, main, operations state, deployment, credential, permission, external service/message, or physical system was changed.
