# Cycle 108 PR #2 workbench remediation candidate

Verdict: `PASS_BOUNDED_CANDIDATE_REQUIRES_INDEPENDENT_REVIEW`

## Fixed inputs

- Role: `ai_for_science::computational_scientist`
- Runtime identity: `/root/cycle108_pr2_workbench_remediation`
- Rejected PR #2 head: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- Rejected PR #2 tree: `86fb08597d4aa22a8e6852ae58d944cfcb9dc46a`
- Independent Cycle 107 review head: `0a95f7c705a15bbb1ef408263924afd70e0d66a1`
- Review manifest blob: `a4fd1aa8ca3c428272ca59b505c9f3eb9660de35`
- Review result blob: `4441b98c1cd25c6294f3a37b263d094bdf62a3eb`
- Candidate branch: `phase1/workbench-ledger-holdout-remediation-cycle108`
- Candidate head: `ba43bb3a3a256b88081c804b5a4035701b75fac0`
- Candidate tree: `2e5a5501648ae4146fcebd6de6a56a8068d26824`

The exact target/review identities were authenticated before implementation. The
candidate is based on PR #2 and does not modify main, PR #2, PR #1, PR #3, any
scientific gate, deployment, permission, credential, billing setting, raw source
body, or physical system.

## Bounded implementation

1. Added a Git-object-backed, nonzero ledger checkpoint loader. It binds exact
   repository revision, manifest blob/bytes, ledger blob/bytes/head/sequence and
   validation-policy digest. Missing, zero-reset, stale, rollback, truncation and
   split-history inputs fail closed.
2. Continuations copy the authenticated ledger, append once, and emit a complete
   next checkpoint. A lock is taken on the authority lineage rather than the output
   directory, preventing two fresh output paths from forking the same prior head.
3. Added a bounded candidate-worker interface. Candidate processes receive only
   candidate ID and numerical inputs; expected values and scoring remain in the
   evaluator process. Stdout and stderr have distinct byte caps and receipts. This
   is logical separation for inspected trusted code, not kernel isolation or an
   untrusted-code sandbox.
4. Public numerical fixtures remain development-only. Evaluation remains
   `development_candidate_only`, preserves the champion on any per-case regression,
   measures the configured relative-error target, and never changes model weights
   or certifies scientific/system capability.
5. The original workbench's 256 KiB output boundary is now explicitly documented
   as combined stdout+stderr; the protected holdout interface independently caps
   each stream.

## Exact execution evidence

- New regression suite: **5/5 PASS**.
- Repository/ledger-authentication subset after final binding: **11/11 PASS**.
- Affected targeted suite: **103/103 PASS**.
- Full repository gate: compile PASS and **144/144 PASS**.
- First protected run consumed a generated 30-case holdout, executed 168 bounded
  prediction calls, produced 30 wins, zero per-case regressions, measured relative
  error reduction `0.9736779797976947`, and continued the ledger from sequence 1
  to 2/head `22aa042ca48478833fce619520fbfce0d605c10a20eeb591e5308c6c51e5f79c`.
- After publishing that continuation into an exact temporary Git commit, a second
  run with the identical validation digest exited 1 before candidate execution:
  `validation set already consumed by institutional history`.
- A distinct fresh 30-case holdout then continued the same nonzero history from
  sequence 2 to 3/head `bd74ef8576bd287a215b71d04e961d3457ec7d0672d67c83bb2d3a4cc7e6f086`,
  with 30 wins, zero regressions and relative error reduction
  `0.9505069170829819`.

## Limits and falsification

The generated holdouts are analytical test data, not independent scientific data.
The separate process shares the host filesystem and therefore does not make
malicious candidate code safe. Git identities provide immutable repository
provenance, not signer authentication. The candidate must be rejected if an exact-
head review reproduces a history fork, accepts a reused validation digest, exposes
reference answers through the request payload, allows per-case regression, exceeds
time/output bounds, mutates model weights, performs promotion, or changes any
scientific/system gate.

No Phase 1, Safety, Vishnu, Mahesh, source-body, Metrology or freeze gate is promoted.
