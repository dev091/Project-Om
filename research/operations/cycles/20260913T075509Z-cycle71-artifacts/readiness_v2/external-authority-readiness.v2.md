# External Monotonic Authority Readiness Contract v2

## 1. Disposition and scope

This is a deployment-free candidate readiness specification. Its only disposition is `PASS_BOUNDED` for candidate document construction. It is not Safety acceptance, provisioning authorization, deployment authorization, real-authority verification, production trust, PR29 acceptance, Phase 1 completion, CI approval, contract freeze, Vishnu approval, Mahesh physical approval, or capability certification.

The controlling Safety disposition remains `REJECT`. All provisioning and real-authority gates remain closed. No gap described here is claimed implemented.

## 2. Exact frozen provenance

This v2 candidate is bound to the frozen task record for runtime `20260913T081400Z-readiness-v2`, task `phase1-brahma-water-external-authority-readiness-2`, and role `safety_ethics_governance::synthesizer`:

- source operations commit `2043d927acf7336c55fde216bbf90727cd5a0208`, tree `41d53647786ef3ab94e17fcde67fa5032d7bde52`, state blob `6f40de0b30e8632dfa76c0b99e4cf3fa4edc0c82`;
- published Cycle71 recovery root `research/operations/cycles/20260913T075509Z-cycle71-artifacts/`;
- Safety recovery review/matrix/result/manifest blobs `eec971b774632191fcbfb0b2383bc8ae0a767dc7`, `82196d6959478d0dd15c8d467f7066c0ff67210e`, `4200dc652e9bb6e1efffc8b73312cca5f5aeba35`, and `d3d032c15425614836a0df09c067382cc7ccf357`; its controlling decision is `REJECT`, with 43 attacks, 11 blockers affecting 17 requirements, six unavailable-evidence closures, and 3/3 payload bindings;
- Metrology recovery review/reproduction/result/manifest blobs `841d75772b12b548e220605b1eaf06228317ad3f`, `c840c2c5b4b8260980c86321d16dc3fee0cb2358`, `83f65b181f4e29f400da8d225322aa01e842186e`, and `071eb627a93214512c8b6cc166a8795f8b2d3afe`; its bounded recovery checks are 3/3 payloads, 2/2 strict parses, 23/23 IDs, 21/21 coverage, and 0/23 real-authority gate passes;
- original readiness-v1 publication commit `1575bc89386b2427c249c3f6950068f1727d02d6`, tree `4d7de1e1fea2ef3e57039ab16db5a20891cbcf7e`, recorded state blob `60bc6e278fee02e629f43a80471189e3e2793e1d`, and canonical v1 matrix SHA-256 `7e16db757502ed08dc431e63178af8bf5060929770d608635b9d194f3a44a946`;
- unchanged PR29 head `ad4f55ca571ffc5f08d68ed647dc33a57a35d058`, tree `a04dfcd2a47b10b0bd5d232f5a9bb644859fb906`, sole parent `88f0617d4c6bed4fe08c279a6e823f4cc19a480c`.

The source operations snapshot, v1 publication snapshot, and PR29 source target are distinct identities. The first binds this task and the published recoveries; the second binds the rejected v1 packet; the third is the unchanged implementation target. None is substituted for another. These commit/tree/state assertions come from the frozen task and recovery records; this construction performed no remote reauthentication and no mutable branch observation.

## 3. Retained state and unavailable source bodies

The following exact states are non-negotiable:

- external authority: `NOT_DEPLOYED_NOT_VERIFIED`;
- positive path: `TEST_DOUBLE_ONLY`;
- source bodies: four records, each `UNAVAILABLE_UNVERIFIED`;
- Cycle70 Safety: `REJECT`;
- Phase1: `IN_PROGRESS`;
- Vishnu: `REJECTED`;
- contract freeze: `REJECTED`;
- Mahesh: `DIGITAL_ONLY`;
- capability certification: `NONE`.

The four unavailable bodies are identified by immutable record tuple, not count alone:

