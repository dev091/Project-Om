# Contract-v16 portable reserved-device policy

Artifact paths are validated as exact built-in strings before hashing or other
repository operations. Components are normalized with NFKC only for the
reserved-device comparison skeleton; the original path itself must already be
NFC and is never rewritten.

The skeleton uses a closed repository-owned translation table. In addition to
the previously retained Greek omicron and Cyrillic em mappings, contract-v16
maps these exact code points for COM/LPT detection:

- Cyrillic O U+041E -> `O`; Cyrillic Es U+0421 -> `C`.
- Greek Mu U+039C -> `M`; Greek lunate sigma U+03F9 (and its NFKC result,
  Greek Sigma U+03A3) -> `C`.
- Armenian Oh U+0555 -> `O`.
- Cyrillic Er U+0420 -> `P`; Cyrillic Te U+0422 -> `T`.
- Greek Rho U+03A1 -> `P`.
- Cherokee Tle U+13DE -> `C`.

No caller-supplied mapper, normalization hook, iterable, list subclass or dict
subclass participates in validation. Unknown lookalikes are not silently
canonicalized: future additions require a separately reviewed contract and
regression evidence. This is a conservative repository-publication rule, not a
general Unicode spoofing detector.
