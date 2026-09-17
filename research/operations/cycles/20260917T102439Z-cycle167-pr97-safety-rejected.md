# Cycle 167 — PR #96 closure recovery rejected by Safety

- Cycle ID: `20260917T100520Z-cycle167`
- Recorded at: `2026-09-17T10:24:39Z`
- Repository: `dev091/Project-Om`
- Operations parent: `7d6d9eaa615ef2a067ccdbde58569a6873aecc4e`
- Main observed unchanged: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Rejected source: PR #96 `52e4a2c22fc1331a0cde1784623012c85593fefa`
- Phase 1 status: `IN_PROGRESS`

## Recovery task

Retain PR #96's useful real Mahesh invocation/replay and solver-unknown fix while closing every independently reproduced Cycle 166 fail-open path:

- exact serialized Vishnu replay equality;
- exact canonical source/claim/assumption/contradiction ledgers;
- nonempty exact evidence links and no orphan/extra records;
- exact nested-pathway assumption equality;
- pathway feedstocks bound to verified accounting inputs and units;
- resealed regressions for every prior attack.

External source bodies remained authenticated `0/4` and explicitly unverified. Energy remained null/unknown, pathway speculative and all gates non-accepted/digital-only/non-physical.

## Implementation specialist

- Team / role: `scientific_computing::computational_scientist`
- Runtime: `/root/cycle167_pr96_closure_recovery`
- Observed execution: approximately `2026-09-17T10:05Z–10:18Z`

The specialist reproduced PR #96's closure problem: 11/13 grouped resealed attack classes passed. Existing partial checks already rejected an extra source and extra top-level assumption.

Published candidate:

