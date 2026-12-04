# Cycle 62 trusted PR verifier architecture decision

Task: `phase1-brahma-water-trust-boundary-1/ai_for_science::principal_investigator`  
Runtime: `20260912T205737Z-pr22-trust-boundary-design`  
Decision time: `2026-09-12T21:12:57Z`

## Decision

**PR22-B01 remains blocked for the repository Python loader.** With its current inputs—caller-selected local repositories, Git objects, refs, origin strings and bytes—the loader cannot distinguish a GitHub-published authority from a locally minted sibling. Any accepting predicate over those inputs accepts both worlds when the attacker reproduces the same local observations. A local positive-control commit therefore cannot establish remote publication or an exact pull-request identity.

A fail-closed **two-layer gate** is feasible now without creating credentials:

1. A trusted orchestration verifier invokes the already-authorized GitHub connector itself. It ignores caller-supplied PR metadata and queries repository ID `1362058380`, owner/name `dev091/Project-Om`, and exact PR `22`; it then authenticates the exact commit, tree, parent and trusted path entries at the live GitHub boundary.
2. The repository loader independently checks local objects, bytes, Git modes and descriptor-relative filesystem identity. It may return only `LOCAL_CONSISTENCY`.
3. A gate aggregator running inside the same trusted orchestration boundary may return `PASS` only when a fresh `REMOTE_AUTHENTICATED` result and a `LOCAL_CONSISTENCY` result have the same target tuple and evidence digest. An unsigned serialized verifier result is an audit record, not transferable authentication.

If the authenticated verifier is unavailable, outside the live trusted boundary, stale, or missing any required field, the status is `UNAVAILABLE_UNVERIFIED` and cannot become `PASS`. This deliberately avoids claiming that the local loader itself authenticates GitHub.

## Formal indistinguishability bound

Let `L` be every observation available to the current loader: local commit/tree/blob bytes, local refs, local ancestry, working-tree files and local Git configuration. Construct two worlds with identical `L`:

- `W_pub`: GitHub PR 22 publishes authority commit `A` for target `T`.
- `W_forge`: GitHub does not publish `A`; an attacker locally creates the same or a sibling commit/ref/origin representation and supplies it to the loader.

Because the loader receives the same `L`, every deterministic local predicate `P(L)` has the same result in both worlds. If it accepts `W_pub`, it accepts `W_forge`; if it rejects `W_forge`, it must also reject the positive control. Randomness does not add information about GitHub. A new trusted observation is therefore necessary: a live authenticated GitHub response, or cryptographic evidence rooted in a key/trust root already outside attacker control.

## Candidate mechanisms

### A. Live authenticated GitHub metadata inside the verifier boundary — conditionally available

Current authorized capability: **yes at ChatGPT orchestration/review time; no inside the Python loader**. The connected GitHub action can read the private repository and returned live PR 22 as open, draft, unmerged, one commit/three changed files, head `7ed090e40f0c3afd0246f72adfc92556e2c6ba39`, base/direct parent `c60e3c73caf693f6698973698999481d97a4a042`, repository ID `1362058380` and head repository `dev091/Project-Om`. The exact head commit independently binds tree `17705a04a057e6551ab8f560589b62e6320a89a6`.

Required new authority for in-loader use: a narrowly scoped read-only GitHub App installation or equivalent credential broker callable by the loader, with repository contents and pull-request read access. That is not currently authorized and would introduce credential lifecycle work. The existing connector credential must remain inside its connector boundary.

Replay/freshness: a normalized result expires after a configured maximum age (recommended 5 minutes for a decision cycle) and must be followed by a final live re-observation immediately before gate disposition. `ETag` can reduce polling but is not a signature; it is valid only for the identical endpoint/parameters and trusted authenticated channel. Closed, merged, non-draft, moved-head, renamed-repository, API error or missing-field observations reject or remain unverified.

Falsification: demonstrate that a caller can inject PR metadata without a live connector call, that `/repos/dev091/Project-Om/pulls/22` returns a different head/state, that commit/tree/parent/path entries mismatch, or that a stale response still yields `PASS`.

### B. Detached attestation with a previously pinned key — not currently available

Security shape: canonical verifier statement signed by a dedicated review key; loader verifies the signature against a public key pinned before the candidate and applies key ID, validity and revocation policy.

Missing authority: Project Om has no pre-pinned review public key, key ceremony, signer, rotation/revocation record or protected signing service in the inspected evidence. Minting a key beside the attestation is caller-controlled and proves nothing. Establishing these items is a new credential/trust-root action and is out of scope for this task.

Replay/revocation: the statement must bind a nonce or gate cycle, `issued_at`, `expires_at`, exact target tuple and evidence digest. A trust-set version must define `not_before`, `not_after`, `revoked_at` and replacement keys. Old signatures after the revocation cutoff reject. Offline verification cannot establish current PR state after the signed horizon.

