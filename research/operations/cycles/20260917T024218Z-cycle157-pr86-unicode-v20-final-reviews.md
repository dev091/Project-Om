# Cycle 157 PR #86 Unicode v20 final review receipt

Cycle ID: `20260917T024218Z`

## Outcome

`PASS_WITHIN_DECLARED_SOFTWARE_REPAIR_SCOPE`.

The frozen executable candidate is draft PR #86 head
`35475a9b28bc927ce6eaac77b399498294b2215e`, tree
`058029b3b38f95232e30b3721e6220e8c214e7e0`. This receipt is operations
evidence only; its publication commit is not the tested executable commit.

PR #86 is a bounded successor of PR #84 head
`b4a2de1f82ce5a0259ffa036cc234c36a9578fec`, so the integrated
context-reader/preflight changes remain in ancestry. No main merge, authority,
promotion, deployment, external source-body completion, physical action, paid
infrastructure change, secret change, or 108-file source-mapping integration
occurred.

## Repair boundary and root cause

The prior validator used a finite, hand-maintained confusable-character patch
table. That could not enforce a closed, symmetric comparison policy and left
additional Unicode spellings of Windows reserved device names admissible.
Visual confusability is a Project OM conservative comparison policy, not an
operating-system claim that those code points are byte-identical filenames.

PR #86 pins Unicode Technical Standard #39 revision 34 / Unicode 18.0.0 data.
The build input is 763,128 bytes with SHA-256
`6ed3ee967c9dfdf6677d563c9985182fbc50a2efb7d6059cd57b2e2ce18f5b92`.
The derived repository profile contains 2,269 single-source/ASCII-target rows,
is 30,617 bytes, and has SHA-256
`8f1c6b3c3ee5616cd0293fa067e851673ce1521e1e452a5d70a96cf7b058ac61`.
Unicode License v3 is retained at 1,995 bytes with SHA-256
`e7a93b009565cfce55919a381437ac4db883e9da2126fa28b91d12732bc53d96`.

The comparison profile uses the documented normalization/default-ignorable/
confusable-skeleton ordering, applies the same transformation policy to both
candidate components and reserved references, and keeps four separately
versioned Project compatibility deviations. Skeletons are comparison-only:
accepted original path strings, bytes, canonical JSON, real-LF framing, hashes,
and deterministic ordering are preserved. Missing, corrupt, or incompatible
profile/runtime data fail explicitly.

## Changed paths

1. `.github/workflows/device-case-closure-ci.yml`
2. `docs/cycle156-unicode-security-profile-v20.md`
3. `docs/unicode-license-v3.txt`
4. `src/council/artifact_manifest.py`
5. `src/council/data/confusables-18.0.0-ascii.txt`
6. `tests/test_artifact_manifest_case_closure.py`
7. `tests/test_artifact_manifest_contract_v20.py`
8. `tools/build_unicode_confusable_profile.py`

## Lead validation

Environment: CPython 3.12.14; `unicodedata` 15.0.0; Linux 6.18.44;
FastAPI 0.141.1; httpx 0.28.1; pydantic 2.13.5; PyYAML 6.0.3;
uvicorn 0.53.0.

- Full discovered suite, `PYTHONHASHSEED=0`: 383 passed, 0 failed,
  0 errors, 0 skipped; log SHA-256
  `12a2729890ec37aa6006e1c7988d4d59c188cde56a4e50add6062aa45b945c7d`.
- Full discovered suite, `PYTHONHASHSEED=1`: 383 passed, 0 failed,
  0 errors, 0 skipped; log SHA-256
  `93c2e020f99b9e5e3b5003d6e66e27301f53cfb53246b45e87f7952b39d0a39a`.
