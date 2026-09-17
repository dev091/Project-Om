# Cycle 160 — PR #91 workbench recovery implemented, Metrology rejected

- Observation completed: 2026-09-17T05:39:53Z.
- Scope: separately versioned workbench recovery, exact-head CI, independent review and read-only PR #90 failure diagnosis.
- Main remained `9a6265a503dcaf2e56298927355859e9e8aa6b9c`; Phase 1 remains `IN_PROGRESS`.
- Source operations checkpoint: `a587f500bbea4fe0374b4c4e7f5e60f5aa435c23` (Cycle159).
- No merge, main change, permission/credential/billing/schedule change, deployment, external message or physical execution occurred.

## Actual specialist lifecycle

1. `/root/cycle160_pr2_workbench_recovery` — `scientific_computing::computational_scientist`; completed. It first created an inert pointer branch from raw PR #2, then continuity review found the already-reviewed PR #48 lineage. No commits or PR were made from the inert branch. The real candidate was built from exact PR #48.
2. `/root/cycle160_pr91_safety_review` — `safety_ethics_governance::skeptic_red_team`; failed before review because the platform content filter rejected the task. One rephrased bounded-software retry failed the same way. No tests, findings or Safety disposition were produced. No further retry was attempted.
3. `/root/cycle160_pr91_metrology_review` — `metrology_verification::reproducibility_reviewer`; first attempt failed due model capacity. One permitted retry completed read-only and returned `REJECT`.

Python processes and CI jobs are execution evidence, not independent agents.

## Continuity and ownership

Existing stacked workbench history was inspected rather than restarted: PR #37 `2049abf1cf7fed4fb0a1698eb2b1f88b63469407`, PR #38 `fbb2e4119f2efa069f09b877cea67347dc172697`, PR #41 `fa03b4d4492d91a3536e1efdfe7813b15781a8fb`, PR #44 `a3c336e2ec2e697d328631f193c582790eecfa49`, PR #46 `27abfeff7af256c45e72dec8f6d1e432662186ff`, and independently reviewed PR #48 `60e92f7e88773319335c8875dd365c355a317f9b`. PR #91 targets PR #48, preserving that history.

## Published candidate

- Draft PR: https://github.com/dev091/Project-Om/pull/91
- Branch: `phase1/workbench-recovery-cycle160`.
- Base PR #48: `60e92f7e88773319335c8875dd365c355a317f9b`, tree `6c18bea62c9a705c30e83941a88e7561227ed2ba`.
- Frozen head: `fea66de3bedf74352c2022ae8ba07b7658994c19`.
- Tree: `d0c180172b4e795ca59020efaebf9bb1ffeb8049`.
- Parent: `170a124d5a097e7277e157d9571a5181ef8aed87`.
- Base comparison: 4 commits ahead, 0 behind, merge base exact PR #48; 11 changed paths.
- State: draft, open, unmerged.

Changed-path blobs:

- `.github/workflows/pr2-workbench-recovery-ci.yml` `6dcdbd2afa26df174c7dc24ccc8596337fbb9ba4`
- `research/operations/evaluation-authority.json` `1939fa3bbf5933fc7ad2426343a2846fc51817cf`
- `research/operations/execution-source-authority.json` `c86067daa889ecbc48daf6e53140121abfb5d2ab`
- `src/council/execution_authority.py` `721dadfa3dd185b6eb1a805df366563031e7ed4a`
- `src/council/isolated_validation.py` `b741a7553bebe88e2a53d06f63a36678b3a1d8bd`
- `src/council/repository_trust.py` `8b4adaf06b6e10dd041ea7cc1d98a184709ab01e`
- `src/council/self_improvement.py` `6f837ca8fd87e202450275a6d9f38ec8f33c32e3`
- `tests/test_cycle160_workbench_recovery.py` `9abe8174dc2da2b9deacb063c11f5fc2c0b94c2e`
- `tests/test_institutional_workbench.py` `da0e12d4231144f4ffdf1bd6c31dfb72b3c33671`
- `validation/workbench-recovery-cycle160.json` `b36b858ada5a9d47f5ffe4137cafa84cced2d1f3`
- `validation/workbench-recovery-cycle160.md` `c24a97077681c28a00575dbe0e5454d53ef52ef4`

## Implementation intent

- Schema-4 execution authority derives recursive repository-local Python imports from exact committed AST bytes and requires manifest path-set equality.
- Execution authority now includes previously omitted `src/council/repository_trust.py` and package `__init__.py` bytes.
- Candidate workers start with `python -I -S` to disable caller/user startup hooks.
- Candidate proof binds mutable partial arguments/keywords, defaults/kwdefaults, closure cells and function attributes, with verification before callbacks and each repetition.
- Reviewed PR #48 process-separated answer withholding, nonzero Git-backed ledger continuation/CAS, validation-reuse rejection, per-case veto, champion preservation and no automatic promotion were retained.

## Implementation and CI evidence

Local prepublication affected suite: `55/55 ×2` under seeds 17 and 8675309; affected compileall PASS. Full exact-tree claims rely on CI.

Failed attempts retained:

