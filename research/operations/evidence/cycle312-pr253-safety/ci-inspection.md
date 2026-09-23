# PR #253 CI inspection

- Run: `35822329696`, event `pull_request`, completed success at 2026-09-23T05:25:29Z.
- Run metadata names head `811f965c216653a35ca936a3f8df4483bd5272bf` and its tree `8a2b29c1cd37c822078e2f199f5ed4c9886e5d32`.
- Actual checkout in the authenticated job log fetched `refs/pull/253/merge` and executed synthetic merge commit `93809ad977c1c98d824d97c3f2d553bead3d9cb0`, not the immutable PR head.
- One job (`core-tests`, job `107056638333`) ran 80 tests successfully.
- Workflow uses mutable `actions/checkout@v4` and `actions/setup-python@v5`; checkout persisted credentials.
- Dependencies were installed from unhashed range constraints in `requirements.txt`.
- Run artifacts: `0`.

Conclusion: the CI result is useful software evidence for a synthetic merge, but is not an exact-head, artifact-backed safety receipt.

