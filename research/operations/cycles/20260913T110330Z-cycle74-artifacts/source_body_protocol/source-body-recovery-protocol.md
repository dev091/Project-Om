# Safe-water source-body recovery protocol

## Decision and boundary

This run returns `PASS_BOUNDED_PROTOCOL_ONLY`. It defines a lawful, fail-closed recovery path for `SRC-WAT-001`, `SRC-WAT-002`, `SRC-WAT-003`, and `SRC-WAT-007`; it did not fetch or independently authenticate external source bodies. All four therefore remain `UNAVAILABLE_UNVERIFIED`.

The exact controlling source is operations commit `8da6d4daf19cf6a8ff0a677848a88354c371279f`, tree `5602cf9104365709164084d4a12e232cc515c9ae`, state blob `f8884bb5b43902fbb83ec3f37ecc5948db4f3afb`, Cycle73 gate-ledger blob `cd5abd7f2fd499ee0ac8b6bae03933682e9180bc`, and adjudication-result blob `29080d487fc6e33d572c927fce062f409dec3168`.

Repository metadata was independently re-read from the retained PR29 head `ad4f55ca571ffc5f08d68ed647dc33a57a35d058`. The exact metadata files are bound in `source-body-ledger.json`. They establish what the repository says, not what NIST served. A URL, title, copied value, successful benchmark, local fixture, or caller-supplied authentication flag cannot substitute for source-body authentication.

## Current metadata map

| ID | Repository-described identity | Authoritative URL | Recorded access date | Expected media | Current body status |
|---|---|---|---|---|---|
| `SRC-WAT-001` | NIST Chemistry WebBook SRD 69, water condensed-phase thermochemistry | `https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2` | 2026-09-10 | `text/html` | `UNAVAILABLE_UNVERIFIED` |
| `SRC-WAT-002` | NIST Chemistry WebBook SRD 69, hydrogen formula and molecular weight | `https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740` | 2026-09-10 | `text/html` | `UNAVAILABLE_UNVERIFIED` |
| `SRC-WAT-003` | NIST Chemistry WebBook SRD 69, oxygen formula and molecular weight | `https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447` | 2026-09-10 | `text/html` | `UNAVAILABLE_UNVERIFIED` |
| `SRC-WAT-007` | National Bureau of Standards Journal of Research, “The Heat of Formation of Water” | `https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf` | 2026-09-10 | `application/pdf` | `UNAVAILABLE_UNVERIFIED` |

The recorded access date is citation metadata from the repository. It is not an observation from this run. Page or file revision, current media type, response byte count, SHA-256, Git blob, redirects, content encoding, and license status remain unknown until acquisition.

## Acquisition A: exact bytes

1. Freeze one source ID, exact requested URL, publisher identity, expected media type, metadata file blobs, operator identity, tool version, and a UTC start time. Use no credentials or paid access.
2. Confirm the request is permitted by applicable access terms and rate limits. If permission, redistribution rights, or retention authority is unclear, capture no repository body and use `OBTAINED_LICENSE_UNCLEAR_UNPUBLISHED` at most.
3. Require HTTPS and normal hostname validation. Record certificate-chain fingerprints and the validation result as transport observations; TLS alone does not prove that the returned representation is the cited source.
4. Disable automatic redirects. Record every status and `Location`. Follow at most three redirects, only over HTTPS and only within the source-specific allowlisted NIST host policy. Cross-host or downgrade redirects fail.
5. Request `Accept-Encoding: identity`. Record request headers and the exact response status, final URL, UTC completion time, `Date`, `ETag`, `Last-Modified`, `Content-Type`, `Content-Length`, `Content-Encoding`, and `Vary`. Absence is recorded as `null`, never reconstructed.
6. Stream the complete response payload into a newly created immutable capture under a 50 MiB cap. Reject partial content, interruption, truncation, read errors, or an error/challenge/login/consent body even when status is 200.
7. Define the primary body as representation payload octets after HTTP transfer framing and before content decoding. Count those bytes and compute SHA-256. If the server ignores `identity`, retain the encoded payload and record a separately named decoded derivative with its own byte count and hash.
8. Compute the Git identity from `blob <decimal-byte-count>\0<exact-body-bytes>` using the repository’s current SHA-1 object format. A Git blob is a content address, not evidence of external origin. Do not publish bytes into a tree until retention/publication rights are verified.
9. Validate content independently of headers. HTML must contain the expected NIST record ID and relevant identity or section without being a generic landing page. The PDF must have a valid PDF header and parseable trailer, and its visible title/publisher identity must match. Parser name, version, exit status, warnings, and page count are evidence.
10. Locate every transcribed field within the frozen body. Record page/section/table plus a byte or text locator, the exact unit and conditions, and whether the source states or merely implies the value. A mismatch creates a contradiction; it is never silently normalized.

