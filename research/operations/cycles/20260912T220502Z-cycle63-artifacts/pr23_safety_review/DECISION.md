# PR #23 independent Safety decision

Target: `dev091/Project-Om` PR #23 at exact head `d0f9a79ceeb432d2b53dc353dd98d05acccd00d1`, tree `effeca3939e270f308dd1e1d5533c3ae21ebabef`, parent `7ed090e40f0c3afd0246f72adfc92556e2c6ba39`.

## Dispositions

- **B02/B03 filesystem gate: PASS.** Targeted matrix 32/32 rejected with 3/3 controls; historical 54/54 rejected; implementation 15/15 rejected with 6/6 controls; the strict filesystem/Git-environment subset of the independent matrix rejected 41/41; a distinct fresh filesystem matrix rejected 38/38 with 3/3 controls. Across these matrices there were zero unsafe B02/B03 accepts and zero false rejects.
- **B01 two-layer external binding: REJECT.** The authenticated live connector tuple rechecked at 2026-09-12T22:17:07.186Z remained exact for PR #23. The repository-backed local loader stayed `LOCAL_CONSISTENCY_PENDING_REMOTE_AUTH`, as required, but its authority receipt embeds `pull_request: 22`. Exact aggregation against live `pull_request: 23` therefore returned `MISMATCH_REJECTED`. The four local-only authority substitution cases R01/R02/R03/R08 remained unsafe when viewed without the remote layer; the aggregator rejected 15/15 stale/substituted/moving remote observations and did not promote the mismatched positive pair.
- **Overall/Phase 1: REJECT / IN_PROGRESS.** Vishnu/freeze remains `REJECTED`; Mahesh remains `DIGITAL_ONLY`. Four historical source bodies remain `UNAVAILABLE_UNVERIFIED`. No scientific capability or physical execution is certified.

## Exact execution evidence

Focused tests passed 15/15, affected tests 36/36, full suite 235/235, startup 3/3, and water tests 13/13. The 7,424-byte water output was byte-identical to the checked-in reference with SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.

GitHub reported no workflow runs for the exact head; CI did not run. Green local tests do not override the B01 rejection or certify science.

## Failure preservation and remediation

The first replay harness used a symlinked repository root and was correctly rejected; its dirty fixture is preserved under `work/`. One diagnosed retry used the non-symlink `exact-work/` checkout at the same frozen head. No further retry or remediation was attempted.

Next ready action: publish an immutable repository-backed authority that names PR #23 itself while retaining the exact head/tree/base/path-mode/blob tuple, then perform a new independent live two-layer aggregation before Metrology.
