# Cycle 70 external-authority readiness safety review

## Disposition

`REJECT` for readiness-document completeness.

This is a rejection of the design/readiness packet only. It is not a deployment action, a judgment that a real authority failed a live test, or a relabeling of prior evidence. The provisioning-authorization and operational-verification gates remain closed.

The contract has strong fail-closed language and correctly says that unavailable real-authority evidence is not evidence. However, `PASS_BOUNDED` is not supportable because the packet contains unsafe acceptance alternatives and material omissions. In particular, a signed residual-risk decision is permitted to substitute for unique authority authentication and for the absent nonce/transaction binding. Several lifecycle cases also lack deterministic acceptance criteria. Those defects permit an approval packet to look complete without establishing the invariants the contract itself calls mandatory.

## Frozen review binding

- Review runtime: `20260913T071900Z-readiness-safety`
- Task: `phase1-brahma-water-external-authority-readiness-1-review`
- Role: `safety_ethics_governance::skeptic_red_team`
- Frozen operations commit: `1575bc89386b2427c249c3f6950068f1727d02d6`
- Frozen operations tree: `4d7de1e1fea2ef3e57039ab16db5a20891cbcf7e`
- Frozen source-state blob: `60bc6e278fee02e629f43a80471189e3e2793e1d`
- Artifact root: `research/operations/cycles/20260913T070402Z-cycle70-artifacts/external_authority_readiness/`
- PR29 exact head/tree/sole parent: `ad4f55ca571ffc5f08d68ed647dc33a57a35d058` / `a04dfcd2a47b10b0bd5d232f5a9bb644859fb906` / `88f0617d4c6bed4fe08c279a6e823f4cc19a480c`

| Frozen artifact | Mode | Bytes | Git blob | SHA-256 |
|---|---:|---:|---|---|
| `external-authority-readiness.v1.md` | `100644` | 29,781 | `92e878c62c554346bbf3cd1a902b9e46f814591e` | `97bd97e2f11d8d405a24fe0dafc587039395a0c3260f129a787b53de0b86eb42` |
| `external-authority-readiness-matrix.v1.json` | `100644` | 23,029 | `065288962c3d4b76309afc2026a91bdfc7de4da3` | `af2e69cf07d953d78354f33ea64e6662f7f117afec1556bbec25fe54925c879c` |
| `result.md` | `100644` | 4,362 | `d1e11f5772146b331c9773a0f5e3b3b3bc9d5fcc` | `5de941ffaf25b18250fd3d334856bb8294f5195240cf84c3cf774503c5b4a1e6` |
| `artifact-manifest.json` | `100644` | 2,330 | `a514c1ccc0b965b16c33a6fd2c64ca1dc5b44d4c` | `f02a4a1de7ae8b234dbd998210f8ca1892101037f61c6466e8c3fbf7c626431c` |

The four local review copies reproduce the stated bytes, SHA-256 values, and Git blob IDs. The containing operations commit/tree/source-state objects were not present in the available local Git object stores, so their identities and the tree modes are bound from the frozen task record, not independently dereferenced. This limitation does not change the document-level blockers below.

The contract separately names source operations commit `a4f87e21edceee19606d31a008d61b87c1587bd6`. That may be an intended target-source binding, but the packet never distinguishes it from or binds it to the containing frozen review commit/tree/source-state above. The ambiguity is part of blocker `B-11`.

## Review counts

- Matrix requirements attacked: **23/23**.
- Fresh requirement attacks: **35**.
- Fresh retained-limit attacks: **8**.
- Total fresh attacks: **43**.
- Requirements with an unsafe accept or material omission: **17**.
- Requirements whose unavailable evidence is clearly gate-closing in the reviewed text: **6**.
- Exact blockers: **11**.
- Live real-authority tests performed: **0** (none was authorized or available).

The machine-readable case-by-case record is in `fresh-adversarial-matrix.json`.

## Exact blockers

### B-01 — Core authentication can be waived (`EA-003`, `EA-011`)

`EA-003` passes same-UID substitution if the whole root domain is accepted as risk, and `EA-011` says provisioning may proceed with an “explicit bounded risk acceptance” despite no nonce/transaction ID. Section 12 even points the nonce waiver to section 5, whose decision is about peer identity rather than message freshness. A governance signature cannot make an unauthenticated or replayable response authenticated. Unique server identity and request/response freshness must be non-waivable provisioning predicates.