1. Run `35184908762`, job `105084770047`, head `552b86b64bb34389b6bcdafb2572ac48e6618b8f`: exact source/compile passed; focused execution produced 62 passes and two setup errors because a retained fixture emitted schema 3 while the loader required schema 4.
2. Run `35185034070`, job `105085148451`, head `1c1ec2684d08d8ba3f9cfdf8cc2f7280a3dd9ce0`: focused `64/64` passed; full discovery produced four collection errors from missing `fastapi`/`yaml` in the new workflow. The workflow dependency install was corrected; application behavior was not weakened.
3. Intermediate head `170a124d5a097e7277e157d9571a5181ef8aed87`: run `35185205521`, job `105085682665`, compile PASS; focused `64/64`; full `150/150 ×2`; decoded log SHA-256 `4b821785f7d49534b4c60b41adbf385130f29c471bf4440d56ef60c27ecc3db4`.

Final exact-head run `35185382976`, job `105086219837`, authenticated `fea66de3…` / `d0c180…`: requirements install and compileall PASS; focused `64/64`; full discovery `150/150` at seed 17 and `150/150` at seed 8675309; zero failure/error/skip. Decoded log SHA-256 `f082afc9d9f31a49afc9fe4de4901ae754f8b4448c79b6293495e971ecda52b6`.

## Independent Metrology review

Metrology reconstructed all 167 blobs / 897,662 bytes and reproduced the exact Git tree `d0c180172b4e795ca59020efaebf9bb1ffeb8049`.

Positive bounded results:

- Normal static-import Cycle159 case: PASS.
- Mutable callable state: partial keywords, defaults, closure cells and function attributes changed authentication from true to false: PASS.
- Isolated reference protocol: a frame-walker received predictions `[2.0, 2.0]`, not the expected value `7.0`; bounded PASS.
- Durable ledger/CAS: nonzero sequence 1/head `2e6073e4…`; zero/stale/split/truncation/reuse rejected; two-checkout CAS admitted exactly one claimant: bounded PASS.
- Champion preservation/per-case veto: PASS.
- Time/output controls: bounded trusted-code PASS.
- Dossier identities and no removed/skipped/weakened tests: PASS.
- Focused `64/64 ×2`, full `150/150 ×2`, targeted matrix `10/10 ×2`.

### Blocking reproduction

`execution_authority._imports` rejects direct `__import__()` and direct `importlib.*()` calls but misses aliased dynamic imports such as:

`from importlib import import_module as load; load("examples.helper")`

A schema-4 manifest containing only the two entry roots was accepted; `examples/helper.py` remained unlisted. After benign helper mutation, `authenticate_execution_files()` still passed and execution printed `TAMPERED_UNLISTED_HELPER`.

- Reproduction log: 137 bytes.
- SHA-256: `93b14f0a8876df1cc210b8cf43e72a06119f4862e632d49458dd79480f27ba70`.
- Initial local harness omitted repository-root insertion and failed import; one corrected replay mirrored the worker and reproduced the bypass. The setup failure is retained.

This contradicts the candidate claims of complete repository-Python closure and comprehensive dynamic-import rejection. Overall independent Metrology disposition: `REJECT`.

## Safety review status

No independent Safety conclusion exists. Both the original task and its one rephrased retry were blocked by the platform content filter before tests. This is recorded as `FAILED_PLATFORM_FILTER`, not PASS, REJECT or review completion.

## Lead read-only PR #90 diagnosis

PR #90 remained at `7d10261c3afbd8c22076356703e4be79df2dd0fa`. One closure workflow passed, but full runs `35180756404` and `35180756382` failed the same repository pin check: modified `src/brahma/core.py` blob `9d478b68743b903d1b344391cba9837c17194d70` did not match the pinned expected blob `9df1ac78227bf8f8e27a54fd3f5f790a640cb603`. The branch was not modified or retried because it was separately owned.

## Gate state

- PR #91 implementation: `PUBLISHED_AND_CI_GREEN`.
- PR #91 independent Metrology: `REJECT`.
- PR #91 independent Safety: `FAILED_PLATFORM_FILTER`, unexecuted.
- P1-W01 remains `REJECTED`; the prior Cycle159 failure is not cleared.
- PR #90 remains draft with two current-head full-suite failures.
- PR #89 retains its prior bounded source-mapping review only.
- External publisher-authenticated source bodies remain `0/4`.
- Vishnu remains `REJECTED`; Mahesh remains `DIGITAL_ONLY`; Phase 1 remains `IN_PROGRESS`.
- No scientific/institutional capability, production promotion, deployment, model-weight change, physical execution or arbitrary matter-creation claim is authorized.

## Next ready remediation

`scientific_computing::computational_scientist` should create a separately versioned PR #91 successor on frozen head `fea66de3…`. It must track aliases and computed calls to dynamic import facilities comprehensively or conservatively bind every repository Python file reachable by the permitted execution protocol; retain the exact alias-import case as a regression; regenerate execution authority and dossier; run focused/full exact-head gates; then obtain fresh independent Safety and Metrology on the new frozen head. Do not amend or relabel PR #91 as accepted.

An unused branch `phase1/pr2-workbench-recovery-cycle160` points to raw PR #2 with no commits or PR. It is inert and not an accepted candidate or owner.
