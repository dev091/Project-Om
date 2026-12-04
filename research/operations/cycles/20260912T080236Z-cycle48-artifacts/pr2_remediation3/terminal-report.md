# Cycle 48 PR #2 workbench evidence-package remediation 3

## Lifecycle and immutable source

- Durable run: `20260912T080236Z-pr2-remediation-3`
- Durable lifecycle start: `2026-09-12T08:02:36Z`
- Exclusive source-head check: `2026-09-12T08:25:57.694478777Z`
- Evidence finalized: `2026-09-12T08:39:55.036546275Z`
- Authorized parent: `620f0ae85f300702da2717efdfebe6fcfb7713f4`; tree `d82a495151da692f7f8b10ed0fac267bb60cf3f1`
- Published commit: `dbe204a81e294fb41a68ef8295350970e5a34e38`; tree `5851c2ccdc80253f58dae011f5c6f1296bb14c83`
- Parent verified after publication: exactly `620f0ae85f300702da2717efdfebe6fcfb7713f4`
- Existing PR #2 branch advanced without force; main remained `9a6265a503dcaf2e56298927355859e9e8aa6b9c`.
- Operations start commit `97f5e9df774b8b387e4b3aeda17304718fd1da9d`, state blob `1a1ddb1cba0908e4e350611f79c57f1bdb6a59d1`, and start receipt `2d67792cc3ca9b6590fa2a422bbc9ca0865eebcd` were treated as immutable and not modified.

## Reproductions and recovery

- `CON-WB-C48-001` reproduced: the preserved failed CLI report declares seven artifacts but only three are present. Missing: `compile.json`, `compile.log`, `improvement-tests.json`, `numerical-example.json`. The original direct-script `ModuleNotFoundError` remains unchanged and retained.
- `CON-WB-C48-002` reproduced: the preserved successful package has neither `evaluation.json` nor any ledger JSONL bytes even though stdout prints ledger head `b73a454b324e1e86b11dc7f9af8b2796d1b5e16e82411a0b1cff2f64c8162e41`.
- First new regression test failed before implementation with `TypeError: WorkTask.__init__() got an unexpected keyword argument 'artifact_paths'`; its original output is retained.
- Recovery creates a hidden same-filesystem staging directory, retains task failures as evidence, validates the complete package, atomically renames it into the requested final path, and refuses existing paths or colliding artifact names.
- Successful tasks must supply every declared nested artifact. A missing declared output changes the task to `artifact_missing`; omissions, hash mismatches, rewrites, traversal/collision attempts, missing receipts/logs/checkpoints, and source changes are covered by regression tests.
- The successful numerical package now retains 11/11 manifest entries: checkpoint; three receipts; three logs; full evaluation; durable ledger; exact ledger entry; and ledger-head receipt. All are SHA-256/size bound and reverified.
- The recovered ledger-entry file is byte-identical to the single append-only ledger row. Its payload equals the full evaluation object and its entry hash equals the separately retained head.
- One immutable run ID is shared by workbench report, evaluation, ledger payload, and ledger-head receipt. The evaluation additionally binds candidate identities, development/validation digests, source revision, authority ID, authority-manifest path/blob/SHA-256, and policy SHA-256.

## Changed paths

- `examples/run_workbench.py`
- `examples/self_improvement_cycle.py`
- `research/operations/evaluation-authority.json`
- `skills/workbench/SKILL.md`
- `src/council/repository_trust.py`
- `src/council/self_improvement.py`
- `src/council/workbench.py`
- `tests/test_self_improvement.py`
- `tests/test_workbench.py`

The nine published Git blobs matched the locally tested UTF-8 files at publication.

## Verification

- Pre-authority focused suite: 85/85 PASS after the implementation correction.
- Affected exact-content suite on local commit: 92/92 PASS.
- Full local suite: 138/138 PASS in 3.892 seconds.
- Recovered CLI: PASS; all three bounded tasks succeeded; workbench report verification PASS; 11/11 manifest artifacts present and hashed.
- Public development workload unchanged in semantics: 168 prediction calls; relative-error reduction `0.9844323662347033` against the configured `0.01` threshold; 30 validation wins, zero regressions; decision `development_candidate_only`.
- Exact-head GitHub Actions run `34683742212`, job `103526942000`: completed `success`; compile step PASS and 138/138 tests PASS in 4.344 seconds.
- CI checkout used generated merge `2b0867328adf0298912d259ba6358f769b0a0cec`, recorded as exact PR head `dbe204a81e294fb41a68ef8295350970e5a34e38` merged into exact main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`.

## Dissent, unknowns, and falsifiers

- The published commit is unsigned. GitHub Git data nevertheless binds its exact parent and tree; independent review is still required.
- Atomic publication relies on same-filesystem POSIX rename and a cooperative exclusive lock. This is crash-consistent package publication, not a hostile-process security boundary or an untrusted-code sandbox.
- The exact historical missing bytes cannot be recreated retroactively; the old failure and incomplete package remain immutable negative evidence. The change prevents and tests future recurrence.
- The numerical fixture is public and remains development-only. It is not a protected/blinded scientific reference, capability certification, model-weight improvement, or production promotion.
- No independent specialist model was invoked in this scoped implementation. CI is independent execution evidence, not independent scientific review.
- Local test execution modified tracked bytecode cache files in the disposable checkout; none was published. The review commit contains exactly the nine paths listed above.
- Falsifiers: a failed three-task run loses any of its seven direct artifacts; a successful declared artifact is absent or unverified; the final path becomes visible before completion; an old package can be overwritten; ledger-entry bytes differ from the appended ledger row; evaluation, run, candidate, workload, authority, or ledger-head identities diverge; protected-reference separation, 1% relative-error semantics, per-case veto, failed-candidate retention, champion behavior, or time/output bounds regress; or exact-head CI stops passing.

No PR other than PR #2 was modified; no merge, deployment, contact, payment, credential/permission/billing change, or physical-system action occurred.
