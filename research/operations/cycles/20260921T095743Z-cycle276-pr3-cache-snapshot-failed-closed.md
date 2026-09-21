# Cycle 276 checkpoint — PR #3 deterministic cache snapshot recovery failed closed

- Cycle: `276`
- Tasks: `P1-I01`, `P1-I02`
- Status: `FAILED_CLOSED`
- Review readiness: `NOT_REVIEW_READY`
- Actual specialist: `software_engineering::reliability_engineer`
- Runtime: `/root/cycle276_seed23_reliability_recovery`
- Started: `2026-09-21T09:01:24Z`
- Completed: `2026-09-21T09:57:43Z`
- Phase 1: `IN_PROGRESS`

No independent integration reviewer was started. CI runners and local Python processes are execution evidence, not independent specialist agents.

## Ownership and frozen inputs

Before edits, PR #3 was still exactly `7edaa9530dc9f51f332d4898d3c486789cb2c228` with tree `01138cecfd19530dc3de80ef96dcabaf857f42e1`, and operations was exactly `3455c2f1c28916377fe7071dcc98e21406f02ff1`. No later cycle or concurrent owner existed.

Accepted inputs remained frozen:

- source/run trust PR #229: `bb177013ba9488a53ceeb086f535fc6b1593618c`
- evaluator/workbench PR #235: `a760e8bcfea06c56db2925655dfc29d2bffa04f1`

No main/source PR, permission, credential, billing, deployment, external repository, paid API or physical-system state changed.

## Exact reproduction and root cause

The three Cycle 275 jobs were inspected at their exact IDs:

- generic: run `35577066023`, job `106261183370`, pass
- authoritative: run `35577066033`, job `106261720144`, seed-23 nested entry-limit failure
- retained integration: run `35577066057`, job `106261605930`, pass

The package verifier remained fail-closed. The contradiction was an observation race before verification:

1. a bounded retry could discover an entry/byte ceiling but keep its measured count and byte total only in retry-local variables, leaving the public receipt at zero or a stale partial value;
2. the final child scan could observe a writer crossing the ceiling and classify the new child as an identity change before re-sampling for a resource breach;
3. slow `compileall` exposed CPython's legitimate same-inode temporary `.pyc.<digits>` to final `.pyc` atomic rename, which the topology comparison treated as deletion plus unrelated addition;
4. the old entry-limit fixture created arbitrary children sequentially, so monitor timing could observe identity-like partial growth before the intended limit.

Deterministic barriers reproduced the retry-local counter loss. Four-lane diagnostic stress also reproduced the CPython atomic publication edge; after the narrow fix it produced no internal-verification contradiction, although one intentionally overloaded compile task hit its unchanged two-second task timeout. That stress observation was diagnostic, not an acceptance gate.

## Candidate and local evidence

PR #3 advanced once by non-forced fast-forward to:

- head: `83472ddf4f817f927dac3c0e109b377a371ec7d6`
- tree: `8325b21cf537675f6f175ecf0f4bb544ac7b4c83`
- commit message: `fix(integration): make cache evidence deterministic`

Changed paths:

- `src/council/workbench.py`: retry-observed counter commitment, final unexplained-child re-sample, and an exact same-inode/non-shrinking CPython temporary-pyc rename recognizer
- `tests/test_workbench.py`: atomic entry-limit fixture, deterministic retry-discovered byte-limit regression, and device/link-count/size rename attacks
- `.github/workflows/cycle276-reviewed-integration-evidence.yml`
- `research/operations/evaluation-authority.json`
- `validation/phase1-integration-source-map.json`
- `validation/phase1-integration-plan.md`

Important blobs:

- workbench: `c2ffaef015a8ae5e05243c71b4a79629171b8869`, SHA-256 `7b7869fa62f2b03d226adbc44508ecadb249590aa7511411b00fbeeb8829b30a`, 209,287 bytes
- workbench tests: `bfe5d995eb7b4f59883ac50b3f80b2a0a89f297e`, SHA-256 `54eb698aa61221fee87a0ce72f4be4cd1169f49e5a5d871dce872d56f392488b`, 120,936 bytes
- Cycle 276 workflow: `b08f064431bcc9c169026b5904ff13340c352df1`, SHA-256 `3f8271e6b3b74a38c46a25de70e50fbcce1692eb9406630604189cc4d66706bb`, 5,391 bytes
- manifest: `c5b531b1c765b44be2e670fa0935e8938dfb06f3`, SHA-256 `492201361b2160314064633eed6b5916b1c0c6875da72087c9405a8371ceffb2`, 12,317 bytes

