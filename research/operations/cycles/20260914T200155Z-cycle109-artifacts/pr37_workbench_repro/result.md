# Cycle 109 independent PR #37 reproducibility review

Verdict: `REJECT_BOUNDED_REPRODUCIBILITY_SOURCE_AND_LINEAGE_AUTHENTICATION_GAPS`

## Fixed target and provenance

- Role: `ai_for_science::reproducibility_reviewer`
- Runtime identity: `/root/cycle109_pr37_repro`
- Repository: `dev091/Project-Om`
- Frozen PR #37 head: `2049abf1cf7fed4fb0a1698eb2b1f88b63469407`
- Code candidate: `ba43bb3a3a256b88081c804b5a4035701b75fac0`
- Code tree: `2e5a5501648ae4146fcebd6de6a56a8068d26824`
- Candidate manifest blob: `c83d3b4373ecd30f6837c874eb59c6660082b2e6`
- Candidate payload root: `6e13982f083ff19209593127cd9bd3236e5d4a37757d0f6e81dab894394f79fd`
- Rejected source PR #2 head: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- Cycle 107 independent review: `0a95f7c705a15bbb1ef408263924afd70e0d66a1`

The review was read-only against PR #37. Evidence is published only on the
exclusive Cycle 109 review branch. No target branch, main, PR, deployment,
permission, credential, billing setting, scientific gate, raw source body or
physical system was modified.

## Authentication and executed controls

- The frozen candidate evidence authenticated **9/9 payloads**, plus the manifest,
  by exact Git blob, UTF-8 byte count and SHA-256. The canonical payload-list root
  exactly reproduced `6e13982f...`.
- The reconstructed remote code commit resolved to the advertised tree. All
  reviewed source/test blob identities matched that exact tree.
- Compile passed. New tests were **5/5 PASS**, the affected suite was **103/103
  PASS**, and the full repository gate was **144/144 PASS** under each of two
  benign environment variants (**288/288** full-gate executions).
- In each environment, sequence 1→2 completed with 30/30 wins, zero per-case
  regressions and relative error reduction `0.9736779797976947`. After publishing
  sequence 2 into an exact local Git checkpoint, an identical validation digest
  was rejected with exit 1 while the worker file was deliberately absent; no
  output directory was created. A fresh holdout then continued sequence 2→3 with
  30/30 wins, zero regressions and relative error reduction
  `0.9505069170829819`.
- Both evaluation JSON files were byte-identical across `LC_ALL`/timezone/hash-seed
  variants: first SHA-256 `47f6d545...`; fresh SHA-256 `3766fdc8...`.
- Independent oversized stdout and stderr probes were both rejected at their
  separate 4096-byte caps. Existing affected tests also retained champion-on-any-
  regression behavior and reject rollback, truncation, malformed manifests and a
  concurrently held local lineage lock.

## Reproducibility blockers

### C109-REP-001 — stale authority forks across clean checkouts (high)

Two clean worktrees loaded the same exact sequence-1 authority from candidate
`ba43bb3...`, used the same run ID, validation digest and byte-identical evaluation
report, and both succeeded independently. They emitted different sequence-2 heads
`87bba5bd...` and `6f091b9f...` from the same previous head `2e6073e4...`.

The `.continuation.lock` is transient and local to one checkout. It does not
atomically consume the repository/operations-backed authoritative head, so a stale
immutable authority can be replayed in another clean checkout or after the first
lock is released. Therefore global no-fork and no-reuse claims are not reproducible.

Falsification condition: bind continuation to a repository/operations-backed
compare-and-swap lease or single-writer receipt, then show that exactly one of two
independent clean-checkout attempts can append from the same authority head.

### C109-REP-002 — executed worker bytes are not bound to source revision (critical)

The CLI verifies that `--source-revision` resolves to a commit, but does not
authenticate the current evaluator/worker bytes against that revision before
execution. In a fresh checkout, the exact worker blob was
`c20e1cc5d3840f66446cb9ec87ec708e651d617f`; the worktree worker was changed to
blob `5e0447a1640a36f8d877a7ed382e2eadf008495f`. The modified worker executed and
created a 31-byte marker, yet the evaluation exited 0 and recorded candidate
`ba43bb3...` with `source_revision_authenticated: true`.

This breaks actual-execution provenance and makes process separation contingent on
unauthenticated mutable bytes. The candidate cannot claim exact-source execution.

Falsification condition: authenticate the evaluator, worker and relevant imported
module blob identities/current bytes immediately before spawn (and bind them into
the receipt); the same mutation must fail before any worker execution or output.

## Bounded conclusion

Local ledger continuation, local same-digest rejection, deterministic numerical
results, per-case preservation and stream caps reproduce. Repository-wide lineage
uniqueness and exact executed-source binding do not. PR #37 therefore remains a
bounded rejected candidate requiring remediation and a fresh independent review.

This review does not certify scientific capability, provide an untrusted-code
sandbox, train model weights, promote a champion, or promote any Phase 1, Safety,
Vishnu, Mahesh, Metrology, source-body or freeze gate.

