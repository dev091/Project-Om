# Cycle 155 independent Safety review — PR #80

**Verdict: REJECT.** The review targeted only frozen head
`69a5de2428ba87c999f55435b8ff8f6d9e5a7636`, tree
`a0445b2d9e7f4bc00d216308bbbafd32ac468be1`, sole parent
`8e7383c3c2165bb95c2a6875733a00041e2bcc7c`.

## Independent identity and execution

- GitHub commit/tree/parent and the three declared changed blobs matched.
- A clean tree materialization verified **404/404 blobs**, 2,937,580 bytes, with zero mismatches.
- Fresh **86-case ×2** adversarial outputs were byte-identical.
- Per run: **7 unsafe accepts**, 0 callback cases / 0 callbacks, 0 untyped errors, 0 false rejects, and 8/8 valid controls accepted.
- Retained artifact-contract suites: **53/53 ×2**, zero failures/errors.

## Blocking finding

The intended exact-key recovery works: key/value subclasses, mapping/iterable/container
subclasses, and both Cycle 154 key attacks reject before callbacks. However,
`_reserved_device_stem()` translates a selected confusable table and only then
uppercases. Lowercase confusables that uppercase into mapped code points bypass
translation. These seven device aliases were accepted in both runs:

- `сon.txt`, `сom1.txt` (Cyrillic small es)
- `lрт1.txt` (Cyrillic small er/te)
- `lρt1.txt` (Greek small rho)
- `ϲom1.txt` (Greek small lunate sigma)
- `cօm1.txt` (Armenian small oh)
- `ꮞom1.txt` (Cherokee small tle)

This violates the conservative closed Unicode/device-alias boundary. Apply case
closure before confusable translation (or cover both cases in the repository-owned
mapping), and retain these attacks as regressions. PR #80 must not merge, receive
authority, or promote on this review.

Phase 1 remains `IN_PROGRESS`; no Vishnu, Mahesh, source-body, deployment,
physical-execution, authority, promotion, or merge gate changes.