Falsification: replace key ID or payload, sign with an unpinned key, replay after expiry, use a key after revocation, or rotate keys without a statement signed by an already trusted key/root.

### C. GitHub artifact attestation / OIDC / immutable API evidence — not currently available for PR22

GitHub artifact attestations cryptographically bind an artifact digest to repository/workflow/commit OIDC claims. No PR22 attestation or authorized workflow producing the required custom authority statement was found. Generation requires workflow changes and `id-token: write` plus `attestations: write`; private-repository availability also depends on GitHub Enterprise Cloud. Those permissions and plan facts are not established here.

Even when present, a normal build-provenance attestation does not by itself bind exact PR number and current open/draft/unmerged state. The predicate and verification policy must add those fields or pair the attestation with a live PR query. Private-repository attestations use GitHub's Sigstore instance without a public transparency log, so verification depends on GitHub availability/trust.

Replay/revocation: bind artifact digest and exact source commit, verify issuer/workflow/repository identity, enforce an observation horizon, and re-query mutable PR state. Treat deletion or unavailable attestation as `UNAVAILABLE_UNVERIFIED`, not success.

Falsification: valid attestation for the wrong repository/workflow/commit/artifact; attestation issued by a pull-request-controlled workflow; PR number omitted; stale attestation reused after head/state change; or verifier policy accepting an unsigned bundle.

### D. Two-layer external-review/local-loader semantics — available and recommended now

The existing authenticated connector can produce `REMOTE_AUTHENTICATED` only while the trusted reviewer/controller directly holds the response. The local loader can produce `LOCAL_CONSISTENCY` after checking exact Git objects and safe filesystem state. The controller compares the two. Persisted operations JSON and Git commits preserve evidence but must be re-authenticated remotely before later reuse; their local presence alone is not authority.

Required new authority: none for a task-scoped Council gate using the existing connector. A reusable autonomous Python verifier would still require an approved credential broker or pre-pinned attestation key. The interface schema is in `trusted-pr-verifier.v1.schema.json`.

Replay/revocation: never promote a previous cycle's remote result. Re-run the live query per gate decision, include a nonce, enforce `expires_at`, and perform a final head/state check. Any changed tuple invalidates the correlated local receipt.

Falsification: a persisted unsigned record alone yields `PASS`; the controller accepts mismatched evidence digests; a local result is relabeled remote; or a remote observation survives beyond expiry/head change.

## Status and decision vocabulary

- `LOCAL_CONSISTENCY`: exact local commit/tree/parent, path blobs, Git modes and same-handle bytes passed. It says nothing about GitHub publication.
- `REMOTE_AUTHENTICATED`: the trusted verifier itself made a live authenticated GitHub observation and all required fields matched.
- `UNAVAILABLE_UNVERIFIED`: verifier, credential boundary, fields, attestation, freshness or source evidence is missing. Never promotable to `PASS`.
- `STALE_UNVERIFIED`: evidence was once authenticated but exceeded its horizon or lacks a final recheck. Never promotable to `PASS`.
- `MISMATCH_REJECTED`: a required exact identity or state differs.
- `REVOKED_REJECTED`: issuer/key/policy/authority was revoked.
- `PASS`: aggregator-only disposition requiring fresh `REMOTE_AUTHENTICATED` plus matching `LOCAL_CONSISTENCY`; neither layer can self-assign it.

## Filesystem closure required independently of B01

For every target and authority path, obtain the authenticated Git tree entry and require mode `100644` (or an explicit allowlist). Open the repository root once, traverse every component descriptor-relative with `openat2(RESOLVE_BENEATH|RESOLVE_NO_SYMLINKS|RESOLVE_NO_MAGICLINKS)` where supported, otherwise iterative `openat(..., O_NOFOLLOW|O_DIRECTORY)` for parents and `openat(..., O_NOFOLLOW)` for the final file. Compare `fstat` type and executable bits to the Git mode, then hash/read bytes from that same open descriptor. Recheck stable device/inode metadata if a fallback cannot provide kernel-enforced resolution. Authority paths receive the same treatment.

## Gate impact and next ready work

PR #22 remains **REJECTED** for trust acceptance; no source candidate is published by this task. Phase 1 remains `IN_PROGRESS`; Vishnu/freeze remains `REJECTED`; Mahesh remains `DIGITAL_ONLY`. Four historical external source bodies remain `UNAVAILABLE_UNVERIFIED`.

The next genuinely ready code task is a separately versioned B02/B03 filesystem-hardening candidate (mode comparison plus no-symlink descriptor traversal), which does not depend on solving remote publication. B01 may advance only as a Council/orchestration two-layer gate using the existing connector, or after explicit approval of a credential broker or pre-pinned attestation trust root. Independent Safety must challenge the exact resulting head before Metrology begins.

