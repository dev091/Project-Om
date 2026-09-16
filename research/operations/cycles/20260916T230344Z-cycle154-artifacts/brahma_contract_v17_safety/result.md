# Cycle 154 independent Safety review — Brahma contract-v17

## Verdict

**REJECT** frozen draft PR #79 at head `8e7383c3c2165bb95c2a6875733a00041e2bcc7c`, canonical tree `096670ab9a5345d1a3a6371eb109a59f800facd6`. The live feature ref, immutable commit record, parent `130ab6043774af2dc78c7a7412e5d7c363a358ee`, recursive tree, source blob `e49c0c09d68ac16cbb1fa21b4799a3bbc013b554`, test blob `256d8ff09f46670e2a04e2a8f3108609d5696dc4`, and local `git hash-object` readbacks matched before execution. PR #79 remained open, draft and unmerged.

## Blocking finding

Contract-v17 correctly rejects the Cycle 152 custom Mapping, iterable-of-pairs, list subclass and dict subclass attacks before those container callbacks. It does **not** fail closed for caller-owned key objects inside an exact built-in `dict`.

An exact dictionary can contain a `str` subclass key. `root_preimage()` calls `set(entries[0])` and `validate_entries()` repeats `set(item)` before requiring exact built-in key types. `verify_manifest_contract()` likewise calls `set(manifest)` and nested entry validation. Hash/equality therefore dispatch caller code. Because the subclass compares equal to the expected field name, all five fresh cases were then accepted:

- `root_preimage.subclass_schema_key`: 6 callbacks, accepted;
- `root_sha256.subclass_schema_key`: 6 callbacks, accepted;
- top-level manifest schema key: 4 callbacks, accepted;
- payload-entry path key: 10 callbacks, accepted;
- changed-entry path key: 5 callbacks, accepted.

The fresh 60-case matrix ran twice with byte-identical JSON (`f9828b…`). Per run: **5 unsafe accepts, 5 premature-callback cases / 31 callbacks, 0 untyped errors, 0 false rejects, 7/7 valid controls accepted**. It also covered empty and mixed lists, schema/content-discriminator ordering, subclass values, Unicode normalization, surrogates/noncharacters, default ignorables, traversal, `.git`, portable forbidden characters and retained device-confusable aliases.

## Regression and execution evidence

Supplied contract-v17 tests passed **8/8 twice**. The first full-suite attempt was retained as an environment failure (missing `fastapi`; 290 tests plus one import error). After installing the repository-pinned requirements, the single diagnosed retry passed **292/292 twice**. Compileall exited 0 twice. The analytical safe-water output was 7,424 bytes, SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`, byte-identical twice.

These green gates show regression stability only and cannot override the fresh fail-closed violation or certify scientific/institutional capability.

## Required remediation

Before any `set`, mapping equality, key lookup, conversion, hashing or JSON encoding, scan keys through the exact built-in dictionary iterator and require `type(key) is str` for the top-level manifest and every payload/changed entry. Add the five reproductions as regressions and repeat fresh exact-head Safety and Metrology reviews. Do not mutate or relabel this rejection.

Phase 1 remains **IN_PROGRESS**. No authority, promotion, merge, deployment or physical execution is issued; external source bodies remain 0/4, Vishnu remains rejected and Mahesh remains digital-only.
