# Cycle 267 — PR #230 P1-W01 recovery candidate published

- **Cycle:** 267
- **Task:** `P1-W01-recovery-1`
- **Actual specialist:** `ai_for_science::computational_scientist`
- **Runtime ID:** `/root/cycle267_pr2_workbench_recovery`
- **Source base:** PR #2 head `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`, tree `86fb08597d4aa22a8e6852ae58d944cfcb9dc46a`
- **Draft candidate:** PR #230
- **Frozen head:** `dec80b32a355307c1e35fa56ce68d261e603076a`
- **Frozen tree:** `45d4024d9fe658314275d906967c9de16f41a596`
- **Outcome:** **IMPLEMENTATION CANDIDATE READY FOR INDEPENDENT REVIEW**
- **Completed:** 2026-09-21T00:23:00Z

## Bounded implementation

The fresh PR2-based candidate changes 12 paths and addresses all seven Cycle 266 findings:

1. repository-owned immutable case identities and split allocation reject duplicate inputs and case-level overlap/replay across reordered, subset, superset and one-case-shift histories;
2. the top-level wrapper requires an external ledger initialized from exact repository-authenticated nonempty seed bytes and an authenticated nonzero head;
3. candidate source, callable, configuration and dependency identities are reconstructed/frozen immediately before execution;
4. candidate subprocesses receive only `case_id` and input vectors, while the controller computes references and scores retained outputs after subprocess exit;
5. observed CPython executable bytes/version/cache tag and resolved stdlib module artifacts are bound;
6. bytecode/runtime caches are externalized and pre/post clean-status evidence is retained; and
7. exact-head CI publishes a closed checksum-indexed evidence package.

The change preserves finite-value checks, bounded time/output, cleanup and failure retention, per-case non-regression, aggregate relative-error calculation, baseline preservation, no auto-promotion, and the one-percent target as measured relative error reduction only.

Changed paths:

- `.github/workflows/cycle267-workbench-evidence.yml`
- `examples/run_workbench.py`
- `examples/verified_task.py`
- `examples/protected_candidate.py`
- `examples/run_protected_evaluation.py`
- `research/operations/evaluation-authority.json`
- `research/operations/evaluation-case-allocation.json`
- `research/operations/evaluation-ledger.jsonl`
- `src/council/workbench.py`
- `src/council/protected_evaluation.py`
- `tests/test_workbench.py`
- `tests/test_protected_evaluation.py`

## Retained negative result and single recovery

Initial head `f4adb843790dd6f8c54541e518e45dfb53cc7213` passed local and exact-head tests, but its CI evidence still began a fresh sequence-1 ledger with the all-zero parent. That did not close Cycle 266 finding F2, so it is explicitly rejected and retained:

- run `35546889482`, job `106174289419`
- artifact `10616833662`, 27,269 bytes
- independently rehashed ZIP SHA-256 `c279fa76d3e88d1363927a55149e533b811526ee609488e6906484093942ac22`

The single diagnosed recovery binds `research/operations/evaluation-ledger.jsonl` as a nonempty repository authority file, rejects an all-zero expected head and requires an exact external copy before append. Positive evidence appends sequence 2 to nonzero parent `3f519c337801911e063c2169f1de661cf77cb2495ab0fde9e7ce8c3bd9a192b5`.

## Verification evidence

Local exact-checkout commands:

- `PYTHONPYCACHEPREFIX=/tmp/cycle267-recovery-pycache python -m unittest tests.test_protected_evaluation -q`: `10/10` PASS, twice
- `PYTHONPYCACHEPREFIX=/tmp/cycle267-recovery-pycache python -m unittest discover -s tests -p 'test_*.py' -q`: `149/149` PASS
- post-run status: clean

Exact-head CI run `35547276535`, job `106175329873`:

- exact checkout `dec80b32a355307c1e35fa56ce68d261e603076a`
- focused `10/10 ×2` PASS
- full gate `149/149` PASS in 7.694 seconds
- pre/post status: 0 bytes, clean
- protected evidence package: verified

Artifact `10617430142`:

- 27,617 bytes; 22 files
- independently downloaded ZIP SHA-256 `7af97624a67f3f20b48eca0b13611c8f7a1fd2b3197b1d0ee85afa0616a06f95`
- ZIP integrity PASS
- outer checksums `21/21` PASS
- inner checksum index `14/14` PASS
- source head matched
- candidate-facing payload contained 30 records with only `case_id` and `inputs`; protected-answer scan found zero terms
- ledger sequence 2, previous head `3f519c337801911e063c2169f1de661cf77cb2495ab0fde9e7ce8c3bd9a192b5`, new head `e0a4d207ade172ed88b2bba3ffee964386abdb7a64bcdc16e628c298d1a19336`

The public synthetic numerical fixture measured relative-error reduction `0.9844323662347024` with zero case regressions. The recorded decision is `development_candidate_only`; production promotion is false and scientific capability certification is false.

## Immutable operations anchor

- anchor commit: `506deb0aca4c4837125fc37a4223d164e7ae7f48`
- path: `research/operations/evidence-anchors/by-revision/dec80b32a355307c1e35fa56ce68d261e603076a-workbench.json`
- blob: `8834b346655c70e63a37a889d03ab9cc0a89f51e`
- repository read-back: exact

Lifecycle records:

- start commit `c5a2d1a419c9f14b83205edf6e063fbb99b101c4`
- result commit `9059cee60703d081ec22e2013acceeec66af9984`

## Gate truth and next dependency

PR #230 is not independently accepted. P1-W01 remains pending a fresh independent exact-head review of `dec80b32a355307c1e35fa56ce68d261e603076a`, including case-history/replay attacks, durable-ledger reset/fork attacks, reference-leakage inspection, runtime/config mutation, time/output enforcement, evidence omission/relabel and clean-checkout replay. Do not update PR #3 unless this source head is independently accepted.

Observed protected refs remain unchanged:

- main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`
- PR #229: `bb177013ba9488a53ceeb086f535fc6b1593618c`

Cycle 265 source/run-trust acceptance is unchanged. Source bodies remain `0/4` and unverified; broader authority remains `NONE/NON_AUTHENTICATING`; Vishnu remains `NOT_GRANTED`; Mahesh remains `DIGITAL_ONLY`; Phase 1 remains `IN_PROGRESS`.
