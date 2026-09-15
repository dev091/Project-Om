# Reproduce mapping v7 candidate

Use the exact candidate head and manifest published on its draft PR. Run with Python 3.12, `PYTHONHASHSEED=0`, `TZ=UTC`, and `LC_ALL=C.UTF-8`.

1. Verify every manifest payload against its exact Git tree entry, blob SHA-1, byte count and SHA-256; recompute the sorted complete-line payload root with the sealed manifest excluded.
2. Run `python -m compileall -q src tests research/operations/cycles/20260915T055505Z-cycle119-artifacts/source_mapping_v7`.
3. Run `python -m unittest tests.test_source_body_shared_key_mapping`.
4. Run `run_acceptance.py` twice; each run must report the supplied 2,180 executions and repository 62/62 with zero mismatch.
5. Run `frozen235_replay.py` twice and `retained_metrology31_replay.py` twice. Each pair must be byte-identical and report 235/235 and 31/31 respectively.

Any identity mismatch, unsafe accept, false reject, untyped error, wrong-type hash call, FD growth or drift falsifies this candidate. Do not promote mappings, acquisitions, source bodies, Safety, Metrology or Phase 1 from implementer evidence.
