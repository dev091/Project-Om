# Cycle 67 independent Safety disposition — PR #27

**REJECT_RECEIPT_AUTHORITY_FIELDS_NOT_ISSUANCE_BOUND**

Frozen target: draft PR #27 at `d162807fc41e0f03d93275cf3555411589b9134e` (tree `f57eb56851d19b700ebcd97c8c4d8d2b5f042e74`, sole parent `c4e7964ff6f9f120e3d10a5eeb5e2b80122e3a6e`). Authenticated GitHub observations confirmed open, draft, unmerged, one commit, seven exact mode-100644 path/blob/byte bindings, and zero workflow runs.

## Findings

Retained fixed-state behavior passed: caller-selected fixed-policy inputs 3/3 rejected, missing external authority rejected, same semantic observation with a new timestamp rejected, coordinated journal+seal rollback rejected, deletion/reprovision rejected, and revocation remained rejected after marker deletion. The test-double positive control was accepted with no false reject.

A fresh receipt-integrity matrix found **10 unsafe accepts out of 19 invalid cases**. Nine authority fields on a legitimately issued observation (`tree`, `base`, `pull_request`, `repository_id`, `content_sha256`, `anchor_sha256`, `operations_commit`, `replay_generation`, and `observed_at`) could be changed with `object.__setattr__`; after recomputing the public package checksum, verification accepted every case. A freshly allocated package wrapper around the issued components was also accepted.

Root cause: observation verification binds object identity only to `semantic_digest`; it does not bind the complete issued field tuple. Package verification accepts a caller-recomputed unkeyed checksum and has no package issuance record. This contradicts the apparent retained public-forgery regression, which covers a wholly unissued observation but not mutation of a legitimately issued one.

## Test evidence

- focused: 13/13 PASS
- affected: 30/30 PASS
- full dependency-complete: 250/250 PASS
- startup: 3/3 PASS
- water: 30/30 PASS
- fresh independent matrix: invalid 19, rejected 9, unsafe accepted 10; controls 1/1 accepted; false rejects 0

Two incorrect full-suite discovery invocations are preserved in `setup-failures.txt`; the repository-documented command then passed 250/250. Green repository tests do not override the fresh rejection.

## Boundary and falsifier

No external authority was instantiated. The only positive control was an in-process atomic test double, so production durability and non-rollback behavior remain unverified. Four source bodies remain `UNAVAILABLE_UNVERIFIED`. Acceptance requires full-field controller issuance binding, package issuance binding, and a fresh exact-head matrix with zero unsafe accepts and zero false rejects. CI, deployment, scientific/physical capability, Vishnu, Mahesh, freeze, and Phase 1 acceptance are not inferred.

