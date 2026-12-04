# Project Om Cycle 95 — source-body resolution result

**Assignment:** `phase1-brahma-water-source-body-resolution-1 / epistemology_frontier::literature_reviewer`  
**Runtime:** `/root/cycle95_source_body_resolution`  
**Decision:** `PARTIAL_ACQUISITION_FAIL_CLOSED_MAPPING_AND_AUTHENTICATION_UNRESOLVED`

## Outcome

All four canonical `SRC-WAT` URLs were probed once with bounded direct GETs (`Accept-Encoding: identity`, no retry, at most three redirects). All returned HTTP 200 and four exact locally received bodies now exist in `raw/`. This is a real acquisition result, but **0/4 bodies are authenticated**: the repository has no explicit `SB-* -> SRC-WAT-*` join, the received TLS chain terminates at the OpenAI inspection proxy rather than a public NIST CA chain, the bytes are not immutable Git objects, rights are unresolved for the three SRD pages, and no independent second acquisition/review has occurred.

## Repository authority and the missing join

- PR #29 head `ad4f55ca571ffc5f08d68ed647dc33a57a35d058`, `benchmarks/water_reference.json`, Git blob `7d58dd94c81368396115dd7de4c29222291778ca`, provides four canonical records and URLs: `SRC-WAT-001`, `002`, `003`, and `007`.
- Cycle 93 exact candidate `1d1c978ecece12b510c8cb4234f266edb3555d87`, `research/operations/cycles/20260914T024049Z-cycle93-artifacts/archive_free_remediation/envelope.json`, Git blob `415b06ced9975eb68f5c6ff36593194d5c38c357`, provides four separate rows `SB-001..004`, each `body_evidence_present=false`, `UNAVAILABLE_UNVERIFIED`.

Neither record contains a shared key or mapping table. The tempting ordinal pairing (`SB-001 -> SRC-WAT-001`, `SB-002 -> 002`, `SB-003 -> 003`, `SB-004 -> 007`) is therefore only an inference and is **not accepted as repository authority**.

## Exact received bytes

| SRC ID | Final URL / status / media | Bytes | SHA-256 | Status |
|---|---|---:|---|---|
| `SRC-WAT-001` | `https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2` / 200 / `text/html; charset=UTF-8` | 29,449 | `94c2ae9422e60b320654bd8b0cac5115af6c76dbb36493b03840d8d2677398cf` | local, unverified |
| `SRC-WAT-002` | `https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740` / 200 / `text/html; charset=UTF-8` | 19,614 | `f6cef93100707c902c7354271012e17b244ed92cc0ff99e79402b3ce7dfad205` | local, unverified |
| `SRC-WAT-003` | `https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447` / 200 / `text/html; charset=UTF-8` | 18,387 | `6642ea65a9b03398608cea424904c12249dc4cb5a08eb27fcfb8a5766c8c2af9` | local, unverified |
| `SRC-WAT-007` | `https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf` / 200 / `application/pdf` | 3,168,524 | `ce0eeb90fd07f24ebbf9e0c0ceffb78408781e6f6c31bf8cd7849d68e1c6f864` | local, unverified |

Magic/content probes matched expected identities: Water/Hydrogen/Oxygen titles and molecular weights, the water enthalpy row, and a valid 35-page PDF titled *The heat of formation of water*. Separately, the web extractor rendered the same semantic content, but that surface exposes parsed text—not raw bytes—and is corroborative only.

## Rights and retention

- For `SRC-WAT-001..003`, the pages say SRD compilation copyright is held by the U.S. Secretary of Commerce and “all rights reserved.” [NIST's current SRD policy](https://www.nist.gov/open/license) says the Standard Reference Data Act authorizes that copyright and directs licensed products to licensing information. No source-specific permission for full-page retention in this private repository was established. Status: `RETENTION_AND_REPUBLICATION_AUTHORITY_UNKNOWN`.
- The same NIST policy includes *Journal of Research* in its Technical Series, states NIST-employee works are not U.S.-copyrighted, and grants a worldwide royalty-free reprint right to the extent NIST asserts foreign rights. It also warns that some NIST-published works may be third-party authored. The run did not bind Rossini's employee status to the exact PDF, so applicability remains conditional rather than fully established.

Conservative action: retain hashes/metadata; do not commit or redistribute full bodies until per-source rights are explicitly recorded.

## Next falsifier/remediation

1. Add an immutable, strict, one-to-one repository mapping from every `SB-*` to one `SRC-WAT-*` tuple; duplicates, omissions, caller order, or later mutation must fail.
2. Record source-specific retention authority, especially for the three SRD pages.
3. After rights clearance, use the available binary-safe GitHub path (`create_blob` with base64, `create_tree`, `create_commit`, non-forced ref update), then exact-fetch and compare every blob.
4. Acquire a second copy through a genuinely independent egress/TLS path. Only matching raw hashes, publisher identity, immutable publication, and independent Safety/Metrology review may move a body from unverified.

No credentials, paid access, external messages, forms, physical action, deployment, or capability claim occurred.