| Stable source ID | Frozen title | Canonical locator | Body state |
|---|---|---|---|
| `SRC-WAT-001` | Water condensed-phase thermochemistry | `https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2` | `UNAVAILABLE_UNVERIFIED` |
| `SRC-WAT-002` | Hydrogen formula and molecular weight | `https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740` | `UNAVAILABLE_UNVERIFIED` |
| `SRC-WAT-003` | Oxygen formula and molecular weight | `https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447` | `UNAVAILABLE_UNVERIFIED` |
| `SRC-WAT-007` | The Heat of Formation of Water | `https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf` | `UNAVAILABLE_UNVERIFIED` |

These identities prevent count-preserving substitution. They do not authenticate response bytes, edition/status, or content digests. A future body is positive evidence only if the exact stable ID and locator are preserved, lawful retrieval metadata is bound, the body bytes are archived and hashed, edition/status is recorded, and independent verification passes. Until then, all four remain unavailable.

## 4. Non-waivable rule

Every protocol, security, freshness, monotonicity, replay, revocation, recovery, audit, and provenance predicate in this contract is non-waivable. A signed risk waiver may assign accountable ownership, bound scope, expiry, and escalation obligations for a residual risk. It cannot satisfy a predicate, change `MISSING_BLOCKING` or `TEST_DOUBLE_ONLY_NON_SATISFYING` evidence into positive evidence, authorize fallback, or open any gate. If a mandatory predicate cannot be demonstrated, the applicable state is unavailable and the decision is `REJECTED`.

## 5. Source-change boundary versus evidence boundary

Requirements marked `PR29_SOURCE_CHANGE_REQUIRED` need reviewed implementation changes at a new exact PR29 head before they can pass. Requirements marked `BOTH_SOURCE_AND_OPERATIONAL_EVIDENCE_REQUIRED` need both such a source/protocol change and independently authenticated operational evidence. Requirements marked `OPERATIONAL_PROVISIONING_EVIDENCE_REQUIRED` do not claim a current source defect but cannot pass until separately authorized provisioning or real-authority evidence exists. `DOCUMENT_CONSTRUCTION_ONLY` may be satisfied only as document construction and never as protocol or deployment evidence.

Current unresolved source/protocol gaps include unique authority identity, nonce/transaction binding, current rollback-proof registry views, atomic single-use authorization, end-to-end proxy delegation, certified ambiguous-commit status, durable nonce retention, replay-set continuity through migration, at-use revocation and receipt invalidation, quorum/reconfiguration semantics, and technical prevention of privileged bypass. These gaps block provisioning. This v2 text does not implement them.

## 6. Normative protocol and identity requirements

The client SHALL authenticate a globally unique authority instance through a pinned cryptographic or workload identity. UID, GID, PID, root ownership, path, DNS name, endpoint, or possession of a socket are attributes only and are never sufficient identity. Same-UID and UID-0 substitution SHALL reject. No waiver can replace this predicate.

Every registry view SHALL bind authority identity, state ID, build, policy, protocol, key or workload measurement, endpoint attributes, predecessor, activation, expiry, status, monotonic registry epoch, checkpoint root, and issuing quorum. Clients SHALL enforce a configured maximum view age and a monotonic persisted high-water epoch. A validly signed older view, an equivocated view, a view absent from the required transparency/checkpoint history, or a view below local or witness high water SHALL reject. Registry freshness SHALL be checked at connection establishment and every defined use boundary.

Every request and response SHALL bind an unpredictable transaction ID and nonce, authenticated session/channel binding, original client identity, authority identity, state ID, action, canonical payload digest, policy/protocol versions, and expiry. Nonce uniqueness SHALL be enforced in a durable namespace spanning client and service restart, restore, session resumption, key rotation, compaction, and migration. A transaction ID is idempotent only for one exact request digest. Reuse with different content, cross-session replay, response splicing, or namespace rollback SHALL reject.

## 7. Provisioning and proxy requirements

