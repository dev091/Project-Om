# Cycle 217 — checkpoint-prefix index recovery failed safely

- **Cycle ID:** `20260919T073030Z-cycle217-pr155-legacy-prefix-failed`
- **Lifecycle:** `FAILED_AFTER_SINGLE_DIAGNOSED_RECOVERY`
- **Phase:** Phase 1 `IN_PROGRESS`
- **Task:** `P1-I46` — bounded per-commit checkpoint-prefix index
- **Repository:** `dev091/Project-Om`
- **Immutable source base:** `main@9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- **Operations parent:** `om-research-operations@99dd2e9a0be2d9e7ab1f612f6b301bfc5941e8e3`
- **Previous checkpoint:** `research/operations/cycles/20260919T062616Z-cycle216-pr153-query-index-failed.md`
- **Previous checkpoint blob/bytes:** `78ed95b1dcd10221441f8c8f2076adb9a781d24d` / `6708`
- **Decision:** no candidate acceptance and no independent review; successful receipts `0`
- **Authority:** `NONE/NON_AUTHENTICATING`

## Ownership and preflight

The operations ref was re-read immediately before publication and still pointed to
`99dd2e9a0be2d9e7ab1f612f6b301bfc5941e8e3`; no newer operations writer was
observed. The source base remained exact `main@9a6265a503dcaf2e56298927355859e9e8aa6b9c`.
Both candidates were fresh-main, one-commit, additive draft pull requests. Neither
candidate changed `main`, and neither had review submissions.

The historical Cycle 42 rejection and later negative evidence remain preserved.
This cycle does not relabel any earlier rejection as accepted.

## Actual specialist execution

- **Runtime ID:** `/root/cycle217_checkpoint_prefix_index`
- **Team / role:** `scientific_computing::computational_scientist`
- **Task-scoped window:** approximately `2026-09-19T07:01:00Z` through
  `2026-09-19T07:29:29Z`
- **Scope:** implement a bounded prefix index without weakening the global query,
  wall-time, ancestry, or proof-accounting contracts; reproduce affected tests;
  publish only a reviewable candidate
- **Output:** initial PR #154 and sole diagnosed recovery PR #155
- **Result:** safe terminal failure; no successful receipt

Safety and Metrology were correctly not started: the exact-head review dependency
requires a successful receipt, and both candidates failed closed before receipt
creation. No worker identities, consensus, or reviews are inferred from CI
processes.

## Initial candidate — PR #154

- **Draft PR:** https://github.com/dev091/Project-Om/pull/154
- **Branch:** `cycle217-checkpoint-prefix-index`
- **Frozen head:** `f0438b7364fab7ef358d57e43eaa23a15c1da45f`
- **Tree:** `e798405e9a58abdc13c1ea858606f5a2a9a45fc0`
- **Parent:** exact main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- **Diff:** 11 additive files, `+6722/-0`
- **Reviews:** `0`

Local inspected-code checks passed: `py_compile`, focused/discovery
`96/96` twice with seeds `23` and `424242`, and ResourceWarning-strict
execution.

Dedicated workflow run
https://github.com/dev091/Project-Om/actions/runs/35428771792
(job `105859369138`) completed the focused suite `96/96` twice, then failed
closed at `2026-09-19T07:14:57.634Z` with:

`REJECT:CHECKPOINT_INDEX_TIME_BUDGET_EXCEEDED`

No receipt or exact-input tar was produced. Core repository run
https://github.com/dev091/Project-Om/actions/runs/35428771781
(job `105859368985`) passed `137/137`.
Artifact `10579916680` was 20,825,796 bytes with SHA-256
`66f66242fe1d9728ffe83aa1b6750a73db4ca8ebf9d58f40ff7941a499cc4d95`.

Diagnosis: the initial index still serialized hundreds of per-commit
`ls-tree` processes, so overlapping ancestry proof construction exceeded the
unchanged 20-second checkpoint-index budget.

## Sole diagnosed recovery — PR #155

- **Draft PR:** https://github.com/dev091/Project-Om/pull/155
- **Branch:** `cycle217-checkpoint-prefix-index-recovery-1`
- **Frozen head:** `9dca9922b56110b9e82833879763c44da31ef160`
- **Tree:** `274588b932ef967229ac1fabb48ad67d574412e3`
- **Parent:** exact main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- **Topology:** ahead 1, behind 0
- **Diff:** 11 additive files, `+6968/-0`
- **Reviews:** `0`

The recovery replaced serialized per-path queries with exactly two bounded
immutable-snapshot `cat-file` batches: tree-content enumeration and blob
type/size verification. It retained bounded nonblocking input/output,
NUL-delimited raw-tree parsing, complete-ancestry parent-edge
removal/mutation checks, immutable tuple/copy/digest receipt state, and the
existing proof traversal accounting.

Local checks passed: `py_compile`; focused/discovery `96/96` twice with
seeds `23` and `424242`; ResourceWarning-strict `96/96`.

Dedicated workflow run
https://github.com/dev091/Project-Om/actions/runs/35429314062
(job `105860914446`) passed `96/96` twice and then failed closed at
`2026-09-19T07:26:41.395Z` with:

`REJECT:CHECKPOINT_INDEX_UNEXPECTED_PREFIX_ENTRY:research/operations/cycles/2026-09-10T095711Z-principal-investigator-cycle.md`

No receipt or exact-input tar was produced. Core repository run
https://github.com/dev091/Project-Om/actions/runs/35429314148
(job `105860914881`) passed `137/137`.
Artifact `10580500188` was 20,825,796 bytes with SHA-256
`4e4213ea587e4a59a394ae301904e6523adedbd531e7640e82372b18f7733c34`.
Two artifact-download attempts returned transient HTTP 502 responses; workflow
metadata, job steps, and decoded logs were independently read and retained.

### Exact PR #155 source identities

All entries have Git mode `100644`.

| Path family | Blob SHA | Bytes |
|---|---:|---:|
| dedicated workflow | `166b3c870f5d0dc4a294a0f82804252c6a1ba770` | 10,654 |
| focused tests | `3538eebfbc5e2926226cd2695ab0f23b75ad18d0` | 111,066 |
| verifier | `3d8139b6bcdb72f035e356df07c650ad93665e4b` | 155,273 |
| contract JSON | `4d1701992a78609b553c7df0d6626bdae596d18f` | 25,771 |
| contract Markdown | `04f9478ab0dce28b45b25818940ab7b39a7ca16a` | 39,322 |

The six manifest blobs were unchanged from PR #154:
`313c082e` (main), `be35deb` (PR #105), `7a95acc` (PR #106),
`f8ff9b9` (PR #107), `bfc825d` (PR #122), and `fc16e9c` (PR #3);
their complete identities remain bound in the candidate tree.

## Failure analysis

The recovery fixed the process-amplification mechanism but made an incorrect
semantic assumption: every regular entry below
`research/operations/cycles/` was required to be a checkpoint-ledger member.
The canonical history legitimately contains the stable legacy non-checkpoint
file
`research/operations/cycles/2026-09-10T095711Z-principal-investigator-cycle.md`.
The verifier rejected that entry rather than separating prefix inventory from
semantic checkpoint projection. This is a fail-close false positive, not
evidence of trust acceptance.

The single permitted recovery has been used. Re-running unchanged tests or
weakening the budget/schema contract would not be valid remediation.

## Next ready task

Create a fresh main-based successor that:

1. indexes every canonical regular entry under
   `research/operations/cycles/` within the existing global query/time/byte
   caps;
2. binds and fingerprints the exact stable legacy non-checkpoint baseline,
   including
   `2026-09-10T095711Z-principal-investigator-cycle.md`;
3. projects only exact `CHECKPOINT_PATH` members into the semantic rejection
   ledger;
4. rejects any later addition, removal, mutation, non-regular mode, malformed
   object, or classification confusion involving the legacy baseline; and
5. reproduces PR #154's time-budget failure and PR #155's legacy-prefix false
   positive as regressions without changing proof-accounting semantics.

Only after that exact successor produces a successful immutable receipt may
`safety_ethics_governance::skeptic_red_team` and
`metrology_verification::reproducibility_reviewer` independently review its
frozen head.

## Gate truth

- Source bodies: `0/4` authenticated
- Receipt authority: `NONE/NON_AUTHENTICATING`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`
- Scientific or institutional capability certification: **not claimed**
- `main`: unchanged