- Draft PR: [#97](https://github.com/dev091/Project-Om/pull/97)
- Branch: `feature/phase1-brahma-closure-recovery-cycle167`
- Head: `88675dd05269ac7d5eb4ed59359bf997c185d7fb`
- Tree: `c0d7f713436290564c9e2e5f5574933a7d69286d`
- Sole parent: rejected PR #96 head
- Status: open, draft, unmerged
- Delta: exactly one commit, three files, +142/-50
  - `src/brahma/phase1_benchmark.py`
  - `tests/test_phase1_benchmark_route.py`
  - `tools/verify_phase1_integration.py`

The repair requires exact canonical serialized Vishnu equality, re-derives exact ledgers from pinned reference bytes, requires exact node link lists and nested assumptions, rejects extra/orphan records and binds pathway input quantities/units to verified accounting. All 13 grouped Cycle 166 attacks, represented by 14 concrete mutations, reject on PR #97.

PR #96 remains rejected. Main, PR #95, PR #96 and operations were untouched by the specialist.

## Exact-head CI

All three pull-request workflows completed successfully on the frozen PR #97 head/tree.

### Benchmark closure

- run/job: `35209219524 / 105162406071`
- targeted: `51/51 ×2` PASS
- blueprint: 29,176 bytes ×2, byte-identical
- blueprint SHA-256: `db96606b200e44eac5e44495562b61dc902959c653be8c50a9f873448a18d28a`
- safe-water: 7,424 bytes ×2, golden byte-identical
- safe-water SHA-256: `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`
- whole-job log: 91,649 bytes
- log SHA-256: `7be6492260490d66bc9bc67ad118cc9351d906d0015a18653942091212b5c074`

### Unicode validation

- run/job: `35209219543 / 105162406287`
- affected: `27/27 ×2` PASS
- full: `657/657 ×2` PASS
- whole-job log: 337,372 bytes
- log SHA-256: `c99d5ffbf53b8fd19d991d5795ebbde9452eead2e01136fadfa1cd579a081aa8`

### Phase 1 closure

- run/job: `35209219585 / 105162406063`
- focused: `138/138 ×2` PASS
- full: `657/657 ×2` PASS under seeds 17 and 8675309
- deterministic preview: 24,384 bytes
- preview SHA-256: `2425e23efa179864740c2c9dbf3fe1c9f2182f8edf81265740abed6f6074d001`
- acceptance exit: 3
- whole-job log: 385,025 bytes
- log SHA-256: `a950f1c310f1b37588ce03fd9c97583d1aaf82c7f4e56796c7645d0226f8b75a`

Workflows used read-only contents permission, exact-head checkout, no persisted credentials, full history and ten-minute limits. Compileall, ancestry/tree/delta verification, context validation, deterministic artifacts, clean checkout and uploads passed.

Retained local environment evidence remained `631 tests ×2` plus three setup errors caused by missing historical Git object `7ed090e…`. It is not counted as a successful full run; exact-head CI used full history and passed.

## Independent Safety review

- Team / role: `safety_ethics_governance::skeptic_red_team`
- Runtime: `/root/cycle167_pr97_safety_review`
- Reviewed through: `2026-09-17T10:23:07Z`
- Metrology output was not consulted
- Verdict: `REJECT`

Safety confirmed the exact Git provenance, genuine Cycle 166 fixes, all CI counts/hashes and retained boundaries, then independently constructed four new in-memory resealed mutations using existing build/validate/encode paths. All four incorrectly passed validation:

1. changed `blueprint.decomposition_graph[0].properties.evidence_kind` to `EXPERIMENTALLY_VERIFIED`;
2. replaced pathway description with an arbitrary-matter capability claim;
3. removed all pathway uncertainties;
4. changed `blueprint.request.target_name` to `arbitrary matter`.

Root cause: the validator exact-binds selected ledgers and link lists but not the complete serialized request, full decomposition-node records/properties or complete pathway record including name, description, uncertainties and blockers. Caller-resealable hashes do not prevent unsupported semantic substitution.

Canonical output still retained `0/4`, `NOT_ACCEPTED`, `DIGITAL_ONLY`, physical false, speculative evidence and null energy, but conservative gate labels do not cure altered semantic payloads.

## Independent Metrology review

- Team / role: `metrology_verification::reproducibility_reviewer`
- Runtime: `/root/cycle167_pr97_metrology_review`
- Completed: `2026-09-17T10:23:34Z`
- Safety output was not consulted
- Verdict: `PASS_BOUNDED_REPRODUCIBILITY`

Metrology independently verified exact ancestry/delta, the pinned 5,498-byte reference and SHA-256 `a129fed47b37e03553ec113423fb279302d7e70c5d676d64d6ffa5594560256e`, PR #96 attack baseline, all PR #97 Cycle 166 fixes and all exact CI/log/artifact hashes.

This verdict establishes reproducibility of the implemented bounded checks; it does not override the independent Safety rejection or establish complete semantic closure.

## Gate disposition

- PR #95 remains the latest independently accepted integration candidate.
- PR #96 remains rejected.
- PR #97 fixes the Cycle 166 attack set and has reproducible green exact-head CI, but overall acceptance is **REJECTED** because Safety reproduced new fail-open semantic substitutions.
- PR #97 is not merged and must not be relabelled accepted.
- Main remains untouched.
- Source bodies remain authenticated `0/4`.
- Phase 1 remains `IN_PROGRESS`.

This is bounded analytical software work only. It does not authenticate external evidence, certify scientific/institutional capability or an untrusted-code sandbox, authorize deployment/main merge, establish model improvement, arbitrary matter creation or physical execution.

## Exact next remediation

Create a new successor from PR #97 and retain all useful prior fixes. The successor must:

1. exact-bind the complete serialized `blueprint.request` to the parsed pinned request;
2. exact-bind every complete decomposition-node record and semantic property, including names, applicability, required evidence and `evidence_kind`;
3. exact-bind the entire pathway record, including name, description, process class, required inputs, assumptions, uncertainties, blockers, evidence grade and feasibility;
4. add resealed regressions for the four Safety mutations above;
5. preserve existing Mahesh/Vishnu replay, canonical ledger and accounting bindings;
6. rerun exact-head CI and receive fresh independent Safety and Metrology review.

Do not modify or merge PR #95, PR #96, PR #97, source branches or main automatically.
