# Cycle 295 P1-M01 reproducibility replay start

- Task: `P1-M01`
- Team / role: `metrology_verification::reproducibility_reviewer`
- Runtime: `/root/cycle295_p1m01_metrology_retry`
- Run identity: `cycle295-p1m01-metrology-retry-1adb7518`
- Started: `2026-09-22T16:01:55Z`
- Repository: `dev091/Project-Om`
- Draft PR: `#241`
- Frozen head: `1adb7518cd963da0e93ea95528848370144257a1`
- Frozen tree: `3654344a7ed0dbaa0bd4051edd82a647e562762a`
- Parent main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Ownership: distinct Cycle 295 P1-M01 path; pre-start lookup returned 404
- State: `RUNNING`

The PR was independently read back as open, draft, unmerged, with the exact frozen head and base before this record. The seven remote candidate blobs were read by exact commit; their Git blob identities and byte counts matched the clean local reconstruction. This run does not inherit or record any lifecycle claim for the earlier metrology subagent that ended before publishing a start.

Scope: independently reconstruct exact main plus the seven repository-backed candidate blobs; replay compile, parsed YAML/AST validator, the 14-test targeted suite, the 72-case retained matrix and the 55-test default/affected suite using external pycache and non-overlay outputs; verify exact identities, clean state, repeatability, cache/path dependence, bounded execution and raw generic-CI checkout classification. No safety-review conclusion will be consumed.
