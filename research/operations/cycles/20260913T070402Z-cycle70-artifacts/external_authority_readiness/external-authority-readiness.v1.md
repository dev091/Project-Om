# External Monotonic Authority Readiness Contract v1

## 1. Decision scope and immutable target

This document is a deployment-free readiness specification for a future real external monotonic authority on the PR29 source/run trust path. It does not authorize or perform provisioning, verification against a real service, credential creation, permission changes, network changes, deployment, or operation of any physical system.

The specification is bound to:

- source operations commit: `a4f87e21edceee19606d31a008d61b87c1587bd6`;
- PR29 exact head: `ad4f55ca571ffc5f08d68ed647dc33a57a35d058`;
- exact tree: `a04dfcd2a47b10b0bd5d232f5a9bb644859fb906`;
- sole parent (PR28): `88f0617d4c6bed4fe08c279a6e823f4cc19a480c`;
- runtime ID: `20260913T070402Z-external-authority-readiness`;
- task: `phase1-brahma-water-external-authority-readiness-1`;
- role: `safety_ethics_governance::synthesizer`.

Disposition in this document is about readiness-document completeness only. `PASS_BOUNDED` must not be read as authority readiness, provisioning approval, deployment success, production trust, PR acceptance, scientific validation, or capability certification.

## 2. Current evidence and hard limits

The retained exact-head Safety outcome is `PASS_BOUNDED`: 32/32 retained invalid cases rejected, 17/17 fresh invalid cases rejected, and 12/12 combined controls accepted, with zero unsafe accepts and zero false rejects. The corrected Metrology outcome is `PASS_BOUNDED`: 31/31 Safety artifacts verified; focused 18/18, affected 35/35, full 255/255, startup 3/3, and water suites 30/30 passed; replayed water bytes were identical.

Those results demonstrate bounded software behavior only. The following limits are authoritative:

- No external authority is deployed or verified.
- The positive control is test-double-only.
- Four missing source bodies remain `UNAVAILABLE_UNVERIFIED`.
- There is no scientific, physical, or capability certification.
- The earlier rejected Metrology record remains rejected and is not relabeled. Existing rejections and bounded status for PR acceptance, Phase 1 completion, Vishnu, Mahesh physical capability, freeze, CI, production trust, and deployment are preserved.

Consequently, all real-authority evidence identified below is either `REQUIRED_PRE_PROVISION` or `REQUIRED_DURING_AUTHORIZED_VERIFICATION`; it is not claimed to exist.

## 3. Normative gate language

`MUST`, `MUST NOT`, `SHALL`, and `SHALL NOT` are mandatory. A failed, missing, stale, ambiguous, or unverifiable mandatory item closes the gate. No test double, local journal, operator assertion, timestamp refresh, retry, or availability exception may substitute for external-authority evidence.

There are three distinct gates:

1. **Design gate**: this contract and its matrix are complete and internally testable.
2. **Provisioning-authorization gate**: all pre-provision evidence exists, is independently approved, and is bound to the exact source and authority design.
3. **Operational-verification gate**: after separately authorized provisioning, all verification tests pass against the uniquely identified real authority and produce immutable evidence.

This work evaluates only gate 1. Gates 2 and 3 are closed.

## 4. Trust boundary

### 4.1 Trusted only if independently established

The future trusted computing base consists of the controller host kernel and boot chain; the fixed controller process; the external authority service and its durable state quorum; the authority signing/key boundary; the approved provisioning and recovery operators acting under separation of duties; the immutable audit store; and the registry that binds the authority identity, policy, protocol, and `state_id`.

Each element is trusted only after its identity, integrity, authorization, and current non-revoked state are evidenced. Physical location or root ownership alone is not proof of service identity.

### 4.2 Untrusted inputs and actors

Candidate repository contents, caller-supplied state roots, caller clocks, caller anchor or observation bytes, local repair/bootstrap requests, local audit-mirror contents, network/IPC payloads, timestamps as replay identity, process IDs by themselves, inherited fork memory, retries, and operator prose are untrusted. The candidate process may request a compare-and-advance but may not provision, reset, repair, select, or roll back authority state.

