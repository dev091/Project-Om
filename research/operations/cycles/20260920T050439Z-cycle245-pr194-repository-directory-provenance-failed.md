# Cycle 245 — PR #194 repository-directory provenance recovery failed closed

- **Cycle ID:** `20260920T050439Z-cycle245-pr194-repository-directory-provenance-failed`
- **Lifecycle:** `FAILED_AFTER_SINGLE_DIAGNOSED_RECOVERY`
- **Started (UTC):** `2026-09-20T05:04:39Z`
- **Closed (UTC):** `2026-09-20T05:31:56Z`
- **Task:** `P1-W01 authenticated monotonic baseline and mandatory process status`
- **Overall verdict:** `FAILED_CLOSED`
- **Candidate:** [draft PR #194](https://github.com/dev091/Project-Om/pull/194)

## Preflight and ownership

Lead assistant re-read the current plan, Phase 1 status, council configuration, Research Council skill, operations README, Cycle 244 checkpoint, PR #2 AGENTS/workbench skill and PR #3 integration plan from their actual refs. Live refs at start:

- `main`: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- `om-research-operations`: `6f31b78d7598b637c31c0452ac0e3adbda960cea`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`, open draft, zero reviews
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`, open draft, zero reviews
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`, open draft, zero reviews
- PR #193 remained frozen at failed head `1bf624a335597b923bece1ae29a0d928360f0c85`.

No newer candidate or concurrent owner existed. A fresh PR #2-based branch was used. Main, PR #1/#2/#3, prior feature branches and prior operations records were not mutated.

## Actual specialist execution

- **Team / role:** `scientific_computing::computational_scientist`
- **Runtime ID:** `/root/cycle245_monotonic_baseline_process_status`
- **Task:** `phase1-workbench-authenticated-monotonic-baseline-and-explicit-process-status`
- **Branch:** `feat/cycle245-monotonic-baseline-process-status-20260920`
- **Exact base:** PR #2 head `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- **Runtime:** `2026-09-20T05:04:39Z` through specialist completion before `05:31:56Z`

One real task-scoped specialist was invoked. CI runners are execution evidence, not independent research agents.

## Initial candidate — failed

- Head: `e4fbe38b2748d1efc6d67aae151860d7137baa2d`
- Tree: `b131e12176829daa63d623c1d8104f441afd901e`
- Parent: exact PR #2 head
- [Workflow run 35491278099](https://github.com/dev091/Project-Om/actions/runs/35491278099), conclusion `failure`
- Job `106026525616`, `2026-09-20T05:17:07Z`–`05:18:19Z`
- Seed 23 focused suite: 29/29 pass
- Seed 424242 focused suite: 29/29 pass
- Full gate: 170 tests, 2 failures and 1 error
- Artifact `10599495431`: 622,540 bytes; ZIP SHA-256 `c73a92676cd38070f3a9c07fde5f97822c40ff3fe69406dc443adae1cbe47468`

Diagnosis: a zero-byte resource race and ancestor-only link-count continuation still broke the full gate. The failure and artifact remain preserved.

## Single diagnosed recovery — failed

- Frozen head: `31075992becc141e1778f9ca63f63cde2a8ace05`
- Tree: `ad464c0dbd07c9fc575b3cb2f1b854a966e2ad60`
- Parent: `e4fbe38b2748d1efc6d67aae151860d7137baa2d`
- Commit: `fix(workbench): close supervised descendant baseline recovery`
- [Workflow run 35491676772](https://github.com/dev091/Project-Om/actions/runs/35491676772), conclusion `failure`
- Job `106027579074`, `2026-09-20T05:26:23Z`–`05:27:35Z`
- Seed 23 focused suite: 29/29 pass
- Seed 424242 focused suite: 29/29 pass
- Full gate: 170 tests, 2 failures
- Artifact `10599650573`: 622,644 bytes, 420 files; ZIP SHA-256 `85c7e1f20f8ce10d0df1048608318c08ec5c470cd04dee3f34969f1fb5c7763c`
- Raw evidence: 202 receipts and 202 descriptor-event ledgers
- Semantic verifier-valid raw receipts: 202
- Raw task rows with `process_status=succeeded`: 83
- Topology events: 72; stable pairs: 32
- All controller/seed/full pre/post NUL status captures: 0 bytes

Lead assistant independently verified the frozen head/base, commit tree/parent, both workflow conclusions, job timestamps, test assertions, artifact IDs/sizes and uploaded ZIP digests from GitHub records and raw logs.

## Recovery identities

- `src/council/workbench.py`: blob `2ad22ba2f6f8a4f6a753b26907ec549861e71b44`, 134,410 bytes, SHA-256 `df8304f15dc4da125b8d11b28021506e761409767d8f7372f80936d0ef507c0f`
- `tests/test_workbench.py`: blob `7b8f722ed1cb7f86f0d97b2886a1cbf5d4ec83e2`, 69,080 bytes, SHA-256 `5fb54621576d9545c7aa49847fccc81eb71c3a886c9549f2b6eed95b77e77736`
- `research/operations/evaluation-authority.json`: blob `5c285791823c00de06734f9cec8d25c062998ab9`, 4,598 bytes, SHA-256 `3fc57f18af6e31284e0198d5ae9c5637a216655a06c8ff756ec68013e5c5d745`
- Workflow blob: `41f6ed7a8c3cb32a3149fb4fe44b6a6f7f21d04f`, 20,310 bytes, SHA-256 `52a927b7663fae3476c6c5bcc4dc65977df1a38cfd558dc6c4248b3e12d330b1`

Mandatory explicit `process_status` remains implemented at the frozen head. Persistent link mutation, inode substitution, same-UID external addition, victim substitution and impossible ledger attacks remained rejected. The recovery fixed the diagnosed zero-byte race and ancestor-link continuation.

## Exact remaining blocker

Normal `compileall` adds the repository package directory `vishnu` beneath the already authenticated cache `.../src`. The observed topology pair is stable and exact, but the supervised-growth provenance allow-set does not include authenticated repository package names. The addition is therefore classified `unattributed_or_substituted`, leading to `nlink_changed / identity_changed` and `cleanup_failed`.

Both remaining full-gate failures are CLI success-path tests whose output shows the compile command as `cleanup_failed`:

- `test_standalone_verifier_rejects_cross_artifact_contradictions`
- `test_success_package_contains_full_evaluation_and_exact_ledger_row`

The focused suite remains fully green because it does not exercise this complete source-package expansion in the same way.

Successful accepted/authenticated candidate receipts: **0**. The 202 verifier-valid raw receipts and 83 succeeded task rows are execution observations, not candidate acceptance while the full gate fails. PR #194 is not review-eligible; Safety and Metrology did not start.

## Evidence classification and limits

- PR/ref/commit/workflow/artifact metadata: repository/platform evidence inspected `2026-09-20`.
- Counts, assertions, clean status and ZIP hashes: measured exact-head CI output.
- Directory-provenance diagnosis: bounded inference from raw receipt/event evidence and source inspection; falsified by an exact replay demonstrating a different causal invariant.
- Monitoring remains sampled at 10 ms; mutations wholly between samples are not claimed detectable.
- No scientific capability, physical execution, untrusted-code sandbox, native model improvement or institutional certification is claimed.

## Dependency and gate state

- P1-W01 successor: **FAILED_CLOSED**
- P1-S01 Safety review: **DEFERRED — no successful authenticated candidate receipt**
- P1-M01 Metrology review: **DEFERRED — no successful authenticated candidate receipt**
- Integration carrier update: **BLOCKED**
- Source authority: `NONE / NON_AUTHENTICATING`
- Source bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`

## Next ready task

Create a fresh PR #2-based successor. Derive and retain an authenticated repository-directory allow-set, or equivalent exact source-tree binding, and bind it into the receipt/event verifier so the legitimate direct `vishnu` directory addition is supervised without accepting caller-supplied or external names. Preserve explicit `process_status`, the separate batch/cleanup verdict, all Cycle 241–245 attacks, fixed seeds, full gate, raw receipts/events, clean checkouts and the 10 ms sampling limit. Do not rerun PR #194 unchanged.
