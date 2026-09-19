# Cycle155 device-name case-closure repair candidate

## Scope and provenance

This is a bounded repair candidate, not a new accepted scientific capability or a
replacement authority record. It is based on rejected draft PR #80, exact head
`69a5de2428ba87c999f55435b8ff8f6d9e5a7636`, tree
`a0445b2d9e7f4bc00d216308bbbafd32ac468be1`.

The triggering Safety receipt is on `om-research-operations` commit
`2ec604bbb5ab8b6af489d40887cd0d11ccdb5f57`, under
`research/operations/cycles/20260917T000034Z-cycle155-artifacts/brahma_contract_v18_safety/`.
The implementer is responding to that receipt; this document is not an independent
Safety or Metrology review.

## Changes

1. Apply uppercase case closure after NFKC and before the repository-owned closed
   confusable translation. Retain the final uppercase step and preserve original
   accepted path strings and their byte-level identities.
2. Make the seventh recorded fixture explicit. `U+AB9E` is Cherokee small SE and
   uppercases to `U+13CE`; it is not small TLE (`U+ABAE`, uppercase `U+13DE`). A
   case-order change alone fixes six fixtures but not this seventh one. Retain
   existing TLE policy and explicitly add SE to the conservative project alias
   table. This additional policy entry needs independent review; it is not a
   claim that an operating system treats these characters as ASCII device names.
3. Add 15 regression tests covering the seven fixtures, case variants, nested
   components, payload/changed entries, root helpers, every current table entry's
   case variants, valid Unicode names and unchanged canonical root bytes.
4. Add a read-only, no-schedule CI workflow that checks out the exact PR head,
   compiles source, and runs the complete existing test suite. The older Core CI
   only targets PRs against main; this candidate is deliberately stacked on #80.

## Local execution evidence

The complete 22,248-byte source module was reconstructed from pinned connector
line-range reads and its Git blob verified as
`af536beba603426c0d7c2d95f01489951d3b3ebb` before editing. The retained v18 test
module was also verified against blob `c75aa139e0f9da8758019d6ebcdd0ccbca141d9f`.

- Before the repair, all seven recorded policy-invalid fixtures were accepted.
- The intermediate case-order-only change left one of seven accepted. It was
  not published as a completed fix.
- Final candidate: seven of seven rejected with ValueError; zero accepted.
- 15 new plus 7 retained tests: 22/22 passed twice, zero failures or errors.
- compileall over the two locally materialized modules and source completed.

The local checkout is a bounded source/test materialization, not a verified
complete repository checkout. The complete repository suite is delegated to the
exact-head CI workflow; its result must be read from GitHub, not inferred here.

## Gates unchanged

Keep this candidate draft/unmerged until fresh exact-head independent Safety and
Metrology reviews pass and all other governed acceptance requirements are met.
Phase 1 remains IN_PROGRESS; Vishnu remains REJECTED; Mahesh remains DIGITAL_ONLY;
external source bodies remain 0/4. No authority, promotion, main merge, runtime
schedule change, deployment, physical experiment, or 24/7-worker claim is made.
