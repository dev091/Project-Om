# Cycle 270 — PR #233 receipt canonicality failure

- Cycle ID: `20260921T030420Z-cycle270-pr233`
- Task: `P1-W01-recovery-4`
- Runtime role: `ai_for_science::computational_scientist`
- Runtime identity: `/root/cycle270_pr2_workbench_recovery`
- Started: `2026-09-21T03:04:20Z`
- Closed: `2026-09-21T03:23:37Z`
- State: **FAILED_CLOSED / NOT REVIEW_READY**
- Source branch: `feat/cycle270-pr2-workbench-authenticated-control-plane`
- PR: #233
- Frozen recovery head: `6786782da80510f3e247ac619c3a033345ef1b47`
- Frozen recovery tree: `ba74cae25dbd1062976565aabb4fbd39bae0fc96`
- Base: PR #2 head `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`

## Scope and retained history

This candidate was built directly on the exact PR #2 head. It retains the Cycle 266/267/269 negative evidence and does not relabel PR #230, #231, or #232. It adds strict canonical-origin checks, authenticated remote branch fetch, exact ancestry, repository-issued nonce/run identity, fresh validation allocation, a non-forced single-writer ledger claim, and a proposed remote receipt verifier.

## Initial attempt (retained failure)

- Run: [35557128195](https://github.com/dev091/Project-Om/actions/runs/35557128195)
- Job: `106202818293`
- Head: `dd9924e4b1330caea2d000a89ef2f1996c164e69`
- Artifact: `10620371921`, 4,683 bytes, SHA-256 `50507558a17a8867ffdee190a8c4b42a285acab8b355cccf97caef5d7e2f2c26`
- Failure: repository authority required-artifact set was broadened beyond its exact contract; no-remote regression surfaced an uncaught `git config` exit.
- Ledger claim was not attempted.

The one allowed diagnosed recovery restored the exact artifact contract, made absent-origin rejection explicit, refreshed manifest identities, issued a fresh nonce, and published a new exact readiness chain.

## Recovery evidence

- Run: [35557331669](https://github.com/dev091/Project-Om/actions/runs/35557331669)
- Job: `106203405410`
- Artifact: `10620857922`, 36,500 bytes, 33 files
- Artifact SHA-256: `049bef07c8b867b294066277c28edbe1dba3ca0641241630e72b7920b75a0c16`
- ZIP integrity: PASS
- Focused regressions: `25/25` PASS twice
- Full repository gate: `159/159` PASS, with three remote-attested production fixture tests explicitly skipped in unit context
- Protected production package: PASS; inner checksum index `15/15` independently verified
- Source/operations pre-status captures: clean
- Issued nonce: `a538b830431d8b9f03a666d3ef56b26d109328749e12cb8f54bc02fc1c227385`
- Repository-issued run ID: `cycle270-a538b830431d8b9f03a666d3`
- Reserved operations head: `f6557fa6099610e30e49ab2231bb3bdc12ae9e4f`
- Actual non-forced ledger claim: `3634fc728599c06991159e7850633373f7f88d64`
- New ledger head: `517da5970999d4cd4d3b720512b24d8317e6d7f03ec78d1c4353b1fddd386601`

## Exact failure and disposition

The ledger claim was genuinely pushed and remotely re-fetched, but receipt creation rejected the pretty-printed evidence-side `operations-authority.json` because the receipt helper incorrectly required evidence output records to use the repository-record canonical compact serialization. The canonicality rule is correct for repository authority/readiness/pointer/receipt bytes, but over-scoped for locally generated evidence JSON.

The receipt was therefore never created or pushed. The immutable external receipt/anchor is absent. The issued nonce is consumed by the actual ledger claim and **must never be reused**. No independent P1-W01 review may start against this incomplete candidate.

## Next remediation

Create a fresh PR2-based successor with a fresh allocation and nonce. Separate repository-record canonical parsing from semantic evidence-record parsing; retain exact field/schema validation and cross-hashes for evidence, while continuing to require canonical bytes for authority, pointer, readiness and receipt. Reproduce this failure plus missing/substituted/local-only receipt, no-remote, replay and sibling-claim attacks. Publish a new readiness chain and perform at most one bounded attempt/recovery.

Cycle 265 source/run trust acceptance remains unchanged. Phase 1 remains **IN_PROGRESS**. Source bodies remain `0/4` verified; Vishnu `NOT_GRANTED`; Mahesh `DIGITAL_ONLY`.
