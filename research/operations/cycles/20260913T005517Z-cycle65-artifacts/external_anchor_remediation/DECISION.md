# Cycle 65 external-anchor remediation decision

**CANDIDATE_ONLY — independent Safety review required.**

Draft PR #26 at exact head `c4e7964ff6f9f120e3d10a5eeb5e2b80122e3a6e`
is a single direct child of rejected PR #25 head
`fdaa0f56a02fcbad330c4a1c5e3ac3e80382be24`. Its exact tree is
`e947fbc6b3fde525bfaa475831ab52b65df54c37`; eight paths changed, all mode
`100644`.

The candidate replaces candidate-issued signing authority with the pre-existing
Cycle 64 operations provenance blob (Git blob `45ef512d...`, 1,796 bytes,
SHA-256 `ce1f7516...`). It pins repository ID/full name, PR, head/tree/base,
state/draft/merged, exact integer counts, and path/blob/mode/byte tuples. The
production Brahma evidence adapter now composes local package verification with
a native connector observation and a pre-provisioned controller state root.
Replay/revocation state fails closed for deletion, unprovisioned root switching,
rollback and ancestor symlinks. No private signing key, API key, access token or
candidate-generated custom attestation is present.

On the exact published head, the Cycle 63 matrix rejected 36/36 invalid cases
and the Cycle 64 matrix rejected 36/36, with zero unsafe accepts. One valid
native connector-format control was accepted without a custom attestation.
Focused tests passed 7/7, affected 24/24, full 244/244, startup 3/3, and water
30/30. Two 7,424-byte water outputs were byte-identical at SHA-256
`9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.

Failures from the initial focused test and exact-checkout environment setup are
retained. Four external source bodies remain `UNAVAILABLE_UNVERIFIED`.

This is software implementation evidence only. No CI run, scientific or
physical capability, Vishnu, Mahesh, freeze, or Phase 1 certification is
claimed. Falsification conditions include any accepted mutation of the pinned
identity/path tuple, acceptance after state deletion/root switch/rollback,
acceptance through an ancestor symlink, a native-control false reject, a changed
published head/tree/parent, or a non-identical water replay.

