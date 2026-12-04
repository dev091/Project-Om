# Project Om source-body v6 recovery protocol

Status: bounded synthetic candidate; independent exact-head Safety review required.

## Scope and authority

This package repairs the source-body v5 specification-test evaluator. It performs no source acquisition, network request, operational execution, deployment, provisioning, credential, permission, message, or physical action. The four named bodies remain `UNAVAILABLE_UNVERIFIED`; nothing in this package authenticates an external body or establishes scientific capability.

## Authenticated inputs

Read-only GitHub retrieval authenticated candidate commit `f39d90b0c0798d68e009e9ebd46f040f233b3ca0`, its exact nine-file v5 prefix, candidate state blob `aefcf006eec4c685a7cf8b2c159ae3ddf038c4a5`, and source manifest blob `8cdc182707ed4338dea565d78a6e0e454f708b2c`. Recomputed byte lengths, SHA-256 values, and Git blob identities matched all eight v5 non-manifest payloads. The state blob was authenticated only as the exact intermediate record found at `research/operations/current-state.json`, not as a completion binding.

Cycle83 Safety inputs were retrieved by exact blob: review `fdcb605006ad3c3f407ca5ecd3c995d954320c31`, result `bf0c5228a5c29fab89f4ad828d9400e68b9e6140`, fresh checks `6a010fa98652756f3dd710523b8dbe12552f88ee`, and manifest `f322971908aeeffbd26a8a0c857804b4e10cdb03`. Their recomputed bytes and SHA-256 values matched the Safety manifest. Decision `REJECT` and all failures remain retained.

## Four-blocker repair

1. `SBV5-SAFETY-001`: all 48 `SBV4-LEGACY-*` descriptors now dispatch to a category-specific bounded mutation. The compact matrix freezes each case ID, category, base packet SHA-256, mutated packet SHA-256, and exact changed-path list. Runtime fidelity checks verify each frozen identity, named anchor paths, valid base control, and rejected mutation. There is no generic fallback.
2. `SBV5-SAFETY-002`: the strict loader consumes only RFC 8259 whitespace bytes (SP, HTAB, CR, LF) around a JSON value. Leading-whitespace controls pass; BOM, NBSP, vertical-tab, form-feed, invalid UTF-8, non-NFC, duplicate keys, non-finite values, surrogates, garbage, and trailing objects fail.
3. `SBV5-SAFETY-003`: every lexical component of `--io-root` is opened descriptor-relative with `O_DIRECTORY|O_NOFOLLOW` before mutation. Empty real roots are allowed; a root symlink or symlinked parent fails before receipt or test-file creation. The regression names all eleven Cycle83 victim entries and proves all eleven absent.
4. `SBV5-SAFETY-004`: `completion-binding.json` is a completed local candidate record generated only after both successful replays. It binds the final principal outputs by SHA-256 and bytes. It deliberately has no Git commit claim; a future publisher must bind an exact published commit/state and obtain independent Safety review.

## Frozen test surface

The compact matrix retains all 123 v5 cases: 84 v4 cases, 31 Cycle81 regressions, and eight v5 distinct controls. It adds four fresh blocker regressions and four paired controls as harness-level tests. All 48 legacy mutations are expanded at runtime and have immutable mutation identities. Limits remain bounded: 160 cases maximum, 1 MiB body, 8 MiB matrix, 1 MiB receipt, 32 locators, 256 MiB address space, eight CPU seconds, and fifteen wall seconds.

## Replay

Run twice from an empty work area with distinct empty real I/O roots:

```sh
python3 -m py_compile evaluator.py
python3 evaluator.py execute --matrix /absolute/path/matrix.json --receipt /absolute/path/replay-a.json --io-root /absolute/path/empty-a
python3 evaluator.py execute --matrix /absolute/path/matrix.json --receipt /absolute/path/replay-b.json --io-root /absolute/path/empty-b
cmp replay-a.json replay-b.json
```

Expected: `123/123`, legacy semantic fidelity `48/48`, parser `18/18`, I/O `9/9`, four fresh regressions and four fresh controls pass, and byte-identical receipts. A symlink supplied as `--io-root` must exit nonzero, produce no receipt, and leave its victim directory empty.

## Decision boundary

A passing receipt means only that this bounded synthetic candidate conforms to its frozen offline specification tests. It does not authenticate source bodies, authorize a state transition, close RPV-009, unblock Metrology, or approve Vishnu/freeze/capability. Independent Safety must authenticate an exact future published head and completion-bound state before any downstream gate may change.
