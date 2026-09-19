# Contract-v18 exact schema-key policy

Contract-v18 closes the Cycle 154 `str`-subclass-key rejection gap. Before a
schema set, equality comparison, key lookup, dictionary copy, hash, or JSON
serialization, every key in an exact built-in manifest/entry dictionary must
satisfy `type(key) is str`.

The preflight is complete across an entry list: all nested containers and their
keys are checked before any entry schema is inspected. The top-level manifest
schema is similarly key-checked before `set(manifest)`, then both payload and
changed-path entry lists are preflighted before scalar identity comparisons or
root computation.

Regression tests retain both independent Cycle 154 reproductions: one
subclassed schema key against roots and top/nested manifest records, and all
five payload schema keys subclassed against both root helpers. Valid canonical
real-LF payload and changed-path roots remain unchanged.

This is a bounded software candidate pending fresh independent Safety and
Metrology review. It issues no authority or promotion, does not merge, and does
not change the Phase 1, Vishnu, Mahesh, source-body, deployment, or physical
execution gates.
