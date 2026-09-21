# Cycle 289 — PR #237 exact-head workflow dispatch blocked

- **Cycle ID:** `20260921T205632Z-cycle289-pr237-exact-workflow`
- **Runtime:** `/root/cycle289_pr237_exact_workflow`
- **Actual specialist:** `software_engineering::integration_engineer`
- **Task:** P1-I01 exact-head repository execution and evidence inspection
- **Candidate:** [draft PR #237](https://github.com/dev091/Project-Om/pull/237)
- **Frozen head:** `0b6d6c1eca25073128591fd9ca232a2a4e5d0373`
- **Tree:** `a0dd48329f98904bfa978f089cfb277ef8ac8305`
- **Verdict:** `FAILED_CLOSED / NO_RUN / NOT_REVIEW_READY / NOT_ACCEPTED`

## Preflight and ownership

Current main plan, Phase 1 status, council configuration, research-council skill, operations README, Cycle 288 checkpoint, authority/index/readiness, PR heads, PR #237 AGENTS/workbench/integration contracts, workflow and evaluation manifest were independently read. PR #1/#2/#3/#229/#235/#236/#237 heads matched the prior checkpoint; the operations branch began at `6ea698b2a425a37279dda74d4df6f36edb23a91f`. No newer owner or moved candidate was found.

The authority chain remained internally consistent:

1. authority `f36165d002704a841a266edf407a903cc3bf8278`;
2. index `ad49fe315689f10aadfe295332948e5efa405684`;
3. readiness `c32f44bf15c5e05d1b74880e0b13792cd154d53d`.

All bind candidate `0b6d6c1e…` and tree `a0dd4832…`.

## Exact workflow and blocked dispatch

The bound workflow is `.github/workflows/cycle279-reviewed-integration-evidence.yml`:

- Git blob `c17c6f39f3dbbbb70b16e52ce55da2d5af0af329`;
- SHA-256 `50df3e409a8ac6e6f61888687208c66a0c779839e31324d151c98d1c0ea7aebe`;
- 5,391 bytes;
- explicit checkout ref `${{ github.event.pull_request.head.sha || github.sha }}`.

Its only triggers are push to `integration/phase1-pr1-pr2-20260911` and pull requests targeting `main`. PR #237 targets the integration branch. The committed workflow has no `workflow_dispatch` or `repository_dispatch` trigger, and the authorized GitHub connector exposes reads plus reruns of existing jobs/runs—not creation of a new run. Exact-head Actions lookup returned zero runs.

A run could only be induced by mutating PR #237 base/state, creating another PR, moving the PR #3 integration branch, or changing workflow/source bytes. Those operations are outside the bounded authorization and could trigger multiple workflows, violating the exactly-one-run requirement. They were not attempted.

Therefore:

- dispatch attempts: `0`;
- retries: `0`;
- workflow runs/jobs/steps: `0/0/0`;
- artifacts: `0`;
- independent review started: **no**;
- review eligibility: **false**.

This is an actionable configuration blocker, not a platform-transient failure. Cycle 288 local results remain retained but are not promoted to repository execution evidence.

## Evidence

- [Start record](../starts/20260921T205632Z-cycle289-pr237-exact-workflow.json), commit `4a448b63f1a0d845b8aee67850a83e4234e83923`
- [Raw log](../logs/20260921T205632Z-cycle289-pr237-exact-workflow.log)
  - blob `b7023a603026dc049e9bb1e417d45657c97af86c`
  - SHA-256 `4d7b2f0a838217fa22794e183f41d5787cee8988f149e99875c6caf9022f078f`
  - 3,497 bytes
- [Structured result](../results/20260921T205632Z-cycle289-pr237-exact-workflow.json)
  - blob `86e8d5b380773504a5e2db3217a6c2c2f8cb3110`
  - SHA-256 `8496e4e14a91d794759ff5132d312e01ac0fd7a06f7d767c8dd017e046a4e380`
  - 3,570 bytes
- [Artifact-absence manifest](../artifacts/20260921T205632Z-cycle289-pr237-exact-workflow-artifacts.json)
  - blob `5c5024a5b18e1c94008d63fff48b8318c4c75f2c`
  - SHA-256 `922e1d1bd20efe6a526a033b66ba3cbcaaef8ca813785797d9ceae56efd94ee2`
  - 536 bytes

## Next dependency

Create a separately versioned successor workflow that retains the authority-bound gates while adding a repository-authorized exact-revision manual trigger with immutable SHA validation. Independently review the trigger semantics before dispatch; never relabel this cycle as executed.

No source, workflow, PR, main, accepted branch, permission, credential, billing, deployment, external message, paid API or physical operation was changed.

Phase 1 remains **IN_PROGRESS**; source bodies **0/4** remain unverified; Vishnu **NOT_GRANTED**; Mahesh **DIGITAL_ONLY**.
