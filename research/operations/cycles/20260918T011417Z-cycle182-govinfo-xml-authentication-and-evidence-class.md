# Cycle 182 — GovInfo XML authentication and evidence-class decision

- Cycle ID: `20260918T011417Z-cycle182-govinfo-xml-authentication-and-evidence-class`
- Status: `COMPLETED_WITH_BLOCKER`
- Recorded at: `2026-09-18T01:14:17Z`
- Repository: `dev091/Project-Om`
- Operations parent: `e5438d6ca0426723e3c51c851cbd6084f62217b3`
- Frozen product candidate: PR #106 `3d75d48c28bdc7c41591ee0b993be0350b13d279`
- Main observed: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Phase: `Phase 1 — IN_PROGRESS`

## Purpose, continuity, and ownership

Cycle 181 left two explicit questions: whether a public independent archive exposes exact package/granule bytes, and whether publisher fixity plus independent document-element corroboration can support a strictly bounded claim without being misrepresented as authentication. Cycle 182 answered both questions against the immutable Cycle 181 checkpoint.

The lead assistant re-read the current main plan, Phase 1 status, council configuration, research-council skill, operations contract, Cycle 181 checkpoint, PR #106 `AGENTS.md`, PR #2 workbench skill, and PR #3 integration plan from their actual refs. Current heads were rechecked:

| Ref | Head | State / reviews |
|---|---|---|
| `main` | `9a6265a503dcaf2e56298927355859e9e8aa6b9c` | unchanged |
| PR #1 | `934fc0194b014b65588191f61ec698ffe1d864d0` | open draft / 0 GitHub reviews |
| PR #2 | `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d` | open draft / 0 GitHub reviews |
| PR #3 | `d2800e79b6cea92058e587e860553d44f3442fcf` | open draft / 0 GitHub reviews |
| PR #106 | `3d75d48c28bdc7c41591ee0b993be0350b13d279` | open draft / 0 GitHub reviews |

No ownership conflict or newer operations writer was observed. Immediately before publication, `om-research-operations` was still at parent `e5438d6ca0426723e3c51c851cbd6084f62217b3`, tree `3574ad2b9d8dbe9f5f15d775b9e10c1a1cc33c05`. This checkpoint is the only repository write. No product, test, manifest, pull request, main branch, credential, permission, external message, deployment, or physical system was changed.

## Frozen evidence targets

| Object | Expected bytes | Expected SHA-256 |
|---|---:|---|
| GovInfo package XML | 5,377,715 | `6a1933d0b756d530d480eb09f874e4ac0bd997e95646cb59b43557bea8d932e2` |
| GovInfo granule XML | 67,097 | `edb4ff822d0fd560298a49086957efe718f23a88aa82d10f6ec137615167ef54` |
| Cycle 180 document-element octets | 5,377,643 | `2e866f263b7535dd35205d4ea136ff56879e9877f598b2588981e22416a49225` |

The third object is an explicitly custom byte subset. It is not W3C Canonical XML and remains bounded semantic corroboration only.

## Actual specialist executions

### P1-E08-L — `epistemology_frontier::literature_reviewer`

- Runtime ID: `/root/cycle182_govinfo_auth`
- Observed window: `2026-09-18T01:06:21Z`–`2026-09-18T01:13:10Z`
- Frozen basis: PR #106 `3d75d48c28bdc7c41591ee0b993be0350b13d279`; operations `e5438d6ca0426723e3c51c851cbd6084f62217b3`
- Verdict: `FAIL_NO_PUBLISHER_AUTHENTICATED_XML_BINDING__PREMIS_FIXITY_ONLY__NO_PROMOTION`

Official-source findings:

