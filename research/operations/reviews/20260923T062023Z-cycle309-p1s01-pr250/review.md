# Cycle 309 independent Safety review — PR #250 exact head

- Task: `P1-S01/P1-I01`
- Actual role: `safety_ethics_governance::skeptic_red_team`
- Runtime: `/root/cycle309_pr250_safety_replay`
- Window: `2026-09-23T06:04:26Z`–`2026-09-23T06:20:23Z`
- Scope: read-only; no source, PR, operations, workflow, authority, permission, or external-message mutation
- Verdict: **REJECT / NOT_ACCEPTED / NOT_OPERATIONALLY_VERIFIED**

## Frozen source and provenance

Authenticated Git Data API bytes identify commit `bf33ee2fb967b14588cd744d5af9083436561c02`, parent `6d5cdce3922036232f097501217c21991fc7970a`, and tree `f30dd4795f9a554266c95041529a64eb6fc9f716`. The recursive tree response was non-truncated and contained 74 blobs. All blobs were reconstructed locally from authenticated repository bytes; `git write-tree` independently reproduced `f30dd4795f9a554266c95041529a64eb6fc9f716` exactly.

The three PR paths at this head are:

- `.github/workflows/cycle293-exact-revision-dispatch.yml` — blob `33addde2618c4b8d005b75cb1f55d072e14c582e`, 24,756 bytes, SHA-256 `16e86fe83d9214428fb8a7497f2abbf047bdc64c62b54e6baf71ebf11b205ae3`
- `scripts/validate_cycle293_dispatcher.py` — blob `24c96158322081dd5a4fc0f98429c2a1d2106f12`, 24,399 bytes, SHA-256 `6c1e8d48d3a8915af856faeb0989289e6a5c910fd0eb02ec783e5dcd7a4f5cb2`
- `tests/test_water_reference.py` — blob `2dcc2324aa1d626b5657044f6fe1a9e2f95a089d`, 9,201 bytes, SHA-256 `f05fa31519c800e31f5509b59a8fdf7cf803b996230f9781bf75ebe885af81c8`

## Baseline replay

1. `python scripts/validate_cycle293_dispatcher.py .github/workflows/cycle293-exact-revision-dispatch.yml` — exit 0, `PASS`.
2. First full-suite attempt in the host interpreter failed closed with one import error because `fastapi` was absent. This was diagnosed as an environment precondition, not retried unchanged.
3. One permitted retry after `python -m pip install --require-hashes --only-binary=:all: -r requirements-cycle296.lock` installed all 22 locked artifacts. Exact-tree `python -m unittest discover -s tests -p 'test_*.py' -v` then passed `44/44` in 0.511 s.

The green discovery suite is real but incomplete evidence for the workflow contract because absent test modules are not discovered.

## Independent attack replay

The matrix mutated workflow text directly so formatting and all unrelated pin literals remained unchanged. Positive control was accepted. Of six Cycle 306 attacks, only stale-validator-pin was rejected; five remain false accepts:

| Attack | Actual | Validator evidence |
|---|---|---|
| stale validator pin | REJECT | `pin-stale:scripts/validate_cycle293_dispatcher.py` |
| skip full suite with `if: false` | **ACCEPT** | none |
| `continue-on-error: true` on full suite | **ACCEPT** | none |
| credential env on `Set up Python` uses step | **ACCEPT** | none |
| credential env on evidence-upload uses step | **ACCEPT** | none |
| verifier checkout `persist-credentials: true` | **ACCEPT** | none |

Both specifically requested residual checks rejected correctly:

- validator's own bytes drifted while workflow pin remained unchanged → `pin-stale:scripts/validate_cycle293_dispatcher.py`
- `GITHUB_TOKEN` injected into `Independently compare receipt and evidence` → `trusted-isolated-verification`

Matrix total: 9 cases including positive control; 8 attacks; **5 false accepts, 0 false rejects**.

## Canonical command and operational evidence blocker

The workflow names 16 focused/integration test modules, but exact tree contains only 2: `tests.test_operations` and `tests.test_water_reference`. Four exact command-group replays all exited 1:

- trust-focused: 5/5 import errors
- workbench-focused: 3/3 import errors
- PNA/evidence/water: 3 missing-module errors; the two present modules ran
- parallel/integration: 3/3 import errors

Therefore a valid exact three-job PASS artifact cannot be produced from this tree.

Commit-associated GitHub run `35821773793` is generic `Research-99 Core CI`: one `core-tests` job passed and artifacts list is empty. It is not the operational three-job workflow and provides no immutable exact-revision evidence chain.

## Safety conclusion

The patch closes the validator self-pin drift and isolated-comparison credential-env residuals, but it does not close five previously demonstrated bypasses. Baseline discovery passing does not compensate for a validator that accepts skipped/masked full-suite execution and credential persistence, nor for 14 missing canonical modules.

Acceptance requires all eight attacks to reject with zero false accepts, exact-tree canonical modules `16/16`, successful execution of all four canonical command groups, and one inspected exact three-job artifact chain bound to the immutable head/tree. Phase 1 gates must remain open.

## Evidence files

- `attack-matrix.json` and `attack-matrix.log`
- `baseline-validator.log`, `locked-install.log`, `baseline-full-locked.log`
- `canonical-trust-focused.log`, `canonical-workbench-focused.log`, `canonical-pna-evidence-water.log`, `canonical-parallel-integration.log`

No Safety acceptance is granted. Vishnu and Mahesh status are unchanged.
