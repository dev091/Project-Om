# Cycle 188 — PR #110 workflow recovery, Safety rejection retained

Timestamp: 2026-09-18T07:17:58Z

## Scope and immutable inputs

This bounded cycle continued from Cycle 187 operations commit `6dfcc8655269fcab3aa44da366fc8837a75244b9` and retained PR #109's zero-job workflow failure as rejected evidence. Preflight rechecked main, the operations branch, the live heads/reviews of PRs #1/#2/#3, PRs #107/#109, the current plan/status/council/research-council and workbench instructions, and the integration plan from its actual branch. No newer recovery PR or competing owner was found before implementation.

- Main remained `9a6265a503dcaf2e56298927355859e9e8aa6b9c`.
- PR #1 remained `934fc0194b014b65588191f61ec698ffe1d864d0`.
- PR #2 remained `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`.
- PR #3 remained `d2800e79b6cea92058e587e860553d44f3442fcf`.
- Recovery parent was the reviewed PR #107 head `9cb4dea3985ecfee3a735082e347bd5c6c170f06`, tree `fc8877e4a2c44f2bfdb7601b8c89ae35eca928f9`.
- Rejected PR #109 head `d66a00dfff9bd327a414398bc7f58cdabd69ca4e` was not rewritten.

## Published candidate

