# Cycle 52 — independent PR #6 Brahma contract challenge

## Disposition

**REJECT** for the bounded contract-review gate at immutable PR #6 head
`6fbd59cd6efc23651d0a0cd72979ab23515dab1d` (tree
`aaa48d83dff6fc59c59565c295b1f6abb8fcf3d8`). The candidate closes the four
exact Cycle 51 constructor failures and its checked tests remain green, but a
fresh semantic matrix found **16/20 unsafe attack acceptances**. The independent
Metrology replay must remain dependency-blocked until a separately versioned
remediation head is published and challenged.

Task
`phase1-brahma-water-contract-1-review/ai_for_science::skeptic_red_team`
ran as actual specialist runtime `/root/c52_pr6_contract_skeptic` from
`2026-09-12T11:51:41Z` through `2026-09-12T12:01:49.608Z`. This was read-only review:
no repository ref, PR, source, test, operations record, deployment, external
message, credential, permission, billing setting, paid API, or physical system
was modified. Only the local artifacts in this directory were created.

## Authentication and scope

- GitHub readback confirms PR #6 is open, draft, unmerged, mergeable, one commit
  ahead and zero behind exact PR #3 base
  `d2800e79b6cea92058e587e860553d44f3442fcf`.
- All **7/7** changed paths were fetched at the immutable target; their Git blob
  IDs match the local snapshot.
- The local reconstructed checkout has the exact published tree
  `aaa48d83dff6fc59c59565c295b1f6abb8fcf3d8` and no tracked diff. Its local
  commit object differs because the connector-backed history was reconstructed;
  therefore test claims are exact-tree/byte claims, not a claim that local
  `git rev-parse HEAD` equalled the remote commit SHA.
- Governing `AGENTS.md`, workbench skill and PR #3 integration plan were read
  from the actual candidate tree. Cycle 51 readiness and implementation
  artifacts were independently inspected.

## Exact execution evidence

- Compilation: **PASS**.
- Candidate-focused tests: **5/5 PASS**.
- Affected Brahma/PNA/water tests: **39/39 PASS**.
- Full repository suite: **225/225 PASS** in 4.808 s.
- Cycle 51 attacks: **4/4 rejected**.
- New semantic attacks: **0/16 rejected; 16/16 accepted**.
- Positive controls: **3/3 accepted**.
- Water golden remains byte-identical at SHA-256
  `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.

The missing `/usr/bin/time` wrapper and an initial zero-test discovery command
are retained in `command-failures.log`; both were diagnosed and corrected.
Neither is represented as a candidate test pass or hidden failure.

## Critical findings

1. **Receipt issuance and immutability are bypassable.**
   `EvidencePackageReceipt._issue(...)` is caller-accessible, and
   `object.__setattr__` can mutate an issued receipt to `DEMONSTRATED`.
   `SafeWaterBlueprint` then inherits that state without recalculating or
   rejecting it. The PNA module's `_issue_report(...)` can likewise mint a
   type-valid caller report with fabricated PASS receipts.
2. **Repository authority is not bound at the adapter boundary.**
   `validate_evidence_package` hashes caller-provided local bytes and accepts
   any nonzero 40-hex source revision. It does not load an immutable repository
   package manifest, authenticate that revision/path/blob, or prove the package
   contains the named claim/source/assumption/contradiction records. Arbitrary
   unverified package bytes therefore earned a `FRONTIER` receipt.
3. **Code and provenance binding are incomplete.**
   The engine accepts a code revision different from the receipt source revision.
   A blueprint accepts any nonzero 64-hex provenance fingerprint and does not
   recompute it from graph/pathway/ledger bytes.
4. **Eight-scale evidence linkage is structural, not authenticated.**
   A correctly ordered eight-node chain with unrelated claim/source/assumption/
   contradiction IDs and an unrelated receipt digest is accepted. Any
   `APPLICABLE` node automatically becomes `FRONTIER`, including an invented
   solved quantum-model node, without checking those links against the receipt.
5. **Resource semantics fail open.**
   The ledger accepts nonsensical units and stoichiometry, duplicate quantity
   kinds, and source-transcription IDs absent from the receipt. The closed water
   contract does not enforce required kind cardinality, dimensions, exact
   one-mole values, H2/O2 ratio, mass closure, enthalpy sign, heat sign, or
   residual tolerance. Positive formation enthalpy and arbitrarily large
   residual records were accepted.
6. **Blueprint invariants are incomplete.**
   `missing_knowledge=("none",)` is accepted; only the first pathway ledger is
   compared with the blueprint ledger; string-valued required inputs/blockers
   pass; and integer zero passes boolean physical-execution checks.

These are bounded software trust failures, not evidence of scientific or
physical capability. Isotope/sample identity and solver capability remain
unresolved; minimum electricity and upstream resources remain unknown. Vishnu/
freeze remains `REJECTED`, Mahesh remains `DIGITAL_ONLY`, and Phase 1 remains
`IN_PROGRESS`.

## Required remediation and next dependency

Publish a new isolated candidate that removes caller-accessible receipt/report
issuers from the authority boundary, verifies receipt integrity at every use,
loads a repository-backed package manifest with exact revision/path/blob/bytes
and record identities, binds code revision and recomputable blueprint bytes,
checks every node/pathway/quantity against that receipt, and enforces the closed
water dimensional/stoichiometric/sign/cardinality invariants. Reproduce all
20 attacks plus positive controls. Only after a fresh independent skeptic pass
may the queued Metrology reviewer double-replay that exact new head.
