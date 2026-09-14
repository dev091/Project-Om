# Cycle 109 independent authority path-policy v4 Metrology replay

## Verdict

`PASS_BOUNDED_CANONICAL_REPRODUCIBILITY_WITH_DOCUMENTATION_CORRECTION` for PR #36 head `afc98c7cd8bb814067934e3d6a4914cfee4f65d4` and frozen Safety head
`e1f731e8c831b4a388dfc0aad18dced6c7b704c6`. This is bounded software reproducibility evidence only; it is not
a Phase 1, source-body, system-Safety, Vishnu, Mahesh or freeze promotion.

## Authentication and execution

Candidate evidence plus manifest was 14/14 exact and Safety evidence plus
manifest was 15/15 exact. Candidate source objects were 7/7 exact, activation
gate objects 40/40 exact, and four prior rejection/failure records remained
addressable by their exact blobs without relabeling.

The independently rematerialized CPython 3.12.14 environment contains 23
versioned distributions with byte/hash provenance and no network use. Candidate
replay passed 691/691 twice (1,382 executions): retained v3 601/601, retained
Safety 81/81, v4 regressions 9/9. Safety fresh replay passed 146/146 twice (292
executions). Unsafe accepts, false rejects, untyped errors, FD growth and
within-host drift were all zero. Candidate receipts are byte-identical at
129,299 bytes, SHA-256
`87649f965aaf59eda1b8f17104527abc8f2a11ad632a1e5f426b3f1217562650`; Safety receipts are
byte-identical at 27,361 bytes, SHA-256
`35d0642b7d77c7cf98e470e9d0b96226a931e5d9f9ad3c0abd60c13e32be8850`.

The repository gate's first environment was correctly rejected after 39 tests
because `PYTHONNOUSERSITE=1` hid `fastapi`. One diagnosed retry in the exact
byte-rematerialized isolated environment passed 41/41.

## Cross-host observation

Raw candidate, Safety and Metrology receipts are intentionally host-specific.
Recursive comparison found exactly **five**, not six, differing JSON leaf
fields: three component command paths and the retained-v3 component's stdout
byte count and SHA-256. A bounded five-field observation-only canonicalization
produced the same 129,007-byte canonical record with SHA-256
`0514e6376b6c36833e4b13f3d83f978b83772ecc1d3b03d4c4d12e7553df2d5e`
for all three receipts; no other field changed.

`C109-MET-001` is a nonblocking documentation correction: Cycle 108 Safety's
six-field count is inaccurate and must not be repeated as exact. Any additional
field difference or canonical digest mismatch would invalidate this bounded
observation and fail closed.

Phase 1 remains `IN_PROGRESS`; source bodies remain 0/4 authenticated; system
Safety, Vishnu and freeze remain rejected; Mahesh remains `DIGITAL_ONLY`.