The local journal and seal are an audit mirror, not the monotonic source of truth. Loss, rollback, or deletion of the mirror must never cause external state to reset or a prior semantic digest to become acceptable.

### 4.3 Boundary crossing

The only authorization-bearing runtime boundary is an authenticated, bounded request from the fixed controller process to the registered authority, followed by an authenticated exact response. Authority success is not established until the authority has durably and linearly committed the transition. A response that is missing, malformed, unauthenticated, mismatched, oversized, late, or ambiguous is failure.

## 5. Immutable authority identity

Before provisioning, an approved authority identity record SHALL bind at least:

- globally unique `authority_instance_id` and immutable `state_id`;
- protocol name/version and canonical encoding profile;
- policy digest binding the authorized repository, pull request lineage, head/tree/parent, controller anchor, allowed transition kinds, and client identity;
- reproducible service build digest, source revision, dependency lock/SBOM digest, and independently verified release signature;
- public verification-key fingerprint and key algorithm, or an equivalent hardware/workload identity whose verifier is pinned by the client;
- host/workload attestation policy and expected measurement set;
- endpoint identity, controller UID/GID or workload identity, and filesystem/socket ownership and mode where Unix IPC is used;
- activation time, expiry/review time, status, predecessor identity, and non-rollback migration checkpoint;
- approving change record and named accountable owner roles.

The identity record SHALL be immutable, signed by the authorization quorum, retained independently of the authority, and checked on every connection or verified session. Mutable labels, DNS names, socket paths, PID, UID, or root ownership are locators/attributes, not sufficient unique identity.

### Current exact-source gap

The inspected exact-source client uses the fixed Unix socket `/run/project-om-controller/cycle68-pr28/monotonic-authority.sock`, checks that the socket and peer are UID 0 with restrictive mode, and requires an exact canonical response. `SO_PEERCRED` proves the peer UID for that connection; it does not distinguish the authorized authority from another root-controlled process. The request also has no session nonce and the response has no authority signature or immutable instance identifier.

Therefore provisioning SHALL NOT be authorized until one of these is approved and evidenced:

1. a reviewed source revision pins and verifies a unique cryptographic/workload authority identity and request/session binding; that revision receives new exact-head Safety and Metrology review; or
2. a formally accepted residual-risk decision defines the entire controller root/kernel domain as the authority identity, documents why root-peer substitution is in scope of the trusted boundary, and is approved by the security owner and independent reviewer.

Option 2 does not convert UID 0 into cryptographic identity and must be recorded as a residual limitation. No such approval is available in this readiness run.

## 6. Provisioning authorization contract

No operator may provision until an immutable authorization packet is complete. It SHALL include:

- exact design/version and source bindings from section 1;
- the authority identity record and protocol/policy digest;
- threat model, data classification, retention schedule, recovery design, verification plan, and rollback-prohibited migration plan;
- least-privilege client, administrator, auditor, backup, and recovery role definitions;
- two-person approval by a service/security owner and an independent safety/governance reviewer; the requester, provisioner, verifier, and approver may not collapse into one identity;
- scoped environment, resources, budget owner, maintenance window, expiry/review date, and stop conditions;
- key ceremony and escrow instructions that never expose private key material in evidence;
- named incident commander and revocation authority;
- explicit acknowledgment that a source or policy binding change invalidates prior approval and requires re-review.

Approval MUST be machine-verifiable, signed, time-bounded, non-self-approved, and linked to an immutable change record. Absence or mismatch is a hard stop. The packet authorizes only a later bounded provisioning action; it does not authorize deployment in this task.

## 7. Transport and authentication

The future channel SHALL satisfy all of the following:

- fixed endpoint selection outside candidate control;
- secure ancestors with no symlink traversal; socket is a real Unix socket, owned by the approved identity, with no group/other permission;
- authenticated server identity tied to section 5, authenticated client workload identity, and authorization limited to the single registered `state_id` and action set;
- confidentiality where payload metadata classification requires it, and integrity/authenticity in every case;
- canonical UTF-8 JSON with duplicate-key rejection, strict types, bounded request/response sizes, and no trailing or alternate representation accepted;
- connection, read, and total transaction deadlines; the current client deadline is two seconds and responses are bounded to 65,536 bytes;
- exact response binding to the request, authenticated session, authority identity, transaction identifier/nonce, and committed ledger position;
- no downgrade, unauthenticated fallback, test-double fallback, alternate socket, caller-selected endpoint, or local-only success path.

