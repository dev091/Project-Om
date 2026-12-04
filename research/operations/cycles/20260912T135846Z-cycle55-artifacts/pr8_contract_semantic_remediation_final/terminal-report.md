# Cycle 55 — PR #8 semantic remediation candidate

Actual specialist task `phase1-brahma-water-contract-3/ai_for_science::computational_scientist` ran as `/root/c55_pr8_contract_semantic_remediation` from `2026-09-12T14:01:18Z` through `2026-09-12T14:26:58Z`.

## Result

A separately versioned remediation was published as draft PR #12, stacked on rejected PR #8. The exact candidate is single commit `64884c229a1bbe46a81e64120507140c36a79b4c`, tree `05061df77b58dacc7f08677d186207210b9c4b11`, with PR #8 head `56a90f32a3c31e1f2178a5e3daa1f0e0f4e8f2a1` as its sole parent. PR #8 and its rejection remain unchanged. Intermediate PR #11 was self-rejected and closed as superseded because its two-commit ancestry did not satisfy this direct-parent invariant.

The candidate binds the loader to the canonical Project Om origin and immutable Cycle 54 operations authority, closes manifest/package/record/PNA schemas, recursively revalidates every nested contract object at consequential use, and fingerprints semantic, epistemic, authority and safety fields. Because external source-body bytes remain unauthenticated, `SOURCE_TRANSCRIPTION` now fails closed; current numerical values are explicitly `UNVERIFIED_SOURCE_VALUE`.

## Evidence

- Exact Cycle 54 reproduction before repair: 0/10 invalid cases rejected, 10/10 unsafe accepted; 2/2 controls accepted.
- Candidate conformance: prior 20/20 and new 10/10 invalid cases rejected; 2/2 controls accepted; zero observed unsafe accepts or false rejects.
- Focused tests: 10/10 PASS.
- Affected Brahma/PNA/water tests: 44/44 PASS.
- Full repository tests: 230/230 PASS.
- Water runtime and checked golden are byte-identical at SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.
- GitHub readback: PR #12 is open, draft, unmerged and mergeable with one commit; all six candidate blobs match the exact tested tree. No workflow runs exist for the head, so no CI success is claimed.

One explicit control harness invocation failed because `code_revision` was omitted from the engine constructor. Its log is preserved; after diagnosis, the single allowed retry supplied the authenticated receipt revision and accepted 2/2 controls. No acceptance test was repeatedly rerun unchanged.

## Limits and next dependency

This is a bounded software candidate, not scientific or physical capability certification. External source bodies, isotope/sample identity, minimum electricity, upstream energy and solver capability remain unresolved. Phase 1 remains `IN_PROGRESS`; Vishnu/freeze remains `REJECTED`; Mahesh remains `DIGITAL_ONLY`.

An independent `safety_ethics_governance::skeptic_red_team` review must challenge exact head `64884c229a1bbe46a81e64120507140c36a79b4c`. Metrology replay remains blocked until that review succeeds.
