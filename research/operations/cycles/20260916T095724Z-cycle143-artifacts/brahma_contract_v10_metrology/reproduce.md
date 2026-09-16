# Reproduce Cycle143 PR72 Metrology review

Use the frozen PR #72 tree `7ee2bb2901fd2801291347157a9bc4d2779643c2`. Authenticate remote PR state, the two-commit topology, exact trees and the manifest-last blob independently.

Run twice:

```text
python -m unittest -v tests.test_brahma_contract_v10
python -m unittest -v tests.test_brahma_safe_water_contract tests.test_brahma_contract_v9 tests.test_brahma_contract_v10 tests.test_brahma_phase1 tests.test_water_reference tests.test_evidence_contract
python -m unittest -v tests.test_council_startup
python -m unittest discover -s tests -v
python -m compileall -q src tests
python -m src.simulation.water_reference
cmp <water-output> research/cycles/2026-09-10-water-reference-output.json
python manifest_probe.py <exact-checkout> <result-json>
```

`manifest_probe.py` first attempts strict JSON parsing of the exact manifest. Its forensic branch removes only the terminal literal `\\n` to quantify the publication defects; that diagnostic repair is never treated as the published contract.

The historical, implementation, independent, Cycle142 Safety and missing-path runners and their exact outputs are retained beside the test logs.