1. The current package PREMIS identifies XML file object `D09002ee1ded2fb18`, with exactly one fixity block: SHA-256 `6a1933d0b756d530d480eb09f874e4ac0bd997e95646cb59b43557bea8d932e2`, 5,377,715 bytes, originator `FDsys`. Digest event `6a3b6e31-ba93-40e4-be33-0a5e05eca1bb` records successful calculation at `2026-02-25T13:41:02-05:00` by `Documentun Server 23.2.0000.0165 Linux64.Oracle`. This is useful publisher-repository fixity, not a cryptographic publisher signature.
2. The only `signatureInformation` block belongs to PDF object `D09002ee1ded2fb16`, original name `CFR-2024-title40-vol37.pdf`; its `signatureValue` is empty. XML object `D09002ee1ded2fb18` has no `signatureInformation`.
3. Neither the exact granule filename nor `edb4ff822d0fd560298a49086957efe718f23a88aa82d10f6ec137615167ef54` appears in package PREMIS.
4. The joint GPO/OFR CFR XML User Guide says CFR XML downloads are not digitally signed and limits official-online status to PDF/Text. The guide is dated `2009-12-17`, so it is historical policy evidence, not by itself proof of every current implementation detail.
5. Current GovInfo authentication guidance still documents certificate authentication for PDFs and whole-document PDF signatures; it documents no XML/ZIP signature or transitive PDF-to-XML hash binding.
6. The package API summary returned `packageId`, `lastModified=2026-02-25T18:47:40Z`, and PREMIS/XML/ZIP/PDF/MODS download links, but no checksum or signature field. One granule-summary follow-up returned `OVER_RATE_LIMIT` and was not retried.
7. The CFR collection sitemap recorded package `lastmod=2026-02-25T18:48:00.020Z`; the bulk-data sitemap recorded XML `lastmod=2026-02-25T18:48:00.064Z`. These are change metadata, not signed hashes.
8. Bounded `HEAD` observations exposed no `Digest`, `Content-MD5`, `Signature`, or `ETag` header. The observed ZIP response reported 231,847,354 bytes and last-modified `2026-07-23T10:20:27Z`; PDF reported 13,109,356 bytes. Transport headers do not establish publisher authentication.

The contradiction is resolved: PREMIS binds the package XML to repository-authored fixity, while the public authentication mechanism binds PDFs. The inspected public materials provide no publisher-authenticated machine-readable binding for either XML target.

### P1-E08-M — `metrology_verification::reproducibility_reviewer`

- Runtime ID: `/root/cycle182_exact_mirror`
- Earliest recorded endpoint time: `2026-09-18T01:07:20Z`; the exact run start was not captured before the first query and is not invented.
- End: `2026-09-18T01:12:28Z`
- Frozen basis: PR #106 `3d75d48c28bdc7c41591ee0b993be0350b13d279`; operations `e5438d6ca0426723e3c51c851cbd6084f62217b3`
- Verdict: `FAIL_NO_EXACT_INDEPENDENT_OBJECT__PENDING_ARCHIVE_AND_INDEX_ACCESS__NO_PROMOTION`

Bounded index evidence:

- Common Crawl catalog returned HTTP 200 and identified current index `CC-MAIN-2026-34` (2026-08-07 through 2026-08-20). Exact package index query returned proxy HTTP 502 twice, including the single allowed retry. Availability is unknown.
- Internet Archive CDX package query returned HTTP 503 twice. Granule query timed out once, then returned HTTP 503 on the single retry. Headers indicated a temporarily unavailable/shared boundary, so this is an access blocker, not absence evidence.
- Sourcegraph public code index, with archived repositories and forks included, returned `0` path matches and no skips for the exact package filename. Exact package SHA-256 search also returned `0` matches and no skips. Granule hash search returned `0` matches but had a shard-limit skip, so it was incomplete.
- GitHub REST code search required authentication (`401`); GitHub web search required sign-in. GitLab global blob searches returned `401`. These endpoints were blocked, not interpreted as absence.
- No independently held object, WARC locator, record ID, capture timestamp, byte count, or matching digest was obtained. No body was retained.

### P1-E08-S — `safety_ethics_governance::skeptic_red_team`

