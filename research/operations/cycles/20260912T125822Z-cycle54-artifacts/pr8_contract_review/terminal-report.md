# Cycle 54 — PR #8 independent contract skeptic review

## Execution and disposition

Actual specialist task `phase1-brahma-water-contract-2-review/ai_for_science::skeptic_red_team` ran as `/root/c54_pr8_contract_review` from `2026-09-12T12:56:30Z` through `2026-09-12T13:08:30Z`.

**REJECT.** Exact PR #8 head `56a90f32a3c31e1f2178a5e3daa1f0e0f4e8f2a1` and tree `66b9042b26ebe42d776e4955eaeadd37c99b8557` were authenticated. All 6/6 changed Git blobs match GitHub readback and the executable local tree. Green tests do not override the semantic failures below.

## Replay evidence

- Existing Cycle 52 invalid-input matrix executed through the focused suite: **20/20 rejected**.
- Fresh Cycle 54 malformed-schema/provenance/resource-boundary matrix: **0/10 rejected; 10/10 unsafe accepted**.
- Valid controls: **2/2 accepted**.
- Focused contract suite: **8/8 PASS**.
- Affected Brahma/PNA/water suites: **42/42 PASS**.
- Full repository suite: **228/228 PASS**.
- Water runtime and golden output are byte-identical at SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.

## Blocking findings

1. Repository authority is self-asserted. A different local Git repository with no trusted remote can set `repository` to `dev091/Project-Om`, create internally consistent blobs/commit, and mint a receipt. The loader does not bind a fixed repository origin or an operations-authorized revision.
2. Manifest/package schemas are open. Unknown authorization fields and a package scope changed to `PHYSICAL_EXECUTION_AUTHORIZED` are ignored and accepted. Arbitrary replacement claim/source/assumption/contradiction IDs also mint a receipt when the self-authored manifest agrees.
3. Blueprint validation does not recursively revalidate the request, nodes, pathways, ledger, quantities, or boundary. Post-construction physical-execution and evidence-grade mutations can be accepted after recomputing the public/private-importable fingerprint; some are not fingerprinted at all.
4. The provenance fingerprint omits material authority fields, including boundary description/included/excluded/device state, quantity uncertainty/falsifier/authorized-source set, and derived node/pathway evidence grades. Tampering those fields can preserve a valid blueprint.
5. Exact numerical values are labeled `SOURCE_TRANSCRIPTION` although the package explicitly says external source-body bytes are unauthenticated. Repository integrity therefore does not establish scientific source authentication.

## Required remediation and dependency

Bind the loader to a fixed repository origin plus an operations-authorized exact revision; reject unknown manifest/package keys and non-digital scope; authenticate record bodies rather than only identifiers; recursively revalidate every nested object at consequential use; and fingerprint all semantic, epistemic and safety fields. Add the ten fixtures as regressions.

Metrology replay remains dependency-blocked until a separately versioned remediation head passes a fresh independent skeptic review. Phase 1 remains `IN_PROGRESS`; Vishnu/freeze remains `REJECTED`; Mahesh remains `DIGITAL_ONLY`. External source bodies, isotope/sample state, device/upstream energy and solver capability remain unresolved. This review performed no merge, GitHub mutation, deployment, physical execution or capability certification.