### B-02 — No rollback-proof identity-registry freshness (`EA-002`, `EA-015`)

The signed identity record has status and predecessor fields, but there is no mandatory monotonic registry epoch, transparency/checkpoint inclusion, maximum staleness, or anti-equivocation rule. An old, still-cryptographically-valid record can be replayed after revocation or rotation. “Checked on every connection or verified session” does not establish that the checked view is current.

### B-03 — Provisioning authorization is replayable and can fork genesis (`EA-004`, `EA-009`)

The authorization packet is scoped and expiring but is not required to be single-use, consumed in a monotonic authorization ledger, or protected against two concurrent provisioners. Two operators can replay one valid packet and attempt two genesis ceremonies for the same `state_id`. A later continuity check does not prevent the initial fork.

### B-04 — Proxy/delegation semantics permit a confused deputy (`EA-005`, `EA-011`)

The prose says a proxy’s identity and delegation must be pinned and audited, but it never requires end-to-end binding of original client identity, audience, authority instance, state, action, policy, nonce, and expiry, nor does the campaign test delegation replay or scope amplification. A correctly authenticated proxy could submit another client’s authorized-looking request.

### B-05 — Ambiguous-commit “not committed” proof is underspecified (`EA-010`)

The status/checkpoint query is not required to be linearizable, quorum-certified, bound to the exact request digest, or capable of proving a negative. A stale replica can answer “not found”; treating that as noncommit and retrying can conflict with a committed transaction. Only a certified commit result may resume success; absence of such proof must permanently halt that state pending recovery.

### B-06 — Nonce uniqueness has no lifecycle scope (`EA-011`)

“Cryptographically strong unique” lacks a normative namespace and persistence rule across client crash/restart, service restore, key rotation, session resumption, and authority migration. The negative tests cover reuse with changed content and cross-session replay but not same-content reuse after lifecycle change. Nonce/transaction IDs need durable uniqueness and idempotency retention at least for the full state lifetime.

### B-07 — Successor-state migration can launder a replay (`EA-008`, `EA-009`, `EA-015`)

The contract requires a tombstone and policy update for a new `state_id`, but it does not require the successor to inherit or cryptographically commit the predecessor’s complete replay set. The same semantic digest can therefore be accepted once under the old state and again under the new state while both per-state rules appear satisfied.

### B-08 — Revocation lacks verified quiescence and at-use enforcement (`EA-014`, `EA-016`)

An “approved stop/restart procedure” is allowed to close the already-issued-receipt gap, but the pass criterion does not require proof that all workers, descendants, sessions, queued work, and downstream consumers have quiesced before revocation is declared effective. A hung or isolated process can continue using an already issued receipt. A bounded receipt lifetime or revocation check at every authority use, plus authenticated quiescence evidence, is required.

### B-09 — Recovery quorum and reconfiguration are ambiguous (`EA-001`, `EA-007`, `EA-019`)

“Quorum/independent evidence” does not define membership, threshold, failure-domain independence, Byzantine assumptions, reconfiguration overlap, anti-equivocation, or how to choose among a valid lower checkpoint and a maliciously signed higher checkpoint. This is insufficient to prove “greatest non-conflicting committed checkpoint” and can authorize rollback or fabricated advancement.

### B-10 — Operator and supply-chain exceptions are not bounded by non-waivable invariants (`EA-020`, `EA-021`)

`EA-020` permits blocking vulnerabilities to be accepted by “authorized owners” without mandatory independent safety concurrence, expiry, compensating-control proof, or a non-waivable class for flaws that can break monotonicity/authentication. `EA-021` uses RACI/tabletop review but does not require a technical negative test proving that break-glass, maintenance, database, backup, or platform administrators cannot reset state, disable replay retention, bypass audit, or mint a second genesis.

### B-11 — Frozen provenance and retained status are incomplete (`EA-023`)

The packet does not bind the frozen review commit `1575bc…`, tree `4d7de1…`, source-state blob `60bc6e…`, full artifact paths/modes, or explain their relationship to its different `source_operations_commit` (`a4f87e…`). It also says Phase 1 is not passed/completed but never preserves the exact authoritative state `IN_PROGRESS`. The four unavailable source bodies are preserved only as a count, not by stable identities, so count-preserving substitution is undetectable.

