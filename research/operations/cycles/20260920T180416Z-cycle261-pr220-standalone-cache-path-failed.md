# Cycle 261 — canonical publisher recovery failed closed

- Cycle ID: `20260920T180416Z-cycle261`
- Task: `P1-T01`
- Actual specialist: `scientific_computing::computational_scientist`
- Runtime ID: `/root/cycle261_canonical_publisher_recovery`
- Runtime: `2026-09-20T18:04:16Z` to `2026-09-20T18:18:46Z`
- Outcome: **FAILED_CLOSED**
- Base: PR #2 revision `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- Prior validated operations checkpoint: `ae9ce6498203ab3ccca2a6f58200eb2c4c6e6e06`

## Preflight and ownership

The current execution plan, Phase 1 status, council roster, Research Council skill, operations contract, PR #2 workbench instructions, PR #3 integration plan, and current PR #1/#2/#3 heads were inspected before work. Exclusive ownership was clear for a fresh PR2-based recovery. PR #218 remained frozen; no existing feature head was overwritten.

Observed stable heads:

- `main`: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`
- PR #218: `9ebf106e0f1c99f0cc33845f7d66e814213e9c91`

PR #1/#2/#3 had no submitted reviews. Phase 1 remained `IN_PROGRESS`.

## Bounded implementation

The specialist implemented a common recursively key-sorted compact JSON serializer with exactly one trailing newline, repository blob read-back equality before dispatch, and a nested-key-order regression. Existing explicit scope remained 27 targets across six modules; no generic discovery or authenticating claim was added.

Local prepublication checks:

- syntax: PASS
- focused regression class: `9/9` PASS in `0.231s`

### Initial attempt

- Draft PR: #219
- Head: `6420bdac08dfae26d8af8245b4df7dadb6ffc858`
- Tree: `8ae65aac7a7e8ecfb4ff38470f4e01d13fd1e85a`
- Run: `35528247873`
- Job: `106124106684`
- Artifact: `10610247878`, 618,165 bytes
- Artifact SHA-256: `a0e83e6c5b65ce01e301886e7bb256a11f4e0c205f80de4d5bd133bc303a43d2`

Authority, registry, readiness, target agreement and focused seeds passed. The full repository gate passed 206 of 207 tests; the standalone verifier inherited the workflow-global diagnostic cache and failed internal verification. This attempt was retained and not relabelled accepted.

### Single recovery

- Draft PR: #220
- Frozen head: `dbc5193d2e451a23c61fbad33c19549e5cd1cb80`
- Tree: `908a43aaf9f8e98fb7ad6e92e3e5072997af4f5b`
- Manifest blob: `679dde15d7f92d02cfd7d7b4670a41310510be5c`
- Manifest SHA-256: `f1839400c9dcb7957abbc6af2de1bc2dc454f3e5a376f83be51b4d62d9e7216f`

Canonical repository-backed record chain, all verified byte-for-byte as recursively sorted compact JSON plus exactly one newline:

1. Authority commit `edbe65644b6ff036d870e8eb33a7e5cae9f8ec45`, blob `18487919b1b70f7a5b8475e779e53087a33d0204`, SHA-256 `87b8a5663bf82aca4270ad8a0d21cc92da72f5c9ad4147fde6e1d7298a8927db`.
2. Registry commit `295fa218bc60038664b25b3f27e29879271ae4c2`, blob `eb7f5775a1ce2ecdd907a68ae5d57c4256ef86fd`, SHA-256 `b72aaed5c5fdea3e63ae641eb97f8fba56c00acfb2b156fa84760cad528e11f2`.
3. Readiness commit `296e187d2054fdaa62255e70dff1e69848a0f999`, blob `e2a2416463f42e67fbe0351f986ac432e79bb7b1`, SHA-256 `9092b0946d2fc53a0be33068864cb47c0480c33070c22c4821836d68ea85ec10`.

Execution evidence:

- Run: `35528488948`
- Job: `106124745642`
- target agreement: PASS, 27 targets / six modules
- authority/read-back gate: PASS
- focused seed 23: `45/45` PASS in `10.507s`
- focused seed 424242: `45/45` PASS in `10.498s`
- full repository gate: `206/207` PASS in `47.769s`
- six seed/full before-and-after worktree status captures: zero bytes
- bounded production, checksum index, external anchor and public verifier: correctly SKIPPED
- authenticated receipts: `0`

Recovery artifact:

- ID: `10610581699`
- Size: 610,366 bytes
- Entries: 410
- Independently rehashed SHA-256: `710955a53dbf260c9c75d503b54388f771d1e08960af6b7d9bb1971f0938b5a2`

## Exact blocker

The sole full-suite failure was `test_standalone_verifier_rejects_cross_artifact_contradictions`. The isolated subprocess set `/tmp/tmpyg4wvxj4/standalone-task-cache` as the raw cache location but did not create that directory before `Path.resolve(strict=True)`, producing `FileNotFoundError`.

The single recovery allowance was consumed. PR #220 will not be rerun unchanged. Safety and Metrology reviews were correctly deferred because no fully green exact head was published.

Failure record: `research/operations/failures/20260920T181846Z-cycle261-recovery-standalone-cache-path-missing-failed.json`, blob `2be7830f0767bb5dcd74aeff9dde9ccdfc215989`, commit `a1cfc330d0b66773a44f8dd9301bc3c93c696b05`.

## Next ready task and gates

Create a fresh PR2-based successor that creates the isolated standalone raw-task-cache directory before subprocess execution, retains the canonical authority → registry → readiness publication/read-back proof, and reruns the same bounded gates. Only a fully green frozen head may proceed to independent Safety and Metrology review.

- Source/run authority: `NONE/NON_AUTHENTICATING`
- Source bodies verified: `0/4`
- Safety review: deferred
- Metrology review: deferred
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`
