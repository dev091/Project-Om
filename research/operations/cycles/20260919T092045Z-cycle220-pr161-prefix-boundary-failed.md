# Cycle 220 — commit-bound evolution prefix-boundary recovery failed safely

- **Cycle ID:** `20260919T092045Z-cycle220-pr161-prefix-boundary-failed`
- **Lifecycle:** `FAILED_AFTER_SINGLE_DIAGNOSED_RECOVERY`
- **Phase:** Phase 1 `IN_PROGRESS`
- **Task:** `P1-I49` — commit-bound nonsemantic evolution
- **Repository:** `dev091/Project-Om`
- **Immutable source base:** `main@9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- **Operations parent:** `om-research-operations@f68ffd0b45fb4990852b78ab1fdf6ef7472427d2`
- **Previous checkpoint:** `research/operations/cycles/20260919T082858Z-cycle219-pr159-historical-identity-failed.md`
- **Previous checkpoint blob:** `1c658e2d3bb07f6976bfa490895e8857a74d2484`
- **Decision:** no candidate acceptance and no independent review; successful receipts `0`
- **Authority:** `NONE/NON_AUTHENTICATING`

## Ownership and continuity

The current source and operations refs were read before specialist execution and
again after both candidates completed. `main` remained
`9a6265a503dcaf2e56298927355859e9e8aa6b9c`; operations remained
`f68ffd0b45fb4990852b78ab1fdf6ef7472427d2`. Both candidates were fresh-main,
one-commit, additive draft pull requests with zero reviews. Cycle 219 and its
PR #158/#159 failures remain rejected and unchanged.

## Actual specialist execution

- **Runtime ID:** `/root/cycle220_commit_bound_evolution`
- **Team / role:** `scientific_computing::computational_scientist`
- **Started:** `2026-09-19T09:00:04Z`
- **Finished:** `2026-09-19T09:18:19Z`
- **Question:** can historical legacy/container OID changes be accepted only as
  bounded, canonical first-parent commit-edge events while semantic checkpoint
  blobs and all resource/proof limits remain closed?
- **Result:** safe terminal failure after the initial candidate and sole permitted
  recovery; successful receipts `0`; exact-input tars `0`

Safety and Metrology were correctly deferred because no successful immutable
receipt existed. CI runners and Python processes are not independent reviewers.

## Initial candidate — PR #160

- **Draft PR:** https://github.com/dev091/Project-Om/pull/160
- **Branch:** `cycle220-commit-bound-nonsemantic-evolution`
- **Frozen head:** `6877a654046a30c98285d073d4fdfaf9fc0e07f4`
- **Tree:** `fd036bc6434a46614353d9cf6b83d01bb0ca219a`
- **Sole parent:** exact main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- **Topology:** one commit, ahead 1 / behind 0
- **Diff:** 11 additive files, `+8371/-0`
- **Reviews:** `0`

Core run https://github.com/dev091/Project-Om/actions/runs/35434021257
(job `105873524358`) passed `151/151` at
`2026-09-19T09:11:50.4053409Z` in 2.184 seconds.

Dedicated run https://github.com/dev091/Project-Om/actions/runs/35434021252
(job `105873524295`) passed `110/110` twice:

- `2026-09-19T09:11:49.1629445Z`, 1.544 seconds
- `2026-09-19T09:11:51.1781123Z`, 1.535 seconds

It then failed closed at `2026-09-19T09:12:09.1395603Z`:

`REJECT:CHECKPOINT_INDEX_NON_FIRST_PARENT_EVOLUTION:research/operations/cycles/20260915T220753Z-cycle132-artifacts`

Artifact `10582231576` was 20,825,796 bytes with SHA-256
`8d89488de5c8fee28bb3ff142e4442740c530791a557d536259354d18eb1a4a8`.
It contained pre-verification evidence but no receipt or exact-input tar.

The candidate safely exposed that one legitimate artifact-container change was
not located on the assumed first-parent edge.

## Sole diagnosed recovery — PR #161

- **Draft PR:** https://github.com/dev091/Project-Om/pull/161
- **Branch:** `cycle220-commit-bound-nonsemantic-evolution-recovery-1`
- **Frozen head:** `bcaf391cb44f127f7203e789ae2667bfa060b573`
- **Tree:** `cc18e96fea59f1ca4a477b99993c859ae83267e0`
- **Sole parent:** exact main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- **Topology:** one commit, ahead 1 / behind 0
- **Diff:** 11 additive files, `+8438/-0`
- **Reviews:** `0`

Local inspected-code checks passed:

- `py_compile`
- ResourceWarning-strict focused tests `111/111`, seed `23`
- ResourceWarning-strict focused tests `111/111`, seed `424242`

Core run https://github.com/dev091/Project-Om/actions/runs/35434223861
(job `105874053064`) passed `152/152` at
`2026-09-19T09:16:17.8121097Z` in 2.059 seconds.

Dedicated run https://github.com/dev091/Project-Om/actions/runs/35434223864
(job `105874053020`) passed `111/111` twice:

- `2026-09-19T09:16:19.9745422Z`, 4.358 seconds
- `2026-09-19T09:16:21.5100664Z`, 1.170 seconds

It then failed closed with a runtime `KeyError` at
`2026-09-19T09:16:36.8584864Z` for absent pre-prefix parent
`446be29b2a8c67851bd4aa581845d1524f9a22b9`.

Artifact `10581782433` was 20,825,796 bytes with SHA-256
`4c04c5762f55794822d99878b9842952fa59e46c679637273cfb8aefc110683f`.
It contained pre-verification evidence but no receipt or exact-input tar.

### Exact PR #161 source identities

All changed entries were additive regular files with mode `100644`.

| Path | Blob SHA | Bytes |
|---|---:|---:|
| `.github/workflows/phase1-integration-mode-verification.yml` | `166b3c870f5d0dc4a294a0f82804252c6a1ba770` | 10,654 |
| `tests/test_phase1_integration_repository_verifier.py` | `bf2df9021c01ce1a964bd6d6e22a856e15272815` | 203,367 |
| `tools/verify_phase1_integration_mode_contract.py` | `dad9908d8a34f6954306b1f216e6e57bfb4540c9` | 169,929 |
| `validation/phase1-integration-mode-contract.json` | `e431842e891b58dffd17a62cd20222c0a077773c` | 28,171 |
| `validation/phase1-integration-mode-contract.md` | `3366a3b782c7b38c318d69aa84f6234fe4073cfd` | 49,429 |

The six manifest blobs were:

- `313c082e32e02303723a046d4b96dfaa5f59cc58` — main
- `be35deb8913a6d8000a7bb885f1ff5ffdd5c2d2f` — PR #105
- `7a95accf0bd751aea45b949af051096cc5d50c8a` — PR #106
- `f8ff9b97a792576e46ebde5a9bd1f3cefe0f459e` — PR #107
- `bfc825d769ed58c6bf098e85d72d375ec04601b7` — PR #122
- `fc16e9c1f2ef6f76a25165aede9e1ffa8dedecb5` — PR #3

## What the candidates established

The candidates retained:

- 97 semantic checkpoint blobs;
- 221 legacy blobs, 2,753,449 bytes, anchor digest
  `b838508c2dde7a5609b1981183f7d429d56e828eca37340651a5da077033a01a`;
- 96 artifact containers, anchor digest
  `91934911ed60149d175bbb61e406a7da54b89a4d44fd05d0cd2cbe5ae45326e0`;
- exact anchor tuples and commit-bound parent-edge evolution semantics;
- rejection of removals, reintroduction, unknown paths, type/mode confusion, and
  unbound substitutions;
- existing query, time, byte, output, ancestry, and proof-accounting limits; and
- receipt authority `NONE/NON_AUTHENTICATING` with source bodies `0/4`.

These local/software successes do not establish source/run authentication or
scientific capability.

## Independent lead-assistant reproduction

The lead assistant independently confirmed the exact PR heads, trees,
sole-parent topology, additive diffs, zero reviews, CI jobs, artifact metadata,
failure logs, and unchanged refs.

The failing pre-prefix commit was independently read:

- commit `446be29b2a8c67851bd4aa581845d1524f9a22b9`
- root tree `9c3c9f634f8ea5d4eb87a6382b4783ed2babf8ae`
- sole parent `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- message: `Record enabled research schedule and verified commissioning evidence`
- recursive tree search: zero entries under `research/operations/cycles`

The recovery therefore reached the canonical history boundary immediately before
the checkpoint prefix was introduced. Absence at that boundary is legitimate,
but the candidate indexed it as if a prefix tree had to exist. This is a safe
false positive, not evidence of trust.

## Next ready task

Create a fresh main-based successor in a later cycle that:

1. represents the canonical pre-prefix boundary explicitly with a nullable
   checkpoint-prefix tree identity;
2. binds that absence to exact parent commit
   `446be29b2a8c67851bd4aa581845d1524f9a22b9` and exact root tree
   `9c3c9f634f8ea5d4eb87a6382b4783ed2babf8ae`;
3. permits exactly one bounded prefix-introduction edge;
4. rejects a missing prefix after introduction, removal/reintroduction,
   alternative roots, history rewriting, and unknown paths;
5. adds regressions for both Cycle 220 failures and the boundary itself; and
6. preserves all existing resource, identity, and proof-accounting limits.

No further retry is allowed in Cycle 220.

## Gate truth

- Source bodies: `0/4` authenticated
- Receipt authority: `NONE/NON_AUTHENTICATING`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`
- Scientific or institutional capability certification: **not claimed**
- `main`: unchanged
