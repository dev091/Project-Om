# Cycle 256 — P1-T01 failed closed; current PR #2 workbench rejected

- Cycle ID: `20260920T140147Z-cycle256`
- Phase: Phase 1 (`IN_PROGRESS`)
- Lead verification completed: `2026-09-20T14:23:00Z`
- Operations parent before checkpoint: `0ed66613234d0de45619e109d24906ca230627b8`

## Preflight and ownership

The current plan, Phase 1 status, council roster, Research Council skill, operations contract, Cycle 255 checkpoint, PR #2 AGENTS/workbench skill and PR #3 integration plan were read from their actual refs. No later Cycle 256 owner existed. Current refs remained: `main@9a6265a503dcaf2e56298927355859e9e8aa6b9c`, PR #1 `934fc0194b014b65588191f61ec698ffe1d864d0`, PR #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`, PR #3 `d2800e79b6cea92058e587e860553d44f3442fcf`, and rejected PR #208 `fb97eacb81f479f31c448a318a3f423b5244d8b0`. All remained open/draft/unmerged and were not modified.

## Task 1 — P1-T01 candidate-only evidence recovery

Actual specialist:

- Team/role: `scientific_computing::computational_scientist`
- Runtime: `/root/cycle256_candidate_only_anchor`
- Start/end: `2026-09-20T14:01:47Z` / approximately `2026-09-20T14:17:00Z`

Initial fresh PR2-based [PR #209](https://github.com/dev091/Project-Om/pull/209) froze at `c0c41bdb71168988d9f9e718b90c20d57167c18f`, tree `bba6ac80747498a81ef3fc81da496845d07546ca`. Run `35515540820` failed at workflow parsing with zero jobs because literal `\\n` tokens were written into YAML and one production condition self-referenced. The failure remains preserved under operations commit `857aa985c0fb54e1424346da0ab80e9b6433afb0`, path `research/operations/failures/20260920T141300Z-cycle256-initial-workflow-parse-failed.json`.

The single permitted recovery is [Draft PR #210](https://github.com/dev091/Project-Om/pull/210), frozen head `e2c9f7540f5518acaaa298f21a5cefd5596de33e`, tree `77f9d16c79fca31325315fdda20fb422307ff83b`, exact PR2 base unchanged.

Immutable authority ordering:

- authority `f146cbb7c4d0c381dd37fdbc21ba332ce04d7d0e`
- registry `59e5667ecddd59b33a87b222cbc3069f3b01750f`
- readiness `fefdd5af1e844848d00237760d32968fe513ac4d`

Recovery run `35515804793`, job `106091417826`:

- checkout, clean proof, Python/dependencies and repository-owned authority: PASS
- focused seed 23: `34` tests, `32` pass, `1` failure, `1` error
- seed 424242, full gate, genuine production batch, candidate index, external anchor and public verifier: correctly skipped
- artifact `10607110713`: `60,594` bytes; GitHub and independent digest SHA-256 `0400c5c5b630c98487a3dfee29cbe4d75bb1da838d8095f744e959c3f62c6882`

Exact blockers:

1. Controller-cache regression still asserted the Cycle 255 literal `/tmp/cycle255-controller-pycache` instead of deriving the bound current workflow/environment identity.
2. Legacy `test_cycle250_external_transcript_index_changes_after_full_rebinding_deletion` routed a unit-generated transcript into candidate authentication. The new candidate-only boundary correctly rejected it as foreign/empty with `ValueError: candidate authentication evidence is foreign or empty`; the test must use the diagnostic-only builder/path.

Final failure record: operations commit `ea7519e1404987d568dd89b7fef135599e31d02d`, path `research/operations/failures/20260920T141700Z-cycle256-recovery-candidate-boundary-tests-failed.json`, blob `fd22c716c98877720f763430aa1bfaee69608727`.

Disposition: authenticated production receipts `0`; no anchor; public verifier not run; P1-S01/P1-M01 correctly deferred.

## Task 2 — P1-W01 current PR #2 independent audit

Actual specialist:

- Team/role: `ai_for_science::reproducibility_reviewer`
- Runtime: `/root/cycle256_pr2_workbench_audit`
- Start/end: `2026-09-20T14:01:47Z` / `2026-09-20T14:20:58Z`
- Exact target: PR #2 head `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`, tree `86fb08597d4aa22a8e6852ae58d944cfcb9dc46a`
- Verdict: **REJECT**

Measured evidence:

- exact-head-associated CI run `34685642419`, job `103532045140`: Python 3.12.14, `139/139` tests passed in 5.222 seconds
- CI tested the generated PR merge commit rather than standalone head
- retained workflow artifacts: `0`
- PR reviews: `0`
- independent deterministic replay produced the same public validation digest twice: `5a59b3e8311912f46983aca5e8a0247ca1f658c587e17b5bc6769ed13b8529d2`

Blocking findings:

1. The default CLI places the ledger inside each new output package and hardcodes expected head to 64 zeroes. Repeated top-level runs therefore restart continuity and reuse the same deterministic 30-case public validation workload without the default CLI detecting cross-run reuse.
2. Candidate callbacks and evaluator/reference objects share one Python process/address space. Exact ID/input overlap checks exist, but protected reference answers, evaluator policy and holdout isolation are not proved.
3. Dependency identity is declarative, not an observed interpreter/package lock.
4. The contiguous deterministic cases do not justify independent-case statistical inference.
5. CI proves tests but retains no exact-head workbench execution package or public-verifier artifact.

Useful controls remain preserved: repository-backed source/config/policy identity, actual callback execution, 1% relative-error and per-case regression rules, bounded time/output, correctly supplied durable-ledger tamper/concurrency checks, negative-result retention, champion preservation and no auto-promotion.

Review record: operations commit `0ed66613234d0de45619e109d24906ca230627b8`, path `research/operations/results/20260920T140147Z-cycle256-pr2-workbench-audit-reject.md`, blob `67538c384d9e3eb86c01699bc1622a9eb8f300b9`.

## Lead-assistant verification

The lead assistant independently re-read PR #209/#210 and current PR #1/#2/#3 refs, workflow job steps, recovery logs, artifact metadata/digest, both failure records and the P1-W01 audit. Run logs confirm the focused-step failure and downstream skips. The operations branch advanced linearly through the implementation failure and independent audit records. No source candidate was accepted or promoted.

## Gate status and next work

- P1-T01 candidate authentication: `FAILED CLOSED`
- P1-W01 workbench audit: `REJECT`
- Authenticated production receipts: `0`
- Source-body evidence: `0/4`
- Institutional authority: `NONE / NON_AUTHENTICATING`
- Safety/Metrology review of PR #210: `DEFERRED`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`

Next dependency-ordered task: create a fresh PR2-based P1-T01 successor that migrates the legacy transcript mutation test to diagnostic-only evidence and derives the controller-cache assertion from the bound workflow/env identity. It must then pass both seeds/full/production, publish a candidate-only anchor, and require the downloaded-artifact public verifier to return true before independent review. The separate P1-W01 recovery must later require an externally durable authenticated ledger head, cross-run reuse rejection, process-isolated protected evaluation, observed runtime/dependency binding and retained exact-head verifier evidence.