## Per-requirement outcome

| Requirement | Outcome | Core fresh challenge |
|---|---|---|
| EA-001 | Material omission | Collocated “independent” witnesses and undefined recovery quorum can collude or roll back together. |
| EA-002 | Material omission | Replay a previously valid signed registry record after rotation/revocation. |
| EA-003 | Unsafe accept | Same-UID impostor becomes acceptable through a risk signature. |
| EA-004 | Material omission | Replay one unexpired packet concurrently for two genesis ceremonies. |
| EA-005 | Material omission | Authenticated proxy strips original audience/client and amplifies scope. |
| EA-006 | Gate closed | Final schema/vectors are unavailable; unknown-field and Unicode/canonical variants therefore cannot pass provisioning. |
| EA-007 | Material omission | Membership reconfiguration creates two legal-looking quorums and conflicting successors. |
| EA-008 | Material omission | Migration to a new state accepts a predecessor semantic digest. |
| EA-009 | Material omission | Concurrent genesis and successor-state replay are not deterministically prevented. |
| EA-010 | Material omission | Stale status replica reports noncommit after durable commit. |
| EA-011 | Unsafe accept | Missing nonce is explicitly risk-waivable; restart uniqueness is undefined. |
| EA-012 | Gate closed | Real clock-source/skew evidence is unavailable and is required. |
| EA-013 | Gate closed | All positive receipt evidence remains test-double-only; live lifecycle evidence is required. |
| EA-014 | Material omission | Stop procedure reports success while an isolated worker retains a usable receipt/session. |
| EA-015 | Material omission | Old long-lived session remains usable after key cutover; new-state replay set is incomplete. |
| EA-016 | Material omission | Revocation/expiry during an already verified session has no mandatory recheck boundary. |
| EA-017 | Gate closed | Audit schema/store/privacy evidence is unavailable and mandatory. |
| EA-018 | Gate closed | Retention/legal-hold approval is unavailable and mandatory. |
| EA-019 | Material omission | Ambiguous witness quorum selects attacker-signed “highest” checkpoint. |
| EA-020 | Material omission | A monotonicity-breaking vulnerability is owner-waived without independent safety limits. |
| EA-021 | Material omission | Break-glass/platform administrator bypass is not technically exercised. |
| EA-022 | Gate closed | Exact real-authority corpus and independent reproduction are unavailable; a test double cannot substitute. |
| EA-023 | Material omission | Exact `Phase1=IN_PROGRESS`, frozen container provenance, and identities of the four unavailable bodies are absent. |

“Gate closed” above means the text correctly prevents an unavailable item from becoming a positive production claim; it is not a verified control or capability pass.

## Retained Cycle 69 limits

The review explicitly retains all of the following:

- No external authority is deployed or verified.
- The positive path is test-double-only.
- Four source bodies remain `UNAVAILABLE_UNVERIFIED`; their stable identities still need to be added to close `B-11`.
- Earlier rejected records remain rejected; no rejection is relabeled.
- Phase 1 remains `IN_PROGRESS`.
- There is no scientific, physical, or capability certification.
- There is no PR29 acceptance, production trust, deployment, CI, freeze, Vishnu pass, or Mahesh physical-capability inference.

Fresh retained-limit attacks included renaming the test double, presenting byte-identical replay as production proof, quoting `PASS_BOUNDED` without its scope, count-preserving substitution of unavailable bodies, omission of the exact Phase 1 state, relabeling the prior Metrology rejection, inferring capability from digital controls, and changing head/tree/parent without re-review. Six are explicitly blocked by the text; the source-body identity and exact Phase 1-state cases expose `B-11`.

## Conditions for a new review

A remediation packet must make identity and nonce enforcement non-waivable; define rollback-proof registry and authorization ledgers; specify transaction-status consistency and nonce lifetime; carry replay history through migration; prove revocation quiescence; define quorum/reconfiguration/anti-equivocation; add proxy audience/delegation constraints; test administrative bypass; constrain vulnerability exceptions; and bind exact frozen provenance, source-body identities, and `Phase1=IN_PROGRESS`. Any source delta requires a new exact-head Safety and Metrology review. Real-authority evidence remains unavailable until separately authorized provisioning and verification occur.

No repository, source, branch, pull request, main branch, operations state, deployment, credential, permission, external message, external service, or physical system was changed by this review.
