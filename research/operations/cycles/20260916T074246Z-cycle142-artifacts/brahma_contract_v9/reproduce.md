# Reproduce Cycle142 Brahma contract-v9

Use an ordinary self-contained checkout with no replace refs, alternates, shallow/graft metadata, common-dir or worktree-config redirection. The retained replay scripts require environment variables naming fresh exact PR22 and external-authority checkouts; `commands.log` records the acceptance commands actually run.

Run twice:

```text
python -m unittest tests.test_brahma_safe_water_contract tests.test_brahma_contract_v9 -v
python -m unittest tests.test_brahma_safe_water_contract tests.test_brahma_contract_v9 tests.test_brahma_phase1 tests.test_water_reference tests.test_evidence_contract -v
python -m unittest tests.test_council_startup -v
python -m unittest discover -s tests -v
python -m compileall -q src tests
python -m src.simulation.water_reference
cmp <water-output> research/cycles/2026-09-10-water-reference-output.json
```

The immutable target is PR22 head `7ed090e40f0c3afd0246f72adfc92556e2c6ba39`; the external authority is operations commit `8610c735f62efb7b91f10813ab8f2cfbf6ee5221`. No network retrieval, paid API, deployment, physical action or source-body substitution is part of reproduction.
