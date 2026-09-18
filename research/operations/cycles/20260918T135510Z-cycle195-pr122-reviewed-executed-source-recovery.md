# Cycle 195 — PR #122 reviewed executed-source recovery

- Cycle ID: `20260918T135510Z-cycle195-pr122-reviewed-executed-source-recovery`
- Operations parent: `dcd0d68804753e32ea4dc0c970ca008a17f3c971`
- Candidate publication: `2026-09-18T13:41:15Z`
- Overall verdict: `PASS_BOUNDED_REVIEWED_CANDIDATE`
- Authentication class: `NON_AUTHENTICATING`
- Phase 1: `IN_PROGRESS`

## Preflight and ownership

The lead assistant reread the current six-month plan, Phase 1 status, council definition, Research Council skill and operations contract from `main`; Cycle 194 from `om-research-operations`; `AGENTS.md` and the workbench skill from the current PR #2 head; and the integration plan from the current PR #3 head. Exact authority at dispatch was:

- `main`: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- operations: `dcd0d68804753e32ea4dc0c970ca008a17f3c971`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`
- exact base PR #107: `9cb4dea3985ecfee3a735082e347bd5c6c170f06`
- rejected Cycle 194 PR #120: `e3320b0983224d5fa7713de07114ed91ce35aebd`
- rejected Cycle 194 PR #121: `80eb0812865186f067d65b6737604e9329a01b9c`

PRs #1–#3 remained open drafts with no submitted reviews. The operations branch was identical to the Cycle 194 checkpoint before publication. PR #121 remained frozen; no newer candidate or competing writer existed. Previous failures stayed rejected.

## Actual specialist executions

1. `scientific_computing::computational_scientist`
   - Runtime: `/root/cycle195_selfhash_recovery`
   - Task: `P1-CI-R21`
   - Scope: one fresh direct PR #107 successor applying the independently verified self digest while preserving the three-file Cycle 194 scope.
   - Result: published frozen draft PR #122 and inspected exact-head CI/artifacts; did not self-accept.
2. `safety_ethics_governance::skeptic_red_team`
   - Runtime: `/root/cycle195_safety_review`
   - Task: `P1-CI-R22`
   - Scope: independent read-only challenge of the exact head against declared Cycle 193/194 benign regression cases.
   - First execution: platform content filter error, no verdict.
   - Single narrowed retry: `PASS_BOUNDED_DECLARED_REGRESSION_CONTRACT`.
3. `metrology_verification::reproducibility_reviewer`
   - Runtime: `/root/cycle195_metrology_review`
   - Task: `P1-CI-R23`
   - Scope: independent read-only lineage, identity, artifact, deterministic-replay and failure-preservation audit.
   - Verdict: `PASS_BOUNDED_REPRODUCIBILITY`.

Safety and Metrology reviewed the same immutable published head independently and did not share conclusions before completion.

## Frozen PR #122 candidate

- URL: https://github.com/dev091/Project-Om/pull/122
- branch: `feature/phase1-executed-source-provenance-cycle195`
- head: `75d1caba89e907d8750914535a0ac458503d2269`
- tree: `89919990b20d6e9b3e9bd0a9bc3e201b67541f52`
- exact sole parent: PR #107 `9cb4dea3985ecfee3a735082e347bd5c6c170f06`
- compare: one commit ahead, zero behind
- tree scope: 640 parent blobs unchanged, zero removed/modified, exactly three mode-`100644` additions, `+2600/-0`

Added Git blobs:

- workflow: `ceed965608b47a0b7b731bbb363d57a70ef12861`
- tests: `305f939724a32b9c2d96eec650e6c5faf33990ea`
- verifier: `4b618d211ffbd8f68754d3e5b740890725ba9837`

The workflow and tests are byte-identical to rejected PR #121. The 65,581-byte verifier differs from PR #121 only in the embedded self-hash line:

- raw SHA-256: `29664553ed8c174078b56b0619fe088f0d722df5f010f8296bb596c93e61b127`
- normalized SHA-256: `39997ffc83bf0f28d27df0c04bb0918639c23eb84b6e65ff89a5418c95301711`

Independent normalization found exactly one self-hash field and reproduced the embedded normalized digest. No policy or test relaxation occurred.

## Exact-head CI and artifact evidence

Dedicated run https://github.com/dev091/Project-Om/actions/runs/35351676012, job `105621051207`, was a real nonempty success; every reported step passed:

- focused suite: `37/37 ×2` in `11.174s` and `10.822s`
- strict `OK`; zero skips/errors
- exact verifier launched twice and returned `PASS_BOUNDED_ADDITIVE_SIDECAR_ONLY`
- two receipts byte-identical at SHA-256 `e4e4cc492fe87e21675191e1b421450e3be8ee63551981e4089ebdd866acc7e7`
- exact-head tar SHA-256: `80171601aba8549448b55b5728015d68e8b608952695439bc72cc8049bfab8e3`
- artifact ID: `10548639784`
- artifact bytes: `22,505,860`
- artifact ZIP SHA-256: `f247e8e947f501a79646e8fccf4d997716a77a3b6e13f161bc6ca5f4c06f646f`
- artifact created: `2026-09-18T13:42:06Z`

Inherited run https://github.com/dev091/Project-Om/actions/runs/35351675927, job `105621051077`, also passed every reported step:

- Unicode: `27/27 ×2` in `0.060s` and `0.085s`
- full discovery: `721/721 ×2` in `42.194s` and `41.424s`
- strict `OK`; zero skips/errors
- artifact ID: `10550240460`
- artifact bytes: `33,639`
- artifact ZIP SHA-256: `d2797a2d02764bab2c82860a032d6c466cf4844b12ccd216e8945077decae21c`
- artifact created: `2026-09-18T13:43:16Z`

Historical closure runs `35351675921` and `35351675905` remained red on their unchanged direct-parent assertion (`BRAHMA_NONAUTHENTICATING_METADATA_MUST_DIRECTLY_PARENT_REJECTED_PR105`). They were not bypassed or relabelled.

## Safety review

The scoped retry replayed only existing benign repository regressions against the exact artifact. Under Python 3.12.14, `-I -S -B`, exact trusted bootstrap and seeds `23`/`424242`, it reproduced `37/37` in `5.291s` and `5.735s`. Declared no-file, custom-loader, restore-after-load source mismatch, alias/deep-flow/recursion/cycle and fail-closed boundary cases passed.

The receipt recorded `trusted_bootstrap_post_run_match=true`, with source/startup baselines identical before and after execution. Every acceptance and authority flag stayed false: external source authentication, evidence promotion, Vishnu, Mahesh physical authorization and Phase 1 completion.

Safety's pass is limited to the declared regression contract. It is not exhaustive security, supply-chain or scientific certification.

## Metrology review

Metrology independently verified the commit parent/tree and recursively compared 640 parent blobs to 643 candidate blobs. It downloaded and rehashed both workflow artifacts and reproduced all identities above.

The provenance receipt binds:

- 30 loaded runtime objects
- 116 pure-Python modules / 2,531,212 bytes
- 43 frozen/builtin modules
- 2 inert namespaces
- all 1,807 Python files in the CPython 3.12.14 source archive
- canonical `SourceFileLoader` for all 116 source modules: 98 CPython archive, 16 locked PyYAML, one candidate policy and one trusted bootstrap

Fresh exact-runtime replay from a different checkout root and independent seeds `31013`/`99173` passed `37/37 ×2` in `5.348s` and `5.462s`, with no skips. The first timing wrapper attempt exited `127` before tests; one diagnosed shell-timing retry passed and both states are retained. A separate alternate-pycache replay passed but did not enter the exact-runtime branch, so it was excluded from acceptance evidence.

No validation reuse/leakage or source/runtime/dependency identity collision was reproduced. Residual uncertainty: the deterministic receipt schema lacks a unique run ID/hash seed, so separate execution identity relies on exact GitHub job logs and artifact association. The artifact contains only the sidecar files, so a full local git-dependent `verify()` replay was unavailable; CI's two clean verifier processes plus independent GitHub tree/blob/API checks cover that bounded gap.

## Failure preservation

- PR #120 remains open/draft at `e3320b0983224d5fa7713de07114ed91ce35aebd`; dedicated run `35349796173` failed before tests on unset `AUDIT_DIR`.
- PR #121 remains open/draft at `80eb0812865186f067d65b6737604e9329a01b9c`; dedicated run `35350063645` executed 37 tests and failed `36/37` with `POLICY_SELF_EDIT_MISMATCH`.

Neither rejected branch was rewritten, rerun unchanged or promoted.

## Decision and next task

PR #122 passes the bounded declared Safety regression contract and independent software reproducibility review on its frozen head. It remains a draft, is not auto-merged, and is not a scientific/source-authentication or Phase 1 acceptance decision. The historical closure workflows remain intentionally red, so this checkpoint does not claim general integration acceptance or merge readiness.

The next ready task is a fresh integration-boundary assessment of PR #122 against PR #107/PR #106: confirm whether the reviewed sidecar can be incorporated without weakening historical direct-parent assertions, and explicitly define the merge/stack policy. Separately, the scientific critical path still requires publisher-authenticated source bodies; no sidecar software result can substitute for that evidence.

Falsify this bounded pass if the PR head/tree/artifact/hash moves, any parent blob changes, an accepted test is omitted or skipped, receipts diverge, a pre/post source baseline changes, or any gate flag is promoted.

Unchanged gates:

- publisher-authenticated scientific source bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`

`main`, PR #107, the trust loader, permissions, deployments and physical authorization remained untouched.
