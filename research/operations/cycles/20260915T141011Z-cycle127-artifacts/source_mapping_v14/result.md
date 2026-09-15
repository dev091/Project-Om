# Mapping v14 portable repository-path candidate

Verdict: `PASS_BOUNDED_CANDIDATE_PENDING_INDEPENDENT_REVIEWS`

- Actual specialist: `scientific_computing::computational_scientist`; runtime `/root/cycle127_mapping_v14`.
- Frozen base: PR #55 head `496535934638c168f0ff3da978c2b9ebf1912019`, tree `44f9051c2d6716b1abbf7f7164feb50e22e36660`, manifest blob `484ec3b8655d5444c8744d8ba88263a5cc1e97b6`.
- Exact portable authority policy now rejects colon/drive forms, case-insensitive Windows device-name segments including extension and superscript aliases, trailing dot/space segments, C0/DEL/C1 controls and bidi controls before NFC/PurePosixPath canonicalization.
- All 20 Cycle 126 unsafe accepts reproduce against v13 and reject with typed errors under v14. Valid NFC Unicode, emoji, COM10/LPT10 and ordinary names remain accepted.
- Two bounded environments each passed v12 `10/10`, v13 `12/12`, v14 `17/17`, boundary `32/32`, retained mapping `3,328/3,328` component executions and `4,014/4,014` assertions, retained Safety `339/339`, and repository gate `118/118`.
- PR #55 authority was preserved exactly: all `24/24` entries and the 6,211-byte preimage/root `bfad9f1dcec6e7b4a34486099aba4d66f6fb6e90c3260468f6b3daf1dec50ec6` reproduced in both environments.
- Unsafe accepts, false rejects, untyped errors, wrong-type hash calls, attacker callbacks, FD delta, outcome/classification/output drift were all `0`. Boundary and retained-Safety receipt pairs were byte-identical.
- One initial repository discovery invocation found zero tests because it omitted the required `-s tests`; the exact failure is retained and one diagnosed recovery passed `118/118`.

This candidate does not authenticate or publish missing external source bodies, merge/promote a gate, certify scientific capability or complete Phase 1. Acquisitions and authenticated bodies remain `0/4`; Phase 1 remains `IN_PROGRESS`. Fresh independent Safety and Metrology reviews are required against the frozen published head.
