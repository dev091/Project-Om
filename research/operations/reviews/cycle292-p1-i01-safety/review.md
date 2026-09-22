# Cycle 292 P1-I01 independent safety review

- Task: `P1-I01`
- Team / role: `safety_ethics_governance::skeptic_red_team`
- Runtime: `/root/cycle292_typed_dispatcher_safety_review`
- Started: `2026-09-22T00:26:00Z`
- Completed: `2026-09-22T00:37:47Z`
- Repository: `dev091/Project-Om`
- Draft PR: `#240`
- Frozen head: `8187a1dc0b28f96456b864a5c00adb826c3e3a3a`
- Frozen tree: `7486544a5f8bf37bac2eeff690cda994662064a0`
- Base: `main@9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Implementation checkpoint: `om-research-operations@fe2491fe03befa99857cba4d92d0eed248ae7cec`
- Source-trigger-semantics verdict: **REJECT**
- Operational state: **BLOCKED / NO DISPATCH**

## Independence and scope

This review started only after the implementation head was frozen. It did not edit the PR, source branch, permissions, branch protection, authority/readiness records, deployments, credentials, or any other repository. No dispatch or merge was attempted. Prior Cycle 290/291 rejections remain rejected.

## Exact source provenance

The Git commit API independently returned tree `7486544a5f8bf37bac2eeff690cda994662064a0`. All seven changed source blobs were fetched at the frozen head and their local Git blob identities matched:

| Path | Git blob | SHA-256 | Bytes |
|---|---|---|---:|
| `.github/workflows/cycle292-exact-revision-dispatch.yml` | `9536557356c92d1d772f40a335add5d4ddc783f3` | `53d5c0d6c7cfd29d0a2a4bb8e4c93ca44b12c056211890afa8bad8c93d5474c5` | 7,855 |
| `scripts/cycle292_authority.py` | `8802be9bb489c2a6950b1cd6e0a82f1f1a3fbb70` | `310f3013722704e2938a6a924b427f440d2b9746234dd2ac66eb83d7bd2fa2b9` | 13,698 |
| `scripts/cycle292_finalize.py` | `7f56bbb0fd0fbd16621206f7a85cb1f40295d733` | `c7c790dc88582ef1d6531329ddb6fe373174bcf7f3432824ba81071a68e937fc` | 3,189 |
| `scripts/validate_cycle292_dispatcher.py` | `497b5200ccd3cbc2648b3a421ec145abd3be79cc` | `69756a98cff0f9a92076f3974ac613105205484558e5779bad05782a46d5c07f` | 7,171 |
| `tests/test_cycle292_typed_dispatcher.py` | `0216660ac0126308664f528e7547f7ce4a34bb10` | `e24381a34dea60810250aacc2e7281e114c7e73312f131a43cdb29faa7ea11df` | 14,723 |
| `validation/cycle292-dispatcher-attack-ledger.json` | `5983f261d32aebee40ed100cdebd5ca1ba9e221c` | `02c409bd269606a8b6744706fce4f25b763dca9e8b8389bed4aee0899d9cf589` | 517 |
| `validation/cycle292-dispatcher-attack-matrix.json` | `fdc2aa0cc244f8faf4feac2d61bdf8b59ef49479` | `73128ef717862bf1568e9f77ecf042a03ffd4d89258c7b385dcaec7de71809fe` | 3,743 |

PR metadata was still `open`, `draft`, `merged=false`, head/base unchanged at final read-back.

## Reproduction

- Published exact-byte unit suite: `12/12 PASS`.
- Published semantic validator: `PASS`.
- Python compile: `PASS`.
- Generic GitHub run `35671643891`: `53/53 PASS`, but raw checkout logs prove HEAD `6bbeefc03f181cb7f6a781e72b673a890a8b534e`, the PR synthetic merge. It is compatibility evidence only, not exact-head evidence.
- Independent adversarial matrix: `68` cases; `52` rejected, **16 false accepts**, `0` false rejects.
  - Retained Cycle 291 set: `38/44` rejected, **6 false accepts**.
  - New Cycle 292 module/finalization set: `14/24` rejected, **10 false accepts**.

Matrix driver SHA-256: `4ad15e63e5a28f4fc7367e0358203998dede075203768122cca200c375c33c4c` (13,798 bytes). Matrix result SHA-256: `94a17f9cdf3eb423fe4b67490ba673b40851006eda51dd9eeedf3d5c0ec49be9` (46,409 bytes).

## Findings

### F1 — Critical: authenticated modules are replaced by candidate-controlled modules after checkout

The workflow correctly invokes the reviewed default-branch authority module before candidate checkout and the dispatcher record is designed to bind the workflow, verifier, and finalizer bytes. However, after `git checkout --detach "$CANDIDATE_REVISION"`, later credential guards and the finalization step again invoke relative paths `scripts/cycle292_authority.py` and `scripts/cycle292_finalize.py`. Those paths now resolve from the candidate tree, not the authenticated default-branch tree.

`verify_candidate` requires a manifest and execution workflow in `required_files`, but it does not require the dispatcher authority module or finalizer path/identity in the candidate closure. A repository-authorized candidate can therefore substitute the post-checkout credential verifier or finalizer. The implementation's dispatcher-module binding does not survive the checkout boundary.

Falsification condition: preserve the authenticated dispatcher modules outside the candidate checkout (or invoke them by immutable object bytes), verify their copied bytes immediately before every use, and add a candidate that substitutes both relative module paths while proving rejection.

### F2 — High: parsed validator does not validate module behavior or exact module binding

`validate_modules` parses the two files but discards the AST. Security behavior is then approximated with token presence. The published direct tests cover several branches, but independent mutations still passed both validator and all published tests. Accepted mutations included:

- dispatcher expected workflow path substitution while retaining the old path in a comment;
- manifest/execution-workflow semantic comparison disabled;
- `safe_path` traversal guard disabled;
- authority failure swallowed to success;
- atomic `os.replace` omitted;
- arbitrary authority-module byte change;
- validator AST parsing or module iteration disabled.

Falsification condition: semantic AST assertions plus black-box mutation tests must bind exact module paths/bytes and reject each accepted mutation without depending on comments or unexecuted tokens.

### F3 — High: trusted provenance can be reassigned before verification

The validator and tests accepted workflow mutations that overwrite `DISPATCH_REPOSITORY`, `DISPATCH_REF`, `DISPATCH_WORKFLOW_SHA`, or the remote-main proof before constructing `DispatchContext`. A module mutation that reconstructs a trusted `DispatchContext` from local values was also accepted. Frozen dataclasses prevent later attribute mutation but do not protect the provenance acquisition step.

Falsification condition: capture event provenance in a non-overwritable input file/environment boundary, forbid assignments to trusted fields, and behavior-test adversarial reassignment before context construction.

### F4 — High: failure-evidence controls are not structurally complete

The independent matrix accepted forced `PRIOR_JOB_STATUS: success`, artifact-path substitution, non-atomic final writes, and a `verify()` mutation that accepts invalid finalization. The workflow does upload with `always()` and the current finalizer writes verdict/checksums before returning nonzero; those positive controls passed. But the validator does not semantically bind the status expression, artifact path, atomic replacement, checksum coverage, or verification behavior.

Falsification condition: typed finalization contract tests must cover prior-step failure after authority proofs exist, immutable artifact path, atomic replacement, complete checksum set, valid failure verdict with matching checksums, and post-finalization overwrite/bypass.

### F5 — Controls that did work

The candidate rejected lowercase-SHA weakening, mixed-case/short SHA, branch fetch, missing head equality, absent readiness/workflow calls, write permissions, concurrency cancellation, artifact omission, masked commands, credential reintroduction, integer/JSON boolean size confusion, candidate/readiness/authority identity mismatches, ancestry weakening, closure omission, checksum omission, finalizer early success, `check=False`, and print-instead-of-fail attacks. Exact primitive `bool` versus `int` behavior remained fail-closed.

## Operational gate

Operational dispatch remains independently **BLOCKED** regardless of the source verdict:

- PR #240 is unmerged and the default branch does not contain this dispatcher.
- Dispatcher authority for revision `8187a1dc0b28f96456b864a5c00adb826c3e3a3a` returned `404` at operations head `fe2491fe03befa99857cba4d92d0eed248ae7cec`.
- Branch-protection read returned `403 Resource not accessible by integration`; protection cannot be proven.
- No exact-head dispatch, authority/readiness publication, merge, or permissions mutation was attempted.

## Decision and next safe task

**REJECT** PR #240 for source trigger semantics. Keep it frozen as negative evidence. Create a fresh successor that preserves authenticated main-branch verifier/finalizer bytes across candidate checkout, requires those immutable identities in candidate closure, forbids trusted-provenance reassignment, and adds all 16 false-accept regressions. Re-run independent review on one new frozen head before any authority publication or operational dispatch.

Phase 1 remains `IN_PROGRESS`; source bodies remain `UNVERIFIED_0_OF_4`; Vishnu remains `NOT_GRANTED`; Mahesh remains `DIGITAL_ONLY`.
