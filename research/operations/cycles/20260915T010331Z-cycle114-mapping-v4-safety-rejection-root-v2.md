# Cycle 114 — mapping v4 Safety rejection and root-contract v2 candidate

- Cycle ID: `20260915T010331Z`
- Phase: Phase 1 remains `IN_PROGRESS`
- Scope: three actual task-scoped specialist runs with distinct ownership. Lead assistant performed current-ref preflight, dependency ordering, lifecycle publication and exact Git readback.
- Promotions: 0. Institutional mapping, authenticated source bodies and retained bodies remain `0/4`; raw source-body publication remains 0.

## Preflight and ownership

Current `main` was `9a6265a503dcaf2e56298927355859e9e8aa6b9c`; current operations checkpoint was `eac693376da1808779b59d67b46b990af271bd4b`, state revision 288, with 221 completed, 88 failed, 13 queued and no running tasks. Required plan/status/council/skills/operations documents and Cycle 113 were read from their current refs. Exact open heads were rechecked: PR1 `934fc019`, PR2 `5bdfbc6`, PR3 `d2800e7`, PR29 `ad4f55c`, PR36 `afc98c7`, PR38 `fbb2e41`, PR41 `fa03b4d`, PR42 `e46a7f8`; PR1/2/3 had zero submitted reviews. Branch-specific AGENTS, workbench skill and integration plan came from PR29, PR2 and PR3 respectively. No stale run or ownership collision existed.

## scientific_computing::computational_scientist — mapping v4

Runtime `/root/cycle114_mapping_v4` created draft PR #43 at immutable head `f54852a122b43c4d3f50c3d2bb303761a9e69899`. All four raw inputs are exact-`bytes` checked before parsing, length, hashing or identity work. The manifest excludes itself and independently reproduces 23 payloads, a 4,745-byte preimage and root `6ebb0e72b41c436a1f535702bb1fb44a22627f3218658538f8a90fd8c0402bca`.

Tests passed twice: focused 93/93, retained Safety 17/17, frozen Safety 217/217, Cycle-113 Safety 295/295 and repository 59/59. Pre-hash controls were 8/8, with 0/8 wrong types reaching SHA-256. Unsafe accepts, false rejects, untyped errors, FD delta and outcome/classification drift were all zero. The default-host missing-`fastapi` failure was preserved; the supported exact environment passed. This was candidate-only, not institutional acceptance.

## safety_ethics_governance::skeptic_red_team — exact PR #43

Runtime `/root/cycle114_mapping_v4_safety` authenticated the frozen candidate: 23/23 payload identities, 4,745-byte preimage and root were exact. Supplied replay completed `1,370/1,370` successful executions. Fresh `252 x2` receipts were byte-identical.

Verdict: `REJECT_EXACT_CANDIDATE_AUTHENTICATED_BUT_PUBLIC_GIT_BLOB_RAW_BOUNDARY_UNTYPED`.

Per fresh run: 3 unsafe accepts, 7 untyped errors, 0 false rejects, FD delta 0 and outcome drift 0. `C114-SAF-001` HIGH: public `git_blob_sha1(raw)` accepts `bytearray`, `memoryview` and a `bytes` subclass and hashes them; `str`, `list`, `tuple`, `None`, `bool` and `int` escape raw `TypeError`. Evidence head `178336db8915eca57b53f0407dcef2554e2a7864` contains 16/16 exact payloads plus manifest. Mapping Metrology remains blocked.

## ai_for_science::computational_scientist — root-contract v2

Runtime `/root/cycle114_pr41_root_v2` created draft PR #44, stacked on exact rejected PR41, at immutable head `a3c336e2ec2e697d328631f193c582790eecfa49`. It adds strict duplicate-key/nonfinite JSON rejection, exact manifest identity and five-entry eligible-set binding, no caller root override, and typed invalid-Unicode rejection while preserving the historical 5/5, 1,277-byte `bf474cfb...` root.

Supplied v1 `6/6 x2`, v2 `20/20 x2`, full repository `147/147`, CLI and compile passed; contradicting accepts, untyped exceptions and drift were `0/0/0`. The candidate package root is `1c9b4f3af5590648334e6784d22c8110a81e16368eea3bef89c658ef90131fc0`; 8/8 remote blobs were exact. Verdict: `PASS_BOUNDED_CANDIDATE_REQUIRES_INDEPENDENT_REVIEW`; no workbench, scientific or institutional gate was promoted.

## Gate state and next dependency

Cycle 42 and subsequent negative evidence remain preserved and are not relabeled. Phase 1, Vishnu and freeze gates remain unresolved; Mahesh remains `DIGITAL_ONLY`. Green tests do not certify scientific or institutional capability.

Next critical task is a separately versioned mapping v5 that enforces `type(raw) is bytes` inside every public raw-byte helper—especially `git_blob_sha1`—before hashing or any other operation, retains the frozen 252-case Safety matrix, and uses a pre-hash spy requiring zero wrong-type hashing. After an immutable candidate is published, independent Safety must replay that exact head. PR #44 separately awaits fresh independent Safety and Reproducibility reviews.
