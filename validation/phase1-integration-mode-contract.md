# Phase 1 integration-mode contract (draft)

This standalone candidate records the unresolved Cycle 196 integration decision without
creating an integration head or changing any frozen source carrier. It is based directly
on exact main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`; PR #122 is evidence input only.

## Decision boundary

Overall status is `REJECT_PENDING_INDEPENDENT_REVIEW`. Neither option is accepted.

| Option | Candidate identity | Evidence rule | Open risk |
|---|---|---|---|
| Direct ref | exact PR #122 commit/tree | only exact PR #122 evidence may carry; fresh integration receipt still required | required-check policy is unknown |
| Two-parent merge | new commit with ordered parents PR #3, PR #122 and exact PR #122 result tree | no evidence carries to the new commit | complete fresh tests and reviews required |

The machine-readable contract and six complete canonical blob manifests bind every
`path/mode/blob/size` tuple for main, PR #3, PR #105, PR #106, PR #107 and PR #122.
The historical PR #106 verifier and PR #122 sidecar verifier remain pinned to their own
detached commits and must not be relaxed.

## Assumptions and uncertainty

- Git commit/tree/blob identities and the embedded canonical manifests are repository
  observations, not source-body authentication.
- Branch-protection and required-check configuration remain unavailable, so merge
  enforceability is epistemically unresolved.
- Green software checks cannot grant Vishnu, Mahesh, scientific or physical authority.

## Preserved alternatives and dissent

The direct-ref option preserves exact PR #122 identity. The two-parent option creates a
new integration identity and therefore requires entirely fresh evidence. Safety,
Metrology and Synthesis disagreement is preserved verbatim in the JSON contract.

## Falsification and next step

Any identity mismatch, truncated manifest, undeclared overlap, skipped check, historical
assertion relaxation, or gate promotion falsifies the packet. Independent Safety and
Metrology must review this exact contract head before any integration branch is created.
