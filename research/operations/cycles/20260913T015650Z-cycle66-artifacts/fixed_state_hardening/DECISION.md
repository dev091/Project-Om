# Cycle 66 fixed-state hardening decision

Decision: `FAIL_CLOSED_CANDIDATE_ONLY`.

Draft PR #27 is a one-commit direct child of rejected PR #26. It fixes all production paths and authority identities in code, removes caller-selected roots, clocks, anchor/observation bytes, and optional authentication wiring, and requires an external atomic compare-and-advance before issuing an authenticated receipt. The local journal and seal are only an audit mirror.

The retained Cycle 65 F01-F21 classes, coordinated journal+seal rollback (PR26-M01), and alternate root/public bootstrap (PR26-M02) all reject in the focused suite. The exact published head passed 13/13 focused, 17/17 safe-water, 13/13 water-reference, 3/3 startup, and 250/250 full tests. Two water outputs were byte-identical at 7,424 bytes and SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.

No external monotonic authority exists in repository scope, and none was deployed. The host also denied AF_UNIX server creation with `PermissionError: [Errno 1] Operation not permitted`; tests therefore use an explicit in-process compare-and-advance double. Production is intentionally fail closed when the fixed peer is absent. This means the candidate does not yet prove positive production authentication. Independent Safety review is required on the exact head; Metrology remains dependency-blocked until Safety passes.

No CI, deployment, scientific or physical capability, Vishnu, Mahesh, freeze, or Phase 1 certification is claimed.
