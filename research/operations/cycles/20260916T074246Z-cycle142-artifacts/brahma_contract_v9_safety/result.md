# Cycle142 independent Safety review: PR #71 Brahma contract-v9

## Decision

**REJECT.** Exact-head retained tests are green, but a fresh matrix reproducibly found eight unsafe accepts per run plus three premature Git operations per run. This is not an acceptance of PR #71 and does not relabel any prior rejection.

## Authentication

- Draft PR #71 remained open and unmerged at exact head `14708e4803c020aa9193afca30e4fbc9aa0206c0`, tree `a1211eba7c92e234b4451414e11f470dbcac851c`.
- Manifest blob `c58a734aea4f4a0fa74b8eb9753689a7cf62ce00` declared 40 payloads and root `4ca75709889e4fde744d725f8680d9d75cade897f727b1785b6d28e2854accfa`.
- PR22 target `7ed090e40f0c3afd0246f72adfc92556e2c6ba39` / tree `17705a04a057e6551ab8f560589b62e6320a89a6` and external operations authority `8610c735f62efb7b91f10813ab8f2cfbf6ee5221` were independently reconstructed from GitHub Git objects. Full reachable history had 88 commits; `git fsck`, ordinary clone and detached PR22 checkout passed without shallow, graft, alternate or replace metadata.

## Replays

- The exact pre-fix PR22 replay reproduced all prior behavior: the historical original set had 33/49 rejected and 16 unsafe accepts. With three formerly neutral controls reclassified invalid, the current 52-case view had 19 unsafe accepts.
- Post-fix retained matrix: 52/52 invalid rejected and 5/5 controls accepted, twice, byte-identical.
- Implementation matrix: 15/15 invalid rejected and 6/6 controls accepted, twice, byte-identical.
- Supplied exact-head tests independently replayed: focused 21/21, affected 57/57, startup 3/3, full 241/241, compileall PASS. The safe-water output was byte-identical at 7,424 bytes and SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.

## Fresh blocking findings

The fresh 22-case matrix (20 invalid, two controls), run twice with identical output, rejected only 12/20 invalid cases:

1. Target and authority `.git/refs` directory symlinks were accepted. Each invalid case completed 30 bounded Git commands and returned an `EvidencePackageReceipt`.
2. Target and authority loose-object prefix directory symlinks (`.git/objects/7e` and `.git/objects/86`) were accepted. Each invalid case also completed 30 bounded Git commands.
3. Portable-path validation accepted Windows reserved names `CON` and `AUX.txt`, a non-NFC path, and a Unicode line separator.
4. Invalid authority root, `.git`, and `.git/objects` symlink cases were eventually rejected, but only after one bounded Git command against the target. The required all-input pre-validation ordering therefore remains unmet.

The two safe controls—exact target/authority and hostile caller Git environment neutralization—both accepted. No untyped errors or false rejects were observed.

## Required remediation

Validate both repository roots and every trusted metadata/worktree component before the first Git or path-dependent operation. Reject symlinks beneath `.git/refs`, loose-object fanout and pack/info components, and apply the reviewed portable path policy (normalization, Windows device names, and Unicode separator/control classes) before filesystem calls. Then publish a new exact immutable candidate and rerun independent Safety and Metrology; this rejected head must not be amended or relabeled accepted.

## Scientific boundary

Phase 1 remains `IN_PROGRESS`. Authenticated external source bodies remain `0/4`; isotope identity, energy/device feasibility and solver unknowns remain explicit. Vishnu remains `REJECTED`, Mahesh remains `DIGITAL_ONLY`, promotions remain `0`, and no scientific, physical-execution or institutional capability is certified.
