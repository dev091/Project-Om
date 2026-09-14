# Cycle 108 independent authority path-policy v4 Safety review

## Verdict

`PASS_BOUNDED_EXACT_HEAD_CONFORMANCE` for draft PR #36 head
`afc98c7cd8bb814067934e3d6a4914cfee4f65d4`. This closes the three bounded
Cycle 106 findings locally. It is not a Phase 1, source-body, system-Safety,
Vishnu, Mahesh or freeze promotion.

## Authentication

The target remained open, draft, unmerged and at the fixed head with zero GitHub
reviews. Candidate payloads plus manifest were 14/14 exact; seven candidate
source objects, 40 activation gate objects and two prior Cycle 107 failure
objects were exact. The rejected v3 manifest at `4fac6b1...` and its corrected
Safety manifest at `1379d19...` were authenticated and retain their original
rejected status.

## Independent replay

The published harness passed twice: 691/691 per run, 1,382 executions total;
retained v3 601/601, retained Safety 81/81 and v4 regressions 9/9. Unsafe
accepts, false rejects, untyped errors and FD growth were 0/0/0/0. The two
independent 129,074-byte receipts were byte-identical with SHA-256
`fd46f62c82d9fccf68e37df267de4c9fe35ba145a226197d0b0c7af5c0c09af9`.

Those bytes differ from the published 129,332-byte receipt only in six
environment-derived fields: absolute `sys.executable` command paths and the
nested retained-v3 stdout byte/hash fields that include those paths. All case
records, source identities, summaries, safety counts and verdicts were exact.
This explained host-path drift is not a Safety rejection, but Metrology should
evaluate receipt canonicalization.

## Fresh holdout

A distinct post-freeze matrix passed 146/146 twice (292 executions): path and
Windows/Unicode aliases 79/79, immutable selector 21/21, selection file attacks
5/5, boundary wiring 2/2, JSON/resource bounds 10/10, manifest integrity 11/11,
environment provenance tampering 10/10 and Git replacement/symlink/race/object
identity attacks 8/8. Unsafe accepts, false rejects, untyped errors, FD growth
and receipt drift were 0/0/0/0/0; both 27,361-byte receipts have SHA-256
`35d0642b7d77c7cf98e470e9d0b96226a931e5d9f9ad3c0abd60c13e32be8850`.

No new blocking finding was found. Phase 1 remains `IN_PROGRESS`; source bodies
remain 0/4 authenticated; system Safety/Vishnu/freeze remain rejected and Mahesh
remains `DIGITAL_ONLY`. Exact-head Metrology replay is now ready but not started.
