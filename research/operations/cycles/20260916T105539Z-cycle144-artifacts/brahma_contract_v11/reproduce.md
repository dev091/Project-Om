# Reproduce Cycle144 Brahma contract-v11

Use an ordinary self-contained checkout at the published candidate head. The
candidate is based on exact PR #72 head
`a96abaa8d78be778b932f1052919a71ae0663a84`; do not substitute caller-provided
bytes or a mutable ref for repository identities.

Run twice:

```text
python3 -m unittest -v tests.test_artifact_manifest_contract_v11 tests.test_brahma_contract_v10
python3 -m unittest -v tests.test_brahma_safe_water_contract tests.test_brahma_contract_v9 tests.test_brahma_contract_v10 tests.test_artifact_manifest_contract_v11 tests.test_brahma_phase1 tests.test_water_reference tests.test_evidence_contract
python3 -m unittest -v tests.test_council_startup
python3 -m unittest discover -s tests -v
python3 -m compileall -q src tests
python3 -m src.simulation.water_reference
```

Parse the published artifact manifest with duplicate-key rejection. For every
payload, read exact candidate bytes, recompute byte length and SHA-256, and
recompute Git SHA-1 from `b"blob " + ascii(length) + b"\0" + bytes`. Recompute
the root from sorted compact canonical JSON records, each followed by one real LF.
Compare the changed-path inventory to the repository tree and PR #72 base. The
manifest itself is the manifest-last commit and is therefore excluded from its
payload and changed-path inventories.

No network retrieval, paid API, deployment, physical action or source-body
substitution is part of this reproduction.
