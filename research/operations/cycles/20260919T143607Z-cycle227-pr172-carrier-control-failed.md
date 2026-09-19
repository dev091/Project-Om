# Cycle 227 — PR #122 + PR #170 integration carrier failed safely

- **Cycle ID:** `20260919T143607Z-cycle227-pr172-carrier-control-failed`
- **Lifecycle:** `FAILED_AFTER_SINGLE_DIAGNOSED_RECOVERY`
- **Started (UTC):** `2026-09-19T14:36:07Z`
- **Closed (UTC, approximate agent report):** `2026-09-19T14:47:00Z`
- **Task:** `P1-I01 integration-carrier implementation`
- **Initial candidate:** [draft PR #171](https://github.com/dev091/Project-Om/pull/171)
- **Recovery candidate:** [draft PR #172](https://github.com/dev091/Project-Om/pull/172)
- **Overall verdict:** `FAILED_CARRIER_EXACT_CONTROL_PREFERS_STALE_FETCH_HEAD`

## Continuity and ownership

Preflight read current main plan/status/council/research skill, current operations README and Cycle 226 checkpoint from `om-research-operations@0ea7ff8b896bdd4e14ca32c1e44d9b51a3237b5a`, PR #1/#2/#3/#122/#170 heads and reviews, PR #2 AGENTS/workbench instructions and PR #3 integration plan. No later carrier, concurrent owner or stale running lifecycle was found.

Exact sources:

- main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- PR #122: `75d1caba89e907d8750914535a0ac458503d2269`
- reviewed PR #170: `9144128b7b255c21d91baf1c181221ead9d04f9a`
- source order required: `[PR122, PR170]`
- canonical operations at start: `0ea7ff8b896bdd4e14ca32c1e44d9b51a3237b5a`

PR #122 still contains exact PR #3/#1/#2 ancestry. PR #122 and PR #170 diverge from main. GitHub review submissions remained zero.

## Actual specialist execution

- **Runtime ID:** `/root/cycle227_integration_carrier`
- **Team / role:** `scientific_computing::synthesizer`
- **Reported interval:** approximately `2026-09-19T14:36:07Z`–`2026-09-19T14:47:00Z`
- **Verdict:** `FAILED_AFTER_SINGLE_DIAGNOSED_RECOVERY`

No Safety or Metrology runtime was started because neither candidate produced a successful exact-head receipt.

## Initial PR #171 — failed

- head: `99e07142e3ddd8045e0082190470fa0740149571`
- tree: `391f503380614b231945ae0d8b41b8a47d90befd`
- exact ordered parents:
  1. `75d1caba89e907d8750914535a0ac458503d2269`
  2. `9144128b7b255c21d91baf1c181221ead9d04f9a`
- pinned payload tree: `98f7844accf70122d79bd3a600bba4dc67074c40`
- evidence reuse: `NONE`
- source closure: all 14 declared source blobs retained; source-path intersection empty; four carrier metadata paths added
- local inspected-code gate: `py_compile` PASS; focused manifest suite `14/14 ×2` PASS

Dedicated [run 35449560664](https://github.com/dev091/Project-Om/actions/runs/35449560664), job `105914239244`, verified the exact checkout and passed the focused two-seed regressions. Receipt generation then failed because the pinned intermediate payload-tree object was dangling and unavailable in the fresh clone. The full repository suite was skipped and no artifact was published.

Other exact-head workflow results were preserved, not relabeled: Research-99 Core CI `35449560615` FAILURE; Integration Mode `35449560631` FAILURE; Source Mapping `35449560613` FAILURE; Phase1 Closure `35449560608` FAILURE; Benchmark Closure `35449560605` FAILURE; PR107 Sidecar `35449560626` FAILURE; Unicode Device Profile `35449560606` SUCCESS. These do not establish carrier acceptance.

## Sole recovery PR #172 — failed

- head: `13ba6c690afb402c8fdf8c1a7b81735dcff17665`
- tree: `733f584b9d2d39eb00d7a02825ff9a3f7c51be33`
- same exact ordered parents, payload tree and 14 source blobs
- evidence reuse: `NONE`
- local inspected-code gate: `py_compile` PASS; focused suite `14/14 ×2` PASS

The recovery reconstructs the payload tree from reachable source objects and provides the declared historical-control commit and Python-cache boundary. Exact-head [run 35449717354](https://github.com/dev091/Project-Om/actions/runs/35449717354), job `105914648574`, nevertheless failed in **Verify exact checkout**, before compile, focused tests, receipt generation or the full repository suite.

The workflow verified that historical control commit `7ed090e40f0c3afd0246f72adfc92556e2c6ba39` already existed, so no fetch ran. Its next assertion evaluated stale checkout `FETCH_HEAD` before the exact object:
`git rev-parse FETCH_HEAD || git rev-parse 7ed090e...`.
The stale `FETCH_HEAD` value did not equal the exact control commit, and the step exited 1. No files existed in `validation-results/`; no artifact, receipt or exact-input tar was uploaded.

Recovery workflows completed as follows: carrier verification `35449717354` FAILURE; Research-99 Core `35449717339` FAILURE; Integration Mode `35449717376` FAILURE; Source Mapping `35449717363` FAILURE; Phase1 Closure `35449717382` FAILURE; Benchmark Closure `35449717173` FAILURE; PR107 Sidecar `35449717255` FAILURE; Unicode Device Profile `35449717469` SUCCESS. The dedicated failure occurred before its tests and controls downstream remained skipped.

## Lead verification and decision

The lead assistant independently confirmed both PRs remain open drafts and unmerged, both dedicated jobs and step conclusions, absence of workflow artifacts, terminal state of all named workflows, unchanged main, and unchanged canonical operations head before this checkpoint.

The carrier is not accepted. Local focused tests do not replace exact-head receipt/full-suite execution. The reviewed PR #170 bounded approval remains exact-head only; it does not transfer to PR #171 or PR #172. PR #122 historical failures remain uncleared.

## Exact next remediation

Create a fresh successor only in a later cycle. Verify the exact historical object directly:

1. run `git rev-parse 7ed090e40f0c3afd0246f72adfc92556e2c6ba39` and compare it to the required SHA;
2. inspect `FETCH_HEAD` only inside the branch that actually performs a fetch;
3. retain exact ordered parents, pinned payload tree, source-blob closure and `evidence_reuse:NONE`;
4. require successful exact-head carrier receipt and the full 815-test suite before independent Safety/Metrology review.

The single recovery allowance is exhausted for this cycle; no unchanged retry is permitted.

## Gate truth at close

- Integration carrier: `FAILED`
- Successful carrier receipts: `0`
- Independent carrier Safety/Metrology reviews: correctly deferred
- PR #170 operations-ref closure: prior bounded exact-head approval preserved
- Receipt authority: `NON_AUTHENTICATING`
- Run/baseline authority: `NONE`
- Authenticated source bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`
- Scientific, institutional, production and physical certification: not granted
- main: untouched