The Computational Scientist published [Draft PR #110](https://github.com/dev091/Project-Om/pull/110) from a fresh branch directly rooted at PR #107.

- branch: `feature/pr107-sidecar-ci-context-fix-cycle188`
- exact head: `86642b3e2c8d89eebfe263130c75b7f4019275fe`
- exact tree: `eb00139e6ec3035db4cc7332f26abbf1b64a5be8`
- shape: one commit, sole parent PR #107, exactly three mode-`100644` additions, `+752/-0`
- inherited PR #107 blobs: `640/640` byte-identical; zero modified/deleted
- `main`, PR #107, PR #109 and historical workflows were not changed

The exact candidate removes the invalid job-level `${{ runner.temp }}`, keeps `pull_request`, `permissions: contents: read`, exact-head/full-history checkout and `persist-credentials: false`, and pins official actions to the major-tag commits independently resolved from the official action repositories on 2026-09-18:

- `actions/checkout` v4: `11d5960a326750d5838078e36cf38b85af677262`
- `actions/setup-python` v5: `a26af69be951a213d495a4c3e4e4022e16d87065`
- `actions/upload-artifact` v4: `ea165f8d65b6e75b540449e92b4886f43607fa02`

Added-file identities:

| path | bytes | Git blob | SHA-256 |
|---|---:|---|---|
| `.github/workflows/pr107-sidecar-ci.yml` | 2,628 | `202132f118fe6a101f0c11185b682453812f7bc9` | `11586e969820f8aa918ae8cad458ad0922ab4b03ef31b025ca5fda99946a21f5` |
| `tests/test_pr107_sidecar_ci.py` | 10,929 | `d95a12ab8014db44847b2d3ea0d13101d2b613d7` | `55e19d93e5237b640e6ca3b0b9cb7bb420fc59009a3e9104bce3effd730b5777` |
| `tools/verify_pr107_sidecar_ci.py` | 16,921 | `7e043b0b05571311ef09b0f76d8008dc8c350fa5` | `6378c5add2e81438ed2194d547e138f9b2a67ecac8eec7e6825415ae2ef32ee8` |

Verifier normalized self-SHA-256: `2522c7dd3abf0650e02dd93f4d81f2d53524d5674b6c37af917f556434ca6cb0`.

Local implementation evidence: focused 17 tests twice under `PYTHONHASHSEED=17` and `8675309`, each 16 pass plus one expected GitHub-only skip; `py_compile`, declared-content binding and self-hash replay passed. Ruby YAML diagnostics were unavailable locally and recorded rather than treated as a pass.

## Exact-head native execution

The dedicated workflow [run 35318132316](https://github.com/dev091/Project-Om/actions/runs/35318132316) executed on exact head/tree as a `pull_request` run and completed `SUCCESS`.

- workflow: `PR107 Non-Authenticating Sidecar CI`, workflow ID `361090999`
- job `105514262482`: one real nonempty job; every reported setup, checkout, test, verifier, archive and upload step succeeded
- focused test execution: `17/17` PASS
- verifier replay: seeds 17 and 8675309; receipts byte-identical
- receipt SHA-256: `48c9b7443e0e0ddad198c7d2bf0ae08ca4eb458a7369fa1fa871458ff75bdda7`
- artifact `10536365081`: 11,476 bytes; GitHub/download ZIP SHA-256 `1539bc8e6b1bbe2c9b75faf59de3d57fac8ff034ce2da1716d2ef1cfb05ea976`
- exact-head tar SHA-256: `51453a09c7c3298fcd7df38add95068e3a74336d5585bf4d4a0f15fd35ed5de8`
- tar contains only the three declared paths and rehashes to the GitHub bytes above
- receipt reports `640/640` base blobs preserved, no unexpected additions, clean tracked/untracked checkout, and `CONTRACT_VALID_ONLY / NON_AUTHENTICATING`; accepted/authenticated/evidence-promoted/Vishnu/Mahesh/Phase1 flags remain false

Inherited [Unicode/full-suite run 35318132282](https://github.com/dev091/Project-Om/actions/runs/35318132282), exact job `105514262374`, succeeded:

- Unicode affected suite: `27/27 ×2`
- full repository suite: `701/701 ×2`
- artifact `10535854705`; ZIP SHA-256 `0eeb682ebe21578737971d7b98ce122622f253983fbb2744cc1519cfd31d78fc`
- exact-head receipt reports unchanged checkout

Historical closure runs `35318132310` and `35318132187` remained red at `BRAHMA_NONAUTHENTICATING_METADATA_MUST_DIRECTLY_PARENT_REJECTED_PR105`. They were not weakened, bypassed or relabelled.

## Actual specialist executions

### P1-CI-R1 — `scientific_computing::computational_scientist`

- runtime ID: `/root/cycle188_sidecar_recovery`
- window: `2026-09-18T07:03:37Z`–`2026-09-18T07:10:37Z`
- result: implementation published as frozen Draft PR #110 with the local evidence above
- no main/operations/historical-workflow write

### P1-CI-R2 — `safety_ethics_governance::skeptic_red_team`

- runtime ID: `/root/cycle188_safety_review`
- window: `2026-09-18T07:11:49Z`–`2026-09-18T07:16:25Z`
- verdict: `REJECT_BOUNDED_REGRESSION_CONTRACT`
- no writes

Safety confirmed that the exact current workflow no longer contains the Cycle 187 invalid job-level context and that native execution/artifact evidence is real. It independently found that the new regression helper recognizes only a four-space line whose stripped bytes are exactly `env:`. Valid YAML equivalents evade the policy:

- flow mapping: `env: {C: "${{ runner.temp }}/x"}`
- commented key: `env: # comment` followed by the mapping
- anchor form and quoted `"env"` key also evade the same lexical recognizer

Block-form job `env` was rejected and step-level `runner.temp` was accepted as intended. The exact workflow bytes are currently safe, but the claimed anti-regression contract is not closed.

### P1-CI-R3 — `metrology_verification::reproducibility_reviewer`

- runtime ID: `/root/cycle188_metrology_review`
- window: `2026-09-18T07:11:21Z`–`2026-09-18T07:16:58Z`
- verdict: `PASS_BOUNDED_REPRODUCIBILITY`
- no writes

Metrology independently verified lineage, `640/640` preserved blobs, all identities/self-hash, exact official action pins, real nonempty dedicated execution, `17/17` focused tests, byte-identical receipts, artifact/tar hashes, `27/27 ×2` Unicode and `701/701 ×2` full suites. It retained the hosted-runner non-hermetic boundary and Node 20-to-24 compatibility warnings.

## Lead replay and decision

The lead assistant independently executed the Safety attack against the exact frozen verifier. Results:

- canonical block-form job env: `REJECT RUNNER_CONTEXT_FORBIDDEN_IN_JOB_ENV`
- flow-map job env: `ACCEPT`
- commented job env: `ACCEPT`
- anchored job env: `ACCEPT`
- quoted-key job env: `ACCEPT`

The split verdict is retained. Metrology proves the exact frozen head and native run are reproducible; it does not override Safety's semantic counterexample. Therefore Draft PR #110 overall status is **REJECT** for the stated closed regression contract. It is not integration-accepted or merge-ready.

## Next remediation and unchanged gates

Create a fresh direct successor from PR #107, not a rewrite of PR #110. Replace the ad-hoc indentation recognizer with either:

1. a YAML parser configured to reject duplicate keys and inspect the actual `jobs.*.env` mappings, with dependency/provenance pinned; or
2. a closed lexical grammar/explicit allowlist that rejects every `runner.*` expression outside approved step-level fields.

Add exact regressions for flow maps, commented keys, anchors/aliases, quoted keys and duplicate keys. Then publish a new immutable head, require a nonempty dedicated run and fresh independent Safety/Metrology review.

Publisher-authenticated source bodies remain `0/4`; Vishnu remains `NOT_GRANTED`; Mahesh remains `DIGITAL_ONLY`; Phase 1 remains `IN_PROGRESS`. No physical execution or scientific authentication is claimed.
