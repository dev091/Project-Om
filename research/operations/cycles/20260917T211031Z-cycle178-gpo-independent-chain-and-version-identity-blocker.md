# Cycle 178 — GPO independent-chain replay and version-identity blocker

- Cycle ID: `20260917T211031Z-cycle178-gpo-independent-chain-and-version-identity-blocker`
- Window: approximately `2026-09-17T20:55:00Z–21:10:31Z`
- Product target: draft PR #106, frozen head `3d75d48c28bdc7c41591ee0b993be0350b13d279`
- Operations basis: `64aedd9f8770cfea867587759fa3445044e1c55d`
- Main observed: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Overall verdict: `CHAIN_IDENTITY_PASS_BOUNDED__VERSION_AND_LTV_PENDING__NO_PROMOTION`
- Phase 1: `IN_PROGRESS`
- Publisher-authenticated bodies for the existing four-source manifest: unchanged `0/4`

## Ownership and preflight

The lead assistant re-read the required main plan, Phase 1 status, council configuration, research-council skill, operations lifecycle, PR #106 `AGENTS.md`, PR #2 workbench skill, PR #3 integration plan, and Cycle 177 checkpoint before acting. The observed heads remained:

- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`
- PR #106: `3d75d48c28bdc7c41591ee0b993be0350b13d279`

The commits remained readable and the formal GitHub review lists inspected for PRs #1, #2, #3, and #106 were empty. No product branch, source manifest, benchmark, test, workflow, PR metadata, permission, credential, deployment, or physical system was changed. All downloaded certificate and PDF evidence remained transient and was not added to the repository or promoted.

## Actual specialist executions

Three task-scoped read-only specialists independently reviewed the same frozen product and operations heads.

| Task | Team :: role | Runtime ID | Approximate window | Verdict |
|---|---|---|---|---|
| P1-E04-L | `epistemology_frontier::literature_reviewer` | `/root/cycle176_source_acquisition_design` | `20:55Z–21:07:55Z` | `PENDING__INDEPENDENT_ROOT_EVIDENCE_FOUND__VERSION_IDENTITY_UNRESOLVED` |
| P1-E04-M | `metrology_verification::reproducibility_reviewer` | `/root/cycle176_acquisition_path_metrology` | `20:55:54Z–21:05:06Z` | `FAIL_CURRENT_EVIDENCE__INDEPENDENT_REACQUISITION_PENDING` |
| P1-E04-S | `safety_ethics_governance::skeptic_red_team` | `/root/cycle176_nist_rights_audit` | completed observation `21:06:01Z` | `CONDITIONAL_NEW_REGULATORY_SOURCE_ONLY__REJECT_DROP_IN_OR_SCIENTIFIC_AUTHORITY` |

No specialist wrote repository state, retained a source body, sent an external message, or shared conclusions before returning its own verdict.

### Independent challenge results

The Metrology reviewer preserved the Cycle 177 whole-document integrity result but rejected promotion because resolver/direct URLs are not independent acquisitions and because embedded-root injection, stale signed editions, shared caches, wrong-but-valid granules, and absent revocation/LTV evidence remain viable attacks.

The Safety reviewer held that the candidate could support only the bounded statement that EPA Part 1065 uses H2 `2.01588` and O2 `31.9988 g/mol` as regulatory calculation constants. It cannot establish universal sample molar masses, isotope composition, uncertainty, the benchmark water mass, or formation enthalpy. Any future accepted record must use new versioned source/body/claim IDs and must not overwrite historical SRD records or the existing `0/4` manifest.

The Literature reviewer independently located DigiCert's official root and intermediate fingerprints, but identified a version-semantics contradiction: the static URL package says `CFR-2024-title40-vol37`, while the signed PDF body says `40 CFR Ch. I (7–1–25 Edition)` and contains a February 2026 build marker. URL year is therefore not adequate edition identity.

## Primary evidence and lead replay

Sources accessed 2026-09-17:

- GPO authentication guidance: https://www.govinfo.gov/about/authentication
- DigiCert trusted-root repository: https://knowledge.digicert.com/general-information/digicert-trusted-root-authority-certificates
- GovInfo CFR help and package/granule semantics: https://www.govinfo.gov/help/cfr
- Current eCFR corroboration: https://www.ecfr.gov/current/title-40/chapter-I/subchapter-U/part-1065/subpart-K/section-1065.1005

### GPO-published chain archive is stale for this candidate

GPO's authentication page says non-Adobe validators may import its published signing chain and links a post-August-2021 ZIP. The lead assistant downloaded that ZIP into transient storage and checked the page-published MD5:

- URL: `https://www.govinfo.gov/media/Cert_for_pdf_signed_beginning-August_2021.zip`
- bytes: `3,612`
- MD5: `0f8a7d477afbe511744ef2ae8a6090de` — exact match to the GPO page
- SHA-256: `e71d3d8af69d252fe8acaaa8c80c06e046eb6bb795236425379abf83a0e42592`

The archive contains only the older Symantec chain:

- `GPOEndEntity9.cer`
- `Symantec Class 3 Organizational Signing RSA CA.cer`
- `SymantecDocumentSigningRSARootCA.cer`

It does not contain the DigiCert chain used by the 2026 candidate. Result: `FAIL_STALE_GPO_ARCHIVE_FOR_CANDIDATE`. A page-level promise of a current chain is not evidence that the linked bytes authorize this leaf.

### Independently obtained DigiCert chain identity

