# Cycle 265 P1-M01 Metrology review — PR #229

- **Specialist:** `metrology_verification::reproducibility_reviewer`
- **Runtime ID:** `/root/cycle265_metrology_review`
- **Exact target:** PR #229 head `bb177013ba9488a53ceeb086f535fc6b1593618c`, tree `6255cc66fe7160d5a69b214d61607c42528759b1`
- **Window:** 2026-09-20T22:20:00Z–2026-09-20T22:27:00Z
- **Verdict:** **ACCEPT**, strictly for the exact-head repository/source-run trust and cross-worktree evidence-binding claim.

## Independent provenance verification

I independently downloaded artifact `10614149090` from run `35540577992` / job `106157350910`. The ZIP is 818,331 bytes with SHA-256 `cd6753cd1b80d24d0eb1fd8968f9b0fe7360cc435a7c77d0dd2bf347df5b8ae4`. Extraction produced 456 files. `sha256sum -c artifact-sha256.txt` verified all 455 declared entries; the manifest itself is 86,936 bytes with SHA-256 `7590fea6ac1e1f3774480178498fe5d7fb2ffbd893c7da910290c0190bea8288`.

The artifact contains 139 receipts, 139 descriptor-event ledgers and 139 topology transcripts. Rebuilding from raw siblings returned:

- authentication status `VERIFIED`;
- one `CANDIDATE_AUTHENTICATING` compile record;
- two `EXECUTION_NON_AUTHENTICATING` valid zero-pair records;
- five stable pairs / ten observations;
- candidate index `42ab4709d76677122665ee76e0fb13d4e43343d3558003eb0a3877d7920e1fc1`.

`verify_operations_anchored_artifact` independently returned `True` against external anchor commit `67369343cfdb96321975027526bc1069d5b96795`, anchor blob `a4dd47ae5eb39a6fb0b123a1282b6d0d26f4ae4e`. This binds the source revision/tree, source-authority record, exact workflow, ZIP digest, closed checksum manifest and recomputed transcript index.

## Replay evidence

CI evidence shows focused seeds 23 and 424242 at `45/45` each, full seed 17 at `208/208`, production `3/3`, exactly 27 focused targets in six modules and clean status captures.

On a distinct checkout root, after installing the declared `requirements.txt`, I ran:

- full discovery with `PYTHONHASHSEED=271828`: `208/208` PASS in 51.725 s; log SHA-256 `67d70ed477fdaaa335fb528ca165735460ec6774dd227c2611cf84a4d13ecf16`;
- twelve attack/retry tests with `PYTHONHASHSEED=8675309`: `12/12` PASS in 4.245 s; log SHA-256 `f26cac164975dd61d512ef3b9ffdd36866c9b05bb90d84f79388f35ff2219110`;
- the exact CLI package target separately: `1/1` PASS in 1.582 s.

All local before/after checkout captures were clean.

## Challenge findings

Cross-worktree equivalence passed: distinct absolute checkout locators yielded the same canonical revision/tree/path/directory identity, while the locator remained diagnostic-only. Persistent topology mutation and exhausted retry budget failed closed; only a complete unstable-then-stable descriptor relation was accepted.

Exact-artifact attacks for sibling omission, transcript relabel, foreign tree, path-inventory omission, absolute-locator spoof, zero-pair promotion and manifest rebinding all rejected. A tampered presented candidate index was independently recomputed from unchanged raw siblings as five pairs, but immutable anchor verification rejected the altered index bytes. Caller-selected authentication flags and local positive-control bytes did not establish authority.

## Retained negative evidence and uncertainty

The first local full attempt ran before repository requirements were installed and failed with a missing `fastapi` import plus one `cleanup_failed` CLI case. Its log SHA-256 is `bbe4a9e0ad88e9428b6a431a9ba2783be0bb4985bcc7ce7e3712be3b3b63d52b`. The cleanup receipt was temporary and was not retained, so that observation cannot be causally attributed. After dependency setup, the exact CLI target and the single full retry passed. This is residual reproducibility uncertainty, not suppressed evidence.

A first custom index-tamper assertion also failed because it incorrectly expected the raw-sibling builder to trust the altered presented index. The observed behavior was safer: raw evidence recomputed to the original five pairs while the outer anchor rejected altered bytes.

## Scope boundary

This acceptance is invalidated by any source/record/artifact/anchor change. It does not authenticate the four missing scientific source bodies, certify research quality or physical capability, complete Phase 1, or independently grant Vishnu/Mahesh. Missing source bodies remain `0/4` and explicitly unverified.
