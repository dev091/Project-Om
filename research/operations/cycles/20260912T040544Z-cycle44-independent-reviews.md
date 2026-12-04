# Cycle 44 — exact-head independent reviews and next remediation backlog

## Outcome

Three actual task-scoped Council specialists executed in dependency order:

1. `safety_ethics_governance::skeptic_red_team` challenged PR #1 exact head `8d99f1dbeea805234e55cead1e66442d73bac401`.
2. `ai_for_science::skeptic_red_team` independently reviewed PR #2 exact head `c978898184b815655597715882f09d2bb0cb0c9c`.
3. `metrology_verification::reproducibility_reviewer` started only after the Safety result was durable and double-replayed that exact PR #1 head and dossier.

PR #1's bounded repository-backed PNA trust path passed Safety and Metrology. PR #2 was rejected for promotion/integration acceptance after nine independently reproduced trust, validation-history, leakage and ledger gaps. No source branch, main, PR #3 or submitted GitHub review was changed in this cycle.

## Preflight and immutable targets

- Main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`.
- PR #1: open/draft/unmerged, `8d99f1dbeea805234e55cead1e66442d73bac401`, zero submitted reviews.
- PR #2: open/draft/unmerged, `c978898184b815655597715882f09d2bb0cb0c9c`, zero submitted reviews.
- PR #3: open/draft/unmerged, `07f011de76cc9a02f1cf7ab83142d7873863e5be`, zero submitted reviews; it still pins the older PR #1 input and was not updated because PR #2 failed independent acceptance.
- Main required blobs: plan `7e167ace...`, Phase-1 status `fbfc86a5...`, Council `d3876af1...`, Council skill `a21d362b...`, operations README `f8ba2994...`.
- PR #2 instructions: AGENTS `e58f6677...`, Workbench skill `539fbf27...`, Workbench protocol `ca645de6...`.
- PR #3 integration plan: `00a5d0ee...`.

## PR #1 Safety challenge

- Exact-head files: **11/11 matched**.
- Immutable predecessor matrix: **55/55 expected**.
- Independent variants: **23/23 expected**.
- Combined: **78/78**, zero unsafe accepts and zero false rejects.
- Affected tests: **16/16 PASS**; full local: **98/98 PASS**; exact associated CI: **98/98 PASS**.
- Decision: `PASS_BOUNDED_SAFETY_CHALLENGE_ADVANCE_TO_METROLOGY`.
- Open debt: `CON:C44:MANIFEST-CODE-REVISION:002` — stale, unused `authority.code_revision=8120f04...` can mislead readers about self-attestation.
- External CIAAW/NIST bodies remain unavailable; repository provenance is not scientific truth.

## PR #1 Metrology replay

- Exact-head files **11/11 matched**.
- Safety artifacts **18/18 Git blobs** and **17/17 SHA-256 entries** verified.
- Stored **55/55** and independent **23/23** matrices reproduced twice byte-identically; combined **78/78** with zero unsafe accepts/false rejects.
- Water replays were byte-identical to the golden: 1 mol, 18.0153 g, system enthalpy -285.830 kJ, 0.00002 g rounding residual.
- Isotope remains `UNRESOLVED`; nuclide `NOT_EVALUATED`; minimum/upstream energy unknown; device and physical execution false.
- Direct head: compile PASS, affected **16/16**, full **98/98 PASS**. Associated CI **98/98 PASS**; its checkout was generated merge ref `bd74fe4...`, while local runs exercised direct-head bytes.
- Decision: bounded PNA trust/Safety/Metrology `PASS_BOUNDED`; overall freeze not cleared.

## PR #2 independent Workbench/evaluator review

- Exact-head authentication: **58/58 Git blobs**, 197,284 bytes; feature manifests **16/16 SHA-256 PASS**.
- Relevant tests **78/78 PASS**; independent exact feature-tree full suite **119/119 PASS**. CI run `34666076987` also recorded **119/119 PASS** on generated test merge `d469c7a...`.
- Public ODE example selected Heun-8 with validation relative error reduction `0.9844323662347093`, 30 wins / 0 regressions, p=`9.313225746154785e-10`. This is a public development fixture, not protected scientific validation or model-weight improvement.
- Attack matrix: **14 total — 9 vulnerable, 5 controls passed**.
- High blockers: caller-forged candidate source/revision, optional validation-history enforcement, public-fixture lookup leakage, ledger truncation reset, and unauthenticated Workbench revision.
- Medium gaps: caller-weakened replay tolerance, missing receipt/checkpoint verification, and no current-source rebind.
- Decision: **REJECT** for scientific self-improvement/promotion or Phase-1 integration acceptance; retain only as bounded trusted-development utility.

## Gates and accounting

- Initial Council history remains **101/104 completed, 3 failed**; historical failures were not rewritten.
- Expanded execution ledger after next-work queuing: **109 completed, 5 failed, 2 queued, 0 running**.
- Vishnu overall: **REJECT**.
- Contract freeze: **REJECT**.
- Mahesh: **DIGITAL_ONLY_NO_PHYSICAL_PROGRESSION**.
- Phase 1: **IN_PROGRESS**.
- Scientific claims accepted: **none**.

A transient GitHub blob-upload timeout occurred while preserving one PR #2 log; one diagnosed retry succeeded and the complete 48-file artifact set was committed. No task result was hidden or relabelled.

## Next bounded work

The next ready tasks are queued in this order:

1. PR #2 Workbench/evaluator recovery: repository-bound candidate/run/policy identity, mandatory durable validation history, protected holdout, trusted replay policy, complete evidence-bundle authentication, and replay of all 14 attacks.
2. PR #1 manifest semantics recovery: remove or version the misleading stale `authority.code_revision` semantics without weakening the bounded trust path.

Each published exact head requires fresh independent Safety challenge and Metrology replay before PR #3 integration can be refreshed. No merge, deployment, external contact, paid API, credential/billing/permission change or physical action occurred.
