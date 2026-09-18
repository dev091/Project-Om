# Cycle 198 — PR #126 repository verifier receipt/runtime rejection

- Cycle ID: `20260918T161810Z-cycle198`
- Source main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Prior rejected checkpoint: `0ed4f2689649ddd47200f43bddb8fa8423e9afc6`
- Candidate: Draft PR #126, `42ae406bb23c7656b8e840506802e67de128053a`
- Candidate tree: `6c8100549d2f42d1e2fef0134a5d90423748efb0`
- Candidate parent: exact main, one parent
- Overall verdict: `REJECT_BOUNDED_RECEIPT_AND_RUNTIME_PROVENANCE`
- Authority: `NON_AUTHENTICATING`

## Ownership and lifecycle

The lead assistant confirmed that `om-research-operations` remained at
`0ed4f2689649ddd47200f43bddb8fa8423e9afc6` before this one-writer checkpoint.
No newer successor candidate was present at cycle start. Product work was owned
exclusively by the Computational Scientist on a fresh main-based branch. The
Safety and Metrology reviews began only after the exact PR #126 head and its
dedicated run were immutable. No reviewer wrote source, PR, or operations state.

Actual task-scoped agents:

1. `scientific_computing::computational_scientist`, runtime
   `/root/cycle198_contract_recovery_impl`, P1-I09,
   `2026-09-18T15:55:57Z`–`2026-09-18T16:11:02Z`.
2. `safety_ethics_governance::skeptic_red_team`, runtime
   `/root/cycle198_contract_safety`, P1-I10. Its first attempt ended in a
   platform moderation error; one diagnosed read-only retry completed. No
   additional retry was used.
3. `metrology_verification::reproducibility_reviewer`, runtime
   `/root/cycle198_contract_metrology`, P1-I11, completed
   `2026-09-18T16:18:10Z`.

## Candidate and retained failures

PR #126 is a fresh successor, not a rewrite of PR #124 or PR #122. It adds 11
files (`+716/-0`) and changes no existing main blob. It provides a closed-schema
repository-backed verifier, six canonical manifests, exact object/parent/tree
and recursive-manifest checks, verifier/workflow identity checks, a deterministic
receipt, and regressions for Cycle 197's nonexistent all-zero object and replaced
always-pass-verifier cases. Its declared decision remains
`REJECT_PENDING_INDEPENDENT_REVIEW / NON_AUTHENTICATING`.

Failures retained:

- The initial local focused run was `7/8`; an `ls-tree -l` padding parser error
  was corrected before publication.
- PR #125 run `35366448752`, job `105669963139`, failed at a redundant
  unauthenticated private fetch. That head was not rewritten or rerun. PR #126
  was the single diagnosed fresh retry.

## Exact execution evidence

Dedicated run `35366684144`, job `105670750657`, checked out exact head
`42ae406bb23c7656b8e840506802e67de128053a` with depth zero. The runner window
was `2026-09-18T16:09:15.6309065Z`–`2026-09-18T16:09:24.7509710Z`.

- Focused attack regressions: `8/8 ×2`, seeds `23` and `424242`, no skips.
- Repository verifier: `PASS_NON_AUTHENTICATING ×2`, seeds `17` and `8675309`.
- Receipts: byte-identical, 3,200 bytes, SHA-256
  `4c832798e166b2c3609788a0b0d9bd6cf38f42aab2c73ff45c0277e17da2e0f6`.
- Exact-input archive: 522,240 bytes, SHA-256
  `37ea899cee934130cadd2074cef94daa99b2a73e4dad128ad3f4ac7d209193d8`.
- Artifact `10556349686`: 97,765-byte ZIP; GitHub digest and independent rehash
  matched SHA-256
  `b32bfbcb44bc5b093d435d2eb0c87a2e265cba2863b6ac1f8780d3e1641027b7`.
- Verifier blob: `7eb6460400d9d1b4b4610e3f20a583efd3afb01d`, 15,184 bytes.
- Workflow blob: `9c239ae0f124a1a1351da5df13722a167e45c6c6`, 3,301 bytes.
- Reconstructed non-truncated manifest entry counts:
  `67/101/638/638/640/643` for main, PR #3, PR #105, PR #106, PR #107,
  and PR #122.

Repository gate run `35366684275`, job `105670753433`, passed `49/49`. It ran
on synthetic merge `be19200d…`, whose tree was byte-identical to the exact
candidate tree. This supports source-tree compatibility, not exact-commit or
scientific acceptance.

## Independent reviews

Safety returned `PASS_BOUNDED_DOCUMENTED_ATTACK_REPLAY` only. The all-zero
object case now fails at repository object resolution, and replacing the trusted
verifier with trivial exit-zero bytes fails with `WORKTREE_MISMATCH`. Safety
also independently matched the manifests, artifact, verifier/workflow blobs,
receipts, and unchanged focused replay. This pass does not grant integration or
merge acceptance.

Metrology returned `REJECT_BOUNDED_RECEIPT_AND_RUNTIME_PROVENANCE`. Positive
replay independently matched the exact candidate, all six manifests, eleven
addition identities, both receipts, artifact, archive, and ten one-field
fail-closed mutations.

The blocking counterexample set arbitrary `GITHUB_REPOSITORY`, `GITHUB_RUN_ID`,
`GITHUB_RUN_ATTEMPT`, `GITHUB_WORKFLOW_REF`, and `GITHUB_SHA` environment values,
including a false repository/workflow/run and an all-zero SHA. The verifier
copied those values into `run_provenance` without resolving or validating them
and still returned a successful non-authenticating receipt. The real CI receipt
is evidence of the observed run, but the contract permits a self-consistent
false provenance receipt.

The runtime binding also regresses the already reviewed PR #122 boundary: it
records the executable bytes, version, and platform but omits loaded shared
objects, pure-Python module/loader/source identities, the trusted CPython source
archive, and pre/post runtime comparison. Duplicate runs therefore demonstrate
same-host repeatability, not independent runtime equivalence.

Safety additionally retained that the receipt's `github_sha` is the synthetic
merge while the exact candidate is separately bound, the artifact is
non-authoritative, and complete nested-schema closure was not proved.

## Gate state and next remediation

PR #126 is reproducible for its frozen packet but rejected overall. It is not
merge-ready or integration-accepted. It does not authenticate publisher source
bodies or certify scientific or institutional capability.

- Publisher-authenticated source bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`
- `main`, PR #122, PR #124, and PR #126 remain unmodified by review.

Next ready task: create a fresh main-based successor that either validates the
GitHub repository/run/workflow/event-SHA claims against immutable external run
evidence or excludes them from the authoritative receipt, and restores the
complete PR #122 executed-runtime closure with trusted archive binding and
pre/post comparison. Add the forged-environment replay as a regression, publish
a new immutable head, then obtain fresh independent Safety and Metrology review.