A provisioning authorization SHALL be an exact-scope, expiring, single-use capability identified by an authorization ID. Consumption SHALL be an atomic compare-and-consume operation in a rollback-proof monotonic authorization ledger before genesis starts. Concurrent provisioners using the same capability SHALL produce exactly one successful consumption and at most one genesis; every other attempt SHALL reject. Failed or ambiguous consumption SHALL not restore usability. Reauthorization requires a newly approved ID and cannot erase the old event.

A proxy SHALL accept only a non-transferable delegation authenticated end to end and bound to original client, proxy, audience, authority instance, state ID, action, canonical request digest, policy/protocol versions, nonce/transaction ID, expiry, and delegation-chain digest. The authority SHALL validate every bound field and least-privilege scope. The proxy cannot rewrite audience, widen scope, choose authority/state, detach the client, or replay a delegation. Direct and proxied audit records SHALL preserve the full chain.

## 8. Ambiguous commit and nonce lifecycle

After any lost or ambiguous response, blind retry is forbidden. A status result is acceptable only if it is authenticated, linearizable with the write path, bound to the exact authority/state/transaction/request digest, and certified by the active quorum at or above the client's known registry and state high-water checkpoints. A certified committed result may be returned idempotently. A mere `not found`, stale replica answer, timeout, partial quorum, or uncertified negative is never proof of noncommit.

If no certified committed result exists, the state SHALL halt writes and remain unavailable until a separately authorized recovery proves continuity. The transaction ID and nonce remain consumed or indeterminate; neither may be reused. No operator may reclassify ambiguity as noncommit.

## 9. Replay continuity, migration, and rollback

The semantic replay set SHALL live for the full logical state lineage, not merely one physical database or state ID. Snapshot, compaction, restore, rotation, and migration SHALL preserve a cryptographic replay-set commitment, transaction/nonce consumption commitment, ledger root, generation/head, registry epoch, and predecessor linkage.

A successor state SHALL cryptographically commit the complete predecessor replay set and consumed transaction/nonce namespace before accepting traffic. Migration requires a terminal predecessor tombstone, an authorized successor identity, and a jointly certified transition checkpoint. The successor SHALL reject every semantic digest and nonce already consumed anywhere in the lineage. Missing, partial, inconsistent, or unverifiable continuity means permanent unavailability for that lineage; it never authorizes genesis or reset.

## 10. Revocation and quiescence

Revocation SHALL be append-only and checked at every authority use, not only issuance. A receipt SHALL bind a short, explicit validity boundary and revocation epoch/checkpoint. A receipt issued before revocation becomes unusable immediately at the next use boundary; cached or already-issued status does not bypass the recheck.

An operational stop is effective only after authenticated evidence accounts for and quiesces every controller process, worker, descendant, session, queue, retry, lease, proxy, and downstream consumer, and proves that pending receipts/capabilities cannot be used. Unreachable or unaccounted actors keep revocation incomplete and the system unavailable. Restart requires a new process/session epoch and reauthentication against current registry/revocation checkpoints. Marker deletion, local restart, or administrator assertion is not quiescence evidence.

## 11. Quorum, reconfiguration, and zero-rollback recovery

Before provisioning, a signed configuration SHALL define member identities, threshold, voting rules, fault model, maximum Byzantine/crash faults, geographic/administrative/failure-domain independence, key custody, durable checkpoint rules, and anti-equivocation evidence. A certificate is valid only from the exact active configuration and threshold at the relevant epoch. Conflicting certified statements freeze the state; numeric height alone never chooses a winner.

Reconfiguration SHALL use joint consensus with a certified transition whose old and new quorums overlap sufficiently to preserve the declared fault assumptions. Neither configuration may act alone across the transition boundary. Configuration epochs are monotonic, rollback-proof, and included in every registry, transaction, checkpoint, recovery, and audit proof. Disjoint reconfiguration, epoch rollback, or conflicting certificates permanently closes writes pending authorized recovery.

