# Cycle 132 PR #61 independent metrology reproduction

Target the frozen draft PR head `1afbbb64b13bfd4c1859b31a9cb4c07478b2029b` and require tree `2f94fe8b4108f5e7dcdf127402482eee818f886b` before execution.

1. Independently read the PR, Git commits and recursive Git trees for the target, payload, PR3, PR60 and PR48. Confirm the exact ordered parent chain.
2. Recompute every `source-map.json` path against the selected authoritative source tree and the payload tree. Verify exact Git blob SHA-1, mode, byte count, selected commit/tree and `identical_in` set.
3. Recompute every final-tree file locally and require the exact target tree. Confirm that 233 blobs are source-mapped, 21 additional payloads are root-covered and the manifest is the only self-excluded blob.
4. Run `independent_probe.py` without importing the candidate verifier. It checks local SHA-256/Git-blob identities, strict paths/types, duplicate/order rules, the 21-payload root, mutation detection, log framing and exact counts.
5. In each isolated exact-tree checkout run:
   - `python -m compileall -q src research/operations/cycles/20260915T045542Z-cycle118-artifacts/root_contract_v4 research/operations/cycles/20260915T200940Z-cycle131-artifacts/source_mapping_v18`
   - `python -m unittest -v tests.test_phase1_combined tests.test_phase1_parallel_combined tests.test_workbench tests.test_source_body_shared_key_mapping tests.test_count_provenance_v18`
   - `python research/operations/cycles/20260915T045542Z-cycle118-artifacts/root_contract_v4/test_root_contract_v4.py -v`
   - `python -m unittest -v tests.test_council_startup`
   - `python -m unittest discover -s tests -p 'test_*.py' -v`
6. Run the two source-mapping/count suites again with differing hash seed, timezone and locale. Compare normalized test identities and outcomes.

These checks review software/evidence reproducibility only. They do not authenticate missing external bodies, promote a candidate, certify scientific capability or close Phase 1.
