# Cycle 208 — PR #139 checkpoint-type, ancestry-budget and ledger review

- Cycle ID: `20260919T012627Z-cycle208-pr139-cycle207-ledger-omission-rejected`
- Lifecycle state: `completed_rejected`
- Overall verdict: `REJECT_BOUNDED_PREDECESSOR_NEGATIVE_EVIDENCE_OMISSION`
- Safety verdict: `REJECT_BOUNDED_PREDECESSOR_NEGATIVE_EVIDENCE_OMISSION`
- Metrology verdict: `REJECT_BOUNDED_PREDECESSOR_NEGATIVE_EVIDENCE_OMISSION`
- Scope: non-authenticating Phase 1 integration-mode evidence contract only
- Source repository: `dev091/Project-Om`
- Candidate: draft PR #139, branch `cycle208-checkpoint-type-ancestry-budget-ledger`
- Frozen candidate head: `e60645f8a8be4a0b9297c7be7c953c90f7424270`
- Candidate tree: `1a00dc65332fef00e01ded4ba905ec7ddd20e22d`
- Sole parent / exact main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Diff: 11 additive files, `+3487/-0`, one ahead / zero behind
- Authority: `NONE / NON_AUTHENTICATING`
- Merge readiness: `REJECTED`

## Continuity and preflight

This cycle continued from rejected Cycle 207 operations commit
`34f5eecade4eaa98b51a034fbf1b80893a0570a5` and checkpoint blob
`8ec423c700b7a40e4740fdbd0c53f651fe16e637`, 9,528 bytes. Cycle 207's
Safety and Metrology rejections remain rejected evidence and were not relabelled.

The lead assistant read the current six-month plan, Phase 1 status, council
configuration, research-council skill and operations contract from exact main;
`AGENTS.md` and the workbench skill from exact PR #2; the integration plan from
exact PR #3; and the current Cycle 207 output from `om-research-operations`.
Live refs before delegation were:

- main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- PR #1 `934fc0194b014b65588191f61ec698ffe1d864d0`
- PR #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- PR #3 `d2800e79b6cea92058e587e860553d44f3442fcf`
- PR #138 `9cda2d7ba8708f5ceaeabaa915ede084028e025e`
- operations `34f5eecade4eaa98b51a034fbf1b80893a0570a5`

PR #1, #2, #3 and #138 remained open drafts with zero submitted reviews. The
operations branch was identical to the expected Cycle 207 checkpoint, so no
concurrent owner existed for the fresh Cycle 208 path set.

## P1-I37 — implementation

- Team / role: `scientific_computing::computational_scientist`
- Runtime ID: `/root/cycle208_type_budget_ledger_impl`
- Window: `2026-09-19T00:56:47Z–2026-09-19T01:14:21Z`
- Final output: draft PR #139
- Publication decision: `REJECT_PENDING_INDEPENDENT_REVIEW / NONE / NON_AUTHENTICATING`

The fresh main-based candidate added the exact Cycle 205 PR #135 rejection,
required checkpoint mode `100644`, and added aggregate bounds of 2,048 ancestry
nodes, 4,096 edges, 8,192 pinned Git queries and 20 seconds per proof. It retained
all earlier source, runtime, operations-history and non-promotional gates.

No candidate failed and no retry or unchanged rerun occurred.

Published candidate evidence:

- draft PR #139: `https://github.com/dev091/Project-Om/pull/139`
- head `e60645f8a8be4a0b9297c7be7c953c90f7424270`
- tree `1a00dc65332fef00e01ded4ba905ec7ddd20e22d`
- sole parent / exact main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- 11 additive files, `+3487/-0`, zero submitted reviews
- local exact test command: 53/53 PASS, zero skips
- dedicated run `35411642646`, job `105812300384`: 53/53 PASS twice
- verifier: `PASS_NON_AUTHENTICATING` twice
- receipt: 43,816 bytes, SHA-256
  `98c1af189a4930c3339d3065360fe535284f0c9a356f227266a62702d6d700f3`
- exact-input tar SHA-256
  `6d7b01dfe503d1cfa128faf118e76f2d2cb0109b91998e75e46c84daff10b413`
- artifact `10573648222`: 20,970,839 bytes, ZIP SHA-256
  `9ae073e931e49335037d44a2974a62718723765a23a8b4ee07f13ab968b4be9e`
- core run `35411642685`, job `105812301505`: 94/94 PASS
- tests blob `0308781d...`, verifier blob `720e5ecc...`, contract blob
  `758b4351...`, workflow blob `166b3c87...`; all 11 published blobs read
  back exactly by the implementer

The lead assistant independently confirmed PR metadata, one-commit exact-main
topology, the 11-file diff, zero submitted reviews, both successful runs/jobs,
nonempty logs, exact checkout in the dedicated job, `53/53 ×2`, receipt identity,
`94/94`, artifact identity and connector-reported ZIP digest.

## P1-S37 — independent Safety review

