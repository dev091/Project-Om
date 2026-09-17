# Cycle 180 — independent CFR mirror found; exact rendition mismatch retained

- Cycle ID: `20260917T230610Z-cycle180-govarchive-independent-body-corroboration`
- Window: approximately `2026-09-17T22:56:10Z–23:06:10Z`
- Product target: draft PR #106, frozen head `3d75d48c28bdc7c41591ee0b993be0350b13d279`
- Operations basis: `0e1d44216282b2924acc181646ee29be476254b6`
- Main observed: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Overall verdict: `PASS_INDEPENDENT_SEMANTIC_CORROBORATION__FAIL_EXACT_RAW_REACQUISITION__NO_PROMOTION`
- Phase 1: `IN_PROGRESS`
- Publisher-authenticated bodies for the existing four-source manifest: unchanged `0/4`

## Ownership and preflight

The lead assistant re-read the required main plan, Phase 1 status, council configuration, research-council skill, operations lifecycle, PR #106 `AGENTS.md`, PR #2 workbench skill, PR #3 integration plan, and Cycle 179 checkpoint. Observed heads and formal GitHub review submissions were:

| PR | Head | State | Formal reviews |
|---|---|---|---|
| #1 | `934fc0194b014b65588191f61ec698ffe1d864d0` | open draft | 0 |
| #2 | `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d` | open draft | 0 |
| #3 | `d2800e79b6cea92058e587e860553d44f3442fcf` | open draft | 0 |
| #106 | `3d75d48c28bdc7c41591ee0b993be0350b13d279` | open draft | 0 |

Required file blobs read during preflight:

- main plan: `7e167ace4db01204fe509c30a4baa36e38fe3f67`
- Phase 1 status: `fbfc86a584516c73e4651127fc6fae650c4a107e`
- council: `d3876af122f5aebcc57fa1b7bf1500c58f3a27a8`
- research-council skill: `a21d362b720a01311fe179d68e4fab57f81f2873`
- operations lifecycle: `b0c6cc46423052f2190421618356bfa1a37cc6dc`
- Cycle 179 checkpoint: `c86c6a2bebe3b93bff6d5a8e754a7b8bc6a08278`
- PR #106 AGENTS: `e58f6677f778f58f0df16ad537729c3da39879e1`
- PR #2 workbench skill: `793dd280bcb8c3d34155fb0c36629f004a9d9e0a`
- PR #3 integration plan: `d9ccb6b2d3a0fbb592d91038ed599bffaa1f5ac8`

Immediately before this write, `om-research-operations` still pointed to Cycle 179 commit `0e1d44216282b2924acc181646ee29be476254b6`, tree `b23f1299e7764f9042b88c179efc4a3eea1fae20`. This cycle used one writer and a non-forced fast-forward update.

No product branch, manifest, benchmark, test, workflow, PR metadata, permission, credential, deployment, or physical system was changed. Source bodies were streamed only in a specialist process and were not retained or promoted.

## Actual specialist executions

Three task-scoped read-only specialists independently investigated the frozen target.

| Task | Team :: role | Runtime ID | UTC window | Verdict |
|---|---|---|---|---|
| P1-E06-L | `epistemology_frontier::literature_reviewer` | `/root/cycle176_source_acquisition_design` | `22:56:53Z–23:03:00Z` | `FAIL_NO_INDEPENDENT_EXACT_ACQUISITION`; USDocs is a strong preservation candidate but exposes no object-level public replay/fixity record |
| P1-E06-M | `metrology_verification::reproducibility_reviewer` | `/root/cycle176_acquisition_path_metrology` | `22:57:14Z–23:04:32Z` | `PASS_SEMANTIC_CORROBORATION__FAIL_EXACT_RAW_REACQUISITION` |
| P1-E06-S | `safety_ethics_governance::skeptic_red_team` | `/root/cycle176_nist_rights_audit` | `22:57:45Z–22:59:17Z` | `REJECT_NO_PROMOTION__DESIGN_BOUNDARY_ONLY` |

No specialist wrote repository state, retained a source body, sent an external message, or shared conclusions before its initial independent verdict. There were no specialist runtime failures or retries in this cycle.

## Independent mirror discovery

The Metrology specialist found a separately administered repository: Gov Archive, a Gov Glance Foundation project storing its mirror on DigitalOcean Spaces.

Primary mirror records accessed 2026-09-17:

