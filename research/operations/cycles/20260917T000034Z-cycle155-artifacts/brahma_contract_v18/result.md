# Cycle 155 — contract-v18 computational-scientist result

## Classification

`BOUNDED_CANDIDATE_PUBLISHED_PENDING_INDEPENDENT_REVIEW`.

Draft PR #80 is frozen at head
`69a5de2428ba87c999f55435b8ff8f6d9e5a7636`, tree
`a0445b2d9e7f4bc00d216308bbbafd32ac468be1`, with exact rejected PR #79 head
`8e7383c3c2165bb95c2a6875733a00041e2bcc7c` as its sole parent.

## Change and attack replay

Contract-v18 scans every key in exact built-in manifest and entry dictionaries
and requires `type(key) is str` before schema sets, equality, lookup, copying,
hashing, or JSON serialization. Entry lists use a complete two-pass preflight,
so no entry schema is inspected until every nested container/key boundary is
closed. Both independent Cycle 154 reproductions are retained in the new tests.

Against the complete exact 402/402-blob PR #79 checkout, Safety fresh60
reproduced 5 unsafe accepts and 31 callbacks per run; Metrology fresh38
reproduced 2 unsafe accepts and 2 premature-callback cases per run. Both were
byte-identical across two pre-fix runs. Post-fix, both matrices ran twice with
zero unsafe accepts, premature callbacks, untyped errors, false rejects, or
control drift.

## Execution evidence

- Complete exact base checkout: 402/402 blobs, missing 0, mismatched 0, exact
  local staged tree `096670ab9a5345d1a3a6371eb109a59f800facd6`.
- Retained fresh115: 115/115 expected outcomes twice; fresh20: 20/20 twice.
- Affected suite: 115/115 twice.
- Full suite: 299/299 twice.
- Startup: 3/3 twice; compileall exits 0 twice.
- Safe-water: 7,424 bytes twice, byte-identical, SHA-256
  `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.
- Published source/test/doc blobs and the 404-blob candidate tree matched local
  Git hashes on readback.

Initial pre-fix matrix commands without the checkout on `PYTHONPATH` failed and
were diagnosed once. Initial affected/full runs also retained failures because
the exact-byte checkout initially lacked historical Git objects required by
checkout- and HEAD-dependent tests. After hydrating inspected prior history
without changing source bytes, one diagnosed retry passed. The failed logs are
preserved and are not relabelled as successful runs.

## Gate truth

This implementer did not perform independent Safety or Metrology review. Phase
1 remains `IN_PROGRESS`; external source bodies remain `0/4`; Vishnu remains
`REJECTED`; Mahesh remains `DIGITAL_ONLY`; authority and promotions remain zero.
PR #80 is draft/unmerged and must not be accepted from implementer evidence.
The next gate is fresh independent review of the exact frozen head.
