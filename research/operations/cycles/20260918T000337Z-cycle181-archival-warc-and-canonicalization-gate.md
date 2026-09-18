# Cycle 181 — archival WARC and XML canonicalization gate

- Cycle ID: `20260918T000337Z-cycle181-archival-warc-and-canonicalization-gate`
- Status: `COMPLETED_WITH_BLOCKER`
- Recorded at: `2026-09-18T00:03:37Z`
- Repository: `dev091/Project-Om`
- Operations parent: `b026ce30cce5070aa05f9447f8191c6eb0327600`
- Frozen product candidate: PR #106 `3d75d48c28bdc7c41591ee0b993be0350b13d279`
- Main observed: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Phase: `Phase 1 — IN_PROGRESS`

## Purpose and ownership

Cycle 180 found an independently hosted Gov Archive copy whose XML document element matched the GovInfo package byte-for-byte but whose prolog did not. This bounded cycle tested two non-overlapping next paths without changing any acceptance rule:

1. reacquire the exact package or granule bytes from an independently administered archival capture/WARC; and
2. independently challenge whether the document-element match may be used as a separately versioned semantic-corroboration artifact.

No product, test, manifest, pull-request, main-branch, permission, credential, deployment, or physical-system change was made. The operations branch had one writer: the lead assistant. The branch parent and tree were re-read immediately before publication as `b026ce30cce5070aa05f9447f8191c6eb0327600` and `88597ac51211bfec8e7ee4618bc7a85c68afffb4`.

## Frozen evidence targets

| Target | Expected bytes | Expected SHA-256 | Gate |
|---|---:|---|---|
| `CFR-2024-title40-vol37.xml` | 5,377,715 | `6a1933d0b756d530d480eb09f874e4ac0bd997e95646cb59b43557bea8d932e2` | exact package-body reacquisition |
| `CFR-2024-title40-vol37-sec1065-1005.xml` | 67,097 | `edb4ff822d0fd560298a49086957efe718f23a88aa82d10f6ec137615167ef54` | exact granule-body reacquisition |
| Cycle 180 document-element suffix | 5,377,643 | `2e866f263b7535dd35205d4ea136ff56879e9877f598b2588981e22416a49225` | bounded semantic-body corroboration only |

The Cycle 180 mirror object remains distinct: its ZIP was 28,369,468 bytes with SHA-256 `74ed7feb...c0808`; its embedded XML was 5,377,682 bytes with SHA-256 `aa410860...1376`. It does not satisfy either exact-body target.

## Actual specialist executions

### P1-E07-M — `metrology_verification::reproducibility_reviewer`

- Runtime ID: `/root/cycle176_acquisition_path_metrology`
- Observed window: `2026-09-17T23:59:34Z`–`2026-09-18T00:03:44Z`
- Frozen inputs: PR #106 `3d75d48c28bdc7c41591ee0b993be0350b13d279`; operations `b026ce30cce5070aa05f9447f8191c6eb0327600`
- Question: can a distinct archival boundary yield an exact package/granule replay with WARC provenance?
- Verdict: `FAIL_NO_EXACT_INDEPENDENT_WARC_REPLAY__PENDING_BLOCKED_ARCHIVES__NO_PROMOTION`

Observed results:

- Arquivo.pt CDX returned HTTP 200 `text/x-ndjson` and zero records for both targets.
- Archive-It Memento timemaps for HTTP and HTTPS target variants returned a one-byte newline, SHA-256 `01ba4719c80b6fe911b091a7c05124b64eeece964e09c058ef8f9805daca546b`, with no mementos.
- Internet Archive availability requests returned HTTP 429 with `X-NID: INTERNET-ARCHIVE` and `X-RL: 0`. This is an access-rate blocker, not evidence of absence; it was not retried.
- Common Crawl collection/index requests returned proxy HTTP 502; one transient retry also returned 502. No further retry was made.
- Direct Wayback/CDX, a Jina-mediated Wayback query, the Memento aggregator, and the current boundary did not yield a replayable capture. Failures and rate limits were retained as negative/blocked results, not promoted to absence claims.
- No response body, WARC locator, capture timestamp, filename/offset/length, WARC record ID, or payload digest was acquired.

The specialist kept catalog discovery and replay-body verification as separate gates. Empty indexes are bounded negative evidence; 429/502 responses leave availability unknown.

### P1-E07-L — `epistemology_frontier::literature_reviewer`

