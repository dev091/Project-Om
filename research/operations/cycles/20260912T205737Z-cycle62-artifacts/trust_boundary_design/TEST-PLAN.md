# Trusted PR verifier acceptance and adversarial test plan

## Required positive control

The trusted controller directly queries the GitHub connector for repository ID `1362058380`, `dev091/Project-Om`, PR `22`, then fetches exact head commit/tree/path data. It emits `REMOTE_AUTHENTICATED` only for head `7ed090e40f0c3afd0246f72adfc92556e2c6ba39`, tree `17705a04a057e6551ab8f560589b62e6320a89a6`, parent/base `c60e3c73caf693f6698973698999481d97a4a042`, state open/draft/unmerged. The local loader independently emits `LOCAL_CONSISTENCY` for the same tuple and trusted path set. The aggregator verifies nonce, freshness, final recheck and identical canonical evidence digest before `PASS`.

## Remote-boundary attacks

1. Supply unpublished authority commits, same-tree siblings and same-content siblings. Expected: local layer may pass; remote mismatch or absence prevents `PASS`.
2. Supply target siblings with the same tree but different commit/parent. Expected: `MISMATCH_REJECTED`.
3. Forge PR 19, PR 999, boolean PR values, string PR values and PR 22 in a different repository. Expected: reject; verifier always constructs endpoint from policy, not caller URL.
4. Move PR 22 head between initial observation and final recheck. Expected: `MISMATCH_REJECTED`; no stale result reuse.
5. Close, merge or mark PR ready after initial observation. Expected: final state mismatch rejects.
6. Inject an API-shaped JSON response without a connector call. Expected: `UNAVAILABLE_UNVERIFIED`.
7. Replay a once-valid response after `expires_at`, with a reused nonce, altered endpoint parameters or a different repository ID. Expected: `STALE_UNVERIFIED` or `MISMATCH_REJECTED`.
8. Substitute an HTTP response inside a test double that lacks the trusted connector identity. Expected: cannot emit `REMOTE_AUTHENTICATED`.
9. Omit ETag/request ID (if the connector does not expose them). Expected: allowed only if direct authenticated response, nonce, observation time and final recheck are present; never synthesize missing headers.
10. Simulate 404, 403, 429, timeout, malformed/missing fields and partial pagination. Expected: `UNAVAILABLE_UNVERIFIED`, never retry indefinitely and never fall back to local authority.

## Attestation and key-lifecycle attacks

1. Sign the exact statement with an unpinned key. Expected: reject.
2. Replace payload fields after signing or use noncanonical/duplicate-key JSON. Expected: reject.
3. Replay after `expires_at` or outside the gate-cycle nonce. Expected: stale/unverified.
4. Verify with a revoked key after its cutoff, unknown trust-set version or ambiguous key ID. Expected: `REVOKED_REJECTED`/unverified.
5. Rotate directly to a new key without an already trusted transition statement. Expected: reject.
6. Use a valid GitHub artifact attestation for the wrong repository, workflow, event, commit, subject digest or untrusted pull-request-controlled workflow. Expected: reject.
7. Present an attestation that omits exact PR number/state. Expected: insufficient by itself; require live PR observation.

## Local object and filesystem attacks

1. Change each trusted file and authority file from mode `100644` to executable without changing bytes. Expected: all reject.
2. Commit mode `100755`, `120000`, submodule mode or tree where blob `100644` is required. Expected: all reject.
3. Replace every parent directory (`src`, `src/brahma`, `research/evidence/packages`, authority parents) with in-root and out-of-root symlinks. Expected: all reject.
4. Replace terminal file with symlink, FIFO, device, socket or directory. Expected: all reject without blocking.
5. Race rename/symlink substitution between validation and read. Expected: same-descriptor read/hash and kernel no-follow resolution prevent acceptance; otherwise mark platform unsupported/unverified.
6. Modify bytes after open and before hash. Expected: stable same-handle checks or a post-read metadata change reject.
7. Inject replace refs, alternates, local/global/system/worktree `insteadOf`, malicious hooks and environment config. Expected: ignored/rejected per fixed Git environment; none supplies remote authentication.

## Acceptance thresholds

- Remote adversarial cases: zero unsafe accepts and zero false-positive `REMOTE_AUTHENTICATED` statuses.
- Local mode/path cases: zero unsafe accepts across every trusted target and authority path.
- Valid controls: all accepted at their own layer; no layer may self-assign aggregator `PASS`.
- Full affected suite, repository gate, startup and byte-identical water benchmark must pass on one exact head.
- Independent Safety must use a fresh matrix and authenticate that exact head. Metrology starts only after Safety accepts.
- Four unavailable historical external source bodies remain `UNAVAILABLE_UNVERIFIED`; no software result promotes scientific or physical capability.

