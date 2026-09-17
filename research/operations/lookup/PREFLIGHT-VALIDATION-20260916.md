# Project OM live preflight — verification receipt

Date: 2026-09-16 America/New_York (CI completion 2026-09-17 01:01 UTC).
This is a bounded engineering verification, not independent scientific acceptance.

## Implemented in this work

PR #66, branch `fix/context-reader-20260915`, exact tested code head
`91181cfbdc9415b8f9611ee98123b4eebc8a13f0`:

- `tools/om_context_preflight.py`: read-only GitHub CLI transport; typed errors;
  at most two attempts for transient failures; no authentication/access retries;
  pinned main/operations refs and PR head; rechecks moving refs; byte/hash-verified
  small documents; directory metadata rather than multi-megabyte ledger bodies;
  explicit stale-index exclusion; exact-head CI and review observations without
  inferring Safety/Metrology approval. Output is capped at 16 KiB.
- `tests/test_om_context_preflight.py`: 24 new offline tests.
- Updated the existing context-reader workflow to run the preflight and preserve
  its JSON report and tests. Preserved the concurrently added dynamic operations
  source pin; a 409 update conflict was resolved by reading the latest workflow
  and retaining that change, not by overwriting it.

Preflight Git blob: `619a13cef1f69a58f2ab0ea4d476fc3363467861`.
Preflight SHA-256: `e4f343e4a16a4cd79b61715b427fef36ee2f204c4477be522f66803ec720ce73`.
Test Git blob: `0f4b6403a61307792f05bfa5b3231ea474c645f8`.
Both remote identities matched the locally executed files.

## Executed validation

1. New local tests: 24/24 PASS.
2. Exact-head Context Reader Validation run `35168891102`, job `105036034566`:
   SUCCESS, including compilation, live authenticated GitHub reads, full source
   validation and a bounded real-data query. Downloaded log: 57/57 PASS
   (33 existing reader tests plus the 24 new tests, not additional independent runs).
3. Research-99 Core CI run `35168895161`, job `105036047968`: SUCCESS.
   This is the PR integration workflow; no main merge is implied. Its numerical
   test count was not independently counted in this receipt.
4. Downloaded artifact `10476011411`: 2,470,813 bytes. ZIP SHA-256 matched GitHub:
   `1b5004b0da5605de77bbce54809b3327edacacca7f85ab30a93239d4fb7944fb`.
5. Three complete source files from operations snapshot
   `574b024a72882ec08d78363d9345898c49fbebfe`: 9,490,504 bytes total.
   Independently recomputed lengths, Git blob IDs and SHA-256 values locally;
   strict UTF-8/JSON parsed with duplicate/nonfinite checks. All PASS.

The live preflight correctly returned `READABLE_STALE_INDEX_EXCLUDED`: its small
index still referenced an older `state.json` blob. The full reader generated the
updated artifact. During concurrent repository work, the refreshed index and
summaries appeared in operations; read-back identities matched that artifact.
This receipt does not claim this assistant authored those concurrent refreshes.

Refreshed index blob: `525adb7eb57c2e6ce6d1cd91863988bd092a2681`.
Summary blobs: execution `0ac259e2ce10c9038b11df07c96943ab17f20025`, current
`03350de98592f0b08ba4c04eded99ef11bf59129`, state
`57030dd0464afc16c50ff693dfea6b2d2391b377`.
These are validated snapshot identities, not a guarantee that future source
changes cannot make the published snapshot stale again.

## Running and interpreting the preflight

From an already-authorized checkout of the code branch:

```sh
python3 tools/om_context_preflight.py --pr 81
```

`READABLE` means the checked navigation sources and metadata are readable.
`READABLE_STALE_INDEX_EXCLUDED` means do not use the old index as current: use the
pinned full-blob reader. Missing capabilities/auth, malformed responses and moving
refs remain explicit; they are not silently converted to success.

This runs in the existing CI when matching files are pushed to the repair branch.
It is not a continuously hosted process, a new scheduled automation, or an
automatic ChatGPT/Voice hook. Chat sessions must use the exposed GitHub tools;
read `CONTEXT-RECOVERY.md` for the capability-first route.

## Acceptance not granted

PR #66 remains separate from PR #81's scientific/filename acceptance work.
PR #81's tested head remains `0a50af8d2352ec45eddb42aac2d4ff7bc0a9c5ef` in the
captured preflight; its CI success and COMMENTED review do not constitute fresh
independent Safety and Metrology acceptance. Preserve the existing draft gate.
No main merge, production deployment, canonical-ledger rewrite, new schedule,
24/7-worker activation, physical capability or model upgrade occurred here.

Evidence: https://github.com/dev091/Project-Om/actions/runs/35168891102
Core CI: https://github.com/dev091/Project-Om/actions/runs/35168895161
Code review: https://github.com/dev091/Project-Om/pull/66
