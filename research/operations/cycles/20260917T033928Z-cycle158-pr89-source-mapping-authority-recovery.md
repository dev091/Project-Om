# Cycle 158 — PR #88 integration review and PR #89 authority recovery

Cycle ID: `20260917T033928Z`

Status: `COMPLETED_WITH_FRESH_EXACT_HEAD_PASSES`

Phase 1 remains `IN_PROGRESS`. This cycle issued no merge authority, source-body
authentication, deployment, physical execution, Vishnu/Mahesh acceptance or
production promotion.

## Preflight and ownership

- Main remained `9a6265a503dcaf2e56298927355859e9e8aa6b9c`.
- The governing Unicode/context candidate was draft PR #86 head
  `35475a9b28bc927ce6eaac77b399498294b2215e`.
- The Cycle156 selection manifest was authenticated at
  `research/operations/cycles/20260917T011923Z-cycle156-artifacts/integration-audit/pr70-selected-108-for-pr82.json`,
  Git blob `6ea2fa2a1c8563a19e5ba20d1b55cc6c02eb227f`, 30,339 bytes,
  SHA-256 `c6e0422ef9f5cb09fb99bce879bca67a9e5c8e0c68a836535dd2489cc2e7b734`.
- Pre-publication verification found all 108 selected blobs exact in PR #70,
  absent from PR #86, with zero path/mode collisions.
- A concurrent owner later advanced PR #88 with closure-only files. The recovery
  did not overwrite that work; it was reconciled through a non-forced merge
  commit.

## Actual specialist execution

### P1-I01 — `scientific_computing::computational_scientist`

Runtime: `/root/cycle158_integration_impl`.

Published draft PR #88. Initial frozen integration head/tree:
`c06b5311ddbba77b0075d3a34b6a4a342259f4aa` /
`7baa8c488abae298f0c6ee8d57ed83c17212bf19`.

- Sole parent was exact PR #86 head.
- Exactly 108 selected additions; zero missing, unexpected, modified or deleted
  PR #86 paths; PR #70 history was not merged.
- CI run `35176500631`, job `105059273491`: 27/27 affected tests twice and
  521/521 full tests twice, exact head/tree, unchanged checkout, PASS.
- Artifact `10479081215`; ZIP SHA-256
  `755eda95f9e3815ef9fe86b16a5ff6216b6a2354f82c29d7c7338667cb06d212`.

### P1-S01 — `safety_ethics_governance::skeptic_red_team`

Runtime: `/root/cycle158_safety_review`.

The first invocation was stopped by a platform content-filter false positive and
produced no review. One diagnosed retry completed. Exact-head verdict for
`c06b5311...`: **REJECT**.

The reviewer reproduced a benign data-integrity failure: exported mutable
`EXPECTED_IDENTITIES` and `EXPECTED_PAIRS` could be rebound to changed
fixture bytes/URL/commit/path/blob values, after which `validate_mapping()`
accepted four identity mappings. Missing source bodies still remained 0/4, but
repository/source identity was falsely accepted. Green CI did not cover this
case.

### P1-M01 — `metrology_verification::reproducibility_reviewer`

Runtime: `/root/cycle158_metrology_review`.

Exact-head PR #88 verdict: `PASS_BOUNDED_REPRODUCIBILITY`, not Safety
acceptance. The reviewer reconstructed the 108-blob selection, passed 521/521
twice, reproduced source-map inventory/accounting/root checks, and matched the
7,424-byte water golden. The controlling PR #88 disposition remained REJECT
because Safety found a valid blocker.

## Separately versioned recovery

A `scientific_computing::computational_scientist` recovery invocation
(`/root/cycle158_mapping_recovery`) twice hit the same platform content filter.
The second attempt nevertheless left a reviewable two-file candidate and test
evidence in the shared workspace and published draft PR #89. Lead-assistant work
then verified that candidate, preserved the live PR #88 closure updates, and
fast-forwarded PR #89 without force.

