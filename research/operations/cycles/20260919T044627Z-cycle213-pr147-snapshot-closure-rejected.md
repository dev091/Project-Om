# Cycle 213 — PR #147 snapshot-closure independent review

- Cycle ID: `20260919T044627Z-cycle213-pr147-snapshot-closure-rejected`
- Lifecycle state: `completed_rejected`
- Overall verdict: `REJECT_BOUNDED_SNAPSHOT_IMMUTABILITY_AND_CONSTRUCTION_CLOSURE`
- Safety verdict: `REJECT_BOUNDED_SAFETY_SNAPSHOT_IMMUTABILITY_AND_CONSTRUCTION_BOUNDS`
- Metrology lifecycle: `substantive_reproducibility_blocker_returned_then_final_response_moderated`
- Scope: non-authenticating Phase 1 integration-mode software evidence only
- Candidate: draft PR #147, branch `cycle213-declaration-snapshot-closure-recovery-1`
- Frozen head: `195cc23d97a5f122a0345ecf7567a9dc36bfbc31`
- Tree: `ca94ceb3c5add2e93d2a5a0f2449b36043753b0e`
- Sole parent / exact main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Diff: 11 additive files, `+4990/-0`, one ahead / zero behind
- Authority: `NONE / NON_AUTHENTICATING`
- Merge readiness: `REJECTED`

## Continuity and ownership

This cycle continued from rejected Cycle 212 operations commit
`bea06ba6ecc19f384074a770816202c6e3af324c` and checkpoint
`research/operations/cycles/20260919T033704Z-cycle212-pr145-declaration-snapshot-rejected.md`
at blob `8715046f0cd287db6eb8ff1f749cec3855c67173` (7,587 bytes).
Cycle 212's rejection and PR #144 failure remain negative evidence.

The lead assistant reread current main plan/status/council/research-council skill,
operations contract and Cycle 212 checkpoint, exact PR #2 AGENTS/workbench
instructions, and exact PR #3 integration plan. Live refs remained main
`9a6265a5...`, PR #1 `934fc019...`, PR #2 `5bdfbc6...`, PR #3
`d2800e79...`, PR #145 `112d7a7e...`, and operations `bea06ba6...`.
The inspected PRs were open drafts with zero submitted reviews. Operations was
identical to the expected Cycle 212 checkpoint before this single-writer publish.

## P1-I42 — implementation and one diagnosed retry

- Team / role: `scientific_computing::computational_scientist`
- Runtime ID: `/root/cycle213_declaration_snapshot_impl`
- Window: approximately `2026-09-19T04:05:00Z–04:36:00Z`
- Lifecycle result: `completed_after_single_diagnosed_retry`

Initial fresh-main PR #146 remains failed evidence:

- head `a671dd4fd5c60d55916259cdd5506f05c78340b7`
- dedicated run `35421065742`, job `105838753706`
- focused tests 74/74 twice, then `ANCESTRY_WALL_TIME_BUDGET_EXCEEDED`
- artifact `10577672872`: 20,825,796 bytes, ZIP SHA-256
  `97c7015b9dd72fa70f1109be3c174afe9e53d02dbbd8bdd14d17d3fd53d73c60`

Diagnosis was repeated full snapshot-tree hashing before and after every ancestry
query. The sole allowed recovery used a separate fresh-main branch/PR, retained
the exclusive 20-second ancestry limit, and did not rewrite PR #146.

PR #147 globally aggregates supported candidate-PR declaration families with an
explicit duplicate policy, advances the exact repository-derived checkpoint
bijection through Cycle 212, replaces post-copy `copytree` validation with a
bounded copier, routes object-resolution checks through a private metadata
snapshot, and retains prior runtime/provenance controls.

Exact published source identities:

- verifier: blob `167b2a19aa4d182144b8ae9f1f511ef157dcf0e6`,
  mode 100644, 101,307 bytes
- tests: blob `da60f1ce766ecbb410fd00b715c79a508fc415a0`,
  mode 100644, 83,030 bytes
- contract JSON: blob `abe8b3ebf6f4e9d0d0241fd9de9937fe3d812cbe`,
  mode 100644, 23,366 bytes
- contract Markdown: blob `3b461ddbf0e0312182113e2ca4acd7e45c52cf0e`,
  mode 100644, 27,319 bytes
- workflow: blob `166b3c870f5d0dc4a294a0f82804252c6a1ba770`,
  mode 100644

Execution evidence:

- local focused tests: 74/74 twice
- historical Cycle 197–212 declaration fixtures: 16/16
- dedicated run `35421260774`, job `105839281255`: 74/74 PASS twice
- verifier seeds 17 and 8675309: `PASS_NON_AUTHENTICATING` twice
- byte-identical receipts: 57,016 bytes, SHA-256
  `0b2ef326050fad7e09304dd42476ebba42f8aa2519b29339b18601d381b05ab1`
- exact-input tar SHA-256
  `086ca480ec46502cce3734bdbd8af03634ebfbcbd8f84c0393b5f10a9addd4dd`
- artifact `10577103618`: 20,991,803 bytes, ZIP SHA-256
  `13524846e7ddff51b9fd060a94e2fd3e91d4834de8bd1a6b396c1fd18b68dfbd`
