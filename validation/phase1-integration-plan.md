# Phase 1 Cycle 165 isolated integration packet

## Frozen inputs and ancestry

- Main remains untouched at `9a6265a503dcaf2e56298927355859e9e8aa6b9c`.
- Reviewed source-mapping/Brahma lineage: PR #93 `ff7790c7e4656c5f8422f35b1f8dce7d1b32d356`.
  It is four commits ahead of and zero behind reviewed PR #89
  `b260c839bbe0c62ef8848c330a44b57a6d221557`.
- Independently reviewed workbench recovery bytes: PR #92
  `488e45c475792d1dbd12133b93b11b7a2b2be961`.
- PR #94 `3af1c606e474a772e69b024bde387566e977f9df` is CI/review
  evidence only. Its carrier workflow blob `57b7d22a...` is forbidden here.

The integration commit must have the exact ordered parents PR #93 then PR #92.
This preserves both histories without rewriting either source branch.

## Three-way resolution

The recursive, non-truncated source trees contain 552 PR #93 blobs and 170 PR
#92 blobs. Relative to main, PR #93 changes 501 paths and PR #92 changes 105.
Eighty-three PR #92 changes are non-conflicting additions. Four paths differ on
both sides and deliberately take the independently reviewed PR #92 version:

- `research/operations/evaluation-authority.json`
- `skills/workbench/SKILL.md`
- `src/council/repository_trust.py`
- `src/council/self_improvement.py`

These four files bind the recovered callable/import/ledger controls. All other
paths follow deterministic main-based three-way resolution. Integration-owned
edits are limited to this plan, the combined source-identity test, the two
existing exact-head workflows and the read-only integration verifier.

The original PR #92 workflow blob `85eb4fc0...` is preserved byte-for-byte.
The PR #94 carrier workflow is not imported.

## Required exact-head evidence

1. Verify exact ordered parents and complete recursive three-way blob resolution.
2. Compile `src`, `tests` and `tools`.
3. Run focused repository trust, source mapping, Cycle 160/161 workbench,
   institutional ledger, Brahma route and safe-water suites under hash seeds 17
   and 8675309.
4. Run full unittest discovery twice under those same seeds.
5. Reproduce the checked 7,424-byte safe-water golden byte-for-byte.
6. Inspect the exact pull-request head/tree and decoded GitHub Actions logs.
7. Obtain fresh independent Safety and Metrology integration reviews before any
   merge or acceptance.

Any head movement, undeclared conflict, blob mismatch, missing historical object,
failed/omitted test or water mismatch rejects this candidate.

## Boundaries

This is bounded analytical software integration. Source bodies remain
authenticated `0/4`; Phase 1 remains `IN_PROGRESS`; Vishnu scientific
acceptance and Mahesh physical execution are not granted. Green tests do not
certify scientific, institutional, production or physical capability. No main
merge, deployment, permission/credential/billing change, paid API call, model
weight update, external message or physical action is authorized.
