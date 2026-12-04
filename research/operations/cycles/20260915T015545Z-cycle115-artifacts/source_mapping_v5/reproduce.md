# Reproduce Cycle 115 mapping v5

Use the exact repository tree from the candidate payload commit. Run Python compileall, `tests.test_source_body_shared_key_mapping` twice, then the retained 17-, frozen 217-, 295- and 252-case replay scripts twice. Run `prehash_boundary_probe.py` and require 18 typed rejections with no SHA-1/SHA-256 calls. Finally run `python -m unittest discover -s tests -v` twice in the recorded supported dependency environment.

Acceptance requires all 1,908 executions to pass, repeated receipts to be byte-identical, and unsafe accepts, false rejects, untyped errors, FD delta, outcome drift, classification drift and wrong-type hash calls all to be zero. The default host's missing-`fastapi` result is a retained dependency failure, not a passing repository gate.

This is mapping-only evidence. It does not authenticate or publish source bodies and cannot promote Phase 1, Vishnu, Mahesh, Safety, Metrology or freeze gates.
