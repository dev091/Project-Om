# Cycle 169 — PR #99 closed-schema recovery rejected by Metrology; Safety blocked

- Cycle ID: `20260917T120359Z-cycle169`
- Recorded at: `2026-09-17T12:26:39Z`
- Repository: `dev091/Project-Om`
- Operations parent expected: `6bd9e4d6e9658b05fc16e27d6361f124261be30f`
- Main observed unchanged: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Rejected source: PR #98 `44093d48c9ae6f74cb59970e111fcefa860b5276`
- Phase 1 status: `IN_PROGRESS`

## Preflight and ownership

PR #98 was the latest successor and remained open, draft and unmerged at tree
`7659b3b14eee1ac88bf0edb3201c78589ebe3801`. No PR #99 existed
when the recovery began. The operations branch was at
`6bd9e4d6e9658b05fc16e27d6361f124261be30f`; main remained
`9a6265a503dcaf2e56298927355859e9e8aa6b9c`.

Current plan/status/council/research-skill blobs, operations README, actual branch
instructions, workbench protocol, integration plan and Cycle 168 negative evidence
were read. PR #1/#2/#3 remained draft/unmerged at
`934fc0194b014b65588191f61ec698ffe1d864d0`,
`5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`, and
`d2800e79b6cea92058e587e860553d44f3442fcf`; their GitHub review
collections remained empty.

## Implementation specialist

- Team / role: `scientific_computing::computational_scientist`
- Runtime: `/root/cycle169_pr98_closed_schema_recovery`
- Observed execution: approximately `2026-09-17T12:04Z–12:16:56Z`

Published candidate:

- Draft PR: [#99](https://github.com/dev091/Project-Om/pull/99)
- Branch: `feature/phase1-brahma-closed-schema-cycle169`
- Head: `766fea904c2802bd8f9c8c2fd4e6e6559556f14c`
- Tree: `b0c143cc9e41ae654f564e83bbe340bd510014e8`
- Sole parent: rejected PR #98 head
- Status: open, draft, unmerged
- Delta: one commit, exactly three files, `+143/-19`
  - `src/brahma/phase1_benchmark.py`
  - `tests/test_phase1_benchmark_route.py`
  - `tools/verify_phase1_integration.py`

On PR #98, the specialist reproduced the previously accepted resealed semantic
substitutions and caller-supplied arbitrary 40-hex revision. PR #99 re-derived
complete canonical top-level run and blueprint payloads, exact-compared the full
resource ledger and Mahesh receipt, bound schema/scope and added clean Git checkout
HEAD plus tracked executable-byte checks. All sampled Cycle 168 mutations rejected.
Canonical boundaries remained source bodies `0/4`, energy null/unknown,
`SPECULATIVE`, `NOT_ACCEPTED`, digital-only and physical false.

PR #98 remains rejected. PR #99 is not accepted by this checkpoint.

## Exact-head CI

All three pull-request workflows completed successfully on the frozen PR #99
head/tree.

### Benchmark closure

- run/job: `35219777422 / 105196778681`
- targeted: `51/51 ×2` PASS
- blueprint: 29,176 bytes ×2, SHA-256 `ab2bbe5cf85dc5c87f3dbb65987ff42ff67ce6fcf4e5a586eb43c5ae821f2f69`
- safe-water: 7,424 bytes ×2, golden byte-identical, SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`
- uploaded artifact id: `10496585993`, ZIP SHA-256 `af28d53c…89d5`

### Unicode validation

- run/job: `35219777295 / 105196778127`
- affected: `27/27 ×2` PASS
- full: `657/657 ×2` PASS
- full-run log hashes: `27c84603…d148`, `3a190790…806e`

### Phase 1 closure

- run/job: `35219777292 / 105196777979`
- focused: `138/138 ×2` PASS
- full: `657/657 ×2` PASS under seeds 17 and 8675309
- full-run log hashes: `9a089463…bf11`, `986a5da4…5872`
- deterministic preview: 24,384 bytes, SHA-256 `b7a2725c…eeb5`
- acceptance exit: 3

Compileall, exact ancestry/tree/delta, context validation, deterministic artifacts
and clean-checkout checks passed.

Retained local evidence: full discovery ran 631 tests and had three setup errors
because the materialization lacked historical Git object `7ed090e…`. This is
not relabelled a pass. Exact-head CI used complete history and passed 657/657 ×2.

## Independent Metrology review

- Team / role: `metrology_verification::reproducibility_reviewer`
- Runtime: `/root/cycle169_pr99_metrology_review`
- Review window: approximately `2026-09-17T12:04Z–12:25Z`
- Safety output was not consulted
- Verdict: **REJECT — reproducibility blocker**

Positive findings:

- exact immutable provenance and one-commit three-file delta verified;
- PR #98 reproduced the Cycle 168 accepted substitutions;
- PR #99 rejected all of them, both existing unknown-field controls and the
  arbitrary caller revision;
- candidate route tests `22/22` passed;
- complete canonical run equality closed the sampled root, blueprint,
  resource-ledger, Mahesh and nested schemas;
- compile and deterministic artifacts matched exact CI;
- detached HEAD worked in exact CI;
- tracked-dirty and non-Git contexts failed closed.

Blocking reproduction:

```text
?? untracked-authority-gap.txt
ACCEPTED_DIRTY_BUILD 8546a57c62da97ada3b03ae2420f710186cff0f0 NOT_ACCEPTED
```

`trusted_checkout_revision()` checks staged and tracked unstaged diffs but does
not check untracked files. A checkout that `git status --porcelain` identifies
as dirty can still mint the HEAD revision and permit `build()`. Undeclared
workspace bytes therefore remain outside the authority record.

Required repair: reject nonempty
`git status --porcelain=v1 --untracked-files=all` or independently reject
`git ls-files --others --exclude-standard`; add direct untracked-file
regressions for revision resolution and build; rerun exact-head CI and fresh
independent review.

## Independent Safety execution

- Team / role: `safety_ethics_governance::skeptic_red_team`
- Runtime: `/root/cycle169_pr99_safety_review`
- Initial invocation: failed before execution due platform content filter
- Single permitted rephrased retry: failed before execution due the same filter
- Verdict: **NONE — NO SAFETY REVIEW COMPLETED**

No Safety conclusion, PASS or REJECT is fabricated. The two failed invocations
are retained and no further retry was attempted.

## Gate disposition

- PR #95 remains the latest independently accepted integration candidate.
- PR #96, #97 and #98 remain rejected.
- PR #99 closes the sampled Cycle 168 semantic substitutions and has green exact
  CI, but overall acceptance is **REJECTED** by independent Metrology because
  untracked checkout dirt does not fail closed.
- PR #99 has no Safety verdict.
- PR #99 is draft, unmerged and must not be relabelled accepted.
- Main remains untouched.
- Source bodies remain authenticated `0/4`.
- Phase 1 remains `IN_PROGRESS`.

This is bounded analytical software only. It does not authenticate external
evidence, certify scientific/institutional capability or an untrusted-code
sandbox, authorize deployment/main merge/model update, establish arbitrary matter
creation or physical execution.

## Exact next remediation

Create a separate successor from frozen PR #99 and retain all useful prior fixes:

1. reject every nonempty porcelain status including untracked files before
   trusted checkout revision is returned;
2. add direct untracked-file regressions for the revision resolver and
   `build()`, plus preserve tracked-dirty/non-Git/detached-HEAD coverage;
3. rerun exact-head CI;
4. obtain fresh independent Metrology and Safety reviews on the frozen successor.

Do not modify or merge PR #95–#99, their source branches or main automatically.
