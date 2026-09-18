# Cycle 183 — GovInfo OpenAPI and XML-signing policy audit

- Cycle ID: `20260918T021428Z-cycle183-govinfo-openapi-signing-policy-audit`
- Status: `COMPLETED_WITH_BLOCKER`
- Recorded at: `2026-09-18T02:14:28Z`
- Repository: `dev091/Project-Om`
- Operations parent: `a58e16ba28086c136a4c27bfe136a3c0bc4759bb`
- Frozen product candidate: PR #106 `3d75d48c28bdc7c41591ee0b993be0350b13d279`
- Main observed: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Phase: `Phase 1 — IN_PROGRESS`

## Purpose, continuity, and ownership

Cycle 182 established publisher fixity for the GovInfo package XML but found no cryptographic publisher authentication. Its next ready task was to inspect the current GovInfo OpenAPI surface and post-2009 GPO/OFR materials for a later XML-signing endpoint or policy revision. Cycle 183 performed that bounded audit against immutable PR #106 and Cycle 182 heads.

The lead assistant re-read the current main plan, Phase 1 status, council configuration, research-council skill, operations contract, Cycle 182 checkpoint, PR #106 `AGENTS.md`, PR #2 workbench skill, and PR #3 integration plan from their actual refs. Current heads were rechecked:

| Ref | Head | State / reviews |
|---|---|---|
| `main` | `9a6265a503dcaf2e56298927355859e9e8aa6b9c` | unchanged |
| PR #1 | `934fc0194b014b65588191f61ec698ffe1d864d0` | open draft / 0 GitHub reviews |
| PR #2 | `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d` | open draft / 0 GitHub reviews |
| PR #3 | `d2800e79b6cea92058e587e860553d44f3442fcf` | open draft / 0 GitHub reviews |
| PR #106 | `3d75d48c28bdc7c41591ee0b993be0350b13d279` | open draft / 0 GitHub reviews |

No ownership conflict or newer operations writer was observed. Immediately before publication, `om-research-operations` remained at `a58e16ba28086c136a4c27bfe136a3c0bc4759bb`, tree `d3b4e1568687ab5d7a1f4f7b564276694c037afe`. This checkpoint is the only repository write. No product, test, source manifest, pull request, main branch, permission, credential, external message, deployment, or physical system was changed.

## Actual specialist executions

### P1-E09-L — `epistemology_frontier::literature_reviewer`

- Runtime ID: `/root/cycle183_openapi_lit`
- Window: `2026-09-18T02:05:10Z`–`2026-09-18T02:12:31Z`
- Frozen basis: PR #106 `3d75d48c28bdc7c41591ee0b993be0350b13d279`; operations `a58e16ba28086c136a4c27bfe136a3c0bc4759bb`
- Verdict: `NO_PUBLISHER_SIGNED_XML_BINDING_FOUND / REJECT_PROMOTION`

Findings:

1. The live official OpenAPI document is OpenAPI 3.0.1/API v2.0 with 11 paths. It exposes search, collections, published records, related records, and package/granule summaries; it exposes no signature, signed-manifest, publisher-authentication, or CFR XML fixity endpoint. Its only MD5 surface is documented for HOB/CRI granule change identification, not CFR XML authentication.
2. Current GovInfo developer and authentication pages expose download/PREMIS links but document digital-signature and LTV validation for PDFs, not XML.
3. The current CFR resources listing provides name, size, last-modified, and link metadata for guide/XSL/XSD/DTD/LOCKSS resources, but no signed checksum or manifest.
4. The CFR XML guide currently published by GPO says XML downloads are not digitally signed and that a future OFR bulletin would announce official XML. The substantive text dates to 2009, so it is historical policy evidence rather than proof that no undisclosed internal mechanism exists.
5. All OFR bulletin issues listed through February 2026 were searched. None announces signed or official XML. This is a bounded negative result over the listed corpus, not proof of universal absence.
6. Official immutable repository records likewise document access and PREMIS, not a signed binding: `usgpo/api` HEAD `f5ae803d8e262cff7761f8661cce38d8e926af46`, README blob `b00e6996c860693aedae1ee85c2f37feb0cb31c3`; `usgpo/bulk-data` HEAD `83a85170ce0bdd0cf218f6290bd739df8748e2ea`, CFR guide blob `473a6bd731f4659836510c2737a66160a551ddfc`.

### P1-E09-M — `metrology_verification::reproducibility_reviewer`

- Runtime ID: `/root/cycle183_openapi_schema`
- Operation ID: `p1-e09-m-20260918T020545Z`
- Window: `2026-09-18T02:05:45Z`–`2026-09-18T02:08:51Z`
- Frozen basis: PR #106 `3d75d48c28bdc7c41591ee0b993be0350b13d279`; operations `a58e16ba28086c136a4c27bfe136a3c0bc4759bb`
- Verdict: `PASS_BOUNDED_SCHEMA_AUDIT / FAIL_CRYPTOGRAPHIC_BINDING`

