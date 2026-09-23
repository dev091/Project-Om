# Cycle 312 checkpoint — independent review of PR #253 and PR #254

## Lifecycle and ownership

- Cycle: `312`
- UTC review window: `2026-09-23T09:08:00Z`–`2026-09-23T09:18:31Z`
- Operations parent inspected before publication: `de211389c0ca872f4c2a9d7cf2a85607de2affbf`
- Source/PR/workflow/merge/authority mutations: `0`
- Retries: `0`

Actual independent specialists:

1. `safety_ethics_governance::skeptic_red_team`, runtime `/root/cycle312_pr253_safety`
2. `metrology_verification::reproducibility_reviewer`, runtime `/root/cycle312_pr253_metrology`
3. `thermo_energy_statistical::skeptic_red_team`, runtime `/root/cycle312_pr254_resource_review`

Reviews used separate output paths and did not share conclusions before completion.

## PR #253 — stable evidence ledgers

- Head: `811f965c216653a35ca936a3f8df4483bd5272bf`
- Tree: `8a2b29c1cd37c822078e2f199f5ed4c9886e5d32`
- Base: `2d6fa10ef9f01f1de829e073a5f9ab517f0fd4a6`
- Safety authentication: `75/75` blobs; exact local tree
- Safety replay: focused `36/36`, full `80/80`
- Safety matrix: `12` attacks, `12` consequential false accepts, `0` false rejects
- Metrology replay: locked packages `22/22`; focused `36/36 ×2`; full `80/80 ×2`
- Metrology matrix: `9` cases, `2` pass, `7` consequential false accepts, `0` false rejects
- CI run `35822329696`: one green synthetic-merge job whose tree matched the target; mutable actions/ranged dependencies, persisted credentials, artifacts `0`
- Verdicts: `REJECT_NOT_ACCEPTED` / `REJECT_NOT_ACCEPTED`

Blocking findings include fabricated or dangling `SRC:` and `CLM:` identities treated as authority, unresolved sources counted as sourced, RESOLVED and DEMONSTRATED states without authenticated bodies, logical-version/cross-ledger collisions, nondeterministic set serialization, Unicode/derived-ID collisions, and mutable post-construction evidence promotion.

## PR #254 — resource and feasibility accounting

- Head: `a4f7e29149e46bea65a7916342924581852eaca3`
- Tree: `0d5d34bee29796db2cf946ad457fda7dcc888be0`
- Base: `2d6fa10ef9f01f1de829e073a5f9ab517f0fd4a6`
- Authentication: `76` blobs, `528066` bytes; exact local tree
- Focused replay: `61/62`
- Full replay: `105/106`
- Independent matrix: `26` cases, `9` pass, `16` consequential false accepts, `1` error, `0` false rejects
- CI run `35823191676`: same `105/106` failure, one job, artifacts `0`; synthetic-merge tree matched the target
- Verdict: `REJECT_NOT_ACCEPTED`

The shared replay failure is a brittle test assumption: CPython 3.12.14 produced `sum(0.1 for _ in range(10)) == 1.0`. Consequential scientific gaps include mass totals presented as mass balance without input/output conservation, arbitrary units, cross-pathway ledger substitution, fabricated source/receipt/boundary identities, source-free model values and time estimates, double counting, negative/nonfinite raw estimates, ranking manipulation, and a no-ledger uncertainty crash.

## Dependency state

Neither candidate is accepted. Green ordinary tests do not authenticate evidence bodies or certify scientific feasibility. PR #253 requires repository-resolved immutable source/claim bodies, canonical serialization and version/collision rules, immutable ledger contents, and pathway-state linkage. PR #254 requires typed input/output conservation, canonical units, authenticated source/receipt/boundary binding, finite/nonnegative estimator validation, pathway ownership and crash regressions. Fresh successors must be reviewed independently before integration.

Phase 1 remains `IN_PROGRESS`; source bodies remain `0/4`; Vishnu remains `NOT_GRANTED`; Mahesh remains `DIGITAL_ONLY`.
