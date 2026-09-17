# Cycle 118 root-contract v4 candidate

## Verdict

`PASS_BOUNDED_CANDIDATE_REQUIRES_INDEPENDENT_REVIEW`

This separately versioned candidate remediates both exact Cycle 117
Reproducibility findings against frozen PR #46. It does not change workbench
scientific semantics or the historical payload-root framing.

## Remediation

- Exact built-in repository-directory strings containing an embedded NUL now
  produce `PayloadRootError` before pathlib, lstat, filesystem, or subprocess use.
- Git stdout and stderr are read concurrently through `Popen` and selectors.
  Each stream retains at most 16,384 bytes, uses reads of at most 4,096 bytes, and
  detects overflow with only a one-byte sentinel beyond the remaining budget.
- Overflow and timeout paths kill the isolated process group, close both pipes,
  perform a bounded wait, and retain stable typed failures.

## Evidence

- Historical root stayed exact: 1,277 bytes and
  `bf474cfb53d686fdd635291c92b22747dbb61c330ae89533e1ea0ae24a75b856`.
- Retained v1/v2/v3 suites passed 6/6, 20/20 and 23/23 twice.
- v4 passed 26/26 twice.
- Retained Safety 80/80 and Repro 24/24 matrices passed twice with byte-identical
  receipt SHA-256 `a305ab648c54b39304a32c41ba9ae7ca5e81f2c2c30ae19a60dbc77b92f26958`.
- Six direct Cycle 117 finding regressions passed twice. A 2,097,152-byte producer
  caused a typed rejection while retained stdout stayed at 16,384 bytes; FD delta
  after 20 repeated overflows was zero.
- Repository gate passed 147/147 in the supported dependency environment.
- Aggregate: 517/517 executions; zero unsafe accepts, false rejects, untyped
  errors, oversized materialization, FD growth, or semantic drift.

Initial incomplete-environment gate attempts are preserved in `commands.log` and
were not used as acceptance evidence.

## Limits

This is not independent acceptance. It does not authenticate missing source bodies,
consume production authority, promote a candidate, or clear Safety, Metrology,
Vishnu, Mahesh, freeze, or Phase 1 gates. Independent Safety and Reproducibility
review must target the exact published head.
