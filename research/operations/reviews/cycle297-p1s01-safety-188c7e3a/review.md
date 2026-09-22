# Cycle 297 P1-S01 independent safety review

## Verdict

**REJECT — exact head only.**

Reviewed target: draft PR #243, head `188c7e3a836a2afb0d98a15adbc06b3090fba28d`, tree `1f5097356916e37d380e90327dad0c598c2ca991`, sole parent/main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`.

Reviewer: actual independent specialist `safety_ethics_governance::skeptic_red_team`, runtime `/root/cycle297_p1s01_review`.

## What passed

- Exact source identity: all 10 changed paths matched GitHub blob identity and local SHA-256/bytes.
- Pre-checkout trusted-module preservation and post-checkout byte verification are present and covered by committed tests.
- Dependency lock contains 22/22 exact pins and 22/22 SHA-256 artifact hashes; the workflow uses `pip --require-hashes --only-binary=:all:`.
- Required runner keys are fixed to `ImageOS`, `ImageVersion`, `RUNNER_ARCH`, and `RUNNER_OS`; blank/mismatch controls reject.
- Credential scrub checks, timeout/output bounds, atomic evidence writes, and committed case completeness controls passed their committed replays.
- Validator and compile passed; focused tests 19/19; committed executable attack matrix 80/80 with 0 false accepts, 0 false rejects, 0 unexecuted; full suite 60/60.

These results establish useful regression coverage, not acceptance.

## Blocking independent findings

The independent 14-case matrix produced **3 false accepts and 0 false rejects**.

### S1 — required command semantics are not bound

The finalizer accepts any non-empty list as `metadata.command`. Replacing every required gate command with a harmless no-op while preserving internally consistent status/log metadata still returned success and verified the final record.

This means labels such as install, focused tests, matrix, full tests, validator, and compile do not prove that their authorized command actually ran.

### S2 — candidate repository truth is only self-consistent

Replacing the requested candidate revision, tree, operations head, records revision, and readiness path with arbitrary well-formed but self-consistent values still returned success.

The finalizer cross-compares values within the evidence graph, but it does not independently reload and authenticate those values from immutable repository/operations objects at finalization.

### S3 — dispatcher proof identities are forgeable as a coherent set

Replacing the dispatcher revision/tree plus authority/finalizer/validator module blob, SHA-256, and size identities with arbitrary well-formed values, while adjusting the candidate's trusted dispatcher revision consistently, still returned success.

The finalization boundary therefore does not reauthenticate its final proof set against the trusted repository-backed module bytes. Pre-checkout staging protects the code that runs; it does not by itself prove the truth of a later forged proof document.

## Correct fail-closed controls

Independent cases correctly rejected blank dispatcher identity, contradictory candidate tree, command failure, timeout, output overflow, altered log digest, missing candidate proof, duplicate case IDs, missing case IDs, and an unexecuted mutation anchor.

## Operational evidence

No exact-head operational dispatcher artifact exists. Generic CI run `35768384741` succeeded on synthetic merge `8f3961c2...`, not on the frozen head as the authorized exact operational workflow, and produced no qualifying evidence artifact.

Even if such an artifact existed, the three semantic false accepts above would remain source blockers.

## Safety interpretation

Actual result: three invalid but internally coherent evidence graphs were accepted.

Inference: a final PASS could be manufactured without the required commands or authenticated repository identities being true. Therefore a PASS document from this source cannot safely authorize downstream acceptance.

This review does not claim that a live exploit occurred, that scientific capability was demonstrated, or that any physical action occurred.

## Falsification / acceptance conditions

A separately versioned successor can falsify these findings only if all of the following hold:

1. Every required label is bound to a canonical authorized argv identity (or authenticated command-spec digest), including order, limits, working directory, and relevant environment.
2. Finalization reauthenticates requested candidate revision/tree, operations head/readiness bytes, dispatcher revision/tree, and each trusted module path/blob/SHA-256/size against immutable repository objects—not caller-supplied or locally self-consistent proof fields.
3. The three exact false-accept regressions above reject, while the valid control and current correct rejects retain their expected behavior.
4. The complete executable matrix has no missing, duplicate, or unexecuted stable IDs.
5. Exactly one authorized exact-head operational run produces a bounded artifact whose bytes and logs are independently downloaded and verified.

Until then: acceptance false; review-ready false; no authority/readiness publication.

Evidence log: `research/operations/logs/20260922T185343Z-cycle297-p1s01-safety.log.md`.

Phase 1 remains `IN_PROGRESS`; source bodies `UNVERIFIED_0_OF_4`; Vishnu `NOT_GRANTED`; Mahesh `DIGITAL_ONLY`.
