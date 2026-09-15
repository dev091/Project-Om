# Cycle 115 source mapping v5 candidate

Verdict: `PASS_BOUNDED_MAPPING_ONLY_V5_CANDIDATE_PENDING_INDEPENDENT_EXACT_HEAD_SAFETY`.

This separately versioned recovery closes published finding `C114-SAF-001`. Every public raw-byte entry point in `src/council/source_mapping.py` was audited. `validate_mapping`, `strict_json`, and now `git_blob_sha1` enforce exact built-in `bytes`; the helper rejects bytearray, memoryview, bytes subclasses and ordinary wrong types before length, concatenation, parsing or hashing. The 18-case instrumented boundary probe observed zero wrong-type SHA-1/SHA-256 invocations.

Acceptance evidence is 1,908 successful executions: focused 104/104 x2, retained 17/17 x2, frozen 217/217 x2, frozen 295/295 x2, frozen Cycle 114 Safety 252/252 x2, pre-hash 18/18, and repository gate 60/60 x2 on the existing supported environment. Unsafe accepts, false rejects, untyped errors, FD delta, outcome drift and classification drift are zero. Default-host missing-`fastapi` failures and two diagnosed harness invocation/setup failures remain preserved.

The mapping document retains the reviewed authority path and four identity-only mappings. Publisher-authenticated first acquisitions, independent second acquisitions and authenticated source bodies remain 0/4. Raw bodies published and gate promotions remain zero. Phase 1 stays `IN_PROGRESS`; independent Safety must authenticate and challenge the exact manifest-last head before Metrology.
