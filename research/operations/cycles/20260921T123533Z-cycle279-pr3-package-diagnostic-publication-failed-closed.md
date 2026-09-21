# Cycle 279 — PR #3 package-verifier diagnostic failed closed

- **Lifecycle state:** `FAILED_CLOSED / NOT_REVIEW_READY`
- **Task:** `P1-I01/P1-I02` bounded integration reliability diagnostic
- **Actual specialist:** `software_engineering::reliability_engineer`
- **Runtime identity:** `/root/cycle279_clause_diagnostic_recovery` (the collaboration runtime exposed the canonical task path but no separate opaque UUID)
- **Observed execution window:** 2026-09-21T12:06:47Z through 2026-09-21T12:35:33Z
- **Starting source:** PR #3 `d2e27964626d1a961501f20867be555566c3f688`, tree `c5d5de302b32a947c4993a4e7b1ad29fd420a434`
- **Published source:** PR #3 `27249bfe69c0f2e876c04b75625c238ac8ae678e`, tree `5bd54d40c3b75a301d113c11375b3a063d04cf23`
- **Accepted inputs retained:** PR #229 `bb177013ba9488a53ceeb086f535fc6b1593618c`; PR #235 `a760e8bcfea06c56db2925655dfc29d2bffa04f1`

## Bounded diagnostic candidate

The source commit adds a finite private package-verifier mismatch evaluator and a private test-only failed-staging capture helper. Production `run_batch` still calls the boolean `_verify_package_bytes` boundary, has no capture parameter or environment escape hatch, and raises the unchanged generic `RuntimeError("workbench package failed internal verification")`. Capture rejects an existing or symlink destination. Caller-supplied state cannot authenticate a package.

The stable codes cover header/report bytes and hash, checkpoint/task binding, artifact manifest/closure/identity/path/hash/binding, transcript record/path/hash/binding/semantics, cache receipt, task receipt, task output and malformed input. A deterministic second-verification fault retained staging with code `cache_receipt`; this is a controlled regression and **not** an identification of the Cycle 277/278 production mismatch. No speculative production fix was made.

Changed source identities:

- `.github/workflows/cycle279-reviewed-integration-evidence.yml`: blob `c17c6f39f3dbbbb70b16e52ce55da2d5af0af329`, SHA-256 `50df3e409a8ac6e6f61888687208c66a0c779839e31324d151c98d1c0ea7aebe`, 5,391 bytes
- `research/operations/evaluation-authority.json`: blob `b7ecfbf71244f0d921564753a77f4c3314ce0497`, SHA-256 `74c7cdcc0125e61d3f86ac414bdac83a485740791d494bda3e469a85ded2bce2`, 12,840 bytes
- `src/council/workbench.py`: blob `3df09326e29dafd2c73c8a5bdbf2b43039849ec0`, SHA-256 `de0958718800cfcf2d870ffa6a8475d3d798413ec7cbb710d0358d039940d9ed`, 218,276 bytes
- `tests/test_workbench.py`: blob `c36d17c8774c0d126a1bed5f0138c51cf511c8be`, SHA-256 `356ffede8b598b3b7f98286cfe549f6ba0e48fb605dba8c0c5ccc24a23dc17ed`, 128,908 bytes
- `tests/test_phase1_parallel_combined.py`: blob `0290317d5cc94ecaa0ae9edabbdecd1d779fad10`
- `validation/phase1-integration-plan.md`: blob `e4685c09b32cee1d9deec9ac59b9990b2ea0d154`
- `validation/phase1-integration-source-map.json`: blob `0d2d9aa80addb78b5aed2310eece2b7fb078db6a`

Local bounded tests on tree `5bd54d40c3b75a301d113c11375b3a063d04cf23`:

- Cycle 279 diagnostics plus integration identity pins: `4/4` PASS in 5.165 seconds.
- Protected-evaluation and operations-receipt regression set: `23/23` PASS in 21.420 seconds.
- The exact prior ordered replay did not reproduce the original package mismatch. A broader local acceptance result was not used because repository-backed authority for the new head was not yet published and overlapping cache-cleanup sessions were non-authoritative.
- Working tree was clean after the committed candidate.

