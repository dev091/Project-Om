# Cycle 27 scientific-computing literature review

**Task:** `phase1-initial/scientific_computing::literature_reviewer`  
**Scope:** authoritative specification review only; no code, GitHub state, physical system, package or service changed  
**Evidence cutoff:** 2026-09-11 UTC  
**Conclusion:** **REJECT contract freeze; Mahesh remains DIGITAL_ONLY.**

## Decision

Cycle 25's proposed deterministic manifest and lifecycle are directionally strong, and Cycle 26 correctly showed that they are not integrated: the current interface passed only 13/30 checks. Primary specifications support JCS canonical bytes, digest-bound artifacts, layered attestations, builder/invocation provenance and explicit uncertainty semantics. They do **not** provide Project Om's complete lifecycle state machine, lease/fencing model, error taxonomy, tolerance formulas or scientific receipt. Those must remain visibly labelled Project-Om design policy and proven by implementation-specific race and regression tests.

The proposed freeze is not ready. Six decisive contract issues remain:

1. `CTR-SC-C27-001`: Draft 2020-12 `format` is annotation by default; URI/date-time fields are not necessarily asserted.
2. `CTR-SC-C27-002`: generic RFC 3339 timestamps permit offsets, `-00:00` and leap seconds; deterministic lifecycle ordering needs a narrower UTC-Z profile.
3. `CTR-SC-C27-003`: SLSA v1.2 says `resolvedDependencies` completeness is best effort even through Build L3; exact set completeness is a stronger Project-Om policy.
4. `CTR-SC-C27-004`: Git SHA-1 is repository-native addressing but Git's own transition document calls it weak; it cannot be the sole trust anchor.
5. `CTR-SC-C27-005`: the candidate uncertainty fields do not establish GUM-style covariance, propagation, degrees-of-freedom or coverage semantics.
6. `CTR-SC-C27-006`: recursively rejecting unknown fields can conflict with in-toto v1.2's rule to ignore unknown framework fields. Close the versioned Project-Om predicate, not generic Statement/Envelope layers.

No source reviewed equates deterministic software provenance with scientific validity, safety, physical creation or physical authorization.

## Claim-to-source findings

### Canonical serialization and schema

RFC 8785 section 3.1 requires JCS input to have no duplicate property names, IEEE-754-compatible JSON numbers and unchanged Unicode strings; sections 3.2.1-3.2.3 fix whitespace, primitive serialization and UTF-16 code-unit member sorting. This supports raw duplicate detection and replacing Python-specific `sort_keys` serialization. Scientific decimal strings are permitted/recommended for higher precision, but their canonical lexical grammar is a Project-Om profile rule—not a JCS rule.

JSON Schema Core 2020-12 sections 10.3.2.3 and 11.3 support closed object validation through `additionalProperties`/`unevaluatedProperties`. They do not detect duplicate names after a parser collapses them. More importantly, Validation sections 7.2.1-7.2.2 make Format-Assertion optional; the production validator must explicitly support it or perform equivalent URI/time checks. `python -m json.tool` proves only JSON syntax.

### Source, artifact, Git and runtime identity

OCI Image Spec v1.1.1 requires a descriptor's `mediaType`, `digest` and raw-byte `size` and recommends digest verification before consuming untrusted content. SLSA v1.2 `ResourceDescriptor` records URI/digest, `BuildDefinition` records parameters/resolved dependencies, and `RunDetails` identifies builder/invocation. These support content-addressed sources, tools and outputs.

Applicability is narrower than Cycle 25's target: SLSA's dependency completeness remains best effort through L3, and its builder's accuracy/completeness guarantees live in the builder contract. Exact executable digest, OS/architecture, numeric mode, threads, dependency-lock digest, clean-worktree witness and source set equality are Project-Om extensions.

Git's official documentation confirms blobs, trees and commits are typed content-addressed objects and commits point to snapshot trees. A syntactically valid OID or seven matching blobs does not prove the full tree or runtime. Git also documents SHA-1's weakness. Preserve native SHA-1 OIDs as locators, but bind exact bytes/tree with SHA-256 and authenticated provenance before trust promotion.

### Authentication and provenance

in-toto Attestation Framework v1.2.0 separates Predicate, Statement, Envelope and Bundle. Statement subject entries require digests; the Envelope handles authentication. DSSE v1.0.2 signs pre-authentication encoding of the exact payload type and bytes, but leaves algorithms/keys out of band and says `keyid` must not drive security decisions. SLSA additionally requires consumers to accept only configured signer-builder pairs.

Therefore `VISHNU-VALID-AUTHENTICATED` requires all three: valid payload binding, valid signature, and an explicit trust policy for the claimed builder. A self-signed or merely digest-correct record remains self-asserted. W3C PROV-O can model Entity/Activity/Agent relations but does not authenticate or prove completeness/determinism.

### Lifecycle, tolerance, uncertainty and receipt

