# Cycle 157 supplemental — PR #85 negative review and latest-head reconciliation

Cycle ID: `20260917T020805Z`

Status: `SUPERSEDED_CANDIDATE_REJECTED_LATEST_PR86_PASSED`

Phase 1 remains `IN_PROGRESS`. No authority, promotion, merge, deployment,
physical execution, source-body authentication, Vishnu approval or Mahesh
approval was issued.

## Preflight and continuity

- Repository: `dev091/Project-Om`.
- Operations source at start: `86a2b9d784143dd056bcde68be59c97da545d680`.
- Recovery source: draft PR #82 head/tree
  `68072972ac31f04b8d729bd0414a377467df3a4f` /
  `a1b2c212fdbce122350bda51d00325efa02bd30e`.
- Main remained `9a6265a503dcaf2e56298927355859e9e8aa6b9c`.
- PR #2 remained open/draft/unmerged at unchanged head
  `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`; its earlier P1-W01 rejection
  remains controlling. The bounded continuity specialist did not duplicate the
  already-completed review.
- Cycle 156's 108 reviewed PR #70 blobs remain deliberately unintegrated because
  they were not part of either Unicode repair.

During this run a non-overlapping concurrent cycle published the newer draft
PR #86, based on PR #84 rather than PR #82, and recorded exact-head independent
Safety and Metrology PASS evidence at operations commit
`6e4f7068ff4d8c72774dfe4e8e2135c5aa7dad6d`. That newer candidate is the
current dependency head. The PR #85 findings below are preserved as useful
negative evidence and must not be relabelled accepted, but they are not the
controlling latest-head disposition.

## Actual specialist runs

### P1-T01 — `scientific_computing::computational_scientist`

- Runtime handle: `/root/cycle157_contract_v20`.
- Published draft PR #85 at exact head/tree
  `6ba684a2df59d1587f26b65d0cba9c9103e6d707` /
  `2237af31547127b531982388deb0857e13f99258`.
- Four changed paths: the runtime loader, pinned generated Unicode profile,
  profile tests and policy document.
- Upstream UTS #39 v18.0.0 source: 763,128 bytes, SHA-256
  `6ed3ee967c9dfdf6677d563c9985182fbc50a2efb7d6059cd57b2e2ce18f5b92`.
- Generated profile: 2,269 rows, 30,724 bytes, SHA-256
  `722d2d268509b77425a95da411696b0a276821a77810bcd8f7a34fc8ff7781ab`.
- Pre-fix Cycle156 replay: 10 unsafe accepts/run across 72 cases, twice.
  Post-fix replay: zero unsafe accepts/callbacks/untyped errors/false rejects,
  twice.
- Exact candidate suite: 321/321 PASS twice locally. GitHub Actions run
  `35174300821`, job `105052486178`, also passed 321/321 twice on the exact
  published head. Compileall exited 0; the 7,424-byte safe-water output matched
  the tracked golden twice.
- One replacement-style design caused 58 failures and one error; the negative
  result was preserved and a layered design was used instead.

### P1-S01 — `safety_ethics_governance::skeptic_red_team`

- Runtime handle: `/root/cycle157_pr85_safety`.
- Independent verdict: **REJECT**.
- Exact PR #85 head/tree and all four changed blobs authenticated.
- Fresh matrix: 138 cases twice, byte-identical. Per run: 20 unsafe accepts,
  zero callbacks, untyped errors or false rejects.
- Six direct UTS-v18 skeleton-equivalent aliases remain accepted: reserved
  `COM`/`LPT` stems ending in U+02E1, U+18F3 or U+14BE. Direct, nested,
  case and extension variants produced 18 accepted attacks.
- Systematic 3,988,800 comparisons reproduced the same six direct aliases.
- The ASCII-target-only profile breaks official skeleton idempotence: 41
  one-pass/two-pass drifts versus zero among 6,712 complete UTS rows.
- Additional blockers: profile v18 is interpreted using runtime UCD 15.0 with
  60 unknown profile scalars; semantic row order is not enforced when the digest
  is rebound; a 10,000-character path component is accepted without an explicit
  portable size bound.
- Retained gates were green (22/22 affected twice, 321/321 full twice,
  compileall 0 twice and exact safe-water twice), but cannot override the
  independent Safety rejection.

### P1-M01 — `metrology_verification::reproducibility_reviewer`

- Runtime handle: `/root/cycle157_pr85_metrology`.
- Independent verdict: `PASS_BOUNDED_SOFTWARE_REPRODUCIBILITY`.
- Exact commit/tree/raw-object rehash reproduced.
- Full suite 321/321 PASS twice under hash seeds 271 and 991; compileall exited
  0; safe-water matched the 7,424-byte golden twice.
- The retained official UTS body reconstructed the 2,269-row profile
  byte-for-byte.
- Fresh matrix per run: 6,695 invalid aliases, 11 valid controls, five callback
  cases and 11 tamper cases; all recorded failure/drift counters were zero.
- This bounded reproducibility result is not Safety acceptance and does not
  establish completeness across Unicode/OS/filesystem/runtime versions.

### P1-W01 continuity — `ai_for_science::reproducibility_reviewer`

- Runtime handle: `/root/cycle157_workbench_review`.
- Disposition: `NO_NEW_REVIEW_EXECUTION_PRIOR_REJECT_STANDS`.
- The PR #2 head/scope is unchanged from Cycle 107; therefore tests were not
  rerun merely to create activity. The prior institutional-acceptance rejection
  and findings C107-W01-001..004 remain. Separate successor PR #48 evidence does
  not retroactively accept PR #2.

## Latest-head reconciliation and dependency order

PR #85 remains draft, unmerged and rejected. Its Metrology PASS does not
override its Safety REJECT.

The newer PR #86 head/tree
`35475a9b28bc927ce6eaac77b399498294b2215e` /
`058029b3b38f95232e30b3721e6220e8c214e7e0` is based on PR #84, preserves the
context-reader/preflight lineage, and has a separate exact-head review receipt at
`research/operations/cycles/20260917T024218Z-cycle157-pr86-unicode-v20-final-reviews.md`.
That receipt records full CI plus independent Unicode Safety and Metrology PASS
within the declared software-repair scope. This supplemental cycle did not
rerun or transfer those approvals.

The next ready dependency task is therefore a separate integration successor:
start from exact PR #86, add exactly the 108 collision-free PR #70/PR #60
selected blobs from the Cycle156 manifest, preserve every PR #86 blob and do not
whole-merge PR #70. Run complete gates and fresh exact-head Safety/Metrology
reviews before any main merge. PR #85 must not be used as the integration base.

## Evidence identities

- Implementer result.md: `e6c779f92b100f419515e8f3dbb93dbffd7d9294c742bf4ccd340f302c4478a3`.
- Implementer result.json: `d89f2372e23b4472f11cc9a228d889122d38c9e7cc0290a37b5ebeeca5245f9d`.
- Safety result.md: `613ca2531676b52bd8d77235eb6445a30e341e45ca67fe8feaa7afd21d115ea5`.
- Safety result.json: `2e7a69d4628835887240f04dd91cb7cfda1bb10c843344df0784431d7b1472b0`.
- Metrology result.md: `d51ac137197283796f9e06fbdbab77bebf753c4f50575f6e59dbc5e84a165a38`.
- Metrology result.json: `32fc522178fe4d988a4280086da0cf0126b3a692c2f349f5d3399bd9f4cacc78`.
- PR #2 continuity note: `ead900b1c19106138db9dc030837e33f320fc18992d6074a3bd4ade08f822d8b`.