## Authority publication and failed workflows

The source branch advanced by a non-forced fast-forward before its operations readiness existed. All six same-head workflows therefore retained a first failed attempt against operations head `2d582ac5f5794b5c4c8ca67d384029f0ed9461a0`, where the new readiness path was absent.

An authority/index/readiness publication followed at operations commit `7d06931982415dda74f40a1c4958175ca391a951`, tree `781e52f361bfd048b361b97faab6abe73c1eabac`:

- Authority record `research/operations/authorities/20260921T122940Z-cycle279-pr3-27249bfe69c0.json`: blob `c513d16ff2decfa8d0dfd0579e65c8411ca1348d`, SHA-256 `15dbc5c1e6b2c0e77fec7ceb0742788586976911c38c731deafac56e05c520c2`, 8,412 bytes.
- Revision index `research/operations/authority-index/27249bfe69c0f2e876c04b75625c238ac8ae678e.json`: blob `1384ccea44b40d3c6a593b40c9d81d0b4de888c7`, SHA-256 `610a0d434ce604e197070481ce68b0029cff19ed02264e35e47d8a0762b43c6d`, 411 bytes.

The single attempted recovery was issued before the readiness record's second defect was noticed. Its `records_revision` still named Cycle 278 head `2d582ac5f5794b5c4c8ca67d384029f0ed9461a0`, so the verifier correctly tried and failed to load the new index from that older commit. No further rerun was issued. The corrected canonical readiness is now preserved for a fresh cycle at operations commit `a760da4f39f5c1d7bb485004a3e447028ad55844`, tree `9b2d14cdf9c7e0988cf70ce1933aa38c0c1c075e`, blob `c537b6831d897df77bbc7c2bb0ff529b2d68fa80`; it binds `records_revision` to the exact index commit `7d06931982415dda74f40a1c4958175ca391a951`.

Same-head runs and second-attempt jobs:

- Cycle 279 run `35599609336`, initial job `106332434449`, recovery job `106333800749`: focused trust suite `34` tests with `6` authority-load errors; later gates skipped; compile, startup and clean proof passed.
- Research-99 run `35599609337`, initial job `106332325974`, recovery job `106333806567`: `321` tests, `8` authority-load errors, `3` remote-only skips.
- Cycle 277 run `35599609413`, recovery job `106333804799`: `34` tests, `6` authority-load errors.
- Cycle 275 run `35599609343`, recovery job `106333807990`: `34` tests, `6` authority-load errors.
- Cycle 274 run `35599609402`, recovery job `106333812414`: `34` tests, `6` authority-load errors.
- Cycle 276 run `35599609433`, recovery job `106333815710`: `34` tests, `6` authority-load errors.

Cycle 279 retained artifacts were downloaded and independently checked:

- Initial artifact `10638202736`: 4,503 bytes, ZIP SHA-256 `e10ff6dd8e4030620b0a47e55b87d96342d28ed98e9de46f7a40cf0377099359`; archive integrity PASS; inner checksums `8/8` PASS.
- Recovery artifact `10638860137`: 4,449 bytes, ZIP SHA-256 `28bbb589e0a4526c1efc8b14d788f3adccc7cacf4e1a8b6a91b3788e912f0857`; archive integrity PASS; inner checksums `8/8` PASS.

The initial and recovery failures are retained as evidence; successful earlier same-head results were not selected to bypass them.

## Gate state and next action

Cycle 279 is `FAILED_CLOSED / NOT_REVIEW_READY`. The diagnostic candidate is reviewable as code, but the integration acceptance gate is not green and no independent review was started. The Cycle 277/278 production mismatch remains unidentified. Phase 1 remains `IN_PROGRESS`; source bodies remain `0/4` verified; Vishnu is `NOT_GRANTED`; Mahesh is `DIGITAL_ONLY`.

Next ready task: from corrected immutable readiness at `a760da4f39f5c1d7bb485004a3e447028ad55844`, run one fresh-cycle exact-head replay of unchanged source `27249bfe69c0f2e876c04b75625c238ac8ae678e`. Make no source change unless the private diagnostic exposes the original production mismatch.
