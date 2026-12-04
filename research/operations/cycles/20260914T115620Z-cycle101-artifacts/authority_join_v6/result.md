# Cycle 101 authority-join v6 remediation result

**Role:** `scientific_computing::computational_scientist`  
**Runtime:** `/root/cycle101_authority_join_v6`  
**Verdict:** `PASS_BOUNDED_CANDIDATE_PENDING_FRESH_EXACT_HEAD_INDEPENDENT_SAFETY`

## Exact provenance

The fixed inputs were operations head `0ba490b9a9975c72ad15b6ed012614ad5d76da67`, lifecycle start `8993eb9c3ae724869cd6832d7ec366c4afc89621`, v5 candidate head `a9c38489f1556254e41b1bfc2e1ee608e6b5fa93`, and exact Safety evidence head `2a86d00ddadd147cb1162336acacaaf2dbbe9c0d`. The seven preserved findings `C100-SAF-V5-001..007` remained rejected inputs; none was relabeled accepted.

## Implemented bounded recovery

- Windows drive-absolute and drive-relative prefixes are rejected while UTF-8/NFC/NFD controls remain valid.
- JSON is capped at 262,144 bytes before decode, conservatively pre-scanned at depth 128, 20,000 lexical nodes and container width 4,096, then structurally rechecked after strict parsing.
- `NaN`/`Infinity` are typed rejections; integer tokens above 256 digits are rejected without an untyped parser escape.
- `commondir`, alternates and symlinked object metadata are rejected.
- Git is executed by descriptor from authenticated host path `/usr/local/bin/git` (19,135,768 bytes; SHA-256 `2dae8066…e974f`) under a fixed environment, ignoring caller `PATH`.
- Git-directory path components are opened one-by-one with `O_NOFOLLOW`; plumbing uses the pinned descriptor. Caller-selected repositories/specs cannot receive a production-authority label.

## Executed evidence

All commands used the clean environment `PATH=/usr/local/bin:/usr/bin:/bin`, `PYTHONDONTWRITEBYTECODE=1`, `LC_ALL=C.UTF-8`; each was limited to 30 seconds, 262,144 stdout bytes and 65,536 stderr bytes.

| Matrix | Runs | Result per run | Byte-identical receipt SHA-256 |
|---|---:|---:|---|
| v6 candidate (retains v5) | 2 | 220/220; retained v5 206/206; new 14/14 | `1f7a4429…d331e1` |
| independently supplied prior matrix | 2 | 92/92 | `5ed5de89…ef450` |
| independently supplied Cycle99 fresh matrix | 2 | 67/67 | `b21afe07…2d151` |
| independently supplied Cycle100 fresh matrix | 2 | 31/31 | `fc16d651…2164d` |

Across the four matrices: unsafe accepts 0, false rejects 0, untyped errors 0 and FD delta 0. All eight commands exited 0, stayed within limits, and produced empty stderr.

A failed preliminary v6 attempt is preserved: `preliminary-fresh31.json` produced 30/31 with one unsafe acceptance because a caller-selected synthetic repository could still receive a production-authority label. The final bounded candidate closes that issue; the failed receipt is not acceptance evidence.

## Boundary and next dependency

This candidate does not authenticate any external source, authorize any `SB→SRC` mapping, publish raw bodies, supply legal advice, or promote a gate. Source bodies remain 0/4 authenticated, raw publication/promotions remain 0, and Phase 1 remains `IN_PROGRESS`.

A new independent `safety_ethics_governance::skeptic_red_team` run must challenge the exact immutable publication head. Metrology must remain blocked until that independent Safety result passes.

