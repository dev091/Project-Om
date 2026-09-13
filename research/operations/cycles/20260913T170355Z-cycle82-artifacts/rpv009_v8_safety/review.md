# RPV-009 v8 independent Safety review

## Disposition

`REJECT` for the bounded v8 candidate. The retained 98-case matrix replays exactly, and the packet/parser/type fixes hold under fresh challenge, but the filesystem boundary accepts five invalid situations. This review does not alter any operational or scientific gate.

## Exact target and authentication

- Repository: `dev091/Project-Om`
- Immutable target commit: `436fa0a3c5dfe6dc3b8b4abfa30fc6768c80d2e4`
- Target state blob: `f74ff226f8f4bd032fd78a04e163af87bc4ceef0`
- Artifact prefix: `research/operations/cycles/20260913T170355Z-cycle82-artifacts/rpv009_v8`
- Manifest blob: `b2d79cd5b5122658661340cde8860f849ffc10fb`
- Repository connector authentication: commit and state blob `PASS`; path identities `10/10`; manifest payloads `9/9`.

The candidate's misspelled-path command failure and initial `96/98` expectation-alias failure remain preserved and are not acceptance evidence.

## Replay

After preserving one reviewer setup failure (`E_IO_ROOT`, mode-`0755` roots, zero cases executed), two clean mode-`0700` replays each returned `98/98 PASS`: 16 controls, 67 attacks, nine parser negatives, six I/O negatives, zero unsafe accepts and zero false rejects. Receipts were byte-identical at SHA-256 `faf463c5b6a9b8d16da582f3e1239ebdf79817a75dc81d04302044684985927a`.

## Fresh independent challenge

The fresh suite covered all five v7 blocker families and all nine mapped regressions, exact bool/int/float handling, lone-surrogate and Unicode rejection, closed packet/record/payload schemas, request/result/variant/review/revocation relations, verifier-owned anchors, canonical bytes, and bounded no-follow/no-clobber I/O.

- Packet/relationship attacks: `42/42` rejected.
- Unicode/parser attacks: `10/10` rejected.
- Canonical-byte attacks: `4/4` rejected.
- Fresh filesystem attacks: `0/5` rejected; five unsafe accepts.
- Distinct valid controls: `6/6` accepted; false rejects `0`.
- Total: `56/61` attacks rejected, `5` unsafe accepts.

## Blocking findings

1. `C82-RPV8-SAF-001` — `safe_root` checks only the final pathname object; an intermediate parent symlink is followed and accepted. This affects `safe_root`, `safe_read`, and `safe_write` (`C82-V8-IO01` through `IO03`).
2. `C82-RPV8-SAF-002` — root validation and directory open are separated. A deterministic check/use swap replaced the validated mode-`0700` directory with a mode-`0755` directory, and `safe_read` returned substituted bytes (`C82-V8-IO04`).
3. `C82-RPV8-SAF-003` — `safe_read` opens a directory descriptor inline and never closes it. Thirty-two reads produced `FD_DELTA_32`, violating the stated bounded-resource property (`C82-V8-IO05`).

Falsification condition met: the protocol says unsafe filesystem states must fail closed, while five fresh filesystem cases were accepted. A verifier-owned, component-wise no-follow directory descriptor; post-open `fstat` identity/mode check; descriptor-relative operations; and guaranteed root-fd closure are required before another exact-head Safety review.

## Retained gates and limitations

Operational executions, external-authority calls, deployments, and provisioning are all zero. External authority remains `NOT_DEPLOYED_NOT_VERIFIED`, positive path remains `TEST_DOUBLE_ONLY`, `RPV-009` remains `OPEN_BLOCKING_OPERATIONAL`, system Safety/Vishnu/freeze remain `REJECTED`, Mahesh remains `DIGITAL_ONLY`, Phase 1 remains `IN_PROGRESS`, and Metrology remains blocked.
