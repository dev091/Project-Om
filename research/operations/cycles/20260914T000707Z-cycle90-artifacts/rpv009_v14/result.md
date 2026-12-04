# RPV-009 v14 recovery result

Decision: **PASS_BOUNDED_SYNTHETIC_CANDIDATE_PENDING_INDEPENDENT_EXACT_HEAD_SAFETY**

- Runtime `20260914T004011Z-rpv009-v14-recovery` executed as `scientific_computing::computational_scientist` from `2026-09-14T00:40:11Z` through `2026-09-14T00:49:05Z`.
- Fixed checkpoint authenticated at commit/blob `ca4f3445eb8b801c185a3689be28ebe792e1282f` / `2d18f893a3544f6e6fb11e994d1db48db68b4c5a`.
- Exact v13 candidate authentication passed: 122/122 manifest payloads plus manifest and two byte-identical receipts, 125/125 files total. Manifest blob/SHA-256 are `4d140152a1e21f74efb864b9fb0cd28750480610` / `e5dc83030e7c0332561898d5c25469bea27b2e12e87be0d02c8bbf772f38a354`; payload root is `ef08ffdb48b8f4eb5cb27d9089bcf409d26d292ffd5970a5ffacf60215f22a80`.
- Exact v13 Safety evidence authentication passed: 141/141 manifest payloads plus manifest and two byte-identical receipts, 144/144 files total. Decision remains **REJECT** with all four `C90-SAF-001..004` findings retained. Both metadata-regeneration failures and their eight output/exit/log files remain preserved. Manifest blob/SHA-256 are `9391fe4f49adb66b97b49ad91a69f6ce7a245b77` / `df2dcb365c0f72ba9128230f501fa92f232f47dcf141592dc030b65cca461eb7`; payload root is `3db8d3c578120b2378267e2dc05b31d9095651893a3b048abbecf31fc6d8061e`.
- The inherited v13 first attempt failed as expected and is retained: fresh 5/12, six unsafe accepts, one false reject, zero untyped exceptions. One diagnosed recovery was used.
- v14 fresh regression matrix passed 12/12: seven attacks rejected, five distinct controls accepted, all four blockers locally closed, zero unsafe accepts, false rejects, or untyped exceptions.
- Retained execution remained exact: v10 120/120 x2, v11 17/17 x2, v12 23/23, and v13 12/12 x2. Two successful v14 executions are byte-identical at SHA-256 `1019998f96376b4397cc220597df66da1f3a0e031bf6eefdbb4d188c698efb5f`; descriptor delta is zero.
- v14 requires positive exact integer body counts, rejects backslash/colon/drive aliases and canonical duplicates, and computes roots only over identities internally sorted by strict relative path. Caller order and expected roots have no authority.

This is bounded offline synthetic QA only. It accessed no external authority or source body and performed no deployment, credential, permission, message, paid API, operational-system, scientific-experiment, or physical action. It does not certify production portability or scientific capability. Phase 1 remains `IN_PROGRESS`; `RPV-009` remains `OPEN_BLOCKING_OPERATIONAL`; system Safety, Vishnu, and freeze remain rejected; Mahesh remains `DIGITAL_ONLY`; source bodies remain 0/4 verified; Metrology remains blocked.

Independent exact-head v14 Safety review remains queued for a later cycle and was neither performed nor simulated here.
