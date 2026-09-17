# Cycle 157 contract-v20 Unicode device-name profile

## Scope

This bounded recovery closes the ten reserved-device aliases found by the
independent Cycle 156 Safety review of frozen PR #82. It changes only manifest
path comparison. It does not authenticate external source bodies, issue
authority, promote a result, complete Phase 1, or establish physical capability.

## Pinned source and generated identity

- Authoritative specification: Unicode Technical Standard #39, version 18.0.0.
- Source data URL: `https://www.unicode.org/Public/security/latest/confusables.txt`.
- Source header date: `2026-08-06, 01:05:35 GMT`.
- Access date: `2026-09-17` UTC.
- Exact source: 763,128 bytes; SHA-256
  `6ed3ee967c9dfdf6677d563c9985182fbc50a2efb7d6059cd57b2e2ce18f5b92`.
- Repository profile: every single-code-point source row whose complete target
  sequence is ASCII, sorted by source scalar: 2,269 unique rows, 30,724 bytes;
  SHA-256
  `722d2d268509b77425a95da411696b0a276821a77810bcd8f7a34fc8ff7781ab`.

The complete upstream bytes were used to generate the checked profile; the
runtime reads only the committed profile. The loader binds the exact byte
length, SHA-256, provenance headers, row grammar, count, uniqueness, scalar
validity and ASCII targets. Any drift raises `RuntimeError` before validation.
No network request or caller-supplied trust/mapping participates at runtime.

## Explicit project policy

The validator first retains the pre-existing NFKC/case-closed project table
unchanged. For each remaining non-ASCII path-component stem it computes pinned
UTS-profile skeletons over the original, lower, upper and case-folded variants
(NFD, one profile mapping pass, NFD and case fold). It compares those keys with
equivalently generated keys for the closed Windows reserved-device set. ASCII
stems do not enter the new profile layer, so an ASCII near-lookalike such as
`corn1.txt` is not newly rejected. Stored path bytes are never rewritten. This
is a conservative repository identity policy, not a claim of complete OS
filename equivalence or full UTS #39 conformance.

## Acceptance boundary

The ten Cycle 156 attacks, case/mixed-script and nested variants, valid Unicode
controls, profile tamper, root identity, prior exact-container/callback and
manifest identity regressions must pass twice on an exact checkout. Fresh
independent Safety and Metrology review of the frozen published head remains
mandatory before any promotion or integration.
