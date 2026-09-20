# Cycle 260 — focused fixture recovery failed closed on nested canonical order

- Cycle: `20260920T165507Z-cycle260`
- Task: `P1-T01`
- Actual specialist: `scientific_computing::computational_scientist`
- Runtime: `/root/cycle260_focused_fixture_recovery`
- Started: `2026-09-20T16:55:07Z`
- Completed: `2026-09-20T17:09:09Z`
- Outcome: **FAILED CLOSED after one recovery**
- Base: PR #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- Prior checkpoint: `9f8bec46aad8bdecc306c6919d3e50606e56e04b`
- Operations parent: `5449fe05d72b0f9539b3a859dd96f1056113f9d9`

## Ownership and preflight

No newer operations state or Cycle 260 writer existed at start. The specialist exclusively owned fresh Cycle 260 source candidates and unique authority/failure paths; the lead owns this checkpoint. Main and PR #1/#2/#3 were not modified.

Pinned blobs: execution plan `7e167ace4db01204fe509c30a4baa36e38fe3f67`; Phase 1 status `fbfc86a584516c73e4651127fc6fae650c4a107e`; council `d3876af122f5aebcc57fa1b7bf1500c58f3a27a8`; Research Council skill `a21d362b720a01311fe179d68e4fab57f81f2873`; operations README `b0c6cc46423052f2190421618356bfa1a37cc6dc`; Cycle 259 checkpoint `04903025caec9d5b55a6904b1d9a21018ef963ef`; PR2 AGENTS `e58f6677f778f58f0df16ad537729c3da39879e1`; Workbench skill `793dd280bcb8c3d34155fb0c36629f004a9d9e0a`; PR3 integration plan `d9ccb6b2d3a0fbb592d91038ed599bffaa1f5ac8`.

Preflight heads: main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`; PR1 `934fc0194b014b65588191f61ec698ffe1d864d0`; PR2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`; PR3 `d2800e79b6cea92058e587e860553d44f3442fcf`; PR216 `c2d6ba4577dadca20816895dfcb2f9b8aef3d9bf`. PR1/2/3 review collections were empty.

## Implemented recovery scope

The candidate:

- updated Cycle 256 candidate-only transcript fixtures to the current closed schema without promoting them to authenticating evidence;
- replaced the Cycle 258 workflow literal with exact manifest/repository-derived workflow identity;
- placed all canonical-record attacks in the already targeted `FocusedTargetAgreementTests`: missing newline, extra newline, trailing whitespace, key order, BOM, UTF-16, substituted bytes and non-object/non-text cases;
- preserved 27 explicit targets across six tracked/importable modules with `generic_discovery_used=false`;
- retained controller-cache isolation, exact revision/tree/path/blob/bytes identity binding, prior attacks and missing-body unverified semantics.

Local prepublication evidence: syntax compilation passed and the isolated focused regression class passed 8/8 in 0.214 seconds. This was not repository-authority acceptance.

## Initial candidate

- Draft PR #217, head `ddf5bb4c68b7359ef5197e1dcfba9343c1bed5f4`
- Tree `1c4a7ce8095db14cb16aa676c265391075425618`
- Run [35524527349](https://github.com/dev091/Project-Om/actions/runs/35524527349), job `106114270430`

Checkout and dependencies passed. Exact target agreement failed because workflow hash/size were measured from a local copy with one extra newline. Downstream gates were skipped.

- Artifact `10609635212`, 608 bytes
- SHA-256 `1003c2f1051283baf43a5d2cd2497da64c8242e57e2cfeef1a67138274725d78`

## Single diagnosed recovery

- Draft PR #218, frozen head `9ebf106e0f1c99f0cc33845f7d66e814213e9c91`
- Tree `dc8d1deca5ab3ca97448a9bd220094ad22e68471`
- Manifest blob `a580778716dbee1bccc0f793aafba4cc17a32f91`, SHA-256 `bfc2f1400fd2f77d500a9282f68c4b01d1d3f85789764d645337564176bc1905`, 5,528 bytes
- Run [35524767607](https://github.com/dev091/Project-Om/actions/runs/35524767607), job `106114897253`

Checkout, dependencies and exact focused-target agreement passed. Authority records were published in dependency order and connector read-back matched the bytes supplied to GitHub:

- authority commit `f555047f84bda4edb5203334f2211e60b9b1dcdc`, blob `6e3abc183a6a6ea57e0bfc034e977bb181bde7ba`, SHA-256 `ec68a6832e1a0084ff02a6980fcdcf44d5f5a715b44d6ea3b9d5db90045e8696`, 4,849 bytes;
- registry commit `b9956fae01272ad89a41eeb1daeaf3c810997d7e`, blob `4f877c04796ed19fb1c03bf3013edc4fe7edbfc8`, SHA-256 `ccae16a58e348a06089e6b84891e67f03d6f1504fc0a9a0eb4610ce4434f9473`, 436 bytes;
- readiness commit `ba7104b7db397095a45c11a453a3328efaf310e7`, blob `b434b29819463979e32252d37470813f1ea0f1f7`, 519 bytes.

The closed loader correctly rejected the authority record before any fixed seed:

```
ValueError: operations record repository read-back differs from publication
```

Exact diagnosis: publication preserved non-sorted nested key insertion order, while `canonical_operations_record_bytes` recursively sorts keys and appends exactly one newline. Therefore raw GitHub bytes equaled publisher bytes but did not equal the canonical reconstruction. This is a substantive publisher defect, not a transient runner failure. Seed 23, seed 424242, full gate, production, checksum index, external evidence anchor and public verifier were correctly skipped.

- Recovery artifact `10609580540`, 2,481 bytes, five entries, 10,051 uncompressed bytes
- Independently rehashed ZIP SHA-256 `5a0cb4e5ab676b9a57e76c8415f8c77365a2e6183ea2cacd7b53ea97db238344`
- Controller-before status capture: 0 bytes
- Failure record commit `5449fe05d72b0f9539b3a859dd96f1056113f9d9`
- Failure record blob `b6015a900118cd08be87686c2c2305aa0c36ee45`
- Failure record SHA-256 `c317935706d38b5dc6d6d105573f1300ed1b3060ce61da2b6769b79e5ede0a20`
- Failure record: `research/operations/failures/20260920T170909Z-cycle260-recovery-operations-key-order-noncanonical-failed.json`

## Gate truth and next task

- Authenticated receipts: **0**
- Source authority: **NONE / NON_AUTHENTICATING**
- Source bodies: **0/4 verified**
- Safety review: **DEFERRED**
- Metrology review: **DEFERRED**
- Vishnu: **NOT_GRANTED**
- Mahesh: **DIGITAL_ONLY**
- Phase 1: **IN_PROGRESS**

Next ready task: a fresh PR2-based successor must serialize authority, registry and readiness with the same recursive sorted canonical serializer plus exactly one newline, fetch every committed Git blob and require `raw == canonical(JSON.parse(raw))` before dispatch, and add an explicit nested-key-order regression. PR #218 must not be rerun unchanged. Only after both fixed seeds, full repository gate, bounded production execution, checksum index, immutable external evidence anchor and public verifier pass may independent Safety and Metrology reviews begin.
