# PR #26 independent Metrology decision

**REJECT — bounded reproducibility/state-integrity acceptance is not met.**

The exact draft PR #26 head `c4e7964ff6f9f120e3d10a5eeb5e2b80122e3a6e`
(tree `e947fbc6b3fde525bfaa475831ab52b65df54c37`, sole parent
`fdaa0f56a02fcbad330c4a1c5e3ac3e80382be24`) remained the review target. All
eight remote paths, blobs, modes and byte counts were independently matched, the
pre-existing 1,796-byte operations anchor was matched to Git blob `45ef512d...`
and SHA-256 `ce1f7516...`, and all 30 implementation artifacts verified against
their manifest.

Two isolated exact-head replays agreed. In each, the Cycle 63 and Cycle 64
matrices rejected 36/36 invalid cases; the valid native control was accepted;
restart replay was rejected; and an eight-process race produced exactly one
accept and seven replay rejections. Focused tests passed 7/7, affected 24/24,
full 244/244, startup 3/3 and water 30/30 in each checkout. Four independently
generated 7,424-byte water outputs were byte-identical at SHA-256
`9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.

However, two independently added state attacks were unsafe in both replays:

1. Restoring `journal.json` and `seal.json` together to their deterministic empty
   state allowed the already accepted observation to be accepted again.
2. Switching from one provisioned absolute state root to a separately
   provisioned root also allowed the same observation again. The production
   adapter accepts a caller-selected `controller_state_root`, while the bootstrap
   state is publicly reconstructable.

Thus the local seal detects one-file deletion and inconsistent rollback, but it
does not establish monotonic state outside its own mutable rollback domain.
`PR26-M01` and `PR26-M02` are blocking falsifications of the stated rollback and
root-switch guarantees. Green repository tests do not override them.

Required recovery: remove caller-selected production state roots, bind the
composition root to controller-owned state, and use an externally anchored or
otherwise non-rollbackable monotonic generation/epoch. Replay both new attacks,
both 36-case matrices, restart/revocation/race controls and the full repository
gate before any independent acceptance.

Four external source bodies remain `UNAVAILABLE_UNVERIFIED`. No CI, scientific,
physical, Vishnu, Mahesh, freeze or Phase 1 claim is made.