- catalog: https://archive.govglance.org/mirror
- CFR manifest: https://govarchive-mirror.nyc3.digitaloceanspaces.com/archive/govinfo-cfr/manifest.json
- checksum list: https://govarchive-mirror.nyc3.digitaloceanspaces.com/archive/govinfo-cfr/SHA256SUMS
- preserved ZIP object: https://govarchive-mirror.nyc3.digitaloceanspaces.com/archive/govinfo-cfr/raw/CFR/2024/title-40/CFR-2024-title-40.zip

The public catalog describes independent storage, monthly refreshes, unmodified source-agency files, and a manifest with source URL, byte count, SHA-256, and retrieval time. The manifest binds the relevant object as follows:

- source: `https://www.govinfo.gov/bulkdata/CFR/2024/title-40/CFR-2024-title-40.zip`
- source last-modified: `Thu, 18 Jun 2026 02:46:10 GMT`
- mirror retrieval: `2026-07-02T17:26:35.057Z`
- ZIP bytes: `28,369,468`
- ZIP SHA-256: `74ed7feb1e1cf0f732f83ad0ace9c075b229bdf4b13e437f5dd7ba62e95c0808`

The specialist's read-only streamed replay observed:

- HTTP status: `200`
- `Content-Length`: `28369468`
- `Last-Modified`: `Thu, 02 Jul 2026 18:48:16 GMT`
- `Content-Type`: `application/zip`
- ETag: `dfe1c168b7c6c887716e34dfde972b5f`
- example request ID: `tx00000b8176d4533b2f09c-006aac7163-89841c2-nyc3e`
- streamed SHA-256: exact manifest/checksum-list match
- streamed MD5: `dfe1c168b7c6c887716e34dfde972b5f`, matching the object ETag
- archive contents: 37 volume XML entries; no separately stored granule XML

This is a pre-existing capture through a separately administered storage boundary, not a GovInfo alias, PURL, or live proxy. It is therefore useful independent custody and semantic corroboration evidence. The manifest is unsigned and shares the mirror boundary with the object. In addition, the runtime's outbound TLS was intercepted by an OpenAI-issued local proxy certificate, so remote transport authentication and direct endpoint observation remain unverified.

## Exact result: versioned XML rendition mismatch

The mirror's embedded `CFR-2024-title40-vol37.xml` was:

- bytes: `5,377,682`
- SHA-256: `aa4108603d6cc9279da0392f1992effb170e39c7a8dc29c682de693ad6ba1376`

The Cycle 179 package target fixed by GovInfo PREMIS is:

- bytes: `5,377,715`
- SHA-256: `6a1933d0b756d530d480eb09f874e4ac0bd997e95646cb59b43557bea8d932e2`

Exact raw-byte reacquisition therefore failed.

The mismatch is limited to the XML prolog:

```text
Mirror bulk rendition:
<?xml version="1.0" encoding="UTF-8"?>

Package rendition:
<?xml version="1.0"?>
<?xml-stylesheet type="text/xsl" href="cfr.xsl"?>
```

From `<CFRDOC>` onward, both objects were exactly identical:

- bytes: `5,377,643` each
- SHA-256: `2e866f263b7535dd35205d4ea136ff56879e9877f598b2588981e22416a49225`
- byte equality: `true`

Replacing the mirror prolog with the package prolog deterministically produced the package target byte count and SHA-256. That is a reconstruction, not an acquisition, and is not accepted as an exact-body replay.

Consequences:

- independently administered custody: `PASS_BOUNDED`
- mirror ZIP manifest/fixity replay: `PASS_BOUNDED`
- independent regulatory-body byte agreement: `PASS_BOUNDED`
- exact package XML rendition reacquisition: `FAIL`
- exact granule XML reacquisition: `UNAVAILABLE`
- detached publisher signature/signed hash binding: `PENDING`
- publisher-authenticated existing source body: `REJECT`
- source promotion: `REJECT`

The 33-byte rendition difference is useful learning: the same publisher distributes semantically identical XML through bulk and package channels with different prologs. Exact raw-body requirements must name the rendition/channel; semantic equality cannot be silently substituted for byte identity.

## Other acquisition paths and negative evidence

The Literature specialist evaluated USDocs LOCKSS, NARA/OFR catalogs, NARA records schedules, Internet Archive, HathiTrust, UNT Digital Library, Library of Congress, FDLP catalogs, and Data.gov/GovInfo aliases.

