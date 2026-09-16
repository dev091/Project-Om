# Reproduce Cycle141 topology audit

Use a complete clone containing all four frozen commits. Run `commands.log`. Parse `git ls-tree -r` into path→(mode,blob), require exact equality for the 19 PR1 and 22 PR2 paths in `containment.json`, and require all 101 PR3 blobs unchanged in PR70. Reauthenticate PR metadata and Cycle140 evidence heads/blobs. Do not substitute branch names for SHAs. Ancestry and content equivalence are separate checks.
