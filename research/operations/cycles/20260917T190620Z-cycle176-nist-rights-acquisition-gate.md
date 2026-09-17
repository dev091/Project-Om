# Cycle 176 — NIST rights and exact-byte acquisition gate

- Cycle ID: `20260917T190620Z-cycle176-nist-rights-acquisition-gate`
- Window: approximately `2026-09-17T18:55:54Z–19:06:20Z`
- Product target: draft PR #106, frozen head `3d75d48c28bdc7c41591ee0b993be0350b13d279`
- Operations parent: `fe6e52ae22d0fe6a4ec6b160f2e1f12460b8925b`
- Overall verdict: `BLOCKED_RIGHTS_AND_PUBLISHER_AUTHENTICATION`
- Source identities: `4/4`
- Publisher-authenticated source bodies: `0/4`
- Phase 1: `IN_PROGRESS`
- Writes in this cycle: this operations checkpoint only
- Product branches, `main`, PR #106, permissions, credentials, billing, deployments and physical systems: untouched

## Preflight and ownership

The lead assistant re-read the required current plans, phase status, council configuration, council and workbench skills, operations lifecycle contract, PR #3 integration plan, actual branch-specific instructions, current operations state, and current PR heads. The immutable heads inspected were:

- `main`: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- PR #1: `934fc019…`
- PR #2: `5bdfbc6c…`
- PR #3: `d2800e79…`
- PR #106: `3d75d48c28bdc7c41591ee0b993be0350b13d279`
- operations: `fe6e52ae22d0fe6a4ec6b160f2e1f12460b8925b`

No newer recovery PR or later operations checkpoint was found. The operations ref was re-read immediately before publication and remained at the expected parent. An initial PR-search request used an invalid argument shape and failed before returning data; one corrected retry succeeded. No state was changed by the failed request.

## Actual independent specialist executions

### P1-E02-R — rights audit

- Runtime ID: `/root/cycle176_nist_rights_audit`
- Team/role: `safety_ethics_governance::literature_reviewer`
- Window: approximately `2026-09-17T18:55:54Z–19:01:04Z`
- Frozen target: `3d75d48c28bdc7c41591ee0b993be0350b13d279`
- Verdict: `RIGHTS_SPLIT__ROSSINI_CONDITIONAL__SRD69_WITHHOLD`
- Writes/acquisitions/external messages: none

### P1-E02-A — acquisition design

- Runtime ID: `/root/cycle176_source_acquisition_design`
- Team/role: `scientific_computing::synthesizer`
- Window: approximately `2026-09-17T18:55:54Z–19:03:00Z`
- Frozen target: `3d75d48c28bdc7c41591ee0b993be0350b13d279`
- Verdict: `PASS_DESIGN_ONLY__NO_AUTHENTICATION_PROMOTION`
- Writes/acquisitions: none

### P1-E02-M — acquisition-path metrology

- Runtime ID: `/root/cycle176_acquisition_path_metrology`
- Team/role: `metrology_verification::reproducibility_reviewer`
- Window: approximately `2026-09-17T18:55:54Z–19:01:55Z`
- Frozen target: `3d75d48c28bdc7c41591ee0b993be0350b13d279`
- Verdict: `BLOCKED_PUBLISHER_AUTHENTICATION_AVAILABLE_BYTE_CAPTURE_ONLY`
- Writes/body downloads: none

The three specialists had distinct scopes and produced no shared artifact or consensus before returning their own findings.

## Rights decision

This is a bounded repository-governance conclusion, not legal advice. Ambiguity fails closed.

### Rossini technical-series PDF — `SRC-WAT-007 / SB-004`

Disposition: `PERMITTED_CONDITIONAL_REPRINT_RETENTION`.

NIST's current Technical Series policy states that NIST-employee technical-series works are not protected by U.S. copyright and grants a worldwide royalty-free reprint right, including electronic formats, while requiring the recommended citation followed by:

> Republished courtesy of the National Institute of Standards and Technology.

Primary policy, accessed 2026-09-17:
https://www.nist.gov/open/copyright-fair-use-and-licensing-statements-srd-data-software-and-technical-series-publications

Official PDF:
https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf

Official NIST history supports that Frederick D. Rossini was an NBS employee when the 1931 sole-authored paper was published:
https://nvlpubs.nist.gov/nistpubs/sp958-lide/html/093-096.html

Retention conditions: exact unmodified official bytes; complete citation; canonical URL and access date; the NIST courtesy notice adjacent to the retained body; no endorsement implication; and a renewed third-party-material check. A product-specific restriction or contrary authorship evidence would revoke this disposition.

### NIST Chemistry WebBook SRD69 pages — `SRC-WAT-001/002/003`

Disposition: `PROHIBITED_ABSENT_PRIOR_PERMISSION` for committing complete raw HTML, including to a private GitHub repository.

