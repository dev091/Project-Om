# Cycle 114 independent mapping v4 Safety reproduction

Review immutable PR #43 head `f54852a122b43c4d3f50c3d2bb303761a9e69899` and authenticate its tree, parent, candidate manifest blob and all 23 payload identities before execution.

From an exact checkout with Python 3.12:

1. Run `python -m unittest tests.test_source_body_shared_key_mapping` twice.
2. Run the candidate retained-17, frozen-217 and frozen-295 replay programs twice each.
3. Run the candidate eight-case pre-hash probe.
4. Run `python -m unittest discover -s tests` twice in a supported dependency environment.
5. Run `python fresh_safety_harness.py fresh-run-1.json` and repeat to `fresh-run-2.json`.
6. Compare receipt hashes and inspect every mismatch.

Expected preserved result: both fresh receipts have SHA-256 `5023b0672cb799482d424921a1c58c90acd758328356308aadca2ffd7f98a691`. Each has 252 cases, 3 unsafe accepts and 7 untyped errors, all at public `git_blob_sha1(raw)`. The candidate must therefore remain rejected and Metrology must remain blocked.
