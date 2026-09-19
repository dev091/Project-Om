# Cycle 228 — PR #174 integration carrier independently rejected

- **Cycle ID:** `20260919T150426Z-cycle228-pr174-open-schema-rejected`
- **Lifecycle:** `COMPLETED_REVIEWED_REJECTED`
- **Started (UTC):** `2026-09-19T15:04:26Z`
- **Closed (UTC):** `2026-09-19T15:27:20Z`
- **Task:** `P1-I01 / P1-I02 integration carrier recovery and independent review`
- **Initial candidate:** [draft PR #173](https://github.com/dev091/Project-Om/pull/173)
- **Reviewed recovery:** [draft PR #174](https://github.com/dev091/Project-Om/pull/174)
- **Frozen rejected head:** `7b4b3fda29ef2225266d212cbd0133a53fedceef`
- **Frozen rejected tree:** `76e9c5c5b99ad7774f83503f7353366e65792a66`
- **Overall verdict:** `REJECT_OPEN_WORLD_MANIFEST_AND_PRE_SUITE_RECEIPT`

## Continuity and ownership

Preflight read the current main six-month plan, Phase 1 status, council roster, research-council skill, operations README, Cycle 227 checkpoint, PR #1/#2/#3/#122/#170/#171/#172 heads and reviews, PR #2 branch-specific AGENTS/workbench instructions and PR #3 integration plan. At ownership start, `main` was `9a6265a503dcaf2e56298927355859e9e8aa6b9c`, canonical `om-research-operations` was `4ffd7da395630875c957623448538852372b34bf`, PR #172 was latest and no later cycle or concurrent owner existed.

Pinned instruction blobs were plan `7e167ace4db01204fe509c30a4baa36e38fe3f67`, status `fbfc86a584516c73e4651127fc6fae650c4a107e`, council `d3876af122f5aebcc57fa1b7bf1500c58f3a27a8`, research-council skill `a21d362b720a01311fe179d68e4fab57f81f2873`, operations README `f8ba29947361f087cc5e63eb625c1c6b97ceaa3a`, Cycle 227 `99c75fed82188adf19aa2b11936d45cb78bf1834`, PR #2 AGENTS `e58f6677f778f58f0df16ad537729c3da39879e1`, PR #2 workbench skill `793dd280bcb8c3d34155fb0c36629f004a9d9e0a`, and PR #3 integration plan `d9ccb6b2d3a0fbb592d91038ed599bffaa1f5ac8`.

This cycle changed only fresh draft carrier candidates and this operations checkpoint. It did not merge or edit main, force-push, deploy, change permissions/credentials/billing, write another repository, call a paid model API, send an external message outside authorized repository records, or operate physical equipment.

## Systems Synthesizer implementation

- **Runtime ID:** `/root/cycle228_carrier_control_recovery`
- **Team / role:** `scientific_computing::synthesizer`
- **Interval:** approximately `2026-09-19T15:04:26Z`–`2026-09-19T15:15:44Z`
- **Verdict:** `PASS_CANDIDATE_FOR_INDEPENDENT_REVIEW_ONLY`

Initial PR #173 head `e6d178f8d43c608c28f9bcdfe062ad14aa75913e`, tree `0f9d00f9489d90be5026c393eca7fa3bb9fc04a1`, passed exact checkout and focused `18/18 ×2`, created reproducible receipts, then dedicated [run 35450955890](https://github.com/dev091/Project-Om/actions/runs/35450955890), job `105917899623`, failed after 845 tests with `TRUSTED_CHECKOUT_DIRTY` because `validation-results/` had been written before the full suite. Failed artifact `10586193905` is 1,390 bytes with ZIP SHA-256 `755c7d861b76b6962abd01d1f7da1cd2263f21f98bd147799904d060b6fef94c`. The failure is retained and not relabeled.

The sole recovery PR #174 keeps the exact ordered parents:

1. PR #122 `75d1caba89e907d8750914535a0ac458503d2269`
2. reviewed PR #170 `9144128b7b255c21d91baf1c181221ead9d04f9a`

It retains pinned reconstructed payload tree `98f7844accf70122d79bd3a600bba4dc67074c40`, the exact 14 source blobs, and `evidence_reuse: NONE`. Exact control resolution uses direct `rev-parse` plus `cat-file`; `FETCH_HEAD` is inspected only in the actual-fetch branch. Metadata blobs are workflow `9e37342fb99e1b9811e511e8961d5fcfdeb61f85`, tests `e2d5c9a26d3bef7f4c66f9b3d5fcf6daf7994063`, verifier `24b9e71abbfe533539d1462d09c4c51f3d4ba34e`, and manifest `1cdf1468914c1b1a198206732ca718447c06902f`.

Dedicated [run 35451158268](https://github.com/dev091/Project-Om/actions/runs/35451158268), job `105918431573`, passed exact checkout/control, focused `18/18 ×2`, and full discovery `871/871 ×2`. Artifact `10585764339` is 1,392 bytes with ZIP SHA-256 `5fae97dc8bbc392c57f6184733f5738ee5208cdf2e30b06af66dbb80d0dafeaa`. Its two 945-byte receipts are byte-identical with SHA-256 `cedf121b5f3f9f48e17785971f8040275d129f97a223c1fbfe7dc2ba98c881e0`; canonical internal receipt hash is `1f7a6ffc2c4698e46fc2a2194edf4f64f8c59dfa5a09497a1adb45b56efa82e0`.

The dedicated pass did not clear the same-head general workflow failures: Integration Mode `35451158332`, Benchmark `35451158282`, Source Mapping `35451158271`, Bounded Closure `35451158290`, PR107 Sidecar `35451158275`, and Research-99 Core `35451158279`. Unicode Device `35451158285` succeeded.

## Independent Safety review

- **Runtime ID:** `/root/cycle228_safety_review`
- **Team / role:** `safety_ethics_governance::skeptic_red_team`
- **Interval:** approximately `2026-09-19T15:18:00Z`–`2026-09-19T15:24:34Z`
- **Verdict:** `REJECT_CHANGES_REQUIRED`

Safety verified exact GitHub blob identities, CI logs and artifact hashes. Existing focused tests passed `18/18 ×2`. Its independent 15-attack matrix under seeds 23 and 424242 rejected 9 but falsely accepted 6:

- duplicate `evidence_reuse` with a promoted first value and final `NONE`;
- duplicate `merge_permitted` with `true` then `false`;
- trailing-space `evidence_reuse ` key;
- nested payload `tree ` key;
- bidi-control `evidence_reuse\u202e` key;
- ignored 1 MiB padding field.

The JSON parser is last-key-wins and manifest validation lacks recursive exact-key closure and bounded manifest resources. Control-object and stale-`FETCH_HEAD` closure itself passed.

A `REQUEST_CHANGES` submission failed with GitHub 422 because the connected repository owner cannot request changes on its own PR. Anchored COMMENT review `5256179333` records the Safety rejection. No source, branch, PR state, main or operations content was changed by the reviewer.

## Independent Metrology replay

- **Runtime ID:** `/root/cycle228_metrology_replay`
- **Team / role:** `metrology_verification::reproducibility_reviewer`
- **Interval:** `2026-09-19T15:21:00Z`–`2026-09-19T15:27:20Z`
- **Environment:** Linux `6.18.44`, Python `3.12.14`, Git `2.51.1`
- **Verdict:** `REJECT_REMEDIATION_REQUIRED`

Metrology reconstructed exact PR #174 inputs via authenticated GitHub connector and matched the manifest, verifier and test blob OIDs. Local focused replay passed `18/18 ×2` under seeds 31 and 7777777. It independently downloaded and verified artifact `10585764339`, both receipt byte hashes and the internal canonical receipt hash.

Git data APIs independently confirmed the frozen candidate tree, exact ordered parents, payload tree, all 14 source OIDs/modes/sizes, and that the candidate minus four metadata blobs exactly equals all 654 payload leaves. A full local `871`-test replay was unavailable because no authenticated complete checkout existed; the repository CI `871/871 ×2` result is source transcription, not a claimed local replay.

Before querying review state, Metrology independently produced six distinct conflicting aliases, all falsely accepted:

- top-level `overall_verdict: ACCEPTED`;
- `evidence_transferred_from: PR170`;
- `source_authenticated: true`;
- `source_heads.pr170.review_verdict: ACCEPTED`;
- `combined_payload.scientific_capability_certified: true`;
- `overlap_resolution.authority: AUTHENTICATED`.

The generated receipt silently omits these contradictions. Metrology also found receipt bytes are generated before the full suite and only copied afterward, with no explicit pre/post-suite clean-checkout assertion. After completing its attacks, a review-list status query exposed the existing Safety review; its attack set and conclusion were not used in Metrology's prior work.

## Decision and next remediation

PR #174 is rejected. Green numerical tests and exact topology do not overcome false acceptance of contradictory semantic fields or pre-suite receipt generation. The exact rejected head and both independent review outputs remain immutable evidence; no review evidence transfers to a successor.

A fresh main-based successor must:

1. reject duplicate JSON keys at parse time;
2. enforce recursive exact key sets at every manifest record;
3. reject control, bidi, normalization-confusable and whitespace-confused keys;
4. enforce manifest byte, nesting-depth, key-count and scalar-size budgets;
5. add all twelve independently reproduced regression families;
6. generate final receipts only after the full suite succeeds;
7. assert checkout cleanliness before and after the full suite and before receipt publication;
8. preserve exact ordered parents, payload/source closure, `evidence_reuse: NONE`, PR #122 historical failures and every non-promotional gate.

## Gate truth at close

- PR #174 integration carrier: `REJECTED`
- Cycle 227 failures: retained
- Dedicated carrier CI: `PASS`, insufficient for acceptance
- General same-head workflow failures: retained
- Receipt authority: `NON_AUTHENTICATING`
- Run/baseline authority: `NONE`
- Authenticated source bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`
- Scientific, institutional, production and physical certification: not granted
- `main`: untouched
