# Cycle 44 — Independent PR #2 Workbench / Evaluator Skeptic Review

## Lifecycle and decision

- Cycle: `20260912T040544Z`
- Run: `20260912T040544Z-pr2-workbench-skeptic`
- Task: `phase1-workbench-review-1`
- Specialist: `ai_for_science::skeptic_red_team`
- Runtime path: `/root/c44_pr2_workbench_review`
- Started: `2026-09-12T04:05:44.731Z`
- Finished: `2026-09-12T04:17:15.956Z`
- Exact target: PR #2 head `c978898184b815655597715882f09d2bb0cb0c9c`
- Decision: **REJECT for scientific self-improvement/promotion or Phase-1 integration acceptance.**
- Narrow dissent: the exact head is useful as a clearly labelled trusted-development utility. Its current software tests are green and several fail-closed controls work. That does not clear source identity, durable holdout, ledger-continuity or independent scientific-validation gates.

No source/test file was edited, no remote write or review was posted, and no deployment, paid API, credential, permission, billing or physical action occurred. Local Python command processes were execution tools, not independent model agents. The only actual independent specialist execution represented here is this task-scoped runtime.

## Exact-head authentication and inspected evidence

GitHub reported PR #2 open/draft, unmerged, head `c978898...`, and zero GitHub reviews. A recursive Git tree plus blob reads were used to reconstruct 58 selected files (197,284 bytes): all source, tests, examples, benchmark inputs and the required branch protocols/configuration. Local `git hash-object` matched **58/58** remote blob SHAs. Required branch documents were authenticated, including:

- `AGENTS.md` blob `e58f6677f778f58f0df16ad537729c3da39879e1`
- `skills/workbench/SKILL.md` blob `539fbf272fdca1150f8d63c3baf900fd2d49efe7`
- `research/operations/WORKBENCH.md` blob `ca645de651f74f8df1bb66e8f1d850b68c7fb033`

The feature's validation manifests matched **16/16** declared SHA-256 values. Exact path/blob/byte/sha256 detail is in `artifacts/source-provenance.json`.

GitHub CI run `34666076987`, job `103478106968`, completed successfully. Its log proves checkout of PR test-merge `d469c7a7ebd7f4088711443a0a103fafa67663d0` (feature `c978898...` into base `9a6265a...`) and **119/119 PASS** on Python 3.12.14. That CI checkout is a test merge, not a merge into `main`.

## Commands and measured results

All local code was inspected before execution. Bounded workbench reports preserve command argv, PIDs, UTC timestamps, statuses, logs, output byte counts/hashes, source snapshots and report hashes.

- Relevant tests: self-improvement **43/43 PASS**, orchestrator integration **5/5 PASS**, workbench **30/30 PASS**; total **78/78 PASS**.
- Independently reconstructed exact feature tree: full discovery **119/119 PASS** in 1.156 seconds.
- Batch report logical SHA-256: `83ec9ad4ac86ecc9b2981105d51b73ece83be98c83d9c76d0c1ddd656d397913`.
- Full-suite report logical SHA-256: `fb06b7229db3ffe4a33bd3f65561c3cc559d81c511ab205c993762bf90de9b4a`.
- Both report/log verifiers returned true before adversarial mutation.
- Independent attack matrix: **14 attacks/controls; 9 vulnerable, 5 control-pass**.

### Numerical example replay

The public ODE fixture integrates `y'=-k*y`, `y(0)=1`. Selection used eight development indices 0–7; validation used 30 indices 20–49; two repetitions were used.

| Measure | Independent result |
|---|---:|
| Development Euler-8 mean normalized absolute error | 0.0002780360169496593 |
| Development Euler-16 error | 0.0001386109740670466 |
| Development Heun-8 error | 0.0000008345383523400418 |
| Selected candidate | Heun-8 |
| Validation Euler-8 error | 0.005078815973300825 |
| Validation Heun-8 error | 0.000079065147033656 |
| Relative error reduction | 0.9844323662347093 |
| Validation wins / regressions | 30 / 0 |
| One-sided sign-test p-value | 9.313225746154785e-10 |
| Expected callback calls | 168 |

The repository evaluator reported reduction `0.9844323662347033`; the independent arithmetic path differed by about `6e-15`, within floating-point expectations. Two fresh example runs produced byte-identical `evaluation.json` files (SHA-256 `e47612182a78306444b53f085d5fee6cead4c188c7ae7bdc720b23c39275f92b`) but reused the same validation digest. This is a successful finite numerical development example, not a blinded benchmark, generalized scientific result, model-weight improvement or institutional capability certification.

## Attack and contradiction ledger

### High-severity acceptance blockers