Frozen PR #89 identity:

- head: `b260c839bbe0c62ef8848c330a44b57a6d221557`
- tree: `bcb128c197ee825a3410981167b98f11fdbbc34c`
- current base: PR #88 head `46223a92b0984fdf8b2ba47d9d7454b3eb1fd76d`
- ordered parents: `698e79294a2141b1ce57043eaa1234be392557da`,
  then current base `46223a92b0984fdf8b2ba47d9d7454b3eb1fd76d`
- net diff from current base: exactly two modified paths, no additions/deletions:
  `src/council/source_mapping.py` and
  `tests/test_source_body_shared_key_mapping.py`
- 531/533 base blobs retained exactly; the two remaining blobs are the intended
  modifications.

The validator now materializes canonical identities and body/source/URL pairs
from private immutable tuple rows captured by private loaders. Exported
compatibility dictionaries are inspection snapshots only and are not acceptance
authority. The regression proves both mutation and rebinding cannot authorize
changed records; the canonical fixture remains four mappings, source bodies 0/4,
promotions zero and Phase 1 IN_PROGRESS.

## Exact-head execution evidence

Lead local check on the two repair blobs over the rejected exact tree:

- focused source-mapping: 25/25 PASS;
- full discovery: 522/522 PASS with hash seeds 17 and 8675309;
- compileall PASS;
- safe-water: 7,424 bytes, SHA-256
  `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`,
  byte-identical to the tracked golden.

Final native exact-head CI for PR #89:

- run `35178338364`, job `105064898880`: SUCCESS;
- affected Unicode contract tests: 27/27 twice;
- complete repository suite: 557/557 twice;
- full log SHA-256:
  `31d133b116ed279ea0b76b48124ac2739dc9a539ab48d9daf6b564b4f39e3337`
  and
  `e764b577eb0c6118bdcf2b4813ffb066928e66f07547b5307f405396f445b9ff`;
- artifact `10479233871`, ZIP SHA-256
  `a5cfcff0de72c54e261ca308c95ffb1e764025550e15ac822178300a113575ca`;
- receipt bound exact head/tree and unchanged checkout.

## Fresh independent exact-head review of PR #89

P1-S01 runtime `/root/cycle158_safety_review`:
**PASS_BOUNDED_SOFTWARE**.

- prior public-table mutation/rebinding case rejected
  `AUTHORITY_IDENTITY_DRIFT`;
- compatibility dictionaries were not consulted;
- canonical result remained four mappings and 0/4 authenticated bodies;
- 25/25 focused tests twice, local 522/522, and exact CI 557/557 twice.

P1-M01 runtime `/root/cycle158_metrology_review`:
`PASS_BOUNDED_REPRODUCIBILITY`.

- exact commit preimage, tree, ordered parents and two-file diff authenticated;
- 557/557 full tests under seeds 23 and 424242;
- 271/271 broad affected tests twice; 25/25 focused;
- source-map 44/44 payload inventory, 11,529-byte preimage and root
  `bfdd61871910b4e1fb09acbab0bea1fc8262765d3d1868799530f194e6781985`;
- accounting: 143 cases twice, 3,472 component executions, 4,158 assertions;
- safe-water byte-identical; CI artifact digest independently matched.

A wrong unittest class name caused one diagnostic loader error during Metrology
work; the corrected selector passed. It was a command-selection error, not a
candidate defect.

## Remaining gates

- PR #89 is draft and unmerged; current independent passes bind only the exact
  frozen head/tree above. Any movement requires fresh review.
- Source bodies remain explicitly unauthenticated 0/4. No theoretical or
  practical physical capability is inferred.
- Phase 1 remains IN_PROGRESS; Vishnu remains REJECTED and Mahesh DIGITAL_ONLY
  until their broader requirements are independently satisfied.
- Maintainer integration of the reviewed stack is still pending; main is
  unchanged.
