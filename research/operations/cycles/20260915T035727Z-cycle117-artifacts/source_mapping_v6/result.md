# Cycle 117 mapping v6 candidate

Verdict: `PASS_BOUNDED_MAPPING_ONLY_V6_CANDIDATE_PENDING_INDEPENDENT_REVIEWS`.

The v6 remediation is based on rejected PR #45 head
`5be0fe515b4ef2a7be862602d7d3b5ff4685a28e` and preserves all Cycle 116
Safety and Metrology findings. It enforces exact built-in bytes inside the
internal identity verifier before length or hashing, validates `max_bytes` as
an exact built-in integer in the range 1..1,000,000, and applies a lexical
64-level structural-depth check before the recursive JSON decoder.

Acceptance executed 2,180/2,180 cases: focused 121/121 x2, retained 17/17 x2,
frozen 217/217 x2, frozen 295/295 x2, frozen 252/252 x2, pre-hash 18/18,
frozen Safety 117/117 x2, and repository gate 62/62 x2. Unsafe accepts, false
rejects, untyped errors, wrong-type hash calls, file-descriptor delta,
outcome drift and classification drift were all zero. Repeated receipts and
canonical command logs are byte-identical. A first runner-finalization
invocation with the wrong historical CLI arity is preserved and was corrected
once before the successful bounded run.

The payload manifest is written last over an explicit eligible set using
lexicographically sorted complete lines
`path NUL git_blob NUL bytes NUL sha256 LF`. Host-only repository,
environment, interpreter and elapsed-time fields are canonicalized before
root coverage.

This candidate establishes mapping logic only. Publisher authentication,
independent acquisition and authenticated source bodies remain 0/4; raw body
publication and gate promotion remain zero; Phase 1 remains `IN_PROGRESS`.
