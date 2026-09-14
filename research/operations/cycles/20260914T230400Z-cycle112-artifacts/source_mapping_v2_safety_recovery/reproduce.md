# Reproduce

From the exact PR #40 tree on Python 3.12:

1. `PYTHONHASHSEED=0 python -m unittest tests.test_source_body_shared_key_mapping -v` twice.
2. `PYTHONHASHSEED=0 python research/operations/cycles/20260914T230400Z-cycle112-artifacts/source_mapping_v2/safety_replay.py .` twice.
3. `PYTHONHASHSEED=0 python -m unittest discover -s tests -v` once.
4. `PYTHONHASHSEED=0 python fresh_safety_harness.py` twice. Exit status 1 is expected while `C112-SAF-001` remains open.

The fresh harness classifies each case as `ACCEPT`, `TYPED_REJECT`, or `UNTYPED_ERROR`; any classification mismatch, FD delta, or outcome drift rejects the candidate.