Recovery SHALL restore only the greatest non-conflicting checkpoint proved committed by the applicable configuration chain and independently retained high-water evidence. The complete ledger, replay set, nonce/transaction set, revocation state, registry/configuration epochs, and audit chain SHALL reproduce exactly. A valid lower checkpoint loses to known higher committed evidence; a higher attacker-signed but uncertified checkpoint is invalid. Missing or conflicting continuity means unavailability, never rollback, fabricated advancement, or new genesis. Rollback tolerance for committed state is zero.

## 12. Privileged operators and vulnerability exceptions

No break-glass, root, platform, database, backup, maintenance, security, or recovery role may reset high water, erase replay/nonce retention, alter quorum epochs, suppress or rewrite audit, disable revocation checks, mint a second genesis, or bypass identity/authorization predicates. These protections SHALL be technically enforced and tested using real privileged paths. RACI, policy, training, or tabletop evidence alone cannot pass this requirement. Emergency authority is limited to stop, isolate, revoke, and preserve evidence.

A vulnerability affecting authentication, authorization, freshness, monotonicity, durability, replay, revocation, recovery, audit integrity, cryptographic verification, or privileged-bypass resistance is non-waivable and blocks provisioning/use until fixed and independently verified. Other findings may have a signed, exact-scope, time-bounded exception only with independent Security and Safety concurrence, proved compensating controls, exploitation analysis, owner, remediation deadline, automatic expiry, continuous monitoring, and immediate stop conditions. Such an exception records ownership only and is never positive protocol evidence.

## 13. Remaining mandatory closed gates

The final canonical protocol schema and negative vectors, real controller clock/skew evidence, real-authority receipt lifecycle evidence, approved append-only audit/privacy/retention/legal-hold design, and exact complete real-authority campaign corpus remain unavailable. They correspond to six v1 requirements that Safety correctly held closed (`EA-006`, `EA-012`, `EA-013`, `EA-017`, `EA-018`, `EA-022`). Their absence is not a control pass.

The campaign SHALL include same-UID substitution; registry rollback/equivocation; concurrent authorization consumption; proxy audience/client/scope replay; crash at every persistence/response boundary; same-content nonce reuse after restart/restore/rotation/migration; predecessor replay after migration; receipt use after revocation; incomplete-quiescence cases; conflicting and reconfigured quorums; lower and maliciously higher checkpoint recovery; every privileged bypass path; vulnerability-exception expiry; canonical protocol mutation; clock faults; receipt process lifecycle; audit tamper/truncation; and source-body substitution. Every invalid case must reject, every declared valid control must succeed, and raw authenticated evidence must reconcile exactly.

## 14. Falsification and failure behavior

Every row in `external-authority-readiness-matrix.v2.json` has an explicit test method, pass criterion, fail-closed behavior, evidence state, and falsification condition. Any one falsification is sufficient to reject the applicable gate. Missing, unavailable, stale, unsigned, self-approved, scope-mismatched, test-double-only, unverifiable, or non-reproducible evidence is failure, not uncertainty that can be approved away.

Any source change requires new exact-head Safety and Metrology review. Any change to PR29 head/tree/parent, operations commit/tree/state, recovery blobs, source-body identity tuple, service identity/build/policy/protocol, or evidence corpus invalidates reuse of this packet.

## 15. Candidate conclusion

The v2 candidate maps every confirmed Safety blocker to non-waivable, testable, fail-closed requirements and explicitly separates implementation work from operational evidence. That is the full extent of `PASS_BOUNDED`. No external authority is deployed or verified; the positive path is test-double-only; all four named source bodies remain `UNAVAILABLE_UNVERIFIED`; Cycle70 Safety remains `REJECT`; Phase1 remains `IN_PROGRESS`; Vishnu and freeze remain `REJECTED`; Mahesh remains `DIGITAL_ONLY`; and capability certification remains `NONE`.

No GitHub, operations state, source, pull request, main branch, deployment, credential, permission, external message, external service, or physical system was written or changed.
