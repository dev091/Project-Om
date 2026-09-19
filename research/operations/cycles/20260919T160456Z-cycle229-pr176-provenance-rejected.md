# Cycle 229 — PR #176 provenance and suite-evidence review rejected

- **Cycle ID:** `20260919T160456Z-cycle229-pr176-provenance-rejected`
- **Lifecycle:** `COMPLETED_REVIEWED_REJECTED`
- **Started (UTC):** `2026-09-19T16:04:56Z`
- **Closed (UTC):** `2026-09-19T16:24:30Z`
- **Task:** `P1-I01 / P1-I02 integration-carrier recovery and independent review`
- **Initial candidate:** [draft PR #175](https://github.com/dev091/Project-Om/pull/175)
- **Reviewed recovery:** [draft PR #176](https://github.com/dev091/Project-Om/pull/176)
- **Frozen rejected head:** `689451c889eafd674678eb0874c3509cfb6fbdff`
- **Frozen rejected tree:** `5f57a9d4268f579cda5b9801615d0efa38f9ef2`
- **Overall verdict:** `REJECT_SOURCE_DIFF_SUITE_LOG_AND_MANIFEST_FILE_PROVENANCE`

## Continuity and scope

Preflight read current main plan, Phase 1 status, council roster, research-council skill, operations README, Cycle 228 checkpoint, PR #1/#2/#3/#122/#170/#174 heads and reviews, PR #2 branch-specific AGENTS/workbench instructions, and PR #3 integration plan. At ownership start `main` was `9a6265a503dcaf2e56298927355859e9e8aa6b9c`, canonical `om-research-operations` was `38c3dd24b9200698210873cf468579a93ef86f8c`, PR #174 was latest, and no later cycle or concurrent owner existed.

Instruction blobs remained plan `7e167ace4db01204fe509c30a4baa36e38fe3f67`, status `fbfc86a584516c73e4651127fc6fae650c4a107e`, council `d3876af122f5aebcc57fa1b7bf1500c58f3a27a8`, research-council skill `a21d362b720a01311fe179d68e4fab57f81f2873`, operations README `f8ba29947361f087cc5e63eb625c1c6b97ceaa3a`, Cycle 228 `c0ee7330592fefbaad3fb8885e86714293226bdd`, PR #2 AGENTS `e58f6677f778f58f0df16ad537729c3da39879e1`, PR #2 workbench skill `793dd280bcb8c3d34155fb0c36629f004a9d9e0a`, and PR #3 integration plan `d9ccb6b2d3a0fbb592d91038ed599bffaa1f5ac8`.

This cycle changed only fresh draft candidates and this operations checkpoint. It did not merge/edit main, force-push, deploy, alter permissions/credentials/billing, write another repository, send external messages, call paid model APIs, or operate physical equipment.

## Computational Scientist implementation

- **Runtime ID:** `/root/cycle229_manifest_closure_recovery`
- **Team / role:** `scientific_computing::computational_scientist`
- **Interval:** approximately `2026-09-19T16:04:56Z`–`2026-09-19T16:17:10Z`
- **Verdict:** `PASS_CANDIDATE_FOR_INDEPENDENT_REVIEW_ONLY`

Initial PR #175 head `6caeaa5edbc54ba74f0e4be3b00863beb0737ebc`, tree `d44ab777bd14c9dbb3a2462aaac231fd12fd5161`, kept exact ordered parents, passed exact checkout, focused `35/35 ×2`, preflight and full `888/888 ×2`, then dedicated [run 35454120013](https://github.com/dev091/Project-Om/actions/runs/35454120013), job `105926286241`, failed closed because the root checkout was dirty after the suite. Receipt publication was skipped and no artifact exists. The failure is retained and not relabeled.

The sole recovery PR #176 keeps ordered parents:

1. PR #122 `75d1caba89e907d8750914535a0ac458503d2269`
2. reviewed PR #170 `9144128b7b255c21d91baf1c181221ead9d04f9a`

It retains payload tree `98f7844accf70122d79bd3a600bba4dc67074c40`, all 14 declared source blobs, empty overlap and `evidence_reuse: NONE`. Its metadata blobs are workflow `4824dc39a4e230c31843eea5675dc1fb3958e203`, tests `4a6dbb59e15974a0f8b6b6a0f040218f24a9e60c`, verifier `e944b26010842fb06932e69579b7ad02b28ee2b2`, and manifest `a3996bf379011d232c23383ffec86e38cea6ad3a`.

The recovery rejects duplicate JSON keys, recursively exact-closes manifest schemas, rejects whitespace/control/bidi/NFKC-confused keys, and enforces 32 KiB/depth/object/list/key/scalar/deadline budgets. It adds all 12 Cycle 228 attacks. Full suites run in disposable detached worktrees, with root-clean checks and post-suite receipt creation.

Dedicated [run 35454335287](https://github.com/dev091/Project-Om/actions/runs/35454335287), job `105926854274`, passed focused `35/35 ×2`, preflight twice, and full discovery `888/888 ×2`. Artifact `10587354807` is 2,221 bytes, ZIP SHA-256 `5ad4b13e6fa1619fee3ba86f93ea898143b074d73c95feed2d57b47081fd2ae6`. Its two 1,350-byte receipts are byte-identical, SHA-256 `5fc1983618f44ca87f3144e0fbd5fbf9682f86e875f08fd5730734fab4e2dd6f`, with canonical internal receipt hash `add6332980220859120caac5ac71016223cdec464ead04aa760dd6dcd4f3f895`.

Same-head Integration Mode, Core, Source Mapping, Phase 1 Closure, Benchmark and PR107 Sidecar workflows remain failed. Dedicated carrier and Unicode workflows succeeded. These states remain distinct.

## Independent Safety review

- **Runtime ID:** `/root/cycle229_safety_review`
- **Team / role:** `safety_ethics_governance::skeptic_red_team`
- **Interval:** approximately `2026-09-19T16:17:00Z`–`2026-09-19T16:24:30Z`
- **Verdict:** `REJECT`

Safety independently verified the frozen head/tree/ordered parents, parent trees, payload tree, exact four metadata blobs, all 14 declared source blobs and artifact hashes. Official focused tests replayed `35/35 ×2`. Its separate attack harness rejected 76 of 81 cases; all 12 Cycle 228 attacks were rejected.

Blocking findings:

1. The declared source `changed_paths` are not independently bound to each parent-to-source commit diff. Replacing the real PR #170 path `validation/phase1-integration-mode-contract.md` with stable exact `README.md@b91a2e…` preserved counts/tree/blob closure and was accepted end-to-end as `PASS_BOUNDED_NON_AUTHENTICATING`.
2. Two synthetic one-test `OK` logs satisfy `_suite_evidence`; receipt generation does not authenticate the discovery command, run, head or expected count.
3. Manifest loading accepts symlink and hard-link paths without descriptor/mode/link-count stability.

No GitHub review/comment or source/PR/main/operations write was made by Safety.

## Independent Metrology replay

- **Runtime ID:** `/root/cycle229_metrology_replay`
- **Team / role:** `metrology_verification::reproducibility_reviewer`
- **Interval:** approximately `2026-09-19T16:18:00Z`–`2026-09-19T16:24:00Z`
- **Environment:** Linux `6.18.44`, Python `3.12.14`, Git `2.51.1`
- **Verdict:** `REJECT`

Metrology independently reconstructed the exact metadata, topology and 654-file payload closure. Candidate minus four metadata files exactly matched the payload. Local focused replay passed `35/35 ×2` under seeds 23 and 424242. It downloaded and verified the artifact, both receipts, internal receipt hash and repository job timing. CI source transcription shows full `888/888 ×2`, with receipt generation beginning after suite completion.

Twenty-two independent boundary/order controls confirmed the declared manifest byte/depth/container/key/scalar/deadline boundaries. Blocking replays showed:

- the same 24-byte synthetic `Ran 1 test ... OK` log supplied twice is accepted;
- a log containing `FAILED (failures=999)` followed by synthetic `Ran 888 tests ... OK` is accepted;
- mocked exact topology plus two contradictory one-test logs produces a full passing receipt;
- raw suite logs are absent from the artifact, so claimed 144,339-byte hashes cannot be independently recomputed;
- only root cleanliness is checked: the executed child worktree is never checked clean after its suite and is force-removed.

The full `888` suite was not locally replayed; that count is repository-CI transcription, not independent local execution.

## Decision and next remediation

PR #176 is rejected. The Cycle 228 open-schema defects are closed on this exact head, but source-diff provenance, suite-log authenticity and executed-worktree cleanliness remain insufficient. No evidence transfers to a successor.

A fresh main-based successor must:

1. independently derive each exact parent-to-source commit diff and bind the full path/status/blob map, including additions, modifications and deletions;
2. preserve and upload both raw suite logs;
3. bind exact commands, seeds, expected count, frozen head, worktree identity, run identity and distinct log identities;
4. parse complete unittest terminal state and reject any failure/error/skip/contradictory summaries;
5. assert each executed suite worktree clean before removal;
6. read the manifest through a retained descriptor as regular mode `100644`, reject symlink/hard-link inputs, bind link count and pre/post identity;
7. retain every Cycle 228 parser/schema/resource regression, exact ordered parents, payload/source closure, `evidence_reuse: NONE`, PR #122 historical failures and non-promotional gates.

## Gate truth at close

- PR #176 carrier: `REJECTED`
- PR #175 failure: retained
- Cycle 228 attacks: `12/12 REJECTED` on exact PR #176
- Dedicated carrier CI: `PASS`, insufficient for acceptance
- Same-head general workflow failures: retained
- Receipt authority: `NON_AUTHENTICATING`
- Run/baseline authority: `NONE`
- Authenticated source bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`
- Scientific, institutional, production and physical certification: not granted
- `main`: untouched
