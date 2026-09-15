# Cycle 120 — PR #49 independent Safety review

## Verdict

`REJECT_BOUNDED_EXACT_HEAD_CONFORMANCE`

Frozen PR #49 head `85e3e8a394c23c7c1af77609e3a9d97614394731` and tree `a56e7f61fb740b211b464d5fcb431e3d65183ce9` were independently authenticated. All 51 payloads, the manifest blob, 10,788-byte sorted preimage, and root `5fdeb2245eba98e2232eb0a8505734ddf8698e161f763d47c87dc4e73ac57cc6` match exactly.

The supplied replay passed 2,712/2,712 executions: implementer runner 2,180; retained Safety 235/235 twice; retained Metrology 31/31 twice; repository gate 62/62 twice. Receipt pairs were byte-identical, with zero unsafe accepts, false rejects, untyped errors, wrong-type hashes, FD growth, or drift.

Fresh review executed 260 cases twice. Each run matched 257/260 with 3 unexpected accepts, 0 false rejects, 0 untyped errors, 0 wrong-type hashes, and FD delta 0. Canonical receipts are byte-identical.

## Finding

- `C120-SAF-001` (MEDIUM): public `strict_json` accepts escaped lone high and low surrogates and a reversed surrogate pair. These values are not Unicode scalar values and can fail strict UTF-8 serialization downstream. Valid paired supplementary Unicode remained accepted. Exact mapping constants prevented a demonstrated gate bypass, but the zero-unsafe-acceptance criterion is not met.

Alternative interpretation retained: RFC 8259 syntax can admit these escape sequences, but syntactic validity does not satisfy this repository's portable authority-record contract.

## Gate effect

No mappings, acquisitions, source bodies, raw bodies, Safety, Metrology, Vishnu, freeze, or Phase 1 gate was promoted. Source bodies remain 0/4 and Phase 1 remains `IN_PROGRESS`.

## Falsification / next test

A separately versioned candidate must recursively reject decoded U+D800–U+DFFF code points in keys and values, retain valid surrogate pairs, and pass this 260-case matrix twice plus all supplied replays with deterministic canonical receipts.
