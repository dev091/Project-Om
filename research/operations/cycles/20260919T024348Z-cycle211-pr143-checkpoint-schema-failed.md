# Cycle 211 — repository-derived ledger recovery execution failure

- Cycle ID: `20260919T024348Z-cycle211-pr143-checkpoint-schema-failed`
- Lifecycle state: `completed_failed`
- Overall verdict: `FAIL_BOUNDED_CHECKPOINT_SCHEMA_COMPATIBILITY`
- Review state: `NOT_STARTED_NO_SUCCESSFUL_RECEIPT`
- Scope: non-authenticating Phase 1 integration-mode evidence contract only
- Source repository: `dev091/Project-Om`
- Initial candidate: draft PR #142, head `7c26e5aca6b752bc0255779a2539a6a60c458dbc`
- Single recovery candidate: draft PR #143, head `cc5e29b184c2a56f16b87a71e582ebd59b12dc94`
- Recovery tree: `4a51f063ea1dd0a96f0d1715f64166d54f8d00d3`
- Sole parent / exact main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Recovery diff: 11 additive files, `+4357/-0`, one ahead / zero behind
- Authority: `NONE / NON_AUTHENTICATING`
- Successful receipts: `0`
- Merge readiness: `REJECTED`

## Continuity and preflight

This cycle continued from rejected Cycle 210 operations commit
`4e1e33c90234f5d1f6dd3581ae0bf0cc004a0175` and checkpoint blob
`efe5f0ed66ebdbd5e2bc138c39888a03347708da`. Cycle 210's Safety and
Metrology rejections remain rejected evidence.

The lead assistant reread the six-month plan, Phase 1 status, council
configuration, research-council skill and operations contract from current main;
`AGENTS.md` and the workbench skill from exact PR #2; the integration plan from
exact PR #3; and the Cycle 210 checkpoint from `om-research-operations`.
Live refs before delegation were:

- main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- PR #1 `934fc0194b014b65588191f61ec698ffe1d864d0`
- PR #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- PR #3 `d2800e79b6cea92058e587e860553d44f3442fcf`
- PR #141 `2c3f5171ed4bcbdb64d5e994dac2dbe3763980fb`
- operations `4e1e33c90234f5d1f6dd3581ae0bf0cc004a0175`

Those PRs remained open drafts with zero submitted reviews. Operations was
identical to the expected Cycle 210 checkpoint, so no concurrent owner existed
for the fresh Cycle 211 path set.

## P1-I40 — implementation and one recovery

- Team / role: `scientific_computing::computational_scientist`
- Runtime ID: `/root/cycle211_derived_ledger_snapshot_impl`
- Window: `2026-09-19T02:29:13Z–02:41:47Z`
- Lifecycle result: `failed_after_single_diagnosed_retry`
- Safety/Metrology dependency: not ready

The specialist implemented a bounded repository-derived first-parent checkpoint
enumerator, exact authored-record bijection, Cycle 210 terminal rejection,
nonregular/resource/unreachable-origin checks, and an isolated bounded `.git`
snapshot with stable identity and deterministic benign mutation regressions.
Prior attacks, manifests, runtime-closure checks and the non-authenticating
boundary were retained.

Local focused tests on the recovery candidate passed 65/65 twice under seeds 213
and 8675309. This did not establish successful repository verification; the real
workflow subsequently failed closed.

Exact recovery blobs:

- workflow `166b3c870f5d0dc4a294a0f82804252c6a1ba770`
- tests `2751567bb0b86ed8504f95fc4fdb3d050edc510c`
- verifier `dc72ef8dc908dd801c726270c3e9d59f060b0175`
- contract JSON `f8341bbaaeb501c1c6af5d597c7deec4e96fb9ba`
- contract Markdown `439ebb9771617eec1fcf90e57ac874bb69cf73ee`

The six integration manifests were unchanged.

## Initial failure — PR #142

- Draft PR: `https://github.com/dev091/Project-Om/pull/142`
- Head `7c26e5aca6b752bc0255779a2539a6a60c458dbc`
- Tree `2d3ed12a24ebe038b634a764c4b401c5b269caa8`
- Dedicated run `35416277655`, job `105825474405`: focused 65/65 PASS
  twice, then `REJECT:SCOPED_CHECKPOINT_FROZEN_HEAD_SCHEMA_MISMATCH`
- Failure artifact `10575518233`: 20,825,796 bytes, ZIP SHA-256
  `cd64d283b8ac2cc22638eec79860bd50ef147925475666d2577768c48f0ae9ae`
- Core run `35416277652`: success
- Successful receipts: zero

The failure was diagnosed as an overly narrow closed checkpoint schema. One
allowed recovery was published as a new main-based branch and draft PR rather than
rewriting the failed evidence.

## Recovery failure — PR #143

- Draft PR: `https://github.com/dev091/Project-Om/pull/143`
- Head `cc5e29b184c2a56f16b87a71e582ebd59b12dc94`
- Tree `4a51f063ea1dd0a96f0d1715f64166d54f8d00d3`
- Sole parent exact main; 11 additive files; zero submitted reviews
- Dedicated run `35416399094`, job `105825808731`: focused 65/65 PASS
  twice, then `REJECT:SCOPED_CHECKPOINT_CYCLE_ID_MISMATCH`
- Failure artifact `10575723107`: 20,825,796 bytes, ZIP SHA-256
  `d4b31889e2513401430d7f9c80d1ab5b1c1afdaae7821f57a66df9a65306f4ee`
- Core run `35416399129`, job `105825808815`: 106/106 PASS
- Successful receipts: zero

The lead assistant independently read back both PR heads, open-draft states,
zero-review state, exact main ancestry, workflow conclusions, actual failure lines,
artifact IDs/digests and the recovery core log.

## Root cause and dependency decision

Legacy Cycle 198–200 checkpoints use a `Cycle ID` value equal to the
`timestamp-cycleN` prefix, while their filenames append `-pr...-reason`. The
recovery verifier incorrectly required full filename-stem equality. The repository
therefore failed closed before any receipt was produced.

Because the single diagnosed retry was exhausted and no successful receipt exists,
P1-S40 Safety and P1-M40 Metrology review were not started. Green focused/core
tests cannot substitute for the missing successful repository verifier execution.

## Next bounded task

Create a fresh main-based successor with a closed structural compatibility rule:
require exact `timestamp-cycleN`, then accept either exact full-stem equality or a
filename beginning exactly `CycleID-pr{PR}-`. Add positive fixtures for the legacy
Cycle 198–200 records and negative suffix/PR/cycle-confusion regressions. Preserve
repository-derived bijection, isolated metadata snapshot, all prior attacks and
bounds. Only after a successful immutable receipt may fresh independent Safety and
Metrology reviews begin.

## Gate truth

- `main`: untouched
- source bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- receipt authority: `NONE / NON_AUTHENTICATING`
- Phase 1: `IN_PROGRESS`
- merge readiness: `REJECTED`
