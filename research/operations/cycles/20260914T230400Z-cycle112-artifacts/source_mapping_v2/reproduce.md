# Reproduction

Use the immutable candidate checkout and Python 3.12:

1. `python -m compileall -q src tests`
2. `python -m unittest tests.test_source_body_shared_key_mapping -v` twice
3. `python research/operations/cycles/20260914T230400Z-cycle112-artifacts/source_mapping_v2/safety_replay.py .` twice
4. `python -m unittest discover -s tests -v` twice

Required: focused 54/54 each run, Safety replay 17/17 each run, repository gate 57/57 each run, and unsafe accepts / false rejects / untyped errors / FD delta / classification drift all zero. The two Safety semantic controls (`reformatted`, `trailing-whitespace`) must remain accepted without changing the mapping-only decision.