- core run `35421260838`, job `105839281338`: 115/115 PASS

The receipt reported 16 Cycle 197–212 records, 16 ancestry nodes, 16 edges,
96 Git queries, and snapshot construction of 503 entries / 467 files /
16,638,091 bytes / depth 5. These are model/software outputs, not source,
service, host, scientific or physical authentication.

The lead assistant independently matched the exact PR/head/parent/diff, zero
reviews, workflow states, job steps, actual test/receipt log lines and artifact
metadata. GitHub's legacy combined-status endpoint returned an integration 403;
the two exact-head workflow runs/jobs/logs were available and successful, so the
403 was not relabelled as test evidence or retried.

## P1-S42 — independent Safety QA

- Team / role: `safety_ethics_governance::skeptic_red_team`
- Runtime ID: `/root/cycle213_snapshot_safety`
- Window: `2026-09-19T04:37:26Z–04:44:07Z`
- Execution mode: read-only
- First return: platform moderation failure; no result or write
- Single benign-summary retry: completed
- Verdict: `REJECT_BOUNDED_SAFETY_SNAPSHOT_IMMUTABILITY_AND_CONSTRUCTION_BOUNDS`

Safety independently matched the PR, blobs, artifact ZIP/tar, both identical
receipts, dedicated/core logs, 16/16 derived checkpoint mapping and unchanged
non-promotional gates. It also confirmed that ordinary conflicting declaration
families reject and documented same-PR cross-family combinations are allowed.

Safety reproduced six blockers on the exact artifact source:

1. During a Git query, a copied branch ref can be transiently changed to the
   parent and restored. Per-query checks bind only the snapshot-root inode;
   later whole-tree checks pass after restoration. The query can therefore
   observe metadata not represented by the final identity.
2. `_closed_tree_identity` performs repeated unbounded `read_bytes()` scans
   outside the bounded copier's wall-time, entry, path and depth accounting.
3. Time is checked before `os.read` but not after the read and before the
   destination write. A delayed read produced one post-deadline write before
   the next-loop rejection.
4. A source regular file with link count two is accepted, despite the documented
   no-links condition.
5. Conflicting declaration-like lines containing ZWSP, BOM or bidi-isolate
   prefixes are ignored by the ambiguity detector and accepted.
6. Path-based source-directory enumeration does not prove one atomic source
   child-tree identity across construction.

## P1-M42 — independent Metrology replay

- Team / role: `metrology_verification::reproducibility_reviewer`
- Runtime ID: `/root/cycle213_snapshot_metrology`
- Execution mode: read-only
- First return: platform moderation failure; no result or write
- Single benign-summary retry: returned substantive evidence, then its final
  response was platform-moderated
- Formal final verdict status: `ERROR_AFTER_SUBSTANTIVE_FINDING`
- Substantive finding: `REJECT_BOUNDED_REPRODUCIBILITY`

Metrology independently matched the exact source identities, artifact ZIP/tar,
identical 57,016-byte receipts, local 74/74 twice, dedicated CI and core 115/115.
It confirmed Cycle 212's four ordinary cross-family conflicts now reject,
same-family duplicates reject, documented same-PR cross-family declarations
accept, and tested file/entry/byte/path exact limits and one-over behavior.

Metrology independently reproduced a source-continuity mismatch: the verifier
opens `repo/.git` by descriptor, but the bounded copier enumerates the pathname
`repo/.git` and does not copy through the retained descriptor or reassert the
source directory identity after construction. Replacing only the pathname before
the first scan caused the private snapshot and `run_git` to observe the
alternate HEAD while the context closed successfully. Thus the claimed stable
opened-direct-child source for the snapshot is not established.

Because the retry's final response was moderated, this substantive output is
preserved as an actual intermediate specialist return, not inflated into a
cleanly completed final review. Safety's independently completed rejection alone
is sufficient to reject the candidate.

## Decision and next bounded task

PR #147 is mechanically reproducible and fixes the ordinary Cycle 212 declaration
conflicts, but it is rejected. Green software tests do not establish an immutable
snapshot interval or closed construction budget. No merge, review submission,
retarget, force-push, main modification, deployment, external message, permission
change, paid API, or physical action occurred.

The next fresh-main successor must:

1. copy from the retained source directory descriptor and bind the source
   directory/child identities before and after construction;
2. make the private metadata immutable for each query interval or bind full child
   identity before and after every query using query-bound handles and
   serialization;
3. place every post-copy identity read under the same entry/file/byte/path/depth/
   time budgets;
4. check the deadline after each read and before every write;
5. reject or explicitly and safely close hard-link semantics;
6. reject all non-ASCII/control-format declaration labels before classification;
7. add deterministic regressions for every reproduced finding while retaining
   the Cycle 197–212 bijection and prior negative evidence.

Fresh immutable-head Safety and Metrology review remains mandatory after a
successful receipt.

## Gate truth

- `main`: untouched at `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- source bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- receipt authority: `NONE / NON_AUTHENTICATING`
- Phase 1: `IN_PROGRESS`
- merge readiness: `REJECTED`