The lead assistant downloaded the root and intermediate from DigiCert's official certificate repository, independently of the PDF's embedded certificates:

- Root PEM URL: `https://cacerts.digicert.com/DigiCertAssuredIDRootCA.crt.pem`
- Intermediate PEM URL: `https://cacerts.digicert.com/DigiCertDocumentSigningCA.crt.pem`
- Root PEM file SHA-256: `b52fae9cd8dcf49285f0337cd815deca13fedd31f653bf07f61579451517e18c`
- Intermediate PEM file SHA-256: `47f495158346cc3280f8b3cdd6cc2c7a463757acc9c08e0781031cca9b84d6bf`

DER certificate fingerprints:

- DigiCert Assured ID Root CA: `3e9099b5015e8f486c00bcea9d111ee721faba355a89bcf1df69561e3dc6325c`
- DigiCert Document Signing CA: `b9c3073aad74b368832f5497958e279b1d2777caf8841713b28ab10a4baa0810`

Both exactly match the PDF-embedded root and intermediate fingerprints and the fingerprints published by DigiCert. Using the independently downloaded root and intermediate, OpenSSL verified the PDF-embedded GPO leaf: `OK`.

Leaf details retained:

- SHA-256 fingerprint: `dc372708fa13f0314477f60d46ed5d06d3570bfc051e6aad15a3e5c2184c6122`
- subject: `O=U.S. Government Publishing Office, OU=Superintendent of Documents, CN=U.S. Government Publishing Office`
- issuer: `DigiCert Document Signing CA`
- serial: `06A8FBF0AFA584BCAFD9DD1210602F43`
- validity: `2025-03-12` through `2027-03-11`
- key usage: critical Digital Signature and Non Repudiation
- policy OID: `2.16.840.1.114412.3.21`

Result: independent chain identity and signature-path replay `PASS_BOUNDED`. This improves on Cycle 177's embedded-root-only replay, but it does not establish that GPO's current authorization policy pins this exact DigiCert leaf.

### Revocation and long-term validation remain unverified

The candidate exposes DigiCert CRL and OCSP locations. HTTPS retrieval of the CRL from `crl3.digicert.com` failed with HTTP 502. The single allowed retry against `crl4.digicert.com` also failed with HTTP 502. No further retry was made.

The CMS contained a signing-time attribute (`2026-02-25T18:23:03Z`) and message digest, but no RFC 3161 timestamp token was found. Therefore revocation status, trusted signing time, and long-term validation remain `PENDING`. A valid certificate path today is not equivalent to complete publisher authentication at signing time.

### Edition/package/body contradiction

The Cycle 177 candidate bytes remain:

- static URL path: `.../CFR-2024-title40-vol37/...sec1065-1109.pdf`
- PDF SHA-256: `f81fa8c55a4218690ee37993ed5f248cbaf907ab5a6bb355a5255b2453513ff7`
- bytes: `291,390`
- internal edition text: `40 CFR Ch. I (7–1–25 Edition)`
- internal build marker: `VerDate Feb 23, 2026`

GovInfo's CFR help describes annual editions and package/granule URL semantics, including Title 40's July 1 revision point. The `CFR-2024` package identity and a `7–1–25 Edition` signed body cannot both be silently treated as the edition identifier. Result: `REJECT_VERSION_IDENTITY_UNRESOLVED`.

A second PDF fetch through the same runtime, DNS, cache, proxy, or administrative boundary would not satisfy independent reacquisition. That gate remains `PENDING`.

## Acceptance and gates

- Candidate whole-document signature integrity: `PASS_BOUNDED`
- Independent DigiCert root/intermediate identity: `PASS_BOUNDED`
- Independent leaf certificate-path replay: `PASS_BOUNDED`
- GPO-published chain archive applicability: `FAIL_STALE_ARCHIVE`
- Leaf authorization and revocation/LTV: `PENDING`
- Edition/package/body identity: `REJECT_UNRESOLVED`
- Genuinely independent second acquisition: `PENDING`
- Rights-compatible regulatory-source use: `CONDITIONAL_BOUNDED`
- Scientific-authority or drop-in use: `REJECT`
- Existing manifest publisher-authenticated bodies: unchanged `0/4`
- Vishnu scientific gate: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`; no deployment or physical progression authorized
- Phase 1: `IN_PROGRESS`

No source record, claim, benchmark input, or manifest was promoted.

## Test disposition

Product code and repository-controlled inputs were unchanged. Product suites were not rerun. Prior exact-head evidence remains applicable to PR #106: targeted `56/56 ×2`, focused `143/143 ×2`, full `662/662 ×2`, Unicode `27/27 ×2`, and the `7,424`-byte safe-water artifact golden-identical. These software checks do not clear the source, Vishnu, Mahesh, or scientific-acceptance gates.

## Next ready work

1. Reconcile the exact candidate's package/granule metadata and signed body edition using official GovInfo records; fail closed if the contradiction cannot be resolved.
2. On a separately administered, non-intercepted boundary, reacquire the exact PDF and independently obtain the DigiCert trust artifacts, then compare bytes, headers, certificate metadata, and signature coverage.
3. Complete revocation/LTV evidence without repeated unchanged network retries.
4. Only after those gates pass, propose a new versioned CFR regulatory-constant source/body for H2/O2 and subject it to fresh Safety and Metrology review. Do not alter the existing four-source `0/4` manifest or infer water/enthalpy claims.
