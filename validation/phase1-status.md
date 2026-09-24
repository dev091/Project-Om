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

- [x] Populate decomposition nodes from evidence-backed domain adapters rather
      than unresolved placeholders.
      `BrahmaEngine` now passes its `evidence_index` and `level_charters`
      through to `build_multiscale_graph`, so a chartered level with
      substantive support resolves on the production path. Before this the
      machinery existed and nothing reached it: `plan()` called
      `build_multiscale_graph(request)` with neither, and `LevelCharter` was
      referenced nowhere in `src/`.
      `src/council/seeds.py:level_charters_for` derives a charter from the
      Council: the level -> claim mapping is declared, because nobody can
      derive which claim describes which level, and the *team* is looked up
      via `owner_of`, because ownership is declared in a charter and must
      never be read out of a claim's text.
      **What this does not mean.** A default kernel still resolves 0/8: with
      no index and no charters the graph is byte-for-byte what it was, which
      is pinned by a provenance fingerprint recorded before the change
      (`eb08a738...`). Resolution is available, not automatic, and a resolved
      node stays SPECULATIVE -- it cites a claim and a source, which is a
      different and lesser thing than having been demonstrated.
- [x] Integrate Council evidence ledger directly into blueprint claims.
      Landed as R2 (#255): `src/brahma/evidence_adapter.py` resolves each
      record's declared `claim_ids`/`source_ids` against `EvidenceIndex`, and
      `BrahmaEngine` consumes it. Merged on a review that returned
      APPROVE_WITH_FINDINGS with no blocking defect — from a review agent of
      the authoring session, not an outside gate.
- [x] Add dedicated assumption/contradiction ledgers with stable IDs and source links.
      Landed as R3 (#253): `assumption_id`, `contradiction_id`, `claim_ids`,
      `source_ids` on the records, with `EvidenceLedger` over them.
- [~] Add evidence-backed pathway generators for the first safe benchmark.
      `src/brahma/generation.py` generates from supplied seeds within a
      declared kalpa, and `BrahmaEngine` now uses it. Still partial: the seeds
      are supplied by the caller, so nothing yet derives a pathway from domain
      evidence. With no generator attached the kernel returns `[]` and now
      records why.
- [x] Add resource/energy accounting schema and conservative estimator interface.
      Landed as R5 (#254): `src/brahma/resources.py`, nine scored dimensions,
      Decimal arithmetic with an `Inexact` trap.
- [ ] Freeze v0.1 contracts after CI and schema review.

## Exit gates

Each gate below names the revision and artifact it was checked against. A gate
is ticked only when that evidence exists and was re-run, not when the code
merely appears to exist.

- [x] **Core CI green on latest Phase 1 commit.**
      Re-verified on `5fe7f47d` (PR #256 head): check run `core-tests`,
      workflow run `36019714972`, conclusion `success`,
      2026-09-24T15:22:54Z.
      **This citation lags by exactly the commit that writes it**, and there
      is no way around that: a document cannot name the hash it is part of.
      What makes it checkable rather than a promise is that every commit
      after `5fe7f47d` on this branch touches only this file — verifiable
      from the diff — and the live result is on PR #256 either way. Every
      other gate here is now checked by `tests/test_tree_integrity.py` on
      whatever tree is present, precisely so this is the only one left with
      this problem.
      That job runs `python -m unittest discover -s tests -p 'test_*.py'` on
      CPython **3.12.14** — the whole suite on the pinned interpreter, not a
      subset, which is what makes this gate worth anything.
      It is the **only** check on this repository. Green here means the suite
      passes; it does not mean anything was reviewed.
      *Previously recorded against `bc99caed` while `main` had moved to
      `a5af336a`. The note said "re-verify on each new main commit" and
      nobody did, so a ticked gate was stale — a false pass, which is the
      same defect as a stale open item and harder to notice.*
- [x] **Canonical request and blueprint schemas implemented.**
      `src/brahma/schemas.py` — `BrahmaResearchRequest`, `BrahmaResearchBlueprint`.
- [x] **Multiscale decomposition contract implemented.**
      `src/brahma/decomposition.py`, eight-level `LEVELS`. The council audit
      recorded `structural_decomposition: PASS_STRUCTURE_ONLY_0/8_EVIDENCE`
      when the nodes could not be backed at all. They can now: a chartered
      level with substantive support resolves through `plan()`. A kernel
      given no index still resolves 0/8, so the audit line remains true of
      the default and false as a statement about the contract.
- [x] **Feasibility classification is fail-closed — both halves.**
      Two statements were in conflict here: this file recorded `[x]` while
      `phase1-exit-gate-truth-audit-cycle141-1` recorded `fail_closed_feasibility: REJECT`.
      Both were describing different halves. Re-measured directly against
      `src/brahma/feasibility.py` on `9aae8a45`:

      - Aggregation **is** fail-closed. `classify_blueprint([])` returns
        `SPECULATIVE`, and a mixed set returns the most conservative member
        (`DEMONSTRATED` + `SPECULATIVE` -> `SPECULATIVE`). Absence of evidence
        is never read as feasibility.
      - The input claim **is now** validated. `CandidatePathway.__post_init__`
        refuses any state above `SPECULATIVE` unless at least one assumption
        carries a `source_id`. Verified on `b708d46c` + this change:

            bare DEMONSTRATED (zero sources)  ->  REFUSED
            DEMONSTRATED + linked source      ->  DEMONSTRATED
            empty set                         ->  SPECULATIVE
            DEMONSTRATED + SPECULATIVE        ->  SPECULATIVE

      It refuses at construction rather than downgrading at classification.
      A silent downgrade would leave the false claim in the record and answer
      a different question than the caller asked; refusing fails at the point
      the claim is made. Pinned by `tests/test_evidence_state_enforcement.py`
      and by six mutations, all of which turn the suite red — including the
      downgrade-instead-of-raise variant.

      The linkage uses R3's `ResearchAssumption.source_ids`, already on main,
      so the rule did not need R2's evidence index.

      **Scope, stated plainly: this closes an *unlinked* claim, not an
      unverified one.** Resolving a `SRC:` id proves somebody registered a
      record under that name — nothing about the source's existence,
      retrieval, authenticity or correctness. PR #255 adds the attestation
      levels that separate a bare identifier from an authenticated body, and
      `state_overreach()`, which measures whether the cited evidence actually
      supports the asserted grade. Until #255 lands, a linked source is a
      label. That is a real limit on what this gate now means.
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
      Re-run on `fa24cc16`: **40/40** modules under `src/` import cleanly and
      **18/18** tracked `.json` and `.yaml` files parse. Zero failures in
      either sweep.
      *Previously recorded against `9aae8a45`, which was neither current
      `main` nor the branch head when it was read.*

**Eleven of thirteen items pass on re-run evidence, verified against the
current tree rather than carried forward.** One is partial (`[~]`) and one is
open (`[ ]`).

The count said "all seven exit gates" until this revision, from when there
were seven. Correcting it to "eleven of twelve" was also wrong: it skipped
the `[~]` item entirely, so a partial read as if it did not exist. Both
errors are the same one — a summary that does not move when its list does.
`tests/test_tree_integrity.py` now asserts this sentence against the actual
checkbox counts, so it cannot drift again.

**Phase 1 is still not complete.** The gates are necessary, not sufficient,
and two remaining work items are independently blocking:

1. **Nothing derives a pathway from domain evidence.** `src/brahma/generation.py`
   generates within a declared kalpa and `BrahmaEngine` uses it, but the
   seeds are supplied by the caller. With no generator attached the kernel
   returns `[]` and now records why. This is the `[~]` item above.
2. **The v0.1 contract freeze has not happened.** An authority decision, not
   code.

*Previously this list had three entries and led with "decomposition nodes
are not evidence-backed". That closed when `BrahmaEngine` began passing its
index and charters through, and the entry survived the change — a stale
blocker, which reads as more work outstanding than there is and is the mirror
of a stale gate reading as less.*

And two authority facts constrain what any of this can mean: Vishnu is
`NOT_GRANTED` and Mahesh is `DIGITAL_ONLY`. That is why the feasibility
engine's `safety` dimension is permanently `UNKNOWN`, and therefore why
`is_feasible` is unreachable at Brahma v0 by construction. No green gate
changes that.