- USDocs officially states that GovInfo content is geographically distributed and replicated. Its FAQ says GovInfo collections, file types, and metadata are harvested and each member controls its local copy. Public pages expose no archival-unit inventory, object digest, exact filename record, or downloadable node-local replay for either target.
- Normal LOCKSS proxy/serve behavior may check the live publisher first; a member-institution URL alone does not prove preserved node-local delivery.
- NARA recognizes annual CFR XML datasets but directs electronic access to GovInfo. Its permanent-record authority and catalogs do not expose a separately administered exact XML body or object-level fixity record.
- Internet Archive exact-filename/title search returned no records; exact granule Wayback CDX returned an empty list. Package CDX/availability and the single retry returned HTTP 502.
- HathiTrust, UNT, LOC, and FDLP searches produced catalog/print or unrelated results, not exact XML bytes.
- Exact target hash and filename web searches produced no results.
- Data.gov distributions point back to GovInfo and FDLP PURLs resolve to publisher content; neither is independent acquisition.

These are retained as bounded negative results. No repeated unchanged retries were made.

## Safety and epistemic boundary

Official/primary sources accessed 2026-09-17:

- GovInfo CFR help: https://www.govinfo.gov/help/cfr
- GPO/OFR CFR XML User Guide: https://www.govinfo.gov/bulkdata/CFR/resources/CFR-XML_User-Guide_v1.pdf
- GovInfo policies: https://www.govinfo.gov/about/policies
- GovInfo digital preservation: https://www.govinfo.gov/about/digital-preservation
- NARA/Data.gov CFR XML catalog: https://catalog.data.gov/dataset/code-of-federal-regulations-in-xml
- USDocs network: https://www.lockss.org/join-lockss/networks/digital-federal-depository-library-program
- USDocs FAQ: https://www.lockss.org/sites/g/files/sbiybj27616/files/media/file/digital_fdlp_faq_24.pdf

The independent Safety verdict remains fail-closed:

- CFR XML is explicitly unsigned and non-official. Even a perfect institutional replay cannot turn it into the official/legal CFR rendition.
- A qualifying mirror could support only a narrowly labeled regulatory-source transcription after new source/body/claim IDs and fresh review.
- It cannot replace NIST SRD evaluated scientific evidence, establish isotope/sample provenance or uncertainty, support water enthalpy, or clear Vishnu scientific acceptance.
- One XML body can carry H2 and O2 row-level links but remains one body and one publisher lineage, not two independent scientific confirmations.
- Rights are conditionally compatible for the U.S. Government XML, subject to incorporated third-party material, customary EPA/OFR/GPO credit, and no seal/logo or endorsement implication.
- Historical IDs and the existing four-source manifest must not be overwritten. Existing publisher-authenticated bodies remain `0/4`.

## Acceptance and falsification conditions

An exact-body pass requires an independently administered archive or WARC containing either:

1. the exact `5,377,715`-byte package XML with SHA-256 `6a1933…32e2`; or
2. the exact `67,097`-byte granule XML with SHA-256 `edb4ff…ef54`;

plus an object-level accession record, source locator, ingest hash, time-separated fixity history, independent storage/delivery boundary, response and route metadata, and a signed or otherwise tamper-evident acquisition record. Redirects, reverse proxies, live GovInfo fetches, catalog records, or post-hoc reconstruction fail.

A separate governed change could define a canonical semantic-body transform excluding the prolog. The current result would then be strong corroboration under that new policy. That option does not satisfy the present exact-raw-byte gate and must not be adopted implicitly.

Any content mismatch after `<CFRDOC>`, ambiguous Table 7 structure, publisher/mirror version overwrite, reuse of old source/body IDs, description of XML as official or scientific, or counting H2/O2 as two bodies falsifies acceptance.

## Test disposition

Product code and repository-controlled inputs were unchanged. Product suites were not rerun. Prior exact-head evidence remains applicable to PR #106: targeted `56/56 ×2`, focused `143/143 ×2`, full `662/662 ×2`, Unicode `27/27 ×2`, and the `7,424`-byte safe-water artifact golden-identical. These software checks do not clear source, scientific, Vishnu, or Mahesh gates.

## Current gates and next ready work

- independent semantic corroboration of the 2024 CFR regulatory body: `PASS_BOUNDED`
- exact independent raw-body reacquisition: `FAIL/PENDING`
- exact granule copy: `UNAVAILABLE`
- publisher authentication: `PENDING`
- new bounded regulatory-source proposal: `REJECT_CURRENT_EVIDENCE`
- existing publisher-authenticated bodies: `0/4`
- Vishnu scientific gate: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`; no deployment or physical progression authorized
- Phase 1: `IN_PROGRESS`

Next ready task: inspect an authorized named USDocs node or another independently administered archival WARC for the exact package/granule rendition and object-level fixity record. If no public read-only interface exists, queue the dependency rather than sending an unauthorized external request. A separately versioned canonicalization proposal may be researched, but cannot replace the existing exact-byte requirement without governed review.
