# Cycle 269 — PR #232 workbench recovery candidate

## Scope and provenance

- Task: `P1-W01-recovery-3`
- Actual specialist runtime: `/root/cycle269_pr2_workbench_recovery` (`ai_for_science::computational_scientist`)
- PR2 base: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`, tree `86fb08597d4aa22a8e6852ae58d944cfcb9dc46a`
- PR: [#232](https://github.com/dev091/Project-Om/pull/232)
- Frozen recovery head: `9aa41177129234716d0b46de34db45c3501ced7d`, tree `aa3c69a66e1de4d0dc86fcf2bc6bfdb3a3ec80a2`
- Cycle 267 rejection and both Cycle 268 failures remain preserved and are not relabeled.

## Bounded implementation

The candidate retains repository-derived fixed allocation, verifier-minted repository authority, complete direct-import dependency closure, protected-reference isolation, bounded execution, per-case non-regression and one-percent semantics, exact callable/config/runtime identities, external cache isolation, immutable checksums, and failure retention. It adds a canonical operations authority → pointer → readiness chain tied to the exact source head/tree, sibling source/operations Actions checkouts, a clean-source production proof, and an atomic non-forced single-writer ledger claim. Every logged shell block uses `set -euo pipefail`; an intentional missing unittest proves a failed command remains nonzero through `tee`.

## Attempts and evidence

Initial [run 35552375609](https://github.com/dev091/Project-Om/actions/runs/35552375609), job `106189369588`, passed focused `19/19 ×2` but full `152/153`. The sole failure was a local temporary fixture inheriting runner `GITHUB_WORKSPACE`; production and artifact upload were skipped. That failure is retained at `research/operations/executions/cycle269-p1-w01-recovery-3-initial-failure.json`.

The single diagnosed recovery cleared `GITHUB_WORKSPACE` only for that local fixture; the production sibling guard and workflow bytes stayed unchanged. Local exact-checkout evidence was focused `19/19 ×2`, full `153/153`, clean source.

Recovery [run 35552590699](https://github.com/dev091/Project-Om/actions/runs/35552590699), job `106189973981`:

- exact source head/tree and reserved operations head read back;
- source and operations were sibling directories under the Actions workspace;
- pipefail regression returned status `1` through `tee`;
- focused `19/19 ×2`, full `153/153` PASS;
- protected CLI package verified, selected development-only `heun-8`, 15 package files;
- source and operations status captures were empty before and after;
- atomic ledger claim fast-forwarded operations `45a578e…` → `6e2ecb7…`;
- artifact `10618414658`, `cycle269-exact-head-workbench-evidence`, 31,201 bytes, SHA-256 `5d987869ac7822be35cd867f09d41fef66383c96b076803b757accad2138acb0`;
- archive 31 files, outer checksums `30/30`, protected checksum entries `15/15`.

## Gate status

This is a frozen, reviewable **candidate**, not an acceptance, merge, promotion, scientific certification, or institutional capability claim. Synthetic improvement remains development-only. Independent P1-W01 challenge/replay has not started and remains required. Phase 1 remains `IN_PROGRESS`.
