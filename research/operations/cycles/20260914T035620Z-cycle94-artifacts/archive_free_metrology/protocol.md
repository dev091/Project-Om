# Cycle 94 independent Metrology protocol

## Scope

Read-only reproduction of the fixed Cycle93 archive-free candidate head `1d1c978ecece12b510c8cb4234f266edb3555d87` and Safety head `b70095d3ff2d0e0f1431a0a4c49b032c94037bfc`. No caller authentication flags, moving refs, archive reconstruction, external source acquisition, deployment, experiments, or physical actions were used.

## Authentication

The reviewer fetched both manifests, all payloads, and all four receipts from the named immutable commits. `authenticate.py` recomputes byte length, SHA-256, and native Git blob identity. It also checks each manifest's declared payload root. The repository authority record supplied 56 commit/path identities; every file was independently fetched at its own commit and compared to its declared byte count, SHA-256, and Git blob.

## Replay

`metrology_harness.py` independently implements the supplied 72-case attack/control catalog against the exact candidate verifier. Two clean runs execute 62 attacks and 10 controls plus 4,096 descriptor-stress calls each. The exact Safety `conformance_harness.py` independently executes 49 fresh cases and 2,048 descriptor-stress calls; it was run twice. Additional runs changed `PYTHONHASHSEED` and locale to challenge environment sensitivity. Ordering and path semantics, closed inventories, strict scalar/container typing, malformed JSON/UTF-8 handling, repository identity substitution, and descriptor limits are exercised by the combined matrices.

## Commands

- `python3 authenticate.py`
- `python3 metrology_harness.py` (twice)
- `python3 conformance_harness.py` from the exact Safety package (twice)
- `PYTHONHASHSEED=17 LC_ALL=C python3 metrology_harness.py`
- `PYTHONHASHSEED=29 LC_ALL=C python3 conformance_harness.py`
- `sha256sum supplied-replay-*.json safety-fresh-replay-*.json`
- `python3 --version; uname -srmo; locale; ulimit -n; jq --version; sha256sum --version`

All commands were bounded to 30 seconds and bounded output. Exact elapsed times and host versions are in `environment.json`.

## Acceptance rule

PASS_BOUNDED requires both packages plus all receipts to authenticate, 56/56 repository records to match, both replay matrices to pass twice byte-identically, environment variants to remain identical, and zero unexpected accepts, false rejects, untyped exceptions, descriptor growth, or unexplained drift.

## Limitations

This is digital reproducibility only. The four external source bodies remain `UNAVAILABLE_UNVERIFIED`; no scientific, physical, operational, deployment, or institutional capability is certified. Overall gates remain unchanged.
