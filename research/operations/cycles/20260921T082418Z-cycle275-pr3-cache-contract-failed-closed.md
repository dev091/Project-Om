# Cycle 275 checkpoint — PR #3 cache-contract integration failed closed

- Cycle: `275`
- Tasks: `P1-I01`, `P1-I02`
- Status: `FAILED_CLOSED`
- Review readiness: `NOT_REVIEW_READY`
- Actual specialist: `software_engineering::integration_engineer`
- Runtime: `/root/cycle275_pr3_cache_contract_recovery`
- Started: `2026-09-21T07:56:59Z`
- Completed: `2026-09-21T08:24:18Z`
- Phase 1: `IN_PROGRESS`

No independent integration reviewer was started. CI runners and Python processes are execution evidence, not independent specialist agents.

## Ownership and frozen inputs

Exclusive ownership remained clear. Draft PR #3 and the operations branch were each advanced only by non-forced fast-forward after checking their exact current heads.

- starting PR #3 head: `4570401836b43e0dffd812e547bb08123721bb83`, tree `356bf56e9f0a281664eb05e4acfc9f39b2f5c075`
- accepted PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`
- accepted source/run trust PR #229: `bb177013ba9488a53ceeb086f535fc6b1593618c`
- accepted workbench PR #235: `a760e8bcfea06c56db2925655dfc29d2bffa04f1`
- starting operations head: `220f963ec93529c6a37285d3986d9801fa89fa79`
- Cycle 274 failed-closed checkpoint and its artifacts remain unchanged.

No main, source PR, permission, credential, billing, deployment or physical-system state was changed.

## Bounded cache-contract candidate

The Cycle 274 controller-cache failure was addressed as the fifth explicit combined integration path. The candidate:

- parses the exact manifest-bound workflow as YAML rather than matching one Cycle-265-specific line;
- requires every Python-bearing step to resolve an effective job/step `PYTHONPYCACHEPREFIX`;
- permits multiple disjoint external absolute roots under `/tmp/` or `${{ runner.temp }}/`;
- binds each root to `${{ github.event.pull_request.head.sha || github.sha }}`;
- rejects omission, repository-local paths, relative/traversing paths, `${{ github.sha }}` substitution, literal/unexpanded `HEAD`, and duplicate cache reuse;
- retains exact workflow byte/blob/SHA-256/size binding and clean-checkout proof.

Local affected cache tests passed `3/3` before publication.

Initial candidate:

- head: `aa9ce02334bb73dd54ce6a76fe3782e87b58b2b8`
- tree: `9731cd3ad2964bec5cb273f87db3012f38f5b70f`
- manifest blob: `1a50822ed8f80569dee18d323436105e0c29f7b3`
- manifest SHA-256: `dfe5e8893e0622a688d9a5b5805ad66de68396fe46516a89c44dd38251ed087c`
- manifest bytes: `12,037`
- authority/index/readiness commits: `4b65ce8b050331866c4263fb2c4933696b740cbc` / `1db36184a2efce7c77cd09b2b6650554159061ac` / `e741b1da06ce6ba40168567afc3c5434d5815264`

Initial exact-head evidence:

- Research-99 run [35576637787](https://github.com/dev091/Project-Om/actions/runs/35576637787): `315` tests, `1` failure, `3` skips
- Cycle 275 run [35576637819](https://github.com/dev091/Project-Om/actions/runs/35576637819): cache/trust `32/32`, workbench `109/109` with three remote-only skips, PNA/evidence/water `78/78`; parallel/integration `22/23`
- retained Cycle 274 workflow run [35576637821](https://github.com/dev091/Project-Om/actions/runs/35576637821): same stale-pin failure
- sole failure: retained `tests/test_phase1_parallel_combined.py` still expected the prior authority blob `b8eaaacf...` rather than the generated Cycle 275 manifest blob `1a50822e...`
- Cycle 275 artifact `10628012397`: `10,572` bytes, 12 ZIP entries, SHA-256 `82f39d58996bd1910bceb4a48325170a37dd17636ef510d83128586af2430caf`; inner checksums `11/11` verified independently
- golden and full gates were correctly skipped; pre/post status captures were clean.

## Single bounded recovery and final blocker

The one permitted recovery repinned the retained assertion and recorded the exact generated blob in the source map. It did not change accepted source inputs or weaken a gate.

Final frozen candidate:

- PR #3 head: `7edaa9530dc9f51f332d4898d3c486789cb2c228`
- tree: `01138cecfd19530dc3de80ef96dcabaf857f42e1`
- recovery authority/index/readiness commits: `f6f1691673273a34e5d40086bf08778c543bfabc` / `7493a62c301727bec572aa8f4b984f41487f27a1` / `be379b44e9c045af1e3b353c2393790f1611e3f2`

Recovery evidence:

- Research-99 run [35577066023](https://github.com/dev091/Project-Om/actions/runs/35577066023): `315/315` PASS, three authenticated-remote-only skips
- retained Cycle 274 run [35577066057](https://github.com/dev091/Project-Om/actions/runs/35577066057): all stages PASS; full `315/315`, three skips
- Cycle 275 run [35577066033](https://github.com/dev091/Project-Om/actions/runs/35577066033): checkout, authority fetch, install, compile/startup, cache/trust `32/32`, workbench `109/109` with three skips, PNA/evidence/water `78/78`, parallel/integration `23/23`, golden bytes and clean proof PASS
- Cycle 275 full suite: `314/315`, three skips; one failure
- exact failure: `test_workbench.WorkbenchTests.test_cache_regressions_replay_under_distinct_hash_seeds` at seed `23`; its nested six-test replay errored in `test_cache_byte_and_entry_limits_fail_closed_with_observed_counts(field='entries')` because `run_batch` raised `RuntimeError("workbench package failed internal verification")`
- Cycle 275 artifact `10628269624`: `19,164` bytes, 14 ZIP entries, SHA-256 `7a491d9288aa387a20b49af63eb738b09a6b4f73879992df8900aa7b85997220`; inner checksums `13/13` verified independently; exact head/tree and empty pre/post status verified
- retained Cycle 274 artifact `10628369070`: `18,757` bytes, 14 ZIP entries, SHA-256 `c5ea1c5cba89f3994359ed4add0b126ad8b5a15552f3d27c032cfbfd3e346d59`; inner checksums `13/13` verified independently.

The same frozen head and `315`-test suite passed in the generic and retained Cycle 274 workflows but failed once in the new Cycle 275 workflow. That is evidence of an environment/order/timing-sensitive workbench verification instability, not permission to choose the successful runs and ignore the failed authoritative workflow. No unchanged rerun or second recovery was attempted.

## Next remediation and unchanged gates

A fresh cycle must reproduce the seed-23 nested six-test replay under the Cycle 275 full-step environment, compare the three exact-head workflow environments and isolate the internal package-verification contradiction before changing code. It should add a deterministic regression for the observed entry-limit receipt/package mismatch and only then publish a separately versioned candidate and fresh authority/readiness. PR #3 remains draft and unmerged; this head is not review-ready.

Cycle 265 source/run trust acceptance and Cycle 273 workbench acceptance remain scoped to their frozen heads. Source bodies remain `0/4` verified. Vishnu remains `NOT_GRANTED`. Mahesh remains `DIGITAL_ONLY`. Phase 1 remains `IN_PROGRESS`.
