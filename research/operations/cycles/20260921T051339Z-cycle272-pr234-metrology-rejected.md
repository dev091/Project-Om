# Cycle 272 — PR #234 independent metrology rejection

- Cycle ID: `20260921T050427Z-cycle272-pr234-metrology`
- Task: `P1-W01`
- Actual team/role: `metrology_verification::reproducibility_reviewer`
- Runtime identity: `/root/cycle272_pr234_metrology_review`
- Started: `2026-09-21T05:04:27Z`
- Closed: `2026-09-21T05:13:39Z`
- State: **COMPLETED / REJECTED / FAILED_CLOSED**

## Frozen target

- Draft PR: [#234](https://github.com/dev091/Project-Om/pull/234)
- Base: PR #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- Exact head/tree: `e319d4dec2c4b44d90aadf06c0b8f1b165055f4c` / `93f4d405def57911e67156bc29db4a5d3c556ba8`
- Exact CI: [run 35560590290](https://github.com/dev091/Project-Om/actions/runs/35560590290), job `106212598051`
- Exact artifact: `10621384267`, 44,488 bytes, 41 files, SHA-256 `b36f4040b981613b2f55c512fa3cf64887697e44ac287912132a650184961f4e`
- Receipt verification identity: `30c898eb40414b2669722ec30c0f87aee3514f0407244df0cd3d89081e08fcac`

## Independent reproduction

- Focused: `27/27` PASS, zero skips
- Full: `161/161` PASS, three authenticated-remote-only skips
- Confirmation full: `161/161` PASS, the same three skips
- Artifact ZIP integrity: PASS
- Outer checksums: `40/40`
- Protected inner checksums: `15/15`
- Exact receipt old → claim → receipt lineage: verified
- Immutable anchor binding: verified
- Exact source, receipt and anchor checkouts: clean before and after
- Validation matrix: `22/23`; false accepts `1`; false rejects `0`

Independent review:
- Commit: `5278da21a70560a5e050f1c44a5ec4c050e01f68`
- Path: `research/operations/reviews/cycle272-p1-w01-metrology/review.md`
- Review blob: `7c990d90e4686daa706b6a707e1c35b389c1cf7b`
- Matrix blob: `d8d8c5457824133c90704b04c8ed4584e471ee5d`

## Exact blocker

A semantic evidence fixture containing JSON `true` in integer-only `ledger_sequence` was accepted. Python treats `bool` as a subclass of `int`, and `src/council/operations_receipt.py::_semantic_record` uses `isinstance(value, int)` without excluding booleans for integer schema fields.

This violates the exact field/type contract. The one false accept is consequential; green tests, a genuine receipt chain and a correct anchor cannot override the independent acceptance rule requiring zero false accepts.

## Disposition and next ready task

PR #234 remains frozen, draft and unmerged. Its implementation artifact, receipt and anchor remain valid execution evidence but are not accepted.

Create a fresh PR2-based successor with exact primitive type checks for every semantic schema field, including explicit `bool` rejection wherever an integer is required. Add integer/boolean regression coverage. Use a fresh repository-issued allocation, nonce, claim, receipt and anchor before a new independent exact-head review. Never reuse the consumed Cycle 271 nonce and never relabel this REJECT.

Cycle 265 source/run trust acceptance remains unchanged. P1-W01 and Phase 1 remain **IN_PROGRESS**. Source bodies remain `0/4`; Vishnu `NOT_GRANTED`; Mahesh `DIGITAL_ONLY`.
