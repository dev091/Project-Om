# Cycle 231 — exact bytecode side effect diagnosed; sole containment recovery failed closed

- **Cycle ID:** `20260919T170008Z-cycle231-pr179-pycache-containment-failed`
- **Lifecycle:** `FAILED_AFTER_SINGLE_DIAGNOSED_RECOVERY`
- **Started (UTC):** `2026-09-19T17:00:08Z`
- **Specialist closed (UTC):** `2026-09-19T17:14:44Z`
- **Task:** `P1-I01 integration-carrier executed-worktree side-effect diagnosis and bounded recovery`
- **Overall verdict:** `FAILED_NO_AUTHENTICATED_RECEIPT`

## Continuity and ownership

The lead assistant re-read the current main plan, Phase 1 status, council roster, research-council skill, operations contract, Cycle 230 checkpoint, PR #1/#2/#3 heads and reviews, PR #2 workbench instructions, and the actual PR #3 integration plan. Exact preflight heads were:

- main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- operations: `c81e25f2f377cbd16129c45ba6780a0ff6d10f72`
- Cycle 230 checkpoint blob: `1b8c28c5aed5cf5f02a7d32287cfcbc6a1d02464`
- failed predecessor PR #177: `dfcaf987f354bb1fb1b0ba1d9ad1fc67477e11ad`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`; reviews: 0
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`; reviews: 0
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`; reviews: 0

No newer PR or active owner existed at cycle start. PR #177, main and operations were not modified by the specialist. The source branches were published as fresh main-based draft PRs and retained separately.

## Actual specialist execution

One task-scoped specialist ran:

- runtime task identity: `/root/cycle230_provenance_log_recovery` (new Cycle 231 turn)
- team / role: `scientific_computing::computational_scientist`
- observed runtime: approximately `2026-09-19T16:59:00Z–17:14:44Z`
- question: identify the exact post-suite side effect without guessed exclusions, then attempt at most one evidence-backed recovery
- ownership: diagnostic and its sole recovery only; no operations writer role
- independent Safety and Metrology were correctly deferred because no successful receipt was published

## Diagnostic candidate — draft PR #178

- PR: https://github.com/dev091/Project-Om/pull/178
- branch: `integration/cycle231-suite-side-effect-diagnostic`
- frozen head: `02d03a523ea53a2d70253d328c3c66b17d316ab7`
- tree: `82f0396a5cc9a71950212d6ada19aa99c6745fe2`
- ordered parents:
  1. PR #122 `75d1caba89e907d8750914535a0ac458503d2269`
  2. reviewed PR #170 `9144128b7b255c21d91baf1c181221ead9d04f9a`
- payload tree: `98f7844accf70122d79bd3a600bba4dc67074c40`
- evidence reuse: `NONE`
- workflow blob: `135f80a8115a0d0eacf98d19f95a0324d038353c`
- tests blob: `201e9c9d3adb224bd3bbded270ae4eee8e386afa`
- verifier blob: `0750e4dcacbdbdaf66220bc31b2ed7def486dab9`
- manifest blob: `8fe9257c6b03970c41a6ac9edcc17572740b2f40`

Local inspected-code checks were `py_compile` PASS and focused `35/35 ×2` PASS under seeds 23 and 424242.

Dedicated run https://github.com/dev091/Project-Om/actions/runs/35456963796, job `105933861248`, runner worker `{0008dcc3-5213-4dfd-90ab-c593031697de}`:

- exact checkout/control: PASS
- focused tests: `35/35 ×2` PASS
- exact-head preflight: PASS
- full seed-17 discovery: `888/888`, `OK`, 40.266 seconds
- immediate bounded NUL status gate: FAILED CLOSED
- receipt and second suite: not run

Exact preserved side-effect evidence:

- `git status --porcelain=v1 -z --untracked-files=all` bytes: 2,650
- SHA-256: `fd5165b19037e0b2022ac8bab29a0d89ec356916a90496742e1e1d6aa98d09ad`
- entries: 48
- all entries were untracked CPython 3.12 `.pyc` files
- one entry under `examples/**/__pycache__`; 47 under `src/**/__pycache__`
- artifact `10588403721`: 20,447-byte ZIP, SHA-256 `f7a5beb6dbbc82f72cbb494f0ec17d7f5bbf5727be2dac7047b1d5ba1e0397d1`

## Sole diagnosed recovery — draft PR #179

- PR: https://github.com/dev091/Project-Om/pull/179
- branch: `integration/cycle231-suite-side-effect-containment-recovery`
- frozen head: `5a23bb58851a6b057badc69cb658d845f0e3583e`
- tree: `9d0d612e07568d7fe3da3538b4724983f430450e`
- ordered parents and payload tree unchanged
- workflow blob: `1da3dc06141656a8464a4911d5d3927b01b37516`
- tests blob: `552c0f0959d153adfde19d383dea2106f09eafb5`
- verifier blob: `b263c78653e6079584282def4ba88c2a7577a394`
- manifest blob: `0547cdc3c9c4c1681d2956229ee437d6d8ad3741`

The recovery bound the exact `examples` and `src` directory identities/modes and removed write bits only during the suite. Local `py_compile` and focused `35/35 ×2` passed.

Dedicated run https://github.com/dev091/Project-Om/actions/runs/35457333251, job `105934838866`, runner worker `{def042f5-0b75-4e17-8888-6e06b82b65ea}`:

- exact checkout/control: PASS
- focused tests: `35/35 ×2` PASS
- exact-head preflight: PASS
- full seed-17 suite: `885/888` PASS, 3 failures, 33.110 seconds
- second suite and receipt generation: skipped
- artifact `10588169433`: 20,218-byte ZIP, SHA-256 `9302d36dcbeb90b9d95593c7a0be89c3fcd36a58148b09923cd83f2164f1f4ef`

The three failures were `test_phase1_combined.test_both_cli_paths_execute_under_command_workbench` and two `WorkbenchCliPackageTests`; each failed because the workbench compile task could not write its required bytecode.

## Diagnosis and negative result

The causal chain is now repository- and run-backed:

1. `examples/verified_task.py` deliberately executes `compileall.compile_dir(root / "src", quiet=1)`.
2. `src/council/workbench.py` launches child tasks with a minimal environment containing `PYTHONDONTWRITEBYTECODE=1`, but without an outside-checkout `PYTHONPYCACHEPREFIX` / `sys.pycache_prefix`.
3. `compileall` therefore writes the 48 diagnosed cache files in the executed checkout.
4. Denying writes prevents the files but invalidates the compile acceptance task, so it is not a safe containment.

Deleting or ignoring the files after execution would weaken the immediate-clean proof and was not done. The single recovery allowance is consumed; there is no Cycle 231 retry.

## Gate state and dependency

- successful authenticated receipts: 0
- source body evidence: 0/4
- source/run authority: `NONE / NON_AUTHENTICATING`
- independent Safety review: deferred
- independent Metrology review: deferred
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`
- main: untouched

The next ready dependency is a separately versioned workbench/source-contract change that binds Python cache output outside the checkout while retaining the real compile task and bounded child environment. That source head must be tested and independently reviewed before a fresh carrier update. PR #178 and PR #179 remain failed evidence; neither may be relabelled accepted.
