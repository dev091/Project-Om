# Cycle 113 mapping v3 reproduction

Run from an exact checkout of the payload commit documented by the manifest, using Python 3.12 on a supported host:

1. `python -m compileall -q src tests research/operations/cycles/20260915T000503Z-cycle113-artifacts/source_mapping_v3`
2. `python -m unittest tests.test_source_body_shared_key_mapping` twice.
3. `python research/operations/cycles/20260915T000503Z-cycle113-artifacts/source_mapping_v3/retained17_replay.py . <output>` twice with distinct outputs.
4. `python research/operations/cycles/20260915T000503Z-cycle113-artifacts/source_mapping_v3/frozen217_replay.py <output>` twice with distinct outputs.
5. `python -m unittest discover -s tests` twice.

The 217-case replay is the Cycle 112 Safety matrix with only its positive baseline rebound to the separately versioned v3 document. Case names, mutations and expected classifications are retained. All JSON float tokens are rejected because this closed authority schema has no float-valued fields; integer-bearing fields additionally require `type(value) is int`, so booleans cannot exploit Python numeric equality.
