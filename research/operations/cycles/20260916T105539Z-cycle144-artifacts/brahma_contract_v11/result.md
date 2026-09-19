# Cycle144 Brahma contract-v11 publication recovery

## Disposition

`CANDIDATE_ONLY_AWAITING_INDEPENDENT_REVIEW`. This candidate preserves the
functional contract-v10 repair and does not relabel PR #72 or any earlier
rejection as accepted.

## Reproduced publication failures

Exact PR #72 head `a96abaa8d78be778b932f1052919a71ae0663a84`, tree
`7ee2bb2901fd2801291347157a9bc4d2779643c2`, reproduced twice: invalid JSON from
a terminal literal `\\n`; a literal-separator 11,515-byte root; payload Git blob
identity mismatch 40/40; and changed-path Git blob identity mismatch 42/42.
Content byte counts and SHA-256 values matched, isolating the defect to framing
and Git identity calculation.

## Recovery

`src/council/artifact_manifest.py` now defines a strict publication contract:
raw NUL in Git's `blob <length>\0` header, canonical UTF-8 JSON with exactly one
terminal LF, sorted unique inventories, canonical JSON-lines root framing, and
explicit count/root/preimage checks. It rejects duplicate keys, duplicate or
omitted paths, reordering, schema drift, mode drift, identity drift and literal
separator substitutions. `tests/test_artifact_manifest_contract_v11.py` fixes
these byte-level expectations as six focused regressions.

## Execution evidence

- Publication failure probe: four failures reproduced and 12/12 diagnostic
  controls rejected unsafe variants, twice with zero drift.
- Retained matrices: historical 54/54 with 6/6 controls, implementation 15/15
  with 6/6 controls, and independent 52/52 with 5/5 controls; all replayed twice
  with zero unsafe accepts, false rejects or drift.
- Final source tree: focused 11/11, affected 68/68, startup 3/3, full 252/252,
  and compileall zero errors, twice.
- Safe-water output: 7,424 bytes, SHA-256
  `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`,
  byte-identical to the checked golden twice.

## Boundary

Phase 1 remains `IN_PROGRESS`; authenticated external source bodies remain
`0/4`. Isotope/sample identity, minimum electricity, upstream resources, device
feasibility and solver validity remain explicit unknowns. Vishnu remains
`REJECTED`, Mahesh remains `DIGITAL_ONLY`, promotions remain `0`, and no physical,
scientific, production or institutional capability is claimed. Fresh exact-head
Safety and Metrology review remains required; no merge or authority is requested.
