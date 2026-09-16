# Cycle143 independent Metrology review — PR #72

## Decision

**REJECT.** Frozen draft PR #72 remained open, draft and unmerged at exact head `a96abaa8d78be778b932f1052919a71ae0663a84`, tree `7ee2bb2901fd2801291347157a9bc4d2779643c2`. The source/test remediation is functionally green, but its manifest-last publication is not a valid or reproducible evidence contract.

## Exact authentication

- Payload commit `9cc3c8fb32dc5994f58813d9898964facb2a1df7`, tree `32ac9eb8e5fae2966a0589e550432f32762e27e3`, is a direct child of rejected PR #71 head `14708e4803c020aa9193afca30e4fbc9aa0206c0`.
- Final head is the direct child of the payload commit and adds only `artifact-manifest.json`, blob `b6a831fe63599c3f96a175caccd05dd909be7dc1`.
- Payload changes 42 paths; final PR changes 43 paths. The final remote observation remained open/draft/unmerged with the same head.
- Cycle142 prerequisite Safety and Metrology rejections were authenticated at blobs `9a355fc8e50b59a7d7a43e96bd20b61c71ebcac0` and `6734116d10d1c1caf6cf892d59eff9f1c0f28cfc`.

## Independent results

The exact source tree passed twice: focused 5/5, affected 62/62, startup 3/3, full 246/246, compileall with zero errors, and the 7,424-byte safe-water output byte-identical at SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.

Historical 54/54, implementation 15/15 and independent 52/52 invalid cases rejected twice with all controls accepted. The Cycle142 Safety failure reproduced twice at 12/20 rejected, eight unsafe accepts and three premature rejected operations; v10 then rejected 20/20 with both controls and zero premature operations. The two Cycle142 missing-path cases reproduced as raw `FileNotFoundError`; v10 returned typed `ValueError` twice.

## Publication failures

1. Exact manifest blob `b6a831…` is invalid JSON: literal `\\n` bytes remain after the closing brace.
2. Declared root `f0ff7bf4…` and 11,515-byte preimage reproduce only with literal `\\n` separators. Real LF framing is 11,475 bytes with root `0f862303274b38afc3193b43caf9d7aeb7326298084515ab7136ed759c46e1ac`.
3. All 40 payload Git blob IDs mismatch the exact candidate tree, although all 40 bytes and SHA-256 identities match.
4. All 42 changed-path blob IDs mismatch. Every declared ID is exactly the SHA-1 produced using a literal `\\0` string where Git requires a NUL byte.

The fresh 12-case order/framing/inventory/duplicate/omission/mode/blob probe rejected 12/12 twice with zero unsafe accepts and identical outputs. Those controls do not rescue the malformed published manifest.

## Boundary and remediation

Phase 1 remains `IN_PROGRESS`; authenticated external bodies `0/4`; isotope identity unresolved; sample/nuclide balance not evaluated; minimum electricity, upstream resources and solver/model validity unknown; Vishnu `REJECTED`; Mahesh `DIGITAL_ONLY`; promotions `0`; no merge, authority, physical execution or capability claim.

Next candidate must use valid JSON, the real Git NUL header, real LF framing, and repository readback regressions over every published identity.
