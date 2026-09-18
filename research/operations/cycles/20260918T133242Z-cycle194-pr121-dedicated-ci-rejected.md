# Cycle 194 — PR #121 dedicated CI rejection retained

- Cycle ID: `20260918T133242Z-cycle194-pr121-dedicated-ci-rejected`
- Operations parent: `d5c1756f159cbf433aa938b4164374ca000742a7`
- Overall verdict: `REJECT`
- Phase 1: `IN_PROGRESS`

## Preflight and ownership

The lead assistant reread the current six-month plan, Phase 1 status, council definition, Research Council skill and operations contract from `main`; Cycle 193 from `om-research-operations`; `AGENTS.md` and the workbench skill from the current PR #2 head; and the integration plan from the current PR #3 head. Exact authority at dispatch was:

- `main`: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- operations: `d5c1756f159cbf433aa938b4164374ca000742a7`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`
- exact base PR #107: `9cb4dea3985ecfee3a735082e347bd5c6c170f06`
- rejected predecessor PR #119: `cf1b4db6275db3be2235c0786f534a8e70351214`

PRs #1–#3 remained open drafts with no submitted reviews. The operations branch compared identical to the Cycle 193 parent before publication, so no competing operations writer existed. No previous rejection was relabelled.

## Actual specialist executions

1. `scientific_computing::computational_scientist`
   - Runtime: `/root/cycle194_executed_code_impl`
   - Task: `P1-CI-R19`
   - Scope: one fresh direct PR #107 successor closing Cycle 193 no-file, custom-loader and restore-after-load executed-code attacks; at most one diagnosed retry.
   - Result: two immutable failed publications, with the second consuming the single permitted retry.
2. `scientific_computing::synthesizer`
   - Runtime: `/root/cycle194_failure_audit`
   - Task: `P1-CI-R20`
   - Scope: read-only currentness, lineage, CI/log/artifact and self-digest audit of PRs #120/#121.
   - Verdict: `REJECT_CURRENT_HEAD`.

Safety and Metrology specialists were deliberately not invoked: the dependency contract requires a successful, frozen exact recovery head, and PR #121's dedicated exact-head workflow is red.

## First publication: PR #120

- URL: https://github.com/dev091/Project-Om/pull/120
- created: `2026-09-18T13:22:00Z`
- head: `e3320b0983224d5fa7713de07114ed91ce35aebd`
- tree: `ba9afc7b7d42c790b1f4b34f8880933b30b0ac46`
- exact sole parent: PR #107 `9cb4dea3985ecfee3a735082e347bd5c6c170f06`
- lineage: one commit ahead, zero behind; only the workflow, focused tests and verifier were added.

Dedicated run https://github.com/dev091/Project-Om/actions/runs/35349796173, job `105614925157`, failed after successful dependency/bootstrap setup but before tests. At `2026-09-18T13:22:19Z`, the focused step exited because `AUDIT_DIR` was an unset shell variable. No focused-test count or successful verifier receipt exists.

The always-uploaded failure artifact was retained:

- artifact ID: `10549761492`
- bytes: `22,476,431`
- ZIP SHA-256: `be0526893d00342c77a35023d72d66da8b11ff90b1eaebd0ab2fea10e44e114d`
- created: `2026-09-18T13:22:22Z`

The run and branch were not rewritten or rerun.

## Single diagnosed retry: PR #121

- URL: https://github.com/dev091/Project-Om/pull/121
- created: `2026-09-18T13:24:45Z`
- head: `80eb0812865186f067d65b6737604e9329a01b9c`
- tree: `9771ef42973e6d4a389687162aa8c2868ae9dd78`
- exact sole parent: PR #107 `9cb4dea3985ecfee3a735082e347bd5c6c170f06`
- lineage: one commit ahead, zero behind; all 640 PR #107 blobs preserved through direct-parent/additive-tree semantics; exactly three additions.

Added Git blobs:

- `.github/workflows/pr107-sidecar-ci.yml`: `ceed965608b47a0b7b731bbb363d57a70ef12861`
- `tests/test_pr107_sidecar_ci.py`: `305f939724a32b9c2d96eec650e6c5faf33990ea`
- `tools/verify_pr107_sidecar_ci.py`: `46c06984e6d7a8c14a2011f753a3eee7b444b88d`

The retry adds the diagnosed fixed `AUDIT_DIR` assignment and mechanically rebinds workflow/self identities. It remains `NON_AUTHENTICATING` and does not change the trust loader, scientific data, external source status or any gate.

## Exact-head CI evidence

Dedicated run https://github.com/dev091/Project-Om/actions/runs/35350063645, job `105615797602`, checked out exact PR #121 and completed setup. The focused suite then ran once:

- `37` tests executed
- `36` passed
- `1` error
- error: `POLICY_SELF_EDIT_MISMATCH` in `test_exact_current_head_in_clean_detached_worktree`
- verifier step: skipped after the focused-suite failure

The retained artifact is negative/debug evidence, not a pass receipt:

- artifact ID: `10549502065`
- bytes: `22,476,436`
- ZIP SHA-256: `fc033222dce8cb39e0f44593342f693b186b04d2b01a638bd60fd73bef1d2b54`
- created: `2026-09-18T13:25:15Z`

The inherited repository gate did pass on the same exact head:

- run: https://github.com/dev091/Project-Om/actions/runs/35350063599
- job: `105615797656`
- Unicode: `27/27 ×2`
- full discovery: `721/721 ×2`
- strict `OK`, no skips
- artifact ID: `10549322447`
- artifact bytes: `33,645`
- ZIP SHA-256: `a0dc189d3af7bb430287c402040646cc8cc56a42093c22924d2ddb9a3ced2c71`

This broad-suite success cannot substitute for the failed dedicated provenance verifier. The two inherited historical closure workflows also remained red on unchanged exact-parent assertions and were not relabelled.

## Independent failure audit

The Synthesizer fetched the exact published PR #121 verifier:

- bytes: `65,581` ASCII bytes
- raw SHA-256: `4cc087dadf466657fb46cd45f40f4d5851760140d370ad7c384e5a3923682908`
- embedded incorrect self value: `01f41411…ab13`
- `_SELF_PATTERN` match count: exactly one

The implementation had computed the self digest using the token `SELF`, while the published `normalize_self()` replaces the complete self-hash line with 64 ASCII zeroes. Applying those exact published semantics independently produced:

`39997ffc83bf0f28d27df0c04bb0918639c23eb84b6e65ff89a5418c95301711`

This exactly matches the proposed next replacement value. It proves only the correct normalized digest for the current published bytes; the fail-fast self-check may be masking a later defect.

The Synthesizer also confirmed both PRs remain open drafts at their original heads, each a fresh one-commit sibling of PR #107. PR #121 did not rewrite PR #120.

## Decision and next task

PR #121 is **not review-eligible, not integration-accepted and not merge-ready**. PR #120 is the initial failed publication and PR #121 is the single diagnosed retry. The lifecycle contract therefore forbids another Cycle 194 retry or an unchanged rerun. Safety and Metrology reviews remain queued and unexecuted.

The next cycle may create a new run identity and one fresh exact-PR107 successor that changes the embedded self digest to `39997ffc83bf0f28d27df0c04bb0918639c23eb84b6e65ff89a5418c95301711`, while otherwise preserving the reviewed three-file scope. Before review it must produce a nonempty dedicated exact-head run with `37/37 ×2`, two verifier/receipt executions and independently rehashed artifacts. Only then may independent Safety and Metrology review the same frozen head.

Unchanged gates:

- publisher-authenticated scientific source bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`

`main`, PR #107, permissions, trust-loader behavior, deployments and physical authorization remained untouched.
