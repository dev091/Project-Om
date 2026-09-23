# Cycle 308 P1-I02 full-gate diagnosis checkpoint

- Recorded UTC window: `2026-09-23T05:06:41Z` to `2026-09-23T05:11:48Z`.
- Lifecycle verdict: `DIAGNOSTIC_ONLY / FAILED_PRECONDITION / NOT_ACCEPTED / NOT_PUBLISHED`.
- Actual role: `metrology_verification::reproducibility_reviewer`.
- Runtime ID: `/root/cycle308_full_gate_diagnosis`.
- Requested current-main input: `2d6fa10ef9f01f1de829e073a5f9ab517f0fd4a6`.
- Cycle 307 non-authoritative local diagnostic commit: `43a04654460a3fe4038b5e213cd832093b570da2`.
- Verified local tree: `02b6e14d16fed20c693fecafc9239ce19dafa120`.
- Prior operations checkpoint: `d8e235808cbfafe7289419785eda193126b61f7e`.
- Concurrent boundary: PR #251 head `827b068197994fdf37530accfdbbbf0aabf2ad63` owns unrelated local-runtime files; this cycle made no source, PR, workflow, merge, or authority mutation; only this diagnostic record was appended to the operations branch.
- Checkout status was clean before and after execution.

## Locked environment and command

The reused Cycle 307 environment independently verified `PASS` against
`validation/cycle296-environment-lock.json`:

- CPython `3.12.14` on `Linux-6.18.44-x86_64-with-glibc2.39`.
- runner identity: `ubuntu-24.04`, `ImageOS=ubuntu24`,
  `ImageVersion=20260914.1.0`, `RUNNER_ARCH=X64`, `RUNNER_OS=Linux`.
- exact requirements lock: SHA-256
  `4b00c4adec661a4916fe212121dbb4013ed439a30c5d06be2052a67f83475913`,
  `2123` bytes, `22/22` expected package artifacts, no package or runner
  mismatches.
- environment receipt: `research/operations/evidence/cycle308-full-gate-diagnosis/environment.json`, SHA-256
  `c546f6e3fa6710cbc03eec09148fee7f04aa0d353c2bfcdd23add4529a070c95`,
  `6591` bytes.

One full discovery was run with a fresh external cache and home directory,
`PYTHONHASHSEED=0`, `PYTHONNOUSERSITE=1`, an allowlisted `PATH`, a finite
`900 s` timeout and `10 s` kill grace. The exact command and environment are
retained in `research/operations/evidence/cycle308-full-gate-diagnosis/command.txt`.

## Exact result

- Process exit: `1`.
- Elapsed: `307056 ms` wall-clock; unittest reported `304.369 s`.
- Tests: `372` run; `8` errors; `0` assertion failures; `3` authenticated-
  remote-only skips.
- Full log: `research/operations/evidence/cycle308-full-gate-diagnosis/full-suite.log`, SHA-256
  `b502af2116ffdfa031be7ac194e76002fab86cc575dbff5bc1b66e0f02e85ab0`,
  `76249` bytes, not truncated.
- The earlier Cycle 307 screen observation of `1` failure and `7` errors is
  not reproducible from the retained evidence: its run ended before a final
  summary/traceback and no complete log exists. This exact replay produced no
  assertion failure and eight errors.

The first actual error was:

`test_cycle256_candidate_only_evidence.CandidateOnlyEvidenceTests.test_diagnostic_exact_identity_remains_non_authenticating`

Its setup called `_load_operations_source_authority`, which called
`git rev-parse --verify refs/remotes/origin/om-research-operations^{commit}`
and received exit `128`. The other seven errors have the identical terminal
cause:

1. five more `CandidateOnlyEvidenceTests` setup errors;
2. `Phase1CombinedTests.test_failed_gate_prevents_dependent_release_command`;
3. `WorkbenchTests.test_cycle250_diagnostic_transcript_index_changes_after_full_rebinding_deletion`.

This checkout has no `origin` remote and no
`refs/remotes/origin/om-research-operations` ref. The source correctly refused
to substitute caller-supplied/local fixtures for repository-backed authority.

## Classification and confirmation

Classification: deterministic checkout/environment precondition failure, not a
candidate code regression, cross-test contamination, output limit, or timeout.
All eight errors occur before their assertions while loading mandatory
repository/operations-backed authority. The full run reached a final summary in
about five minutes, well inside its bound.

One permitted single-test confirmation of the sole root cause reproduced the
same `git rev-parse` exit `128` in `0.040 s` (`0.860 s` wrapper elapsed):

- targeted exit `1`, `1` test, `1` error; retained at `research/operations/evidence/cycle308-full-gate-diagnosis/targeted-missing-operations-ref.log`;
- log SHA-256
  `697e0e2adf28ce4a760f2bd4744b725ffcd13c5a1de006b0e36f949c3884a325`,
  `2327` bytes.

## Acceptance boundary and next remediation

The Cycle 307 tree remains `NOT_ACCEPTED` and must not be published or reviewed
as a source candidate from this evidence. A fresh exact checkout must contain an
authenticated `origin/main` and complete
`origin/om-research-operations` object/ref graph, with the required readiness
record reachable by immutable revision. Re-run the one full locked discovery
once in that complete checkout. If it is green, publish a fresh successor under
exclusive ownership and only then begin independent exact-head Safety and
Metrology reviews. Do not synthesize or locally mint the missing authority ref.

Phase 1 remains `IN_PROGRESS`; source bodies remain `0/4`, Vishnu remains
`NOT_GRANTED`, and Mahesh remains `DIGITAL_ONLY`.
