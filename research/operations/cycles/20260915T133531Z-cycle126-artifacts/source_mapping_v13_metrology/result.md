# PR #55 mapping v13 — independent Metrology review

Verdict: `PASS_BOUNDED_CANONICAL_REPRODUCIBILITY`

Frozen target PR #55 head `496535934638c168f0ff3da978c2b9ebf1912019`, tree `44f9051c2d6716b1abbf7f7164feb50e22e36660`, manifest blob `484ec3b8655d5444c8744d8ba88263a5cc1e97b6`.

- GitHub commit/tree and all 24/24 manifest path blob identities were authenticated at the frozen head. Local bytes independently matched each declared byte count, SHA-256 and Git blob SHA-1.
- Exact UTF-8 path ordering, lexical-key compact JSON and one-LF framing independently recomputed a 6,211-byte preimage with root `bfad9f1dcec6e7b4a34486099aba4d66f6fb6e90c3260468f6b3daf1dec50ec6`; target output matched exactly in both environments.
- Two clean materializations used hash seeds 0 and 733, locale `C.UTF-8`, and timezones UTC and Pacific/Kiritimati. Each passed v12 `10/10`, v13 `12/12`, boundary `8/8`, retained mapping `3,328/3,328` component executions and `4,014/4,014` observed assertions, retained Safety `339/339`, and repository `101/101`.
- Declared retained arithmetic reproduced exactly: `2714 + 19*2 + 260*2 + (71-63)*2 + 20*2 = 3328`. Separate command-level replay totaled 3,798 non-deduplicated case executions per environment (`10 + 12 + 8 + 3328 + 339 + 101`), or 7,596 across both.
- Fresh per-environment probes passed 240/240 input permutations, 4/4 invalid framing/order negatives, and 8/8 exact-key call-order rejects. No target-side hostile hash or equality method ran.
- Identity/root/preimage/count mismatch, unexpected accept, false reject, untyped error, wrong-type hash, hostile hash/equality call, outcome/classification/output drift, and retry counters were all zero. Canonical receipts were byte-identical after excluding intentionally different environment labels; raw repository logs differed only in elapsed time and normalized identically.

This is a bounded digital reproducibility verdict only. It does not replace the independent Safety decision, authenticate missing external source bodies, certify scientific or institutional capability, authorize publication, merge, or promotion. Prior rejections remain historical evidence; acquisitions and authenticated bodies remain `0/4`; Phase 1 remains `IN_PROGRESS`.