If the exact source is retained unchanged, its UID-only peer check and exact echo are the maximum client-enforced authentication. The unique-identity and nonce requirements above remain unmet unless the approved trust boundary accepts that limitation. A proxy must not be treated as end-to-end authority authentication unless its identity and delegation are pinned and audited.

## 8. Monotonic counter and journal semantics

The authority SHALL implement a linearizable compare-and-advance operation partitioned by immutable `state_id`. The request contract is:

```text
action = "compare-and-advance"
state_id = immutable registered identifier
previous_generation = exact non-negative integer (boolean forbidden)
previous_head_sha256 = exact 64-character lowercase SHA-256 hex
next_generation = previous_generation + 1
next_head_sha256 = SHA-256(canonical journal-entry body)
semantic_digest = exact 64-character lowercase SHA-256 hex
kind = "accepted" | "revoked"
request_nonce / transaction_id = unique session-bound value (required by readiness contract)
```

The entry body is the canonical mapping of `digest`, `generation`, `kind`, and `previous`; its SHA-256 becomes the next head. The authority SHALL atomically verify the full previous tuple, validate policy and caller, reject a previously seen semantic digest, durably append exactly one next entry, advance generation/head exactly once, and only then acknowledge success.

For a single previous tuple, no two conflicting successors may commit. Concurrent identical requests yield exactly one advance; all others are explicit non-success or a safely resolvable idempotent result tied to the same transaction ID. A lost response after commit is an ambiguous outcome and MUST fail closed until a read-only, authenticated transaction-status/checkpoint query proves the committed result. Blind retry must not create a second transition.

The service SHALL never accept caller-selected genesis, generation skips, head substitution, unknown kind/action, cross-`state_id` operations, reused nonce/transaction ID with different content, or schema/type drift. Wall time is audit metadata, never the monotonic ordering primitive.

## 9. Rollback and replay prevention

- The genesis tuple and `state_id` are established once by the authorized ceremony and recorded in at least two independent immutable locations.
- Every committed digest remains in the replay set for the complete state lifetime, including after rotation, restore, compaction, or migration.
- Snapshots are subordinate to a signed high-water checkpoint. A restore whose generation/head is below or conflicts with any surviving checkpoint or quorum member is rejected.
- Deleting/recreating local state, authority databases, containers, volumes, or socket files cannot recreate genesis for an existing `state_id`.
- Reprovisioning the same `state_id` requires continuity proof from the latest agreed signed checkpoint. If continuity cannot be proved, the state stays unavailable.
- A new `state_id` requires explicit migration authorization, a terminal tombstone on the prior identity, client-policy update, new exact-source review if bindings change, and prevention of fallback to the old state.
- Fresh timestamps do not create a new semantic identity. The existing semantic digest excludes `accessed_at`; a semantically identical observation remains replayed.
- Local mirror journal/seal rollback, coordinated rollback, deletion, or replacement never overrides the authority high-water state.

## 10. Revocation and rotation

Revocation events are append-only, authenticated administrative actions with reason, scope, actor, approval, effective time, and previous/next checkpoint. Revocation is fail-closed and cannot be undone by deleting a local marker. Reinstatement, if policy permits it, requires a new identity and authorization; it must not erase history or reuse a revoked key/nonce/state generation.

Client credentials, service keys, workload identities, build identities, and operator access SHALL be independently revocable. Rotation SHALL preserve the full ledger, replay set, state ID, and high-water checkpoint; prove predecessor-to-successor continuity; overlap only for a defined verification interval; and end with evidence that the predecessor can no longer authenticate.

