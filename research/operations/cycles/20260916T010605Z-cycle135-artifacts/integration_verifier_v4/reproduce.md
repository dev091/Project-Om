# Cycle135 verifier-v4 evidence publication reproduction

Run `PYTHONPATH=. python -m unittest -v test_manifest_v4.py` from this directory. The eight tests cover valid single-value JSON, exact frozen-tree blob identities, byte/SHA-256 binding, real one-byte LF framing, and rejection of the three Cycle134 publication failure classes.

The branch parent is the frozen rejected PR #63 head. Cycle135 does not alter verifier-v3 implementation code. Its prior 988/988 functional evidence remains exact-parent lineage evidence and is not counted as a new execution. Independent reviewers must rerun the verifier and validate this manifest against the frozen Cycle135 payload tree.
