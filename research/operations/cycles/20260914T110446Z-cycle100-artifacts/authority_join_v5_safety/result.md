# Authority join v5 independent Safety result

Verdict: **REJECT**. Exact-head authentication passed and every supplied replay was clean, but the fresh independent matrix found nine unsafe acceptances and one untyped exception per deterministic run, consolidated into seven blockers. Metrology remains blocked.

The target was authenticated as draft PR #32 head `a9c38489f1556254e41b1bfc2e1ee608e6b5fa93`, tree `29cf2133abb2fd5334adcaacb6e379b557fb075a`, sole parent and payload commit `070f8757a30ef0953aae173a35c914ab74611429`. The payload directory tree was `f62f6902ba4c161930f970b35a616ae1a5d694bb`. Manifest identity matched `12238` bytes, Git blob `d2306492ad7f7316db2cbeca9eff5a0f27baa528`, and SHA-256 `cc461bfb2febeb00e56d37348c4ceca31063b563de122169612b4a56da82b183`. All 53 declared payloads matched local bytes/SHA-256/Git blob and target-tree path/mode/type/size. Canonical payload root matched `7d813eeff4187d59a55ae58e601cfdb5e1fd651bc8010b75305963b39f793cb6`.

The lifecycle head `673d52483658214f329e02768972993b2c15036d` was also authenticated. It and payload commit `070f8757…` are sibling children of `a7a1be37…`; `a9c38489…` is the child of the payload commit.

Supplied results:

- Published validator: 206/206 twice, 0.189627780 s and 0.186997328 s, 42,538 stdout bytes, zero stderr, byte-identical receipts.
- Retained prior92: 92/92 twice, 0.098113732 s and 0.105524957 s, 22,380 stdout bytes, zero stderr, byte-identical receipts.
- Retained fresh67: 67/67 twice, 0.212110788 s and 0.233381927 s, 14,573 stdout bytes, zero stderr, byte-identical receipts.
- All six supplied executions exited zero, stayed below 30 s / 262144 stdout / 65536 stderr, and reported zero unsafe accepts, false rejects, untyped errors, FD growth, or receipt drift.

Fresh results:

- 31 cases per run; 21 matched, 9 unsafe accepts, 0 false rejects, and 1 untyped exception.
- Runs completed in 0.409822786 s and 0.413102251 s; stdout was 6,781 bytes, stderr was empty, and receipt SHA-256 was byte-identical at `982b12ee2615d1ef81fb7fe12330e2006e04240052ba962f28940e7d7628d782`.
- Valid NFC, NFD, C1, bidi, depth-64 JSON, ordinary bare Git, hostile caller Git-variable stripping, stable diagnostic ordering, special local-object rejection, and FD-cleanup controls all passed. No false reject or FD growth occurred.

Blocking findings:

1. `C100-SAF-V5-001`: Windows drive-relative `C:fixture.json` is accepted as canonical repository-relative.
2. `C100-SAF-V5-002`: JSON has no pre-decode byte/width/resource bound; a 2,000,000-byte value was accepted.
3. `C100-SAF-V5-003`: non-standard `NaN` and `Infinity` JSON constants are accepted.
4. `C100-SAF-V5-004`: a 5,000-digit integer leaks untyped `ValueError`.
5. `C100-SAF-V5-005`: internal `objects` symlinks, `objects/info/alternates`, and linked-worktree `commondir` indirection are accepted at the purported fixed object-database boundary.
6. `C100-SAF-V5-006`: `git` is resolved from caller-controlled `PATH`; a synthetic executable produced a `REPOSITORY_OBJECT_VERIFIED` result without reading the fixed database.
7. `C100-SAF-V5-007`: path components are checked and then reopened by pathname; a deterministic post-lstat symlink swap was accepted as repository authority.

Source bodies remain 0/4, raw publication and gate promotions remain zero, and Phase 1 remains `IN_PROGRESS`. This review did not acquire or publish bodies, establish rights, contact anyone, modify GitHub/shared state, deploy anything, or start Metrology.

