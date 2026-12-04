# PR #2 independent bounded conformance recovery review

## Lifecycle and scope

- Cycle: `20260912T070452Z`
- Task: `phase1-workbench-remediation-review-recovery-1/ai_for_science::skeptic_red_team`
- Runtime identity: `/root/c47_pr2_conformance`
- Started: `2026-09-12T07:04:52Z`
- Finished: `2026-09-12T07:14:00Z`
- Immutable target: PR #2 `a6c9e07e0612852c67dfa97e5f89821c19ef9e69`
- Target tree / parent: `c5c4dd5d6abf6c17b194cd6d0e858ebff380faab` / `c978898184b815655597715882f09d2bb0cb0c9c`
- Main comparator: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Operations input: `db730a26755199f101a7cbab1a0254cf516d37d3`
- Ownership respected: read-only review; only `cycle47/pr2_conformance/` was written. No repository branch, operations state, PR metadata, merge, deployment, external contact, paid API, permission, credential, billing or physical action was performed.

## Decision

**`REJECT_PENDING_REMEDIATION` for PR #2 scientific promotion and PR #3 integration.**

The published Cycle 45 fourteen-case matrix is reproducible (**14/14 PASS**), all 12 authority-listed source/test files match their declared SHA-256, byte size and Git blob identities, the affected suite is **79/79 PASS**, and the full local suite is **125/125 PASS**. GitHub Actions run `34675089403`, job `103503408447`, is also successful with **125/125 PASS** on generated merge `cb87d241…`, whose message pins PR #2 `a6c9e07…` into unchanged main `9a6265a…`.

However, three new ordinary conformance variants fail. They do not demonstrate arbitrary-code safety compromise, and this review is not a security certification. They do show that current provenance labels and completeness claims are broader than the implementation enforces:

1. `VAR-ID-01`: a caller can construct `Candidate` with every public identity field populated; `run_cycle` then reports `source_revision_authenticated=true` without a `RepositoryAuthority`-minted token. The result remains development-only, so this does not auto-promote it, but the authentication field is forgeable.
2. `VAR-ART-01`: after removing `checkpoint.json` from `artifact_manifest` and recalculating the report's unkeyed digest, `verify_batch_report` still returns true while the checkpoint file remains present. The verifier checks checkpoint task rows but does not require the checkpoint itself to remain in the hashed artifact manifest.
3. `VAR-SRC-01`: an authority object can execute a benign unlisted `python -c` command; the batch succeeds and verifies even though executed command source is not in `evaluation-authority.json`. This is consistent with a trusted-code runner boundary, but the resulting receipt must not imply authenticated command-source provenance.

## Authentication and prior evidence

- Connected GitHub returned PR #2 open, draft, unmerged at exact head `a6c9e07…`.
- Exact Git commit metadata, tree and parent were read from GitHub. The commit is unsigned; repository/object identity is recorded without overstating signature provenance.
- Authority manifest Git blob `921ab7f5f15b197bb23313182f149beed031156a`, SHA-256 `5fc477f393720768ad411499019603fb361650fe890e79cfc97c5acab9abb998`.
- Authority entries: **12/12 PASS** for declared SHA-256, size and Git blob.
- Cycle 45 implementation artifacts at the operations checkpoint: **5/5 authenticated** by remote Git blob and local SHA-256. Exact values are in `source-authentication.json`.
- The local executable reconstruction is commit `433ee05…`, not the published PR commit. It contains the same 12 authority-listed blobs. Therefore local tests are reported as authenticated-blob tests, while the exact published-head integration result is attributed separately to GitHub's generated merge CI.

## Commands and observed evidence

Inspected `AGENTS.md`, `skills/workbench/SKILL.md`, the authority manifest, policy, implementation, tests, Cycle 45 artifacts, Cycle 46 failure context and GitHub CI metadata/logs before execution.

- `PYTHONDONTWRITEBYTECODE=1 python cycle47/pr2_conformance/conformance_review.py`
  - Published replay: **14/14 PASS** — prior nine gaps rejected and five controls retained.
  - New variants: **4/7 PASS**, failures `VAR-ID-01`, `VAR-ART-01`, `VAR-SRC-01`.
  - Result receipt: `conformance-results.json`.
