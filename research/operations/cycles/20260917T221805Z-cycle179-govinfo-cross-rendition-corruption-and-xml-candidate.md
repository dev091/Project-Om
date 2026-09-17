# Cycle 179 — GovInfo cross-rendition corruption and coherent XML candidate

- Cycle ID: `20260917T221805Z-cycle179-govinfo-cross-rendition-corruption-and-xml-candidate`
- Window: approximately `2026-09-17T21:56:55Z–22:18:05Z`
- Product target: draft PR #106, frozen head `3d75d48c28bdc7c41591ee0b993be0350b13d279`
- Operations basis: `0bc084b3841c41e1d8710e6b236abc74d6aa65a0`
- Main observed: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Overall verdict: `REJECT_WRONG_PDF_RENDITION__XML_COHERENT_PREMIS_FIXED__NO_PROMOTION`
- Phase 1: `IN_PROGRESS`
- Publisher-authenticated bodies for the existing four-source manifest: unchanged `0/4`

## Ownership and preflight

The lead assistant re-read the required main plan, Phase 1 status, council configuration, research-council skill, operations lifecycle, PR #106 `AGENTS.md`, PR #2 workbench skill, PR #3 integration plan, and Cycle 178 checkpoint. Observed heads and formal GitHub review submissions were:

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
- Cycle 178 checkpoint: `acd16b31d8a6063f531dc5f1eb8b1cab0153e4f8`
- PR #106 AGENTS: `e58f6677f778f58f0df16ad537729c3da39879e1`
- PR #2 workbench skill: `793dd280bcb8c3d34155fb0c36629f004a9d9e0a`
- PR #3 integration plan: `d9ccb6b2d3a0fbb592d91038ed599bffaa1f5ac8`

No product branch, manifest, benchmark, test, workflow, PR metadata, permission, credential, deployment, or physical system was changed. Acquired bodies remained transient evidence and were not promoted or committed.

## Actual specialist executions

Three task-scoped read-only specialists independently reviewed the frozen product and operations heads.

| Task | Team :: role | Runtime ID | UTC window | Verdict |
|---|---|---|---|---|
| P1-E05-L | `epistemology_frontier::literature_reviewer` | `/root/cycle176_source_acquisition_design` | `21:57:41Z–22:11:31Z` | `REJECT_WRONG_PDF_RENDITION` |
| P1-E05-M | `metrology_verification::reproducibility_reviewer` | `/root/cycle176_acquisition_path_metrology` | first attempt platform-capacity failure; single retry `22:00:52Z–22:06:14Z`; continuation through `22:17:31Z` | `CONFIRMED_CROSS_RENDITION_AND_MIXED_EDITION_CORRUPTION__NO_PROMOTION` |
| P1-E05-S | `safety_ethics_governance::skeptic_red_team` | `/root/cycle176_nist_rights_audit` | dispatch approximately `21:57Z`; completion observed `22:00:14Z` | `REJECT_NO_PROMOTION__NEW_REGULATORY_RECORD_ONLY_IF_GATES_PASS` |

The Metrology first attempt failed before execution because the selected model was at capacity. One and only one retry was made; it completed. No specialist wrote repository state, retained a source body, sent an external message, or shared conclusions before its initial independent verdict.

## Official identity reconciliation

Primary sources accessed 2026-09-17:

- GovInfo CFR help and annual-edition semantics: https://www.govinfo.gov/help/cfr
- GovInfo package MODS: https://www.govinfo.gov/metadata/pkg/CFR-2024-title40-vol37/mods.xml
- GovInfo package PREMIS: https://www.govinfo.gov/metadata/pkg/CFR-2024-title40-vol37/premis.xml
- §1065.1005 granule MODS: https://www.govinfo.gov/metadata/granule/CFR-2024-title40-vol37/CFR-2024-title40-vol37-sec1065-1005/mods.xml
- canonical package XML: https://www.govinfo.gov/content/pkg/CFR-2024-title40-vol37/xml/CFR-2024-title40-vol37.xml
- canonical package PDF: https://www.govinfo.gov/content/pkg/CFR-2024-title40-vol37/pdf/CFR-2024-title40-vol37.pdf
- quarantined mismatched PDF: https://www.govinfo.gov/content/pkg/CFR-2024-title40-vol37/pdf/CFR-2024-title40-vol37-sec1065-1109.pdf
- current eCFR corroboration: https://www.ecfr.gov/current/title-40/chapter-I/subchapter-U/part-1065/subpart-K/section-1065.1005

