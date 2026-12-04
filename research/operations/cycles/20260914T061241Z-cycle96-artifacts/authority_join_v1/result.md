# Cycle 96 authority-join v1 candidate

**Task:** `phase1-brahma-water-source-body-authority-join-1`  
**Role:** `epistemology_frontier::principal_investigator`  
**Verdict:** `BOUNDED_CONTRACT_CANDIDATE_PENDING_INDEPENDENT_EXACT_HEAD_SAFETY`

## Outcome

The v1 candidate is executable and fail-closed. It preserves the four tempting ordinal pairings only as `non_authoritative` hints and keeps every actual mapping at `UNRESOLVED_NO_AUTHORITY`. Accepted mappings remain **0/4**, source bodies authenticated remain **0/4**, and raw publication remains **0**. This is a contract candidate, not mapping authority, publisher authentication, republication permission, legal advice, or a gate promotion.

The two repository records are pinned exactly:

- PR #29 `ad4f55ca571ffc5f08d68ed647dc33a57a35d058`, `benchmarks/water_reference.json`: 5,498 bytes; SHA-256 `a129fed47b37e03553ec113423fb279302d7e70c5d676d64d6ffa5594560256e`; blob `7d58dd94c81368396115dd7de4c29222291778ca`.
- Cycle 93 `1d1c978ecece12b510c8cb4234f266edb3555d87`, `research/operations/cycles/20260914T024049Z-cycle93-artifacts/archive_free_remediation/envelope.json`: 32,075 bytes; SHA-256 `05074ba95222c1ae41556c5afc7fbe5f9e88885df64201bcb1c915032c8d9f7a`; blob `415b06ced9975eb68f5c6ff36593194d5c38c357`.

These exact records expose disjoint namespaces: one has `SRC-WAT-*` plus canonical URLs, the other has opaque `SB-*` rows. Neither has an immutable shared key. List order, numeric resemblance, caller flags, titles, local hashes and HTTP status therefore cannot create authority.

## Rights disposition

Six current official NIST pages were semantically inspected on 2026-09-14 without fetching or retaining raw page bodies. Each normalized URL/access-date/observation payload is byte-counted and SHA-256-bound inside `rights-matrix.v1.json`.

- `SRC-WAT-001/002/003`: `WITHHOLD_PENDING_PERMISSION`. The [current NIST SRD policy](https://www.nist.gov/open/license) identifies SRD copyright controls and licensing, while the [general copyright page](https://www.nist.gov/copyrights-disclaimers) excludes marked copyrighted material from its general public-information statement. No explicit WebBook full-body permission was established.
- `SRC-WAT-007`: `WITHHOLD_PENDING_PERMISSION`. The [official Volume 6 listing](https://www.nist.gov/nist-research-library/journal-research-volume-6) binds the title, Rossini, page 1, January 1931 and DOI `10.6028/jres.006.001`. Current NIST policy grants broad reprint rights for NIST-employee Technical Series works but warns that third-party-authored works may remain protected. The inspected listing does not establish Rossini's employee status or bind that rule to the exact PDF.

Access, local received-byte identity, publisher authentication, mapping authority and republication authority remain separate fields. A local SHA-256 or HTTP 200 is explicitly insufficient publisher authentication.

## Execution evidence

`timeout 30s python3 validate_authority_join_v1.py` ran twice. Each run matched **24/24** cases: **2/2** positive controls and **22/22** synthetic non-authoritative negative controls. The two receipts are byte-identical at 6,112 bytes / SHA-256 `a2768acc9cb9f3ba427b4061707e239bc0bf48d2aed3d9574ea8498d5d9d94cd` / Git blob `d1d7c6a3b8a42306bab3e2fcb9fadf82f64b602d`. The two logs are byte-identical at 176 bytes / SHA-256 `982ca854e5a1ab290b97c66a4bdfadd315d60a4c96eb07c8b582d608a6a345e5` / blob `b96ed4d459e70a8cd027224a255180106e951963`.

The matrix rejects duplicates, omissions, unknown IDs/URLs, ordinal promotion, caller-authenticated flags, mapping drift after reorder, unknown or conditional rights, HTTP/local-hash authentication, and authenticated/publishable promotion without verifier-owned evidence. Reordering sources while all mappings remain unresolved is order-invariant and passes.

An initial failed receipt is preserved as `preliminary-failure.json` (6,159 bytes; SHA-256 `6c17e205e3605866e0341a726b36d798b577b814dc17a028eab16b77e1a383ac`; blob `b1f83a826076c99ab9ee575eaab572c5806b58d3`). Its two positive controls rejected because the validator required the literal word `employment` while the rationale said `employee status`; the wording check was corrected and the failed run was not relabeled.

## Remaining blockers

- `FND-C96-001`: no immutable shared-key SB-to-SRC authority record.
- `FND-C96-002`: no publisher-authenticating evidence for any source body.
- `FND-C96-003`: full-body republication authority withheld for all four sources.

Next: publish this candidate immutably with exact readback, then have an independent Safety specialist challenge that fixed head. No source-body acquisition, authentication, publication or Phase 1 promotion follows from this candidate alone.