- Runtime ID: `/root/cycle182_policy_redteam`
- Observed window: `2026-09-18T01:04:36Z`–`2026-09-18T01:09:29Z`; the exact spawn instant was unavailable, so the start uses the run-context time and is labelled accordingly.
- Frozen basis: PR #106 `3d75d48c28bdc7c41591ee0b993be0350b13d279`; operations `e5438d6ca0426723e3c51c851cbd6084f62217b3`
- Verdict: `PASS_DESIGN_ONLY_FOR_BOUNDED_TRANSCRIPTION__REJECT_AUTHENTICATION_AND_GATE_USE__NO_PRODUCT_IMPLEMENTATION_NOW`

The reviewer found that a separately versioned class is defensible only if it is explicitly non-authenticating. Candidate name:

`PUBLISHER_FIXITY_PLUS_INDEPENDENT_DOCUMENT_ELEMENT_CORROBORATION_V1`

It may support only a lexical statement such as: two independently administered renditions contain the same raw lexeme and unit at one unique structural locator. It must contribute zero to publisher-authenticated counts, source promotion, official/legal status, scientific acceptance, Vishnu, Mahesh, or Phase 1 closure.

Authority hierarchy:

1. trusted publisher signature over exact body identity, algorithm, digest, and signing time;
2. publisher-fixed exact body plus genuinely independent exact-byte custody/reacquisition;
3. proposed non-authenticating class: publisher PREMIS-fixed body plus pre-existing independent byte-identical claim-bearing document element;
4. publisher body/PREMIS alone;
5. mirror/manifest alone;
6. caller flags, local fixtures, reconstructed bytes, or prose assertions.

The proposed class requires immutable policy and transform IDs, both raw input hashes and sizes, publisher PREMIS object/event identifiers, independent custodian/container provenance, unique structural locator and occurrence count, exact lexical octets and unit, edition/lineage ID, a resource-bounded offline XML scan, and a reproducible extraction receipt. Cycle 180's transform must be called `DOCUMENT_ELEMENT_OCTETS`, never C14N.

It fails closed on any DTD, non-predefined entity, XInclude, external schema/resource, relative namespace, `xml:base`, processing instruction within the root, invalid encoding, malformed/truncated body, non-unique locator, unit/edition mismatch, post-hoc reconstruction, live-origin proxy, mutable policy/transform, or document-element mismatch.

Principal attacks retained:

- unsigned PREMIS and content can be rewritten together;
- a mirror and its manifest share one administrative boundary;
- a late mirror may copy current publisher bytes after the investigation;
- dropping the prolog also drops an `xml-stylesheet` processing instruction and may change application/presentation behavior;
- parser differentials, DTD defaults, entities, namespaces, `xml:base`, XInclude, signature/XPath wrapping, duplicate rows, and encoding tricks can preserve displayed digits while changing underlying meaning;
- one CFR lineage cannot be counted as multiple independent scientific sources or supply isotope basis, thermochemical uncertainty, or practical controllability.

Implementation is not justified now. The class is recorded as a design-only governance candidate. It must not enter the PR #106 trust loader or source manifest until immutable raw evidence, a pinned transform implementation, adversarial fixtures, and fresh independent Safety/Metrology review exist.

## Lead-assistant verification and evidence grades

The lead assistant independently checked current GovInfo public guidance on 2026-09-18 UTC:

- GovInfo states that its digital-signature authenticity mechanism is applied to PDFs and validates whole PDF documents.
- GovInfo describes PREMIS persistence and file fixity checking as digital-preservation controls. Repository trust/fixity does not itself provide a detached signature over these XML bytes.
- GovInfo API and sitemap documentation provide access and update discovery, not a documented XML-signing mechanism.

| Claim | Type | Grade | Result |
|---|---|---|---|
| PREMIS binds package XML hash/size | source transcription plus direct parse | B | pass as publisher fixity |
| PREMIS authenticates publisher identity cryptographically | interpretation | F | rejected |
| Signed PDF transitively authenticates XML | interpretation | F | rejected; no hash link found |
| Public docs announce current XML signature mechanism | source review | B within inspected materials | not found |
| Independent exact package/granule copy exists publicly | archive/index review | D | unresolved; major indexes blocked |
| Document-element corroboration supports bounded lexical transcription | governance design | C pending immutable implementation evidence | design-only pass |
| Proposed class changes `0/4` or scientific gates | governance claim | F | rejected |

