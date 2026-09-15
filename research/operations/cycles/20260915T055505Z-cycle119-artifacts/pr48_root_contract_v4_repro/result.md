# Cycle 119 independent reproducibility review — PR #48

## Verdict

**PASS_BOUNDED_EXACT_HEAD_REPRODUCIBILITY_WITH_DOCUMENTATION_CORRECTION**

Frozen draft PR #48 head `60e92f7e88773319335c8875dd365c355a317f9b` and tree `6c18bea62c9a705c30e83941a88e7561227ed2ba` were authenticated before and after execution. Payload commit/tree `ba70a7aba548679260427d5c990b9815f89b5d64` / `40e7c5417cdd9d89b80b1fd542d19f3b00f36e3e` and manifest blob `707fb8e4e2cf13dd2a2a784a2d3984264c254d1b` remained fixed.

All 23 root-covered payload bodies matched exact Git blob SHA-1, SHA-256, and byte size. Their 3,931-byte sorted line preimage independently recomputed outer root `0d60d33ef3fdb241366f36f2155617a70d5ade1df77376e66447d397d451485c`. The historical five-entry compact-JSON preimage remained exactly 1,277 bytes with root `bf474cfb53d686fdd635291c92b22747dbb61c330ae89533e1ea0ae24a75b856`.

The supplied suite was independently reconstructed from exact Git blobs and replayed across two checkout paths, Python 3.12.14 and 3.12.3, hash seeds, locales, time zones, and ordering variations. Supplied 517 executions reproduced, the repository gate was repeated for another 147/147 pass, and 26 fresh limit/type/cleanup executions passed: **690/690 total**. Semantic receipts were byte-identical across environments. Raw runner logs varied only in measured elapsed time; the normalized semantic receipt was identical.

Fresh checks exercised exact-limit and limit+1 stdout/stderr, concurrent full streams, repeated mixed overflow, silent timeout, typed public inputs, FD stability, and process cleanup. Unexpected accepts, false rejects, untyped errors, oversize retention, FD growth, and semantic drift were all zero. The 2 MiB producer remains bounded to at most 16,384 retained bytes per stream before typed rejection.

## Documentation correction

`C119-REP-DOC-001` (LOW): the outer root covers **23 payload entries**. The separately published manifest is the 24th artifact and is intentionally not self-included. “24-payload root” should be written as “23 root-covered payloads plus manifest” to avoid ambiguity. This does not change any bytes or root.

The alternate system Python repository-gate attempt failed because its environment lacked `typing_extensions` and `yaml`; the failure is retained verbatim and was not counted as a candidate defect. The supported dependency environment passed 147/147 twice.

No source modification, merge, scientific promotion, authority consumption, or Phase 1 gate promotion was performed.
