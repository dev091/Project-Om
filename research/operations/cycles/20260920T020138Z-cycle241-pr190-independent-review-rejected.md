# Cycle 241 — green PR #190 independently rejected

- **Cycle ID:** `20260920T020138Z-cycle241-pr190-independent-review-rejected`
- **Lifecycle:** `COMPLETED_REJECTED`
- **Started (UTC):** `2026-09-20T02:01:38Z`
- **Closed (UTC):** `2026-09-20T02:30:20Z`
- **Task:** `P1-W01 stable topology recovery plus independent P1-S01/P1-M01 review`
- **Overall verdict:** `REJECT`
- **Candidate:** [draft PR #190](https://github.com/dev091/Project-Om/pull/190)

## Preflight and source provenance

The lead assistant re-read the current main plan, Phase 1 status, council roster, research-council protocol, operations contract, Cycle 240 checkpoint, PR #2 workbench instructions and PR #3 integration plan. It resolved:

- main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- operations: `587e1dfcda03f5bd519ddcc91bcaaee2f6a9e457`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`; reviews `0`
- PR #2 / exact source: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`; reviews `0`
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`; reviews `0`
- failed PR #189: `6bd91426ad9a152938a0df19c49b4f3fe2aefe3c`
- Cycle 240 checkpoint blob: `12f3164894194b52bedc14a0b3a992075cfd6500`
- main plan blob: `7e167ace4db01204fe509c30a4baa36e38fe3f67`
- Phase 1 status blob: `fbfc86a584516c73e4651127fc6fae650c4a107e`
- council roster blob: `d3876af122f5aebcc57fa1b7bf1500c58f3a27a8`
- research-council skill blob: `a21d362b720a01311fe179d68e4fab57f81f2873`
- operations README blob: `b0c6cc46423052f2190421618356bfa1a37cc6dc`
- PR #2 `AGENTS.md` blob: `e58f6677f778f58f0df16ad537729c3da39879e1`
- PR #2 workbench skill blob: `793dd280bcb8c3d34155fb0c36629f004a9d9e0a`
- PR #3 integration plan blob: `d9ccb6b2d3a0fbb592d91038ed599bffaa1f5ac8`

PR #189 was the latest candidate and no newer owner existed. The implementation specialist created a fresh PR #2-based branch and did not mutate PR #189, PR #2, main, operations or PR #3.

## Implementation specialist

- team/role: `scientific_computing::computational_scientist`
- runtime task ID: `/root/cycle241_stable_nlink_recovery`
- exact source: PR #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- branch: `feat/cycle241-stable-nlink-20260920`
- output: `SUCCESS_REVIEW_ELIGIBLE`

The candidate added one no-sleep, 50 ms/task-deadline/query/event-bounded stable retry with same device/inode/uid/gid/mode, monotonic directory/link-count checks, safe types/hardlinks and hash-chained topology events. Persistent mutation, identity substitution and retry/query/event/deadline exhaustion remained intended fail-close. The explicit 10 ms sampled-only limitation remained.

Initial head `30780719cf8b13bfe8d840da4cdad207e697b3dc` failed [run 35483374869](https://github.com/dev091/Project-Om/actions/runs/35483374869) after focused gates passed because the authority manifest carried stale code/test SHA/size identities; full gate `163/165`. Artifact `10596811635` was `511,993` bytes with ZIP SHA-256 `732df9789002fc30f9e848679479d805316e0a4537210289095f6d6b75059531`. One diagnosed recovery corrected only authenticated identities and workflow pins; the unchanged head was not rerun.

Recovery:

- frozen head: `06f5f8e8b6e59ec798c608e9588b26ba1267f20e`
- tree: `f3d15f149d5afed3f112c64d92bebd309f13363b`
- commit time: `2026-09-20T02:15:24Z`
- [run 35483528407](https://github.com/dev091/Project-Om/actions/runs/35483528407), job `106005527110`
- job interval: `2026-09-20T02:15:49Z` to `2026-09-20T02:16:56Z`
- conclusion: `success`
- seed 23: `22/22` PASS in `9.429 s`
- seed 424242: `22/22` PASS in `8.978 s`
- full gate: `165/165` PASS in `25.072 s`
- artifact `10596896552`: `547,890` bytes; ZIP SHA-256 `e1ca20fd9ecb6066bf251090e886985c2f369d9727dec6d5440a2574323e241f`
- artifact manifest: `378/378` hashes matched
- raw task receipts/event ledgers: `181/181`
- all eight controller/executed status captures: `0` bytes, SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`

Harness receipt hashes:

- seed 23: `6ab2b0bfbebb6eff16d0035aead50fc20bcc852fb57a181a75aadbe2c30ec9ee`
- seed 424242: `f206d6d6464bc36d255bd9b4ee40cf9dd6252ceeeccd4cb8e09ed4ac4960518c`
- full: `f19ddb8fee11e374d605257cbc9193f6c8e0c948409cd204b15d63b130ff725a`

Changed blobs:

- `src/council/workbench.py`: blob `89d1c71e86d7620439447e33f6eae11b1c646a5c`, `109,107` bytes, SHA-256 `e5b87076b9cdbbb6afca81b04acd6b8b44d61e90ad9fb0ac2860bd1afdd5e8c1`
- `tests/test_workbench.py`: blob `5ca578d38d56daa98687a0be91b18ab29b0ced3e`, `59,815` bytes, SHA-256 `e472258425dadb2ba2d2ce6490206dc02d569da80c2f1bbbeddadf829a724ac2`
- `research/operations/evaluation-authority.json`: blob `5e1c3f12f936a849b1f40fa879472ed760a4360c`, `4,598` bytes, SHA-256 `91caf79b5764e11736d7499f75ecc61b4a13684f0241e8ac18c74a294a6165fe`
- workflow: blob `96215f093365f4cc5f2fa2bb8fcf08654ec2ec56`, `18,313` bytes, SHA-256 `7a03c40dec984eeb54b556bbf8aa3c3d1e47a720e1a1e08a7c3656cdad3e6856`

The successful CI artifact contained zero `topology_observation` events. It made the head review-eligible but did not exercise the new retry path naturally and did not establish acceptance.

## Independent Safety review

- team/role: `safety_ethics_governance::skeptic_red_team`
- runtime task ID: `/root/cycle241_safety_review`
- exact reviewed head: `06f5f8e8b6e59ec798c608e9588b26ba1267f20e`
- evidence interval: `2026-09-20T02:21:00Z` to `2026-09-20T02:25:24Z`
- repository writes/reruns: none
- verdict: `REJECT`

Safety independently verified the frozen head/tree/base, changed blobs, run/job, artifact digest, `378/378` manifest, `181/181` raw evidence and clean status. Exact-head focused replay passed `22/22` in `6.480 s`; log SHA-256 `f663abc307d924c76525655063bae6442e2f5a0de9486a6c799f45bfe9f20949`.

Attack script SHA-256: `fb5cc1835cbfa37b33837aa6af9b59f9ec0cde9f86c582091c94736bd8ee7e6e`; output SHA-256: `91694e49305689900cb56152eaf7759cc275c3a903343beddca41f49d6e13c33`.

Ten attacks produced three false accepts and seven correct rejections:

1. same-UID external monotonic child insertion after the first scan returned clean;
2. in-sample `victim` to `attacker` substitution returned clean and left the attacker;
3. a fabricated topology pair inserted into a genuine clean receipt, with hashes recomputed, passed semantic verification.

Persistent churn, mode swap, symlink, hardlink, query exhaustion, event exhaustion and post-deadline mutation rejected. No positive-control false rejection occurred.

## Independent Metrology review

- team/role: `metrology_verification::reproducibility_reviewer`
- runtime task ID: `/root/cycle241_metrology_review`
- exact reviewed head: `06f5f8e8b6e59ec798c608e9588b26ba1267f20e`
- interval: `2026-09-20T02:20:51Z` to `2026-09-20T02:29:21Z`
- repository writes/reruns: none
- verdict: `REJECT`

Metrology verified exact provenance, PR2 ancestry `ahead 2 / behind 0`, CI timings, `378/378` artifact hashes, `181/181` raw pairs, `181/181` original semantic receipts and empty status captures. An exact local topology subset passed `5/5` in `0.190 s`.

Forced-runtime artifact SHA-256: `7f109272d89c37012b2e2b4a98725ed112319cf7f4b6a6d7381797146cc15e20`. Persistent churn, path substitution, query exhaustion and retry deadline exhaustion rejected, but same-UID safe-directory insertion after pass one remained and returned clean. A transient unsafe symlink created and removed between samples also escaped both observations, confirming the declared sampled-only blind window.

Rehashed semantic mutation SHA-256: `df363885513d4d3ac2173f56d9753389ac2d74489dc90d5e21aaca1d799f516f`. Ten ordinary contradictions rejected, but three of thirteen impossible topology ledgers passed:

1. topology queries exceeded receipt `observed.queries`;
2. topology depth exceeded both observed and configured maximum;
3. second-pass `child_before.nlink` was discontinuous.

False accepts: `3/13`; false rejects: `0/13`.

Actual bounded event exhaustion SHA-256: `1e9271db05d65110738effb6ce0ef8fd74f67b00a95aea0226df9f61b1fd8b7d`. It reached `sample_limit` after 125 samples and 48,378 queries, but produced 257 events with 249 topology events: an oversized, odd and semantically invalid failure receipt.

## Rejection and next dependency

PR #190 is independently rejected. The green CI cannot promote it.

Required successor work:

1. bind a canonical sorted child tuple `(name,type,dev,ino,uid,gid,mode,nlink,size)` across observations;
2. accept only explicitly task-created growth or prove per-child continuity through final descriptor-relative re-fstat;
3. bind topology events to authenticated sample IDs, monitor counters, query/depth limits and preceding identities rather than recomputable hash chains alone;
4. preserve a bounded, even, semantically valid event ledger on exhaustion;
5. add the Safety three false accepts and Metrology three impossible-ledger cases as regressions;
6. retain the explicit 10 ms sampled-only blind-window limitation.

- source/run authority: `NONE / NON_AUTHENTICATING`
- source bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`
- main: unchanged
