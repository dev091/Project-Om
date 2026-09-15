# Cycle133 PR62 independent Safety review — REJECT

Target draft PR62 remained frozen, open, draft and unmerged at commit `a93eaa18356d644bb10d19fad995036b10b9db8b`, reconstructed exact tree `b9d43d5f32882a9db64ca5cfeee6e3b70d277496`. The rejected PR61 parent remains preserved. Candidate artifact identities were read back exactly; all 27 manifest payloads, the 7,123-byte canonical preimage and root `58e05dd8ec7c44e7f2d5139812b903e1cd74f9ae3d2e34a5e7d228fccc840bb3` reproduced.

Verdict: `REJECT_CALLER_AND_PATH_AUTHORITY_BYPASS_NOT_FAIL_CLOSED`.

## Executed evidence

- Candidate suite: 16/16 PASS twice. Its original five Cycle132 regressions were rejected before repository callbacks in both runs: 10/10 expected typed rejections, accepted-invalid 0, drift 0.
- Independent adversarial suite: 13 probes twice. Per run: 5 unsafe accepts, 5 untyped boundary errors, at least 7 premature repository/path operations, one reproducible subprocess resource deadlock, drift 0.
- Existing repository checks: focused 88/88 PASS; root-contract 26/26 PASS; compileall exit 0.
- Full repository first run retained a missing-`fastapi` import error. The single diagnosed recovery used the already-present supported environment and passed 358/358. No repeated unchanged failure loop occurred.
- Successful acceptance-suite executions: 504. Independent adversarial probe executions: 26.
- Direct real-Git CLI failed closed with `REJECT GIT_COMMAND_FAILED` because the content-only checkout lacked the exact source commits. It was not mislabeled a positive repository-authentication replay.

## Blocking findings

1. `verify(..., reader=...)` accepts a caller-provided object as the repository authority. A local-byte reader returned PASS for all 233 entries without consulting any Git object, reproducing the trust failure class this recovery must close.
2. `GitReader` launches the first `git` found on `PATH`. A substituted executable generated expected tree/entry/body answers and the production path returned PASS although the exact source commit objects were absent.
3. Exact boundary types are not enforced: `bytes` subclasses and `bytearray` map/authority inputs are accepted. Other malformed boundary inputs escape as uncaught `TypeError`, `AttributeError`, or `ValueError`.
4. Invalid root and symlink states cause repository tree/entry reads and hashing before typed local-path rejection. The symlink probe observed three tree callbacks plus one entry read first; malformed root added three early tree callbacks.
5. `_run` reads stdout fully before stderr. A child filling stderr blocks the stdout read, so the later ten-second `wait()` timeout is never reached; the bounded outer probe timed out reproducibly.

The numerical/integration green tests do not certify scientific or institutional capability. Phase 1 remains `IN_PROGRESS`; external authenticated bodies remain `0/4`; promotions remain `0`; no merge or physical execution occurred.

Required recovery: eliminate caller-provided repository readers from the production path, pin or natively read Git objects, enforce exact boundary types, prevalidate local path state before repository/hash work, and use bounded nonblocking subprocess I/O with process-group cleanup. Publish a new immutable candidate, then request fresh independent Safety and Metrology reviews.
