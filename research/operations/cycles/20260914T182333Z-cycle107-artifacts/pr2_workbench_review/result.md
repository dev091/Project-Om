# P1-W01 independent PR #2 evaluator/workbench review

Verdict: `REJECT_INSTITUTIONAL_ACCEPTANCE_BOUNDED_SOFTWARE_EVIDENCE_ONLY`

## Fixed target and role

- Task: `P1-W01` / `phase1-workbench-independent-review-1`
- Team/role: `ai_for_science::reproducibility_reviewer`
- Runtime identity: `/root/cycle107_pr2_workbench_review`
- Target PR: `#2`, open/draft/unmerged with zero submitted reviews at inspection
- Exact target commit: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- Base main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Exact target tree: `86fb08597d4aa22a8e6852ae58d944cfcb9dc46a`
- Source operations checkpoint: `583d524f3576c3106662e4c750a3dc9e44c40658`

All 87 files reconstructed from Git blobs matched their Git object identities. The
local commit object was reproduced exactly as the target commit before execution.
No PR #2, main, PR #1, PR #3, gate, deployment, permission, billing, credential,
raw source-body, or physical-system state was changed.

## Acceptance result

| Requirement | Result | Evidence grade |
|---|---|---|
| Repository-backed source identity | PASS bounded | Exact commit/tree/blob reconstruction; authority manifest and command-source identities verified |
| Actual bounded execution evidence | PASS bounded | Two complete workbench runs; authenticated commands, receipts, logs and 11-artifact manifests |
| Per-case regression protection | PASS bounded | Evaluator rejects any validation regression; targeted tests passed |
| Time/output enforcement | PASS bounded with limitation | 30 s task, 120 s batch, 32-task, 2-command and 262,144-byte combined stdout+stderr limits enforced and tested; stdout and stderr are merged, not independently capped |
| Leakage-resistant validation | REJECT | Public validation cases, expected answers, evaluator policy and candidate callbacks coexist in one importable process; no callback isolation or blinded holdout boundary |
| Cross-run validation reuse prevention | REJECT | Two clean CLI output directories both accepted the identical validation digest while each ledger restarted at sequence 1 from the zero head |
| Trustworthy append-only learning ledger | REJECT institutional | Local hash chain and fsync are implemented, but the CLI always supplies the zero expected head in a new directory; no repository/operations-backed prior head is consumed across runs |
| Honest 1% / capability semantics | PASS bounded | 1% is relative error reduction on a stated public finite workload; output remains `development_candidate_only`; no production promotion, model-weight training, scientific certification, or independent-model claim |

## Exact execution evidence

1. Targeted suite: `python -m unittest -v tests.test_repository_trust tests.test_self_improvement tests.test_workbench tests.test_improvement_integration`
   completed **98/98 PASS** in 3.803 seconds.
2. Full gate first attempt: `python -m compileall -q src && python -m unittest discover -s tests -p 'test_*.py' -v`
   completed **136/137**, with one preserved host-dependency error (`fastapi` missing).
3. After one permitted `python -m pip install -r requirements.txt`, the single retry
   completed **139/139 PASS** in 4.036 seconds.
4. First exact workbench run completed all **3/3** commands in 0.142 seconds and
   verified all **11/11** declared artifacts. Run ID
   `workbench-20260914T182333344891Z-9ef2aecb7cb64f05989d013d720d6d50`;
   internal report hash `3fbadfb3cfda8e3b74e9b7721bc76c7f2bcc4502e6b510967bfaa25147c44f16`.
5. Independent meta-validation reran the exact CLI into a distinct new directory.
   It again completed **3/3** commands and reused validation digest
   `5a59b3e8311912f46983aca5e8a0247ca1f658c587e17b5bc6769ed13b8529d2`.
   Both ledgers were sequence 1 with previous head equal to 64 zeroes. This
   falsifies durable cross-run validation-reuse protection in the documented CLI.

The numerical example measured relative error reduction
`0.9844323662347033` (98.4432366%) on the repository's public finite fixture,
with 30 validation wins, zero per-case regressions, 168 prediction calls, zero
independent model agents and no promotion. It is actual code execution, not a
static claimed result, but it is not a blinded scientific or institutional
capability evaluation.

## Findings and remediation

### `C107-W01-001` — durable validation history is not wired into the CLI

`examples/run_workbench.py` requires a new output directory, places the ledger in
that directory, and passes an expected ledger head of 64 zeroes. Every ordinary
run therefore begins a new history. Bind the command to an immutable
repository/operations-backed prior ledger path and separately authenticated head;
publish the new head atomically and refuse missing, stale, zero-reset or reused
validation history after the first run.

### `C107-W01-002` — validation/reference/policy boundary is public and in-process

The example defines development and validation cases, expected values, candidate
functions and evaluation call in one public module. Candidate callbacks execute
inside the evaluator process and the repository documents that this is not an
untrusted-code sandbox. Add an independently held, access-controlled validation
artifact and a separate evaluation process/interface that does not expose answers
or evaluator internals to candidate code. Keep public fixtures development-only.

### `C107-W01-003` — append-only integrity is local, not institutional provenance

The ledger correctly hash-chains, locks, fsyncs and detects tampering when a
separately retained trusted head is supplied. The shipped workbench does not
supply such a continuing head. Persist and authenticate the head outside the
candidate output path, bind it to source revision/run identity/validation policy,
and test restart, truncation, rollback, split-history and concurrent-writer cases.

### `C107-W01-004` — output limit semantics are combined-stream only

The supervisor redirects stderr into stdout and applies one combined retained-byte
limit. Document that exact boundary or add separately enforced stdout/stderr caps
and receipts if institutional requirements require per-stream limits.

## Uncertainty and falsification

This review did not execute untrusted candidate code and does not test kernel-level
CPU, memory, filesystem or network isolation; the workbench explicitly provides
none. The rejection can be falsified only by an exact new head that (1) authenticates
a nonzero durable prior ledger head across fresh output directories, (2) rejects the
same validation digest on a second run, (3) keeps holdout answers/evaluator internals
unavailable to candidate callbacks, and (4) passes independent replay plus rollback,
split-history, truncation and concurrent-writer attacks. Green local tests alone do
not clear Safety, Vishnu, Mahesh, freeze or source-body gates.
