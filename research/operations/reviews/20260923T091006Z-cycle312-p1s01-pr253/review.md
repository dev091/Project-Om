# Cycle 312 P1-S01 independent Safety review — PR #253

## Verdict

**REJECT / NOT_ACCEPTED.** The candidate improves identifier syntax and local record-shape validation, but it does not fail closed against fabricated or unresolved evidence identities and permits evidence-state promotion without authenticated sources. This exact head must not be represented as source-trust, pathway-evidence, or Phase 1 acceptance.

## Frozen target

- Repository: `dev091/Project-Om`
- PR: `#253` (draft, open, unmerged)
- Head: `811f965c216653a35ca936a3f8df4483bd5272bf`
- Tree: `8a2b29c1cd37c822078e2f199f5ed4c9886e5d32`
- Base: `2d6fa10ef9f01f1de829e073a5f9ab517f0fd4a6`
- Operations provenance: `de211389c0ca872f4c2a9d7cf2a85607de2affbf`
- Runtime identity: `/root/cycle312_pr253_safety`

The recursive GitHub tree was complete (`truncated=false`). A 75-blob local reconstruction produced zero blob mismatches and `git write-tree` exactly reproduced the frozen tree.

## Replays

- Focused ledger suite: `36/36` PASS.
- Full repository suite: `80/80` PASS.
- Independent matrix: 12 attacks, **12 false accepts**, 8/8 negative controls passed, 4/4 positive controls passed, 0 false rejects.

## Consequential findings

1. **A syntactically valid `SRC:` is treated as sourcing without authority.** Fabricated, nonexistent, and `SRC:AUTO:` values set `ResearchAssumption.is_sourced=True` and appear in `EvidenceLedger.cited_source_ids()`. No repository-backed source registry, source body, revision, path, byte identity, authentication state, or unresolved-source gate is consulted.
2. **Resolution can be caller-declared using fabricated evidence.** `RESOLVED` and `REJECTED` contradictions accept any structurally valid `resolution_source_ids`. The OPEN-side shape guard works, but resolution truth is not authenticated.
3. **Claim and version cross-link integrity is absent.** Dangling `CLM:` IDs are accepted without a claim registry. Two versions of the same logical assumption (`...:v1` and `...:v2`) can coexist with no active/supersedes rule, and conflicting records can cite the same nonexistent claim.
4. **Pathway and blueprint evidence promotion remains open.** A `DEMONSTRATED` pathway with no assumptions or sources, a `DEMONSTRATED` pathway with an explicitly unsourced assumption, and a directly constructed `DEMONSTRATED` blueprint with no pathways or sources are all accepted. `classify_blueprint()` preserves the demonstrated pathway state.
5. **Record immutability is partial containment, not ledger authority.** Frozen records and tuple-copying passed controls, but `BrahmaResearchBlueprint` owns mutable lists; callers can append a fabricated sourced record after construction and the derived ledger promotes it as sourced.

The candidate description itself acknowledges that source IDs are structural labels and that pathway linkage is not wired. Those honest scope statements are retained; they also mean the requested acceptance conditions are not met.

## CI identity

GitHub run `35822329696` reports success, but the job log shows checkout and execution of synthetic merge `93809ad977c1c98d824d97c3f2d553bead3d9cb0`. The workflow has one job, mutable action tags, unhashed dependency resolution, persisted checkout credentials, and zero artifacts. It is not exact-head operational evidence.

## Required remediation

Use an immutable repository/operations-backed claim/source registry and loader. Bind every `SRC:` and `CLM:` to exact repository revision, path, bytes, type, and authentication result; unresolved/missing bodies must remain explicitly unverified. Enforce logical-base/version uniqueness or explicit supersession. Require authenticated ledger references before non-SPECULATIVE pathway or blueprint states. Freeze or validate the complete blueprint graph at construction. Add all 12 cases as regressions and obtain new independent Safety and Metrology reviews on a fresh immutable head.

## Scope

Analytical software review only. No source, PR, operations, workflow, permission, deployment, credential, external-message, paid-API, or physical action was performed.
