# Cycle 45 — PR #1 manifest-semantics recovery

## Result

`completed` for the bounded implementation task. The patch is published as commit `934fc0194b014b65588191f61ec698ffe1d864d0` on the existing draft PR #1 branch by a non-forced fast-forward from exact base `8d99f1dbeea805234e55cead1e66442d73bac401`. It is not merged or frozen.

## Implemented contract

- Manifest schema and fixed filename advance from v1 to v2.
- Misleading `authority.code_revision` is removed. V2 rejects that legacy field rather than silently migrating it.
- `authority.source_review_revision` has one enforced meaning: it identifies the revision on an explicitly bounded `LOCAL_TEST_CONTROL_NOT_RUNTIME_AUTHENTICATION` entry.
- The loader rejects a review revision not present on such a control. The field cannot attest to the currently importing code, the checkout, or caller-supplied provenance.
- Repository run/source revision, path, SHA-256, Git blob, canonical URL, and byte binding remain unchanged.

## Verification actually run

- `python -m unittest tests.test_pna_contract -v`: 17/17 PASS.
- `PYTHONPATH=. python tests/fixtures/pna/cycle40_review_harness.py`: 55/55 expected; 52 rejects, 3 bounded accepts, zero unsafe accepts/false rejects.
- `PYTHONPATH=. python cycle45_semantics_challenge.py`: Cycle 44 matrix 23/23 expected; 19 rejects, 4 bounded accepts, zero unsafe accepts/false rejects.
- `python -m compileall -q src`: PASS.
- `python -m unittest discover -s tests -p 'test_*.py' -v`: 99/99 PASS locally.
- GitHub Actions run `34674722081`, job `103502402299`, exact head `934fc0194b014b65588191f61ec698ffe1d864d0`: success, 99/99 PASS.
- Safe-water golden JSON remains exact under its invariant comparison test. The positive typed PNA control remains `FRONTIER`, isotope identity `UNRESOLVED`, nuclide balance `NOT_EVALUATED`, and physical execution `false`.

The stored Cycle 40 harness is a behavior replay with historical metadata; exact candidate identity is established separately by the new commit tree/blobs and exact-head CI.

## Files

- `src/brahma/pna_trust.py`: loader/schema semantics and enforced bounded-review relation.
- `src/brahma/pna_trust_manifest.v1.json`: deleted.
- `src/brahma/pna_trust_manifest.v2.json`: versioned manifest with `source_review_revision`.
- `tests/test_pna_contract.py`: legacy-field and unbound-review-revision rejection regressions.

## Unknowns, dissent, and falsifiers

- `UNK:PNA:C45:SOURCE-BODIES:001`: embedded external response bodies remain explicitly unavailable and scientifically unverified; repository evidence-bundle bytes alone do not resolve that.
- `UNK:PNA:C45:ISOTOPE:002`: sample/isotope identity remains `UNRESOLVED`; no nuclide claim is accepted.
- `UNK:PNA:C45:ENERGY:003`: minimum electricity, upstream energy, equipment, yield, purity, kinetics, and emissions remain unknown/null.
- `CON:PNA:C45:SELF-ATTESTATION:001` is resolved only for the misleading field semantics: v2 rejects legacy `code_revision` and requires the renamed review revision to bind a non-runtime-authenticating historical control. This does not authenticate executing code.
- `DIS:PNA:C45:FREEZE:001`: implementation author evidence is not independent review. Vishnu/freeze remain rejected pending fresh Safety and Metrology executions against `934fc0194b014b65588191f61ec698ffe1d864d0`; Mahesh remains digital-only.
- `FAL:PNA:C45:SCHEMA:001`: invalidate this result if v2 accepts `authority.code_revision`, an unbound `source_review_revision`, an altered manifest byte, or an unknown/missing authority field.
- `FAL:PNA:C45:PROVENANCE:002`: invalidate if caller flags, caller-declared hashes, relabeled local bytes, revision/path aliases, or unavailable bodies can produce repository-authenticated provenance.
- `FAL:PNA:C45:REGRESSION:003`: invalidate if any stored 55-case or Cycle 44 23-case expectation regresses, the water golden changes, an unknown receipt promotes to PASS, or exact-head CI fails.

## Gate disposition

Implementation acceptance is bounded software evidence only. Vishnu `REJECT`, freeze `REJECT`, Mahesh `DIGITAL_ONLY`, Phase 1 `IN_PROGRESS`. Fresh independent Safety and Metrology reviews are the next dependency-ordered tasks; PR #3 was not touched.
