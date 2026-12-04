# Cycle 97 — independent authority-join v2 Safety review

## Verdict

`REJECT`

The fixed v2 head is exactly published and its supplied suite is deterministic, but fresh required challenges produced seven unsafe accepts. This is not a System Safety, source-authentication, scientific-capability, or Phase 1 certification.

## Exact target and replay

- Target: `2cc45fd85300864ae3b5d62ca2ca5db6e8796d7e`
- Tree: `1c0803f30b30330e160d7f031030018380e569b2`
- Manifest blob: `d0b32f29a492217f618181dd0f15a1c093e45c7d`
- Payload root: `62f1941614fefc287e5373cb4a198228f3e9a716968302708029f68e01c2890e`
- Target authentication: payload path/mode/blob/bytes/SHA-256 `65/65`, object type `13/13`, manifest identity `3/3`, root exact.
- Referenced repository records: `12/12` identity fields exact; no shared SB-to-SRC key was found.
- Supplied validator: `66/66` twice, exits `0/0`, 16,938-byte identical receipts, SHA-256 `8ad3480c2ac58b989178334f552cbb49252a95d0bff3458aaea7202bb5bdeb8c`, FD delta zero.
- Independent harness: 97 cases twice, exits `1/1`, 23,448-byte identical receipts, SHA-256 `f9eeb0ab6127afeb449bafa7d9dc8b06edc0f2e453377f67073f4fdf76ad57c1`, FD delta zero.

## Independent results

- Retained v1 semantics: `24/24`.
- Retained Cycle 96 Safety semantics: `30/30`.
- Publication/manifest/Git-tree controls: `12/12`.
- Fresh document/parser/authority cases: `24/28`.
- Fixed-index filesystem cases: `0/3`.
- Total: `90/97`; unsafe accepts `7`, false rejects `0`, untyped errors `0`.

## Blocking findings

1. `C97-SAF-001` — Python bool/int equality permits four type-confused values: `false` as integer zero in both raw-publication counters, and integer `0` as the two boolean fields. Exact JSON scalar types are not enforced. No actual gate promotion occurred, but the closed typed contract is violated.
2. `C97-SAF-002` — the loader accepts byte-identical local index content through a symlink, hardlink, and FIFO. It proves local content equality, not that the bytes came from the immutable repository object. This repeats the prohibited local-positive-control trust pattern. No mapping/body promotion occurred.

## Preserved limits and gates

The earlier v1 Safety rejection at `344132d2cfea97dd5f4beda6e5ac7492f5c19c39` remains rejected. Accepted mappings, authenticated bodies, and publishable bodies remain `0/4`; raw-body publication and gate promotions remain zero; Phase 1 remains `IN_PROGRESS`. No raw source body was accessed or published by this review.

## Required recovery

Publish a new version that (a) enforces exact JSON scalar types and ranges and (b) loads authority only from a commit/path/mode/blob/bytes/SHA-bound repository object, rejecting symlinks, multi-link files, FIFO/device/socket objects and local caller positive controls. Reproduce these seven cases, then obtain a fresh exact-head independent Safety review before Metrology.
