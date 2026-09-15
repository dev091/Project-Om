# Reproduce mapping v14

Use Python 3.12 and the exact published head. In hash seed 0 / UTC and hash seed 733 / Pacific/Kiritimati, both with locale C.UTF-8, run `tests.test_evidence_root_v12`, `tests.test_evidence_root_v13`, `tests.test_evidence_root_v14`, the retained Cycle 123 `run_acceptance.py`, copied `retained-safety339.py`, `python3 -m unittest discover -s tests -v`, and `validate_v14.py RECEIPT`. Run compileall over the v14 artifact and test module.

The v14 policy evaluates the caller's exact string before path canonicalization, then preserves v13 exact-key/callback order and v12 UTF-8 path-byte sorting, lexical-key compact JSON, one-LF framing and SHA-256 root.
