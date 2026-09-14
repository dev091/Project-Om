# Authority Join v7 Remediation — Design-Only Checkpoint

**Task:** `phase1-brahma-water-source-body-authority-join-7-remediation-1`  
**Role:** `scientific_computing::computational_scientist`  
**Runtime:** `/root/cycle102_authority_join_v7`  
**Verdict:** `BLOCKED_NO_EXECUTION_HOST_DESIGN_ONLY`

The command execution host was unavailable. Therefore this result represents **0 code edits, 0 tests/runs, 0 local artifacts, 0 candidate publication, 0 independent review, and 0 gate promotion**. Cycle 101 rejection and all earlier negative evidence remain unchanged.

## Exact provenance

- operations source: `3e53e781958b05b0716af9bea131f1de04e118f8`
- lifecycle start: `9ecad03394aeb050c52e64298e7dd90d678f8fff`
- v6 candidate: `a05ac6dc769885ff91b111b51978efa2e7f43377`
- v6 payload parent: `6b8be87ea0cba87755c246367044b7d87063d4ae`
- v6 manifest blob/SHA/root: `48ebcf663a90844d46371e249c50fffcf54e793e` / `ddb3251b6347b62d021ff8c9d88f0965cc820502421d9a4655618b92472caeea` / `fd67a93b37d2ef2ae6fbe82543a743ebfbd1cc11a31b716c66cdb77be6e3ec03`
- failed-preserved Safety head: `2506793724829f108104db2bb40151debb25562e`
- Safety manifest blob/SHA/root: `d965405ef276a815164692cccca1bb1ea6ee58e0` / `fb7ddfc1019575616ea9502bcb8d88bd3518aab6063f4b810b5cbf181124e84d` / `6d29bfbbc8a63d48f3e2c2b662bf0c7dc53873031572a1ad78fb443273604d06`
- preserved fresh evidence: 33/52 ×2; 19 unexpected accepts; false rejects/untyped errors/FD delta 0/0/0
- receipt SHA-256: `f4d1f3f6d05a7c7c87c7b7c92725f9c1d1ba1e89fe91af79691df9f20b91f17d`

## v7 implementation design

All failures must use the existing typed result envelope. Raw `UnicodeEncodeError`, `ValueError`, `RecursionError`, `OSError`, or subprocess exceptions must never escape.

