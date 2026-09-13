# PR #28 issuance-binding candidate

Decision: `FAIL_CLOSED_CANDIDATE_ONLY_INDEPENDENT_REVIEW_REQUIRED`.

The exact PR #27 Safety failure was reproduced before code changes: 10 of 19 invalid cases were accepted. The recovery binds all 13 authority-bearing fields of each observation receipt to a verifier-owned issuance snapshot and separately binds the composed package object, exact component identities, and full payload digest to composition-root issuance. A caller-recomputed unkeyed checksum no longer authenticates either object.

On the published tree, the same 19-case matrix rejected all 19 invalid cases, accepted the one valid control, and had zero unsafe accepts and zero false rejects. Focused, affected, full, startup, safe-water, and reference suites passed. Two water outputs were byte-identical.

The trust boundary remains bounded: registries are process-local; the positive path used a test double; and no external monotonic authority was deployed. Missing authority still fails closed. Four source bodies remain `UNAVAILABLE_UNVERIFIED`. A fresh independent Safety review must evaluate exact PR #28 before Metrology. No CI, deployment, scientific/physical capability, Vishnu, Mahesh, freeze, or Phase 1 acceptance is claimed.
