# Cycle 177 — rights-compatible source equivalence and GPO-signed body candidate

- Cycle ID: `20260917T200751Z-cycle177-rights-compatible-source-equivalence-and-gpo-signature`
- Window: approximately `2026-09-17T19:55:45Z–20:07:51Z`
- Product target: draft PR #106, frozen head `3d75d48c28bdc7c41591ee0b993be0350b13d279`
- Operations basis: `dfec7f397984a355140cc7ffb09d7f6c0125fa8a`
- Main observed: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Overall verdict: `PARTIAL_CANDIDATE_BYTES_ACQUIRED__NO_PROMOTION__SRC_WAT_001_BLOCKED`
- Phase 1: `IN_PROGRESS`
- Publisher-authenticated bodies for the existing four-source manifest: unchanged `0/4`

## Ownership and preflight

The lead assistant re-read the required main, operations, feature, workbench, and integration-branch instructions before this cycle. The observed heads remained:

- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`
- PR #106: `3d75d48c28bdc7c41591ee0b993be0350b13d279`

No product branch, source manifest, benchmark, test, workflow, PR metadata, permission, credential, deployment, or physical system was changed. The acquired files remained transient evidence and were not added to the repository or promoted.

Exact product records re-read from PR #106:

- `benchmarks/water_reference.json`: blob `7d58dd94c81368396115dd7de4c29222291778ca`
- benchmark evidence: blob `0734083bf54e611c95e9a671f8f810e9959978b2`
- rights ledger: blob `aaae1f248e271bd781b85334f4fa6df0280a3f28`
- shared mapping v9: blob `b89c3a8056f1cc6df95fe23cb0b133d44dea7f53`

## Actual specialist executions

Three task-scoped read-only specialists ran independently against the same frozen product and operations heads.

| Task | Team :: role | Runtime ID | Approximate window | Verdict |
|---|---|---|---|---|
| P1-E03-L | `epistemology_frontier::literature_reviewer` | `/root/cycle176_source_acquisition_design` | `19:55:54Z–20:00:49Z` | `PARTIAL_SUBSTITUTION_AVAILABLE__SRC001_NO_EXACT_MATCH` |
| P1-E03-M | `metrology_verification::reproducibility_reviewer` | `/root/cycle176_acquisition_path_metrology` | `19:55:54Z–20:01:01Z` | `FAIL__NO_NON_SRD_SOURCE_SET_WITH_RIGHTS_AND_AUTHENTICATABLE_EXACT_BYTES` |
| P1-E03-S | `safety_ethics_governance::skeptic_red_team` | `/root/cycle176_nist_rights_audit` | completed observation `19:58:42Z` | `REJECT_DROP_IN_SUBSTITUTION__CONDITIONAL_VERSIONED_MIGRATION_ONLY` |

No specialist wrote repository state, downloaded or retained a body, sent an external message, or shared conclusions before returning its own verdict.

## Independent findings

All three reviews preserve the Cycle 176 block:

1. No rights-compatible non-SRD source set was found that exactly establishes the complete `SRC-WAT-001` tuple: H2O(l), `18.0153 g/mol`, `-285.830 ±0.040 kJ/mol`, `298.15 K`, and `1 bar`, with compatible uncertainty semantics and independently authenticatable exact bytes.
2. Rossini supports sign, liquid phase, and the approximate 285.9 kJ/mol scale, but distinguishes `285.775` international from `285.890` absolute kJ/mol at 25 °C and 1 atm. It is not a drop-in source for the modern evaluated claim.
3. NBS IR 82-2401 and NIST-JANAF report `±0.042`, not `±0.040`. JANAF/SRD13 is also within the SRD restriction.
4. CIAAW atomic weights are composition-sensitive intervals. Selecting values to preserve the golden output without an explicit derivation would be unsafe.
5. Historical source IDs, rights records, mappings, tests, and the golden artifact must not be silently retargeted. Any replacement requires new versioned source/body IDs, explicit field-level semantics, contradiction records, authenticated exact bytes, and fresh review.

A bounded partial path remains: official 40 CFR §1065.1005 Table 7 states conventional regulatory constants `M_H2 = 2.01588 g/mol` and `M_O2 = 31.9988 g/mol`. The same table gives water as `18.01528`, so it cannot replace `SRC-WAT-001`.

Primary pages inspected on 2026-09-17:

- current eCFR text: https://www.ecfr.gov/current/title-40/chapter-I/subchapter-U/part-1065/subpart-K/section-1065.1005
- GovInfo access and public-domain policy: https://www.govinfo.gov/about/policies
- GovInfo PDF authentication description: https://www.govinfo.gov/about/authentication

## Lead-assistant acquisition and exact-byte evidence

The lead assistant performed a bounded acquisition into transient storage only.

### Negative control retained

The literal static path ending in `sec1065-1005.pdf` returned a GPO-signed 263,968-byte PDF whose extracted text covered §1065.935 through §1065.1001 and did **not** contain the target Table 7 values.

- SHA-256: `4145eb53058748b5bdb48584606f5f138ff2722706cde4017cedc2677f27b8ff`
- HTTP: `200`
- Result: `REJECT_WRONG_GRANULE`

A guessed `CFR-2025-title40-vol37-sec1065-1005.pdf` URL returned a 44,165-byte HTML error body, not a PDF.

- SHA-256: `598bb28b1295e58c38f8b9e51250a7ca047d1124411b06ec8aeff92623175525`
- Result: `REJECT_NOT_PDF`

These results falsify filename-based acceptance and the initial assumption that the literal section-number URL identified the correct granule.

### Correct GovInfo link-resolved candidate

GovInfo's link resolver:

`https://www.govinfo.gov/link/cfr/40/1065?link-type=pdf&sectionnum=1109&year=mostrecent`

