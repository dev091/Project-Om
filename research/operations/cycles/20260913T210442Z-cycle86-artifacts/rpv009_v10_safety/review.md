# Independent Safety review — RPV-009 v10

## Disposition

**REJECT** for bounded synthetic Safety acceptance. The exact published evaluator is reproducible, but five fresh blocking gaps remain. This result does not execute an external authority, deploy/provision anything, authenticate source bodies, close RPV-009, or promote any Phase 1 gate.

## Immutable target and authentication

- Repository: `dev091/Project-Om`
- Exact completion commit: `54aebd52e38964554e1d9b809316f5e66f17262d`
- Exact completion-state blob: `72525a67f4de1b51b184645fcef51ec4d9bc2e7b`
- Artifact prefix: `research/operations/cycles/20260913T200520Z-cycle85-artifacts/rpv009_v10`
- Exact manifest blob: `e908738e90e69db3b08c9348c26fa78c66b97cd7`
- Exact result blob: `b3942817c5be8f39e4f71bdfe85ae56c76caaa32`
- Target identities: **17/17 PASS** (16 payloads plus non-circular manifest).
- Manifest payload byte counts and SHA-256 values: **16/16 PASS**.
- Manifest SHA-256: `a52a7f48803ffb7a29482d3d31986d07ed85bb88dacb3f650c6c2eefbc145b84`.

GitHub returned the named commit, state blob, artifact paths, and Git blob IDs. Every downloaded payload was byte-counted, SHA-256 checked against the exact manifest, and Git-blob recomputed. No caller-supplied authentication flag was trusted.

## Exact replay

The published `matrix.json` was executed twice against the exact `evaluator.py`:

- Replay 1: **120/120 PASS**, 22,584 bytes.
- Replay 2: **120/120 PASS**, 22,584 bytes.
- Both receipts SHA-256: `3bd8b55fcdb5d31b24e65553b93c93f8f1cdc6baa2a5dc149416f6a41895fcb8`.
- Receipts were byte-identical to each other and to the published replay.
- Published counts remained operational **0**, external-authority **0**, deployment **0**, provisioning **0**.

This confirms deterministic execution of the declared matrix. It does not establish that the closed matrix is scientifically or institutionally sufficient.

## Fresh independent checks

Thirteen fresh cases were executed: eight met their expectation, four invalid states were accepted, and one unsupported-platform condition raised an untyped exception. False rejects among the five distinct valid controls were **0**.

Passing fresh checks included canonical packet acceptance, duplicate-key rejection, noncanonical-byte rejection, prompt FIFO rejection, regular-file read, descriptor-bound write on this Linux host, foreign-sentinel preservation, and root-descriptor rename pinning.

### Blocking findings

1. `C86-V10-B01` — **Safety/Metrology lifecycle contradiction.** An exact packet is accepted while Safety is `REJECT` and Metrology start, result, and publication records are all present. Calling the result `BLOCKED` does not undo that executed-review lifecycle. The contract requires no Metrology start before an exact-target Safety pass.

2. `C86-V10-B02` — **Revocation subject mismatch.** Accepted credential/root identities are `fixture-leaf-v10` and `fixture-root-v10`, while revocation evidence names `fixture-leaf-v9` and `fixture-root-v9`. The accepted `NOT_REVOKED` proofs therefore do not bind the credential/root under review.

3. `C86-V10-B03` — **Link count is not provenance.** After an outside-root hardlink name is removed, `st_nlink` becomes one while a retained outside write descriptor can still author the inode. `safe_read` accepted those outside-descriptor-authored bytes. Repository/operations-backed immutable body identity is still required; local link count cannot authenticate origin.

4. `C86-V10-B04` — **No immutable publication-to-consumption handoff.** `safe_write` returns no descriptor/inode/content identity. After publication, a same-UID pathname replacement was accepted by `safe_read` as ordinary evidence. The protocol itself lists after-publication races as unestablished, so this remains a blocking gap rather than a closed property.

5. `C86-V10-B05` — **Untyped portability failure.** The implementation directly requires Linux `O_TMPFILE`, `linkat(AT_EMPTY_PATH)`, and `/proc/self/fd`. Simulating a Python host without `O_TMPFILE` produced `UNHANDLED_AttributeError`, not a typed fail-closed unsupported-host result. Valid-write evidence therefore remains platform/filesystem dependent.

## Required remediation and retained gates

Create a separately versioned v11 candidate that binds revocation records to exact credential/root identities; rejects Metrology lifecycle records unless exact-target Safety PASS exists; stops treating `st_nlink==1` as source provenance; carries immutable publication identity through consumption; and performs explicit platform/filesystem capability gating with typed outcomes and valid controls. Then publish the exact completion head before a new independent Safety review.

Retained states: `RPV-009 OPEN_BLOCKING_OPERATIONAL`; System Safety/Vishnu/freeze `REJECTED`; external authority `NOT_DEPLOYED_NOT_VERIFIED`; positive path `TEST_DOUBLE_ONLY`; Phase 1 `IN_PROGRESS`; Mahesh `DIGITAL_ONLY`; Metrology `BLOCKED`; capability certification `NONE`.

Operational executions, external-authority calls, deployment actions, provisioning actions, credential accesses, permission changes, external messages, physical actions, and gate promotions were all **0**.
