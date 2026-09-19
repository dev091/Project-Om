# PR88 integration closure and remaining work

This is an execution plan and scoped verification helper, not release authority.
The existing 108-file addition was already present at PR88 commit
`c06b5311ddbba77b0075d3a34b6a4a342259f4aa` when this work started. It is not
reimplemented here. Its original CI ran 521 tests successfully under each of two
hash seeds. The new helper adds separate regressions; counts must be read from
actual final-head logs, not copied from that earlier run.

## Remaining-work order and acceptance evidence

| Item | Action / acceptance condition |
|---|---|
| Exact source integration | Verify all 108 manifest-selected files against PR70, complete byte counts, Git blobs and SHA-256. Preserve every PR86 mode/blob and reject all undeclared additions. |
| Combined executable validation | Run complete discovery twice at the final head; run the new audit twice; retain failed logs and exact input/output identities. No skipped or weakened tests to create success. |
| Water and source linkage | Execute the existing four-way source mapping and replay the analytical water CLI against the unchanged tracked golden. Mapping acceptance must not become publisher/body authentication. |
| Fresh integration review | Request actual independent Safety and Metrology runs against the final SHA. PR86's prior acceptance does not certify PR88 additions or this helper. No fictional reviewer or self-approval. |
| External bodies | Close the four source-specific rights/acquisition gaps described below with new evidence, not by changing historical fixtures. |
| Phase 1 acceptance / main | Reconcile all bounded results, retained limitations and governing acceptance requirements before any explicit maintainer integration. Do not bulk-merge obsolete PRs. |
| General Brahma / solver | After the accepted bounded benchmark, implement wider evidence-backed pathway adapters and a validated scientific solver; this integration is not that implementation. |

## Concrete source-body gaps

The integrated historical rights snapshot is at
`research/operations/cycles/20260914T215606Z-cycle111-artifacts/source_mapping/source-rights-ledger.snapshot.json`.
It does **not** grant current legal permission or current authentication. Its
restrictions remain controlling until supported newer evidence supersedes them.

- SRC-WAT-001/002/003 (NIST SRD69 water/hydrogen/oxygen): historical record says
  full-body repository retention is withheld pending explicit permission.
  Preserve factual metadata and citations; do not upload complete page bodies
  merely to change a counter. A documented applicable license/permission or a
  separately reviewed alternative-reference decision is needed.
- SRC-WAT-007 (Rossini/NBS paper): historical rights record supports retention
  with citation/courtesy notice, but publisher-authenticated acquisition,
  independent acquisition evidence and exact source-slot binding are not closed.
- Four identity mappings may pass while all four authenticated-body gates stay
  zero. Two downloads through the same tool are not independently acquired
  evidence. Byte hashes alone do not prove publisher identity or permissions.
- Do not overwrite the frozen water reference, rights snapshot or golden output
  to manufacture body acceptance. Acquire new evidence through an authorized
  method and introduce a separately reviewed source-evidence successor.

## Executable checks

From the exact inspected checkout with the required Git history:

```sh
python -m unittest discover -s tests -p 'test_pr88_integration.py' -v
python tools/verify_pr88_integration.py --repo . --ref <exact-40-character-head> --operational-checks --output /tmp/pr88-audit.json
```

The helper writes reports only outside the checkout. It fetches nothing,
imports no research outputs, and grants no scientific/physical/release authority.
Operational execution uses the existing inspected source-mapping validator and
analytical water CLI, after verifying the exact integrated file identities.
Only the eight explicitly listed PR87/PR88 audit/support files are permitted
beyond the selected set. Generic extra-path rejection remains active.

## Context and status discipline

Read current refs, the current PR head/CI and actual dated review receipts.
Do not replace a successful GitHub read with an unsupported generic lookup error.
A navigation checkpoint is not a live worker heartbeat. Refresh a context index
only when its canonical source blobs change; unrelated note commits do not make
unchanged source bodies stale. Publish final evidence and the next exact-head
review handoff without modifying canonical ledgers or claiming unstarted tasks.

No schedules, credentials, payments, hardware, external messages, main merge,
review acceptance or phase completion are authorized by these audit files.

## Parallel-candidate reconciliation

PR87 at `294235acce6b89907b4dbf605a4e5ea5b94d7a9f` and the initial PR88
at `0fbfba19afc6652f6fc490281a5edf183c1d0c88` contain identical bytes for
all 525 common tracked paths (417 base + 108 selected). Their only differences
are four audit/support files on each branch. The combined candidate keeps both
histories and all eight support files, with symmetric explicit support lists in
the two layout auditors. No source-mapping, Unicode, context, water, scientific
fixture, or golden-output file changes. Fresh combined-head CI and reviews are
required. This is candidate assembly, not a merge of either PR into main.

Use PR88's final frozen SHA as the proposed combined review target. The prior
532-test PR87 and 543-test PR88 receipts stay historical, not relabelled as the
new suite. Never count the shared 108 files twice or repeat their assembly.
