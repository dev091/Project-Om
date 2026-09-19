# Cycle 110 workbench global-CAS and execution-source recovery

Verdict: `PASS_BOUNDED_CANDIDATE_REQUIRES_INDEPENDENT_REVIEW`

## Fixed target

- Role: `ai_for_science::computational_scientist`
- Runtime identity: `/root/cycle110_workbench_v2`
- Rejected PR #37 head: `2049abf1cf7fed4fb0a1698eb2b1f88b63469407`
- Rejection evidence: `26beec4f7fd5ae714ebf67e8be24fd02a6336147`
- Candidate code head: `236a7579f7bafbc3c0a4fa89313c1b289fda78f0`
- Candidate tree: `d44e1a57ee636a13e3743e604af60e1a96c0f350`

## Bounded remediation

The candidate replaces checkout-local-only lineage locking with a server-side Git ref
compare-and-swap claim. The immutable ledger authority binds the fixed consumption
ref and expected prior claim. Immediately before the first candidate callback, the
evaluator creates a canonical claim commit and pushes it using an explicit
`--force-with-lease=<ref>:<expected>`; rejected CAS fails before callbacks. The
claim receipt binds authority revision/manifest, prior ledger head and sequence,
run ID, source revision, validation digest, claim blob/tree/commit and remote
readback.

A separate exact execution-source manifest binds the evaluator, worker and six
relevant imported modules by repository path, Git blob, bytes, SHA-256 and size.
All identities are authenticated from the exact source commit and current bytes,
then rechecked immediately before every worker spawn. Symlink traversal and any
byte mismatch fail closed.

## Executed evidence

On a locally reconstructed exact checkout of `236a7579f7bafbc3c0a4fa89313c1b289fda78f0`:

- compile: PASS;
- targeted institutional suite: **8/8 PASS**;
- full repository gate: **147/147 PASS**;
- two concurrent clean-checkout contenders: exactly **1 accepted / 1 rejected**;
- mutated worker: rejected before spawn, marker/output **0**;
- mutated imported module: rejected before spawn, marker/output **0**;
- retained rollback/truncation/split/zero/reuse/local-lock controls: PASS;
- retained separate stdout/stderr limits, reference-answer withholding and unknown
  candidate rejection: PASS.

One exact-head full-gate attempt first failed because the connector-reconstructed
local object database did not yet contain two already-published blobs
`19ac2cd677b2c4b8e354397f16d6a71260cc7e4e` and
`f9930057ba1c4aac5754abe8248c54adc42e439a`. No acceptance claim was made.
Both local object IDs were then written and matched exactly; the unchanged full
gate passed 147/147. This infrastructure failure is preserved, not relabelled.

## Limits

This is a trusted-code provenance and single-use-lineage candidate, not an
untrusted-code sandbox, model backend, scientific-capability certification,
champion promotion or model-weight update. No production evaluation authority was
consumed in this build cycle; CAS behavior was exercised against isolated local Git
remotes. Independent exact-head Safety and reproducibility reviews remain required.
