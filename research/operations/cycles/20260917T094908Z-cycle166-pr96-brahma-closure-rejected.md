# Cycle 166 — Brahma closure candidate rejected by independent review

- Cycle ID: `20260917T093102Z-cycle166`
- Recorded at: `2026-09-17T09:49:08Z`
- Repository: `dev091/Project-Om`
- Operations parent: `cadde15e55bca58a9e3c8cf8c82c34d4d09b1d4e`
- Main observed unchanged: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Source candidate: reviewed PR #95 `5132404fb232c47959bc63e8b631d49d2733e65d`
- Phase 1 status: `IN_PROGRESS`

## Bounded question

Audit and, where gaps are reproduced, minimally repair the PR #95 Brahma request-to-blueprint path for:

1. exact typed eight-level multiscale decomposition;
2. stable unique claim/source/assumption/contradiction IDs and referential integrity;
3. evidence-bounded candidate pathways with no unsupported promotion;
4. conservative resource/feedstock/energy accounting with explicit units and unknown energy;
5. mandatory executed/replayed Vishnu and Mahesh interfaces;
6. deterministic safe-water artifacts and provenance;
7. explicit isotope, solver, energy and external-source-body unknowns.

External source bodies had to remain authenticated `0/4` and unverified. No physical or arbitrary-matter claim was permitted.

## Implementation specialist and reproduced pre-fix defects

- Team / role: `scientific_computing::computational_scientist`
- Runtime: `/root/cycle166_brahma_closure`
- Observed execution: approximately `2026-09-17T09:31Z–09:43Z`

The specialist reproduced three real defects on PR #95:

- patching `src.mahesh.core.MaheshEngine.evaluate` to raise `MAHESH_NOT_REACHED` still allowed the route to succeed because a literal `DIGITAL_ONLY` record was emitted without invoking Mahesh;
- no single end-to-end validator sealed the serialized run;
- solver absence was omitted from canonical missing-knowledge/pathway blocker lists.

A bounded candidate was published:

