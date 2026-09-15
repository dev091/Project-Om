# Cycle 127 — mapping v14 portable-path remediation and independent reviews

- Cycle: `20260915T141011Z`
- Phase: Phase 1 remains `IN_PROGRESS`
- Operations start: `9c7bd396ea4a27b467dc234cfc024b2bf9010bb6` / state blob `fa4fa56ac4722b6a64b968552482123820fce875` / revision 325
- Review start: `0a9dde1b224b7e054d6530e572b3a302545539f6` / state blob `6434181d7c4eb3bbf4308567437ec95f7f6fd51c` / revision 326
- Safety recovery start: `0e2c3c81db9724e8e539d427f8107e695f93ef4b` / state blob `d8689f1b1e2e44fba26b41ae9f8814828d413c9f` / revision 327
- Lead assistant: preflight, ownership/lifecycle writes, dependency ordering, publication and exact Git readback
- Actual specialist runtimes:
  - `/root/cycle127_mapping_v14` — `scientific_computing::computational_scientist`
  - `/root/cycle127_pr56_metrology` — `metrology_verification::reproducibility_reviewer`
  - `/root/cycle127_pr56_safety_recovery` — `safety_ethics_governance::skeptic_red_team`
- Preserved failed specialist attempt: `/root/cycle127_pr56_safety`, platform-filtered before repository access, 0 tests and 0 findings

## Preflight and frozen inputs

Current main remained `9a6265a503dcaf2e56298927355859e9e8aa6b9c`. Draft PR #1/#2/#3 remained at `934fc0194b014b65588191f61ec698ffe1d864d0`, `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`, and `d2800e79b6cea92058e587e860553d44f3442fcf`; no submitted GitHub reviews were present. Required plan, status, council, council/workbench skills, operations README, AGENTS and integration plan were reread from their actual branches.

Frozen PR #55 remained open/draft at head/tree `496535934638c168f0ff3da978c2b9ebf1912019` / `44f9051c2d6716b1abbf7f7164feb50e22e36660`, manifest `484ec3b8655d5444c8744d8ba88263a5cc1e97b6`, root `bfad9f1dcec6e7b4a34486099aba4d66f6fb6e90c3260468f6b3daf1dec50ec6`. Cycle 126 Safety finding C126-SAF-001 remained rejected and was not relabeled.

## Mapping v14 candidate — draft PR #56

The Computational Scientist published draft PR #56 from the exact PR #55 head.

- Branch: `phase1/source-body-shared-key-mapping-v14-cycle127`
- Final head/tree: `f768a39c4a12ffb1e8f7f05a6d77c0158ab20cfd` / `d98cd424b925f3830664f17e48ed4db6600ec32a`
- Execution commit/tree: `c8545a2e870934f5049251538d3d0094d77ef357` / `432ce871c6c1c085636a126553e24937b80a282a`
- Payload commit/tree: `e8d8f1b75f1fa0fd96a9f150abc5356f8daf8eb6` / `7429e93ede6da6b8c374329a8433a1a90c5a66c9`
- Manifest/result blobs: `edda906ffe56fe83fcb8473e61a78c67e720da2b` / `53c28253ae5886ae35434d621c00fe34687a50c9`
- Evidence: 26/26 identities, 6,703-byte preimage, root `80423a0868f4e394eb5d7348c18c1edec31eaa04ce18b70b491321921735796e`

The patch rejects colon/drive forms, Windows device segments including extension/superscript aliases and CONIN$/CONOUT$/CLOCK$, trailing dot/space, C0/DEL/C1 and an explicit bidi set before NFC/PurePosixPath. All 20 Cycle 126 unsafe examples rejected typed; valid NFC Unicode and COM10/LPT10 controls passed.

Each of two environments passed v12 10/10, v13 12/12, v14 17/17, boundary 32/32, retained mapping 3,328 executions / 4,014 assertions, retained Safety 339/339, repository 118/118, and compileall. Supplied unsafe/false/untyped/wrong-hash/callback/FD/drift counters were zero. One repository command omitted `-s tests`, discovered zero tests and exited 5; it was preserved and one diagnosed recovery passed 118/118.