Primary SRD terms, accessed 2026-09-17:
https://shop.nist.gov/ccrz__CCPage?pageKey=SRDTC

NIST's SRD policy identifies SRD as specially copyrighted under 15 U.S.C. § 290e; the broad reuse grant for other NIST works does not apply to SRD:
https://www.nist.gov/open/copyright-fair-use-and-licensing-statements-srd-data-software-and-technical-series-publications

The Chemistry WebBook identifies itself as SRD69 and states that the site is copyrighted:
https://webbook.nist.gov/

The general NIST copying rule expressly excludes marked copyrighted material:
https://www.nist.gov/copyrights-disclaimers

Free public access, citation, HTTP 200, or private-repository visibility is not a storage/republication license. The missing authority is explicit written NIST permission covering full-page reproduction and archival storage in private source control and GitHub backups, authorized collaborators/access scope, retention duration/version history, and automated reacquisition. No permission request or other external message was sent in this cycle.

## Exact-byte and publisher-authentication assessment

Parsed web output, screenshots, repository metadata, proxy-observed hashes, caller flags, local positive-control bytes, and GitHub blobs created after an unverified download cannot establish publisher-authenticated source bytes.

Read-only transport probes found:

- an initial Rossini HEAD response with HTTP 200, `application/pdf`, content length `3,168,524`, Last-Modified `2012-07-31`, and an ETag;
- the three SRD69 URLs responding HTTP 200 with `text/html; charset=UTF-8`;
- a later Rossini HEAD divergence to HTTP 404;
- TLS terminating through an OpenAI-issued interception certificate rather than a publisher chain.

These observations demonstrate reachability only. They do not authenticate the body. A hash over proxy-delivered bytes can identify that delivered entity, but cannot establish publisher transport, and repeating through the same proxy is not an independent reacquisition.

Therefore the authenticated-body count remains `0/4`; no local or repository body was downloaded or promoted.

## Bounded successor design

The only safe first candidate is Rossini `SB-004 ↔ SRC-WAT-007`, after two capable, independent acquisitions. Each acquisition must bind in one transaction:

- source ID, body ID, canonical/requested/effective URL;
- request policy, redirect policy and `Accept-Encoding: identity`;
- status 200, selected headers, media type and content encoding;
- exact body bytes, length, SHA-256 and Git blob identity;
- UTC start/end, runtime/tool/executable identity and cache/proxy policy;
- verified hostname, actual peer certificate-chain hashes and TLS scope;
- exact rights-record revision/path/blob/digest and retention disposition;
- independence from the other acquisition.

The two fresh acquisitions must be on distinct runtime/network trust boundaries, must not consume one another's stored body, and must produce identical exact bytes. A publication manifest must then bind every retained file by exact operations revision, path, mode, size, Git blob and SHA-256. No caller-supplied `authenticated` field is allowed.

Proposed later successor paths, only after qualifying evidence exists:

- `src/council/source_body_trust.py`
- `src/council/source_body_trust_manifest.v1.json`
- `tests/test_source_body_trust.py`
- narrow later integration with source mapping tests

The loader must read committed operations blobs from an exact clean ref, use trusted Git resolution with a closed environment, reject replacement refs/alternates/symlinks/dirty or untracked state, enforce closed JSON schemas and limits, and require the exact `SB-004/SRC-WAT-007/URL` mapping. It must preserve the historical `0/4` result unless two independently acquired exact bodies and the rights decision produce a new opaque receipt.

Required regressions include one-acquisition-only, copied receipt/shared cache, mismatched bytes, caller flags, proxy hash, local fixture, alternate paths, all retained-artifact tampering, swapped IDs/URLs, redirects/host change, wrong media type/status/encoding/length, missing rights, schema abuse, dirty checkout, replacement objects/alternates, PATH-spoofed Git, Cycle 42 R07/R20, and all current source-mapping attacks. Existing exact suites and the 7,424-byte safe-water golden must remain unchanged.

## Gate status and next ready work

- Rossini retention basis: `CONDITIONALLY_SUPPORTED`
- Rossini publisher-authenticated exact body: `MISSING`
- SRD69 retention basis: `WITHHOLD_PENDING_EXPLICIT_PERMISSION`
- SRD69 bodies: `MISSING_AND_NOT_AUTHORIZED_FOR_STORAGE`
- Source-body promotion: `REJECT`
- Vishnu scientific gate: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`

Next ready task: authorized human governance obtains the required SRD69 permission separately. In parallel, two genuinely independent non-intercepted acquisition environments can capture Rossini's exact PDF bytes plus transport/rights receipts. Only after exact-byte equality should a separate source-body feature candidate be implemented and independently challenged. This cycle does not claim scientific acceptance, deployment, physical execution, or arbitrary-matter capability.
