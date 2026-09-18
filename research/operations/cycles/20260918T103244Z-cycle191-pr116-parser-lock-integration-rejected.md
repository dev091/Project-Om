# Cycle 191 — PR #116 parser-lock recovery independently rejected

- Cycle ID: `20260918T103244Z-cycle191-pr116-parser-lock-integration-rejected`
- Execution window: `2026-09-18T10:17:20Z`–`2026-09-18T10:31:49Z`
- Operations parent inspected before publication: `2b2881d27d6bad8da96655f6efe4e31e567d26fd`
- Phase 1 state: `IN_PROGRESS`
- Overall verdict: `REJECT`

## Preflight and ownership

The lead assistant read the required current files and branch-specific instructions before work: `research/SIX-MONTH-EXECUTION-PLAN.md`, `validation/phase1-status.md`, `agents/council.yaml`, `skills/research-council/SKILL.md`, and `research/operations/README.md` from `main`; the latest operations checkpoint from `om-research-operations`; `AGENTS.md` and `skills/workbench/SKILL.md` from the current PR #2 branch; and `validation/phase1-integration-plan.md` from the current PR #3 branch. Current heads were rechecked as:

- `main`: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`
- accepted bounded parent PR #107: `9cb4dea3985ecfee3a735082e347bd5c6c170f06`
- rejected predecessor PR #114: `6389bb32c33981856fcdfd088af7769cf2e494c7`

No newer operations writer or exclusive owner was found. `main`, PR #107, historical workflows, and all scientific gates were left untouched.

## Actual specialist executions

These were separate task-scoped runtime executions, not CI processes or inferred roles.

1. `scientific_computing::computational_scientist`
   - Runtime: `/root/cycle191_parser_lock_impl`
   - Task: `P1-CI-R10`
   - Scope: fresh direct PR #107 successor with an exact wheel lock, isolated parser execution, installed-byte provenance, and bounded YAML resource checks.
   - Publication: `2026-09-18T10:17:20Z`; handoff ended `2026-09-18T10:21:24Z`.
2. `safety_ethics_governance::skeptic_red_team`
   - Runtime: `/root/cycle191_safety_review`
   - Task: `P1-CI-R11`
   - Exact review window: `2026-09-18T10:21:24Z`–`2026-09-18T10:29:29Z`.
   - Verdict: `REJECT_BOUNDED_PARSER_PREBUDGET_RECURSION`.
3. `metrology_verification::reproducibility_reviewer`
   - Runtime: `/root/cycle191_metrology_review`
   - Task: `P1-CI-R12`
   - Retained evidence from `2026-09-18T10:24:02Z`; review ended `2026-09-18T10:31:49Z`.
   - Verdict: `REJECT_BOUNDED_INTEGRATION_REPRODUCIBILITY`; dedicated sidecar replay alone `PASS_BOUNDED`.

The reviewers were read-only, worked against the same immutable published head, and did not share conclusions before returning them.

## Implementation lineage and retained failure

The first candidate, draft PR #115 at `14bf59398bb90c6e170062a23712df444fd1444f`, executed dedicated run `35333725299` / job `105563662878`. Focused tests passed, but the verifier bootstrap incorrectly preserved `-c`, producing `unrecognized arguments: -c`. Artifact `10541463669` was 1,639,673 bytes with digest `a528bf7d205aa49ac7eaf10f6ebd7b0314e84dfde4cdf8be53b483ff97f272a3`. This failure was retained; the run was not rewritten or relabelled.

One diagnosed retry produced draft PR #116:

- URL: https://github.com/dev091/Project-Om/pull/116
- exact head: `7591262475f1834a6fa1253ba27fd3a666e412f7`
- tree: `94a360d6c84b023c39fe245c9c7f43d6445788f5`
- sole parent: PR #107 `9cb4dea3985ecfee3a735082e347bd5c6c170f06`
- lineage: all `640/640` PR #107 blobs preserved; exactly three declared additions; no runtime/trust-loader consumer or scientific gate changed.

The candidate is explicitly `NON_AUTHENTICATING`. It does not authenticate a source body, promote evidence, grant Vishnu or Mahesh, or close Phase 1.

## Exact parser and artifact evidence

The workflow acquired only:

`pyyaml-6.0.3-cp312-cp312-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl`

- bytes: `807,870`
- SHA-256: `ba1cc08a7ccde2d2ec775841541641e4548226580ab850948cbfda66a1befcdc`
- acquisition policy: exact name/size/hash verification followed by `--no-index --no-deps --no-compile --require-hashes` installation into a fixed temporary target.
- source check: PyPI release JSON, accessed `2026-09-18`: https://pypi.org/pypi/PyYAML/6.0.3/json
- installation-policy reference, accessed `2026-09-18`: https://pip.pypa.io/en/stable/topics/secure-installs/

Dedicated run `35333931244`, job `105564317591`, was a real nonempty success:

- focused regressions: `28/28 ×2`
- verifier: PASS twice with byte-identical receipts
- artifact `10541164759`: 1,646,222 bytes; downloaded ZIP SHA-256 `86aa612a5c882d6ac28fdbed7722ff2980a7f33ed645d8a43408a1019c235b8d`
- receipt SHA-256: `4e869ab07f9e9273f45603dbdacb5c1a3d95d00434ec2499e2058c12124ba289` for each receipt
- installed 26-file inventory aggregate: `2664b7a6…b9399`
- `yaml/__init__.py` SHA-256: `b19dfcc333d6a75dfd73073901164507252f271b41d3b5f7d85510033a0547a7`
- compiled YAML module SHA-256: `957a099a4521c1f7669306fb6f79ca63fa4b9a0b4c463f7cac833a65a5c5c0cb`
- exact-head tar SHA-256: `7758645805ea11672ee7d466ecf99f318df9558c1a3626fc863cf80256835d3c`
- lock SHA-256: `dc416ac722aeea903bac826d123454329535d0349aecb4ec3bc508acc974dacf`

Lead and Metrology independently downloaded and rehashed the artifact. The exact wheel identity matches the publisher metadata. This is dependency reproducibility evidence, not external scientific-source authentication.

## Safety rejection

Safety reproduced that declared resource budgets run only after `UniqueSemanticBaseLoader.get_single_node()` has composed the YAML graph. The bounded benign fixture

`value: ` + `[` repeated 500 times + `leaf` + `]` repeated 500 times + newline

is only 1,012 bytes and approximately 503 YAML nodes, below both the 131,072-byte and 4,096-node declared limits. Nevertheless, the exact verifier raised uncaught `RecursionError: maximum recursion depth exceeded` in 0.054–0.057 seconds before `_yaml_graph_stats`. `main()` does not catch `RecursionError`, so the path creates no structured immutable REJECT receipt.

Positive recovery checks were preserved:

- 197-byte alias DAG level 7: PASS, 1,533 expanded visits.
- 450-byte alias DAG level 18: `YAML_ALIAS_EXPANSION_BUDGET_EXCEEDED` in 0.0038 seconds.
- Cycle 189 quote-delimiter and decoded-YAML-escape attacks rejected.
- Duplicate keys, merge/anchor runner expressions, explicit tags, and multi-document YAML rejected.

Safety also noted a secondary provenance gap: the receipt hashes the 17,752-byte CPython launcher, but the job sets toolcache `LD_LIBRARY_PATH` and does not inventory loaded interpreter/shared-library bytes. Different shared runtime bytes could therefore retain the same recorded executable identity.

## Metrology integration rejection

Inherited run `35333931256`, job `105564317580`, is genuinely red and was not relabelled:

- Unicode suite: `27/27 ×2` PASS
- full suite bodies: `712/712 ×2` PASS
- suite trailer: `OK (skipped=3)`
- immutable historical receipt requirement: literal unqualified `^OK$`
- failure: `Not an unqualified passing suite`
- artifact `10542450020`: SHA-256 `2c84dd42b821a7021f32a293c57a1d315c8ab0fda3f81097ede3c4e8ff488850`; four logs and no validation receipt.

The three skips are dedicated-environment decorators at test lines 342, 365, and 410. Historical closure runs `35333931298` and `35333931373` also remain red. A clean dedicated sidecar run cannot clear this integration gate.

## Gate decision and next remediation

PR #116 is **not integration-accepted and not merge-ready**. No source, trust, scientific, physical, or phase gate changed:

- publisher-authenticated source bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`

Next ready work is a fresh direct PR #107 successor, not a rewrite of PR #116:

1. impose parser-stage depth/event limits before graph composition, preferably in a resource-bounded subprocess;
2. convert recursion/resource failures into structured immutable REJECT receipts;
3. inventory loaded CPython/shared-library bytes or otherwise close the runtime-provenance collision;
4. replace the three dedicated-only skips with non-skipping fail-closed branch tests without weakening the historical unqualified-`OK` receipt;
5. rerun both dedicated and inherited exact-head workflows, then obtain fresh independent Safety and Metrology reviews.

No third implementation retry was attempted in this cycle.
