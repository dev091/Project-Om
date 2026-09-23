# Phase 1 — Council Hardening + Brahma Research Kernel

Status: IN PROGRESS

## Implemented in this increment

- Canonical `BrahmaResearchRequest` schema.
- Canonical `BrahmaResearchBlueprint` schema.
- Explicit assumption, uncertainty, contradiction, decomposition-node, and pathway records.
- Eight-level multiscale decomposition contract: product -> system -> component -> material -> molecular -> elemental -> atomic -> quantum/physical model.
- Fail-closed feasibility classifier.
- Deterministic research provenance fingerprint.
- Brahma Phase 1 kernel integrating decomposition, uncertainty, missing-knowledge, feasibility, and provenance.
- Automated Phase 1 tests for multiscale contract, fail-closed behavior, provenance stability, and explicit scope assumptions.

## Remaining Phase 1 work

- [ ] Populate decomposition nodes from evidence-backed domain adapters rather than unresolved placeholders.
- [ ] Integrate Council evidence ledger directly into blueprint claims. **In PR #255, unmerged.**
- [x] Add dedicated assumption/contradiction ledgers with stable IDs and source links.
      Landed as R3 (#253): `assumption_id`, `contradiction_id`, `claim_ids`,
      `source_ids` on the records, with `EvidenceLedger` over them.
- [ ] Add evidence-backed pathway generators for the first safe benchmark.
      `enumerate_candidate_pathways` still returns `[]` by design.
- [x] Add resource/energy accounting schema and conservative estimator interface.
      Landed as R5 (#254): `src/brahma/resources.py`, nine scored dimensions,
      Decimal arithmetic with an `Inexact` trap.
- [ ] Freeze v0.1 contracts after CI and schema review.

## Exit gates

Each gate below names the revision and artifact it was checked against. A gate
is ticked only when that evidence exists and was re-run, not when the code
merely appears to exist.

- [x] **Core CI green on latest Phase 1 commit.**
      `bc99caed`; Research-99 Core CI run `35884434071` (run number 193),
      conclusion `success`, 2026-09-23T15:50:11Z. Re-verify on each new main
      commit.
- [x] **Canonical request and blueprint schemas implemented.**
      `src/brahma/schemas.py` — `BrahmaResearchRequest`, `BrahmaResearchBlueprint`.
- [x] **Multiscale decomposition contract implemented.**
      `src/brahma/decomposition.py`, eight-level `LEVELS`. Structure only: the
      council audit records `structural_decomposition: PASS_STRUCTURE_ONLY_0/8_EVIDENCE`.
      The contract exists; the nodes are not yet evidence-backed (remaining work item 1).
- [~] **Feasibility classification is fail-closed — aggregation only.**
      Two statements were in conflict here: this file recorded `[x]` while
      `phase1-exit-gate-truth-audit-cycle141-1` recorded `fail_closed_feasibility: REJECT`.
      Both were describing different halves. Re-measured directly against
      `src/brahma/feasibility.py` on `9aae8a45`:

      - Aggregation **is** fail-closed. `classify_blueprint([])` returns
        `SPECULATIVE`, and a mixed set returns the most conservative member
        (`DEMONSTRATED` + `SPECULATIVE` -> `SPECULATIVE`). Absence of evidence
        is never read as feasibility.
      - The input claim is **still not** validated. A pathway constructed as
        `DEMONSTRATED` with zero sources and zero assumptions classifies as
        `DEMONSTRATED`. The classifier faithfully propagates a claim it never
        checks.

      Defaults are conservative (`schemas.py` and `decomposition.py` both
      default to `SPECULATIVE`). The gate closes when `evidence_state` cannot be
      asserted without linked sources.

      **This is now Phase 1's only open gate.** Two things are needed and only
      one of them exists.

      PR #255 (R2) supplies the *measurement*: `evidence_backed_state()`
      computes what a record's citations actually support, and
      `state_overreach()` names every pathway asserting more. Its CI is green
      (run `35858051281`), and it is unmerged pending independent review.

      But #255 states plainly that it does **not** close this gate: both
      functions report into `missing_knowledge`, and `classify_blueprint`
      does not enforce them, so an over-asserted pathway is named and then
      classified at its asserted state anyway. Enforcement was deferred
      because it means changing `schemas.py` and `feasibility.py`, which R5
      was rewriting concurrently.

      R5 landed in `bc99caed`, so that follow-up is now unblocked. The gate
      ticks when over-assertion is **refused**, not merely reported — which
      is a change after #255, not #255 itself.
- [x] **Provenance fingerprint implemented.**
      `src/brahma/provenance.py`. Deterministic only; the council audit records
      `PASS_DETERMINISTIC_ONLY`.
- [x] **First safe benchmark reproducible from a stored manifest.**
      `benchmarks/water_reference.json` ->
      `research/cycles/2026-09-10-water-reference-output.json` differs only in
      `runtime.version` across CPython 3.11.15, 3.12.3 and 3.13.12, and
      `tests/test_water_reference.py` asserts it.

      Previously held open because the recording certified its own provenance:
      corrupting `recorded.runtime.version` alone passed every test and
      permanently disabled the byte-identity check. PR #250 merged
      2026-09-23T10:01:49Z binds the pin to
      `validation/cycle296-environment-lock.json`. Re-verified empirically on
      `9aae8a45`: corrupting `recorded.runtime.version` alone now yields
      `FAILED (failures=1)`, and the file was restored byte-identical
      afterwards.
- [x] **No unresolved import/schema failures on latest main.**
      Re-run on `9aae8a45`: every module under `src/brahma`, `src/council`,
      `src/mahesh`, `src/vishnu`, `src/simulation` and `src/runtime` imports
      cleanly, and every tracked `.json` and `.yaml` parses. Zero failures in
      either sweep.

**Six of seven gates pass on re-run evidence. One remains partial.** Phase 1 is
not complete until all gates pass, and the feasibility gate is deliberately
recorded as `[~]` rather than forced to `[x]` or `[ ]`, because neither is
accurate: one half is demonstrably fail-closed and the other demonstrably is
not.

Gates are necessary, not sufficient: the remaining work items above still gate
Phase 1 independently — decomposition nodes are not evidence-backed,
`enumerate_candidate_pathways` returns `[]`, and the v0.1 contract freeze has
not happened. Vishnu is `NOT_GRANTED` and Mahesh is `DIGITAL_ONLY`, which is
why the feasibility engine's `safety` dimension is permanently `UNKNOWN` and
`is_feasible` is unreachable at Brahma v0 by construction.
