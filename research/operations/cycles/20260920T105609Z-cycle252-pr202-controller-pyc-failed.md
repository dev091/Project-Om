# Cycle 252 — repository-readiness dispatch passed, controller cleanliness failed closed

- Cycle ID: `20260920T105609Z-cycle252`
- Started: `2026-09-20T10:56:09Z`
- Closed: `2026-09-20T11:14:30Z`
- Operations head immediately before checkpoint write: `f7c383f48045d706991e94ba3decd7b89c66af91`
- Decision: **FAILED CLOSED**
- Authenticated candidate receipts: **0**
- External evidence anchor: **NOT PUBLISHED**
- Safety/Metrology: **DEFERRED**
- Phase 1: **IN_PROGRESS**
- `main`: untouched

## Preflight and ownership

The cycle continued from the Cycle 251 checkpoint rather than rerunning rejected PR #200. Current refs and review state were authenticated before work:

- `main`: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`, draft/open, zero submitted reviews
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`, draft/open, zero submitted reviews
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`, draft/open, zero submitted reviews
- rejected PR #200: `e72d61c8bcc8ea0452585e56e18337533d7787b0`
- starting operations head / Cycle 251 checkpoint: `29b3d183947cbc14b641816a03bb720838391a2c`
- previous checkpoint: `research/operations/cycles/20260920T100422Z-cycle251-pr200-operations-race-failed.md`, blob `4f86e74e0ff2b0a4ec14fcb0fe46e37190f0d34e`

Required documents were read from their actual refs:

- six-month plan: `7e167ace4db01204fe509c30a4baa36e38fe3f67`
- Phase 1 status: `fbfc86a584516c73e4651127fc6fae650c4a107e`
- council: `d3876af122f5aebcc57fa1b7bf1500c58f3a27a8`
- Research Council skill: `a21d362b720a01311fe179d68e4fab57f81f2873`
- operations README: `b0c6cc46423052f2190421618356bfa1a37cc6dc`
- PR #2 AGENTS: `e58f6677f778f58f0df16ad537729c3da39879e1`
- PR #2 Workbench skill: `793dd280bcb8c3d34155fb0c36629f004a9d9e0a`
- PR #3 integration plan: `d9ccb6b2d3a0fbb592d91038ed599bffaa1f5ac8`

No Cycle 252 successor or competing writer existed. One specialist received exclusive ownership of fresh PR #2-based source branches and unique Cycle 252 authority/index/readiness/failure paths.

## Actual specialist execution

- team/role: `scientific_computing::computational_scientist`
- runtime/task ID: `/root/cycle252_readiness_dispatch`
- task: `phase1-workbench-readiness-dispatch-recovery`
- exact base: PR #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- one diagnosed recovery; no further retry

The candidate finalizes and publishes the source head before operations records, derives readiness and registry paths from the checked-out exact revision, pins authority reads to the operations revision named by the repository readiness record, and accepts no caller-selected authority/readiness input. The draft PR is opened only after authority, registry and readiness records are visible, so the pull-request event is the post-index dispatch.

## Initial failure retained

- Draft PR: [#201](https://github.com/dev091/Project-Om/pull/201)
- exact head: `b94235f3addf9aa6675fb5b2081f178b365731c2`
- tree: `6a501ecde01b60ce8e3bbb366f1e4ce78ad970fe`
- [run 35506921816](https://github.com/dev091/Project-Om/actions/runs/35506921816)
- job: `106068191174`
- artifact: `10604451113`, 55,878 bytes
- artifact SHA-256: `69cfc37c7bbfabf14c6d370017c46a94a9b8cb15bf7cc4a891891b478ceaf7d4`
- outcome: readiness/authority ordering reached the focused gate, but the workflow referenced a nonexistent mechanically renamed Cycle 251 regression.

PR #201 and its failure remain unchanged. The single recovery corrected only the focused replay identifier/list.

## Recovery source and operations records

Recovery source:

- Draft PR: [#202](https://github.com/dev091/Project-Om/pull/202)
- exact head: `d4884736f2035f12a9911427b4c403b8e2220b6a`
- tree: `70ce78d63d3834e0489358cd790727a7ee39de41`
- source manifest path: `research/operations/evaluation-authority.json`
- source manifest blob: `83efe524e83e27a86d456b83cbab9807a939426d`
- source manifest SHA-256: `2d77cb26cb2d872c2aca88c45be430ccb104e7ac36952645358fcebcfeeb4200`
- source manifest size: 4,049 bytes

Recovery authority:

- operations commit: `7222cd1592549c4724894aa1456a064be13a67b4`
- path: `research/operations/authorities/20260920T111050Z-cycle252-workbench-source-authority-r1.json`
- blob: `6182a130ada7bcb028d107ed2dff4173f3989f2c`
- SHA-256: `acf8fc06fdb4df0a86508f63411b7b0459360d68fca54d59e89d8005a9ca93d4`
- size: 1,238 bytes

Exact revision registry:

- operations commit: `74d2dd2f4443919052caab20503b64af5bb59980`
- path: `research/operations/authority-index/d4884736f2035f12a9911427b4c403b8e2220b6a.json`
- blob: `3f08acf0a62e1e9987b5e73bdcfba50424faf283`
- SHA-256: `fa7ac6b343e8bf3138cdd0e4a066ed8b1fbdac91e3231725c7ee79f209148b6e`
- size: 424 bytes

Repository-owned readiness:

- operations commit: `89955ee226a45c488b5448a41c481a287dba093c`
- path: `research/operations/readiness/by-revision/d4884736f2035f12a9911427b4c403b8e2220b6a.json`
- blob: `1d8fd712756b91d3bd127fd36edaa8bef5538c0d`
- SHA-256: `9b758465176d2c912419010587d8f50d9164efe6e8c2787792a1df1476a2f083`
- size: 519 bytes
- pinned records revision: `74d2dd2f4443919052caab20503b64af5bb59980`

All three records were published and read back before Draft PR #202 was opened.

## Recovery execution evidence

Recovery [run 35507053482](https://github.com/dev091/Project-Om/actions/runs/35507053482), job `106068541362`:

- exact checkout/head/tree proof: PASS
- repository-owned readiness and pinned authority: PASS
- focused seed 23: 15/15 PASS
- focused seed 424242: 15/15 PASS
- full repository gate: 183/183 PASS
- isolated worktree status before/after: clean
- raw receipts: 134
- raw descriptor-event ledgers: 134
- raw transcripts: 134
- final external-evidence-candidate step: FAIL

Artifact:

- ID: `10604416395`
- size: 614,176 bytes
- ZIP SHA-256: `63b02c5a5f7a2d8e6736603766e8b8ab0b8af736a0f7eb3c0e3e15707381d0d0`
- independent connector download digest: MATCH

The lead assistant independently inspected the raw job log and downloaded artifact. The two focused logs report 15 tests and OK, the full log reports 183 tests and OK, and the artifact has exactly 134 files in each receipt/event/transcript class.

The final controller clean proof failed before checksum/transcript-index generation. `controller-after.nul` is 165 bytes and names exactly:

- `src/council/__pycache__/__init__.cpython-312.pyc`
- `src/council/__pycache__/repository_trust.cpython-312.pyc`
- `src/council/__pycache__/workbench.cpython-312.pyc`

These untracked files were created by the controller-side authority import because its Python process did not use an external bytecode-cache prefix. The isolated test worktrees stayed clean, but controller dirtiness is an acceptance failure. Therefore no operations evidence candidate/checksum index exists and no external immutable evidence anchor was published.

Failure record:

- operations commit: `f7c383f48045d706991e94ba3decd7b89c66af91`
- path: `research/operations/failures/20260920T111252Z-cycle252-readiness-dispatch-failed.json`
- blob: `8cada1d9ffaecdf51fc330cafe601a83ef060775`

## Decision and next dependency

The repository-owned post-index dispatch fixed the Cycle 251 visibility race, and its exact-head authority/readiness plus software tests passed. The final required clean-controller and externally anchored evidence package did not pass. Green numerical/software tests do not override this evidence-integrity failure.

Safety and Metrology were correctly deferred because there is no complete anchored exact-head evidence target. PR #202 is **FAILED CLOSED** and must not be rerun unchanged or relabeled accepted. No PR #3/carrier update is authorized.

The 10 ms monitor remains sampled-only and cannot prove absence of between-sample events. No untrusted-code sandbox, authenticated external source-body evidence, scientific capability, physical execution, Vishnu or Mahesh certification is claimed.

Gate state:

- repository/run authority: `NONE / NON_AUTHENTICATING`
- authenticated external source bodies: `0/4`
- authenticated candidate receipts: `0`
- Safety: `DEFERRED`
- Metrology: `DEFERRED`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`
- `main`, PR #1, PR #2 and PR #3: untouched

Next ready task: create a fresh PR #2-based successor that sets a controller-wide external `PYTHONPYCACHEPREFIX` before every Python import, preserves the authority → exact registry → readiness → PR-open dispatch order, reruns both focused seeds and the full gate, builds the complete checksum/transcript evidence package, publishes an immutable external evidence anchor only after exact green execution, and only then starts independent Safety and Metrology review.
