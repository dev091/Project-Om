# PR #25 independent Safety decision

**REJECT** exact head `fdaa0f56a02fcbad330c4a1c5e3ac3e80382be24`.

The candidate improves strict JSON, exact repository/PR/path binding, signature
verification and same-state atomic replay handling, but it does not establish an
independent authentication authority. The Ed25519 public key, key ID, identity
policy and verifier are introduced together in the candidate commit; no
pre-existing immutable operations/repository record or connector-native
signature binds that key to GitHub. Exact-head source search also found no
production evidence-path consumer of `TrustedPrObservationVerifier`: the only
external imports are tests and a test compatibility re-export.

The independent fresh matrix therefore found **8 unsafe accepts in 36 invalid
cases** (**28/36 rejected**): self-issued key/signature, runtime pin substitution,
float count coercion (two cases), replay after durable-state deletion or root
switch, revocation deletion, and parent-directory symlink state. The same-state
two-thread race behaved safely (one accept, one replay reject). A live,
authenticated GitHub connector re-confirmed the exact open/draft/unmerged PR
identity, but it does not emit the candidate's self-defined Ed25519 attestation;
the fresh exact connector control was therefore **0/1 accepted (one false
reject)**. Candidate test-fixture replay still rejected Cycle 63's 36/36 cases,
but that test uses a deterministic unit key and caller-supplied constructor and
cannot authenticate an external connector.

Exact-head software checks passed: focused **3/3**, affected **20/20**, full
**240/240**, startup **3/3**, and safe-water **17/17**. Two **7,424-byte** water
outputs were byte-identical with SHA-256
`9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.
These results do not clear the authority failure.

Metrology remains blocked. Four external source bodies remain
`UNAVAILABLE_UNVERIFIED`; Phase 1 remains `IN_PROGRESS`, Vishnu/freeze remains
`REJECTED`, and Mahesh remains `DIGITAL_ONLY`. No CI run, scientific capability,
physical execution, or Phase 1 certification is claimed.

Required remediation: establish a pre-existing, immutable operations-backed
connector/key authority and a real production adapter; remove caller-selected
signer and replay-state authority; make replay/revocation state fail closed under
deletion, root switching and ancestor symlinks; reject non-integer count types;
then run a new exact-head independent Safety challenge.