The current software's pre-issuance revocation marker can classify an unseen semantic digest as revoked, and a seen digest is already one-shot. It does not demonstrate immediate external invalidation of an already issued in-process receipt. Until a reviewed implementation or an approved stop/restart procedure closes that gap, incident response MUST stop the controller, invalidate its process epoch/credentials, and fail closed. This limitation is a pre-provision decision item, not a verified control.

## 11. Availability and fail-closed behavior

Authority absence, refused connection, timeout, partition, peer mismatch, failed attestation, expired/revoked identity, malformed or oversized response, journal disagreement, storage uncertainty, quorum loss, split brain, clock failure affecting freshness, or ambiguous commit SHALL produce no authenticated receipt and no downstream authority.

There is no availability bypass. Local journal contents, cached success, stale receipt, test-double output, operator override, or alternate service cannot promote `LOCAL_CONSISTENCY_PENDING_REMOTE_AUTH` to `REMOTE_AUTHENTICATED`. Retry uses bounded backoff and remains non-authoritative. Alerting may report degraded availability but may not relabel failure as success.

Service objectives and capacity limits must be explicitly approved before provisioning. They are operational targets, not permission to fail open.

## 12. Clock, nonce, and process binding

- The controller's observation clock source SHALL be identified, UTC-synchronized, monitored, and not caller supplied. Future-dated or older-than-300-second observations fail under the current contract.
- The authority orders writes by generation/head, not wall clock. It records its own trusted timestamp only for audit.
- Every session/request SHALL carry a cryptographically strong unique nonce or transaction ID bound into the authenticated request and response. Reuse with different content, cross-session response replay, and response splicing fail.
- Because the exact client lacks such a nonce, either a reviewed client change or the residual-risk decision in section 5 is required before provisioning.
- Issued observation/package receipts remain bound to issuing OS PID, module-local process epoch, object identity, and issuance digest. Fork children, nested children, PID/epoch mismatch, module restart, registry loss, and copied/wrapped receipts fail.
- PID is a defense-in-depth attribute, not an identity authority. PID reuse alone cannot restore an epoch or receipt registry.

## 13. Audit and retention

The authority SHALL emit append-only audit events for successful and rejected requests, authentication failures, policy decisions, admin access, provisioning, configuration changes, key events, rotations, revocations, backups, restores, reconciliation, and shutdown/startup. Each event binds authority/state identity, protocol/policy/build version, authenticated actor/workload, request/transaction digest, before/after generation and head where applicable, outcome/reason, trusted time, and prior-event/checkpoint linkage.

Logs MUST exclude secrets and private key material. An independent immutable store SHALL receive signed checkpoints and audit events. Access to audit data is least-privilege and itself audited. Before provisioning, accountable governance and records owners SHALL approve an explicit retention period at least as long as the evidence/state lifecycle plus applicable incident, legal-hold, and investigation needs. No numeric retention period is asserted here because none was authorized. Expiry, deletion, and legal hold must be testable and must never delete replay/high-water information required to prevent rollback.

## 14. Disaster recovery without rollback

Recovery SHALL prioritize integrity over availability:

1. freeze writes and obtain independent high-water statements from surviving replicas, immutable audit checkpoints, and backup metadata;
2. authenticate and compare state ID, authority identity, generation, head, ledger root, replay-set commitment, and policy/build versions;
3. select a recovery point only when it equals the greatest non-conflicting committed checkpoint established by quorum/independent evidence;
4. restore into an isolated environment, verify the full chain and replay set, and run rollback/replay tests;
5. authorize cutover under two-person control, rotate affected credentials, publish a signed successor checkpoint, and preserve the incident record;
6. refuse service when high-water evidence is missing, conflicting, or indicates a lower restored state.

Backups must be encrypted, authenticated, versioned, independently access-controlled, restore-tested, and incapable of silently overwriting newer state. A total loss without continuity proof results in permanent unavailability for that `state_id`, not genesis recreation. Recovery time and recovery point targets cannot override this rule; effective rollback tolerance for committed monotonic state is zero.

## 15. Threat assumptions

