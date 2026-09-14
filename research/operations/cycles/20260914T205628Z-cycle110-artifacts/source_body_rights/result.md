# Cycle 110 source-body rights and authentication readiness

**Role:** `epistemology_frontier::literature_reviewer`  
**Runtime:** `/root/cycle110_source_body_rights`  
**Verdict:** `PASS_BOUNDED_RIGHTS_READINESS_FAIL_CLOSED_NO_AUTHENTICATED_BODY`

The bounded result is a rights/readiness determination, not a body-authentication pass. No raw source body was copied into the repository. Authenticated bodies remain **0/4**, raw publication is **0**, and Phase 1 remains `IN_PROGRESS`.

## Exact authority-chain readback

PR #36 head `afc98c7cd8bb814067934e3d6a4914cfee4f65d4` is the reviewed fail-closed loader candidate. Its authority join, rights matrix and repository index blobs are `8eefa6ce6043e3ecc13df8b331f05c507b6c5b7c`, `35b7e5a0dfe739c231f05e78e9c67d825198a112`, and `e1b914685ff0e8e2248c8d32837c2047f5cb18de`. The exact Safety and Metrology manifest blobs are `07ff1e3103a78df3da92be14159fda476ef5370a` and `6a3c55852217cc6054c37fa1b1fbb8bf6f50b9ec`.

The loader can bind a complete immutable authority record, but its exact index contains no approved shared-key records, second paths or permission records. The four `SB-*` slots therefore cannot be paired to the four `SRC-WAT-*` sources by order, semantics, URL, HTTP status, local hash or caller flags. Cycle 95's mapping/authentication failure is reproduced: **0/4 mappings**.

## Source-specific disposition

| Source | Canonical source | Full-body retention / raw republication | Acquisition disposition |
|---|---|---|---|
| `SRC-WAT-001` | NIST WebBook water, SRD 69 | Withhold pending explicit permission | Content observed; no publisher-authenticated receipt or independent second path |
| `SRC-WAT-002` | NIST WebBook hydrogen, SRD 69 | Withhold pending explicit permission | Content observed; no publisher-authenticated receipt or independent second path |
| `SRC-WAT-003` | NIST WebBook oxygen, SRD 69 | Withhold pending explicit permission | Content observed; no publisher-authenticated receipt or independent second path |
| `SRC-WAT-007` | Rossini, *The heat of formation of water*, NBS Journal (1931) | Rights supported with recommended citation and “Republished courtesy of the National Institute of Standards and Technology.” | Rights subblocker resolved; authentication, exact second path and SB mapping still blocked |

The three WebBook pages identify themselves as NIST Standard Reference Database 69, mark the compilation copyrighted and all rights reserved, and link to the Standard Reference Data Act. NIST's current SRD terms state that SRD cannot be reproduced, stored in a retrieval system or transmitted without prior permission. General NIST public-information language excludes marked copyrighted material, so a private repository is not treated as an exception.

For `SRC-WAT-007`, NIST's technical-series policy grants reprint rights for NIST-employee-authored works with citation and courtesy notice. The paper names Frederick D. Rossini as its sole author, and NIST's official retrospective states that he joined NBS in 1928 and left in 1950. This resolves the prior Cycle 96 employment uncertainty. It does not authenticate any received PDF bytes or prove an independent exact-byte GPO path.

Official evidence accessed 2026-09-14 UTC:

- https://www.nist.gov/open/license
- https://www.nist.gov/copyrights-disclaimers
- https://shop.nist.gov/ccrz__CCPage?pageKey=SRDTC
- https://www.nist.gov/privacy-policy
- https://pages.nist.gov/NIST-Tech-Pubs/
- https://nvlpubs.nist.gov/nistpubs/sp958-lide/html/093-096.html
- https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2
- https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740
- https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447
- https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf
- https://www.nist.gov/nist-research-library/journal-research-volume-6
- https://dx.doi.org/10.6028/jres.006.001

NIST's privacy page says normal request metadata is collected. That is a privacy condition of acquisition, not cryptographic origin evidence. The DOI resolved to the paper through the same inspection boundary; a different URL through one intermediary is not an independent acquisition. NIST's technical-publication page describes GPO deposit generally, but no exact GPO item URI with byte identity for this 1931 PDF was established.

## Tested fail-closed gate

- compile: PASS
- unit tests: **17/17 ×3 PASS**
- retained four-source fixture: **4/4 metadata-only, 0 unsafe accepts**
- attacks include caller flags, ordinal mapping, HTTP/media/hash promotion, proxy TLS, single/same paths, byte/hash drift, rights-only promotion, metadata masquerading as body, and missing URL/header/certificate bindings.

The current runtime did not expose end-to-end NIST certificate chains, selected raw response headers and exact raw body bytes. Consequently the required URL/status/headers/certificate/body/hash/media record cannot be assembled for any source without trusting the inspection proxy.

## Remaining blockers and falsification

The result changes if explicit NIST permission covers the exact three SRD bodies; a reviewed repository record authoritatively maps each `SB-*` to a `SRC-WAT-*` and URL; two operationally independent direct TLS paths produce certificate/header receipts and byte-identical bodies; or an exact GPO preservation object supplies independent PDF bytes. Third-party authorship or protected embedded material in the 1931 paper would narrow its rights disposition.

Next: establish permission and the immutable shared-key mapping, then acquire twice through genuinely independent publisher-authenticating paths. Only then may exact binary-safe body publication and independent Safety/Metrology review begin.
