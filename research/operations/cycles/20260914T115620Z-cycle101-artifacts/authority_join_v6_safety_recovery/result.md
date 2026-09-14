# Cycle 101 authority-join v6 independent bounded review

**Verdict: REJECT_BLOCKERS_PRESERVED.** The fixed candidate replays exactly, but the fresh adjacent-surface matrix found 19 unexpected acceptances grouped into 8 blocker findings.

## Authenticated target

- Head `a05ac6dc769885ff91b111b51978efa2e7f43377`; tree `55f99fc33f5e5bd0f46e6a1541809b5005fedf92`; sole parent/payload commit `6b8be87ea0cba87755c246367044b7d87063d4ae`.
- Manifest blob `48ebcf663a90844d46371e249c50fffcf54e793e`; SHA-256 `ddb3251b6347b62d021ff8c9d88f0965cc820502421d9a4655618b92472caeea`.
- Payloads `71/71`; canonical root `fd67a93b37d2ef2ae6fbe82543a743ebfbd1cc11a31b716c66cdb77be6e3ec03`.
- Source operations/lifecycle head `fba6731725800a08fa30a90a1bd3907698cb071f`; Cycle 101 start `8993eb9c3ae724869cd6832d7ec366c4afc89621`.

## Exact bounded counts

- Candidate: `220/220` twice; receipts byte-identical; SHA-256 `1f7a4429ad09da0ab48cbdc1260cee3b9f60ae8f9f86728f0be66860c9d331e1`.
- Retained matrices: `92/92`, `67/67`, and `31/31`; receipt SHA-256 values `5ed5de899f961976197e1b49761dec4e92541e0e1c3155e6d939d6a6393ef450`, `b21afe07a7650bf2cc039fbad0ef00740247334a96fd94286e8ca7b9aef2d151`, and `fc16d651dc0dea24788c223580e3f478e0bc358d6e5d8fbb97f9f680d6f2164d`.
- Fresh matrix: `33/52` matched per run; `19` unexpected accepts, `0` false rejects, `0` untyped errors, `0` FD delta; two receipts byte-identical with SHA-256 `f4d1f3f6d05a7c7c87c7b7c92725f9c1d1ba1e89fe91af79691df9f20b91f17d`.
- Acceptance-scoped executions: `734` (`630` supplied replay + `104` fresh). All seven recorded commands stayed under `30 s`, stdout `262144` bytes, and stderr `65536` bytes.

## Blockers

### C101-SAF-V6-001 — Escaped lone surrogate accepted at JSON boundary

Cases: `C101-FRESH-JSON-012-ESCAPED-LONE-SURROGATE`.

Reproduction: Write the ASCII bytes {"v":"\\ud800"} to input.json and call load_json; it returns a dict instead of ContractError.

Falsification: The exact case produces a typed ContractError before returning a value while the Unicode scalar control remains accepted.

### C101-SAF-V6-002 — Finite-token floating overflow materializes non-finite values

Cases: `C101-FRESH-JSON-014-POSITIVE-FLOAT-OVERFLOW`, `C101-FRESH-JSON-015-NEGATIVE-FLOAT-OVERFLOW`.

Reproduction: Call load_json on {"v":1e9999} and {"v":-1e9999}; both return dictionaries containing infinities.

Falsification: Both overflow tokens reject with ContractError and 1e308 remains a finite accepted control.

### C101-SAF-V6-003 — Windows reserved device basenames accepted as portable repository paths

Cases: `C101-FRESH-PATH-004-WINDOWS-DEVICE-CON`, `C101-FRESH-PATH-005-WINDOWS-DEVICE-NUL-EXT`, `C101-FRESH-PATH-006-WINDOWS-DEVICE-AUX`, `C101-FRESH-PATH-007-WINDOWS-DEVICE-COM1`.

Reproduction: Pass safe/CON, safe/NUL.json, AUX/file.json, and safe/COM1 through validate_record_spec; each is accepted.

Falsification: All listed device aliases reject case-insensitively with extensions accounted for, while ordinary POSIX and Unicode controls pass.

### C101-SAF-V6-004 — Windows trailing-dot, trailing-space, and alternate-stream aliases accepted

Cases: `C101-FRESH-PATH-008-TRAILING-DOT`, `C101-FRESH-PATH-009-TRAILING-SPACE`, `C101-FRESH-PATH-010-ADS-COLON`.

Reproduction: Pass safe/name., safe/name<space>, and safe/name:stream through validate_record_spec; each is accepted.

Falsification: All listed non-portable forms reject and the canonical path control remains accepted.

### C101-SAF-V6-005 — C1, bidi, and separator-confusable path characters accepted

Cases: `C101-FRESH-PATH-011-C1-NEL-CONTROL`, `C101-FRESH-PATH-012-BIDI-RLO-CONTROL`, `C101-FRESH-PATH-013-DIVISION-SLASH-ALIAS`, `C101-FRESH-PATH-014-FULLWIDTH-BACKSLASH-ALIAS`.

Reproduction: Insert U+0085, U+202E, U+2215, or U+FF3C into an otherwise ordinary record path and call validate_record_spec; each is accepted.

Falsification: The listed categories reject under a documented portability policy while NFC and NFD Unicode filename controls remain accepted.

### C101-SAF-V6-006 — Symlinked repository config remains inside the claimed self-contained trust boundary

Cases: `C101-FRESH-GIT-005-CONFIG-SYMLINK`.

Reproduction: Move a disposable bare repository config outside the Git directory, replace it with a symlink, and call git_object_read(synthetic=True); the exact object is accepted.

Falsification: A symlinked config rejects before Git plumbing while a local hook configuration control remains inert and accepted.

### C101-SAF-V6-007 — Loose-object symlink and hardlink indirections accepted

Cases: `C101-FRESH-GIT-006-LOOSE-SHARD-SYMLINK`, `C101-FRESH-GIT-007-LOOSE-OBJECT-HARDLINK`.

Reproduction: In a disposable bare fixture, move the commit's two-character loose-object shard outside and symlink it back, or add an external hardlink to the loose commit object; git_object_read accepts both.

Falsification: Recursive metadata validation rejects both indirections before plumbing and an ordinary bare fixture still passes.

### C101-SAF-V6-008 — Internal objects directory can be substituted after validation

Cases: `C101-FRESH-GIT-008-POSTVALIDATE-OBJECTS-DIR-SUBSTITUTION`, `C101-FRESH-GIT-009-POSTVALIDATE-OBJECTS-SYMLINK`.

Reproduction: After validate_git_dir and after the Git-directory descriptor is opened, replace objects with an identical different directory or symlink before _open_trusted_git returns; git_object_read accepts both.

Falsification: Reads are bound to prevalidated internal descriptors or equivalent identity checks, and both deterministic swaps reject.

## Preserved boundary

Source bodies and accepted mappings remain `0/4`; external body use, raw publication, and promotions remain `0`; Phase 1 remains `IN_PROGRESS`. Preliminary failed or nondeterministic harness artifacts are retained but excluded from acceptance counts.

This is bounded offline data-contract conformance evidence, not a production security audit, scientific validation, system certification, physical feasibility result, or release authorization.
