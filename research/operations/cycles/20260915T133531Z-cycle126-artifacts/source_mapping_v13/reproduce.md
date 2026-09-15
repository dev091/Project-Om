# Reproduce mapping v13

Use Python 3.12 with bounded commands. Run `tests.test_evidence_root_v12`, `tests.test_evidence_root_v13`, the retained Cycle 123 `run_acceptance.py`, the copied retained Safety 339-case harness, repository unittest discovery, and `validate_v13.py` in both recorded environments: hash seed 0 / UTC and hash seed 17 / Pacific/Kiritimati, both with locale C.UTF-8.

The v13 boundary iterates an exact dict's raw keys and requires `type(key) is str` before set construction, equality, required-field lookup, or any target-side hash. It then preserves v12's validation, exact UTF-8 path-byte ordering, lexical-key compact JSON, one-LF framing, and SHA-256 root.