| Finding | Required invariant and likely phase | Typed failure | Stable regressions and valid control | Descriptor/race rule, limitation and falsification |
|---|---|---|---|---|
| `C101-SAF-V6-001` lone surrogate | After bounded JSON decode, recursively require Unicode scalar values in every key/value string; reject `U+D800..U+DFFF` before sorting, hashing, path validation or receipt rendering in `_load_json_strict_bounded` / `_validate_unicode_scalars`. | `AUTH_JSON_UNICODE_SCALAR` | Reject escaped lone high and low surrogate; accept literal scalar `U+1F600` encoded as valid UTF-8. | Canonical output uses strict UTF-8. No normalization equivalence is asserted. Falsified if a surrogate reaches canonicalization or causes an untyped encoding error. |
| `C101-SAF-V6-002` float overflow | Parse numeric lexemes with bounded hooks before binary-float conversion; reject nonfinite constants and finite decimal tokens whose conversion/domain result is nonfinite or beyond configured digit/exponent bounds. | `AUTH_JSON_NUMBER_RANGE` | Reject `1e309` and `-1e4000`; accept `1.25e3`. | Never call unrestricted `float(token)` first. This validates authority-record safety, not arbitrary scientific precision. Falsified if output contains NaN/Infinity or overflow leaks an untyped exception. |
| `C101-SAF-V6-003` Windows device basenames | In `_validate_portable_relpath`, inspect every component case-insensitively after trailing-dot/space canonicalization and before its first dot; reject `CON`, `PRN`, `AUX`, `NUL`, `COM1..9`, and `LPT1..9`, including extensions. | `AUTH_PATH_WINDOWS_DEVICE` | Reject `CON.json` and `dir/AuX`; accept `dir/contributor.json`. | Validate before every lookup. Contract targets Win32 device aliases. Falsified if a reserved alias is an accepted authority path. |
| `C101-SAF-V6-004` trailing aliases/ADS | Require no trailing ASCII dot/space and no colon in any component; repository-relative paths have no drive or ADS use. Apply before normalization/join. | `AUTH_PATH_WINDOWS_ALIAS` | Reject `record.json. ` and `record.json:stream`; accept `data/record.v1.json`. | Reject rather than trim. NTFS short-name aliases remain outside the contract and cannot be alternate lookup paths. Falsified if two spellings authorize one Windows object. |
| `C101-SAF-V6-005` C1/bidi/separator confusables | Reject C0/C1 controls, bidi formatting/override/isolate marks, Unicode line/paragraph separators and slash/backslash-confusable separator characters in every component. | `AUTH_PATH_UNICODE_UNSAFE` | Reject `U+0085/U+009F` and `U+202E/U+2215/U+2044/U+FF0F`; accept ASCII `dir/source.json`. | Operate on decoded scalars before logs/syscalls. This is not a general visual-spoof detector; permitted non-ASCII retains exact-byte identity. Falsified if rejected classes reach lookup or ambiguous rendering. |
| `C101-SAF-V6-006` symlinked repo config | `_open_git_repository_fds` opens repository and `.git` components relative to retained directory FDs using `O_DIRECTORY|O_NOFOLLOW|O_CLOEXEC`; open `config` with `O_NOFOLLOW`, require bounded regular file and stable pre/post `fstat`. | `AUTH_GIT_CONFIG_LINK` | Reject symlinked `.git/config` and symlinked parent/component; accept ordinary bounded in-repository config. | Parse bytes from retained config FD only; never reopen by path. Hosts without required no-follow/dir-FD semantics fail closed. Falsified if linked/replaced config affects resolution. |
| `C101-SAF-V6-007` loose-object shard link | Open shard relative to retained objects FD with no-follow directory semantics; open object with `O_NOFOLLOW`, require regular file, `st_nlink == 1`, bounded bytes and stable `(dev,ino,mode,size,mtime_ns)` before/after read and hash verification. | `AUTH_GIT_OBJECT_LINK` | Reject symlinked two-hex shard and externally hardlinked loose object; accept ordinary in-store one-link object. | Bytes come only from held FDs; no alternates, replacement refs or caller paths. Legitimate hardlinked loose objects are deliberately unsupported. Falsified if external linked bytes authenticate. |
| `C101-SAF-V6-008` objects-dir substitution | Retain `.git` and `objects` FDs for the transaction; resolve descendants from held objects FD. Before verdict, reopen `objects` relative to held `.git` FD with no-follow and require exact `(dev,ino,mode)` match. | `AUTH_GIT_OBJECTS_RACE` | Reject post-validation swap to symlink and rename/replacement directory; accept unchanged directory with descriptor-relative reads. | A race reads the held object then fails identity revalidation, or fails earlier—never accepts replacement bytes. Kernel/filesystem malice and inode reuse beyond host guarantees are excluded. Falsified if substitution changes authenticated bytes or still accepts. |

## Required v7 acceptance matrix

Add exactly 24 stable cases: for each of eight findings, two negative regressions and one positive control.

Per bounded run:

- v6 candidate suite: 220
- retained prior Safety matrix: 92
- retained fresh-v4 matrix: 67
- retained fresh-v5 matrix: 31
- Cycle 101 fresh Safety matrix: 52
- new v7 regressions/controls: 24
- **total: 486 cases**

Run twice in clean temporary roots: **486 ×2 = 972 executions**. Each run is limited to 30 seconds, 262,144 stdout bytes and 65,536 stderr bytes. Receipts must be canonically sorted, timestamp-free and byte-identical; unsafe accepts, false rejects, untyped errors and FD delta must all be zero. Payloads publish first and the immutable manifest last, with exact Git blob, byte length, SHA-256, source revision, path, identities, command, limits, environment and receipt hashes verified by readback.

## Gate disposition

This design authenticates no external source. `SB→SRC` mappings/authenticated bodies remain 0/4; raw publication/promotions remain 0. Phase 1 stays `IN_PROGRESS`. Metrology remains blocked until an executed immutable v7 candidate passes a fresh independent exact-head Safety review.
