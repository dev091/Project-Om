# Workbench recovery validation dossier (Cycle 160)

This dossier supersedes the stale 2026-09-11 source/test identity claims. The
candidate is a separately versioned successor to reviewed PR #48 exact head
`60e92f7e88773319335c8875dd365c355a317f9b`.

The bounded recovery closes two Cycle 159 regressions: repository Python imports
are derived recursively from the exact Git revision and must equal the immutable
execution manifest; authenticated callable state is rechecked before and during
evaluation. Candidate workers start with Python `-I -S`, so repository/startup
hooks outside the authenticated closure are not loaded.

Retained controls remain unchanged: protected scoring uses the separate worker
protocol without reference answers; the institutional ledger begins from a
nonzero Git-backed checkpoint and consumes it through compare-and-swap; repeated
validation is rejected; per-case regression preserves the champion; results are
development-only and never auto-promote.

The exact candidate commit/tree and complete test logs are authenticated by the
dedicated exact-head CI workflow and PR metadata. Static self-referential commit
claims are intentionally not embedded in this file. Independent Safety and
Metrology review are required on the frozen published head.

No untrusted-code sandbox, scientific/institutional capability certification,
Phase 1 completion, deployment, model-weight update, or physical execution is
claimed.
