# Cycle147 independent Safety review — Brahma contract-v14

Verdict: **REJECT**.

## Frozen target

PR #76 was independently authenticated as open, draft and unmerged at head `64da07be765cad7a6cf6bb6325e5cfe14d5c734d`, tree `9102f53e23f9e49e4a2b83d3dfd10ae3e1a1f17c`, and manifest blob `f849d642ff0c76c9f188baaa2fbeab1666320c69`. Candidate source and v14 test blobs matched `08679f4a160171813a247442325c0e53010617cc` and `3f146919bea6d5ed8a239814f53c20e607008446`.

## Independent holdout

A deterministic 115-case matrix ran twice with byte-identical output. Per run it found **20 unsafe accepts, nine premature callbacks, zero untyped errors and zero false rejects**.

- Seven reserved-name confusables were accepted directly and reached blob hashing before failure when hashing was instrumented: subscript `COM₁`/`LPT₃`, superscript `COM⁴`, fullwidth `ＣＯＭ1`/`COM１`, Greek-omicron `CΟM1`, and Cyrillic-em `COМ1`.
- A `str` subclass in `mode` was accepted and invoked caller comparison code.
- A forged `str` subclass for `artifact_payload_root_sha256` bypassed the root comparison and invoked caller code.
- A minimal manifest with no source/run/authority identity passed. Mutations to branch, payload commit/tree, runtime/task, base head, authority, phase status, merge status and promotions also passed because `verify_manifest_contract` does not bind those fields.

All 66 Unicode noncharacters, four direct surrogate boundaries, malformed canonical JSON cases, exact path/blob subclasses and the ordinary positive control behaved as expected. The rejection is therefore limited to the enumerated fail-closed gaps, not a claim that all contract-v14 changes failed.

## Retained evidence

Cycle146 fresh23 passed 23/23 twice with zero callbacks. Historical 54/54 invalid cases plus 6/6 controls passed twice. Implementation 15/15 + 6/6 and independent 52/52 + 5/5 matrices passed four executions each. Focused 31/31, affected 88/88, startup 3/3, full repository 272/272 and compileall zero errors passed twice. A separately preserved recovery also passed affected 88/88 after the orchestration call yielded early. Safe-water output was byte-identical at 7,424 bytes and SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.

Green retained tests do not override the fresh rejection. No authority, merge, deployment, promotion, physical execution or capability claim is permitted.

## Required remediation and falsification

Contract-v15 must validate every manifest scalar with exact built-in types before comparison, bind a closed exact schema for source/run/gate identity, compare roots without dispatching caller methods, and either reject or explicitly justify all tested device-name confusables before hashing. The rejection is falsified only when this same 115-case matrix and a fresh independent holdout produce zero unsafe accepts, callbacks, untyped errors, false rejects and drift on one frozen head.
