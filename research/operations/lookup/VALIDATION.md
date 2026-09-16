# Context lookup validation receipt — 2026-09-15 ET / 2026-09-16 UTC

Scope: Project OM retrieval, byte integrity and bounded access only.

- Reader code commit: `5d8b95deee3e54fe684188f0650a82f352781fda`; PR #66 (draft, unmerged).
- Reader Git blob: `8187a061968e0ab8b1e96a1bc5559185fdda00af`.
- Validated source commit: `f911a2ec7468a6021c3f7189a9ef25769708c984`.
- Complete files: 3; total bytes: 9,259,328.
- `execution-state.json`: 2,515,521 bytes — PASS.
- `current-state.json`: 3,234,561 bytes — PASS.
- `state.json`: 3,509,246 bytes — PASS.
- All source Git blob hashes, SHA-256, UTF-8 and strict JSON: PASS.
- Compact summaries regenerated locally and byte-compared with CI output: PASS.
- Six bounded real-payload queries locally: PASS.
- Actual concurrent source change from `751118a...` to `f911a2e...`: old index
  rejected with `STALE_INDEX_REBUILD_REQUIRED`; refreshed index accepted.
- New reader unit tests: 33/33 passed locally and in isolated CI.
- Research-99 Core CI run #81: 74/74 tests passed (includes the 33 reader tests,
  not 74 additional tests), on PR merge ref `88fdbe49bff9a4e8a24e5c9b2188d0dffa1048d4`.
- Final code-head isolated Context Reader Validation run #3: SUCCESS, including
  complete source audit and a bounded real-state query.
- Final code-head Research-99 Core CI run #82: SUCCESS. Its checkout is the
  GitHub PR test-merge ref; this is not a claim that main was merged or changed.

Evidence:
- https://github.com/dev091/Project-Om/pull/66
- https://github.com/dev091/Project-Om/actions/runs/35048543752
- https://github.com/dev091/Project-Om/actions/runs/35048547380
- Earlier counted Core CI: https://github.com/dev091/Project-Om/actions/runs/35048436161
- Final artifact ID: `10428121363`; ZIP SHA-256:
  `2ac4bb70475ee6323e610ec7d0f30f9bf50938b413f74ae2abdb5392e0390dd4`.
  Downloaded through the authorized GitHub connector, then the archive and all
  complete source files were hash-checked again locally. Native container network
  retrieval was unavailable; it was not used as proof of success.

No scientific claim, Phase 1 completion, live worker, full project health, service
uptime guarantee, hardware operation or semantic consistency of all ledger
records is certified by these tests. The original connector's large-file reader
has not been modified. The new operational route and compact files avoid it.
