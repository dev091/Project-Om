# Project Om Cycle 128 — mapping v15 Safety pass, Metrology count rejection

Cycle ID: `20260915T155556Z`

Phase 1 remains `IN_PROGRESS`. This cycle produced a bounded candidate and two independent exact-head reviews; it did not merge or promote any gate, authenticate/publish missing external source bodies, deploy anything, call a paid API, change permissions, or perform physical work.

## Preflight and ownership

Lead assistant read the current main six-month plan, Phase 1 status, council roster and Research Council skill; the current operations README/state and Cycle 127 outputs on `om-research-operations`; and branch-specific `AGENTS.md`, Workbench skill and PR #3 integration plan. PR #1/#2/#3 heads remained `934fc0194b014b65588191f61ec698ffe1d864d0`, `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`, and `d2800e79b6cea92058e587e860553d44f3442fcf`; all three were open drafts with zero submitted GitHub reviews. PR #56 was open/draft/unmerged at `f768a39c4a12ffb1e8f7f05a6d77c0158ab20cfd`. Exclusive Cycle 128 ownership was recorded from operations commit `f8c77c7236a79d6d0645ffe73ac6e434b105631e`, state blob `1660de977c7fefa2c864d9fc9c4100995d6dde5d`, revision 328, with zero running tasks.

## Actual specialist 1 — implementation

- Role/runtime: `scientific_computing::computational_scientist`, `/root/cycle128_mapping_v15`.
- Draft PR #57 branch: `phase1/source-body-shared-key-mapping-v15-cycle128`.
- Frozen head/tree: `32f9acc6dcaff0cb848fc7e28f4b3b1bcc7cd4ac` / `45d87346493ef80c62ebe0fb33aafc67415e0748`.
- Exact base: PR #56 head `f768a39c4a12ffb1e8f7f05a6d77c0158ab20cfd`.
- Code/test execution head/tree: `b09b844b6e1c83302e8b2850db5049a964988a7b` / `63ff20cb8c9c5167ca47578208beaacc71d7da9b`.
- Candidate manifest: blob `d5b2c22136bc5adee009edec2d3323675b5c189e`; 26/26 repository identities; 6,786-byte canonical preimage; root `a9dc43219e3d1fb6225adabde463c0e854dc5481a099fcb1edce4003f5e5586b`.

Cycle 127 baseline reproduced exactly: 192 cases with 158 matches, 28 unsafe Unicode-category-`Cf` accepts and six invalid raw paths reaching `PurePosixPath` before typed rejection. V15 moved raw absolute/backslash/repeated-separator/trailing-slash/dot-segment/NUL checks before NFC/pathlib and rejects all `Cf` characters before normalization/pathlib, while retaining exact-key callback order and v14 portable-path rules.

Supplied two-environment evidence: v12-v15 `47/47 ×2`; Cycle 127 boundary `192/192 ×2`; retained mapping receipt `3,328 executions / 4,014 assertions ×2`; retained Safety `339/339 ×2`; repository `126/126 ×2`; compileall `2/2`. Final unsafe/false-reject/untyped/callback/wrong-hash/FD/drift counters were zero. Intermediate checkout reconstruction and expectation failures were retained rather than relabelled.

## Actual specialist 2 — independent Safety

- Role/runtime: `safety_ethics_governance::skeptic_red_team`, `/root/cycle128_pr57_safety`.
- Verdict: `PASS`; no blocking Safety finding.
- Target identity: exact PR #57 head/tree and all 26/26 candidate manifest identities/root independently reproduced.
- Two environments each passed focused `47/47`, boundary `192/192`, retained Safety `339/339`, repository `126/126`, retained runner `3,328/4,014`, and fresh `379/379`.
- Fresh Unicode 15.0 matrix covered all 170 `Cf` scalars (12 bidi-class and 158 other format controls), raw/Windows aliases, normalization and callback order, exact/hostile keys, wrong types, bounded huge/deep inputs, and valid NFC positives. Unsafe accepts, false rejects, untyped errors, unexpected callbacks, hostile hash/equality calls, FD delta and all receipt/classification/outcome/output drift were zero.
- Evidence branch/head/tree: `review/cycle128-pr57-mapping-v15-safety`, `28c81282ede5362c06465fefdf6bb2ac1dc9a36e` / `75f57e948422c631a5ff3c8cd7c28250a1a18622`.
- Manifest/result blobs: `7450ef422036b32ce3df9ea158519817e117ed94`, `46dc43933b86c1aec4ccd3251be97d12d93e15f6`; evidence root `29d48af9c115b583752b8fee73f13adde389b81d49dd55320d41b9e501a43350`.

## Actual specialist 3 — independent Metrology

- Role/runtime: `metrology_verification::reproducibility_reviewer`, `/root/cycle128_pr57_metrology`.
- Verdict: `REJECT_COUNT_DOCUMENTATION_MISMATCH`.
- Exact PR/head/tree/open-draft identity, 26/26 bytes/SHA-256/Git-blob identities and the 6,786-byte root `a9dc43219e3d1fb6225adabde463c0e854dc5481a099fcb1edce4003f5e5586b` reproduced.
- Each environment passed focused `47/47`, boundary `192/192`, Safety `339/339`, repository `126/126`, compileall, 256 permutations, five framing/order challenges, 18 exact-type checks, four hostile-key checks and nine callback-order checks; all identity/root/error/callback/drift counters were zero.
- Finding `C128-MET-001`: retained Cycle 123 runner executes the current repository gate at 126 tests/run but its generated receipt still declares 71. Mechanically corrected totals are `2714 + 19×2 + 260×2 + (126−63)×2 + 20×2 = 3438` executions and `3438 + 18×2 + 325×2 = 4124` assertions. Published `3328/4014` undercounts both by 110, so the required zero count mismatch failed.
- Evidence branch/head/tree: `review/cycle128-pr57-metrology-v1`, `5cd1d2eee2f05664dfc84d70d0dbdbfa8c74acb7` / `45ce9ae34489418e85dcc5e05002c7688efba77c`.
- Manifest blob/root: `6ac85ce951d46bbff3fea64a31969ad4f8b133a3` / `354cf76ede8a34b4079a8fbd473fb9b1764be5f2893bbe1e24e759211d5a62d0`.

## Gate disposition and continuation

The Cycle 127 path-safety defects are closed by implementation plus independent Safety review, but institutional source/run mapping remains rejected because the exact count documentation is inconsistent. Acquisitions/authenticated external bodies remain `0/4`; raw publications and gate promotions remain `0`; Phase 1 remains `IN_PROGRESS`.

Next ready bounded task: mapping v16 from exact PR #57, with no behavior-policy change, must mechanically derive repository-gate counts from the executed receipt and publish corrected aggregate `3438/4124` (or an independently justified non-duplicated accounting contract), preserve the current Safety behavior, and receive fresh exact-head Safety and Metrology reviews.
