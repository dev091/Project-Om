# Cycle 297 P1-M01 — independent reproducibility review

**Verdict: REJECT** for frozen draft PR #243 head `188c7e3a836a2afb0d98a15adbc06b3090fba28d`.

Reviewer: actual `metrology_verification::reproducibility_reviewer`, runtime `/root/cycle297_p1m01_review`. This review was independent; no parallel governance conclusions were consumed or shared.

## What passed

1. The PR remained open, draft, unmerged, with base `main` at `9a6265a503dcaf2e56298927355859e9e8aa6b9c`; exact head and all ten repository-backed path/blob/SHA-256/byte identities matched.
2. The 22-package lock had one real local wheel artifact per package with matching filename, SHA-256, and size. A fully offline `pip --require-hashes --only-binary=:all:` install passed; a deliberately wrong hash failed as required.
3. Runner identity fail-closed controls passed: the valid four-field identity passed, while all-unset and every per-field unset/blank/mismatch case were rejected (13/13).
4. The focused suite passed 19/19 twice in separate non-overlay directories with separate external pycache roots.
5. The executable attack harness ran 80/80 cases twice. Both runs produced 80 rejections, zero false accepts, zero false rejects, and zero unexecuted cases. Ordered stable ID/expected/actual/executor projections were identical.
6. The full exact-source suite passed 60/60. Eight prior semantic final-evidence false-accept families were rejected. Source closure was unchanged before/after.

## Acceptance blocker

The only repository workflow run associated with this candidate was generic CI [run 35768384741](https://github.com/dev091/Project-Om/actions/runs/35768384741). Raw job logs show checkout of synthetic merge `8f3961c2ec29d2aac50787dc19ad950d3cefc95d`, not exact head `188c7e3a...`, and the run produced zero artifacts.

Therefore there is no exact-head operational dispatcher execution and no immutable artifact that can be replayed to validate actual evidence finalization, byte bounds, environment identity, log digests, atomic state, and repository/operations bindings end to end. Local and synthetic-merge software replays are necessary but cannot satisfy this gate.

## Falsification condition

This rejection is falsified only if one authorized run against the unchanged exact head `188c7e3a836a2afb0d98a15adbc06b3090fba28d` produces an immutable evidence artifact whose downloaded bytes independently pass:

- exact candidate revision/tree and reviewed dispatcher/operations provenance;
- all required-file completeness and per-command status/time/output bounds;
- environment and 22 wheel artifact identities;
- log digests, aggregate digest, clean-state proof, and atomic final verdict;
- artifact/run/commit read-back identity.

A synthetic merge, moved head, source-only plan, queued run, or missing artifact cannot clear the rejection.

No dispatch, retry, merge, PR mutation, authority/readiness publication, permission/credential change, deployment, or external action occurred. Phase 1 remains `IN_PROGRESS`; source bodies `UNVERIFIED_0_OF_4`; Vishnu `NOT_GRANTED`; Mahesh `DIGITAL_ONLY`.
