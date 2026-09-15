# Cycle 113 independent Safety review — source mapping v3

## Verdict

`REJECT_MANIFEST_ROOT_MISMATCH_AND_RAW_INPUT_PREHASH_TYPE_GAP`

The exact immutable target was draft PR #42 head `e46a7f86bad39ebe968914556e2907361ea3ea3e`, tree `6552f6e15da5b36ab8ae186755c614ebbf2090f1`. This review is defensive repository data-integrity conformance only.

## Exact evidence

- Candidate and payload commits/trees were read back exactly. All 17 manifest payload entries match their Git blob, byte count and SHA-256 identities.
- The candidate's declared payload root is not reproducible under its own declared algorithm: claimed `543da67c278f975f6fc0a2c13c32b8ea75288d092dea5547dcf60eb91de4044a`; recomputed `b2cf4d19d86211766224f053609154b3a834afdf2c3bdd8bb04b8d7504bdc0ef`.
- Supplied replay passed: focused 69/69 x2, retained Cycle 111 17/17 x2, frozen Cycle 112 217/217 x2, repository gate 58/58 x2 (722 executions).
- Fresh review ran 295 cases twice. Each run produced 3 expected accepts, 271 typed rejects, 0 unsafe accepts, 0 false rejects, 21 raw `TypeError` outcomes, and FD delta 0. Receipts are byte-identical at SHA-256 `c0387e08386eb2e4ec36a99c5fb4da51bca36c2ae3eeb69d99080fdb9af2b69f`.
- A six-case boundary probe showed bytearray/memoryview values for each of the three external evidence inputs reach SHA-256 before later typed rejection.

## Findings

1. `C113-SAF-001` CRITICAL — manifest root mismatch. The manifest cannot authenticate its exact payload set until a separately versioned manifest-last package recomputes the declared root correctly.
2. `C113-SAF-002` HIGH — `water_reference_raw`, `envelope_raw`, and `rights_raw` lack entry-point exact-built-in-bytes checks. Seven wrong types per parameter yield raw TypeError; bytes-like inputs are hashed before type rejection.

Required recovery: check all four raw parameters with `type(value) is bytes` before length/hash/parser operations, retain the 295-case matrix, and publish a manifest whose root matches an independent recomputation. Then run a fresh exact-head Safety review. Metrology remains blocked.

Institutional mappings/authenticated first acquisitions/independent acquisitions/authenticated bodies remain 0/4; raw publication and promotions remain zero; Phase 1 remains `IN_PROGRESS`. PR #40 and Cycle 95 rejections remain unchanged.
