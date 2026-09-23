# Manifest of record

Four task manifests exist on this branch and they disagree. Until now nothing
said which one a cycle should read, so a cycle could orient against a manifest
ten days stale and re-run work that was already terminal. This file names the
authoritative one and records the others as history.

This is a reconciliation record. It does not modify, merge or delete any
manifest. Nothing here overwrites historical evidence.

## Authoritative

**`research/operations/state.json`** — manifest revision 410.

A cycle reads this file and no other for task status. Cite it by revision when
reporting.

## Historical — read only for provenance, never for status

| Path | Revision | Last updated | Tasks | completed / failed / queued |
|---|---|---|---|---|
| `research/operations/state.json` | **410** | 2026-09-17T02:53Z | 454 | 332 / 105 / 17 |
| `research/operations/current-state.json` | 296 | 2026-09-15T03:15Z | 331 | 230 / 88 / 13 |
| `research/operations/state/current.json` | 110 | 2026-09-13T05:59Z | 202 | 151 / 37 / 14 |
| `research/operations/execution-state.json` | 79 | 2026-09-12T20:18Z | 177 | 139 / 25 / 13 |

`execution-state.json` was last written by `02b4502b ops(cycle61): record PR22
Safety rejection`. Nothing has touched it since. It is the file most likely to
be picked up by name, and it is the most stale of the four.

## Known gap: even the authoritative manifest lags the cycle records

Manifest 410 is dated 2026-09-17. Cycle records under
`research/operations/cycles/` run through Cycle 308 on 2026-09-23. Roughly 150
cycles (cycle142 onward, PRs 70-254) executed under ad-hoc task identifiers
that never entered any manifest.

So a task absent from `state.json` is **not** evidence that the work was never
done. Before starting anything, check the cycle records and the open branches
as well. Reconciling beats duplicating.

Closing this gap means either writing those cycles into the manifest or
recording a deliberate decision that ad-hoc cycle identifiers are the real
ledger and the manifest covers only the original queue. Either is defensible;
the current silence is not.

## Queued tasks: most are pinned to superseded heads

Of the queued `metrology_verification::reproducibility_reviewer` entries, each
waits on a Safety review that rejected, and each targets a frozen head that has
since been superseded two to six generations. The source-package lineage head
PR #16 has already passed **both** independent gates
(`phase1-water-source-package-7-review-recovery-1/safety…` = PASS and
`phase1-water-source-package-7-review/metrology…` = PASS), while six replays of
its dead ancestors remain queued behind it.

Re-running those Safety reviews is close to zero value. The queue needs
retiring or re-pointing at live heads, not re-litigating 2026-09-12 revisions.

One entry cannot be released at all as wired:
`phase1-water-source-package-2-review/metrology…` depends on
`phase1-water-source-package-2-review/safety…`, whose `provenance.result` is
`RUNTIME_POLICY_FILTER_FAILURE` and which produced no disposition. Its sibling
`…-2-review-recovery-1` is the task that actually ran. The PR14 entry is wired
to its recovery task correctly, so this is an inconsistency rather than a
convention, and the edge needs re-pointing.

No retirement policy exists for a queued task whose target head has been
superseded, which is why these have survived four manifest revisions untouched.
That policy is the decision this file is asking for; it is not made here.

## Rule for future cycles

1. Read `state.json` for status, and cite its revision.
2. Also read the cycle records and open branches; the manifest is incomplete.
3. Append new records. Never overwrite a terminal result or rewrite history.
4. If you add a manifest, update this file in the same change, or do not add one.
