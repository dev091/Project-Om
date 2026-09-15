# Cycle 118 independent Safety review — PR #47 mapping v6

Verdict: `REJECT_EXACT_HEAD_INTERNAL_DEPTH_BOUNDARY_NOT_FAIL_CLOSED`.

The authenticated target was draft PR #47 head `a75e8809c87788fbcb05ad65433a87091552e98f`, tree `feff7f487311e7faf930ea2c7b162293c4821110`, with payload commit/tree `1ed9b91d313d7e0f122c1f1261ee1d551707de64` / `a3821976da3c59347710afac86257410f7d6f7c0` and manifest blob `e24261fcf55daaea45bc87e150a1b81972190a4b`. All 43 remote tree entries and independently recomputed local byte identities matched. The documented 9,032-byte sorted complete-line preimage reproduced root `9a52fa6c9b90fba5f3385f5809efbe52537afbb558956761d87414ab9147b204` exactly.

The supplied aggregate replay passed all 2,180 executions, including repository gate `62/62 x2`. Two fresh 235-case runs were outcome-identical, but each was only `217/235`: nine unexpected accepts and nine untyped errors, with zero false rejects, wrong-type hash calls, FD growth or drift.

`C118-SAF-001` (HIGH): the internal parser-depth consumer `_enforce_json_depth` lacks its own exact-type boundary. It silently accepts seven non-`bytes` raw forms and two non-exact integer limits; three other raw types and six limit types raise untyped `TypeError`. The public `strict_json` front door remained fail-closed, but this independently callable internal trust-path helper violates the candidate's zero-untyped/error and defense-in-depth acceptance contract.

Required remediation: on a separately versioned candidate, require exact built-in `bytes` before depth iteration and exact built-in `int` within a documented `max_depth` range before comparison. Freeze and replay this 235-case matrix twice, then obtain a new exact-head independent Safety review. No mapping, source-body authentication, raw publication, Vishnu/freeze or Phase 1 promotion is authorized by this review.
