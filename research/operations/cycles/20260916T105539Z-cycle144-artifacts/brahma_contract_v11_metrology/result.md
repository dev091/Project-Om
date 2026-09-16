# Cycle144 Brahma contract-v11 metrology review

## Verdict

**PASS** for the exact frozen draft PR #73 head
`c3a2fe7577bd9b1f9c0b5cabfe5a58b4eb154ad3` and tree
`70e54a628c3bfe0884978b8105c9f13ee3f5577e` only.

This is a reproducibility verdict for the bounded digital candidate. It is not a
scientific capability certification, physical execution claim, merge authorization,
or Phase 1 completion.

## Authentication and publication

- PR #73 remained open, draft, unmerged and fixed at the assigned head.
- Head parent was the manifest-last payload commit
  `1f904dc0d71521d30c829cab1af6739a1e316496`; its parent was exact PR #72
  head `a96abaa8d78be778b932f1052919a71ae0663a84`.
- Payload tree `84ab812255d1b41d70d8a2694d3c6f34f5d591e2` and final tree
  `70e54a628c3bfe0884978b8105c9f13ee3f5577e` were independently reconstructed.
- Manifest blob `50e88a758e6646091ea80a7351306f342baf25da` is valid duplicate-free canonical
  JSON with exactly one real terminal LF.
- All 16 payload path/mode/blob/byte/SHA-256 identities and all 18 complete changed-path
  path/mode/blob identities matched local Git objects and GitHub server tree readback.
- Real-LF payload root `efea2034ac45525a16931f033847250573e75b9a1df2aabbee6087945d09babe`
  reproduced from 4,454 bytes. Changed-path root
  `54303b3b061248ede1072d11755ed77ffc1527e1283fa78a7323e4f39df581c8`
  reproduced from 3,282 bytes. Mismatch/drift count: 0.

## Fresh execution

- Publication integrity probes: 16/16 rejected twice; unsafe accepts 0.
- Historical retained matrix: 54/54 invalid rejected and 6/6 controls accepted twice.
- Implementation matrix: 15/15 invalid rejected and 6/6 controls accepted twice.
- Independent matrix: 52/52 invalid rejected and 5/5 controls accepted twice.
- Focused tests 11/11 x2; affected 68/68 x2; startup 3/3 x2; full repository
  252/252 x2; compileall errors 0 x2.
- Safe-water output was byte-identical at 7,424 bytes in both runs, SHA-256
  `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.

One historical-b process was interrupted by the outer command window after the prior
historical run had completed. The partial directory was preserved. A single diagnosed
retry completed and matched historical-a byte for byte.

## Boundaries

Phase 1 remains **IN_PROGRESS**. External source bodies remain 0/4, Vishnu remains
**REJECTED**, Mahesh remains **DIGITAL_ONLY**, promotions remain 0, and no merge occurred.
Independent Safety review is still required before this candidate can clear its gate.
