# Cycle 199 — PR #128 runtime compatibility contract rejection

- Cycle ID: `20260918T172525Z-cycle199`
- Source main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Prior operations checkpoint: `1f9e1275b4308118dc8e497d2cfa130b2abe60df`
- Final candidate: Draft PR #128, `dbfee8f04f26d95c11dbf25898f78f37ab85246e`
- Candidate tree: `6634074b4d4fe892958a4a738200583f3d60ba6c`
- Candidate parent: exact main, one parent
- Overall verdict: `REJECT_BOUNDED_COMPATIBILITY_ALIAS_CONTRACT`
- Authority: `NON_AUTHENTICATING`

## Ownership and lifecycle

At cycle start, main, PR #1, PR #2, PR #3 and the operations branch were
unchanged. PR #126 remained the newest published candidate and had no submitted
GitHub reviews. The lead assistant re-read the authoritative plan, phase status,
council configuration, Research Council protocol, operations contract, PR #2
workbench instructions, PR #3 integration packet, and Cycle 198 rejection.

Actual task-scoped agents:

1. `scientific_computing::computational_scientist`, runtime
   `/root/cycle199_provenance_runtime_recovery`, P1-I12.
2. `safety_ethics_governance::skeptic_red_team`, runtime
   `/root/cycle199_runtime_safety_review`, P1-I13.
3. `metrology_verification::reproducibility_reviewer`, runtime
   `/root/cycle199_runtime_metrology_review`, P1-I14, completed
   `2026-09-18T17:25:25Z`.

The reviewers started only after the exact PR #128 head was frozen. Their work
was read-only and independent. No source, PR or operations state was shared
between the two reviews.

## Candidate scope and retained retry

The Computational Scientist created fresh main-based PR #127, then one diagnosed
fresh retry PR #128. Neither head was rewritten.

- PR #127: `fb24039700c0622a538390c98951bf156c7c541c`, tree
  `05ccfcf0c08f4861a4606d495eb318286f9cea65`.
- PR #128: `dbfee8f04f26d95c11dbf25898f78f37ab85246e`, tree
  `6634074b4d4fe892958a4a738200583f3d60ba6c`.
- PR #128 has 11 additive files only; recursive API tree was untruncated with
  78 blobs totaling 841,035 bytes. Existing main blobs were unchanged.

PR #128 retains the repository object, parent, tree, complete-manifest,
verifier/workflow identity and Cycle 197 regressions from PR #126. It excludes
unverified `GITHUB_*` values from the authoritative receipt, adds forged
repository/run/workflow/all-zero-SHA regressions, and attempts PR #122-equivalent
runtime closure using the official CPython 3.12.14 archive.

Exact PR #128 addition identities include:

- verifier: blob `e26fa52f015a2abe62d7399593b4909ea127ddfb`,
  33,831 bytes;
- tests: blob `822dea69496a703bc05e2c9c63a28c60c710ea3a`,
  8,316 bytes;
- workflow: blob `a0a3b644f4cd1a9c6b46e353ed93550701029076`,
  9,669 bytes;
- contract: blob `bd7f3c5af5b9a00dee8dc44c9faa8a1c66ffb61e`,
  9,980 bytes;
- review note: blob `617ddbb6115096ffca125d7d9ebc0f17a3aed6bb`,
  3,845 bytes;
- the six canonical manifests are byte-identical to PR #126.

## Execution evidence

PR #127 dedicated run `35373045272`, job `105691277069`, passed focused
regressions `11/11 ×2` and then failed closed with
`MODULE_ALIAS_WITHOUT_OWNER`. Failure artifact `10559081268` was retained.

PR #128 dedicated run `35373301837`, job `105692090119`, checked out the
exact head and produced:

- focused attacks `11/11 ×2` PASS, including forged `GITHUB_*`, all-zero
  Git object and replaced-verifier cases;
- first runtime seed failed at `2026-09-18T17:16:14.0516167Z` with
  `REJECT:MODULE_ALIAS_SOURCE_IDENTITY_MISMATCH:_collections_abc`;
- the second runtime seed and receipt comparison did not run;
- no successful receipt or exact-input archive was written.

Failure artifact `10558936827` is 20,825,562 bytes. Independent rehash matched
SHA-256
`aebf98d7ec68df87a1fcb9117daff5f7cdc0641de7d47aa663f87a0defc2f225`.
It contains only:

- `Python-3.12.14.tar.xz`: 20,820,300 bytes, SHA-256
  `5c8462af5790baf43a321a1559dbe0db06d1be4300fb85fb53c40060668e548a`;
- `trusted-bootstrap.py`: 3,571 bytes, SHA-256
  `3ba40291ffd78c0c0214091ccb6123e78522cb9638dcb49faa19ad0d3d9458d4`;
- the bootstrap checksum.

Repository gate run `35373301822`, job `105692088643`, passed `52/52`.
This green gate does not override the failed runtime closure.

## Independent findings

Safety returned
`REJECT_BOUNDED_FALSE_POSITIVE_COMPATIBILITY_NAME_OVERRIDE`. The current
policy correctly failed closed, but its model conflates a runtime name override
with same-object aliasing.

Metrology returned `REJECT_BOUNDED_COMPATIBILITY_ALIAS_CONTRACT` and reproduced
the exact failure on both seeds `17` and `8675309`.

CPython 3.12.14 deliberately exposes two distinct module objects:

- registry key `_collections_abc`: object `__name__='collections.abc'`,
  `spec.name='_collections_abc'`, `FrozenImporter`, backed by
  `Lib/_collections_abc.py`;
- registry key `collections.abc`: distinct object, spec/loader name
  `collections.abc`, `SourceFileLoader`, backed by
  `Lib/collections/abc.py`.

The official archive identities are:

- `Lib/_collections_abc.py`: 32,089 bytes, SHA-256
  `d4945c8410c4bab351741b04bca3de066f7c27ed7e38df89e206a96617102ffb`;
- `Lib/collections/abc.py`: 119 bytes, SHA-256
  `9cb4208f99128a0489b6c8e6c61637617dd7d4250c59e065491957eda084dd10`.

Metrology also compared a deterministic recursive code graph from
`FrozenImporter.get_code('_collections_abc')` to compilation of the exact
archived source. They matched across both seeds; canonical graph SHA-256 was
`efe495d6…e1ff`. This supports the diagnosis but is not a substitute for
successful exact-run receipts.

## Decision, gates and next remediation

PR #128 remains rejected. The runtime failure is evidence preservation, not a
successful research execution. No integration, merge, scientific, publisher or
physical gate is granted.

- Publisher-authenticated source bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`
- `main`, PR #122, PR #126, PR #127 and PR #128 remain unmodified by review.

Next ready task: define and independently review a closed
`renamed_frozen_module_entry` contract, not a generic alias allowlist. It must
bind the registry key, object name, spec/origin, FrozenImporter identity, exact
archive and installed source bytes, distinct canonical owner key/object/path/
spec/SourceFileLoader identity, and deterministic code-graph equivalence. Any
undeclared alias, custom/in-memory loader, missing owner or field mutation must
fail closed. A fresh main-based implementation then needs two zero-exit runtime
seeds, byte-identical receipts, an exact-input archive, independent artifact
rehash, and fresh Safety/Metrology review.
