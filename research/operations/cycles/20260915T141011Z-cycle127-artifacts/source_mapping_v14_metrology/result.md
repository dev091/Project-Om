# PR #56 mapping v14 — independent Metrology review

Verdict: `PASS_BOUNDED_CANONICAL_REPRODUCIBILITY`

Frozen target PR #56 head `f768a39c4a12ffb1e8f7f05a6d77c0158ab20cfd`, tree `d98cd424b925f3830664f17e48ed4db6600ec32a`, manifest blob `edda906ffe56fe83fcb8473e61a78c67e720da2b`.

- GitHub commit/tree and all `26/26` manifest path blob identities were authenticated at the frozen head. Local bytes independently matched each declared byte count, SHA-256 and Git blob SHA-1.
- Exact UTF-8 path ordering, lexical-key compact JSON and one-LF framing independently recomputed a 6,703-byte preimage with root `80423a0868f4e394eb5d7348c18c1edec31eaa04ce18b70b491321921735796e`; target output matched exactly in both environments.
- Two clean materializations used hash seeds 0 and 733, locale `C.UTF-8`, and timezones UTC and Pacific/Kiritimati. Each passed v12 `10/10`, v13 `12/12`, v14 `17/17`, boundary `32/32`, retained mapping `3,328/3,328` component executions and `4,014/4,014` observed assertions, retained Safety `339/339`, and repository `118/118`.
- Retained arithmetic reproduced exactly: `2714 + 19*2 + 260*2 + (71-63)*2 + 20*2 = 3328`. Separate command-level replay totaled 3,856 non-deduplicated case executions per environment (`10 + 12 + 17 + 32 + 3328 + 339 + 118`), or 7,712 across both.
- Fresh per-environment probes passed `256/256` input permutations, `4/4` invalid framing/order negatives, `37/37` path-policy classifications, `7/7` valid NFC Unicode/case-distinct paths, `8/8` exact-key call-order rejects, and `35/35` portable-policy rejections before Unicode normalization or `PurePosixPath` callbacks.
- Identity/root/preimage/count mismatch, unexpected accept, false reject, untyped error, wrong-type hash, hostile hash/equality call, outcome/classification/output drift counters were all zero. Canonical fresh receipts, boundary receipts, retained-Safety receipts and normalized repository logs were byte-identical across environments.
- The initial reviewer expectation assigned raw `a/../b` to the repository-relative class. The target correctly rejected it earlier under the declared trailing-dot/space policy because portable validation precedes path canonicalization. Both initial failure receipts were preserved; one diagnosed reviewer-only correction was made, with no target change.

This is a bounded digital reproducibility verdict only. It does not replace the independent Safety decision, authenticate missing external source bodies, certify scientific or institutional capability, authorize publication, merge, or promotion. Prior rejections remain historical evidence; acquisitions and authenticated bodies remain `0/4`; Phase 1 remains `IN_PROGRESS`.