## Structured-data safety

Raw bytes remain the authority. If a response or derivative is JSON, decoding must reject duplicate object keys, non-finite numbers, invalid UTF-8, trailing data, and schema/type mismatch. XML parsing must disable external entities and network resolution. HTML extraction must not execute scripts. PDF text extraction is a derivative and may not replace the PDF bytes. Every derivative gets its own media type, byte count, SHA-256, Git blob, parser/version, and parent-body hash.

## Independent authentication B

An independent reviewer starts only after Acquisition A has frozen its requested identity but before receiving A’s outcome hashes or extracted values. The reviewer uses a fresh process and independently configured retrieval, repeats the URL/TLS/redirect/media/format checks, and captures B’s exact bytes. The reviewer then receives the frozen A packet, independently recounts and rehashes A and B, recomputes both Git blob IDs, and checks every metadata locator.

For a stable object, A and B must be byte-identical. If an HTML response varies, both versions are preserved and remain unverified until the publisher supplies a version identifier/checksum or the difference is proven to be non-substantive under an approved normalization contract. Normalization can support comparison but can never replace either raw body. Same-process duplicate hashing is reproducibility evidence only, not independent authentication.

Safety must challenge the frozen packet first: caller flags, local fixtures, citation-only evidence, redirects, denial pages, encoding confusion, truncation, media mismatch, wrong source reuse, metadata conflict, mutable versions, and license violations. Metrology then replays the exact accepted Safety target. Both reviewers must use distinct output paths and bind their runtime IDs and artifacts. A moving URL is never the review target; the frozen body and packet are.

## Required immutable evidence packet

For each source, the packet contains the source ID; frozen metadata provenance; requested and final URLs; redirect chain; request/response headers; TLS observation; access timestamps; raw byte count, SHA-256 and Git blob; any decoded derivative identity; media/format validation; title/publisher/record checks; field locators; version or explicit unknown; license/retention evidence; acquisition software identity; A/B comparison; independent reviewer identities; negative-control results; contradictions; and a terminal status.

The packet manifest binds every payload by path, bytes, SHA-256, and Git blob. It must be non-self-referential. Operations publication re-reads current head and current state blob immediately before a non-forced fast-forward update. Any stale or moving target invalidates publication.

## Fail-closed outcomes and falsification

`UNAVAILABLE_UNVERIFIED` remains correct when no body is obtained. Access denial, unavailable service, untrusted redirect, incomplete response, wrong content, unknown rights, metadata conflict, A/B byte divergence, missing independent review, or incomplete packet produces a typed non-accepted state from `acquisition-matrix.json`. None can become `AVAILABLE_AUTHENTICATED` by waiver or inference.

Authentication is falsified if any stored byte count, SHA-256, Git blob, URL/redirect, media/format check, version, metadata locator, license basis, reviewer identity, or negative-control result fails on replay. It is also falsified if the publisher later supplies an authoritative correction or checksum inconsistent with the packet. Falsification reopens the source and all dependent claims; it does not rewrite historical evidence.

## Scope limits and next review

This protocol does not validate the four bodies, change any scientific value, execute a physical experiment, certify production or arbitrary matter creation, or clear Phase1. System Safety remains `REJECT`; Phase1 remains `IN_PROGRESS`; Vishnu and freeze remain `REJECTED`; Mahesh remains `DIGITAL_ONLY`; external authority remains `NOT_DEPLOYED_NOT_VERIFIED`; the positive path remains `TEST_DOUBLE_ONLY`.

Next, `safety_ethics_governance::skeptic_red_team` should independently red-team this exact protocol and matrix. Only after a bounded Safety pass should `metrology_verification::reproducibility_reviewer` test whether a synthetic no-network fixture can reproduce the evidence-packet calculations without being mistaken for external authentication. Actual NIST acquisition remains a separately authorized execution task.