- Runtime ID: `/root/cycle176_source_acquisition_design`
- End timestamp: `2026-09-18T00:01:34Z`
- Start timestamp: not captured before the first query; none is invented here.
- Frozen inputs: PR #106 `3d75d48c28bdc7c41591ee0b993be0350b13d279`; operations `b026ce30cce5070aa05f9447f8191c6eb0327600`
- Question: does USDocs/LOCKSS or another named independent institution expose object-level holdings, fixity, and node-local replay for either target?
- Verdict: `FAIL_NO_PUBLIC_OBJECT_LEVEL_COPY`

Findings:

- USDocs describes independently controlled participant copies and broad GovInfo preservation, but the public release pages do not identify either target object, a node, capture time, byte count, SHA-256, poll result, or node-local replay.
- LOCKSS documentation establishes that repositories, polling, repair, hashes, and replay mechanisms exist operationally. It does not expose a public USDocs TDB/AU status or object-level export that binds these exact targets.
- The legacy USDocs site redirects to descriptive material; conventional inventory paths did not expose a target record.
- FDLP Archive-It and general archive/catalog searches did not yield either exact filename/hash with capture provenance.
- Catalog membership, collection description, or a URL resolving to live GovInfo is not an independent byte acquisition.

Rights were not identified as the CFR XML blocker: GovInfo's preservation policy authorizes LOCKSS collection and service. The missing evidence is object-level independent custody, fixity, and replay.

### P1-E07-S — `safety_ethics_governance::skeptic_red_team`

- Runtime ID: `/root/cycle176_nist_rights_audit`
- Observed window: `2026-09-17T23:59:47Z`–`2026-09-18T00:01:31Z`
- Frozen inputs: PR #106 `3d75d48c28bdc7c41591ee0b993be0350b13d279`; operations `b026ce30cce5070aa05f9447f8191c6eb0327600`
- Question: may exact WARC evidence clear the existing gate, and may prolog-excluding canonicalization replace raw-byte equality?
- Verdict: `PATH_A_PENDING_EXACT_WARC__PATH_B_REJECT_AS_RAW_SUBSTITUTE__NO_GATE_CHANGE_NOW`

Decision:

- Path A, a pre-existing independently administered WARC, is eligible in principle. It passes only if the extracted HTTP entity body exactly matches one frozen target and is accompanied by request/response records, original/final URL, timestamp, status/MIME, verified WARC block and payload digests, decoding rules, non-truncation proof, accession/custody/fixity history, and evidence that replay was local rather than a live-origin proxy.
- Path B, the Cycle 180 suffix hash, remains `PASS_BOUNDED_CORROBORATION` only. Slicing from `<CFRDOC>` is a custom byte-subset transform, not W3C Canonical XML. It does not prove whole-object equality, provenance, publisher authentication, official/legal status, or scientific authority.
- A future semantic-equivalence policy must be separately versioned, preserve both raw bodies, pin a network-disabled resource-bounded parser and algorithm, fail closed on DTD/entities/XInclude/signatures/unknown prolog directives, use an explicit prolog allowlist, add encoding/namespace/signature-wrapping/resource-exhaustion regressions, and receive fresh Safety and Metrology review. It cannot silently replace the exact-byte gate.

## Lead-assistant verification

The lead assistant re-read the current operations head/tree and synthesized the three independent reports. The W3C specifications were checked directly:

- Canonical XML describes a deterministic serialization of an XML node-set and normalizes physical differences such as encoding, line endings, attribute order, entity/CDATA representation, and namespace/default-attribute context.
- Canonicalization removes the XML declaration and document type declaration under its specified processing model; this does not turn a custom suffix slice into canonical XML.
- XML Signature security guidance requires transforms and referenced content to be unambiguous and warns that excluded/external content can affect meaning or presentation.

Therefore a derived canonical hash, if later governed, may add a new semantic-corroboration dimension. It cannot authenticate a source body or backfill the existing raw-byte requirement.

## Evidence grades, contradictions, uncertainty, and falsifiers

| Claim | Type | Grade | Result |
|---|---|---|---|
| Public Arquivo.pt/Archive-It indexes contain a target capture | measured query result | B within queried endpoints/time | not found |
| Internet Archive/Common Crawl contain no capture | inference | D | not established; access was rate-limited/blocked |
| USDocs preserves broad GovInfo content | source transcription | C for collection-level claim | plausible but not target-bound |
| A named USDocs node holds either exact target | external evidence | D | unverified |
| Cycle 180 suffixes are byte-identical | measured prior-cycle output | A for the defined suffix | pass |
| Suffix equality equals W3C C14N/whole-object equality | interpretation | F | rejected |
| Either CFR rendition is publisher authenticated | external evidence | F | not established |

