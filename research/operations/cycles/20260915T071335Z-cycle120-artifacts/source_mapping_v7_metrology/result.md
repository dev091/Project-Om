# Cycle 120 — PR #49 source-mapping v7 independent metrology review

- Task: `P1-M01 / phase1-source-body-shared-key-mapping-v7-metrology-1`
- Team / role: `metrology_verification::reproducibility_reviewer`
- Runtime ID: `/root/cycle120_pr49_metrology`
- Frozen target: PR #49 head `85e3e8a394c23c7c1af77609e3a9d97614394731`, tree `a56e7f61fb740b211b464d5fcb431e3d65183ce9`
- Payload commit / tree: `3b0246eabad5579c5c7953a545bbbe80d10264ec` / `ba533396517350e82edcccfaaa12030493ebb16b`
- Target manifest blob: `f5bbf647f8d88046fa183d273dcb768dba82eb00`
- Target source: `src/council/source_mapping.py`, blob `3731ee8e85860c922b66107e0f83fbe474ff2e4e`

## Verdict

`PASS_BOUNDED_CANONICAL_REPRODUCIBILITY_WITH_DOCUMENTATION_CORRECTION`

The exact target, its 51-file eligible set, every declared payload blob/byte count/SHA-256, and the manifest were independently authenticated. The sorted 10,788-byte root preimage recomputed twice (including shuffled input order) to `5fdeb2245eba98e2232eb0a8505734ddf8698e161f763d47c87dc4e73ac57cc6`.

All supplied and retained matrices replayed without unsafe accepts, false rejects, untyped errors, wrong-type hash calls, file-descriptor drift, outcome drift, or classification drift. The actual replay total is **2,714/2,714**, not the documented 2,712: the repository gate executes 63 tests per run, although `test-results.json`, `result.json`, and the manifest say 62 per run. This is retained as `C120-MET-001`; it does not alter any test outcome or the authenticated payload root.

Fresh metrology checks were 26/26 across four repository roots/environments, plus 200 canonical validations per environment (800 total). The canonical receipt was byte-identical in all four runs, SHA-256 `96c18f4dccd8e66046a7e2fb9e9b7cae3244ec5c732ee623432780152b22b014`. A full 63-test repository gate also passed from a checkout path containing spaces.

## Correction `C120-MET-001`

- Supplied repository gate: documented `62/62 x2`; observed and authenticated `63/63 x2`.
- Supplied acceptance aggregate: documented 2,180; arithmetic and logs give 2,182.
- Review aggregate after frozen 235-case Safety replay twice and retained 31-case Metrology replay twice: documented 2,712; corrected 2,714.
- Cause: `run_acceptance.py` hardcodes the repository-gate count and aggregate instead of deriving them from the two gate logs.
- Required integration handling: preserve the v7 code result, but correct these three documentation fields before integration or downstream citation.

## Boundary

This is a reproducibility decision for the frozen PR #49 mapping candidate only. It is not a Safety decision and does not authenticate or publish any source body. Explicit mappings remain candidate-only; first acquisitions, independent second acquisitions, and authenticated bodies remain 0/4. No merge, promotion, or source-body publication was performed.