The package MODS establishes:

- package/record identifier: `CFR-2024-title40-vol37`
- date issued and original date issued: `2024-07-01`
- annual Title 40, Volume 37, parts 1060–1900
- preferred citation: `Code of Federal Regulations Title 40, Volume 37, July 1, 2024`
- ingestion and record creation: `2026-02-25`

The later 2026 dates describe processing, not a 2026 CFR edition.

## Decisive negative result: signed PDF rendition is semantically misbound

The Cycle 177/178 candidate:

- locator/granule ID: `CFR-2024-title40-vol37-sec1065-1109`
- bytes: `291,390`
- SHA-256: `f81fa8c55a4218690ee37993ed5f248cbaf907ab5a6bb355a5255b2453513ff7`

is definitively rejected as that granule's body.

Official metadata and XML identify `sec1065-1109` as §1065.1109, “Post-test sampler disassembly and sample extraction,” dated 2024-07-01. The corresponding XML is internally coherent:

- bytes: `14,069`
- SHA-256: `3ad2d9901f959661a70b534b7f195d26fc89cb5c160347b0b1bb4be4a253ebee`
- section: §1065.1109
- edition date: 2024-07-01

The PDF at the same locator instead contains 2025-edition §1065.1005/§1065.1010, no §1065.1109, and a February 2026 production marker. A valid GPO signature authenticates those bytes, not their semantic association with the package/granule identifier.

The resolver with `year=mostrecent` and explicit `year=2024` both lead to that same object. `year=2025` returned HTTP 400; predicted 2025 and 2026 package summaries returned 404. Resolver, API, and direct aliases share the same publisher/cache/transport boundary and are not independent reacquisitions.

Result: `REJECT_WRONG_GRANULE_AND_EDITION`. The exact PDF may be retained only as negative evidence, never as a canonical source.

## Whole-package replay: PREMIS-fixed and signed, but internally mixed

The lead assistant acquired the canonical whole-package PDF into transient storage and independently streamed the package XML. The Metrology reviewer replayed both.

### Whole-package PDF

GPO PREMIS declares:

- bytes: `13,109,356`
- SHA-256: `777fca306987cac16ba2c39b128b9183dd32336563136be789c2ca0435698512`

Observed bytes matched exactly. PDF signature inspection found:

- field: `USGPOSignature`
- signer: `U.S. Government Publishing Office`
- signing time: `2026-02-25T13:16:11-05:00`
- hash: SHA-256
- coverage: total document
- cryptographic validation: valid
- certificate trust: not established by the local NSS store

The cover says “Revised as of July 1, 2024” and “As of July 1, 2024.” However, interior pages including §1065.1005/Table 7 repeatedly say `40 CFR Ch. I (7–1–25 Edition)` and show `VerDate ... Feb 23, 2026`.

PREMIS records the PDF checksum at `2026-02-25T13:41:01-05:00` and signature assignment at `13:41:03-05:00`. Therefore:

- exact PDF fixity/provenance: `PASS`
- whole-document signature integrity: `PASS_BOUNDED`
- semantic edition coherence: `FAIL`

This is a consequential negative result: publisher signing and PREMIS fixity can bind semantically wrong mixed-edition content. Neither digest nor signature alone proves correct source identity.

### Whole-package XML

GPO PREMIS declares:

- bytes: `5,377,715`
- SHA-256: `6a1933d0b756d530d480eb09f874e4ac0bd997e95646cb59b43557bea8d932e2`

Observed bytes matched exactly. The XML is internally coherent with the 2024 package and contains §1065.1005 Table 7 rows:

