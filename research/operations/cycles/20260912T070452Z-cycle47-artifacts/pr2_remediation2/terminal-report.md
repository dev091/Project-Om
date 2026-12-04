# PR #2 authority-bound workbench remediation 2

## Lifecycle and ownership

- Cycle: `20260912T070452Z`
- Task: `phase1-workbench-remediation-2/ai_for_science::computational_scientist`
- Runtime identity: `/root/c47_pr2_remediation2`
- Started: `2026-09-12T07:20:17.092Z`
- Finished: `2026-09-12T07:31:30Z`
- Immutable base: PR #2 `a6c9e07e0612852c67dfa97e5f89821c19ef9e69`
- Main comparator: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Operations input: `901ff9513ecef947c04d6d5c6a06fedadad37626`
- Ownership: PR #2 source/tests only. PR #1, PR #3, PR #4, main and operations were not modified.

## Prior failure reproduction

The exact-base Cycle 47 independent conformance receipt was authenticated and read
before editing (`conformance-results.json` SHA-256
`702cea2e62370db76203795bf76f8e2d10a5ee8d06fb201c67053244dff9f6bf`).
It reproduces the three blockers on `a6c9e07…`: caller-populated Candidate fields
set `source_revision_authenticated=true`; checkpoint omission survives a
self-consistent report rewrite; and an unlisted `python -c` task executes and
verifies. The preserved receipt reports the overall new-variant result as 4/7.

## Implemented recovery

1. Candidate authentication now requires a process-local opaque proof minted by a
   verified `RepositoryAuthority`. The proof binds authority, revision, source,
   callable object, version, config and dependency identity. Public metadata and a
   copied proof on a changed candidate both fail authentication.
2. Verification derives the exact required artifact set from executed task rows and
   requires set equality. Removing `checkpoint.json`, even with a recomputed unkeyed
   report digest and rewritten `report.json`, fails.
3. Every WorkTask must directly execute an authority-listed repository `.py` entry
   point matching its declared `source_path`. Inline `-c`, module `-m`, unlisted,
   escaping and mismatched entry points fail before the output directory is created.
   Receipts carry the bound Git blob and SHA-256. The example uses the new reviewed
   `examples/verified_task.py` entry point.

The public Euler/Heun fixture remains `development_candidate_only`. Validation
history, append-only expected-head checks, per-case regression veto, baseline
retention, time/output bounds, dependency blocking and failed-candidate retention
were not weakened. The command workbench remains trusted-code process control, not
a security sandbox or language-model backend.

## Published candidate

- Source commit: `2f22b6632f6fce64488b26790f9e9c1197dae50d`
- Direct-script repair commit: `9bfe27edfd6d47d7098829dc5e57680ad540e010`
- Exact PR #2 head: `620f0ae85f300702da2717efdfebe6fcfb7713f4`
- Exact tree: `d82a495151da692f7f8b10ed0fac267bb60cf3f1`
- Authority manifest: v2, Git blob `d04b63ff4eaf6bebea95c160ea845cb07f460d9f`, 13 authenticated files
- Update: non-forced fast-forward; PR remains draft and unmerged.

Changed paths: `examples/run_workbench.py`, `examples/self_improvement_cycle.py`,
`examples/verified_task.py`, `research/operations/WORKBENCH.md`,
`research/operations/evaluation-authority.json`, both workbench/self-improvement
skills, three council modules and three regression test modules.

## Execution evidence

- Blocker regressions and affected modules: **84/84 PASS**.
- Full local authority-matching source tree: **130/130 PASS**.
- Original 14-case control set remains passing as a named subset of the affected run.
- First bounded CLI attempt is retained as failed: compile succeeded; test/example
  tasks failed because direct script execution lacked repository module resolution.
  Failed report SHA-256: `2eab59190f5fc9ef5b36f29545229914d40920753043d88ac3faf4a0b9d61421`.
- Corrected bounded CLI: **3/3 succeeded**, log/artifact verification true; report
  SHA-256 `95540740424e7a2fe4d6a0dc2e9c11f1c81c8fb444a10cd145bcfddfe2ff5191`.
- Exact-head GitHub Actions: run `34680842768`, job `103519078983`, success;
  **130/130 PASS** on generated merge `4f4c1c82…`, explicitly pinning PR head
  `620f0ae…` into unchanged main `9a6265a…`. This is CI software evidence, not a
  merge or scientific capability certification.

## Claims, dissent, unknowns and falsifiers

- `CLM-WB-C47-001` (measured software output, grade A): all three preserved blocker
  regression paths now fail closed on the candidate tree.
- `CLM-WB-C47-002` (measured software output, grade A): exact-head CI passes 130
  repository tests. This supports bounded software integration only.
- `CON-WB-C47-004`: Python module privacy is a process-local integrity boundary,
  not protection from malicious code running in the same interpreter. Only
  inspected trusted code is in scope.
- Unknown: no blinded/protected scientific workload or external evaluator exists;
  no scientific nomination or production promotion is justified.
- Unknown: commits are repository-object authenticated but not externally signed.
- Falsifiers: any caller-only Candidate reports authenticated; any incomplete
  required artifact set verifies; any inline/unlisted/mismatched command executes;
  a prior control regresses; exact-head CI fails; or the PR head moves before review.

## Gates and next dependency

Implementation acceptance: **PASS as a reviewable candidate**. Independent skeptic
review and Metrology replay have not run against this head and remain required.
Vishnu/freeze remains rejected; Mahesh remains digital-only; Phase 1 remains
`IN_PROGRESS`. PR #3 must not be refreshed until these reviews pass.
