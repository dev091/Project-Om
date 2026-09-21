# Cycle 277 — PR #3 authority publication recovery, retained-workflow contradiction

- Cycle: `20260921T103857Z-cycle277-pr3-retained-workflow-contradiction-failed-closed`
- Lifecycle: `FAILED_CLOSED`
- Started: `2026-09-21T10:08:00Z`
- Closed: `2026-09-21T10:38:57Z`
- Actual specialist runtime: `/root/cycle277_integration_recovery`
- Team / role: `software_engineering::integration_engineer`
- Independent review: not started
- Promotion or merge: not performed

## Frozen inputs and ownership

Before editing, the specialist re-fetched the branch and operations records, read the required plan/status/council/operations/skill files and confirmed no later cycle or concurrent owner.

- prior PR #3 head: `83472ddf4f817f927dac3c0e109b377a371ec7d6`
- prior PR #3 tree: `8325b21cf537675f6f175ecf0f4bb544ac7b4c83`
- accepted trust input, PR #229: `bb177013ba9488a53ceeb086f535fc6b1593618c`
- accepted workbench input, PR #235: `a760e8bcfea06c56db2925655dfc29d2bffa04f1`
- starting operations head: `ebe6c54b7f1f3eecf2c23b267fb01710edc8f18d`
- Cycle 276 checkpoint: `research/operations/cycles/20260921T095743Z-cycle276-pr3-cache-snapshot-failed-closed.md`

## Published candidate

The existing PR #3 branch was advanced non-forced to:

- source commit: `d2e27964626d1a961501f20867be555566c3f688`
- source tree: `c5d5de302b32a947c4993a4e7b1ad29fd420a434`
- PR: https://github.com/dev091/Project-Om/pull/3

Changed paths:

1. `.github/workflows/cycle277-reviewed-integration-evidence.yml`
2. `research/operations/evaluation-authority.json`
3. `src/council/workbench.py`
4. `tests/test_cycle255_workflow_identity.py`
5. `tests/test_phase1_parallel_combined.py`
6. `validation/phase1-integration-plan.md`
7. `validation/phase1-integration-source-map.json`

The repository-derived publisher now requires a manifest pointer `path`, includes the authority manifest itself in `required_files`, and binds it plus every manifest-listed file by exact path, Git blob, SHA-256 and byte count. Deterministic regressions reject a missing manifest path and a missing manifest-self entry. Three retained integration pins were recomputed from current Git objects, not guessed literals:

- manifest blob: `c4f8ed518e20dbffe0e29264bcd9da1b9e1911d5`
- workbench blob: `45a9822d5dd84da606d96a12c529b7107919bc60`
- workbench-test blob: `bfe5d995eb7b4f59883ac50b3f80b2a0a89f297e`

## Canonical operations publication

Publication occurred before dispatch and all three canonical records were read back byte-for-byte.

- authority path: `research/operations/authorities/20260921T102943Z-cycle277-pr3-d2e27964626d.json`
- authority commit: `f6f46049653de13d878d71abc02a3658f4e88f53`
- authority blob: `67fa06f8444ac3e6fa0bfab7e09a56edc9372d32`
- authority SHA-256: `7718fff10c48e461009acbea279f07dc8e49c72c855b080b640d774006c22fde`
- authority bytes: `8188`
- required-files closure: `37/37` identities
- index path: `research/operations/authority-index/d2e27964626d1a961501f20867be555566c3f688.json`
- index commit: `34bd34158af9c32090912cdf42c07b58d1ba1de6`
- index blob: `dbbf666afed1c0d88a3c934721f9fde875eae230`
- readiness path: `research/operations/readiness/by-revision/d2e27964626d1a961501f20867be555566c3f688.json`
- readiness commit: `636355a20e04de795f311c9d054ff7b012423ad9`
- readiness blob: `8d5241c2867ce2075b1c276038f3dd1b451b162f`

## Local execution

- publisher and retained-pin tests: `12/12` pass
- retained cache/contract tests: `6/6` pass
- local discovery: `319` tests, `308` pass, `3` remote-only skips, `8` errors; every error was the expected absence of the authenticated `refs/remotes/origin/om-research-operations` ref in the reconstructed local repository, with no assertion failures
- checkout clean after execution

## Remote execution and immutable evidence

Normal CI was green:

- run: https://github.com/dev091/Project-Om/actions/runs/35589162282
- job: `106299375048`
- exact checkout: `d2e27964626d1a961501f20867be555566c3f688`
- full discovery: `319/319` pass, `3` intended authenticated-remote skips

The Cycle 277 exact-head gate was also green:

- run: https://github.com/dev091/Project-Om/actions/runs/35589162242
- job: `106299695782`
- trust: `34/34`
- workbench: `111/111`, with `3` intended skips
- PNA/evidence/water: `78/78`
- parallel/integration: `23/23`
- full discovery: `319/319`, with `3` intended skips
- clean pre/post status: pass
- golden water SHA-256 on both copies: `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`
- artifact: `10633777791`, `19044` bytes
- independently downloaded artifact SHA-256: `0126441ca3359cea4eaf7d49d9b05625b1584a3f2a582bb0579e90937e5c1160`
- inner checksums: `13/13`
- artifact source head/tree and empty status files matched the published candidate

## Contradictory retained execution

A retained Cycle 276 workflow ran independently on the same exact source head and exposed a substantive unresolved nondeterminism:

- run: https://github.com/dev091/Project-Om/actions/runs/35589162230
- job: `106300019023`
- exact source head: `d2e27964626d1a961501f20867be555566c3f688`
- trust: `34/34`
- workbench: `110/111`, `1` error, `3` skips
- failing test: `test_cycle250_diagnostic_transcript_index_changes_after_full_rebinding_deletion`
- failure: `RuntimeError: workbench package failed internal verification`
- failing artifact: `10633533530`, `7523` bytes
- independently downloaded artifact SHA-256: `fab39ba4a73499a14ce83a62a8f2ef0f3520fa40b3e02e84dbcf9af958c25676`
- retained artifact checksums: `8/8`
- clean pre/post status: pass

The Cycle 276 and Cycle 277 workflows use the same commands and isolated per-run cache structure; their relevant difference is only the cycle-specific temporary path prefix. Retained Cycle 274 and Cycle 275 workflows passed on this head. Therefore successful runs cannot be selected to hide the contradictory package-verification failure. The failure is substantive, not diagnosed as a transient service error, so it was not rerun.

## Gate truth and next remediation

PR #3 remains `NOT_REVIEW_READY`. No independent review may start from this cycle. Accepted PR #229 and PR #235 inputs remain unchanged, and the successful Cycle 277 artifact is retained as useful non-accepting evidence.

Next recovery must instrument or otherwise preserve the exact internal package-verifier mismatch class for the deterministic topology-race test, reproduce the same-head divergent result under controlled cache-prefix and scheduling conditions, and add a regression that makes the package bytes and verifier outcome invariant without weakening any verification clause. A fresh exact source head, fresh canonical authority/index/readiness chain and one exact-head full gate are required afterward.

Phase 1 remains `IN_PROGRESS`; source bodies remain `0/4` verified, Vishnu remains `NOT_GRANTED`, and Mahesh remains `DIGITAL_ONLY`.
