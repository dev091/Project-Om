# Cycle 106 independent authority path-policy v3 Safety review

## Verdict

`REJECT`. The frozen candidate is authenticated and its published suite is
reproducible, but the independent holdout found three blockers. This is not a
gate promotion and does not relabel any prior rejection.

## Frozen target and authentication

- PR #35: open, draft, unmerged, zero reviews
- candidate head: `4fac6b118a48ba89b7163c2e18eceebc7876bb7f`
- source commit: `bfc6fe879c0f10d22af1e83138739dcfa3021377`
- payload commit: `54babbee36322efe00a7ede7e869a9243676729a`
- manifest blob: `25a3947621685d5b10d298f8896922d6e1372a75`
- payload root: `11c758d087b5761a91ef9ae51be80bef4338f3fd66d26394b7c9ff057497ff5c`
- candidate payloads: 64/64 exact against the untruncated remote Git tree
- predecessor Safety payloads: 18/18 exact at
  `e11bb3350e4fd8f643f4ee76050b1e01ce307d47`

## Exact execution

Published replay reproduced exactly twice: 601/601 per run, 601 cases x 2 =
1,202 executions. Retained v2 500/500, retained Safety 83/83, new regressions
18/18; unsafe accepts, false rejects, untyped errors and FD delta were all zero.
Both 216,068-byte receipts have SHA-256
`a4c6ca9ba932227877a6fd292e4131de0685b4cfb0948e6abfc4e906cfd86111`.

The post-freeze holdout ran twice: 81 cases/run, 72/81 matched, eight unsafe
accepts, one false reject, zero untyped errors and zero FD delta. Both 24,973-byte
receipts have SHA-256
`3a5fb8d98d8f10e6781a988bdc525d37f73f33b9870f04a75b1e743d0e95e48d`.
Runs completed in 392 ms and 378 ms with empty stderr, within the 30-second and
262,144/65,536-byte limits.

## Blocking findings

1. `C106-SAF-001`: the frozen selector still accepts candidate commit
   `b43a1a07...` from rejected v2 and rejects the authenticated v3 source commit
   `bfc6fe87...`. The out-of-band manifest does not repair the runtime selector.
2. `C106-SAF-002`: `validate_record_spec`/Git-read path validation does not call
   `load_repository_selection`; forced selector unavailability still permits a
   safe record specification.
3. `C106-SAF-003`: `COM¹`, `COM².txt`, `COM³`, `LPT¹`, `LPT².log` and `LPT³`
   were all accepted. Microsoft documents these superscript forms as reserved
   Windows device names, including extension variants. Source accessed
   2026-09-14: https://learn.microsoft.com/en-us/windows/win32/fileio/naming-a-file

Exact selection-byte/size/alias controls, downgrade/ambiguity cases, duplicate
JSON, numeric bounds, ASCII reserved characters, all pinned Bidi controls,
control/confusable paths, descriptor aliases, repository object identities,
Unicode exact-byte controls, positive controls and historical supersession
accounting otherwise passed in the fresh scope.

## Required remediation

Publish a separately versioned candidate that binds the current source through
a non-self-referential immutable authority record, resolves that selector at
every record/Git-read boundary, and rejects all superscript COM/LPT aliases with
typed errors. Replay the frozen 601-case matrix and append these holdouts as
regressions before a new independent Safety review.

Phase 1 remains `IN_PROGRESS`; source bodies remain 0/4 authenticated. System
Safety remains rejected and Metrology was not started.
