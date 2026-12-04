# Result — RPV-009 v8 bounded remediation candidate

Decision: **PASS_BOUNDED_SYNTHETIC_EVALUATOR_PENDING_INDEPENDENT_SAFETY**.

- Runtime: `20260913T170355Z-rpv009-v8`.
- Exact v7 source authenticated: commit/state `89a08b3080effce22d529c44d7cb5d240890637a` / `7d2f300ed30251dd7d8851ec4cd9341c558c8802`; manifest `a01062c97979bd923bc75b409b67f823f5cc9701`.
- Cycle81 Safety rejection retained and bound: review/fresh/result/manifest `ca7a4ed...` / `d1f2ed6...` / `c06a839...` / `89f8e42...`.
- Closure: Cycle81 blocker families `5/5`; unsafe-accept regressions `9/9`; retained v7 cases `84/84`.
- Final replay 1 and replay 2: each `98/98 PASS`; controls `16/16`; attacks `67/67`; parser negatives `9/9`; I/O negatives `6/6`; unsafe accepts `0`; false rejects `0`.
- Replays are byte-identical, SHA-256 `faf463c5b6a9b8d16da582f3e1239ebdf79817a75dc81d04302044684985927a`.
- Exact-type regressions reject boolean/float substitutions across runtime, request, output, and revocation. Escaped lone surrogate input rejects as `E_UNICODE_SCALAR` before semantic use.
- Bounded no-follow/no-clobber cases reject input symlink, existing output, traversal, absolute path, oversize input, and symlink I/O root; sentinel content remains unchanged.
- Initial acceptance replay is preserved as `failed-replay-receipt.json`: `96/98`, two historical expected-code mismatches, unsafe accepts `2`, false rejects `0`. One diagnosed alias correction aligned the retained v7 expectations without changing accepted behavior.
- An earlier misspelled-path command is separately preserved in `preserved-failure.json`; it never executed evaluator logic.
- Operational executions / external-authority calls / deployments / provisioning actions: `0 / 0 / 0 / 0`.

This result demonstrates only the fixed local synthetic matrix. It is not operational authority evidence and cannot close `RPV-009`. External authority remains undeployed/unverified; positive path remains test-double-only; Phase 1 stays `IN_PROGRESS`; system Safety/Vishnu/freeze stay `REJECTED`; Mahesh stays `DIGITAL_ONLY`; Metrology stays blocked pending a fresh independent exact-head Safety pass; capability certification remains `NONE`.
