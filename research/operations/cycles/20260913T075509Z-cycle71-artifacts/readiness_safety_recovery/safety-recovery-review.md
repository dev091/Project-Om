# Cycle 71 recovery of Cycle 70 external-authority readiness Safety review

## Bounded disposition

`REJECT`

The Cycle 70 Safety disposition is recovered and preserved. This is a rejection of readiness-document completeness only. It is not a deployment action, a finding that a real authority failed a live test, acceptance of PR29, or a capability judgment. No external authority is deployed or verified; the positive path remains test-double-only; four source bodies remain `UNAVAILABLE_UNVERIFIED`; prior rejections remain intact; Phase 1 remains `IN_PROGRESS`; and no scientific, physical, or capability certification exists.

## Recovery and target bindings

- Recovery runtime: `20260913T075509Z-readiness-safety-recovery`
- Recovery task: `phase1-brahma-water-external-authority-readiness-1-review-recovery-1`
- Role: `safety_ethics_governance::skeptic_red_team`
- Frozen recovery operations commit/tree/state blob: `22528d914f313b5cb9db6bada644031d32d68c75` / `7561cba117722d40a08b162630e368aed4455211` / `b48335cd685e65795eee6f59a75e0cbda530454b`
- Unchanged readiness-publication review target commit/tree: `1575bc89386b2427c249c3f6950068f1727d02d6` / `4d7de1e1fea2ef3e57039ab16db5a20891cbcf7e`
- Original target source-state blob recorded by the Cycle 70 review: `60bc6e278fee02e629f43a80471189e3e2793e1d`
- PR29 head/tree/sole parent: `ad4f55ca571ffc5f08d68ed647dc33a57a35d058` / `a04dfcd2a47b10b0bd5d232f5a9bb644859fb906` / `88f0617d4c6bed4fe08c279a6e823f4cc19a480c`
- Original review artifact root: `research/operations/cycles/20260913T070402Z-cycle70-artifacts/readiness_safety/`
- Reviewed readiness input root: `research/operations/cycles/20260913T070402Z-cycle70-artifacts/external_authority_readiness/`

The recovery binding is provenance for this recovery only. It does not move or replace the frozen Cycle 70 review target.

## Reauthentication and integrity finding

No authenticated GitHub connector was callable in this recovery, and the frozen operations commit/tree/state objects were not present in the available local Git object stores. Remote dereference was therefore unavailable. Their identities are preserved from the frozen task record; all file-level statements below come from independent hashing and parsing of the exact local payloads supplied for recovery.

The available copies of the three Cycle 70 payload objects reproduce their stated Git object identities. The object published under the matrix filename is 4,566 bytes, Git blob `005275f12ff09e7b7c34689cf0007e38100c2e0e`, SHA-256 `ce8039588d7fa66dbcfc565bf7a31739d8f4f2b8723cd8ab37e44544e225a179`. Its parsed top-level schema and fields show that it is manifest-shaped content, not an adversarial attack matrix. The stale manifest, Git blob `9d48c4e0a46368c5aea5c3f9c9b01e6ec58a4073`, instead declares a nonexistent 23,761-byte matrix with Git blob `42f667ff60274dc7669a6c904eea8ca18031f2ca` and SHA-256 `a78ddde42b6430754be55f8a93881ae25d311ca9af158aeb9225838b418be25b`. This is a semantic filename/content mismatch and a manifest-to-payload mismatch, not a digest collision or successful matrix authentication.

The original narrative review is Git blob `63e3983a1bfe0fa1980002e54088a28948db46ee` (14,151 bytes; SHA-256 `27c4a90fcbe1fed9b45758849de528d112f8a4ea85d1a0496fab05ebc0ab1c97`). The original result is Git blob `788af90e8bbbf875f31cddb076ec04d27a07da04` (2,895 bytes; SHA-256 `bf4b0d9b986a6b3dbd99cc95d2e2e460c60d887824e6007afe2d3e4ec494cf74`). The stale manifest is 4,122 bytes with SHA-256 `b855d13a62d60da9e895cabbf7a51ff541fd5024f9301d06ac801ae68828103b`. Lead integrity report blob `97f8677ec39b0367c0eadfa92d7df6499a4ba4db` is retained as the frozen report identity; the mismatch was independently reproduced from the payload and manifest bytes.

The four reviewed readiness inputs also reproduce the byte counts and digests recorded in the original review: contract `92e878c62c554346bbf3cd1a902b9e46f814591e` / 29,781 bytes / SHA-256 `97bd97e2f11d8d405a24fe0dafc587039395a0c3260f129a787b53de0b86eb42`; requirements matrix `065288962c3d4b76309afc2026a91bdfc7de4da3` / 23,029 / `af2e69cf07d953d78354f33ea64e6662f7f117afec1556bbec25fe54925c879c`; result `d1e11f5772146b331c9773a0f5e3b3b3bc9d5fcc` / 4,362 / `5de941ffaf25b18250fd3d334856bb8294f5195240cf84c3cf774503c5b4a1e6`; manifest `a514c1ccc0b965b16c33a6fd2c64ca1dc5b44d4c` / 2,330 / `f02a4a1de7ae8b234dbd998210f8ca1892101037f61c6466e8c3fbf7c626431c`.

## Independent reconstruction result

