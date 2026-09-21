# Cycle 291 P1-I01 dispatcher recovery execution log

- Cycle ID: `20260921T224641Z-cycle291-dispatcher-recovery`
- Runtime: `/root/cycle291_dispatcher_recovery`
- Actual role: `software_engineering::reliability_engineer`
- Started: `2026-09-21T22:46:41Z`
- Finished: `2026-09-21T22:57:22Z`
- Prior rejected source retained: PR #238 at `f55d9710421b75e470f407005c1fc76c79470984`
- New draft source: PR #239
- Frozen head/tree: `53dd58a983f8f2abdb4259a3d96ef55e3c99b89a` / `09ddf1f13b92565c993104108f78a34cbfe40c8b`
- Base: main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`

## Published exact bytes

| Path | Git blob | SHA-256 | Bytes |
|---|---|---|---:|
| `.github/workflows/cycle291-exact-revision-dispatch.yml` | `303f854e0804662fae9610599ffd96ef831bf9ec` | `d5baf6ac5ac795edec3ce18c5b5bb77244cdd941cff6ff735ef55ca8a56cdbe6` | 18,843 |
| `scripts/validate_cycle291_dispatcher.py` | `43cbc99423ffeceb62c67f3782210b945cdfbc0a` | `6d3fa4127d8e1dcbd7dd1a7d78ee03a3c168c8c6f82c1f977028369d1f9abe48` | 12,297 |
| `tests/test_cycle291_exact_revision_dispatcher.py` | `84746021a3cc75ec2144f7b21269022a54bdb86a` | `7e100449553dc901183abcfaed5fdfb08517db25fbeeb8c583ad50eba4cb255a` | 6,627 |
| `validation/cycle291-dispatcher-attack-ledger.json` | `753c3b5e896fd83308d1822f9e0b038fc5ad3ab1` | `ff9e7618b8fba8f1830f217d8c2baefd0b554bd07349ff6e11d0c7b8c6989497` | 981 |

All four connector read-backs exactly matched the locally tested UTF-8 bytes.

## Exact published-byte local execution

Command group:

- semantic validator
- committed Cycle 291 unit tests
- compileall for validator/tests
- PyYAML BaseLoader structure assertion

Result:

- validator PASS
- tests `4/4` PASS
- attack ledger `19/19` rejected
- false accepts `0`
- false rejects `0`
- YAML semantic parse PASS
- compileall PASS
- combined stdout/stderr SHA-256 from the final run: `a61103f6ae4175b866196a96251faff3dd514ba53b368d771bf95d4979b4d8d2`

The 19 attacks retain the original 12 cases and the seven Cycle 290 false accepts: commented HEAD equalities, commented remote-head proof, commented credential scrub, job-level write permission, masked authority command, commented artifact control, and dead/global concurrency.

## Controls implemented

- Explicit initial checkout of `main`; repository, `refs/heads/main`, `github.workflow_sha`, checked-out main HEAD and advertised remote main HEAD must agree before candidate work.
- Immutable operations-backed dispatcher authority must bind repository, main ref, dispatcher commit/tree and exact workflow path/blob/SHA-256/bytes before candidate validation or fetch.
- Parsed YAML, exact event/input/permission/job/step semantics and active-shell checks replace token-only validation.
- Command masking, comments/dead controls, write permissions, unsafe input interpolation, altered checkout, global concurrency and artifact weakening fail closed.
- Exact candidate branch-head/commit/tree, repository readiness/index/authority/manifest/file/workflow closure and credential scrub remain required.
- Failure verdict and checksums are created and verified before the final success assertion; the artifact upload is always-run with `if-no-files-found: error`.

## Repository CI distinction

[Run 35665109560](https://github.com/dev091/Project-Om/actions/runs/35665109560), job `106548984007`, completed SUCCESS with `45/45` tests.

The raw log proves checkout of synthetic PR merge `9af1b6ecb3da11dcf89e2a079633fc5b6094d6e2`, whose message merges source head `53dd58a983f8f2abdb4259a3d96ef55e3c99b89a` into main. This is merge-context compatibility only, not exact-head CI.

## Boundaries and blocker

No dispatcher run, merge, dispatcher authority/readiness publication, deployment, permission/credential/billing change, external message, paid API, other-repository write or physical action occurred.

The branch-protection read for main returned `403 Resource not accessible by integration`. Protected-main configuration is therefore unverified, is not claimed, and remains an explicit prerequisite before eventual merge/operation. The workflow is unavailable before reviewed default-branch merge and will fail closed without a later immutable dispatcher-authority record.

Verdict: `SOURCE_REVIEW_READY / OPERATION_BLOCKED / NOT_ACCEPTED`. Next task: independent exact-head safety review of PR #239; operational consideration only after protection confirmation, reviewed merge and separately reviewed dispatcher-authority publication.