- Draft PR: [#96](https://github.com/dev091/Project-Om/pull/96)
- Branch: `feature/phase1-brahma-closure-cycle166`
- Head: `52e4a2c22fc1331a0cde1784623012c85593fefa`
- Tree: `98b0985732fb5de4f300e05bd17cfc6d34c92ab9`
- Sole direct parent: exact PR #95 head
- Changed files: exactly three
  - `src/brahma/phase1_benchmark.py`
  - `tests/test_phase1_benchmark_route.py`
  - `tools/verify_phase1_integration.py`
- Diff: 311 additions, 7 deletions
- Main, PR #95 and operations were untouched by the specialist

The candidate genuinely invokes and replays Mahesh, accepts only `ALLOW_SIMULATION`, adds explicit solver unknowns and adds a sealed-run validator plus adversarial tests for several malformed cases.

## Exact-head CI evidence

All three PR #96 workflows completed successfully on the frozen head/tree.

### Benchmark closure

- run/job: `35206371496 / 105153057643`
- targeted: `51/51 ×2` PASS
- blueprint: 29,176 bytes ×2, byte-identical
- blueprint SHA-256: `ca39140106ce7ba253fff3ff81b19bfeefa4a41f34dfd2e67a27b1f08a01c8f5`
- safe-water: 7,424 bytes ×2, byte-identical
- safe-water SHA-256: `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`
- decoded whole-job log: 91,486 bytes
- log SHA-256: `2e68de3f77b8ac51973fc652dd6f649662bb818dc35f13ecc7b234a54587a0ff`

### Unicode validation

- run/job: `35206371516 / 105153057914`
- affected: `27/27 ×2` PASS
- full: `657/657 ×2` PASS
- decoded whole-job log: 337,217 bytes
- log SHA-256: `6ca43a450164f104b2a32fa0ff66784965e5182ca5d371793f2a32813ab26822`

### Phase 1 closure

- run/job: `35206371561 / 105153057730`
- focused: `138/138 ×2` PASS
- full: `657/657 ×2` PASS under seeds 17 and 8675309
- full-test hashes:
  - `f4c3ea96738f599a2650f280b9168b9b82a3be0a8208a42e316512e9ee0d6b45`
  - `88f3cfcd6c19f89c1536b20b0366f79bd4e768befc47a00b2ea28c7d23ff5703`
- deterministic preview: 24,384 bytes, SHA-256 `73e6d540…802df`, exit 3 with Phase 1 false
- decoded whole-job log: 384,868 bytes
- log SHA-256: `6b6a6c02f2e311c6dffacfb3ba59e22b0349ae25dcd2347cd97c12a1f111448c`

Compileall, exact integration verifier, context publication, deterministic output and artifact upload passed. The artifact-only local discovery executed 631 tests but retained three setup errors because historical Git objects were absent. It is environment failure evidence and is not relabelled as a pass; exact-head full-history CI is the successful acceptance test environment.

## Independent Safety review

- Team / role: `safety_ethics_governance::skeptic_red_team`
- Runtime: `/root/cycle166_pr96_safety_review`
- Completed: `2026-09-17T09:45:51Z`
- Metrology output was not consulted
- Verdict: `REJECT`

The reviewer confirmed the useful Mahesh/interface, graph, ID, accounting, unknown and closed-gate improvements, then reproduced four blocking fail-open classes:

1. serialized Vishnu result is not required to equal `asdict(replay)`; altered `checks`, `errors` or other outcome content can survive resealing;
2. claim statements and `evidence_kind`, and source titles/URLs, are not re-derived from the pinned reference; unsupported material-capability text can be injected while IDs remain valid;
3. pathway `required_inputs` is not schema-checked or reconciled to finite Vishnu-verified accounting inputs;
4. assumption/contradiction evidence links may be empty; extra unreferenced records are accepted; nested pathway assumption records are checked by ID rather than exact record equality.

## Independent Metrology review

- Team / role: `metrology_verification::reproducibility_reviewer`
- Runtime: `/root/cycle166_pr96_metrology_review`
- Completed: `2026-09-17T09:48:24Z`
- Safety output was not consulted
- Verdict: `REJECT`

Metrology independently verified exact ancestry, the three-file delta, pre-fix bypass, all successful CI counts/log hashes and retained local setup errors. It independently reproduced the semantic closure failure:

- source and claim canonical content can change while syntactic IDs stay valid;
- top-level assumption/contradiction links can be emptied;
- duplicated pathway assumptions can change content while retaining IDs;
- pathway inputs can diverge from reference accounting.

After recomputing both run and blueprint hashes, these materially altered candidates can still pass the current validator. Green CI therefore does not establish the claimed sealed evidence/resource contract.

## Gate disposition

- PR #95 remains the latest independently accepted bounded integration candidate.
- PR #96 contains useful changes and green exact-head CI but is **REJECTED** for acceptance.
- The prior Mahesh bypass and solver-unknown defects remain valid discoveries; their fixes must be retained in a successor.
- Neither PR #96 nor its failures are relabelled accepted.
- Main remains untouched.
- External source bodies remain authenticated `0/4` and explicitly unverified.
- Phase 1 remains `IN_PROGRESS`.

This is bounded software review. It does not assess scientific feasibility, authenticate missing external source bodies, certify institutional capability or an untrusted-code sandbox, authorize deployment/main merge, or establish physical execution.

## Exact next remediation

Create a new PR #96 successor from this rejected head and retain its useful fixes. The successor must:

1. require exact equality between serialized Vishnu verification and `asdict(replay)`;
2. re-derive/bind canonical source and claim records, including exact statements/titles/URLs and permitted evidence labels, from the pinned reference manifest;
3. bind pathway `required_inputs`, units and quantities to canonical verified accounting inputs;
4. require nonempty exact typed evidence links and complete ledger closure;
5. reject extra/unreferenced claim, source, assumption and contradiction records;
6. require nested pathway assumption records to equal canonical top-level records;
7. add resealed regressions for each reproduced attack;
8. rerun exact-head CI and obtain fresh independent Safety and Metrology review.

Do not merge or modify PR #95, PR #96, source branches or main automatically.