- Affected direct modules: `python -m unittest -v tests.test_repository_trust tests.test_self_improvement tests.test_workbench`
  - **79/79 PASS**, zero failure/error.
- Full local reconstructed tree: `python -m unittest discover -s tests -v`
  - **125/125 PASS**, zero failure/error.
- Exact published-head CI inspection:
  - Run `34675089403`, job `103503408447`, conclusion `success`.
  - Checkout log: generated merge `cb87d241…` = `a6c9e07…` into `9a6265a…`.
  - **125/125 PASS**, zero failure/error.

Command processes and CI are execution evidence, not independent research agents.

## Stable claims and controls

- `CLM-C47-01` — Measured software output: the original 14-case matrix passes on the authority-matching source/test blobs. Evidence grade: A for this bounded deterministic replay.
- `CLM-C47-02` — Measured software output: three newly scoped conformance variants obtain broader provenance/completeness labels than intended. Evidence grade: A for the observed code paths; impact beyond these paths is not claimed.
- `CLM-C47-03` — Source transcription: exact-head CI passes 125 tests on a generated merge pinning the target and unchanged main. Evidence grade: A for CI provenance and log; CI does not establish scientific quality.
- `CLM-C47-04` — Source transcription: the public Euler/Heun example is explicitly `development_candidate_only`. It is not rerun here as protected validation and is not a capability certification.
- `ASM-C47-01` — The connected private repository and operations checkpoint are the authorized provenance stores. If those stores are compromised, these identities are not independently sufficient.
- `ASM-C47-02` — The inspected Python is trusted input. The workbench is not filesystem/network/CPU/memory isolation.
- `CON-C47-01` — Cycle 45 reports caller-supplied authentication cannot mint authority, but `Candidate.repository_authenticated` is derived from public truthy fields and can be made true directly.
- `CON-C47-02` — Documentation says required report/checkpoint/receipts/logs are hashed; verification does not require `checkpoint.json` in `artifact_manifest` after a self-consistent report rewrite.
- `CON-C47-03` — Repository authority authenticates listed files, not arbitrary command text. Receipts should say that clearly unless command source becomes authority-bound.

## Dissent, unknowns and falsification

- Dissent: `VAR-ART-01` requires deliberate rewriting and recalculation of an unkeyed digest. The implementation explicitly says hashes detect accidental changes rather than malicious writers. Even so, required-artifact schema completeness is not enforced, so this remains a bounded conformance rejection rather than a security claim.
- Dissent: `VAR-SRC-01` is allowed by the documented trusted-code boundary. It becomes acceptable only if receipts and claims clearly distinguish authority-listed repository bytes from executed command-source identity, or if task source is bound to authority.
- Unknown: no protected, blinded scientific workload or independent external evaluator is present. The public Euler/Heun number cannot support scientific or institutional capability conclusions.
- Unknown: GitHub commit signing is absent. The review authenticates the connected repository object, not an external signer.
- Falsifiers / remediation acceptance:
  1. `Candidate` authentication is minted through an unforgeable module-private token or the evaluator accepts only authority-bound candidate objects and the forged variant is rejected.
  2. `verify_batch_report` requires every authority-mandated artifact, including checkpoint, to appear in the hashed manifest and the omission variant fails.
  3. Executed command source is authority-bound, or report schema explicitly marks command source unauthenticated and integration policy rejects broader claims.
  4. The original 14 cases, these variants, affected tests, full tests and exact-head CI pass on the remediation head.

## Gates and next dependency

- PR #2 independent skeptic gate: **REJECTED pending bounded remediation**.
- PR #2 Metrology replay: must remain dependency-blocked against `a6c9e07…`.
- Public numerical fixture: development-only; champion not auto-promoted.
- Vishnu/freeze: not cleared by this software review.
- Mahesh: digital-only; no physical execution.
- Phase 1: `IN_PROGRESS`.

Next bounded work: implement the three provenance/completeness fixes on a new exact PR #2 head with regression tests; then run a fresh independent skeptic review and only afterward the Metrology replay. PR #3 must not be refreshed or accepted from this rejected head.
