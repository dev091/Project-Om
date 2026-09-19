# Phase 1: supported bounded benchmark candidate

## Scope and prior accepted software

This successor builds on PR89 `b260c839bbe0c62ef8848c330a44b57a6d221557`.
Cycle158's operations receipt records bounded Safety/Metrology PASS for that
head, not for the code added here. No main merge or phase completion is claimed.

## Concurrent PR90 reconciliation

The existing PR90 preview at b423956b8237ca232d3bd3a59681ae397644edea was
published during development. Its preview, rational checker, request, tests and
history are retained in this same workstream, not a competing PR. The two context
guard files are byte-identical and counted once. The canonical route below adds
validated core schema objects and a BrahmaEngine entry point; the existing
`python -m src.brahma.phase1` preview and explicit non-acceptance exit remain.
Both are unprivileged analytical outputs; neither closes the historical
EvidencePackageReceipt or scientific acceptance gates. The old preview-only
auditor remains an immutable historical check. Both CI paths now invoke the
explicit combined-delta auditor.

## Executable entry point

From a clean, inspected checkout with declared dependencies installed:

```sh
python -m src.brahma.phase1_benchmark --request benchmarks/phase1_safe_water_request.json
```

API: `BrahmaEngine(code_revision=<exact SHA>).plan_benchmark(request_json_bytes)`.
The CLI verifies a clean tracked checkout and binds its Git revision. An API
caller's revision string alone is NOT repository authentication or authority.

The only supported request is a digital analytical endpoint for one mole of
liquid H2O, at 298.15 K / 1 bar, using existing H2/O2 feedstock. Other targets,
physical execution, undeclared fields or resolved-isotope claims reject; no
fallback guesses a pathway. Generic `plan()` deliberately stays conservative.

The path uses the existing analytical evaluator and existing canonical request,
blueprint, decomposition, pathway, assumption, contradiction and uncertainty
classes. It outputs eight linked scales, one non-operational analytical pathway,
three traceable claims/four source identities, twelve stable assumption records,
an OPEN source-evidence contradiction, a resource ledger, explicit unknowns,
numerical verification, and recomputable blueprint/run fingerprints.

This is an unprivileged **candidate**, not a replacement that bypasses the
historical `SafeWaterBrahmaEngine` authority protocol. That protocol is pinned to
PR22 and still cannot mint a current-head receipt merely from a renamed branch.
It is preserved byte-for-byte. This new route does not mint any such receipt.
No bare object is promoted above SPECULATIVE project-evidence status, which is
not a claim that ordinary water chemistry itself is scientifically speculative.

## Vishnu numerical scope

`VishnuEngine.verify_water_accounting(manifest_bytes, report_bytes)` recomputes
atom balances using exact rational arithmetic, conventional mass accounting
using Decimal, and system/surroundings heat signs. It checks the reference
content seal, report linkage/fields, required uncertainty/disclosures and null
unknown energy quantities. It does not call the producer's evaluate function.
This is a separate checking algorithm authored by the same lead, NOT independent
expert review. `passed` refers only to computational accounting. Scientific
acceptance, source authentication, release authority and physical execution all
remain false. The old generic Vishnu `verify()` behavior is unchanged.

## Reproduction and validation

The checked legacy reference output remains unchanged. Run it separately:

```sh
python -m src.simulation.water_reference > /tmp/water.json
cmp /tmp/water.json research/cycles/2026-09-10-water-reference-output.json
python -m unittest tests.test_phase1_benchmark_route tests.test_phase1_candidate tests.test_context_publication -v
python tools/verify_phase1_candidate.py --ref "$(git rev-parse HEAD)"
```

The new delta auditor explicitly starts from reviewed PR89, permits only the
three stated modifications and nineteen combined new files, and preserves every other base
file. Old PR87/88 auditors remain historical exact-donor checks: running them
against an intentionally modified descendant is not the successor acceptance
contract. No historical hashes are rebound to hide a change.

Context bundles are generated with `tools/om_context_reader.py` and validated
with `tools/validate_context_publication.py` before publication. This prevents
mixed snapshot entries even when each individual file hash happens to match.
The guard does not publish automatically or promise continuous freshness.

## Remaining governed work

1. Fresh independent review of the final new SHA and these candidate boundaries.
2. Three WebBook/SRD69 full-body retention holds: an actual documented permissible
   basis or reviewed source alternative. Never fabricate permission or republish
   entire pages merely because text is accessible.
3. Required publisher/independent acquisition evidence for all four source slots;
   new records must not overwrite old 0/4 facts. Current observations are metadata
   only, not those acquisition receipts.
4. Workbench continuity/evaluator-isolation findings: reconcile the intended
   repaired successor; this pass leaves its protocol and records untouched.
5. Scientific acceptance and v0.1 contract freeze, then authorized main integration
   and verification of the resulting main. Digital-only remains intentional.

A real quantum/kinetic solver, general multi-target pathways, paid permanent
workers and physical fabrication are later milestones, not secretly implemented
or made new prerequisites of this bounded Phase1 candidate.
