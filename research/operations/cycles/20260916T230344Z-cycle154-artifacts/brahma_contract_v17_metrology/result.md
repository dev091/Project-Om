# Cycle 154 P1-M01 metrology review — REJECT

Target: draft PR #79 frozen head `8e7383c3c2165bb95c2a6875733a00041e2bcc7c`, tree `096670ab9a5345d1a3a6371eb109a59f800facd6`, parent `130ab6043774af2dc78c7a7412e5d7c363a358ee`.

## Blocking reproduction

Both independent runs created an exact built-in `dict` whose five schema keys were `str` subclasses with callback-counting `__hash__`, `__eq__`, and `__str__`. Both `root_preimage()` and `root_sha256()` accepted that dictionary as valid and dispatched 19 caller callbacks per helper. Per run, the fresh 38-case matrix therefore recorded:

- unsafe accepts: 2;
- premature-callback cases: 2;
- untyped errors: 0;
- valid-control drift: 0.

This contradicts the documented boundary that validation occurs before schema inspection or any caller-controlled dispatch. The prior Cycle 152 Mapping and iterable-of-pairs attacks do reject before callbacks, but the remediation is not closed over schema-key subclasses.

## Reproducibility evidence

- Repository readback matched PR, branch, head, parent, tree and all three changed blobs.
- Retained repository manifest blob `1c2c972f089e62af2ddb707edb65bb0ecf99d74d` parsed canonically and verified.
- Artifact payloads: 48/48 exact, root `3c1b591c834e4b63e4c2f30faa8470ae5f0e3f4ac12a8f0889d7ea7a9fc9398c`, 13,874 bytes.
- Changed paths: 51/51 exact, root `b6fff3fa8e8093d9029d9bcd58a1bb95b3fecca7716effecb972e82ab6c5e506`, 9,992 bytes.
- Affected gates: 108/108 twice; full gates: 292/292 twice; compileall exit 0 twice.
- Safe-water output: 7,424 bytes twice, SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`, byte-identical.
- Valid payload and changed-path control roots were stable twice.

The initial system-Python runs failed because `fastapi` was absent. Those failures are retained. One diagnosed retry per checkout used an inspected Python 3.12.14 environment and passed.

The local runners contained exact executable/test bytes but omitted 280 immutable historical-evidence blobs from the 402-blob target tree; complete tree identity was authenticated via repository API, while retained record bytes were replayed locally. This is not a full byte-for-byte checkout and is an additional reason PASS cannot be issued.

## Disposition and remediation

`REJECT`. No authority, promotion or merge. Phase 1 remains `IN_PROGRESS`.

Before a new review, validate every schema key with `type(key) is str` before `set()`, equality, lookup, copying or JSON serialization; add this exact exploit against both root helpers as a regression; then publish a new frozen head for fresh independent Safety and Metrology reviews.
