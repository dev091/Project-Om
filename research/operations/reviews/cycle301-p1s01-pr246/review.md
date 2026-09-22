# Cycle 301 P1-S01 independent Safety review — PR #246

**Verdict: REJECT / NOT_ACCEPTED / NOT_REVIEW_READY.**

Reviewer: actual `safety_ethics_governance::skeptic_red_team`, runtime `/root/cycle301_p1s01_pr246_safety`. This conclusion is independent of P1-M01.

## Frozen target

- PR #246 head: `c147e4d7a25e071df5a730ed0c17350b9bdfd259`
- tree: `7ecb04a251bfc66f58d502869c698c803bf6b163`
- direct predecessor: `8fdb30415cbc162a3d6d68a5b4fc637f93c85f13`
- main base: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- changed paths: `12/12` matched connector Git blob, local Git blob, SHA-256 and byte size
- head remained open, draft, unmerged and unchanged before evidence publication

## Replay evidence

After retaining the first environment-negative replay, one diagnosed retry used the existing Python 3.12.14 hash-locked environment:

- structural validator PASS
- focused tests `32/32 PASS`
- committed matrix `83/83` rejected; false accepts/rejects/unexecuted `0/0/0`
- full suite `73/73 PASS`

The retained Cycle 298 executable-path/environment/cwd and remote-receipt mutations pass their committed fail-closed tests. The Cycle 299 coherent runner-local dual-receipt/checksum overwrite is directly rejected against a different snapshot directory.

## Blocking safety finding

The new cross-job verifier authenticates the isolated receipt equality, requested candidate revision, operations-head text, a PASS string and checksums for four files. It does **not** independently require or re-run the complete final-evidence verification.

This is directly visible in the committed positive test: `test_original_snapshot_passes` accepts `finalization.json` containing only `{"verdict":"PASS"}` and a four-entry checksum object. No complete finalization schema, evidence-graph digest, command/log checksum closure, output budgets, environment record, candidate/dispatcher repository proof, authenticated tree or required-file set is present. Therefore the supposedly independent verdict can say `PASS_ISOLATED_RECEIPT` for evidence that is insufficient to establish successful execution.

Independent defensive cases: `1` demonstrated incomplete-evidence false-accept family, `0` false rejects. No novel attack payload was constructed or executed.

Artifact-ID expressions and job dependencies are structurally pinned, but the repository contains no direct cross-job behavior test establishing artifact-ID provenance/replay resistance or end-to-end downloaded evidence reauthentication. Skipped/cancelled/fork contexts, synthetic-merge confusion, candidate artifact post-finalization tamper, and command/log byte closure are not exercised by the three isolated-verifier tests.

## Operational blocker

Only generic CI run `35785261702` is associated with this head; it has one core-tests job and zero artifacts. The workflow is not on main. Exact remote-snapshot → candidate evidence → fresh verifier execution and downloaded artifacts remain `0/0`. Local tests cannot prove the GitHub job and artifact boundary.

## Acceptance conditions

A fresh successor must:

1. Make the fresh verifier independently validate the complete exact downloaded evidence set, including strict finalization schema, checksum-set equality, semantic evidence graph, repository proofs, command/log identities and bytes, output budgets and environment closure.
2. Bind and verify run/repository/workflow/job/attempt/artifact provenance; add direct behavior tests for substitution/replay, failed/skipped/cancelled jobs and untrusted contexts.
3. Retain all current fail-closed controls and add a regression proving the current incomplete positive fixture rejects.
4. Produce exactly one authorized exact-head three-job operational run and independently inspect all downloaded artifact bytes and logs.

Until then no authority/readiness publication, merge or Phase 1 gate advancement is justified. Phase 1 remains `IN_PROGRESS`; source bodies `UNVERIFIED_0_OF_4`; Vishnu `NOT_GRANTED`; Mahesh `DIGITAL_ONLY`.