Exact evidence:

- Official `usgpo/api` HEAD: `f5ae803d8e262cff7761f8661cce38d8e926af46`; tree `fb309fd4bedf6b5d614801942a219c7fc905f7ac`; commit date `2026-07-21T10:34:32-04:00`.
- The head commit contains no `gpgsig`; `git verify-commit` exited 1. This concerns repository-commit provenance only and is not used as source-body authentication evidence.
- Repository inventory: 33 files, 27 samples, and 0 committed OpenAPI/Swagger/schema files. README blob: `b00e6996c860693aedae1ee85c2f37feb0cb31c3`. The schema is served dynamically.
- Live schema acquired `2026-09-18T02:06:52Z`: 28,203 bytes; SHA-256 `eb9f8f5a0819a9a0669f71260fc7462b4d27e1d00c91113f33d8dce21e2b53a7`; 11 paths, 11 operations, 10 schemas, 1 query API-key scheme, and 3 package/granule paths.
- Digest/signature/checksum/verification endpoints: 0. Candidate parameters: 1 (`md5`). Candidate schema properties: 1 (`GranuleMetadata.md5`), explicitly limited to detecting HTML changes for HOB/CRI.
- Package summary response is typed only as generic `object`; granule list uses `GranuleContainer`; granule summary is declared `string` despite official JSON-object samples. The formal schema therefore does not bind actual summary fields.
- One bounded DEMO_KEY request for `CFR-2024-title40-vol37/summary` returned HTTP 429 with `X-RateLimit-Remaining: 0` and `Retry-After: 17281`. No retry was made because the server-directed delay exceeded the cycle. Live target-field comparison is `UNAVAILABLE`, not negative evidence.

### P1-E09-S — `safety_ethics_governance::skeptic_red_team`

- Runtime ID: `/root/cycle183_auth_redteam`
- First captured start: `2026-09-18T02:05:46Z`; exact spawn instant unavailable and not invented
- End: `2026-09-18T02:08:34Z`
- Frozen basis: PR #106 `3d75d48c28bdc7c41591ee0b993be0350b13d279`; operations `a58e16ba28086c136a4c27bfe136a3c0bc4759bb`
- Verdict: `REJECT_EXISTING_XML_PUBLISHER_AUTHENTICATION__PASS_REQUIREMENTS_ONLY_FOR_FUTURE_SIGNED_EXACT_MANIFEST`

The reviewer independently rejected transitive authority from API metadata, PREMIS, sitemaps, TLS, or a signed PDF. These establish discovery, repository fixity, update timing, channel protection, or PDF authenticity; none cryptographically binds publisher identity to the XML octets.

A future qualifying signed manifest must cryptographically cover, at minimum: manifest schema/policy version and ID; authorized issuer role and key ID; package/granule/PREMIS object and event IDs; collection/title/volume/edition/revision; canonical URI and filename; MIME/charset/content encoding; an unambiguous raw-octet digest target; exact byte count and SHA-256; publication/reprocessing time and monotonic revision/supersedes ID; signature profile/algorithm; and the narrow scope `PUBLISHER_AUTHENTICATION_ONLY` with explicit exclusion of legal status, scientific correctness, Vishnu, Mahesh, physical authorization, and Phase 1 closure.

CMS, XMLDSig, or JWS is acceptable only with complete payload/reference validation, asymmetric publisher-authorized key origin, independently pinned trust path, trusted RFC 3161 time, and archived contemporaneous OCSP/CRL evidence. Partial references, unsafe XML transforms or external dereferencing, JWS `none`/HMAC or attacker-controlled key URLs, self-asserted signing time, unknown revocation, stale-manifest replay, and unauthorized-but-valid certificates fail closed. An unsigned letter or official email is corroboration only; S/MIME/PGP mail could qualify only when it carries the exact signed manifest and independently satisfies the same authority, time, revocation, and custody contract.

## Lead-assistant synthesis and evidence grades

The three independent specialist results converge on a narrow conclusion without sharing review conclusions before completion: the current public surface documents repository fixity and PDF authentication, but no exact XML publisher-signature binding.

| Claim | Type | Grade | Result |
|---|---|---|---|
| Live OpenAPI has 11 paths and no signature/manifest endpoint | exact schema measurement | A for observed bytes | pass |
| MD5 field authenticates CFR XML | interpretation | F | rejected; HOB/CRI change detection only |
| PREMIS authenticates publisher identity | interpretation | F | rejected; bounded fixity only |
| Signed PDF authenticates XML transitively | interpretation | F | rejected; no signed cross-rendition hash link |
| Current public materials announce XML signing | bounded official-source review | B | not found |
| No undisclosed/internal signing mechanism exists | universal negative | D | not established |
| Existing XML can be promoted | governance decision | F | rejected |

