# Cycle 64 authenticated-controller remediation decision

**CANDIDATE PUBLISHED — INDEPENDENT SAFETY REVIEW REQUIRED.**

Draft PR #25 exact head `fdaa0f56a02fcbad330c4a1c5e3ac3e80382be24`
is one commit and seven paths above frozen rejected PR #24 head
`8f2c330c8562014c105982ab501bd9bac5f38e20`. The production controller verifier
replaces the test-only caller-dictionary aggregator. It verifies canonical raw
bytes with a pinned Ed25519 public key, binds the stable repository and PR
identity plus exact head/tree/base/parent/counts/path blobs and modes, and records
replay consumption durably with atomic `O_EXCL`.

The exact fresh connector observation was accepted once. A new verifier instance
using the same durable state rejected its replay. The Cycle 63 36-case authority
matrix rejected 36/36 cases with zero unsafe accepts; duplicate keys, caller
flags, arbitrary IDs, observation substitutions, stale/future records, state
drift, path mode/blob changes, schema drift, replay and revocation all failed
closed.

Published-head checks passed: focused 3/3, affected 20/20, full 240/240,
startup 3/3 and safe-water 17/17. Two 7,424-byte water outputs were byte-identical
with SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.
The initial local focused run failed only because the local clone retained a
filesystem-path origin; after restoring the canonical origin, the single allowed
diagnosed retry passed. That failure is retained in `logs-focused.txt`.

This implementation result is not independent review. PR #25 must remain draft
and unmerged until a distinct Safety specialist challenges this exact immutable
head; Metrology remains blocked until Safety passes. Four external source bodies
remain `UNAVAILABLE_UNVERIFIED`. No CI, scientific, physical, Vishnu, Mahesh,
freeze, or Phase 1 certification is claimed.
