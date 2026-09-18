# Cycle 189 — PR #112 closed runner-context scanner rejected

Timestamp: 2026-09-18T08:16:28Z

## Continuity and ownership

This cycle continued from Cycle 188 operations commit `29d6b72177a173bc59f17ab7b8a0a6872982c91d`. Preflight re-read the current plan, Phase 1 status, council configuration, research-council/workbench protocols, operations README, Cycle 188 checkpoint, actual feature/integration instructions, and live PR #1/#2/#3/#107/#110 heads and review records.

- main remained `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- PR #1 remained `934fc0194b014b65588191f61ec698ffe1d864d0`
- PR #2 remained `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- PR #3 remained `d2800e79b6cea92058e587e860553d44f3442fcf`
- recovery parent remained PR #107 `9cb4dea3985ecfee3a735082e347bd5c6c170f06`, tree `fc8877e4a2c44f2bfdb7601b8c89ae35eca928f9`
- no newer recovery PR or competing owner existed before implementation
- PR #110 remained rejected for its YAML-layout bypasses and was not rewritten

## Failed first candidate retained

The Computational Scientist first published [Draft PR #111](https://github.com/dev091/Project-Om/pull/111), exact head `fb20d7e382ceaba9a53c4b989ab9a49ea765bc67`, tree `782bf7867443d3f4a2009250b7d01d766764ca3f`, directly from PR #107 with exactly three additions.

Dedicated [run 35322643907](https://github.com/dev091/Project-Om/actions/runs/35322643907) had a real job and passed the core policy work:

- focused GitHub suite `19/19`
- verifier twice under independent seeds
- exact parent/layout/content/non-authentication checks
- exact-head archive creation

It failed at artifact upload because `actions/upload-artifact` rejected the path containing `../`: `Invalid pattern ... Relative pathing '.' and '..' is not allowed`. No artifact was created. PR #111 was not rerun or rewritten and remains retained failed evidence.

## Fresh corrected candidate

The specialist then published [Draft PR #112](https://github.com/dev091/Project-Om/pull/112) as a fresh one-commit branch directly from PR #107.

- branch: `phase1-pr107-sidecar-ci-closed-runner-context-cycle189-v2`
- exact head: `a91884852f9b79db45a9fd7b731026729d10f3ec`
- exact tree: `a917d09b2de6c49a28c2ad22bd7812b64729a9c2`
- one commit, one exact parent, `1 ahead / 0 behind`
- exactly three mode-`100644` additions, `+804/-0`
- all `640/640` PR #107 blobs preserved; zero modified/deleted
- fixed external audit path: `/tmp/project-om-pr107-sidecar/`; no `..` and no GitHub `runner` context expression
- cleanup and final clean-checkout assertions retained
- full action commit pins, pull-request-only trigger, `contents: read`, exact-head/full-history checkout and `persist-credentials: false` retained

Exact file identities:

| path | bytes | Git blob | SHA-256 |
|---|---:|---|---|
| `.github/workflows/pr107-sidecar-ci.yml` | 3,000 | `adac1c925941898fc65148d321ed19ebc80b1d7c` | `57f233893380b54081e2b49d06e1bce1c9f229b113d806169852599f21530bd9` |
| `tests/test_pr107_sidecar_ci.py` | 12,735 | `7087181202bf3794dd0d1da5ffc78a7c10d87792` | `1ca4c5891dbd67a0941c207c6d4adc16eb0088e3661e21d5f652eb2ed9665428` |
| `tools/verify_pr107_sidecar_ci.py` | 17,249 | `b2018e4ab9f381a429f2e209b9cc903591ba9b74` | `a99242d8c7f97833405ac7c732cf5c033c35d032b804890e23d47a26e01f00fd` |

Normalized verifier self-SHA-256: `6622c63f3735535d8fe1d47a55e3a0f909defd4be4c0d7b796c507784d2a46ed`.

Local focused evidence under `PYTHONHASHSEED=17` and `8675309`: `19` discovered per run, `18 PASS + 1` expected GitHub-only skip; compilation `2/2`; declared-content/self-hash replay PASS; actual workflow reported three GitHub expressions and zero raw `runner` contexts.

## Exact-head native execution

Dedicated [run 35322859191](https://github.com/dev091/Project-Om/actions/runs/35322859191), job `105529061422`, executed on exact PR #112 head/tree and completed `SUCCESS`.

- one real nonempty job; every checkout, setup, focused-test, verifier, archive, upload and cleanup step succeeded
- native focused tests: `19/19`
- verifier ran twice under seeds 17 and 8675309
- receipts byte-identical; SHA-256 `4fabbbdc5f3524e9fcb6b872074c082f84af30073ff373825440e89a4180c989`
- artifact `10537159076`: 12,098 bytes; GitHub/local ZIP SHA-256 `e7b1f02cb089aee1d1a0c702b2d7e637af1f5de88669a1d3cc849e92bdf8416d`
- exact-head tar SHA-256 `a7726ea3ea3c88ca03250cd1db3b9e7a5d99eb93f82700e9b5892c6ed2553d26`
- tar contains only the three declared files and rehashes to the GitHub identities above
- receipt remains `CONTRACT_VALID_ONLY / NON_AUTHENTICATING`, with accepted/authenticated/evidence-promoted/Vishnu/Mahesh/Phase1 false

Inherited [run 35322859186](https://github.com/dev091/Project-Om/actions/runs/35322859186), job `105529061205`, also completed `SUCCESS`: Unicode `27/27 ×2`, full repository suite `703/703 ×2`, unchanged checkout. Artifact `10536894653` has ZIP SHA-256 `62d4cfc1908ed06a49e30c9fbb3e5765a9a6f1f6e3636f5da4e0b03228fd999f`.

Historical closure runs `35322859209` and `35322859244` remained red at `BRAHMA_NONAUTHENTICATING_METADATA_MUST_DIRECTLY_PARENT_REJECTED_PR105`. They were not weakened or relabelled.

## Actual specialist executions

### P1-CI-R4 — `scientific_computing::computational_scientist`

- runtime ID: `/root/cycle189_sidecar_closed_grammar`
- window: `2026-09-18T08:00:59Z`–`2026-09-18T08:09:21Z`
- published PR #111 failure and fresh PR #112 recovery; no main/operations write

### P1-CI-R5 — `safety_ethics_governance::skeptic_red_team`

- runtime ID: `/root/cycle189_safety_review`
- ended: `2026-09-18T08:14:29Z`; start retained by runtime invocation record
- verdict: `REJECT_BOUNDED_EXPRESSION_DELIMITER_BYPASS`
- no writes

Safety found that `check_workflow_context_scope()` closes an expression at the first `}}` even when that delimiter occurs inside a valid single-quoted GitHub expression string. It accepted forbidden examples including:

- `${{ format('}}', runner.temp) }}`
- `${{ format('{{x}}', runner.temp) }}`
- doubled-single-quote and nested-expression-literal variants

GitHub's official runner parser tracks whether it is inside a single-quoted string before treating `}}` as the closing delimiter. Exact current workflow bytes are safe, but the claimed closed scanner is semantically incomplete.

### P1-CI-R6 — `metrology_verification::reproducibility_reviewer`

- runtime ID: `/root/cycle189_metrology_review`
- ended: `2026-09-18T08:14:23Z`; start retained by runtime invocation record
- verdict: `REJECT_BOUNDED_REPRODUCIBILITY_CONTRACT`
- no writes

Metrology independently found a distinct YAML-decoding bypass. Valid YAML double-quoted escapes such as `\\u0072unner`, `\\x72unner`, escaped `$`, and escaped braces are accepted by the raw scanner but deserialize to forbidden `${{ runner.temp }}`. YAML 1.2.2 defines these escape forms in double-quoted scalars: <https://yaml.org/spec/1.2.2/#57-escaped-characters>.

## Lead replay and decision

The lead independently replayed the exact scanner algorithm and YAML decoding. Results:

- single-quoted-expression delimiter attacks: scanner `ACCEPT` with one checked expression while decoded text still contains `runner.temp`
- `\\u0072unner` and `\\x72unner`: scanner `ACCEPT`; YAML decodes exactly to `${{ runner.temp }}`
- escaped dollar/braces: scanner checks zero expressions and `ACCEPT`; YAML decodes exactly to `${{ runner.temp }}`

Both specialist rejections are retained. Green exact workflow execution proves this frozen workflow runs; it does not prove the generic closed regression contract. PR #112 overall verdict is **REJECT** and it is not integration-accepted or merge-ready.

## Next remediation and unchanged gates

The next candidate must start fresh from PR #107 and must not rewrite PR #111 or #112. It should use YAML-semantic scalar inspection with duplicate-key fail-close and explicit dependency/provenance control, or a deliberately much narrower closed workflow grammar. Its GitHub-expression scanner must:

1. decode YAML scalar semantics before scanning;
2. match GitHub's quote-aware `}}` handling, including doubled single quotes;
3. reject nested openers outside quoted strings;
4. add exact `\\x`, `\\u`, `\\U`, escaped delimiter/token, quoted-delimiter and nested-literal attacks;
5. publish a fresh immutable head, nonempty native run and independent Safety/Metrology reviews.

Publisher-authenticated source bodies remain `0/4`; Vishnu remains `NOT_GRANTED`; Mahesh remains `DIGITAL_ONLY`; Phase 1 remains `IN_PROGRESS`. Main is untouched and no scientific or physical execution claim is made.
