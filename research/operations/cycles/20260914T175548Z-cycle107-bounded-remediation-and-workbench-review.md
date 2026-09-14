# Cycle 107 — authority-path v4 bounded failure and PR #2 workbench rejection

Cycle ID: `20260914T175548Z`  
Status: **COMPLETE_WITH_PRESERVED_FAILURES**  
Phase 1: **IN_PROGRESS**

## Ownership and fixed inputs

The lead assistant re-read the required plan, Phase 1 status, 104-role council, council skill and operations contract; used the current `om-research-operations` checkpoint; and inspected the current PR #1/#2/#3 heads and reviews. Branch-specific `AGENTS.md`, workbench skill and integration plan identities remained fixed. No newer owner held either selected output path.

- main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- source operations head: `f89a2a4ea174765c3d5274bb2e7a4c75eeb9b721`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`, open/draft/unmerged, zero reviews
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`, open/draft/unmerged, zero reviews
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`, open/draft/unmerged, zero reviews

## Actual specialist execution

### 1. Scientific Computing — Computational Scientist

Runtime: `/root/cycle107_authority_path_v4_impl`  
Task: `phase1-authority-join-path-policy-v4-remediation-1`

The specialist locally closed `C106-SAF-001..003` on an exclusive v4 branch. Immutable source selection was bound after the source commit and wired into the actual authority boundary; superscript COM/LPT aliases were rejected.

- activation commit: `8d395d00ec59a1473b295674758b583f97650acb`
- matrix: **691/691 ×2 = 1,382 executions**
- retained candidate/Safety/new: **601/601, 81/81, 9/9**
- unsafe accepts / false rejects / untyped errors / FD growth / drift: **0/0/0/0/0**
- byte-identical receipt SHA-256: `c7571f7edfb133d0c83197c2d6b666005809abf2da3dd7eb190719c7cf6145b2`

The required repository gate did not complete: attempt 1 ran 39 tests then raised a missing-`fastapi` import error; the one diagnosed retry found the prior virtual-environment Python symlink unavailable and ran zero tests (exit 127). The retry ceiling was reached. Verdict: `BLOCKED_REPOSITORY_GATE_DEPENDENCY_ENVIRONMENT_NO_CANDIDATE`.

Failure evidence was published manifest-last at `781a179ecd5be3f47f3d3dde06de6aa9b6d2d70b`; **20/20** listed artifacts plus the identity index were exact-readback. No candidate manifest, draft PR, Safety/Metrology review or promotion was created.

### 2. AI for Science — Reproducibility Reviewer

Runtime: `/root/cycle107_pr2_workbench_review`  
Task: `phase1-workbench-independent-review-1`

The reviewer independently authenticated exact PR #2 head `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`, tree `86fb08597d4aa22a8e6852ae58d944cfcb9dc46a`, and **87/87** Git files.

- targeted suite: **98/98 PASS**
- full gate first attempt: **136/137**, missing `fastapi` preserved
- one requirements install and permitted retry: **139/139 PASS**
- exact workbench: **3/3 commands, 11/11 artifacts**
- distinct repeat meta-validation: **3/3 commands**

The numerical example is real bounded execution and reports relative error reduction `0.9844323662347033`, but only as `development_candidate_only`. It is not scientific or institutional capability certification.

Verdict: `REJECT_INSTITUTIONAL_ACCEPTANCE_BOUNDED_SOFTWARE_EVIDENCE_ONLY`. Two fresh output directories accepted the same validation digest `5a59b3e8311912f46983aca5e8a0247ca1f658c587e17b5bc6769ed13b8529d2`; both ledgers restarted at sequence 1 from the zero head. Public validation cases, answers, evaluator policy and candidate callbacks also share one importable process. Findings `C107-W01-001..004` cover durable history wiring, leakage resistance, institutional ledger provenance and combined-stream output-limit semantics.

Evidence head `0a95f7c705a15bbb1ef408263924afd70e0d66a1` was verified **5/5 payloads plus manifest = 6/6 exact-readback**; payload root `7a1620a3c646c08f990d511c36044fc920a695352f0bd100357592efd8fdf003`.

## Gate and ledger disposition

- Ledger: **204 completed, 86 failed, 13 queued, 0 running**
- Phase 1 remains **IN_PROGRESS**
- source bodies authenticated: **0/4**
- System Safety, Vishnu and contract freeze: **REJECTED/BLOCKED**
- Mahesh: **DIGITAL_ONLY**
- authority-path Metrology: **BLOCKED**
- gate promotions: **0**

Green software checks do not clear the rejected source-body, Safety, Vishnu, Mahesh, freeze or independent-review gates.

## Next ready work

1. Materialize and verify one immutable supported dependency environment, then run the required repository gate once on exact v4 activation checkout. Publish a v4 candidate only if it passes; then start fresh exact-head Safety.
2. Separately remediate PR #2 by consuming an authenticated continuing nonzero operations-backed ledger head, rejecting reused validation across fresh output directories, and isolating holdout/evaluator internals from candidate callbacks; then obtain independent replay.
