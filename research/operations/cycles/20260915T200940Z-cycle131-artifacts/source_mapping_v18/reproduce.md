# Reproduce Cycle131 v18

Check out execution source commit `5e7b0c4aad1830a5ff009141c9eea327624ccef3`.
For the historical gate and inventory, separately check out commit
`921081973d39c380ccfdd92c2edb98348bd89d89` and verify its root tree is
`6cb7a9efed0f63046c3c2c54588d635ea498d204` and its `tests` tree is
`6900dbc40b2a45bd7322dde138179c5b6730821c`.

Run with `PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=131 LC_ALL=C.UTF-8 TZ=UTC`:

```text
python3 -m unittest discover -s tests -q
python3 -m unittest -q tests.test_count_provenance_v18
python3 research/operations/cycles/20260915T200940Z-cycle131-artifacts/source_mapping_v18/verify_accounting.py
python3 research/operations/cycles/20260915T200940Z-cycle131-artifacts/source_mapping_v18/retained-cycle130-safety470.py . /tmp/cycle131-safety.json
python3 research/operations/cycles/20260915T200940Z-cycle131-artifacts/source_mapping_v18/retained-cycle130-metrology104.py . HISTORICAL_TESTS /tmp/cycle131-metrology.json
python3 -m compileall -q research tests
```

From the historical checkout, run `python3 -m unittest discover -s tests -q`
twice and regenerate the inventory with `build_test_inventory.py tests OUTPUT`.
The output must byte-match `test-inventory.json` and report 143 definitions.