- Team / role: `safety_ethics_governance::skeptic_red_team`
- Runtime ID: `/root/cycle208_type_budget_ledger_safety`
- Window: `2026-09-19T01:15:41Z–2026-09-19T01:25:27Z`
- Verdict: `REJECT_BOUNDED_PREDECESSOR_NEGATIVE_EVIDENCE_OMISSION`
- Execution mode: read-only; no repository, PR, review or operations writes

Safety matched the exact PR, tree, parent, runs, jobs, artifact and receipt. Its
independent suite replay passed 53/53. Modes `100755`, `120000`, `160000` and
`040000` rejected while the exact `100644` control passed. A 1,024-node history
passed at 1,023 edges and 4,096 queries in 5.341 seconds; the exact 2,048-node
boundary passed at 2,047 edges and 8,192 queries in 10.612 seconds; 2,049 nodes
rejected with `ANCESTRY_NODE_BUDGET_EXCEEDED` in 10.533 seconds. These results
close the Cycle 207 mode/resource blockers within the tested scope.

The first final-return attempt was blocked by platform moderation after the
substantive read-only result had returned. One allowed retry only summarized the
already completed audit in benign language; it did not run new checks or write
state. The retry returned the same rejection.

Safety also noted two secondary bounded concerns: a symlinked `.git` path was
accepted despite the receipt's dedicated-directory wording, and the internal
ancestry-budget constructor accepts non-exact numeric types even though production
limits are source-pinned constants.

## P1-M37 — independent Metrology replay

- Team / role: `metrology_verification::reproducibility_reviewer`
- Runtime ID: `/root/cycle208_type_budget_ledger_metrology`
- Window: `2026-09-19T01:12Z–2026-09-19T01:24Z`
- Verdict: `REJECT_BOUNDED_PREDECESSOR_NEGATIVE_EVIDENCE_OMISSION`
- Execution mode: read-only; no repository, PR, review or operations writes

Metrology independently matched all 11 Git blobs and six recursive manifests:
`67/638/638/640/643/101`, with exact subject commit/tree/ordered-parent tuples.
Fresh seeds `271828/314159` produced 53/53 PASS twice with zero skips. Both
43,816-byte receipts matched. Runtime closure reproduced 21 runtime objects, 20
shared objects, 52 loaded Python modules, 1,807 stdlib Python files and the closed
four-entry renamed/frozen inventory, with pre/post source comparisons true.

The exact Cycle 205 record now matches PR #135 head `5a9079bc...`, publishing
operations commit `174309c4...`, checkpoint blob `f8dd6946...`, 9,044 bytes and
the exact rejection verdict. Mode and node/edge/query/time overage cases produced
structured rejection. Two native verifier passes took about 148.91 and 148.23
seconds total because each receipt contains 16 separate bounded ancestry proofs.

Metrology retained two harness notes: producer checksum files contained absolute
CI paths, so independently computed hashes were used after extraction; and the
host lacked `/usr/bin/time`, so one diagnosed shell-builtin timing retry was used.
No candidate or acceptance test was rerun unchanged.

## Blocking falsification

Both independent reviewers found the same material omission. The authored
`negative_evidence` has 15 records, explicitly reports
`negative_evidence_complete_through_cycle_206`, and anchors operations at
`00eb4bdb7c2cba479a6b058a973a6e100e9a38e9`. It omits the immediately preceding
Cycle 207 rejection:

- cycle 207 / PR #138
- rejected head `9cda2d7ba8708f5ceaeabaa915ede084028e025e`
- publishing operations commit `34f5eecade4eaa98b51a034fbf1b80893a0570a5`
- path `research/operations/cycles/20260919T002743Z-cycle207-pr138-type-resource-ledger-rejected.md`
- Git blob `8ec423c700b7a40e4740fdbd0c53f651fe16e637`
- 9,528 bytes
- verdict `REJECT_BOUNDED_CHECKPOINT_TYPE_ANCESTRY_RESOURCE_AND_LEDGER_COMPLETENESS`

Adding this exact record fails only against the stale pinned negative-ledger digest
with `SEMANTIC_LEDGER_MUTATION:negative_evidence`. Green execution therefore
reproduces a stale ledger; it does not prove predecessor completeness.

Metrology additionally observed that documented “at most 20 seconds” semantics
reject exactly 20.0 seconds, while the authored regression uses an immediate
`1e-12` timeout rather than an exact-threshold/one-over pair. This boundary must be
specified as exclusive or implementation/tests must be adjusted.

## Decision and gates

PR #139 is reproducible but rejected. No merge, retarget, force-push, review
submission or main modification occurred. Cycle 207 and all earlier negative
records retain their historical verdicts.

- receipt authority: `NONE / NON_AUTHENTICATING`
- source bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`

## Next bounded task

Create a fresh main-based successor that pins operations at Cycle 207 publishing
commit `34f5eecade4eaa98b51a034fbf1b80893a0570a5`, appends the exact Cycle 207
rejection, updates the canonical ledger digest and completeness claim, and adds
Cycle 207 omission/duplicate/reorder regressions. Clarify inclusive versus
exclusive wall-time semantics. If retained in acceptance scope, reject symlinked
Git-directory identity and enforce exact integer/range types in the internal
budget constructor. Then publish a new immutable head and obtain fresh independent
Safety and Metrology reviews.
