# Phase 1 repository-backed integration-mode contract (draft)

This fresh main-based candidate repairs the Cycle 197 contract-verification gap. It
does not create an integration head, modify PR #122, or accept either topology.
The decision remains `REJECT_PENDING_INDEPENDENT_REVIEW` and the authority remains
`NON_AUTHENTICATING`.

## Repository-backed boundary

The dedicated verifier treats contract fields as claims, not authority. It resolves
each declared Git commit from the repository object database, checks its ordered
parents and root tree, reconstructs the complete recursive blob manifest, and requires
byte-for-byte equality with the pinned canonical manifest. It recomputes each manifest's
Git blob identity, byte count and SHA-256 digest.

The exact candidate commit is supplied by the pull-request event. The verifier requires
that it directly parent exact main, contains only the eleven declared additive paths,
and contains the byte-pinned verifier and workflow. Its deterministic receipt binds the
candidate, all six subjects, verifier, workflow, executable bytes, platform and GitHub
run identity. The workflow executes two hash seeds and uploads the receipt plus an exact
input archive; these artifacts remain non-authoritative review evidence.

## Closed-schema attacks retained as regressions

- Nonexistent all-zero commit/tree records fail because every identifier must resolve
  to a repository object and reproduce exact parents/tree/manifest.
- A replaced or trivial always-pass verifier fails the candidate-tree and worktree blob
  binding. Duplicate JSON keys, unknown top-level keys and unsafe paths also fail closed.
- Repository manifests cannot be truncated: equality is against `git ls-tree -r -l` for
  the exact commit, not against caller-supplied counts alone.

## Assumptions and limits

Git identities establish repository byte provenance, not publisher authentication or
scientific correctness. GitHub-hosted execution and its recorded CPython executable are
observed runtime evidence, not a hermetic hardware or operating-system proof. Independent
Safety and Metrology must challenge the exact frozen head and artifact before any carrier
decision. Green CI does not grant Vishnu, extend Mahesh beyond `DIGITAL_ONLY`, complete
Phase 1, or authorize physical execution.

PR #123's shallow-checkout failure, PR #124's self-consistent false-record/unbound-
verifier rejection, and PR #125's redundant unauthenticated private fetch failure remain
negative evidence; none is rewritten or relabelled.
