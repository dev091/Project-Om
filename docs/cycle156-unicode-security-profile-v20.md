# Contract-v20 pinned Unicode security profile

## Decision

Contract-v20 replaces the finite reserved-device confusable additions with a
repository-owned profile derived from Unicode UTS #39 revision 34, version
18.0.0 (stable specification dated 2026-08-27; data dated 2026-08-06). The
upstream file retrieved from
`https://www.unicode.org/Public/security/latest/confusables.txt` on 2026-09-17
UTC was 763,128
bytes with SHA-256
`6ed3ee967c9dfdf6677d563c9985182fbc50a2efb7d6059cd57b2e2ce18f5b92`.
The applicable Unicode License v3 was retrieved from
`https://www.unicode.org/license.txt`: 1,995 bytes, SHA-256
`e7a93b009565cfce55919a381437ac4db883e9da2126fa28b91d12732bc53d96`.
Its exact copyright and permission notice is retained in associated
documentation at `docs/unicode-license-v3.txt`.

The committed profile contains all 2,269 single-code-point rows whose target
sequence is entirely ASCII. Its repository bytes have an independent pinned
SHA-256 checked before parsing. The parsed mapping is read-only. Runtime code
does not download or trust network data and does not accept a caller-supplied
profile. `tools/build_unicode_confusable_profile.py` reproduces the committed
30,617-byte profile from only the exact upstream 763,128-byte input and fails on
any source hash/size drift.

## Boundary

For the stem of each already validated path component, the profile follows UTS
#39 Section 4 ordering: NFD, default-ignorable removal, one prototype-mapping
pass, then NFD. Project OM's explicit deviation for Windows case-insensitivity
is to apply NFKC compatibility closure and that same skeleton transform to the
closed set `{original, upper, lower, casefold}`, casefold each result, and compare
whether the candidate and reserved-reference sets intersect. NFKC retains the
earlier superscript, subscript and fullwidth device-digit protections.
Candidate and reserved reference names receive the same transformation. The
original NFC path is retained for
all Git, SHA-1, SHA-256 and manifest identities. A component is rejected when
its pinned skeleton equals a Windows reserved-device skeleton. This is a
conservative repository portability rule; it is not a claim that every
operating system treats the name identically and is not a general-purpose
Unicode spoofing detector.

This runtime is pinned to CPython 3.12.x with Unicode database 15.0.0. Missing,
corrupt, incompatible-profile, Python-version and Unicode-database mismatches
fail explicitly. The narrower ASCII-target data subset is sufficient only for
comparison against ASCII-derived Windows reserved names; it is not full UTS #39
conformance or bidirectional confusable detection.

One separately versioned compatibility deviation is retained: Cherokee small SE
U+AB9E, capital SE U+13CE, small TLE U+ABAE and capital TLE U+13DE map to ASCII
`C` only for this reserved-device comparison. UTS #39 v18 does not supply those
project prototypes; the deviation preserves already-supported rejections and is
not represented as standards conformance.

Cycle 156's ten UTS #39 aliases are regression-tested at identity, nested path,
payload, changed-path and both root-helper boundaries. Benign French, Chinese,
Cyrillic, Nordic and Greek-prefixed controls remain accepted with exact path
identity. Existing contract-v19 callback, case-closure, context-reader and
safe-water behavior remains in the full repository suite.

No historical filename is rewritten. Repository inventory must report any
newly prohibited tracked component as a migration finding; it must not rename
old evidence automatically.

## Release limits

Passing implementer tests does not grant independent Safety or Metrology
approval, source authority, promotion, Vishnu or Mahesh acceptance, Phase 1
completion, scientific capability, physical execution, or permission to merge.
The separate 108-blob integration backlog is explicitly outside this repair.
