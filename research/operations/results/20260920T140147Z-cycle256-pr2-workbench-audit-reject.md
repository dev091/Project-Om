# Cycle 256 P1-W01 — exact PR #2 workbench audit

## Identity and scope

- Task: `P1-W01`
- Specialist: `ai_for_science::reproducibility_reviewer`
- Runtime ID: `/root/cycle256_pr2_workbench_audit`
- Start/end UTC: `2026-09-20T14:01:47Z` / `2026-09-20T14:20:58Z`
- Verdict: **REJECT**
- Review target: open draft PR #2 head `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- Target tree: `86fb08597d4aa22a8e6852ae58d944cfcb9dc46a`
- Base: `main@9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Operations head read before this record: `ea7519e1404987d568dd89b7fef135599e31d02d`
- No source branch, PR, main, permissions, credentials, deployment, or external system was modified.

This is a read-only audit of the current PR #2 evaluator/workbench. It is not a review of PR #208/#210 and does not certify scientific, institutional, model, production, or physical capability.

## Exact source provenance inspected

GitHub commit/tree and file reads were pinned to the target head. Key Git blobs:

- `AGENTS.md`: `e58f6677f778f58f0df16ad537729c3da39879e1`
- `skills/workbench/SKILL.md`: `793dd280bcb8c3d34155fb0c36629f004a9d9e0a`
- `src/council/self_improvement.py`: `7ffb6ebc451c5eac398257c42bfc86ef3506f1ec`
- `src/council/improvement_ledger.py`: `af19a7ed09bfec10fd0ec72c9b942ff477878456`
- `src/council/workbench.py`: `343aa0d3b6feb34e68815b92cace1d7241525f7f`
- `src/council/repository_trust.py`: `01e7c248c976065fbc5ea3e3f32b7ae66cd1b409`
- `examples/run_workbench.py`: `220fc68881c4dc214acdce974d1da8767f2ee24c`
- `examples/self_improvement_cycle.py`: `fdbb5d78bbc12c42b219e821cdcc2e3c48bac7d8`
- `tests/test_self_improvement.py`: `7551a0bdce7790b5f3d1280aa347446507179068`
- `tests/test_workbench.py`: `7ba8ffa95e9ab6082c7cce908064a43f4417300d`
- `research/operations/evaluation-authority.json`: `dc24300d99c75253bcaac4f3e11ad96799fe7a57`
- `research/operations/self-improvement-policy.json`: `9b30b6e644c7dcfd5c9557c8f320dbf8feeafc77`
- workflow `.github/workflows/research99-ci.yml`: `2641e9b5945c0eecb3c765d658ac2e13b3db48bf`

The repository authority lists 13 exact file/blob/SHA-256/size records and binds candidate source path, callable qualname, config digest and a declared dependency digest. These are repository-backed identities, not caller flags.

## Commands and measured/replayed evidence

Read-only connector calls fetched PR #2, the exact commit/tree, source/tests/policy/authority/workflow, current operations records, Actions run/jobs/logs and artifact list.

Exact-head-associated CI:

- Run `34685642419`, job `103532045140`, completed `success`.
- GitHub tested generated PR merge commit `e6205901e21d819b1b92e25ecbc2e4ddfdfe7634`, whose PR head is the target revision.
- Python `3.12.14`; full discovery reports **139/139 PASS** in 5.222 s.
- The workflow installs ranged, unpinned runtime dependencies, compiles `src`, and runs all `test_*.py`.
- Workflow artifact count: **0**. No retained current-run workbench package was uploaded by this CI workflow.
- PR reviews returned by GitHub: **0**.

Independent analytical replay (not an exact-code execution) reconstructed the repository's deterministic validation input formula twice and canonical SHA-256 rule:

`python -c "... generate i=20..49 inputs; canonical JSON SHA-256 twice; compute 30-win sign test ..."`

Result:

- run-A validation digest: `5a59b3e8311912f46983aca5e8a0247ca1f658c587e17b5bc6769ed13b8529d2`
- run-B validation digest: same
- identical: `true`
- all-30-wins one-sided sign-test value: `9.313225746154785e-10`
- configured relative-error target: `0.01`

The digest exactly matches the repository validation dossier. The dossier is historical and openly labels the workload public/development-only.

## Findings

### F1 — HIGH: the default CLI does not enforce fresh validation across runs

`examples/run_workbench.py` always creates
`{workbench_output}/development-learning-ledger.jsonl` inside a required-new output package and passes `--expected-ledger-head` as 64 zeroes. Every fresh invocation therefore starts with no prior validation history. `examples/self_improvement_cycle.py` deterministically regenerates the same 30 validation inputs, whose digest is the identical value above.

The ledger module correctly rejects reuse when an authenticated nonempty prior head and durable ledger are actually supplied, but the supported top-level CLI does not accept or use such state. Its successful packages can repeatedly relabel the same public validation workload as fresh. Current tests exercise new temporary output directories and do not cover two top-level CLI cycles sharing an externally retained ledger head.

This fails the requested validation-freshness and learning-continuity gate.

### F2 — HIGH: protected reference-answer/no-leakage isolation is not proved

The evaluator checks exact development/validation case-ID overlap and exact input-tuple overlap. Selection uses development results and only the selected candidate is scored on validation. Those are useful controls.

However, candidate callbacks and the evaluator/reference objects execute in the same trusted Python process. `_evaluate` calls `candidate.predict(*case.inputs)` while the caller frame holds the full `NumericalCase`, including `expected`. The module explicitly says it does not guarantee callback isolation, and the fixture generator plus validation range are public in the same source file. A repository-declared callback can in principle inspect process state/source or reproduce/read the public answers. There is no test that a callback cannot access validation cases, expected answers, evaluator policy, or prior validation outputs.

Therefore the current system is a trusted-code development evaluator, not a protected holdout evaluator.

### F3 — MEDIUM: dependency identity is declarative, not an observed environment lock

Candidate `dependencies_sha256` binds the declared mapping `{"python":">=3.12","stdlib":"decimal,functools,hashlib,math"}`. It does not bind the observed interpreter binary/version or installed wheel hashes. CI used Python 3.12.14 and resolved current packages from ranged requirements. The numerical example is stdlib-only, limiting practical exposure, but exact environment reproducibility is not proved by the candidate identity.

### F4 — MEDIUM: statistical output is diagnostic only

The 1% rule is correctly implemented as relative reduction of mean normalized absolute error; any per-case validation regression blocks the candidate. The sign-test rule is explicit and deterministic.

The 30 validation cases are a contiguous deterministic parameter sweep, not shown to be independent observations. The source itself warns that sign-test assumptions require independent cases. The resulting p-value cannot support broader scientific/institutional inference.

### F5 — MEDIUM: CI proves tests, not a retained exact-head execution package

CI provides strong evidence that the generated PR merge compiled and passed 139 tests. It does not upload a workbench package, raw evaluation, ledger, receipts, or logs as an artifact, and it checks out the generated merge rather than the standalone PR-head commit. Older operations evidence and Cycle 50's bounded PASS remain useful history, but they do not change the two current design findings above.

## Controls that passed code inspection and CI tests

- Repository-backed candidate/source/config/policy identity; public metadata alone cannot authenticate a candidate.
- Actual callback invocation is used, with exceptions/nonfinite/nondeterministic outputs retained as failures.
- Exact duplicate case IDs/inputs and direct dev/validation overlap are rejected.
- Candidate/evaluation call budgets, task/batch timeouts, retained-output limits, dependency blocking and process-group termination are implemented and tested.
- Aggregate improvement cannot hide a single per-case validation regression.
- Ledger expected-head, exclusive writer lock, duplicate report, validation reuse, tamper, truncation, blank record and negative-result retention are tested within a correctly supplied durable ledger.
- Ordinary package hashes plus cross-artifact semantic checks detect reported mutations; the code correctly notes hashes are not signatures.
- No automatic production promotion occurs; the public example can only report `development_candidate_only`, and the champion/baseline is preserved.

## Evidence classification

- **Measured:** GitHub CI 139/139 PASS, zero uploaded artifacts, zero PR reviews; two deterministic digest calculations matched exactly.
- **Source transcription:** exact head/tree/blob identities and code/control behavior above.
- **Inference:** same-process callbacks can access evaluator state; this follows from Python process semantics and absence of an isolation boundary, and is also consistent with the module's explicit limitation.
- **Model output/speculation:** no claim of scientific capability or performance outside the finite public Euler/Heun fixture.

## Acceptance/falsification conditions

A successor can clear P1-W01 only if all are demonstrated on an exact frozen source head:

1. The top-level CLI requires an externally retained ledger path plus authenticated expected head, carries the returned head forward, and rejects a second run using the same validation digest.
2. Validation inputs/reference answers and evaluator policy are outside the candidate process/address space; adversarial stack/source/file/global introspection and answer-substitution tests fail closed.
3. Fresh validation identity includes canonical case IDs, inputs and reference content under an evaluator-owned authority, with semantic reuse policy stated.
4. Candidate source, config and observed runtime/dependency identities are bound in the execution receipt.
5. Exact-head CI or an immutable external anchor retains the executed workbench package and public-verifier result.
6. Statistical claims remain limited to a preregistered workload; independent-case assumptions or an alternative justified analysis are documented.

Until those conditions pass, the earlier bounded semantic/package PASS remains valid in its narrow scope, but current PR #2 does **not** reliably prove protected fresh validation or end-to-end learning-ledger continuity. Verdict: **REJECT** for P1-W01.
