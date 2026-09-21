# Cycle 285 — PR #236 single-invocation guard diagnostic

- **Verdict:** `DIAGNOSTIC_ONLY / NOT_ACCEPTED / NOT_REVIEW_READY`
- **Task:** `P1-I01-DIAGNOSTIC`
- **Actual specialist:** `scientific_computing::computational_scientist`
- **Runtime identity:** `/root/cycle285_single_invocation_guard`
- **Window:** `2026-09-21T17:07:22Z` through `2026-09-21T17:17:54Z`
- **Frozen candidate:** [PR #236](https://github.com/dev091/Project-Om/pull/236) `346f8bd2fb695fadb92238e35886552c52e5f22e`, tree `ef37e0d8a352268a8b6552d2bee0d245c522ed9d`
- **Frozen base:** PR #3 `27249bfe69c0f2e876c04b75625c238ac8ae678e`

## Ownership and provenance

The current main plan/status/council, research-council and workbench contracts, current operations README and Cycle 284 checkpoint, current PR heads, and candidate AGENTS/integration documents were read. No competing source owner or newer candidate existed. The lifecycle start is commit `2821f638c3688e8629ef50ed708b86c70064088f`.

The source checkout was the exact detached candidate revision/tree and clean before and after. This cycle owned only its unique operations records and scratch diagnostic files. No source, tests, workflows, authority, index or readiness record was edited.

## Durable single-invocation guard

The scratch driver created a canonical guard using `O_CREAT|O_EXCL`, wrote and fsynced the record, and fsynced its parent before entering the private package diagnostic. The record binds invocation/run IDs, PID plus Linux process-start ticks and boot ID, exact revision/tree, output path, UTC time, and driver SHA-256.

A same-identity duplicate invocation was rejected by the existing guard before workbench import, task construction, package lock or staging creation. It executed **0 tasks** and created no output or residue.

## Primary result and retained transient failure

The first guarded package was semantically green: one task, `succeeded/succeeded`, return code `0`, `mismatch_code=ok`, complete package, unchanged source, five files / 37,320 bytes. It nevertheless failed this diagnostic's residue criterion because a zero-byte workspace package lock reappeared after publication.

The retained lock's birth/ctime followed package publication while its mtime preserved the earlier lock time. This is consistent with workspace synchronization resurrecting a transient file, but the host mechanism is not claimed as proven. The failure remains in the raw log.

One permitted diagnosed retry moved only the package output to non-overlay `/dev/shm` scratch while preserving the durable workspace guard and the exact source:

- one task; `succeeded/succeeded`; return code `0`;
- `package_state=complete`, `mismatch_code=ok`;
- source snapshot unchanged; clean exact revision/tree before and after;
- five files, 37,327 bytes; manifest SHA-256 `8da85e38d212fbf4d5c7cc2a0e4fb36d6af118687a57fff4d43e630e187d1d11`;
- no failed staging and no late lock/staging residue after the bounded delay;
- retry duplicate rejected before workbench entry, **0 tasks**, no output/residue.

## Evidence and boundaries

- [Raw diagnostic log](https://github.com/dev091/Project-Om/blob/3235a97ca1df35acb77890491f3f706ef91d2a8e/research/operations/logs/20260921T170722Z-cycle285-pr236-single-invocation-guard.json): 13,884 bytes, SHA-256 `53c0284c564a0a2903f3f7169c9d72d5afe2392d1bcaa9875db4fe69e7c07ecf`, Git blob `26ade9801bf069ed6bef10e519d6d44312ab3e28`.
- [Result JSON](https://github.com/dev091/Project-Om/blob/3235a97ca1df35acb77890491f3f706ef91d2a8e/research/operations/results/20260921T170722Z-cycle285-pr236-single-invocation-guard.json): 4,633 bytes, SHA-256 `c185b67ce63df718e9715b0998d8e14c1293245a180fe0a7aab008d43a1d2393`, Git blob `7f841c25a4e51297060ba40d6e08abe3e88ea100`.
- Retry guard SHA-256 `f54da09abf6f511978ec0f2c4df4bd1d92d5952d126a1803f57d1570921401f7`; driver SHA-256 `194dacd8a57e1926b60086b8b8c04724da2df795a3bc3f0edd199fb9a8a5b6a8`.
- The Cycle 282 94-test command, full gate and acceptance workflows were not rerun. No independent review began. This green bounded diagnostic does not accept PR #236 or relabel Cycle 282.

## Blocker and next task

PR #236 still lacks the required bounded local gates on its exact head and fresh repository-backed authority/readiness. Next, run those gates with package output on a non-overlay scratch boundary. Only if they are green may a fresh authority/readiness record be published and an independent review begin.

Phase 1 remains **IN_PROGRESS**; source bodies are **0/4** verified; Vishnu is **NOT_GRANTED**; Mahesh remains **DIGITAL_ONLY**.
