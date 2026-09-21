# Cycle 281 — PR #3 package diagnostic captured the original mismatch

- **Lifecycle:** `FAILED_CLOSED / ORIGINAL_MISMATCH_CAPTURED / NOT_ACCEPTED / NOT_REVIEW_READY`
- **Task:** `P1-I01` reliability diagnostic only
- **Actual specialist:** `scientific_computing::computational_scientist`
- **Runtime identity:** `/root/cycle281_seed_order_diagnostic_matrix`
- **Window:** `2026-09-21T13:10:29.468Z` through `2026-09-21T13:22:10.821Z`
- **Frozen source:** PR #3 `27249bfe69c0f2e876c04b75625c238ac8ae678e`, tree `5bd54d40c3b75a301d113c11375b3a063d04cf23`
- **Operations start:** `968d8aaa3a894f4828ea7680c08986fc8786cae8`; start record `1490f5d67eb47277d2a65fa1d9fc3d4fab4965cf`

## Ownership and preflight

Required main/operations/feature documents and the Cycle 278/280 evidence were read from their actual refs. PR #1, PR #2, PR #3, PR #229 and PR #235 remained frozen. No later cycle or competing exclusive owner was present. All execution used isolated repository-backed copies whose tree exactly matched the PR #3 tree. No source, workflow, authority, index or readiness bytes changed; no workflow was rerun and no independent review started.

## Bounded matrix and stop

The predeclared matrix was two orders by three seeds (`23`, `424242`, `17`), stopping after the first natural mismatch. The seed-23 invocation and its single retry, plus seed-424242, failed before scientific execution because the shared workspace's partial `src` namespace shadowed the isolated checkout. Those errors are retained and not counted as matrix evidence.

The isolated `-c` seed-17 exact Cycle 278 prefix then executed `39` tests: `35` passed, `3` authenticated-remote-only tests skipped, and the historical compileall cache test produced one natural error after `72.171993` seconds. The stop condition fired, so the remaining three focused-order attempts did not run.

## Exact captured clause and staging

Run `workbench-49d60815542a447d903706dfe11163ef` ended with process status `succeeded`, task status `cleanup_failed`, error `InvalidCacheReceipt`, and private package mismatch code **`cache_receipt`**. Failed staging was retained with independently hashed checkpoint, report, task receipt, task log and topology transcript.

The next deterministic failing predicate is `_verify_cache_event_ledger.repository_backed_transition`. Its first repository-root topology pair was stable and recorded the same inode (`1587306`) changing from CPython's temporary name `source.cpython-312.pyc.140610978292544` to canonical `source.cpython-312.pyc`. The verifier builds the union of changed names and rejects any changed name absent from `final_rows`; therefore the legitimate removed temporary name makes the transition false, and the event ledger deterministically returns `None` for the captured bytes.

This is not the injected positive control. The diagnostic control suite separately passed `2/2`, including the deliberately injected `cache_receipt` fault. `compileall` also passed, both exercised checkouts ended clean, and the control log SHA-256 is `c8e1eb24b5d0ea00bffd179f75b062ec0bd03a11b16100521f3609cb67cb7f9c`.

The occurrence is still timing-sensitive: one natural capture proves the verifier predicate and preserves the exact bytes, but does not establish frequency. No speculative fix was implemented.

## Gate truth and next task

Cycle 280's green replay remains useful but cannot override this captured contradiction. Phase 1 remains `IN_PROGRESS`; source bodies remain `0/4`; Vishnu remains `NOT_GRANTED`; Mahesh remains `DIGITAL_ONLY`.

Next: a fresh source candidate should add a deterministic regression and narrowly accept only same-inode CPython atomic temporary-to-canonical `.pyc` publication, while retaining omission, substitution, unrelated deletion and relabel attacks. It then needs fresh authority/readiness and one exact-head gate before independent review.