Local affected tests passed `5/5` in 26.799 seconds. The full workbench module ran 88 tests: 84 passed, three authenticated-remote-only cases skipped, and one local-environment error occurred solely because that local reconstruction lacked `refs/remotes/origin/om-research-operations`.

## Publication and one bounded recovery

Initial authority/index/readiness commits were:

- `57a40c7bec77b5b97023eed3ee692266435f68b4`
- `f304809f3454f007019df71f467fbeaad98518c0`
- `8a401e4eda0c08b3bdefc35e4aad56d1ef65548d`

Initial Cycle 276 run `35585573382`, job `106288126768`, correctly failed at the focused trust gate because the authority manifest pointer omitted its required `path` member. Artifact `10632021431` retained 9 files, 4,056 ZIP bytes, SHA-256 `dc138c2771b6e36590be983a4ce87e35a5e863fb4c8d8d0341cb438d82cb38c0`.

The single permitted diagnosed recovery added that pointer member and published:

- authority: `07588d1b225e2bc068b338d02c4190ab9dab2dcb`
- index: `e4a20b5381da09af8c2ef345326813040fa10541`
- readiness: `a4fb4b6108c1a72eb84363bbe38e5ce35035eea2`

The recovery did not change the candidate source revision. One recovery attempt was run, then work stopped without another retry.

## Final failed-closed evidence

Recovery attempt of Cycle 276 run `35585573382`, job `106288920914`:

- checkout, authenticated operations fetch, dependencies, compile/startup and clean proof passed;
- focused trust ran 32 tests and failed with six errors;
- exact blocker: `_validate_operations_required_files` rejected the authority because `required_files` omitted the manifest file itself;
- later scientific/integration/full gates were correctly skipped;
- artifact `10632870700`: 9 files, 4,094 ZIP bytes, SHA-256 `9ccde439d0452f2e2eab15f4d3b38e5af0664a48b4a41f48035a77d94112b8cb`;
- all `8/8` inner payload checksums verified, and source head/tree plus empty pre/post status were retained.

Recovery attempt of Research-99 run `35585573358`, job `106288922831`:

- 317 tests ran: 3 failures, 8 errors, 3 authenticated-remote-only skips;
- six errors had the same omitted-mandatory-manifest cause;
- dependent Phase1Combined and Cycle250 tests also failed from that authority rejection;
- three retained pin failures accurately reported stale expected blobs:
  - manifest expected `1a50822ed8f80569dee18d323436105e0c29f7b3`, actual `c5b531b1c765b44be2e670fa0935e8938dfb06f3`
  - workbench expected `5e3804b66a3924744d6188a575e6aa704c0926e4`, actual `c2ffaef015a8ae5e05243c71b4a79629171b8869`
  - tests expected `282816d35241e0749ba98eb4504ea57c16ac8cdf`, actual `bfe5d995eb7b4f59883ac50b3f80b2a0a89f297e`

No successful subset was selected to override these failures. Candidate `83472ddf...` is not review-ready.

## Next remediation and unchanged gates

A fresh successor must preserve the deterministic cache fix, update the retained source-map/pin closure for the three changed blobs, and publish a canonical authority whose `required_files` contains the manifest identity in addition to all manifest-listed files. It must add publisher regressions for both missing manifest `path` and missing manifest-in-`required_files`, then publish fresh authority/index/readiness and run one exact-head gate. No unchanged rerun of this failed candidate is permitted.

Cycle 265 source/run trust acceptance and Cycle 273 workbench acceptance remain scoped to their frozen heads. Source bodies remain `0/4` verified. Vishnu remains `NOT_GRANTED`. Mahesh remains `DIGITAL_ONLY`. Phase 1 remains `IN_PROGRESS`.
