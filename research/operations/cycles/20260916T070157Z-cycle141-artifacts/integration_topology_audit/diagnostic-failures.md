# Retained diagnostic failures

1. Pre-existing scratch checkout was incomplete: `fatal: unable to read tree 77a2019b0210b26c2eb4aee233baca2e9785d079`. It was not repaired or used as authority.
2. `AGENTS.md` at PR1 exact head returned 404 and is absent from its recursive tree. No file was reconstructed. PR2's AGENTS.md is exact in PR3 and PR70.
3. No test suite ran in this topology-only audit. Test inventories came from exact blobs; Cycle140 run counts came from immutable result/manifests.
