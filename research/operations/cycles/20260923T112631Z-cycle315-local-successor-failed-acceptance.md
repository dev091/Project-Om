# Cycle 315 checkpoint — local successor failed acceptance

## Lifecycle and ownership

- Cycle: `315`
- UTC execution window: `2026-09-23T11:10:00Z`–`2026-09-23T11:26:31Z`
- Task: `P1-I01` current-main dispatcher/status recovery
- Actual specialist: `scientific_computing::computational_scientist`
- Runtime ID: `/root/cycle315_dispatcher_impl`
- Frozen source commit: `4d2ecdf1c56b1f2339628a033f2b38e4d6c3740f`
- Frozen source tree: `bd037f045aeb15a4f8eac90a6b9b1aeb5581000d`
- Operations provenance at start: `0f5792cc22fb34c7983f2be6ad4c96d5aa8e1e80`
- Local candidate diff SHA-256 (tracked binary diff only): `8a38ce1355f15fed0f1a4e54e4a036ed3375835fd6e9e45aca9e63af3972a325`
- Local worktree status entries: `67`
- Source branch/PR/workflow dispatch/merge/authority publication: `0`
- Retry against unchanged failed gate: `0`

The specialist built a local-only candidate intended to close the five Cycle 314
workflow bypasses, supply the sixteen canonical command modules, and add a typed,
fail-closed Phase 1 status validator. The specialist runtime ended without a final
manifest or full-gate report. The lead assistant treated that as incomplete rather
than accepted and executed the bounded acceptance regression on the exact local tree.

## Positive controls

- `scripts/validate_phase1_status.py`: `PASS`
- `scripts/validate_cycle293_dispatcher.py`: `PASS`
- The wrapper's control-contract, five workflow-bypass, and seven status-text attack
  tests passed.

These local positive controls do not certify the candidate.

## Failed acceptance evidence

Command:

`python -m unittest tests.test_cycle315_acceptance_regressions -v`

Top-level result: `5` tests, `4` failures, `1` error, exit `1`, elapsed
`186.979s`.

- Trust-focused canonical group: exit `1`; nested run reported `24` tests and
  `10` errors. The checkout lacks authenticated
  `refs/remotes/origin/om-research-operations`; authority loads fail with
  `git rev-parse --verify ...` exit `128`.
- Workbench-focused canonical group: internal bounded execution exceeded `180s`
  and raised `TimeoutExpired`.
- PNA/evidence/water canonical group: `81` tests, `3` failures and `12`
  errors. Imported water implementation expects new typed keys while the copied
  canonical benchmark and recorded output remain the current-main contract.
- Parallel-integration canonical group: `23` tests, `4` failures and `3`
  errors. Water bytes/pins are inconsistent and repository authority is not
  available from the candidate commit.
- Metrology mutation `review-bytes` was falsely accepted: replacing a review
  SHA-256 with sixty-four zeroes returned no validation error. The typed status
  validator checks digest shape but does not resolve and hash the immutable
  operations review body.

Because independent executable command closure is itself red, the full repository
suite was not rerun and no Safety/Metrology review was dispatched against an
unpublished target.

## Decision and next dependency

Verdict: `FAILED_ACCEPTANCE / LOCAL_ONLY / NOT_PUBLISHED / NOT_ACCEPTED`.

The candidate must not become a source branch or PR. A fresh successor must start
from current main, bring a complete authenticated operations object/ref graph into
the exact checkout, reconcile the water manifest/implementation/output as one
reviewed contract without repinning around a failure, enforce repository-backed
review-body digest verification, and make each canonical group finish inside its
bounded limit before the full locked gate.

Phase 1 remains `IN_PROGRESS`; verified source bodies remain `0/4`; Vishnu
remains `NOT_GRANTED`; Mahesh remains `DIGITAL_ONLY`.
