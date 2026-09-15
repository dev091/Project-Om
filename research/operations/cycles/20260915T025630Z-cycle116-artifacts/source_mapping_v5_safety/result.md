# Cycle 116 independent Safety review of mapping v5

Verdict: `REJECT_MANIFEST_ROOT_ALGORITHM_MISMATCH_AND_INTERNAL_RAW_BOUNDARY_FAILURES`.

The exact PR #45 head `5be0fe515b4ef2a7be862602d7d3b5ff4685a28e` and manifest blob `d63326dbbdd7166a554cadab5373e8bbe321b90c` were authenticated. All 29 declared payload Git blobs and local byte/SHA-256 identities match. However, the manifest's declared 6,065-byte **sorted-lines** preimage hashes to `d876999899c5ec82207439c315e3ebec885f4b4a234a93bf0131b36012b3d83c`, not the declared `76c277aef41e85150c5830c42de9fac1e62be30d268b9bc0f2295a0fb92adaec`. The declared root is obtained only from manifest array order, which contradicts the recorded algorithm.

The supplied 1,908 executions replayed successfully: focused 104/104 x2, retained 17/17 x2, frozen 217/217 x2, frozen 295/295 x2, frozen 252/252 x2, prehash 18/18, and repository gate 60/60 x2. Repeated receipts were byte-identical and supplied unsafe accepts, false rejects, untyped errors, FD drift and classification drift were zero.

Fresh independent review ran 117 cases twice with byte-identical receipt SHA-256 `87d6b2f9af2a565a4ce06442008fca16915ef0e7300c68b32edb3a04f8b2418a`. Per run it found three unsafe accepts, nine untyped errors and six cases where a non-`bytes` value reached SHA-256. `_verify_identity` lacks its own exact-byte precondition; `strict_json` also accepts non-exact integer bounds and a 1,200-level document, while malformed bound types raise raw `TypeError`.

Required remediation is separately versioned mapping v6: recompute and seal the manifest root under the exact documented sort, enforce exact built-in `bytes` inside every raw-consuming helper before any operation/hash, exact-type and range-check `max_bytes`, and enforce a documented structural-depth limit. Independent Safety must then review the new immutable head. Mapping, publisher authentication, second acquisition and authenticated bodies remain 0/4; raw publication and gate promotion remain zero; Phase 1 stays `IN_PROGRESS`.
