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
- Integrate Council evidence ledger directly into blueprint claims.
- Add dedicated assumption/contradiction ledgers with stable IDs and source links.
- Add evidence-backed pathway generators for the first safe benchmark.
- Add resource/energy accounting schema and conservative estimator interface.
- Create a stored first-benchmark manifest and reproducible expected-output assertions.
- Freeze v0.1 contracts after CI and schema review.

## Exit gates

- [ ] Core CI green on latest Phase 1 commit.
- [x] Canonical request and blueprint schemas implemented.
- [x] Multiscale decomposition contract implemented.
- [x] Feasibility classification is fail-closed.
- [x] Provenance fingerprint implemented.
- [ ] First safe benchmark reproducible from a stored manifest.
- [ ] No unresolved import/schema failures on latest main.

Phase 1 is not complete until all exit gates pass.
