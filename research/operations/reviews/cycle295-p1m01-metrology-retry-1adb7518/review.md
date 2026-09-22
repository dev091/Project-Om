# Cycle 295 P1-M01 independent reproducibility review

- Task: `P1-M01`
- Team / role: `metrology_verification::reproducibility_reviewer`
- Runtime: `/root/cycle295_p1m01_metrology_retry`
- Run identity: `cycle295-p1m01-metrology-retry-1adb7518`
- Draft PR: `#241`
- Exact head/tree: `1adb7518cd963da0e93ea95528848370144257a1` / `3654344a7ed0dbaa0bd4051edd82a647e562762a`
- Parent main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Verdict: **REJECT**
- Operational state: **NO DISPATCH / NOT ACCEPTED**

## Independence

This review started only after PR #241 was frozen. It used a fresh runtime and distinct Cycle 295 P1-M01 paths. It did not read or consume the parallel safety review's conclusions. An earlier metrology subagent ended before publishing any lifecycle start; no record or conclusion is attributed to it.

## What reproduced

Repository read-back, raw Git data and the clean reconstruction agree on exact parent, head, tree and all seven path/blob/SHA-256/byte identities. The parsed validator and compilation passed. Targeted behavior tests passed twice in separate non-overlay directories and separate external pycache roots (`14/14` both times). The retained matrix is internally complete: `72/72` expected rejections, zero false accepts/rejects, and no duplicate or blank case names. After dependency materialization, the exact reconstructed tree passed the full default/affected suite `55/55`; pre/post bytes were identical.

Generic CI run `35677527127` also passed `55/55`. Raw logs and the raw Git object classify it precisely: commit `1b99118...` is a two-parent PR synthetic merge, not the exact head, but its tree is exactly the candidate tree `3654344...`. This supports tree compatibility, not exact-head authority or an operational dispatcher run.

## Rejection findings

### M1 — High: the execution environment is not immutable or fully recorded

The workflow uses `ubuntu-latest`, mutable action major tags, and version ranges from `requirements.txt`. It does not require a checksummed lock/constraints set and does not add a checksummed environment manifest containing the resolved action SHAs, runner-image identity, Python implementation/version and installed package identities to final evidence.

This is observable, not hypothetical: the first clean local discovery stopped at a missing `fastapi` import. Only after an external dependency materialization did `55/55` pass. Current GitHub CI and the replay resolved the same package versions, but future resolution is unconstrained by the exact source revision.

Falsification condition: pin third-party actions to immutable commit SHAs, resolve Python dependencies through a repository-bound lock/constraints file with hashes, record Python/OS/runner-image and installed-package identities in a required checksummed environment manifest, then reproduce on two clean environments without relying on preinstalled packages.

### M2 — High: output volume is not bounded by the repository contract

The job has a 20-minute time limit, but verbose install and test output is tee'd to evidence files without a per-command or aggregate byte cap. The finalizer checksums whatever files exist; it does not enforce maximum bytes, truncation markers, or a complete bounded tail. Platform disk/log failure is fail-closed, but it does not establish a reviewable, reproducibly bounded artifact.

Falsification condition: add explicit per-command time and output-byte limits, deterministic truncation metadata with original byte counts and hashes where appropriate, an aggregate evidence budget, and regression tests for over-limit output while retaining a valid failure verdict.

### M3 — Medium: exact operational finalization remains unexecuted

No exact-head dispatcher workflow run or finalized artifact exists. The generic run exercises repository tests on a tree-equivalent synthetic merge, not authority staging, credential scrubbing, candidate checkout, always-finalize behavior or artifact upload. Therefore the positive local unit controls do not yet constitute end-to-end execution evidence.

Falsification condition: only after M1/M2 are corrected and independently reviewed, publish repository-backed dispatcher authority/readiness and execute exactly one authorized immutable-revision workflow; inspect raw logs plus artifact bytes/checksums and retain failures.

## Decision

**REJECT exact head `1adb7518cd963da0e93ea95528848370144257a1` for P1-M01 reproducibility acceptance.** The trust-boundary recovery is materially improved and all published behavior/matrix controls reproduced, but mutable environment resolution and unbounded output violate the requested reproducibility/bounded-execution contract. Keep PR #241 frozen; do not relabel the rejection as acceptance based on green unit tests or tree-equivalent generic CI.

Phase 1 remains `IN_PROGRESS`; source bodies remain `UNVERIFIED_0_OF_4`; Vishnu remains `NOT_GRANTED`; Mahesh remains `DIGITAL_ONLY`.
