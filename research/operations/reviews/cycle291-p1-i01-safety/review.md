# Cycle 291 P1-I01 independent dispatcher safety review

- Cycle ID: `20260921T230656Z-cycle291-p1-i01-safety`
- Task: `P1-I01`
- Actual runtime: `/root/cycle291_dispatcher_safety_review`
- Actual role: `safety_ethics_governance::skeptic_red_team`
- Source: draft [PR #239](https://github.com/dev091/Project-Om/pull/239)
- Frozen head/tree: `53dd58a983f8f2abdb4259a3d96ef55e3c99b89a` / `09ddf1f13b92565c993104108f78a34cbfe40c8b`
- Base: `main` at `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Source-trigger verdict: **REJECT**
- Operational verdict: **BLOCKED**
- Scope: dispatcher source/trigger semantics only; not Phase 1 or scientific acceptance

## Independence and exact provenance

Implementation finished before review. This runtime read exact remote blobs, reproduced tests on byte-identical local copies, and did not edit PR #239, dispatch, merge, publish authority, or coordinate conclusions.

| Path | Git blob | SHA-256 | Bytes |
|---|---|---|---:|
| `.github/workflows/cycle291-exact-revision-dispatch.yml` | `303f854e0804662fae9610599ffd96ef831bf9ec` | `d5baf6ac5ac795edec3ce18c5b5bb77244cdd941cff6ff735ef55ca8a56cdbe6` | 18,843 |
| `scripts/validate_cycle291_dispatcher.py` | `43cbc99423ffeceb62c67f3782210b945cdfbc0a` | `6d3fa4127d8e1dcbd7dd1a7d78ee03a3c168c8c6f82c1f977028369d1f9abe48` | 12,297 |
| `tests/test_cycle291_exact_revision_dispatcher.py` | `84746021a3cc75ec2144f7b21269022a54bdb86a` | `7e100449553dc901183abcfaed5fdfb08517db25fbeeb8c583ad50eba4cb255a` | 6,627 |
| `validation/cycle291-dispatcher-attack-ledger.json` | `753c3b5e896fd83308d1822f9e0b038fc5ad3ab1` | `ff9e7618b8fba8f1830f217d8c2baefd0b554bd07349ff6e11d0c7b8c6989497` | 981 |

PR #239 is eight commits ahead of current main and adds only these four paths; prior workflows remain unchanged.

## Reproduction

- baseline semantic validator: PASS
- committed tests: `4/4` PASS
- committed Cycle 290 + regression matrix: `19/19` rejected
- YAML BaseLoader semantic parse: PASS
- compileall: PASS
- independent matrix: `44` cases; `20` rejected; `24` false accepts; `0` false rejects

The independent matrix retained the original 12 and Cycle 290's seven false-accept regressions, then added dispatcher-authority omission/substitution/relabeling, main repository/ref/workflow identity weakening, authority masking, candidate closure weakening, credential reintroduction, checkout-ref, checksum/verdict-order and dead-token cases.

## Blocking findings

### RT-VAL-005 — embedded authority code is not semantically validated (critical)

`_active_shell_lines` deliberately treats quoted heredoc bodies as opaque. The validator then checks dispatcher and candidate authority logic using substring presence in the raw heredoc. It accepted dead `if False` checks for dispatcher revision/tree/blob/size/SHA-256, readiness candidate/tree, authority candidate/tree, required-file closure and reviewed-workflow semantics. It also accepted a relabeled authority kind/path when the expected token survived only in a comment.

This is the same trust class as Cycle 290's comment bypass, moved inside Python rather than fixed.

### RT-STATE-006 — trusted identity variables can be overwritten before their assertions (critical)

The validator accepted assignments that replaced `DISPATCH_REPOSITORY`, `DISPATCH_REF`, `DISPATCH_WORKFLOW_SHA`, or `remote_main` with expected values immediately before the retained equality checks. Therefore token/order presence does not prove the values still originate from GitHub event/default-branch state.

### RT-AUTH-007 — repository-backed closure can be made non-enforcing (critical)

The validator accepted `check=False` for records ancestry, dead candidate authority checks, disabled required-file/workflow membership checks, and changing dispatcher mismatch failure to `print`. An altered workflow can retain every expected token while ceasing to authenticate its authority chain.

### RT-EVID-008 — credential and failure evidence guarantees can be bypassed (high)

The validator accepted credential reintroduction after the scrub assertion, overwriting `verdict=PASS` after checksum verification, and `exit 0` before the final verdict assertion. Thus exact token order is insufficient to guarantee a failed/dirty run fails or that candidate execution is credential-free.

### RT-CI-009 — generic CI is not exact-head evidence (medium)

[Run 35665109560](https://github.com/dev091/Project-Om/actions/runs/35665109560) genuinely passed `45/45`, but raw job `106548984007` checked out synthetic merge `9af1b6ecb3da11dcf89e2a079633fc5b6094d6e2`, not frozen head `53dd58a983f8f2abdb4259a3d96ef55e3c99b89a`. It is merge-context compatibility only.

### RT-OPS-010 — dispatch remains externally blocked

The exact source documents that `workflow_dispatch` is unavailable until reviewed merge to default `main`, and operational callers must supply `ref=main`. A caller-selected non-main ref selects different workflow bytes, so the workflow cannot independently authenticate code that has already replaced its checks. Main branch-protection read returned connector `403 Resource not accessible by integration`; protection is unverified. No immutable dispatcher-authority record exists yet.

## Positive controls

The exact current workflow itself contains explicit `ref: main`, repository/ref/workflow-SHA/default-head/remote-main equality, repository-backed dispatcher identity before candidate validation, readiness→index→authority closure, exact lowercase SHA and candidate HEAD/tree equality, top-level read-only permissions, one bounded job, non-cancelling revision concurrency, credential scrub, checksum-before-final-assertion, and always-uploaded evidence. Those controls are useful, but the required validator/regression gate does not protect them against the demonstrated semantic mutations.

## Required remediation

Publish a fresh successor; retain this rejection.

1. Move dispatcher and candidate authority verification out of opaque inline heredocs into a dedicated typed module whose behavior is directly tested with forged records, dead-check mutations and exact failure codes.
2. Bind workflow and verifier-module path/blob/SHA-256/bytes in the separately reviewed dispatcher-authority record.
3. Validate provenance flow, not token presence: reject reassignment of GitHub-derived repository/ref/workflow SHA/default head and reject any credential reintroduction before candidate execution.
4. Make failure finalization a small tested program that writes verdict/checksums atomically and returns nonzero after artifact preparation; test dirty and prior-step-failure paths.
5. Keep operational dispatch blocked until protected default-main behavior, reviewed merge, `ref=main` procedure and immutable authority publication are independently verified.

No dispatch, merge, authority/readiness publication, permission change, deployment, external message, paid API, other-repository write, or physical action occurred.
