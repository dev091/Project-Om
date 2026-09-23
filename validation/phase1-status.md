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

- Populate decomposition nodes from evidence-backed domain adapters rather than unresolved placeholders.
- ~~Integrate Council evidence ledger directly into blueprint claims.~~ Wired on `claude/r2-evidence-wiring`: `src/brahma/evidence_adapter.py`
  resolves each record's declared `claim_ids`/`source_ids` against
  `src/council/evidence.py`'s `EvidenceIndex`, and `BrahmaEngine` consumes it.
  Ticks when that branch merges.
- Add dedicated assumption/contradiction ledgers with stable IDs and source links.
- Add evidence-backed pathway generators for the first safe benchmark.
- Add resource/energy accounting schema and conservative estimator interface.
- Create a stored first-benchmark manifest and reproducible expected-output assertions.
- Freeze v0.1 contracts after CI and schema review.

## Exit gates

Each gate below names the revision and artifact it was checked against. A gate
is ticked only when that evidence exists and was re-run, not when the code
merely appears to exist.

- [x] **Core CI green on latest Phase 1 commit.**
      `2d6fa10e`; Research-99 Core CI run `35800960689`, conclusion `success`,
      2026-09-23T00:11:43Z. Re-verify on each new main commit.
- [x] **Canonical request and blueprint schemas implemented.**
      `src/brahma/schemas.py` — `BrahmaResearchRequest`, `BrahmaResearchBlueprint`.
- [x] **Multiscale decomposition contract implemented.**
      `src/brahma/decomposition.py`, eight-level `LEVELS`. Structure only: the
      council audit records `structural_decomposition: PASS_STRUCTURE_ONLY_0/8_EVIDENCE`.
      The contract exists; the nodes are not yet evidence-backed (remaining work item 1).
- [~] **Feasibility classification is fail-closed — aggregation only.**
      Two statements were in conflict here: this file recorded `[x]` while
      `phase1-exit-gate-truth-audit-cycle141-1` recorded `fail_closed_feasibility: REJECT`.
      Both were describing different halves. Measured directly against
      `src/brahma/feasibility.py`:

      - Aggregation **is** fail-closed. `classify_blueprint([])` returns
        `SPECULATIVE`, and a mixed set returns the most conservative member
        (`DEMONSTRATED` + `SPECULATIVE` -> `SPECULATIVE`). Absence of evidence
        is never read as feasibility.
      - The input claim is **not** validated. `CandidatePathway.evidence_state`
        is a plain field with no evidence linkage, so a pathway constructed as
        `DEMONSTRATED` with zero sources classifies as `DEMONSTRATED`. The
        classifier faithfully propagates a claim it never checks.

      Defaults are conservative (`schemas.py` and `decomposition.py` both
      default to `SPECULATIVE`). The gate closes when `evidence_state` cannot be
      asserted without linked sources — remaining work items 2 and 3.

      Item 2 supplies the missing half on `claude/r2-evidence-wiring`:
      `evidence_backed_state()` computes the state a pathway's citations
      actually support (`SPECULATIVE` when it cites nothing, cites something
      absent from the index, or cites a claim under an open contradiction), and
      `state_overreach()` names every pathway asserting more than that. The gate
      is **still open**: those findings are reported into `missing_knowledge`,
      not enforced in `classify_blueprint`, because a pathway's asserted
      `evidence_state` is still a plain unchecked field. Closing it means making
      `CandidatePathway.evidence_state` underivable without citations, which is
      a change to `feasibility.py`/`schemas.py` that item 5
      (`claude/r5-resource-accounting`) is concurrently rewriting.
- [x] **Provenance fingerprint implemented.**
      `src/brahma/provenance.py`. Deterministic only; the council audit records
      `PASS_DETERMINISTIC_ONLY`.
- [ ] **First safe benchmark reproducible from a stored manifest.**
      Reproduction itself is verified: `benchmarks/water_reference.json` ->
      `research/cycles/2026-09-10-water-reference-output.json` differs only in
      `runtime.version` across CPython 3.11.15, 3.12.3 and 3.13.12, and
      `tests/test_water_reference.py` on `2d6fa10e` asserts it.
      **Not ticked** because on `2d6fa10e` the recording still certifies its own
      provenance: corrupting `recorded.runtime.version` alone passes every test
      and permanently disables the byte-identity check. The binding to
      `validation/cycle296-environment-lock.json` that closes this is in PR #250
      and is not merged. Tick when #250 lands.
- [x] **No unresolved import/schema failures on latest main.**
      `2d6fa10e`: every module under `src/brahma`, `src/council`, `src/mahesh`,
      `src/vishnu`, `src/simulation` imports cleanly; every tracked `.json` and
      `.yaml` parses. Corroborated by the council audit
      `current_main_import_schema: PASS`.

Phase 1 is not complete until all exit gates pass. Three gates above are ticked
on measured evidence that was previously unrecorded; two remain open, and the
feasibility gate is explicitly partial rather than either `[x]` or `[ ]`,
because neither was accurate.

Gates are necessary, not sufficient: the remaining work items above still gate
Phase 1 independently, Vishnu is `NOT_GRANTED` and Mahesh is `DIGITAL_ONLY`.
