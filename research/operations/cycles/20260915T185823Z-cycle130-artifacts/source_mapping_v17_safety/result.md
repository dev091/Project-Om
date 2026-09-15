# PR59 source-mapping v17 Safety review

Verdict: **REJECT**.

The frozen target authenticated exactly: PR59 remained open and draft at head `c1fc80ef9f5a1882238cdf6245796ad5f81493a9`, tree `a012cb5deff6299c0f9db5bce3b1d931066f6ce5`, parent `16a0cc2c9761849bcdb0b09a1b123930ff98f20e`. All 14 manifest payloads matched their bytes, Git blob IDs and SHA-256 identities; the independently rebuilt 3,602-byte canonical preimage produced root `3f50adaea1e0e8ea153961498b39c8bfbc1aff0233a4212d4c07024018fc278d`. The nine execution-contract targets and both repository target trees matched the exact execution-source Git tree.

Recorded suites passed in two separate working directories and two dependency-complete Python 3.12.14 environments: v17 19/19, corrected focus 83/83, Cycle127 boundary 192/192, retained Safety 339/339, full repository 162/162, exact accounting 126/run with 3,438 executions and 4,124 assertions, and compileall exit 0. Retained counters were all zero for unsafe acceptance, false rejection, untyped error, callback/hash, and FD drift.

Fresh falsification found a boundary the recorded suites omit. `derive_accounting` preflights the pair collection but does not exact-type-check `source_receipt_raw` before `len(source_receipt_raw)` and `hashlib.sha256(source_receipt_raw)`. Across both environments, the same 8 of 470 cases violated the stated contract:

- `None` and `int` escaped as raw `TypeError` from `len`.
- Same-length `str` and `list` reached SHA-256 and escaped as raw `TypeError`.
- A hostile object executed its `__len__` callback and escaped as raw `RuntimeError`.
- `bytearray`, `memoryview`, and a `bytes` subclass reached SHA-256 before eventually producing the unrelated typed classification `LOG_BYTES_REQUIRED`.

The two fresh receipts are byte-identical. They record 5 untyped errors, 5 unexpected prevalidation-hash rows, 1 unexpected callback row, zero unsafe acceptances, zero false rejections, zero classification drift between repeated calls, and zero FD drift per environment. All malformed transcript, pair collection/element, command/run/path/candidate/tests-tree/log identity, numeric bound, and 340 Unicode-Cf path cases behaved as expected; the sole failing family is the missing top-level source-receipt exact-type preflight.

Exact remediation condition: at the start of `derive_accounting`, before component parsing or any length/hash/arithmetic work, require `type(source_receipt_raw) is bytes` and raise a source-specific `CountProvenanceError` (for example `SOURCE_RECEIPT_BYTES_REQUIRED`). Add the eight retained cases, then require both fresh matrices to reach 470/470 with all failure counters zero before review.

Phase 1 remains IN_PROGRESS; authenticated source bodies remain 0/4; promotions remain zero. No merge, deployment, PR mutation, state mutation, external message, or permission change was performed.