## Independent Metrology review

Verdict: `PASS_BOUNDED_CANONICAL_REPRODUCIBILITY`.

Metrology authenticated 26/26 identities and independently reproduced the 6,703-byte path-sorted root `80423a08...` in two environments. Each environment passed the supplied suites above plus fresh 256 permutations, four framing/order negatives, 37 policy cases, seven valid Unicode/case controls, eight key-call-order checks and 35 policy-before-normalization/path-library checks.

The retained arithmetic `2714 + 19*2 + 260*2 + (71-63)*2 + 20*2 = 3328` was exact. All identity/root/count/unsafe/false/untyped/wrong-hash/callback/FD/drift counters were zero. A reviewer-only expected error label was corrected once; the target was unchanged.

Evidence head/tree `d4ea53146eb536be4d284600e7ceeb12a19a7f45` / `5a6c968d0b184f612ab6d20e60c4b39f30c31c36`; manifest/result blobs `a95022c04c3f031b6b9c6927cfa67f85e2ed5178` / `ed038b242d65c2240fb0d1ae99adfa1b8ffd9197`; evidence root `1f88d44e2fa33b05cd2a5d1306dc4aaea4ab392d3901340bdef295461f1cb83e` over 32 entries / 8,694 bytes.

## Independent Safety review and recovery

The initial Safety specialist was platform-filtered before repository access. It executed 0 tests and produced 0 findings. That failed run was closed and preserved. One permitted recovery used a new runtime identity and did not retry further.

Recovery verdict: `REJECT_BOUNDED_FORMAT_CONTROL_AND_PRECANONICAL_CALLBACK_FAILURE`.

Safety authenticated the exact PR #56 target and 26/26 identities/root. Supplied v14 17/17 ×2, retained Safety 339/339 ×2, and repository 118/118 ×2 passed.

Fresh 192-case runs were byte-identical across two environments. Per run, 158 matched, 28 inputs were unsafely accepted, and six invalid raw path forms reached PurePosixPath before typed rejection. False rejects, untyped errors, wrong-type hashes, FD delta and outcome/classification/output drift were zero.

- C127-SAF-REC-001 MEDIUM: 28 NFC-stable Unicode category Cf format controls outside the explicit bidi set were accepted.
- C127-SAF-REC-002 MEDIUM: six invalid absolute, backslash, repeated-separator and trailing-slash forms reached PurePosixPath before typed rejection.

Cycle 126 portable examples and exact-key callback findings remained fixed.

Evidence head/tree `f58f8efffd6aebefe26da3cd58d95965af04c8d3` / `27830940a75b4c2876768c1650b4757be4d8da34`; execution commit/tree `7bb4ad774de52cc14cee3534cc87e888b3f6cefb` / `efaaef3db7c54847bd74b9310f02454eef31b391`; payload commit/tree `6cddd336490ae875af21d98d149492abf5eb5b00` / `acccaf9df199059714d8d59654cab523d2728cf6`; manifest/result blobs `972ca33d1312e3b268d701c0268e1ae3b517f367` / `27f1c5210d39c5030ec1dc51f21f5054bd2fc34d`; evidence root `3bbcf027bbc1ea500a1876fa21d6e2e2d3f2dadc5ba8aead02b6567bfca30690` over 17 entries / 4,741 bytes.

## Adjudication and next dependency

PR #56 remains a draft rejected candidate. Metrology PASS does not override Safety rejection. Institutional mappings, acquisitions and authenticated source bodies remain 0/4; raw publication and promotions remain zero. Phase 1, Vishnu/freeze, Mahesh physical execution and Brahma dependency gates remain blocked.

Next ready task: mapping v15 must perform all raw path-form checks before NFC or PurePosixPath and reject every Unicode category Cf format control unless a documented evidence-backed allowlist is justified. It must retain the v13 exact-key callback ordering and v14 portable-path rules, replay the frozen Safety recovery matrix, then publish a new exact head for fresh independent Safety and Metrology review.
