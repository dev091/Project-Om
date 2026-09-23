# PR #252 CI and merged-state inspection

Inspected at `2026-09-23T10:02:27Z`–`2026-09-23T10:08:00Z` through authenticated GitHub repository APIs.

## Frozen candidate

- head: `e812e8b93cb21b42a2e40cecc2c63ec81c7d2fd1`
- tree: `14fad76f17b8514d1a416666d750f52a465afb65`
- base: `2d6fa10ef9f01f1de829e073a5f9ab517f0fd4a6`
- only changed path: `validation/phase1-status.md`
- status blob: `c3788a9bad21616b501a15d53d729b4e1c172011`, 4,963 bytes
- exact status SHA-256: `2fc28d03ae2a5522f03bdda57bc96133c981c6da4812b43784490efd25fe48a7`
- exact workflow blob: `2641e9b5945c0eecb3c765d658ac2e13b3db48bf`
- exact workflow SHA-256: `86039581625ecbfd24bacdcc1f2f8e22276c4a42b2430e4b72aa238343c4e914`

The recursive candidate tree response was non-truncated with 94 entries. Its status path mapped to the supplied blob identity exactly.

## Candidate CI

- run `35821151813`: reported head `e812e8b...`, success
- job `107053059658`: `core-tests`, success
- actual checkout: synthetic merge `c42847192457f84234298782dd802ab3bdfc9c49`, not immutable candidate head
- observed suite: `44/44`, `0.224s`
- jobs: `1`; artifacts: `0`
- workflow has no status-ledger parser or evidence-reference authenticator
- workflow uses mutable `actions/checkout@v4`, mutable `actions/setup-python@v5`, and ranged `requirements.txt`

Historical run `35800960689` does authenticate a successful push on old main `2d6fa10e...`; it has one generic job and zero artifacts. It cannot authenticate later candidate status bytes or scientific acceptance.

## Concurrent merge and current main

No merge or mutation was performed by this reviewer. While review was running:

- PR #250 changed from open to merged at `2026-09-23T10:01:49Z`; merged head `bf33ee2fb967b14588cd744d5af9083436561c02`.
- PR #252 changed from open to merged at `2026-09-23T10:02:08Z`; current main became `4d2ecdf1c56b1f2339628a033f2b38e4d6c3740f`, tree `bd037f045aeb15a4f8eac90a6b9b1aeb5581000d`.
- main reports `protected: false`; required-check enforcement is off.
- current-main push run `35846430628` is success with one generic `core-tests` job and zero artifacts.

Current main retains status blob `c3788a9b...` unchanged. It therefore states that PR #250 "is not merged" even though PR #250 is an ancestor of current main. The stale statement was merged before this independent review completed.

Cycle 309 independently rejected the exact PR #250 head now merged: five false accepts remained, 14 of 16 canonical modules were absent, four canonical command groups failed, and no exact three-job artifact chain existed. Merge status does not convert that rejected evidence into acceptance.