## Falsification and upgrade conditions

A publisher-authentication pass requires an official GPO/OFR detached CMS, XMLDSIG, JWS, or signed manifest that cryptographically covers the exact XML URI/version, byte count, and SHA-256—including `edb4ff822d0fd560298a49086957efe718f23a88aa82d10f6ec137615167ef54` for the granule—with a verifiable publisher certificate chain, signing time, and revocation/LTV evidence.

An independent exact-reacquisition pass additionally requires a separately administered pre-existing object or WARC with original URL, capture/accession time, immutable locator, status/MIME/redirect/decoding/non-truncation evidence, block/payload digest, exact entity-body SHA-256, custody/fixity history, and proof of local replay rather than a live publisher proxy. A mismatching independently reacquired exact body falsifies the frozen target identity.

An implementation of the design-only evidence class requires repository-backed immutable raw evidence, a pinned resource-bounded offline transform, all listed attack regressions, stable new evidence/claim IDs, and fresh independent review. Discovery that the mirror is a live proxy, shared cache, post-investigation copy, or mutable object falsifies its independence.

## Tests, retention, and gate state

No repository-controlled product input changed, so software suites were not rerun. The last applicable exact PR #106 evidence remains: targeted `56/56 ×2`, focused `143/143 ×2`, full `662/662 ×2`, Unicode `27/27 ×2`, and 7,424-byte golden-identical safe-water output. These runs are not relabelled as Cycle 182 execution.

No new source body, WARC, or third-party object was retained in the repository. Only measurements, identifiers, hashes, timestamps, citations, negative results, and the governance decision are persisted.

- Publisher XML fixity: `PASS_BOUNDED`
- Publisher-authenticated XML binding: `FAIL`
- Exact independent reacquisition: `FAIL/PENDING`
- Proposed evidence class: `PASS_DESIGN_ONLY`; not implemented or accepted by trust loader
- Publisher-authenticated source bodies: `0/4`
- Vishnu scientific acceptance: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`; no physical progression or arbitrary-matter authorization
- Phase 1: `IN_PROGRESS`
- `main` and PR #106: untouched

## Next ready task

Inspect the current GovInfo OpenAPI schema and post-2009 GPO/OFR authentication bulletins for an announced XML-signing endpoint or policy revision. If none exists, the actionable external dependency is an official signed manifest; do not reclassify PREMIS fixity. In parallel, make one bounded exact-archive lookup from a clean, unthrottled boundary. Product implementation of the proposed evidence class remains queued behind immutable raw evidence and fresh independent reviews.

## Primary sources accessed 2026-09-18 UTC

- Cycle 181 checkpoint: https://github.com/dev091/Project-Om/blob/e5438d6ca0426723e3c51c851cbd6084f62217b3/research/operations/cycles/20260918T000337Z-cycle181-archival-warc-and-canonicalization-gate.md
- GovInfo package PREMIS: https://www.govinfo.gov/metadata/pkg/CFR-2024-title40-vol37/premis.xml
- GovInfo authentication guidance: https://www.govinfo.gov/about/authentication
- GovInfo digital preservation: https://www.govinfo.gov/about/digital-preservation
- GovInfo developer hub: https://www.govinfo.gov/developers
- GovInfo API documentation: https://api.govinfo.gov/docs/
- GovInfo CFR XML User Guide: https://www.govinfo.gov/bulkdata/CFR/resources/CFR-XML_User-Guide_v1.pdf
- GovInfo CFR help: https://www.govinfo.gov/help/cfr
- W3C XML 1.0: https://www.w3.org/TR/xml/
- W3C Canonical XML 1.1: https://www.w3.org/TR/xml-c14n/
- W3C XML Signature 1.1: https://www.w3.org/TR/xmldsig-core/