In scope are malicious or buggy candidate code; caller-controlled inputs; unprivileged local attackers; stale/malformed connector observations; replay and timestamp refresh; local journal/seal deletion or rollback; concurrency races; process fork/restart/PID reuse; response replay/splicing; compromised client credentials; unauthorized operators; partial writes; crash before/after durable commit; split brain; partition; backup rollback; authority replica loss; key rotation; and audit tampering.

The design assumes SHA-256 collision/preimage resistance, correct canonicalization, a trustworthy cryptographic library, and at least one independent non-rolled-back checkpoint/recovery witness. Catastrophic compromise of the controller kernel/root domain, authority signing/recovery quorum, or all independent checkpoints is not claimed to be tolerated. Detection or reasonable suspicion of such compromise forces revocation, shutdown, forensic preservation, and a newly authorized identity/state migration; it never permits continued authentication.

Denial of service may prevent progress but must not create authority. Scientific truth, source-body availability, physical execution, and model capability are outside this authority's remit.

## 16. Required verification campaign

All tests below are future work under separate authorization. Each run SHALL bind the real authority identity, build/policy/protocol digests, environment, exact client source, test inputs, raw outputs, timestamps, operator/verifier identities, and artifact hashes. Destructive recovery tests occur only in an isolated authorized non-production state ID.

### Identity and transport

- Accept the registered service/client identities and reject wrong service key, build measurement, workload identity, UID/mode, endpoint, state ID, expired identity, revoked identity, and policy digest.
- Demonstrate that a different root process at the socket cannot impersonate the registered authority, or retain the signed residual-risk acceptance if the entire root domain is the identity.
- Reject duplicate JSON keys, noncanonical JSON, invalid UTF-8, booleans as integers, unknown fields/actions/kinds, bad hash widths/case, truncation, trailing bytes, oversize response, partial response, timeout, and exact-field mismatch.
- Replay a valid response on another connection/request and splice fields from two responses; both reject.

### Linearizability and replay

- From a known checkpoint, issue at least 32 concurrent identical compare-and-advance requests: exactly one durable transition and no conflicting successor.
- Exercise distinct authorized requests under concurrency and linearize every success into one contiguous generation chain.
- Reject stale previous generation/head, generation skip, wrong next head, duplicate semantic digest with refreshed timestamp, nonce reuse with changed payload, cross-state request, and caller-selected genesis.
- Inject crashes before validation, before persistence, after persistence/before response, and during response. Prove no double advance; ambiguous results remain failed closed until authenticated status reconciliation.
- Roll back/delete/recreate local mirror state and separately restore an old authority snapshot. Neither permits replay or generation decrease.

### Revocation, rotation, and lifecycle

- Revoke unseen semantic input and prove it cannot authenticate after marker deletion; exercise the separately authorized path for invalidating already-issued authority/client identity.
- Rotate service and client identity while preserving state/head/replay continuity; prove old identity rejection and no fallback.
- Verify same-process receipt controls, then reject receipt mutation, construction, wrapping/copying, registry loss, epoch rotation, module restart, parent-to-child inheritance, repeated/nested forks, and PID/epoch mismatch.
- Start the production client with authority absent or unverified and prove no authenticated receipt is issued.

### Audit and recovery

- Reconcile every attempted transition and admin action to immutable audit events; prove missing, reordered, altered, or truncated events/checkpoints are detected.
- Restore the latest authenticated checkpoint and reproduce head/generation/replay set exactly; reject every lower or conflicting recovery point.
- Conduct a documented two-person recovery exercise, including quorum loss and total-continuity-loss cases; both remain unavailable rather than reset.
- Verify approved retention, legal hold, key custody, backup restore, alerting, and access-review controls without deleting monotonic evidence.

The campaign passes only with zero unsafe accepts and zero false rejects across declared valid controls, no unresolved ambiguous commit, exact audit reconciliation, and independent reproduction. A test skip, environment substitution, test double, unverifiable identity, or missing raw evidence is not a pass.

## 17. Acceptance evidence contract

### Required before any provisioning

