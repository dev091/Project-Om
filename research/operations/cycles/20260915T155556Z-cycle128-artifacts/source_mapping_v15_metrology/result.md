# Cycle128 PR57 independent Metrology verdict

Verdict: **REJECT_COUNT_DOCUMENTATION_MISMATCH**.

The frozen target authenticated exactly as live open draft PR #57, branch `phase1/source-body-shared-key-mapping-v15-cycle128`, head `32f9acc6dcaff0cb848fc7e28f4b3b1bcc7cd4ac`, tree `45d87346493ef80c62ebe0fb33aafc67415e0748`, eight commits ahead of and zero behind PR56 head `f768a39c4a12ffb1e8f7f05a6d77c0158ab20cfd`. The head's only final change is the manifest, whose Git blob is `d5b2c22136bc5adee009edec2d3323675b5c189e`.

All 26 manifest payloads match repository byte counts, SHA-256 values, and Git blob SHA-1 values. Independent exact UTF-8 path-byte sorting plus lexical-key compact JSON and one LF per entry reproduces 6,786 bytes and root `a9dc43219e3d1fb6225adabde463c0e854dc5481a099fcb1edce4003f5e5586b`. Across both environments, 256 deterministic fresh permutations each preserved the preimage, while manual reverse-line order, omitted final LF, CRLF, and pretty JSON each changed the root as required.

Both environments passed v12-v15 47/47, Cycle127 boundary 192/192, retained Safety339 339/339, repository gate 126/126, and compileall. Boundary and Safety339 receipts were identical across environments. Fresh per-environment checks passed 18 exact-type cases, four hostile-key callback-order cases, and nine raw/Cf callback-order cases with zero unexpected callbacks, errors, or drift.

Finding `C128-MET-001` (MEDIUM): the retained Cycle123 runner's generated summary declares `current_repository_gate=71/71 x2`, `successful_executions=3328`, and `all_observed_assertions=4014`, while the same runner's normalized repository-gate logs show 126 tests per run on this exact PR57 tree. Substituting the observed 126 into its documented formula gives `2714 + 19*2 + 260*2 + (126-63)*2 + 20*2 = 3438`, and `3438 + 18*2 + 325*2 = 4124`. Both environments reproduce the +110 mismatch. The frozen arithmetic is internally correct for its historical 71-case authority, but its current-run count documentation is not exact.

Because the acceptance criterion requires zero count mismatch, this is a bounded rejection. No source code, candidate branch, PR metadata, main/state, merge, promotion, body publication, deployment, external message, credential, permission, paid API, or physical action was changed.