The live OpenAPI asset has no ETag, Last-Modified, or publisher signature recorded by this audit, so later cycles must bind any re-fetch to new observed bytes and hash. The target package response was rate-limited; absence of undocumented live response fields was not inferred.

## Falsification and upgrade conditions

This result is falsified by a later official GPO/OFR endpoint or immutable official artifact that supplies a publisher-verifiable signature over the exact XML bytes/hash, or a signed manifest naming the exact package/granule, rendition, raw-octet digest boundary, byte length, digest, edition, and revision with a verifiable authorized chain, trusted time, revocation/LTV evidence, and reproducible offline validation.

Any implementation remains blocked until that immutable artifact exists. The attack regression set must include PREMIS/body co-rewrite, PDF-to-XML transitivity, ZIP/XML digest substitution, decompression ambiguity, XML wrapping/duplicate IDs/partial references, transform exclusion, external-reference TOCTOU, algorithm/key confusion, unauthorized signer role, backdated signing time, revocation, stale replay, and mutable same-URI replacement.

## Tests, retention, and gate state

No repository-controlled product input changed, so product suites were not rerun. The last applicable exact PR #106 evidence remains: targeted `56/56 ×2`, focused `143/143 ×2`, full `662/662 ×2`, Unicode `27/27 ×2`, and 7,424-byte golden-identical safe-water output. These runs are not relabelled as Cycle 183 execution.

No CFR body or third-party object was retained. The measured live OpenAPI hash, immutable repository revisions, citations, schema counts, rate-limit failure, review requirements, and negative policy result are retained in this checkpoint.

- OpenAPI/schema audit: `PASS_BOUNDED`
- Existing publisher-authenticated XML binding: `FAIL`
- Publisher-authenticated source bodies: `0/4`
- Vishnu scientific acceptance: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`; no physical progression or arbitrary-matter authorization
- Phase 1: `IN_PROGRESS`
- `main` and PR #106: untouched

## Next ready task

Treat an official signed exact-byte manifest as the explicit external dependency; do not reclassify PREMIS, API metadata, TLS, or PDF signatures. The next internal ready task is to draft a machine-checkable, closed-schema signed-manifest contract and adversarial acceptance fixtures on a separate feature branch, but keep it non-authoritative and unconnected to the trust loader until an actual GPO/OFR-signed artifact exists and fresh independent Safety/Metrology reviews pass. A later evidence cycle may also re-fetch the dynamic OpenAPI after its 429 window or inspect an official newly published bulletin, but should not repeatedly retry unchanged rate-limited calls.

## Primary sources accessed 2026-09-18 UTC

- Cycle 182 checkpoint: https://github.com/dev091/Project-Om/blob/a58e16ba28086c136a4c27bfe136a3c0bc4759bb/research/operations/cycles/20260918T011417Z-cycle182-govinfo-xml-authentication-and-evidence-class.md
- GovInfo OpenAPI: https://api.govinfo.gov/govinfoapi/api-docs
- GovInfo developer hub: https://www.govinfo.gov/developers
- GovInfo API feature: https://www.govinfo.gov/features/api
- GovInfo authentication: https://www.govinfo.gov/about/authentication
- GovInfo digital preservation: https://www.govinfo.gov/about/digital-preservation
- GovInfo CFR help: https://www.govinfo.gov/help/cfr
- GovInfo CFR resources: https://www.govinfo.gov/bulkdata/CFR/resources
- CFR XML User Guide: https://www.govinfo.gov/bulkdata/CFR/resources/CFR-XML_User-Guide_v1.pdf
- OFR bulletin index: https://www.archives.gov/federal-register/write/newsletter
- Official API repository at frozen head: https://github.com/usgpo/api/tree/f5ae803d8e262cff7761f8661cce38d8e926af46
- Official bulk-data repository at frozen head: https://github.com/usgpo/bulk-data/tree/83a85170ce0bdd0cf218f6290bd739df8748e2ea
- W3C XML Signature 1.1: https://www.w3.org/TR/xmldsig-core/
- CMS: https://www.rfc-editor.org/rfc/rfc5652
- Time-Stamp Protocol: https://www.rfc-editor.org/rfc/rfc3161
- PKIX: https://www.rfc-editor.org/rfc/rfc5280
- OCSP: https://www.rfc-editor.org/rfc/rfc6960
- JWS: https://www.rfc-editor.org/rfc/rfc7515