- Affected Unicode-policy suites: 27/27 under each seed.
- Unicode plus context targeted suites: 84/84.
- Compileall: exit 0 twice.
- Safe-water analytical replay: exit 0 twice, 7,424 bytes each,
  byte-identical to the approved tracked golden, SHA-256
  `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.
- Profile regenerated from exact pinned upstream bytes and matched
  byte-for-byte.
- Tracked checkout drift: none.

A preliminary green executable commit was superseded solely to include the
exact Unicode license notice. All evidence and independent reviews in this
receipt bind to the final SHA above; no approval was transferred.

## Exact-head CI

Workflow run `35174865003`, job `105054204728`, completed successfully on
the frozen executable SHA/tree.

- affected suite: 27/27 twice;
- full discovered suite: 383/383 twice;
- profile hash, historical fixture availability, exact head/tree, compileall,
  unchanged-checkout, safe-water, and receipt steps: PASS;
- full-run log SHA-256 values:
  `d757bca3e509f01b6a8461c1ad9d086ffe315be43025a0f9f5d094dad6fa1914`
  and
  `73d89d69895aad4a2618d766feab4671ba60763ae83b0270357d30acf22094db`;
- artifact ID `10478261896`, artifact digest
  `sha256:4e0653cf2ea06c98194c331b7eaf556a1709b86015bc35781d33e416e5151ec5`.

## Independent review

### Unicode Safety

Runtime/task identity: `/root/v20_unicode_safety`.
Verdict: `PASS` on exact SHA/tree.

The reviewer independently reproduced the official derived profile, compared
all 4,174 Default_Ignorable code points, inspected all 6,712 upstream rows,
ran 383/383 full tests and 144/144 targeted/context/water tests, rejected
84,470 generated placements from 8,447 profile-derived aliases, verified
7/7 explicit failure injections and 4/4 zero-callback cases, accepted 34
benign multilingual controls across 136 placements with exact identity, and
found 0 newly prohibited paths among 417 tracked paths.

### Metrology and reproducibility

Runtime/task identity: `/root/v20_repro_metrology`.
Verdict: `PASS` on exact SHA/tree.

The reviewer independently parsed 6,712 upstream rows and derived exactly
2,269 rows. Seed 0 and 937 generator runs were byte-identical to the committed
30,617-byte profile; a same-size source mutation failed closed and produced no
output. Full discovery passed 383/383 under each seed; affected suites passed
27/27 under each seed; context-reader/preflight passed 57/57; compileall passed
twice; safe-water was byte-identical twice. Eighty-one thousand eight hundred
twenty reserved-device substitution checks are not claimed: the exact
systematic total was 8,182 substitutions, all 8,182 rejected. Nine accepted
ASCII/Unicode paths and the canonical 1,808-byte root preimage retained exact
identity. All 417 tracked paths remained valid. No tracked drift was found.

## Context recovery and freshness verification

Pinned small reads succeeded for main README/phase status and operations
`CONTEXT-RECOVERY.md` / lookup index. The complete Git/blob route then read
all three large ledgers with nonempty, JSON-valid bodies:

- `execution-state.json`: 2,515,521 UTF-8 bytes, index fresh;
- `current-state.json`: 3,234,561 bytes, index fresh;
- `state.json`: 3,787,205 bytes, index hash stale.

A normal reader returning metadata plus blank body was classified
`BODY_UNAVAILABLE_FROM_READER`, not an empty project. The verified blob route
recovered the complete body. Local preflight classified the absent `gh`
binary as `CLI_UNAVAILABLE`; this was not treated as repository or
authorization failure. Context code was preserved because its test and live
read behavior passed. The stale `state.json` index entry requires controlled
regeneration before that index entry can be treated as current.

## Remaining gates

- PR #86 stays draft and unmerged pending maintainer integration discipline;
  this receipt is not merge authority.
- The stale operations lookup index entry for `state.json` needs controlled
  regeneration.
- The separately reviewed 108-file PR #70/PR #60 source-mapping dependency
  remains a later isolated integration task. It was deliberately not blindly
  merged into this Safety repair.
- Phase 1 remains `IN_PROGRESS`; external source bodies, physical execution,
  production deployment, authority/promotions, billing, credentials, and
  schedules remain outside this repair.