1. **CON-PR2-001 / ATK-SI-01 — candidate source identity is caller asserted.** `Candidate.source_sha256` checks only lowercase hash syntax; it is not bound to callable bytecode/source, closures, imports, path or repository revision. A candidate declaring 64 zeroes was nominated `candidate_for_review`.
2. **CON-PR2-002 / ATK-SI-02 — evaluator run revision is caller asserted.** `run_cycle` accepted `syntactically-unrestricted-fake-revision` and nominated the candidate.
3. **CON-PR2-003 / ATK-SI-03 — validation reuse control is optional caller state.** Two calls omitting `previously_used_validation_digests` reused the identical digest and both returned `candidate_for_review`. The example stores its ledger inside each new output directory, so two fresh directories forget one another.
4. **CON-PR2-004 / ATK-SI-05 — public-fixture lookup passes.** A lookup candidate exact only on the known dev/validation inputs, with error 1000 off workload, was nominated with zero validation regressions. The documentation correctly calls the fixture public, but the result cannot support generalization or promotion.
5. **CON-PR2-006 / ATK-LL-01 — ledger continuity needs an external head that the example does not persist/reload.** After truncating the ledger to empty, `used_validation_digests` returned none; the reused validation was nominated and recorded as a new sequence-1 chain.
6. **CON-PR2-007 / ATK-WB-01 — workbench commit identity is shape-only.** A nonexistent 40-character `ffffffff...` revision produced `all_succeeded=true` and `verify_batch_report=true`. The source file list is also caller selected.

### Medium-severity integrity/policy gaps

7. **CON-PR2-005 / ATK-SI-08 — replay gate can be weakened by caller policy.** `replay_tolerance=1,000,000` allowed deliberately alternating predictions to pass replay and receive `candidate_for_review`.
8. **CON-PR2-008 / ATK-WB-02 — verification does not require advertised receipts/checkpoint.** Deleting the per-task JSON receipt and checkpoint still left `verify_batch_report=true`; it verifies the report hash and logs only.
9. **CON-PR2-009 / ATK-WB-03 — verification does not rebind current source bytes.** Altering a declared source after the run still left `verify_batch_report=true`. The archived before/after hashes remain useful, but this verifier alone cannot authenticate a later checkout.

### Controls that resisted attack

- **ATK-SI-04:** identical validation was rejected when its digest was actually supplied.
- **ATK-SI-06:** one validation-case regression preserved the baseline.
- **ATK-SI-07:** nonfinite prediction invalidated the candidate.
- **ATK-WB-04:** timeout, retained-output limit and dependency block worked: `timed_out`, `output_limit`, `blocked_dependency`; blocked task had no PID.
- **ATK-WB-05:** an ordinary descendant holding the output pipe was killed; its PID was no longer alive after cleanup.

## Assumptions, unknowns and falsifiers

- **ASSUMP-PR2-001:** authenticated GitHub connector tree/blob responses are the repository authority; local Git object hashes independently matched those bytes.
- **ASSUMP-PR2-002:** Python 3.12.14 is a supported trusted-code host. Untrusted callbacks were not executed.
- **UNK-PR2-001:** no repository-backed candidate/source manifest or loader exists on this exact head.
- **UNK-PR2-002:** no durable external ledger-head record used by the example was found. If one exists outside the inspected branch, its identity, retention and mandatory loading were not evidenced.
- **UNK-PR2-003:** no blinded, representative scientific validation workload or independent promotion review was evidenced.
- Escaped process groups and host CPU/memory/disk/network isolation are explicitly out of scope and were not attacked; the utility must remain trusted-code-only.
- This rejection is falsified only by a later, separately versioned head that binds candidate/run identity to immutable repository/operations records, makes validation-history loading mandatory with an authenticated external head, preserves complete artifact manifests, and passes these same attacks plus independent replay. Green tests on `c978898...` do not falsify the reproduced gaps.

## Required remediation before acceptance

1. Construct candidates and run provenance through a repository/operations-backed manifest loader binding exact commit, path, Git blob SHA, byte SHA-256, candidate version, callable/config/dependency identities and evaluator-policy digest. Do not accept caller-declared authentication.
2. Use one durable append-only evaluation ledger location with a separately authenticated expected head; fail closed on missing/truncated history. A fresh output directory must not reset holdout-consumption history.
3. Keep the public Euler/Heun fixture development-only. Promotion evaluation needs fresh protected validation allocated outside candidate generation and exactly one candidate attempt.
4. Bound replay tolerance in the trusted policy and bind the evaluated policy bytes to the run manifest.
5. Extend bundle verification to require and hash every receipt, checkpoint, report and log, and optionally re-authenticate declared source bytes against the immutable manifest.
6. Retain existing passing timeout/output/dependency/nonfinite/per-case controls. Do not expand this workbench into an untrusted-code sandbox without host isolation.

## Artifact map

- `artifacts/source-provenance.json`: 58 exact Git blob identities and byte hashes.
- `artifacts/github-ci-job-103478106968.log`, `github-ci-evidence.json`: upstream CI evidence.
- `artifacts/batch/`: relevant tests, numerical replays and attack command receipts/logs.
- `artifacts/full-suite-batch/`: independent 119-test exact-feature-tree replay.
- `artifacts/demo-a/`, `demo-b/`: repeated numerical reports and ledgers.
- `artifacts/independent-math.json`: separate workload arithmetic.
- `artifacts/attacks/attack-results.json`: stable attack/contradiction matrix and preserved mutated bundles.

