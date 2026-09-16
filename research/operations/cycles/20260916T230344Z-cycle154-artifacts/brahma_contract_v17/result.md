# Cycle 154 — contract-v17 computational-scientist result

## Classification

`BOUNDED_CANDIDATE_PUBLISHED_PENDING_INDEPENDENT_REVIEW`.

The exact rejected PR #78 head `130ab6043774af2dc78c7a7412e5d7c363a358ee`
was preserved. Draft PR #79 publishes a separately versioned recovery at frozen
head `8e7383c3c2165bb95c2a6875733a00041e2bcc7c`, tree
`096670ab9a5345d1a3a6371eb109a59f800facd6`.

## Change and attack replay

`root_preimage()` now rejects an empty exact list and requires every nested
entry to be an exact built-in dictionary before conversion, set construction,
schema inspection, or validation. `root_sha256()` inherits the same boundary.

The Cycle 152 attacks were reproduced against the exact PR #78 source blob:
both helpers accepted the custom Mapping and iterable-of-pairs; Mapping callbacks
ran six times per helper and iterable callbacks once per helper. Against the
candidate, all six helper/control cases produced typed rejection with zero
callbacks, identically in two runs. Valid canonical payload and changed-path
roots remain covered by the new regression tests.

## Execution evidence

- Affected suite: 108/108 twice.
- Full suite: 292/292 twice using the inspected existing project venv.
- Startup: 3/3 twice; compileall exits 0 twice.
- Safe-water output: 7,424 bytes twice, byte-identical, SHA-256
  `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.
- `git diff --check`: exit 0.

Two initial full-suite runs under the system Python failed after 290 tests because
that interpreter lacked `fastapi`. Those failures remain preserved. One bounded
diagnostic retry per run used an inspected existing project venv containing the
declared dependency; both retries passed all 292 tests.

GitHub readback authenticated the complete 402-blob candidate tree and all three
changed blobs. The local runner materialized the exact executable/test snapshot
but omitted 280 immutable historical evidence blobs; this limitation is explicit
in `checkout-equivalence.json` and is not relabelled as a byte-for-byte full-tree
checkout.

## Gate truth

This implementer did not perform or claim independent Safety or Metrology review.
Phase 1 remains `IN_PROGRESS`; external bodies remain `0/4`; Vishnu remains
`REJECTED`; Mahesh remains `DIGITAL_ONLY`; authority and promotions remain zero.
PR #79 is draft, unmerged, and must not be accepted from implementer evidence
alone. The next gate is fresh independent review of the exact frozen head.
