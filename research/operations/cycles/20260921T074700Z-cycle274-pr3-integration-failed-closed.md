# Cycle 274 checkpoint — PR #3 reviewed-head integration failed closed

- Cycle: `274`
- Tasks: `P1-I01`, `P1-I02`
- Status: `FAILED_CLOSED`
- Review readiness: `NOT_REVIEW_READY`
- Actual specialist: `software_engineering::integration_engineer`
- Runtime: `/root/cycle274_pr3_integration_update`
- Started: `2026-09-21T07:05:38Z`
- Completed: `2026-09-21T07:47:00Z`
- Phase 1: `IN_PROGRESS`

No independent integration reviewer was started because the exact-head repository gate did not pass. CI runners and Python processes are execution evidence, not independent specialist agents.

## Ownership and frozen inputs

Exclusive ownership was clear before publication: PR #3 remained at `d2800e79b6cea92058e587e860553d44f3442fcf` and no later Cycle 274/PR #3 owner or competing candidate existed.

- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`, tree `43e679a004c91db861c7072438c6e3d86ceee677`
- accepted PR #229: `bb177013ba9488a53ceeb086f535fc6b1593618c`, tree `6255cc66fe7160d5a69b214d61607c42528759b1`
- accepted PR #235: `a760e8bcfea06c56db2925655dfc29d2bffa04f1`, tree `090bb65ae806eac93aa65d2377dea8855150222f`
- PR #235 accepted anchor: `df77f7ba8a7ffd67b9da518dc51eeee578878822`
- original PR #2 base: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`

The machine map covered 52 reviewed/retained paths. The initially constructed map had 48 exact blobs and four explicit PR #229/PR #235 collisions:

1. `research/operations/evaluation-authority.json`
2. `src/council/repository_trust.py`
3. `src/council/workbench.py`
4. `tests/test_workbench.py`

Before publication, 21 locally newline-normalized source files were replaced by their exact reviewed Git blob SHAs. The bounded recovery additionally marked two retained PR #3 integration tests as integration-modified and recorded the two CI workflow changes. No source PR or main ref was changed.

## Candidate history and operations authority

Existing draft PR [#3](https://github.com/dev091/Project-Om/pull/3) was advanced only by non-forced fast-forwards.

- initial published Cycle 274 head: `966d2b0b8b3af8507fe0dd85ef74eb2f4a85e2fa`, tree `51ff05a76c39848c9ddc39d6b0a862de6baf29f2`
- bounded recovery/current PR #3 head: `4570401836b43e0dffd812e547bb08123721bb83`
- current tree: `356bf56e9f0a281664eb05e4acfc9f39b2f5c075`
- recovery parent: `966d2b0b8b3af8507fe0dd85ef74eb2f4a85e2fa`
- original integration provenance commit: `347f601afedb537f3afb20113f5c9dc88d51900d`, with prior PR #3 as first parent and PR #1/PR #229/PR #235 as additional parents
- exact source authority manifest blob: `b8eaaacf8ac584f7f1e0d40b3d9defc6630b2c2e`
- manifest SHA-256: `4076388fc3345ed837a31fe3158ebc7716f12c7bcdd6cedc0c6f34cfc93228e0`
- manifest bytes: `11,765`
- recovery authority commit: `0e64f4cec87810d7c5b419b4350be6807d7ae535`
- recovery index commit: `c2fbb7241db03a6c79f87d7caa95c3574bcef879`
- recovery readiness commit: `f343348eb34ab1d3c422ea9605ea52d6ff40314f`

The source map is `validation/phase1-integration-source-map.json`; the plan is `validation/phase1-integration-plan.md`.

## Initial failed evidence retained

- exact-head workflow run: [35573783696](https://github.com/dev091/Project-Om/actions/runs/35573783696)
- job: `106251034904`
- artifact: `10626802810`, `4,448` bytes
- artifact ZIP SHA-256: `c9b4c31778f8aa556665502eb6660370eef8294f2fbf6fcc33478cb1c84b6afe`
- failure: default PR checkout selected synthetic merge `7ddeb3a91e1cdc8bdbc86f1da6b53e40e49e43db`, for which no exact readiness record existed; controller cache workflow assertion also returned zero matches.
- generic Research-99 run [35573783759](https://github.com/dev091/Project-Om/actions/runs/35573783759): `313` tests, `9` failures, `9` errors, `3` skips. It exposed the synthetic-checkout authority gap plus stale retained PR #3 blob pins, the new mandatory `--operations-root` CLI contract and protected callable-path mismatch.

## Single bounded recovery and final blocker

Recovery changes were limited to:

- exact PR-head checkout and authenticated operations fetch in both CI workflows;
- distinct external compile/test cache paths;
- explicit repinning/adaptation of the retained PR #3 integration tests to accepted PR #235 contracts;
- corresponding source map, plan and authority updates.

Evidence:

- exact-head recovery run: [35574379973](https://github.com/dev091/Project-Om/actions/runs/35574379973)
- exact-head job: `106252943186`
- checkout, operations fetch, dependencies, compile, startup and clean pre-status: PASS
- focused trust run: `30` tests; `29` PASS, `1` failure
- clean post-status and checksum verification: PASS
- artifact: `10627625335`, `3,844` bytes
- artifact ZIP SHA-256: `144149d6b0b49f5d5b89bd13be9bf4b827eec2a89d1f95f3ae40c4531f78ce38`
- generic exact-head Research-99 run: [35574380052](https://github.com/dev091/Project-Om/actions/runs/35574380052)
- generic result: `313` tests, `1` failure, `0` errors, `3` authenticated-remote-only skips

The sole remaining reproduced failure in both runs is:

`tests.test_cycle255_controller_cache.ControllerCacheIsolationTests.test_controller_python_imports_use_external_cache_and_keep_checkout_clean`

It requires exactly one job-level line matching the Cycle 265 workflow-specific `PYTHONPYCACHEPREFIX: /tmp/project-om-controller-pycache-${{ github.event.pull_request.head.sha }}` convention. The integrated workflows use distinct step-level external caches, so the regex finds zero matches. This is a retained test-to-workflow contract collision, not a passed gate. In the custom workflow, the failure stopped the later workbench, PNA/evidence/water/parallel, golden and full-suite stages; they were correctly skipped.

No second retry was attempted.

## Next remediation and unchanged gates

A fresh successor must treat `tests/test_cycle255_controller_cache.py` as a fifth explicit combined integration path. It must preserve the exact workflow-byte binding and clean-checkout proof while making the cache assertion schema-aware for multiple external, non-repository cache roots (or establish one audited job-level controller cache without reintroducing compile/test reuse). Add omission/substitution and repository-local-cache regressions, publish a new exact authority/readiness chain, and rerun the full gate once on a new head. Only after all exact-head stages pass should an independent integration reviewer start.

Cycle 265 source/run trust acceptance and Cycle 273 workbench acceptance remain scoped to their frozen heads. Source bodies remain `0/4` verified. Vishnu remains `NOT_GRANTED`. Mahesh remains `DIGITAL_ONLY`. Phase 1 remains `IN_PROGRESS`.
