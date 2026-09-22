# Cycle 301 P1-M01 — independent PR #246 reproducibility review

**Verdict: REJECT** for frozen draft PR #246 head `c147e4d7a25e071df5a730ed0c17350b9bdfd259`, tree `7ecb04a251bfc66f58d502869c698c803bf6b163`.

Reviewer: actual `metrology_verification::reproducibility_reviewer`, runtime `/root/cycle301_p1m01_pr246_metrology`. No Safety conclusion was read or used.

## What passed

1. PR #246 remained open, draft and unmerged, five commits ahead of exact main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`; current parent is `8fdb30415cbc162a3d6d68a5b4fc637f93c85f13`. All 12/12 path/blob/SHA-256/byte identities matched (185043 bytes; ordered aggregate SHA-256 `039409744e54c18e4a1ec6e5bfe441a75ba152a4f8f430d8b1deb8efb67768d1`).
2. Dependency closure replayed: 22/22 wheels installed offline using exact hashes and binary-only enforcement; a deliberately wrong hash failed with exit 1.
3. Structural validator and compile passed. Focused dispatcher/verifier tests passed 32/32 twice. The executable 83-case attack matrix ran twice with 83 rejections and zero false accepts/rejects/unexecuted; ordered projection digest was stable at `dc77cdd52b0ff7826a77b4e6c8f94354fccf7abf0a36984efee38756e4123b47`. Full suite passed 73/73.
4. Source wiring is materially improved: three fixed-image jobs; read-only contents permission; full-SHA action pins; explicit `needs` graph; snapshot and evidence artifacts passed by action-produced artifact IDs; 90-day retention; a new verifier module bound by byte count and SHA-256; verifier checkout uses `persist-credentials: false`.
5. The committed Cycle 299 receipt-overwrite regression passed: a candidate changing both its local receipt and corresponding checksums no longer matches the isolated snapshot.

## Source-level acceptance blocker

The new verifier authenticates only the run-start receipt, three scalar files and a minimal PASS claim. Independent reproduction constructed an untrusted evidence artifact with exactly five members:

- the byte-identical isolated receipt;
- requested revision;
- operations revision;
- `{"verdict":"PASS"}`;
- checksums for those four inputs.

It contained **0 command logs**, **0 command metadata**, no environment record, no dispatcher/candidate authority proofs, no authenticated tree, no clean-state receipt and no aggregate output-budget record. `scripts/cycle300_receipt_verifier.py` nevertheless returned **`PASS_ISOLATED_RECEIPT`**.

Therefore the fresh job does not establish that the downloaded artifact contains or semantically binds the claimed tests, command order, actual return codes, time/output limits, cwd/environment/executable identities, repository/operations objects, readiness ancestry, clean tree or complete checksum graph. It also does not re-fetch/recompute repository objects in the trusted verifier job. This is **1 independently reproduced false accept**, separate from the committed 83-case matrix.

The design also labels the receipt “later branch moves permitted,” while the candidate job reacquires its own receipt after the snapshot and requires byte equality later. A legitimate intervening main/operations/candidate-branch move is thus expected to fail rather than replay the captured snapshot, so operational liveness/reproducibility remains uncertain until tested.

## Exact operational evidence absent

The only commit-associated run is generic [Research-99 Core CI 35785261702](https://github.com/dev091/Project-Om/actions/runs/35785261702): one `core-tests` job, synthetic merge checkout `d633cd1540e4c4de9cac6bef850c40fff129070c`, zero artifacts. It is not the proposed snapshot → candidate → verifier workflow.

Exact three-job executions/artifacts are **0/0**. The workflow is absent from main and was not dispatched. Thus there is no actual snapshot artifact ID, candidate evidence artifact, isolated verdict artifact, separate runner observation, downloaded checksum graph or exact-head operational replay to inspect.

## Required remediation and falsification

A successor can falsify this rejection only if the fresh verifier, using reviewed immutable code, independently:

1. validates the complete expected artifact member set and checksum closure;
2. re-fetches/recomputes candidate tree, dispatcher/module blobs and operations/readiness objects from repository authority;
3. validates every canonical command record and log digest, status, ordering, timeout/output/aggregate bounds, actual cwd, allowlisted environment, executable identity and clean state;
4. records its own runner/interpreter/module identities;
5. rejects the minimal five-file artifact and preserves the Cycle 299 overwrite rejection; and
6. produces one authorized exact-head three-job run whose downloaded artifacts are independently inspected.

A synthetic merge, source-only replay, queued run, absent artifact or receipt-only PASS cannot clear the gate.

No scientific/institutional capability is certified. No source/PR/workflow mutation, dispatch/retry, merge, authority/readiness publication, permission/credential change or deployment occurred. Phase 1 remains `IN_PROGRESS`; source bodies `UNVERIFIED_0_OF_4`; Vishnu `NOT_GRANTED`; Mahesh `DIGITAL_ONLY`.
