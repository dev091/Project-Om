# Cycle136 repository-backed manifest verifier v5 candidate

Verdict: PASS_BOUNDED_CANDIDATE_REQUIRES_INDEPENDENT_REVIEWS.

PR #64 remains rejected. Its Cycle135 challenge set was authenticated and reproduced twice: 23 fresh challenges per run produced 21 unsafe accepts and two untyped errors; the Metrology extra-LF, duplicate, omission and reversed-order accepts were included.

Verifier-v5 removes the caller-supplied mapping authority. It parses exactly one UTF-8 JSON value with one terminal LF, rejects duplicate keys and non-finite numbers, enforces closed schemas and exact built-in primitive types, validates sorted unique safe scoped paths, derives the complete payload set and immutable bytes from Git, binds the exact PR #64 parent commit/tree, validates payload commit/tree ancestry, and requires the repository head to be a manifest-only child of the payload commit with bytes exactly equal to the raw manifest. The retained verifier-v3 bounded process and pinned executable controls remain in force.

Fresh v5 results in each of two environments: 13/13 unit tests and 23/23 typed challenge rejections; unsafe accepts, untyped errors and drift were zero. Retained suites per environment were 19/19 verifier, 88/88 focused integration/workbench/mapping, 26/26 root contract, 3/3 startup and 358/358 full repository. Compileall exited zero and direct real-Git verification passed with 233 entries from three sources in both environments.

Three initial unsupported/non-exact-host failures are preserved with one diagnosed recovery using existing supported environments and the authenticated exact checkout. No network dependency install was performed.

Phase 1 remains IN_PROGRESS; authenticated external bodies remain 0/4; promotions remain zero. This candidate is not merged or certified and requires fresh independent Safety and Metrology review of the frozen published head.
