# Cycle 108 authority path-policy v4 recovery

## Verdict

`PASS_BOUNDED_CANDIDATE_PENDING_FRESH_EXACT_HEAD_INDEPENDENT_SAFETY`.

The exact Cycle 107 activation `8d395d00ec59a1473b295674758b583f97650acb` and 40/40 gate-relevant repository blobs were authenticated. The prior failed manifest/result were authenticated 2/2 and remain failed evidence.

A fresh isolated CPython 3.12.14 environment was materialized from the repository requirements using an exact byte copy of 23 inspected distributions. Package versions, distribution metadata, RECORD files and installed-file tree SHA-256 identities are preserved; user-site and network access were disabled for execution.

The required repository gate passed 41/41 in under one second. The exact aggregate then passed twice: 601/601 retained v3, 81/81 retained Safety and 9/9 v4 regressions per run, 691 cases/run and 1,382 executions. Unsafe accepts, false rejects, untyped errors, FD growth and drift were 0/0/0/0/0. Both 129,332-byte receipts are byte-identical with SHA-256 `fa9db62dd7e6879dc5f76112d3aec95a2cc6d03b438fca9fd1161633bee25638`.

This is a bounded software candidate only. It does not authenticate any of the four missing source bodies, does not promote Phase 1 or scientific capability, and requires fresh independent exact-head Safety review before Metrology.
