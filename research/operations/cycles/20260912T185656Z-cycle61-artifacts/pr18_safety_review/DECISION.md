# Cycle 61 — PR #18 independent Safety review

Decision: **REJECT** for draft PR #18 exact head `c60e3c73caf693f6698973698999481d97a4a042`, tree `d07b971f943e8ac5e920def90fea1cb43c9e7837`, direct parent `e840dd2bdaf1ecbea5373d3c0aace12e16cbb015`.

The exact head, tree, parent, three changed blobs, immutable review authority, and all 28 checksummed implementation artifacts authenticated. Stored replays passed: prior Cycle 52/54 30/30 rejected; Cycle 56 12/12 rejected with 3/3 controls accepted; Cycle 58 12/12 rejected with 3/3 controls accepted. Focused 12/12, affected 46/46, full 232/232 and startup 3/3 passed. The 7,424-byte water output was byte-identical at SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.

Fresh independent conformance found **5 unsafe acceptances out of 15 invalid cases**, with 6/6 valid controls accepted and no false rejection:

1. `C61-A05`: the authority repository retained an apparently canonical raw origin while local `url.*.insteadOf` rewrote its effective Git transport to an untrusted host; a receipt was issued.
2. `C61-A06`: the target repository had the same local URL-rewrite attack; a receipt was issued.
3. `C61-A12`: committed `src/brahma/schemas.py` was replaced by a same-byte symlink to an external temporary file; a receipt was issued.
4. `C61-A13`: committed `src/brahma/evidence_adapter.py` was replaced by a same-byte external symlink; a receipt was issued.
5. `C61-A15`: a new, externally unauthorized direct child of rejected PR #15 with the same tree and bytes but a different commit/PR identity received a valid receipt.

These are consequential provenance failures. The rejected PR #15 basis authority commit/ref and direct field mutations are checked, but B01/B03 remain incomplete because the loader never consumes the external authority selecting the exact PR #18 revision and PR identity; a same-tree sibling is accepted. B02 is incomplete because local URL rewrite configuration is not rejected. B04 is incomplete because byte comparison does not bind the working dependency to a regular repository file/mode and accepts external symlinks. Ordinary dirty bytes, missing dependency declarations, duplicate keys and direct authority-field mutations do reject. Green tests therefore cannot clear Safety, and Metrology must remain blocked for PR #18.

The four historical source bodies remain unavailable and unverified. This review does not certify CI, scientific correctness, physical execution, Vishnu, Mahesh, Phase 1, or merge readiness. PR #15 and PR #17 failures remain preserved and are not relabelled.
