# Cycle 283 — PR #236 provenance and package diagnostic only

- **Verdict:** `DIAGNOSTIC_ONLY / NOT_ACCEPTED / NOT_REVIEW_READY`
- **Task:** `P1-I01-DIAGNOSTIC`
- **Actual specialist:** `metrology_verification::reproducibility_reviewer`
- **Runtime identity:** `/root/cycle283_pr236_provenance_diagnostic`
- **Window:** `2026-09-21T15:06:14Z` through `2026-09-21T15:14:34Z`
- **Frozen candidate:** [PR #236](https://github.com/dev091/Project-Om/pull/236) `346f8bd2fb695fadb92238e35886552c52e5f22e`, tree `ef37e0d8a352268a8b6552d2bee0d245c522ed9d`
- **Frozen base:** PR #3 `27249bfe69c0f2e876c04b75625c238ac8ae678e`

## Ownership and preflight

The current main plan/status/council, operations research-council contract and README, Cycle 281/282 checkpoints, and candidate AGENTS/workbench/integration documents were read. Operations started at `33c3417badb261c25102431b2e666436b0e4b29a`; no newer owner existed. The Cycle 283 start was published at `73cfd53b95f830f21ccfde23da201aaf5746f63e`, blob `ec6c036b176b4d3788285dec9c7a5f7c119dbab1`.

PR #1 remains `934fc0194b014b65588191f61ec698ffe1d864d0`; PR #2 remains `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`; PR #3 remains `27249bfe69c0f2e876c04b75625c238ac8ae678e`; accepted PR #229 and PR #235 heads remain frozen. No source, workflow, authority or readiness path was owned or changed by this cycle.

## Exact checkout and operations provenance

The command host could not authenticate direct HTTPS Git (`git ls-remote` exited 128 without exposing credentials). The authorized GitHub connector supplied the immutable Git-commit fields. Reconstructing the unsigned raw candidate commit object yielded the exact candidate SHA, allowing a true detached checkout:

- `HEAD = 346f8bd2fb695fadb92238e35886552c52e5f22e`
- `HEAD^{tree} = ef37e0d8a352268a8b6552d2bee0d245c522ed9d`
- source checkout status: clean before and after

The connector-verified Cycle 283 operations commit object was also materialized and `refs/remotes/origin/om-research-operations` resolved exactly to `73cfd53b95f830f21ccfde23da201aaf5746f63e`. Its complete tree was not locally materialized. Connector reads established that both the PR #236 readiness record and authority-index record are absent (404). Therefore the source is not operations-approved, and no caller or local ref can treat it as published authority.

GitHub returned zero PR-triggered workflow runs for the exact candidate. Combined commit status was unreadable because that endpoint returned 403; it is not reported as success.

## Bounded private package diagnostic

The unchanged Cycle 282 94-test command and full gate were not rerun. A new one-task test-only diagnostic invoked the private `_run_batch_for_test_diagnostic` path for the repository-package/compileall action with one command, a 10-second task limit, 30-second batch limit, 65,536-byte output limit, and an external host `PYTHONPYCACHEPREFIX`.

The first host invocation failed before task execution because `PYTHONPATH` did not expose the repository test package. After diagnosis, the single allowed retry corrected only that invocation path. Actual diagnostic execution:

- tasks: `1`; passed: `1`; failed: `0`
- process/task status: `succeeded / succeeded`; return code `0`
- mismatch code: **`ok`**
- Cycle 282 internal package failure reproduced: **no**
- cache observation: 13 entries, 272 bytes, depth 6, 277 queries
- cache cleanup: clean; receipt `6e0bab957d29fab7bdf3de78410f7d31483aba79c0d20cce95cc9fab509f821b`
- diagnostic result: 222 bytes, SHA-256 `fdca29a5a530cc330d5db1a181069bbdc6e7364a7fee9589051670852e1e83ac`
- report: 13,428 bytes, SHA-256 `27622585a5277b50438091605fa010bac0eeda915aaf2318f6d005eb2f4821da`
- topology transcript: 1,171 bytes, SHA-256 `2e8b5a3ae6dc440a6df2075e23a470323dab5932d41eb92a05dc210d93bf55b6`

The diagnostic parent nevertheless retained a zero-byte `.published.package.lock` and one 2,614-byte building-state staging checkpoint (SHA-256 `bf6c22aa18cc7388250b9e536b814f3b54ac91042eb0e37a8cf43feffb3ffd81`). Its cause is unresolved. It did not dirty or change the candidate checkout, but it prevents using this negative reproduction as acceptance evidence.

Complete bounded provenance is in [the diagnostic log](../logs/20260921T150614Z-cycle283/provenance-diagnostic.json), blob `b81df425bf3f6bdd52a0fef46f0f039f4fe227e9`, SHA-256 `067f7b5441d4822de14690e2dbc1a6d1ec7353a6311e6086d750ee13cb16ed34`, 5,118 bytes. Result record: `research/operations/results/20260921T150614Z-cycle283-p1-i01-diagnostic.json`, blob `78e7f7ddc4e64b454f42f9731986087896d86b70`.

## Gate truth and next task

This was not an independent acceptance review. The historical Cycle 282 failure remains a failure; a single negative reproduction cannot clear it. No workflow rerun, source write, authority/index/readiness publication, independent review, merge or full gate occurred.

Next: one separately bounded exact-head antecedent-order diagnostic with private failed-staging capture should isolate the historical package failure and the newly observed parent lock/staging residue. Do not rerun the unchanged 94-test gate or publish authority until the cause is deterministic and the required local gate passes.

Phase 1 remains `IN_PROGRESS`; source bodies remain `0/4`; Vishnu remains `NOT_GRANTED`; Mahesh remains `DIGITAL_ONLY`.