Durable CAS, leases, fencing tokens, service-clock expiry, interrupted recovery and append-only attempt history are coherent Project-Om policies. None of the bounded canonicalization, schema, provenance or metrology sources defines that state machine. Its correctness must be tested against the selected persistence isolation model, including stale writers and reaper/late-completion races.

RFC 3339 is an interchange format, not a lease-clock contract. in-toto v1.2 already narrows its Timestamp field to RFC 3339 UTC with `Z`; Project Om should adopt that restriction plus fixed fractional precision and a documented leap-second policy.

JCGM 100:2008 defines standard, combined and expanded uncertainty, covariance propagation and coverage factors. It does not define the candidate's exact/absolute/relative/interval/ULP pass taxonomy. Keep deterministic acceptance tolerance separate from measurement/model uncertainty. ULP checks require pinned numeric format, rounding and platform; relative tolerance at zero needs an absolute rule. Linked but unpropagated uncertainty should fail closed as Project-Om policy.

A receipt is evidence of one bounded digital execution only. It is not independent scientific validation and must never authorize physical/HIL work.

## Assumptions, dissent and falsification

- `ASM-SC-C27-001`: Cycle 25 artifacts are candidates, not production contracts.
- `ASM-SC-C27-002`: supply-chain standards are being applied by analogy; they do not validate scientific truth.
- `ASM-SC-C27-003`: UTF-8 JSON and SHA-256 external artifact digests remain the intended profile.
- `DISS-SC-C27-001`: strict recursive closure is appropriate inside a versioned Project-Om predicate, not across in-toto framework layers.
- `DISS-SC-C27-002`: DSSE-valid bytes alone are insufficient; signer-builder trust and subject/predicate equality are required.
- `DISS-SC-C27-003`: deterministic tolerances may legitimately differ from GUM if they are not mislabeled as measurement uncertainty.

Freeze can be reconsidered only after `FALS-SC-C27-001` through `FALS-SC-C27-006` in `claim_source_matrix.json` pass: cross-runtime JCS vectors, asserted schema formats, durable concurrency races, trusted in-toto/DSSE binding, uncertainty edge cases, and full exact-head integration/replay.

## Local validation evidence

No packages were installed and no repository tests were repeated merely for this literature role.

| Command | Result |
|---|---|
| `sha256sum -c cycle25/scientific_theory_c25/SHA256SUMS` from repository parent | exit 1; 4 files not found because the sum file uses directory-relative paths |
| `(cd cycle25/scientific_theory_c25 && sha256sum -c SHA256SUMS)` | exit 0; 4/4 OK |
| `sha256sum -c cycle26/scicomp_experimental_c26/SHA256SUMS` from repository parent | exit 1; 4 files not found for the same path reason |
| `(cd cycle26/scicomp_experimental_c26 && sha256sum -c SHA256SUMS)` | exit 0; 4/4 OK |
| `python -m json.tool` on the Cycle 25 schema/state machine and Cycle 26 manifest | exit 0; syntax valid |
| `python -c 'import jsonschema'` | `ModuleNotFoundError: No module named 'jsonschema'` |

The Cycle 26 recorded full-gate result remains 80 run, 79 pass, one import error (`fastapi` missing). This role did not relabel that blocked gate as green.

## Required next implementation/review

1. Publish a versioned Project-Om predicateType and layer its strict predicate validator beneath in-toto-compatible Statement/Envelope parsing.
2. Add duplicate-detecting JSON ingestion, RFC 8785 official vectors in two runtimes, Format-Assertion or explicit URI/time checks, and a UTC-Z timestamp profile.
3. Implement durable transactional CAS/lease/fencing/reaper semantics and race tests against a named persistence model.
4. Bind source/tool/runtime/output bytes and full Git tree; retain Git SHA-1 only as native locator, with SHA-256 receipt identity.
5. Add a configured signer-builder trust policy and exact in-toto/DSSE subject/predicate verification.
6. Split deterministic tolerances from GUM-style uncertainty propagation; add zero, correlation, rounding and unquantified-component regressions.
7. Integrate on a reviewable code branch, restore the declared test environment, run the affected suite plus one full repository gate, then commission independent exact-head reproducibility review.

## Primary specifications

All accessed 2026-09-11 UTC; exact versions/sections and applicability limits are in `claim_source_matrix.json`.

- RFC 8785 JCS; RFC 8259 JSON; RFC 3339 timestamps.
- JSON Schema Draft 2020-12 Core and Validation.
- SLSA Build Provenance v1.2 (Approved).
- in-toto Attestation Framework v1.2.0 and DSSE v1.0.2.
- Git objects/hash-function-transition documentation.
- OCI Image Specification v1.1.1 descriptors.
- W3C PROV-O Recommendation (2013-04-30).
- JCGM 100:2008 (corrected 2010) and NIST FIPS 180-4 Update 1.