- H2: `2.01588 g/mol`
- H2O: `18.01528 g/mol`
- O2: `31.9988 g/mol`

The canonical §1065.1005 granule XML is `67,097` bytes with SHA-256 `edb4ff822d0fd560298a49086957efe718f23a88aa82d10f6ec137615167ef54`, explicitly dated `2024-07-01`, and contains the same values.

Results:

- XML identity and internal semantics: `PASS_BOUNDED`
- PREMIS same-publisher fixity match: `PASS_BOUNDED`
- XML signature/publisher-authenticated binding: `PENDING`
- independent reacquisition: `PENDING`
- promotion: `REJECT_CURRENT_EVIDENCE`

The XML has no PREMIS `signatureInformation`. The XML, PREMIS, and headers traversed the same intercepted GovInfo boundary. Matching a same-publisher unsigned fixity record is valuable integrity evidence but not independent publisher authentication.

A lead attempt to use the official GovInfo API with its documented `DEMO_KEY` returned `OVER_RATE_LIMIT`; it was retained as a transient failure and not repeatedly retried. The Metrology specialist independently obtained the package/granule summary results used above.

## Independent scientific and safety boundaries

Official eCFR versioner checks for 2024-07-01, 2025-07-01, and 2026-09-15 all identify §1065.1005 and the same H2/H2O/O2 values, and identify §1065.1109 as sampler disassembly. This corroborates stability of the regulatory text; it does not repair or authenticate the mislabeled PDF.

The Safety verdict remains:

- rights: `PASS_CONDITIONAL` for unmodified U.S. Government work with full citation, no endorsement, and no extension to incorporated third-party material
- bounded regulatory claim: `PENDING`, eligible only through a new versioned `regulatory_calculation_constant` source/body/claim chain after identity/authentication/reacquisition gates
- scientific measurement authority or NIST SRD replacement: `REJECT`
- water benchmark or enthalpy support: `REJECT`
- silent overwrite of historical source/body/claim IDs: `REJECT`

No uncertainty, isotope/sample provenance, or evaluated-measurement status may be inferred from decimal digits in a regulatory calculation table. One body may support both H2 and O2 row-level claim links but must not be counted as two independent bodies.

## Acceptance and gates

- Previous candidate `f81fa8…3513ff7`: `REJECT_WRONG_RENDITION`
- Whole PDF exact fixity/signature: `PASS_BOUNDED`
- Whole PDF semantic correctness: `FAIL_MIXED_EDITION`
- Whole XML exact bytes/PREMIS fixity: `PASS_BOUNDED`
- Whole XML semantic consistency: `PASS_BOUNDED`
- Whole XML publisher authentication: `PENDING`
- Independent second acquisition: `PENDING`
- New bounded regulatory source promotion: `REJECT_CURRENT_EVIDENCE`
- Existing four-source publisher-authenticated bodies: unchanged `0/4`
- Vishnu scientific gate: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`; no deployment or physical progression authorized
- Phase 1: `IN_PROGRESS`

## Test disposition

Product code and repository-controlled inputs were unchanged. Product suites were not rerun. Prior exact-head evidence remains applicable to PR #106: targeted `56/56 ×2`, focused `143/143 ×2`, full `662/662 ×2`, Unicode `27/27 ×2`, and the `7,424`-byte safe-water artifact golden-identical. These software checks do not clear source, scientific, Vishnu, or Mahesh gates.

## Next ready work

1. Acquire the PREMIS-fixed XML hash `6a1933…32e2` through a genuinely separate depository/network/administrative boundary and compare exact bytes.
2. Obtain a detached publisher signature or official signed hash binding for that XML, or an official corrected PDF whose cover, body edition, section identity, and metadata agree.
3. Preserve both mismatched PDFs and the mixed whole-package PDF as negative evidence; do not relabel them accepted.
4. Only after independent authentication/reacquisition passes, propose a new CFR regulatory-constant source/body with new IDs and fresh Safety/Metrology review. Keep the existing four-source manifest at `0/4`.