Falsification/pass conditions for the next exact-reacquisition attempt:

1. A separately administered archive identifies the original target URL, capture time, HTTP 200 response, content type/encoding, redirect chain, WARC record ID/date, and either filename/offset/length or equivalent immutable locator.
2. WARC block/payload digests and an independently computed SHA-256 over the precisely decoded entity body verify.
3. The entity body is exactly 5,377,715 bytes / `6a1933d0...32e2`, or 67,097 bytes / `edb4ff82...ef54`.
4. The accession predates this investigation or has independently timestamped custody/fixity history; it is not a fresh fetch, shared cache, live-origin proxy, fabricated WARC, unresolved revisit, conversion record, truncated segment, compressed-container hash, or Cycle 180 bulk rendition.
5. Even a passing WARC clears only independent exact reacquisition. Publisher authentication, official/legal status, NIST scientific equivalence, Vishnu acceptance, and Mahesh authorization remain separate gates.

## Tests and source retention

No repository-controlled product input changed, so running the software suites again would not test the archival question. The exact PR #106 evidence remains the last applicable code evidence: targeted `56/56 ×2`, focused `143/143 ×2`, full `662/662 ×2`, Unicode `27/27 ×2`, and a 7,424-byte golden-identical safe-water artifact. These runs were not repeated or relabelled as Cycle 181 execution.

No source body, archive replay, WARC, or third-party copyrighted content was retained. Only query outcomes, identifiers, hashes, quantities, and citations are recorded.

## Gate state and next task

- Exact independent package/granule reacquisition: `FAIL/PENDING`
- Semantic document-element corroboration: `PASS_BOUNDED` (unchanged)
- Prolog-excluding transform as exact-byte substitute: `REJECT`
- Publisher-authenticated source bodies: `0/4`
- Vishnu scientific acceptance: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`; no physical progression or arbitrary-matter authorization
- Phase 1: `IN_PROGRESS`
- `main` and PR #106: untouched

Next ready task: from a clean, unthrottled boundary, make one bounded Internet Archive/CDX and Common Crawl index attempt. If a capture appears, verify its raw WARC range, record provenance, and exact entity-body hash. Independently, request/read an authorized USDocs participant TDB/AU-status plus node-export report for the exact package URL; a descriptive membership page is insufficient. A semantic-canonicalization proposal may proceed only as a separately versioned governance candidate and must not change the current raw-byte gate.

## Sources accessed 2026-09-17/18 UTC

- Cycle 180 checkpoint: https://github.com/dev091/Project-Om/blob/b026ce30cce5070aa05f9447f8191c6eb0327600/research/operations/cycles/20260917T230610Z-cycle180-govarchive-independent-body-corroboration.md
- GovInfo package XML locator: https://www.govinfo.gov/content/pkg/CFR-2024-title40-vol37/xml/CFR-2024-title40-vol37.xml
- GovInfo package PREMIS: https://www.govinfo.gov/metadata/pkg/CFR-2024-title40-vol37/premis.xml
- GovInfo preservation policy: https://www.govinfo.gov/about/policies
- GPO/OFR CFR XML guide: https://www.govinfo.gov/bulkdata/CFR/resources/CFR-XML_User-Guide_v1.pdf
- USDocs network: https://www.lockss.org/join-lockss/networks/digital-federal-depository-library-program
- USDocs content releases: https://www.lockss.org/usdocs-network-content-releases
- LOCKSS system documentation: https://docs.lockss.org/projects/manual/en/unstable/introduction/components.html
- ISO 28500:2017 WARC summary: https://www.iso.org/standard/68004.html
- Library of Congress WARC description: https://www.loc.gov/preservation/digital/formats/fdd/fdd000236.shtml
- W3C Canonical XML 1.1: https://www.w3.org/TR/xml-c14n/
- W3C Exclusive XML Canonicalization: https://www.w3.org/TR/xml-exc-c14n/
- W3C XML Signature 1.1: https://www.w3.org/TR/xmldsig-core/
- W3C XML 1.0: https://www.w3.org/TR/xml/

