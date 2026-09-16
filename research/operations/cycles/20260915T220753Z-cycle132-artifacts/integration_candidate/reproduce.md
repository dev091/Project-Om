# Cycle 132 isolated integration reproduction

Fetch the frozen draft-PR head, verify its commit and tree against the PR, and use a fresh checkout. Python 3.12 is the supported host used here.

1. Create a fresh virtual environment and install the existing bounded ranges with `python -m pip install -r requirements.txt`.
2. Run `python -m compileall -q src research/operations/cycles/20260915T045542Z-cycle118-artifacts/root_contract_v4 research/operations/cycles/20260915T200940Z-cycle131-artifacts/source_mapping_v18`.
3. Run `python -m unittest -v tests.test_phase1_combined tests.test_phase1_parallel_combined tests.test_workbench tests.test_source_body_shared_key_mapping tests.test_count_provenance_v18`.
4. Run `python research/operations/cycles/20260915T045542Z-cycle118-artifacts/root_contract_v4/test_root_contract_v4.py -v`.
5. Run `python -m unittest -v tests.test_council_startup`.
6. Run `python -m unittest discover -s tests -p 'test_*.py' -v`.
7. Recompute Git blob IDs and SHA-256 for every `source-map.json` entry and compare with its exact selected source tree.
8. Recompute the artifact manifest root as SHA-256 of compact lexical-key JSON entry lines sorted by UTF-8 path bytes.

The checkout is a software/research integration candidate only. Missing external source-body acquisitions remain 0/4; no promotion, physical execution, solver certification or Phase 1 completion follows from green tests.
