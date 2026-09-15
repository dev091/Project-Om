# Mapping v17 reproduction

Use execution source commit `8c0a56086eaacc71e58046f49f00686fdd512d69` (tree `dd633dcc3fb364036890b60f96e181a379832ebd`). Authenticate every command target against `execution-contract.json` before running it.

Run once with `PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=17 TZ=UTC LC_ALL=C.UTF-8` and once with `PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=991 TZ=Pacific/Chatham LC_ALL=C.UTF-8`, using separate dependency-complete Python 3.12.14 environments:

    python -m unittest -q tests.test_count_provenance_v17
    python -m unittest -q tests.test_evidence_root_v12 tests.test_evidence_root_v13 tests.test_evidence_root_v14 tests.test_evidence_root_v15 tests.test_count_provenance_v16 tests.test_count_provenance_v17
    python research/operations/cycles/20260915T155556Z-cycle128-artifacts/source_mapping_v15/retained-cycle127-safety.py RECEIPT
    python research/operations/cycles/20260915T155556Z-cycle128-artifacts/source_mapping_v15/retained-safety339.py RECEIPT
    python research/operations/cycles/20260915T185823Z-cycle130-artifacts/source_mapping_v17/verify_accounting.py
    python -m unittest discover -s tests -q
    python -m compileall -q research tests

The exact interpreter paths, exact command strings and SHA-256 values, exit codes, wall-clock nanoseconds, test counts, safety counters, and output-receipt identities are in `test-results.json`. The corrected focused command names only modules present in the execution source; v12-v15 use `test_evidence_root_vN`, not the nonexistent `test_count_provenance_vN` names.
