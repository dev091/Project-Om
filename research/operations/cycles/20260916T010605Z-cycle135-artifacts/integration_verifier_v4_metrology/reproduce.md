# Cycle135 PR #64 independent Metrology reproduction

Authenticate the open draft PR head `15fbaf8551b5fadcff86d41186d788e69e26066a`. Confirm the two-commit chain `PR63 rejected head -> payload commit -> manifest-last head`, then read blob `059f481177ac082c831e21582463736944364ce3` and all 12 declared payload blobs from tree `1aedfb2477b349a9afeb9af6ac8eee5b354d1275`.

Run `python -m unittest -v test_manifest_v4.py` and `python -m unittest -v fresh_publication_metrology.py` in two environment matrices. Recompute Git blob IDs as SHA-1 over `blob <length> NUL || bytes`; recompute byte counts, SHA-256, compact lexical-key JSON lines, UTF-8 path ordering, one-byte-LF preimage length and root.

The exact published manifest itself passes. The candidate `verify_manifest` function must additionally be challenged with an extra real LF, a duplicate path with recomputed root, an omitted payload with recomputed count/root, and an unsorted record list. PR #64 accepts all four contradictory forms per environment; this is the blocking rejection.

Verifier-v3 implementation code is unchanged from PR #63, so the 494-test functional set was freshly replayed in each environment (988 total), plus compileall and real-Git replay. These are Cycle135 executions, distinct from inherited Cycle134 receipts.