redirected to:

`https://www.govinfo.gov/content/pkg/CFR-2024-title40-vol37/pdf/CFR-2024-title40-vol37-sec1065-1109.pdf`

The two URLs, fetched through the same runtime boundary, produced byte-identical files:

- bytes: `291,390`
- SHA-256: `f81fa8c55a4218690ee37993ed5f248cbaf907ab5a6bb355a5255b2453513ff7`
- direct-vs-resolver comparison: `0` byte mismatches
- PDF: version 1.7, 4 pages
- exact extracted rows: `M_H2 = 2.01588`, `M_H2O = 18.01528`, `M_O2 = 31.9988`, units `g/mol`

The embedded detached signature covered the whole document:

- field: `USGPOSignature`
- signer common name: `U.S. Government Publishing Office`
- signing time: `2026-02-25T13:23:03-05:00`
- signing hash: SHA-256
- signature validation: cryptographically valid
- leaf certificate SHA-256 fingerprint: `DC:37:27:08:FA:13:F0:31:44:77:F6:0D:46:ED:5D:06:D3:57:0B:FC:05:1E:6A:AD:15:A3:E5:C2:18:4C:61:22`
- leaf validity: 2025-03-12 through 2027-03-11
- issuer: `DigiCert Document Signing CA`
- embedded root: `DigiCert Assured ID Root CA`, SHA-256 fingerprint `3E:90:99:B5:01:5E:8F:48:6C:00:BC:EA:9D:11:1E:E7:21:FA:BA:35:5A:89:BC:F1:DF:69:56:1E:3D:C6:32:5C`

OpenSSL verified the leaf through the embedded intermediate when the embedded root was explicitly supplied. The host trust store did not contain that legacy document-signing root and failed with `unable to get local issuer certificate`. Therefore this cycle establishes valid document integrity and a concrete signer chain candidate, but does **not** claim an independently trusted root or publisher-authenticated promotion.

The resolver and direct URL are two names for the same GovInfo object and traversed the same runtime/network boundary. Their byte match is repeatability evidence, not independent reacquisition.

## Acceptance and gates

- Rights-compatible H2/O2 source candidate: `FOUND`
- Correct signed candidate bytes: `ACQUIRED_TRANSIENT_ONLY`
- Content/value/unit extraction: `PASS_BOUNDED`
- Cryptographic document integrity: `PASS_BOUNDED`
- Independent trust-anchor validation: `PENDING`
- Independent second acquisition: `PENDING`
- Drop-in substitution of existing source IDs: `REJECT`
- `SRC-WAT-001` exact replacement: `NOT_FOUND`
- Existing manifest publisher-authenticated bodies: `0/4`
- Vishnu scientific gate: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`; no physical progression or deployment authorized
- Phase 1: `IN_PROGRESS`

## Test disposition

Product code and repository-controlled benchmark inputs were unchanged. Product suites were not rerun. The prior exact-head evidence remains applicable to PR #106: targeted `56/56 ×2`, focused `143/143 ×2`, full `662/662 ×2`, Unicode `27/27 ×2`, and the 7,424-byte safe-water artifact golden-identical. This cycle does not relabel those software checks as scientific acceptance.

## Next ready work

1. Validate the GPO signer chain against an independently obtained, pinned GPO/DigiCert trust anchor; the embedded root alone is insufficient.
2. Reacquire the exact `f81fa8c…3513ff7` PDF through a genuinely distinct non-intercepted trust boundary and compare hashes and signature metadata.
3. If both pass, propose a separately versioned shared CFR source/body and remap only the H2/O2 mass claim after fresh Safety and Metrology review. Preserve historical SRD records.
4. Keep `SRC-WAT-001` blocked and continue searching for an exact rights-compatible source or revise the benchmark only through explicit governed scientific change. Do not infer `±0.040`, 1-bar equivalence, or water molar-mass rounding.
