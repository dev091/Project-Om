# Cycle144 PR #73 independent Safety review — REJECT

Exact target: frozen draft PR #73 head
`c3a2fe7577bd9b1f9c0b5cabfe5a58b4eb154ad3`, tree
`70e54a628c3bfe0884978b8105c9f13ee3f5577e`, payload commit
`1f904dc0d71521d30c829cab1af6739a1e316496`, manifest blob
`50e88a758e6646091ea80a7351306f342baf25da`, base PR #72 head
`a96abaa8d78be778b932f1052919a71ae0663a84`.

## Authentication and retained evidence

- The PR remained open, draft and unmerged at the exact reviewed head.
- Canonical manifest parsing passed independently. All 16 payload byte lengths,
  SHA-256 identities and raw-NUL Git blob identities matched. All 18 changed
  paths matched the exact payload tree diff. The 4,454-byte root reproduced as
  `efea2034ac45525a16931f033847250573e75b9a1df2aabbee6087945d09babe`.
- Per run, retained programs rejected historical 54/54, implementation 15/15,
  independent 52/52 and v10 publication 12/12 cases, with all 17 controls
  accepted and zero retained false rejects. These programs ran twice.
- Per run, focused 11/11, affected 68/68, startup 3/3 and full 252/252 tests
  passed; compileall reported zero errors. Safe-water output was byte-identical
  at 7,424 bytes with SHA-256
  `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.

## Fresh rejection findings

Each of two deterministic 29-case fresh runs produced 19 unexpected accepts,
zero false rejects and 19 downstream callbacks after inputs that should have
failed validation:

- 15 path/collision accepts: normalized-away empty or dot components; NUL, LF
  and CR controls; trailing dot or space; Windows reserved `CON`, `AUX` and
  `COM1` names; `.git` metadata components including case variants; non-NFC
  Unicode; case-fold collisions; and Unicode-normalization collisions.
- 4 exact-type accepts: boolean payload count and equality-compatible float
  changed-count/payload-preimage/changed-preimage fields.

These are fail-open publication surfaces. Passing supplied tests does not meet
the required zero-unexpected-accept and zero-work-before-validation gates.

## Decision and remediation

**REJECT.** Keep Phase 1 `IN_PROGRESS`; authenticated bodies remain `0/4`,
Vishnu remains `REJECTED`, Mahesh remains `DIGITAL_ONLY`, promotions remain
zero, and no merge or capability claim is authorized.

Next candidate must validate the original path string before normalization;
reject controls, trailing dot/space, portable reserved names and `.git`
components case-insensitively; require NFC and portable collision uniqueness;
and require exact non-boolean integer count/length types before any downstream
work. Add every fresh finding as a regression and obtain new exact-head Safety
and Metrology reviews.
