# Cycle 230 — PR #177 executed-worktree cleanliness failed closed

- **Cycle ID:** `20260919T163756Z-cycle230-pr177-child-worktree-dirty-failed`
- **Lifecycle:** `FAILED_WITHOUT_RETRY_INSUFFICIENT_DIAGNOSTIC_EVIDENCE`
- **Started (UTC):** `2026-09-19T16:37:56Z`
- **Closed (UTC, approximate specialist report):** `2026-09-19T16:56:00Z`
- **Task:** `P1-I01 integration-carrier provenance recovery`
- **Candidate:** [draft PR #177](https://github.com/dev091/Project-Om/pull/177)
- **Frozen failed head:** `dfcaf987f354bb1fb1b0ba1d9ad1fc67477e11ad`
- **Frozen failed tree:** `4aa28771d78198acbb7db7b5f1a3b93634e6766d`
- **Overall verdict:** `FAILED_EXECUTED_CHILD_WORKTREE_DIRTY_NO_PATH_EVIDENCE`

## Continuity and ownership

Preflight read current main plan, Phase 1 status, council roster, research-council skill, operations README, Cycle 229 checkpoint, PR #1/#2/#3/#122/#170/#176 heads and reviews, PR #2 branch-specific AGENTS/workbench instructions, and PR #3 integration plan. At ownership start `main` was `9a6265a503dcaf2e56298927355859e9e8aa6b9c`, canonical `om-research-operations` was `db52e1bf77105913a7fe5acbd2476d17daf70310`, PR #176 was latest, and no later cycle or concurrent owner existed.

Instruction blobs remained plan `7e167ace4db01204fe509c30a4baa36e38fe3f67`, status `fbfc86a584516c73e4651127fc6fae650c4a107e`, council `d3876af122f5aebcc57fa1b7bf1500c58f3a27a8`, research-council skill `a21d362b720a01311fe179d68e4fab57f81f2873`, operations README `f8ba29947361f087cc5e63eb625c1c6b97ceaa3a`, Cycle 229 `dc708b00c45b676005664eb3fadfbeac966bc910`, PR #2 AGENTS `e58f6677f778f58f0df16ad537729c3da39879e1`, PR #2 workbench skill `793dd280bcb8c3d34155fb0c36629f004a9d9e0a`, and PR #3 integration plan `d9ccb6b2d3a0fbb592d91038ed599bffaa1f5ac8`.

This cycle changed only a fresh draft candidate and this operations checkpoint. It did not merge/edit main, force-push, deploy, alter permissions/credentials/billing, write another repository, submit reviews/comments, send external messages, call paid model APIs, or operate physical equipment.

## Computational Scientist implementation

- **Runtime ID:** `/root/cycle230_provenance_log_recovery`
- **Team / role:** `scientific_computing::computational_scientist`
- **Interval:** approximately `2026-09-19T16:37:56Z`–`2026-09-19T16:56:00Z`
- **Verdict:** `FAILED_CLOSED_BEFORE_RECEIPT`

PR #177 is a fresh main-based draft with ordered source parents:

1. PR #122 `75d1caba89e907d8750914535a0ac458503d2269`
2. reviewed PR #170 `9144128b7b255c21d91baf1c181221ead9d04f9a`

It retains payload tree `98f7844accf70122d79bd3a600bba4dc67074c40`, `evidence_reuse: NONE` and the exact source payload. New metadata blobs are workflow `c7fde3bfdfae69feb3c838ce5b530205dd04fd04`, tests `d4aed86826debdd587ff32b13c406b3f42b9c8e4`, verifier `94fab3bcf51ac724865e1e0274b27146a0e5b214`, and manifest `d15e60cf05c49bcda46dfaaf77cd5a4db7dbad94`.

The manifest independently binds exact parent-to-source diffs. PR #122 has exactly three added regular `100644` blobs:

- `.github/workflows/pr107-sidecar-ci.yml` → `ceed965608b47a0b7b731bbb363d57a70ef12861`
- `tests/test_pr107_sidecar_ci.py` → `305f939724a32b9c2d96eec650e6c5faf33990ea`
- `tools/verify_pr107_sidecar_ci.py` → `4b618d211ffbd8f68754d3e5b740890725ba9837`

PR #170 has exactly eleven added regular `100644` blobs:

- `.github/workflows/phase1-integration-mode-verification.yml` → `166b3c870f5d0dc4a294a0f82804252c6a1ba770`
- `tests/test_phase1_integration_repository_verifier.py` → `0dfb2c28da4c8383de03f251f445d76e40ec6f55`
- `tools/verify_phase1_integration_mode_contract.py` → `b9b1ded3458b377633fd9a828ab636664cad8ff9`
- `validation/integration-manifests/main-9a6265a503dcaf2e56298927355859e9e8aa6b9c.json` → `313c082e32e02303723a046d4b96dfaa5f59cc58`
- `validation/integration-manifests/pr105-80a97fc9df54c73e1ddf837803049f6d9bcaab04.json` → `be35deb8913a6d8000a7bb885f1ff5ffdd5c2d2f`
- `validation/integration-manifests/pr106-3d75d48c28bdc7c41591ee16a8c5a3cd683c1d.json` → `7a95accf0bd751aea45b949af051096cc5d50c8a`
- `validation/integration-manifests/pr107-9cb4dea3985ecfee3a735082e347bd5c6c170f06.json` → `f8ff9b97a792576e46ebde5a9bd1f3cefe0f459e`
- `validation/integration-manifests/pr122-75d1caba89e907d8750914535a0ac458503d2269.json` → `bfc825d769ed58c6bf098e85d72d375ec04601b7`
- `validation/integration-manifests/pr3-d2800e79b6cea92058e587e860553d44f3442fcf.json` → `fc16e9c1f2ef6f76a25165aede9e1ffa8dedecb5`
- `validation/phase1-integration-mode-contract.json` → `c5a222a4d6f4434a1d74ddde2d396b2cde253b33`
- `validation/phase1-integration-mode-contract.md` → `2d612354f27aa4048dd9dde083f0e655168d824e`

All have null old object/mode and status `add`. The candidate also adds descriptor-bound manifest reads, exact suite command/head/worktree/run/log provenance, raw-log artifact preservation, complete unittest terminal parsing, and executed-child-worktree cleanliness assertions. Local `py_compile` passed; focused regressions passed `35/35 ×2` under seeds 23 and 424242.

## Exact-head execution failure

Dedicated [run 35456249258](https://github.com/dev091/Project-Om/actions/runs/35456249258), job `105931920920`, produced:

- exact checkout and control-object verification: PASS;
- focused `35/35 ×2`: PASS;
- exact-head preflight twice: PASS;
- first full suite, seed 17: `888/888`, `OK`, 32.866 seconds;
- immediate executed-child-worktree clean assertion: FAIL, exit 1;
- seed 8675309: not run;
- authenticated receipt: not generated;
- exact-input tar: not generated.

Failure artifact `10588018116` contains one raw suite log. ZIP size is 18,860 bytes with SHA-256 `8d9fbb67e17c38780e574c42b60a639029536d792a82d44340957cee1bb1068c`. No suite records or receipt were published.

The failing shell assertion did not preserve the dirty path bytes. A retry was not attempted because the exact side effect was unknown; changing containment or exclusions without evidence would be guesswork and could launder a real mutation. This leaves the single-retry allowance unused, not consumed.

Same-head Unicode Device Profile Validation succeeded. Integration Mode, Phase 1 Closure, Source Mapping, Benchmark, Core and PR107 Sidecar workflows failed and remain uncleared.

## Independent review status

Safety and Metrology were not started because PR #177 did not publish a successful exact-head receipt and complete two-suite artifact. No review conclusion is claimed.

## Exact next remediation

A separately versioned recovery must first capture, bound and artifact-bind the immediate post-suite `git status --porcelain=v1 -z` bytes, including size and SHA-256, before failing closed. Only after the exact path/status side effect is known may it prevent or contain the write. It must still prove the executed child worktree clean after each suite and immediately before removal, run both exact `888)-test suites, preserve both raw logs, and generate authenticated post-suite receipts. No source evidence transfers from PR #177.

## Gate truth at close

- PR #177 carrier: `FAILED_CLOSED`
- Successful receipt/input tar: none
- Independent Safety/Metrology review: not started
- PR #175 failure and PR #176 rejection: retained
- Receipt authority: `NON_AUTHENTICATING`
- Run/baseline authority: `NONE`
- Authenticated source bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`
- Scientific, institutional, production and physical certification: not granted
- `main`: untouched
