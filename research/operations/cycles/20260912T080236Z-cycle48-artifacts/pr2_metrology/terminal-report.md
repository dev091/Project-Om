# Cycle 48 PR #2 Metrology reproducibility review

## Lifecycle and decision

- Task: `phase1-workbench-remediation-review-1/metrology_verification::reproducibility_reviewer`
- Runtime: `/root/c48_pr2_metrology`
- Started: `2026-09-12T08:04:25.734Z`
- Finished: `2026-09-12T08:17:08.730555Z`
- Immutable PR #2: `620f0ae85f300702da2717efdfebe6fcfb7713f4`; tree `d82a495151da692f7f8b10ed0fac267bb60cf3f1`
- Operations start commit: `396e0945e78f274107854ac55a1112109e225b22`
- Decision: **`REJECT`**

Strict acceptance is rejected despite green software replays. The exact source tree,
both Cycle 47 packages, all controls, variants, affected/full tests, bounded execution,
and the development-only numerical result replay cleanly. The preserved implementation
package is not artifact-complete for metrology: the failed CLI package omits four files
declared by its own artifact manifest, and the successful numerical run omits both its
full `evaluation.json` and durable learning-ledger record. Those missing bytes prevent
authentication of the original per-case result and continuity from its published ledger
head. A fresh recomputation cannot retroactively repair the historical package.

## Authentication and replay

- Connected GitHub evidence pins open draft PR #2 to `620f0ae85f300702da2717efdfebe6fcfb7713f4` on main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`;
  the Git data object binds the head to tree `d82a495151da692f7f8b10ed0fac267bb60cf3f1` and is unsigned.
- Exact tree reconstruction: **87/87 blobs**, locally recomputed tree and commit IDs exact.
- Implementation artifact commit `48ee56499a4f8fb90204cdbb2ef66a5c1aefa7ba`: **14/14 published blobs match**.
- Accepted skeptic commit `262c4fbed1e3838bfb77ef993c08742c1bbd945a`: **6/6 published blobs match** and its own
  five-entry content manifest matches local SHA-256 values.
- Control matrix: **14/14 PASS in each of two fresh-process passes**.
- Cycle 47 variant groups: **6/6 PASS in each pass**.
- Exact-head affected suite: **84/84 PASS twice**; full suite: **130/130 PASS twice**.
- Associated GitHub Actions run `34680842768`, job `103519078983`: success, **130/130**;
  checkout log pins generated merge `4f4c1c82ddf2d70ffeec4557c5d8cb155ed84057`
  as `620f0ae85f300702da2717efdfebe6fcfb7713f4` into `9a6265a503dcaf2e56298927355859e9e8aa6b9c`.
- Initial failure remains genuine: report digest verifies and logs retain the direct-script
  `ModuleNotFoundError`; however missing declared receipts make that package incomplete:
  `compile.json, compile.log, improvement-tests.json, numerical-example.json`.

## Development-only 1% accounting

- Workload: public `y'=-k*y`, Euler-8 baseline, development-selected Euler-16/Heun-8;
  8 development + 30 validation cases, 2 repetitions, **168** callback evaluations.
- Metric: mean normalized absolute error. Baseline `0.0050788159733007616`;
  Heun-8 `7.9065147033685618e-05`.
- Relative reduction: `0.98443236623470332`
  (98.443237%), above the configured 1% target.
- Per-case validation: 30 wins, 0 regressions;
  paired sign-test p=9.31322574615e-10.
- Both replays are byte-identical at the evaluation-report level and remain
  `development_candidate_only`; no production promotion or scientific certification.
- Fresh ledger timestamps/heads differ as expected, while both chains validate and reject
  reused validation and wrong expected heads. The data are public and therefore not a
  protected/blinded holdout.

## Dissent, unknowns, and falsifiers

- Trust gap: historical failed CLI artifact completeness is 3/7 declared files; four are absent.
- Trust gap: the successful package preserves only the numerical stdout summary, not the full
  evaluation report or the ledger row whose head it prints. Original holdout/ledger continuity
  is therefore unauthenticated.
- Expected byte instability is confined to unittest timing text and new ledger timestamps/heads;
  semantic conformance outputs and evaluation reports are stable.
- No unsafe acceptance or ordinary valid-case false rejection was observed in executed controls.
- Falsifiers: any package supplies the exact missing historical blobs from the stated immutable
  commit; any exact-tree replay changes the metric/case outcome; any regression replaces the
  champion; any invalid source, incomplete current batch, reused validation, wrong ledger head,
  timeout, or descendant-hang case is accepted; or exact-head CI ceases to pass.

This is a bounded software/metrology reproducibility decision, not security, scientific,
model, institutional, or production certification. No protected reference was modified.
