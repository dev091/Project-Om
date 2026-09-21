# Cycle 268 — PR #231 workbench recovery failed closed

## Scope and provenance

- Task: `P1-W01-recovery-2`
- Actual specialist runtime: `/root/cycle268_pr2_workbench_recovery` (`ai_for_science::computational_scientist`)
- PR2 base: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`, tree `86fb08597d4aa22a8e6852ae58d944cfcb9dc46a`
- Draft PR: [#231](https://github.com/dev091/Project-Om/pull/231)
- Frozen recovery head: `9f13c24bd9e522013bc166919654b655c70cfca2`, tree `c3173f6d1438f7e53d4dcf4e6e945995ce9844d2`
- PR #230 was not edited or rerun.

## Bounded implementation

The candidate added repository-derived fixed allocation identity, verifier-minted `RepositoryAuthority`, a non-empty manifest-owned dependency/module closure checked against observed interpreter artifacts, and an operations-backed reservation/current-ledger/history chain. Exact regressions cover external allocation self-authentication, empty dependency closure, forged `verified=True`, and sibling runs sharing one parent and validation set. Existing protected-reference, timeout/output, per-case non-regression, one-percent, cache isolation, identity, checksum, and failure-retention controls remain.

Changed source paths:

- `.github/workflows/cycle268-workbench-evidence.yml`
- `examples/run_protected_evaluation.py`
- `examples/run_workbench.py`
- `research/operations/evaluation-authority.json`
- `research/operations/evaluation-case-allocation-v2.json`
- `src/council/protected_evaluation.py`
- `src/council/repository_trust.py`
- `src/council/workbench.py`
- `tests/test_protected_evaluation.py`
- `tests/test_repository_trust.py`
- `tests/test_workbench.py`
- `tests/test_workbench_cli.py`
- `validation/phase1-integration-plan.md`

## Evidence and result

Local development evidence on the implementation checkout was focused `17/17` twice and full `151/151`; that evidence is not treated as immutable CI acceptance.

Initial [run 35550712584](https://github.com/dev091/Project-Om/actions/runs/35550712584), job `106184817599`, failed before tests because `actions/checkout` rejected an operations path outside the workspace. The failure is retained separately.

The single recovery [run 35551005417](https://github.com/dev091/Project-Om/actions/runs/35551005417), job `106185624471`, checked out exact source and operations heads cleanly but failed closed:

- focused run 1: `17` tests, `11` errors;
- focused run 2: `17` tests, `11` errors;
- full suite: `151` tests, `14` errors;
- root cause: the recovery workflow bytes changed without rebinding their digest in `evaluation-authority.json`, so the repository authority file correctly rejected itself;
- the shell pipelines lacked `pipefail`, so the focused/full workflow steps appeared green despite their raw logs being failed;
- production then rejected the source checkout as unclean because the operations checkout was nested inside it;
- the current pointer also remained bound to the initial source revision, so it could not authorize the recovery head;
- artifact count: `0`; upload was correctly skipped.

No independent review started. The draft head is frozen and **REJECTED / FAILED CLOSED**, not accepted.

## Next remediation

A fresh PR2-based successor must:

1. place source and operations as sibling checkouts under the GitHub workspace;
2. rebind the final workflow bytes in repository authority;
3. bind the current ledger pointer to the exact successor source revision;
4. enable `pipefail` so test failures stop the workflow;
5. republish canonical authority → pointer → readiness records before dispatch under a new cycle identity.

Cycle 267 rejection and both Cycle 268 failures remain preserved. Phase 1 remains `IN_PROGRESS`.
