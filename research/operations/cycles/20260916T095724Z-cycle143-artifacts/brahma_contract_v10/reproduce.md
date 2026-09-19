# Reproduce Cycle143 Brahma contract-v10

Use an ordinary self-contained checkout at the published candidate head. Materialize the exact PR22 target and operations authority described in `authentication.json`; do not substitute caller bytes or a mutable worktree as authority.

Run twice:

```text
python3 -m unittest -v tests.test_brahma_contract_v10
python3 -m unittest -v tests.test_brahma_safe_water_contract tests.test_brahma_contract_v9 tests.test_brahma_contract_v10 tests.test_brahma_phase1 tests.test_water_reference tests.test_evidence_contract
python3 -m unittest -v tests.test_council_startup
python3 -m unittest discover -s tests -v
python3 -m compileall -q src tests
python3 -m src.simulation.water_reference
cmp <water-output> research/cycles/2026-09-10-water-reference-output.json
```

The retained replay and fresh probe outputs are stored beneath `replays/`, `pre-fix/` and `post-fix/`. No network retrieval, paid API, deployment, physical action or source-body substitution is part of this reproduction.
