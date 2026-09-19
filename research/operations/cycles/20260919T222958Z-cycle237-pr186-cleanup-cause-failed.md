# Cycle 237 — cleanup-cause recovery failed closed

- **Cycle ID:** `20260919T222958Z-cycle237-pr186-cleanup-cause-failed`
- **Lifecycle:** `FAILED_AFTER_SINGLE_DIAGNOSED_RECOVERY`
- **Started (UTC):** `2026-09-19T22:29:58Z`
- **Closed (UTC):** `2026-09-19T22:49:11Z`
- **Task:** `P1-W01 descriptor-produced cleanup causes and task-local concurrency`
- **Overall verdict:** `FAILED_NO_SUCCESSFUL_RECEIPT`
- **Candidate:** [draft PR #186](https://github.com/dev091/Project-Om/pull/186)

## Preflight and source provenance

The lead assistant re-read the current main plan, Phase 1 status, council roster, research-council skill, operations contract, Cycle 236 checkpoint, PR #2 workbench instructions, and PR #3 integration plan. It re-resolved current source heads and reviews:

- main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- operations: `6d1ce9601011b8c05f3f21f87412673a6c07f882`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`; reviews `0`
- PR #2 / exact source base: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`; reviews `0`
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`; reviews `0`
- failed PR #185: `70b0db7625db613583ee7da6c2de199bbbd22c6b`
- Cycle 236 checkpoint blob: `3549f3a3b0f5efbdf4bc2bdc9b71432c5dc6032c`
- main plan blob: `7e167ace4db01204fe509c30a4baa36e38fe3f67`
- Phase 1 status blob: `fbfc86a584516c73e4651127fc6fae650c4a107e`
- council roster blob: `d3876af122f5aebcc57fa1b7bf1500c58f3a27a8`
- research-council skill blob: `a21d362b720a01311fe179d68e4fab57f81f2873`
- operations README blob: `b0c6cc46423052f2190421618356bfa1a37cc6dc`
- PR #2 `AGENTS.md` blob: `e58f6677f778f58f0df16ad537729c3da39879e1`
- PR #2 workbench skill blob: `793dd280bcb8c3d34155fb0c36629f004a9d9e0a`
- PR #3 integration-plan blob: `d9ccb6b2d3a0fbb592d91038ed599bffaa1f5ac8`

PR #185 was the latest candidate at cycle start. No later PR or concurrent owner existed. The specialist created a fresh PR #2-based branch and did not mutate PR #185, PR #2, main, operations or the integration carrier.

## Actual specialist execution

- team/role: `scientific_computing::computational_scientist`
- runtime task ID: `/root/cycle237_cleanup_cause_concurrency`
- input revision: PR #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- acceptance target: closed descriptor-produced cleanup causes; derivation of public result/status from causes and monitor evidence; rejection of result-only/status-only rehashes; task-local container proof without global shared-parent `nlink`; passing concurrent overlap, seed replays, full gate, semantic receipt checks, exact-head clean status and hashed artifacts
- final state: `FAILED_AFTER_SINGLE_DIAGNOSED_RECOVERY`

Safety and Metrology agents were not invoked because successful authenticated receipt count was `0`.

## Initial candidate

PR #186 branch `feat/cycle237-cleanup-cause-concurrency-20260919` was created at `2026-09-19T22:38:59Z` from exact PR #2.

- initial head: `ad0e766721f74b39bf1d3fef442c71d1091cf5ca`
- initial tree: `c8be70f650e732b2442080fa2173a07fd27cab8b`
- commit time: `2026-09-19T22:38:51Z`
- workflow: `Cycle 237 Runtime Cache Recovery`
- [run 35473933756](https://github.com/dev091/Project-Om/actions/runs/35473933756), job `105979779847`
- run interval: `2026-09-19T22:39:02Z` to `2026-09-19T22:39:50Z`
- conclusion: `failure`
- seed 23: `14` tests, `1` failure
- seed 424242: `14` tests, `1` failure
- full gate: `157` tests, `1` failure
- artifact `10593576737`: `8,983` bytes; ZIP SHA-256 `6f00491126597256aa6a242ceed80f7d0722ec8cb913615b5265d3ace7476324`

Initial exact diagnosis: the resource-limit case retained only `residual_present`; the `resource_limit` cause was lost through a stale exception/finalization handoff from the former `errors` field to `causes`. This was the single diagnosed recovery target.

Initial changed blobs:

- `src/council/workbench.py`: blob `bfc34c96ba340f114dcb7f082af22dcfa6ed4711`, `75,833` bytes, SHA-256 `35ee68709e031eb09d8198478924b7add997a0627f3e131698a8abc5179372a3`
- `tests/test_workbench.py`: blob `6b2eee85a0f18467bf2ba5f952271d84341a1f43`, `48,047` bytes, SHA-256 `aa59b350cb8b979a5ad3ae55cda1232e9134c05173cf0be98e34f053626d5458`
- `research/operations/evaluation-authority.json`: blob `aac144a919aa1bee16c6e6ac9922ef38db438a5d`, `4,597` bytes, SHA-256 `757310e612818405b84db8c16f8fcfa25bf688c747f34ba210b469d697175af1`
- workflow: blob `547a6868b86d4bf72531bb2b846493acaaa2072d`, `15,689` bytes, SHA-256 `f5f545d5670839a9359f298592dfc8026cbcbe963fe61dc9626e9397bc1a1ba2`

## Single diagnosed recovery

The specialist advanced the same draft branch once and froze PR #186 at:

- recovery head: `fc3893e7fe2ff89a4492a9e4e565b0f10676fd41`
- recovery tree: `0f283eeac86cfc35c024e705c6854d4932d2a34f`
- commit time: `2026-09-19T22:42:21Z`
- [run 35474111126](https://github.com/dev091/Project-Om/actions/runs/35474111126), job `105980253025`
- run interval: `2026-09-19T22:42:49Z` to `2026-09-19T22:43:45Z`
- conclusion: `failure`
- seed 23: `14` tests, `4` failures
- seed 424242: `14` tests, `4` failures
- full gate: `157` tests, `4` failures
- artifact `10593672973`: `9,378` bytes; ZIP SHA-256 `3c1ce3dab2702243b9187f941e7a64bf4d47c059a1031841098fcc3356c485c0`

Recovery changed blobs:

- `src/council/workbench.py`: blob `adc49d0b528b997a12b9a321f868440339acc4e6`, `75,542` bytes, SHA-256 `2ddc15d5578166f6bf8feb507a99fe0fa19703bf4e1382675ac1c543d70bff56`
- `tests/test_workbench.py`: blob `6b2eee85a0f18467bf2ba5f952271d84341a1f43`, `48,047` bytes, SHA-256 `aa59b350cb8b979a5ad3ae55cda1232e9134c05173cf0be98e34f053626d5458`
- `research/operations/evaluation-authority.json`: blob `93f52f3ded657a3399a5dbf8497652c3509c53e3`, `4,597` bytes, SHA-256 `228c8b942a28bc5549af32ab08f08fda7393a62f2c394b834a8395afe1699a3c`
- workflow: blob `e6b16e1749898de493918ec4d9f9ef0456e38cc6`, `15,866` bytes, SHA-256 `4e4d678c4554c9668cec822fc7eeb21e5c5c13c02b43218219a48bfb647ee394`

Recovery logs:

- seed 23: `6,286` bytes, SHA-256 `bfabd34b3e6431711aa12ffbb376b465367098f83e41a1d2f6ae7c1575278540`
- seed 424242: `6,302` bytes, SHA-256 `ca4ac682e78839fece592099d46bc2d696cda3c7800a1629deba6a1818317581`
- full seed 17: `25,855` bytes, SHA-256 `0e710487b3cd600e6f3b57575c464a3b4143bed10ab02e0461ddc570f3c8c574`

All controller and executed-worktree pre/post status evidence was empty: `0` bytes, SHA-256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`. Harness caches were removed:

- seed 23: `149` entries, `3,395,103` bytes
- seed 424242: `149` entries, `3,395,119` bytes
- full gate: `522` entries, `9,125,870` bytes

Every harness receipt retained `returncode=1`; authenticated successful receipts: `0`. Uploaded artifacts are failed-run evidence only.

## Remaining blockers, contradiction and uncertainty

The task-local shared-parent repair worked: the true three-task overlapping lifecycle regression passed without a global parent-`nlink` false positive. That boundary must be preserved.

The semantic verifier still falsely accepts:

1. a rehashed `cleanup_failed / identity_changed` receipt with an empty cleanup-cause list;
2. a rehashed `cleanup_failed / unsafe_entry` receipt with an empty cleanup-cause list;
3. a `cache_limit / resource_limit` tuple with `cleaned=false`, `residual_state=present`, no monitor violation and zeroed observed resource counters.

Thus the cause/result/status/residual/monitor relation is not yet closed. A non-clean public result still does not always require independent causal evidence. This is a reproduced test failure, not scientific or institutional acceptance.

The evidence workflow also references the shell-local `log` variable after the Python heredoc, causing `log: unbound variable`. The underlying logs and receipts were uploaded and hashed, but the harness defect must be fixed before a successful receipt can be trusted.

The next candidate is falsified if any non-clean result can have an empty cause list, a resource-limit result lacks measured/monitor limit evidence, a success receipt contains any cause or violation, or concurrent task-local containers again interfere through shared-parent metadata.

Runtime monitoring remains periodic 10 ms sampling. It cannot prove absence of mutations entirely between samples or during scheduler stalls.

## Gate truth and next ready task

- candidate authority: `NONE / NON_AUTHENTICATING`
- successful authenticated receipts: `0`
- independent Safety review: `DEFERRED_PREREQUISITE_UNMET`
- independent Metrology review: `DEFERRED_PREREQUISITE_UNMET`
- PR #186 reviews at freeze: `0`
- main: unchanged
- PR #2: unchanged
- integration carrier: unchanged
- reference bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`

Next ready task: in a fresh successor, require a non-empty descriptor-produced cause list for every non-clean result; enforce a closed bijection across cause/result/status/cleaned/residual/monitor; require measured or monitor resource-limit evidence even when cleanup leaves a residual; and make the harness tail explicit evidence log paths rather than an out-of-scope shell variable. Do not rerun PR #186 unchanged.
