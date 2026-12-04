# Cycle 46 — PR #1 manifest-v2 Metrology reproducibility review

## Result

`completed` for the bounded independent read-only reproducibility task against
immutable PR #1 revision `934fc0194b014b65588191f61ec698ffe1d864d0`
(tree `43e679a004c91db861c7072438c6e3d86ceee677`). The implementation and
Safety conformance results reproduce on the authenticated tree.

Review disposition: **REPRODUCIBLE_WITH_BOUNDED_METADATA_DISSENT**. This is
software/schema reproducibility evidence only. It is not a scientific,
security, physical-execution, Vishnu, Mahesh, or final-freeze certification.

## Authentication

- The remote commit resolves to the expected tree, and **75/75 tracked Git
  blobs** in the execution snapshot matched the remote recursive tree; zero
  missing and zero mismatches.
- All **3/3 Cycle 45 implementation artifacts** and **4/4 Cycle 46 Safety
  artifacts** matched the immutable operations-branch Git blobs and recorded
  SHA-256 digests.
- Implementation evidence revision:
  `69a45ff081e6d5ebecce1c2e0e70238c7473f670`.
- Safety evidence revision:
  `e37f5e8cfd198494a9026f40ffd20d73eb133b65`.

## Independent double replay

Each deterministic receipt was executed twice from the authenticated tree;
both exit codes were zero, and the two raw JSON outputs were byte-identical:

- Stored Cycle 40 matrix: **55/55 expected**; 52 rejects, 3 bounded accepts,
  zero unsafe acceptances/false rejections. Receipt SHA-256 both times:
  `70faa3deb89196acffa48dec1b62473a30b23e6cb57a1fed5433c07357e33938`.
- Cycle 45 semantics matrix: **23/23 expected**; 19 rejects, 4 bounded
  accepts, zero unsafe acceptances/false rejections. Receipt SHA-256 both
  times: `233155e13d4412fb02a0fd6f55c0069f4ddf54bae4fbfb7a22d44645ff871276`.
- Cycle 46 Safety matrix: **24/24 expected**; 20 required rejects, 4 bounded
  or informational accepts, zero unsafe acceptances/false rejections. Receipt
  SHA-256 both times:
  `2f5c17937d8071405f566451ee787bd159f00395100b10e39a79860172aed5fc`.

Combined behavior evidence is **102/102 expected**, with 91 rejects and 11
bounded/informational accepts. No command process or CI runner is counted as an
independent agent.

## Direct-head verification

- `python -m unittest tests.test_pna_contract -v`: **17/17 PASS**.
- `python -m unittest tests.test_water_reference -v`: **13/13 PASS**.
- `python -m unittest discover -s tests -p 'test_*.py' -v`: **99/99 PASS**.
- Safe-water checked golden JSON exactly equals the invariant evaluator result;
  golden SHA-256 is
  `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.
- Associated GitHub Actions run `34674722081`, job `103502402299`, completed
  successfully with **99/99 PASS**. The workflow metadata is pinned to feature
  head `934fc019...`, but checkout used GitHub-generated merge commit
  `349c268c3e0cea6efe084d4d75d6322737a1b4cd`. That merge commit has the same
  tree `43e679a...` and parents main `9a6265a...` plus the feature head. CI is
  therefore same-tree integration evidence, not a claim that the runner
  checked out the feature commit object directly.

## Semantics, boundaries, and dissent

- `CLM:PNA:C46:MREPRO:001` — exact repository source/run revision, path,
  identity, digest and bytes reproduced; changed or missing source bytes and
  altered manifest/source/artifact identities fail closed. Grade: directly
  executed software evidence for this exact tree.
- `CLM:PNA:C46:MREPRO:002` — legacy `code_revision`, unbound
  `source_review_revision`, caller flags and caller evidence promotion do not
  yield authenticated provenance. Grade: directly executed schema behavior.
- `CON:PNA:C46:MREPRO:001` — authenticated repository evidence-bundle bytes
  do not authenticate unavailable external response bodies. External source
  bodies remain `EXPLICITLY_UNAVAILABLE_UNVERIFIED`.
- `DIS:PNA:C46:MREPRO:001` — Safety's bounded metadata dissent independently
  persists: auxiliary `authority` fields for the operations artifact and
  failed candidate are format-checked but not relationally bound by the
  decoder. The compiled manifest digest prevents current-byte mutation and the
  auxiliary fields do not issue provenance, but they should be relationally
  bound or explicitly moved/labeled informational before final freeze.
- `ASM:PNA:C46:MREPRO:001` — the 75/75 recursive tree comparison is the local
  execution identity boundary; untracked reviewer artifacts are separately
  authenticated as operations evidence.
- `ASM:PNA:C46:MREPRO:002` — the water evaluator and matrices are analytical
  software outputs, not measured physical production data.

Scientific boundaries remain conservative: isotope/sample identity
`UNRESOLVED`; nuclide balance `NOT_EVALUATED`; minimum electricity and
upstream energy `null`; equipment, yield, purity, kinetics and emissions
unknown; `physical_execution=false`; Mahesh `DIGITAL_ONLY`.

## Falsifiers and gates

- `FAL:PNA:C46:MREPRO:001`: invalidate if the target commit/tree, any of its
  75 tracked blobs, or any of the seven predecessor artifact blobs differs.
- `FAL:PNA:C46:MREPRO:002`: invalidate if either replay ceases to be
  byte-identical, any of 102 expectations regresses, or an unsafe acceptance or
  false rejection appears.
- `FAL:PNA:C46:MREPRO:003`: invalidate if changed/missing source-body evidence,
  a legacy/unbound review field, caller authentication flag, or caller-requested
  promotion can produce repository-authenticated provenance.
- `FAL:PNA:C46:MREPRO:004`: metadata dissent becomes blocking for even this
  bounded review if any auxiliary authority mutation changes a provenance
  receipt or is represented as executing-code authentication.
- `FAL:PNA:C46:MREPRO:005`: invalidate if the exact safe-water golden or direct
  99-test suite regresses.

Scoped reproducibility gate: `PASS_WITH_BOUNDED_METADATA_DISSENT`. Vishnu and
final contract freeze remain `REJECT`; Phase 1 remains `IN_PROGRESS` until all
explicit gates pass. Mahesh remains `DIGITAL_ONLY`.

## Lifecycle

- Task: `phase1-contract-semantics-review-1/metrology_verification::reproducibility_reviewer`
- Run: `20260912T060617Z-pr1-semantics-metrology`
- Runtime: `/root/c46_pr1_metrology`
- Started: `2026-09-12T06:17:44.541Z`
- Finished: `2026-09-12T06:25:46.778Z`
- Operations parent: `e37f5e8cfd198494a9026f40ffd20d73eb133b65`
- Parent state blob: `266dd4f5d39fd507ac1f19af77ae5ca2a8494187`
- Start receipt blob: `fae08782deba4a98b55db059dc8bd6ce629f7786`

No repository source, tests, branch, PR, operations state, deployment,
permission, credential, billing setting, external party, or physical system was
modified by this specialist.
