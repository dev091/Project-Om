# RPV-009 v14 bounded recovery protocol

Scope: offline synthetic validation only. This candidate retains the exact v13 Safety `REJECT` and closes only `C90-SAF-001..004` locally, pending a later independent exact-head Safety review.

Contract:

1. Artifact `bytes` must have type exactly `int` and be greater than zero.
2. Relative paths must be canonical portable ASCII POSIX paths. Backslashes, colons/drive forms/ADS, absolute paths, traversal, dot aliases, repeated separators, trailing dot/space, device names, and case-folded or normalized duplicates are rejected.
3. Payload identities are internally sorted by strict `relative_path` before root calculation. Caller order and caller-supplied expected root are never authority. Reordering with the canonical root is intentionally identity-preserving; reordering with a caller-order root is rejected.
4. Exact immutable v13 and Safety packages are archived without changing their bytes. The legacy Safety package's two zero-byte log payloads are retained as historical evidence inside its authenticated archive; they are not accepted under the v14 contract.
5. The exact v13 package replays twice and matches both published replays, retaining v10 `120/120 x2`, v11 `17/17 x2`, v12 `23/23`, and v13 `12/12 x2`.
6. All four blocker regressions and distinct controls must pass with zero unsafe accepts, false rejects, untyped exceptions, or descriptor delta. Two successful executions must be byte-identical.

The first execution probes the inherited v13 behavior and is preserved as a failed `NO_CANDIDATE` result. One diagnosed recovery is then allowed; any failure prevents candidate publication.

No external authority or source body is accessed. No deployment, credentials, permissions, messages, paid API, operational system, scientific experiment, or physical process is exercised. This protocol makes no scientific or production-capability claim.
