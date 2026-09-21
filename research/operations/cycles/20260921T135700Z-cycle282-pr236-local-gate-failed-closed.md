# Cycle 282 — PR #236 local gate failed closed before authority publication

- **Lifecycle:** `FAILED_CLOSED / NOT_ACCEPTED / NOT_REVIEW_READY`
- **Task:** `P1-I01` Cycle 281 CPython atomic bytecode-publication recovery
- **Actual specialist:** `scientific_computing::computational_scientist`
- **Runtime identity:** `/root/cycle282_cpython_pyc_rename_recovery`
- **Window:** `2026-09-21T13:57:00Z` through `2026-09-21T14:17:06Z`
- **Frozen base:** PR #3 `27249bfe69c0f2e876c04b75625c238ac8ae678e`, tree `5bd54d40c3b75a301d113c11375b3a063d04cf23`
- **Draft candidate:** [PR #236](https://github.com/dev091/Project-Om/pull/236), head `346f8bd2fb695fadb92238e35886552c52e5f22e`, tree `ef37e0d8a352268a8b6552d2bee0d245c522ed9d`

## Ownership and continuity

Required main, operations and exact feature/integration documents were read before editing. PR #229 `bb177013ba9488a53ceeb086f535fc6b1593618c` and PR #235 `a760e8bcfea06c56db2925655dfc29d2bffa04f1` remained frozen. No later cycle or competing exclusive owner was present.

The first start write `5ef0ab…` serialized an empty ownership object because of a local JSON serialization defect. It remains in history. Before source editing, the record was corrected to the complete exclusive path set in operations commit `cc519b8ca5bb8f80bc4e71c83787a5f5aa91899c`; corrected start blob `bc6dd9837330fffd454f174e2e11ea6653c010fb`.

## Bounded implementation

The verifier now recognizes only one CPython publication shape: one `__pycache__` child named as the exact canonical `.pyc` plus a strictly numeric temporary suffix disappears, and the same single-link regular-file inode appears under the corresponding canonical name with owner, group, mode, device, link count and byte size unchanged. The canonical destination must remain allowed by repository-derived bytecode policy. The generic transition verifier is unchanged for every other deletion or relabel.

The deterministic regression uses Cycle 281's captured basename, numeric suffix and inode shape. Twelve negative cases cover different inode/substitution, unrelated deletion, omission, arbitrary relabel, wrong cache tag, nonnumeric suffix, multiple or mixed changes, temp-to-temp, canonical-to-other, common-row mutation, size substitution and wrong file kind.

Changed repository identities:

- `src/council/workbench.py`: blob `9b03be9b6105bd61991d508d83d45aa73a1067f1`, SHA-256 `fc8d3a768877b874a3485b7d064b51c6085ef98b6f95994e9ad9eb385eddb435`, 218,928 bytes
- `tests/test_workbench.py`: blob `9627ca07908b3f62bb0214292c7b4420d891b134`, SHA-256 `0112966d704381c7155d3a01152047d82c2badd483f267a17c07a779d245cd24`, 131,395 bytes
- `research/operations/evaluation-authority.json`: blob `f777b7d60086661cbe9e9d32f6686ff1951e6711`, SHA-256 `fb1cbffa8351fe19916652e4051fc6c26c5a1f8cf6d5a75ef3766e3bbbe276b8`, 12,840 bytes

## Test evidence and stop

All runs used external `PYTHONPYCACHEPREFIX`; the reconstructed exact-tree worktree was clean before and after.

- Focused run 1: `2/2` PASS, all `12/12` negative attacks rejected, false accepts `0`, false rejects `0`; log 454 bytes, SHA-256 `7a201850ba9cf9af98b6399f4d71b9fc25245e25785a36e9e617eb0e756ca270`.
- Focused run 2: `2/2` PASS with the same attack truth; log 454 bytes, SHA-256 `ce0c77ea7bee407411ea7fbbbb13b85a20facf5104f6c3685f12fb61173b5fb9`.
- Affected workbench/controller suite: `94` tests, `89` passed, `3` authenticated-remote-only skips and **`2` errors** after 260.833 seconds; log 19,085 bytes, SHA-256 `d7b1e1424da7e4ec10536894dacf56abd10b7fcda11677f97aeaca07d5cf628a`.
  - one test could not resolve `refs/remotes/origin/om-research-operations` in the reconstructed checkout;
  - one repository-package test ended `workbench package failed internal verification`.

The Cycle 282 regressions and all three controller-cache tests passed inside the affected suite, but the suite as a whole did not pass. The local reconstruction matched the candidate tree exactly but did not reproduce the candidate commit identity or authenticated operations ref, so these errors cannot be relabelled as a source acceptance.

Per fail-closed policy, the full repository gate was not started, the unchanged failing command was not rerun, and no operations authority, authority index, readiness, workflow attempt, independent review or merge was published.

## Gate truth and next task

The source branch and draft PR are preserved for review, but the candidate is **not accepted** and is **not review-ready**. Result record: `research/operations/results/20260921T135700Z-cycle282-p1-i01.json`, blob `38fc19d4c49e08e85ce18a43f4b6e5daa5f1ceee`, parent operations commit `d82057b0994cfd3c7f154459427c2b160eaa2ac6`.

Next: create a true exact-commit checkout with the authenticated operations ref available, diagnose the package-verification error as reconstruction state versus source behavior without repeating an unchanged failed gate, and only then run the required gate and publish authority/readiness in the prescribed two-commit order.

Phase 1 remains `IN_PROGRESS`; source bodies remain `0/4`; Vishnu remains `NOT_GRANTED`; Mahesh remains `DIGITAL_ONLY`.
