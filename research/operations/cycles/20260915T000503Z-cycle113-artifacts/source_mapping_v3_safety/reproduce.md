# Reproduction

Run from an exact checkout of PR #42 head `e46a7f86bad39ebe968914556e2907361ea3ea3e` with this review directory present at `research/operations/cycles/20260915T000503Z-cycle113-artifacts/source_mapping_v3_safety/`.

1. `python authenticate_candidate.py` — expected nonzero because declared and independently recomputed payload roots differ.
2. `python -m compileall -q src tests research/operations/cycles/20260915T000503Z-cycle113-artifacts/source_mapping_v3`
3. Run `python -m unittest tests.test_source_body_shared_key_mapping` twice.
4. Run the retained-17 and frozen-217 candidate replays twice each.
5. Run `python -m unittest discover -s tests` twice.
6. Run `python fresh_safety_harness.py fresh-run-1.json` and `fresh-run-2.json`; each must exit 1 with 21 untyped errors and identical receipt `c0387e08...`.
7. Run `python prehash_boundary_probe.py`; six of six wrong-type bytes-like inputs reach SHA-256 before typed rejection.

The harness performs no network access, source-body acquisition, publication, deployment, or gate promotion.