1. Signed provisioning authorization packet and separation-of-duties record.
2. Immutable authority identity record and independent signature verification.
3. Approved architecture/trust-boundary diagram and threat model.
4. Final protocol/schema/canonicalization specification and negative vectors.
5. Reproducible build provenance, source/build digest, SBOM, vulnerability review, and release signature.
6. Key ceremony, custody, revocation, rotation, and incident-response plan.
7. Data classification, audit schema, retention/legal-hold approval, and independent log-store design.
8. Linearizability, crash-consistency, capacity, availability, and recovery test plans with explicit pass criteria.
9. Backup/restore continuity design and signed high-water witness/quorum design.
10. Resolution of the UID-only identity, missing nonce, ambiguous-commit reconciliation, and already-issued-receipt revocation gaps, with any source delta receiving new exact-head Safety and Metrology evidence.
11. Named operator RACI, training/qualification records, runbooks, maintenance/expiry schedule, and stop conditions.
12. Evidence that existing rejections and scope limitations remain unchanged.

### Required during a separately authorized real-authority verification

1. Provisioning/attestation receipt for the exact registered authority identity and state genesis.
2. Authenticated initial and final signed checkpoints.
3. Raw and summarized results for every section 16 test, including failures and retries.
4. Server/client/audit-store logs linked by transaction ID/nonce and reconciled to exact generation/head transitions.
5. Independent verifier reproduction and signed acceptance decision.
6. Credential and permission inventory showing least privilege and no test credentials or fallback enabled.
7. Rotation, revocation, backup, restore, split-brain, and disaster-recovery exercise evidence.
8. Final residual-risk register and explicit production authorization, if production use is sought.

No item in either list is claimed as available merely because it is specified here.

## 18. Falsification and automatic rejection criteria

Provisioning or verification is rejected if any mandatory evidence is missing, stale, self-approved, unsigned, not independently reproducible, or not bound to the exact authority/source/policy. It is also rejected if any of the following occurs:

- a nonregistered or substituted authority—including a same-UID impostor outside an explicitly accepted root-domain boundary—is accepted;
- authority absence, timeout, malformed response, ambiguity, partition, or audit failure produces an authenticated receipt;
- two conflicting successors commit from one previous tuple, generation decreases/skips, or a semantic digest is accepted twice;
- snapshot restore, deletion, reprovisioning, rotation, migration, clock change, or local-state rollback permits replay or genesis reuse;
- old/revoked identity authenticates, or revocation can be erased by marker/log deletion;
- response replay/splicing, nonce reuse, cross-state traffic, caller-selected endpoint/state/clock, or fork-inherited receipt is accepted;
- a success lacks durable commit or exact independent audit reconciliation;
- disaster recovery selects a point below/conflicting with known high water, or continuity loss triggers reset rather than unavailability;
- a test double is represented as real-authority evidence;
- target head/tree/parent, service build/policy/protocol, or approval scope changes without re-review;
- the four missing source bodies are described as verified, or any scientific/physical/capability, CI, deployment, PR acceptance, Phase 1, Vishnu, Mahesh physical, or freeze claim is inferred.

Any one criterion is sufficient for `REJECTED`. Remediation produces a new evidence set; prior rejected records remain immutable.

## 19. Operator responsibilities

The service owner maintains the design, capacity, patch and lifecycle plan. The security owner approves identity, authentication, key custody, threat treatment, and incident response. The safety/governance reviewer independently checks scope, failure preservation, and residual risk. The provisioner executes only the approved packet and records exact actions. The verifier must be independent of provisioning and retain raw results. The auditor controls independent evidence retention and access review. Recovery operators act under two-person control and may not lower high water. The incident commander may stop/revoke service but may not authorize rollback or bypass.

Every operator SHALL verify the active authorization, exact target/identity/policy, current non-revoked credentials, and stop conditions before action; use least privilege; protect secrets; record actual results including failures; halt on mismatch or ambiguity; and never repair/reset state ad hoc. No role may treat availability pressure as authority to fail open.

## 20. Readiness-document conclusion

The contract is complete enough to define testable, fail-closed prerequisites and falsification conditions. The readiness-document disposition is `PASS_BOUNDED`. This does not open the provisioning or operational-verification gates: required authorization and real-authority evidence are unavailable, no external authority is deployed or verified, and the positive control remains test-double-only.