The authenticated Cycle 70 narrative and the authenticated readiness contract/matrix were re-read requirement by requirement. `verified-adversarial-matrix.json` reconstructs the row-level evidence without treating the mislabeled object as an attack ledger.

- Requirements challenged: **23/23**.
- Fresh requirement attacks: **35**.
- Fresh retained-limit attacks: **8**.
- Total fresh attacks: **43**.
- Requirements with an unsafe accept or material omission: **17**.
- Requirements correctly left closed because evidence is unavailable: **6** (`EA-006`, `EA-012`, `EA-013`, `EA-017`, `EA-018`, `EA-022`).
- Exact blockers: **11**, affecting the same 17 unique requirements.
- Live real-authority tests: **0**.

No attack, blocker, or count required amendment. The recovery changes only the integrity and machine-readability of the evidence bundle.

## Confirmed blockers

### B-01 — Authentication and freshness are waivable (`EA-003`, `EA-011`)

The contract permits a signed residual-risk decision to accept the root domain as authority identity and separately points the missing nonce to that decision. Governance approval cannot establish unique server authentication or request/response freshness. Both must be non-waivable provisioning predicates.

### B-02 — Identity registry lacks rollback-proof freshness (`EA-002`, `EA-015`)

Signed status, predecessor, activation, and expiry fields do not define a monotonic registry epoch, maximum view age, transparency/checkpoint inclusion, or anti-equivocation. An old valid identity view can survive revocation or rotation.

### B-03 — Provisioning authorization is replayable (`EA-004`, `EA-009`)

The packet is signed and expiring but not single-use, atomically consumed, or protected against concurrent provisioners. One valid packet can authorize competing genesis attempts for one `state_id`.

### B-04 — Proxy delegation can create a confused deputy (`EA-005`, `EA-011`)

Proxy identity and audit are named, but delegation is not end-to-end bound to original client, audience, authority, state, action, policy, nonce, and expiry; replay and scope amplification are absent from the campaign.

### B-05 — Ambiguous-commit noncommit proof is underspecified (`EA-010`)

The status/checkpoint query is not required to be linearizable, quorum-certified, or bound to the exact request digest. A stale “not found” answer cannot safely authorize retry.

### B-06 — Nonce uniqueness has no durable lifecycle scope (`EA-011`)

The nonce is called unique but lacks a normative namespace, persistence rule, and retention horizon across restart, restore, rotation, resumption, and migration.

### B-07 — Migration can launder replay (`EA-008`, `EA-009`, `EA-015`)

The successor state need not inherit or cryptographically commit the predecessor replay set, allowing the same semantic digest to be accepted again after migration.

### B-08 — Revocation lacks at-use enforcement and proved quiescence (`EA-014`, `EA-016`)

An approved stop/restart procedure is allowed, but the acceptance rule does not prove that workers, descendants, sessions, queues, or downstream consumers are quiescent before revocation is effective.

### B-09 — Recovery quorum and reconfiguration are undefined (`EA-001`, `EA-007`, `EA-019`)

“Quorum/independent evidence” does not define membership, threshold, failure-domain independence, Byzantine assumptions, overlap on reconfiguration, or anti-equivocation. A valid lower checkpoint and an attacker-signed higher checkpoint are not deterministically resolved.

### B-10 — Operator and supply-chain exceptions lack non-waivable limits (`EA-020`, `EA-021`)

Blocking vulnerabilities may be owner-accepted without independent safety concurrence, expiry, or proof of controls, while RACI/tabletop review does not technically prove that privileged administrators cannot reset high water, erase replay retention, bypass audit, or mint genesis.

### B-11 — Frozen provenance and retained state are incomplete (`EA-023`)

The readiness packet binds a different `source_operations_commit` (`a4f87e21…`) without explaining its relationship to the publication commit/tree/state; it omits exact `Phase1=IN_PROGRESS`; and it retains four unavailable bodies only as a count rather than stable identities. Count-preserving substitution therefore remains undetectable.

## Requirement dispositions

The 17 blocker-bearing requirements are `EA-001`, `EA-002`, `EA-003`, `EA-004`, `EA-005`, `EA-007`, `EA-008`, `EA-009`, `EA-010`, `EA-011`, `EA-014`, `EA-015`, `EA-016`, `EA-019`, `EA-020`, `EA-021`, and `EA-023`. The other six requirements are not certified controls: their required source or live evidence is unavailable, and the reviewed text correctly leaves their gates closed.

## Retained limits and next review boundary

No external authority was deployed or verified. The positive path remains test-double-only. Four source bodies remain `UNAVAILABLE_UNVERIFIED`. Prior rejections remain rejected. Phase 1 remains `IN_PROGRESS`. No scientific, physical, or capability certification is made. There is no production trust, deployment, CI, freeze, PR29 acceptance, Vishnu pass, or Mahesh physical-capability inference.

A future packet must make identity and freshness non-waivable; define current registry and single-use authorization ledgers; specify certified transaction reconciliation and nonce lifetime; carry replay continuity through migration; prove revocation quiescence; define quorum/reconfiguration/anti-equivocation; constrain proxy delegation and vulnerability exceptions; technically test privileged bypass; and bind exact publication provenance, unavailable-body identities, and `Phase1=IN_PROGRESS`. Any source delta requires a new exact-head Safety and Metrology review.

This recovery was read-only with respect to GitHub, operations/source state, repositories, PR29, main, deployment, credentials, permissions, external messages, and physical systems.
