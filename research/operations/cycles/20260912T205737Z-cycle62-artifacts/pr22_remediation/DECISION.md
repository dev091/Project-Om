# Cycle 62 PR22-B01-B03 remediation decision

Decision: **BLOCKED — no source candidate published**.

The exact PR #22 head `7ed090e40f0c3afd0246f72adfc92556e2c6ba39`
and Cycle 61 rejection were authenticated through the repository connector. The
preserved 49-case independent matrix was replayed on that checkout: 33 invalid
cases rejected, 16 were unsafe accepts, all 8 controls accepted, and there were
no false rejects. Historical cases remained 54/54 rejected and the implementation
matrix remained 15/15 rejected.

PR22-B01 cannot be closed by any honest offline/local-Git-only change available
to this task. A local actor can create commits, refs, parent relationships,
canonical-looking origins, and authority JSON that claim any PR number. The
Cycle 61 replay demonstrates this directly in R01, R02, R03, and R08. Git object
identity proves content identity, not that GitHub published that object under an
exact pull-request number.

An exact candidate commit cannot simply pin an authority commit that itself names
the exact candidate commit: each hash depends on the other, creating a circular
identity requirement. The two non-circular trustworthy designs are unavailable:

1. Verify the exact GitHub PR/revision/tree/parent through an authenticated remote
   service at load time. The repository Python loader has no authorized remote
   connector boundary, and caller-provided response bytes/flags are not authority.
2. Verify a detached attestation over repository, PR number, revision, tree, parent,
   and trusted path modes using a public key pinned before the candidate. No such
   pre-pinned key/attestor exists, and new credentials/signing keys are out of scope.

PR22-B02 and PR22-B03 are locally fixable (descriptor-relative `O_NOFOLLOW`
component traversal plus working executable-bit comparison to Git mode), but
publishing only those changes would knowingly leave the authority gate unsafe.
Per the acceptance contract, no weakened or partial draft candidate was created.

Four external source bodies remain `UNAVAILABLE_UNVERIFIED`. This run certifies
neither scientific capability nor physical execution.
