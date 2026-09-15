# Cycle 114 source mapping v4 candidate

Verdict: `PASS_BOUNDED_MAPPING_ONLY_V4_CANDIDATE_PENDING_INDEPENDENT_EXACT_HEAD_SAFETY`.

This separately versioned recovery closes the two published Cycle 113 findings within the mapping-only boundary. `validate_mapping` checks all four public raw arguments with exact `type(value) is bytes` semantics before any parser, length, hash, or identity operation. An eight-case SHA-256 spy confirms that no bytearray or memoryview attack reaches hashing. The manifest enumerates the exact eligible payload set and excludes itself; its root is calculated only after every payload blob is frozen.

Acceptance evidence: focused 93/93 x2 (retaining 69 plus 24 boundary regressions), retained Cycle 111 17/17 x2, frozen Cycle 112 217/217 x2, frozen Cycle 113 Safety 295/295 x2, pre-hash probe 8/8, and repository gate 59/59 x2. Unsafe accepts, false rejects, untyped errors, FD delta, and repeated-run outcome/classification drift are all zero. The default host's missing-fastapi repository-gate failure is retained; the required gate passed twice on the previously supported exact Python environment.

This candidate establishes only four explicit identity mappings. Publisher-authenticated first acquisitions, independent second acquisitions, authenticated source bodies, and institutional mapping acceptance remain 0/4. No raw body was published, no gate was promoted, and Phase 1 remains `IN_PROGRESS`. Cycle 95, PR #42, Vishnu, Mahesh and freeze status are unchanged. Independent Safety must authenticate and challenge the exact manifest-last head before Metrology can begin.
