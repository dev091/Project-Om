# Cycle 49 PR #2 benign conformance review

## Terminal disposition

`REJECT`

Task `phase1-workbench-remediation-3-review-recovery-1/ai_for_science::skeptic_red_team` ran as a real, read-only `ai_for_science::skeptic_red_team` specialist against immutable PR #2 head `dbe204a81e294fb41a68ef8295350970e5a34e38`, tree `5851c2ccdc80253f58dae011f5c6f1296bb14c83`, based on main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`. Start authority is operations commit `742b2c208b78161ed03033760ba8a364434c7b34`. Review execution ran from `2026-09-12T09:03:15.553158Z` through `2026-09-12T09:03:42.854833Z`; evidence was finalized at `2026-09-12T09:07:49.602915845Z`.

The candidate passes completeness and ordinary regression checks, but its standalone report verifier accepts six consistently re-bound packages whose retained evaluation or ledger identities contradict one another. Independent acceptance is therefore withheld.

## Source and evidence authentication

- Connected GitHub reads confirmed PR #2 is open, draft, unmerged, and still points to the exact requested head/base.
- The 87-blob checkout was reconstructed from authenticated Git blob identities. Its generated tree and commit object reproduce the exact requested tree and commit.
- Remediation artifact commit `d1f6f05c06359f5051168589cf1f494b4f4c305e` is an added-only 34-path commit. Local preserved bytes match all 34 connector-observed Git blob IDs; its nested SHA-256 manifest also verifies 33/33 payloads.
- Preserved filter-failure commit `20072241c4572061377092f0f22b47edde5c1217` is an added-only 21-path commit. All 21 local/fetched records match connector-observed Git blob IDs. Its manifest keeps the prior run `failed` with no review conclusion; this review does not relabel it.
- GitHub Actions run `34683742212`, job `103526942000`, is completed `success`, pins the exact PR head and main base, and reports 138/138 tests passed.

## Replays and positive controls

- Prior published controls: 14/14 passed in each of two independent process replays, 28/28 total.
- Cycle 47 variants: 6/6 passed in each replay, 12/12 total.
- Fresh complete package: accepted; failed complete package: accepted.
- Fresh successful package contains and verifies 11/11 declared artifacts.
- Fourteen semantic continuity checks pass, including identical ledger-entry/ledger bytes, evaluation payload equality, ledger row/head equality, shared run ID, candidate/baseline identities, workload digests, source revision, authority ID, authority-manifest blob, and evaluation report hash.
- Public numerical fixture remains `development_candidate_only`: 168 prediction calls, relative-error reduction `0.9844323662347033`, 30 validation wins, zero per-case regressions, and no production promotion.

## Benign fail-closed mutations

Nineteen of 25 cases behaved as required; six were falsely accepted and zero valid controls were falsely rejected.

Passing rejection cases include removal of each direct failed-run artifact (7/7), removal of each required successful nested artifact (4/4, including the full evaluation), a byte/hash mismatch, an existing final directory, nonconforming path forms, duplicate paths, and parent/child output collision.

The verifier falsely accepted six internally contradictory but consistently hash-rebound packages:

1. evaluation run ID differs from the retained ledger row/head;
2. candidate identity differs from the retained ledger row/head;
3. validation workload digest differs from the retained ledger row/head;
4. authority identity differs from the retained ledger row/head;
5. ledger JSONL bytes differ from the retained exact ledger-entry bytes;
6. retained ledger head differs from the ledger row hash.

The ordinary package hashes, receipt, checkpoint, and report digest were recomputed in each case. Acceptance therefore shows that `verify_batch_report` checks package-byte consistency without enforcing all required cross-artifact semantic equalities.

## Test evidence

- Affected exact-checkout suite: 92/92 passed in 3.720 seconds.
- Full exact-checkout suite: 138/138 passed in 3.833 seconds.
- Fresh bounded CLI: all three tasks succeeded and report verification passed.
- Exact-head CI: 138/138 passed.
- One initial review-harness error is preserved separately. The harness read a superseded nested counter name; candidate tests and the fresh package were already passing. One field correction and one retry were used. The error is not reclassified as a candidate failure.

## Dissent, uncertainty, and falsifiers

- Dissent: atomic staging, artifact completeness, ordinary deterministic controls, time/output behavior, and published CI are supported by this review. Rejection is narrowly about missing cross-artifact semantic enforcement in the public verifier.
- The exact historical missing bytes from the earlier incomplete packages remain unavailable and continue to count as failed evidence; this review did not reconstruct them.
- The public numerical fixture is not protected or blinded and supports no scientific, institutional, model, production, or physical capability conclusion.
- This result is falsified by a new exact-head implementation that rejects all six contradictory rebindings while preserving both valid controls, then passes the affected/full suites, exact-head CI, and fresh independent replay.

Recommended next task: implement explicit semantic cross-checks among evaluation, ledger entry, ledger JSONL bytes, and ledger-head receipt on a new PR #2 head; then obtain a fresh independent review before Metrology replay or PR #3 integration.
