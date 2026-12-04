# Cycle 114 mapping v4 reproduction

From an exact checkout of the manifest payload commit, using the documented Python 3.12 supported environment:

1. `python -m compileall -q src tests research/operations/cycles/20260915T010331Z-cycle114-artifacts/source_mapping_v4`
2. `python -m unittest tests.test_source_body_shared_key_mapping` twice.
3. `python research/operations/cycles/20260915T010331Z-cycle114-artifacts/source_mapping_v4/retained17_replay.py . <output>` twice.
4. `python research/operations/cycles/20260915T010331Z-cycle114-artifacts/source_mapping_v4/frozen217_replay.py <output>` twice.
5. `python research/operations/cycles/20260915T010331Z-cycle114-artifacts/source_mapping_v4/fresh295_replay.py <output>` twice.
6. `python research/operations/cycles/20260915T010331Z-cycle114-artifacts/source_mapping_v4/prehash_boundary_probe.py <output>`.
7. `python -m unittest discover -s tests` twice.

Require all suites to pass; repeated receipts must be byte-identical; unsafe accepts, false rejects, untyped errors, FD delta, and outcome/classification drift must be zero. The pre-hash probe must report zero wrong-type arguments reaching SHA-256.
