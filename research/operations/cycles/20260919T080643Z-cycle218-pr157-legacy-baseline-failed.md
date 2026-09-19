# Cycle 218 — legacy-prefix baseline recovery failed safely

- **Cycle ID:** `20260919T080643Z-cycle218-pr157-legacy-baseline-failed`
- **Lifecycle:** `FAILED_AFTER_SINGLE_DIAGNOSED_RECOVERY`
- **Phase:** Phase 1 `IN_PROGRESS`
- **Task:** `P1-I47` — exact legacy prefix baseline and checkpoint projection
- **Repository:** `dev091/Project-Om`
- **Immutable source base:** `main@9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- **Operations parent:** `om-research-operations@7f9a9960e8b8ee3d71f9ade5e61cb8571c046ac7`
- **Previous checkpoint:** `research/operations/cycles/20260919T073030Z-cycle217-pr155-legacy-prefix-failed.md`
- **Previous checkpoint blob:** `b540f544a044aa7484121224d45d5487db780ccb`
- **Decision:** no candidate acceptance and no independent review; successful receipts `0`
- **Authority:** `NONE/NON_AUTHENTICATING`

## Ownership and continuity

The source and operations refs were read before execution and again after both
candidates completed. `main` remained
`9a6265a503dcaf2e56298927355859e9e8aa6b9c`, and the operations ref remained
`7f9a9960e8b8ee3d71f9ade5e61cb8571c046ac7`. Both candidates were fresh-main,
single-parent, additive draft pull requests. Neither had review submissions.
PR #155 and all earlier negative evidence remain rejected and unchanged.

## Actual specialist execution

- **Runtime ID:** `/root/cycle218_legacy_prefix_baseline`
- **Team / role:** `scientific_computing::computational_scientist`
- **Started:** `2026-09-19T07:34:30Z`
- **Finished:** `2026-09-19T08:03:36Z`
- **Question:** can the bounded per-commit prefix index accept legitimate legacy
  non-checkpoint records while retaining exact closure and unchanged global
  query/time/byte/proof accounting?
- **Result:** safe terminal failure after the initial candidate and sole permitted
  recovery; no receipt or exact-input tar

Safety and Metrology were correctly not launched because no successful immutable
receipt existed. CI runners and Python processes are not counted as independent
research agents.

## Initial candidate — PR #156

- **Draft PR:** https://github.com/dev091/Project-Om/pull/156
- **Branch:** `cycle218-legacy-prefix-baseline`
- **Frozen head:** `e55df348aaff958edaa9d9fbdc5169a9deab9b44`
- **Tree:** `c80f0426577974fb0608e1e43b4cbce4fbd7f189`
- **Sole parent:** exact main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- **Diff:** 11 additive files, `+7190/-0`
- **Reviews:** `0`

Core run https://github.com/dev091/Project-Om/actions/runs/35430229068
(job `105863354561`) passed `141/141` at
`2026-09-19T07:46:38.1987186Z`.

Dedicated run https://github.com/dev091/Project-Om/actions/runs/35430229185
(job `105863355007`) passed `100/100` twice:

- `2026-09-19T07:46:35.7039378Z`, 1.777 seconds
- `2026-09-19T07:46:38.0276622Z`, 1.737 seconds

It then failed closed at `2026-09-19T07:46:52.6224610Z`:

`REJECT:CHECKPOINT_INDEX_UNDECLARED_LEGACY_ENTRY:research/operations/cycles/2026-09-10T110508Z-principal-investigator-cycle.md`

Artifact `10580961116` was 20,825,796 bytes with SHA-256
`9fe66cb885d2db3a37795f9b925e1a82339d0adc19506a934135cd7cf79529ef`.
No receipt or exact-input tar was produced.

The failure safely demonstrated that the repository contains more than the single
legacy file identified in Cycle 217. The candidate and failure remain retained.

## Sole diagnosed recovery — PR #157

- **Draft PR:** https://github.com/dev091/Project-Om/pull/157
- **Branch:** `cycle218-legacy-prefix-baseline-recovery`
- **Frozen head:** `70a8fc1bbde13f383566f1b90ba8a9707359c21d`
- **Tree:** `21617be6f2c8644b73b0d1959e387895458de206`
- **Sole parent:** exact main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- **Topology:** one commit, ahead 1 / behind 0
- **Diff:** 11 additive files, `+7445/-0`
- **Reviews:** `0`

Local inspected-code checks passed:

- `py_compile`
- ResourceWarning-strict focused tests `102/102`, seed `23`
- ResourceWarning-strict focused tests `102/102`, seed `424242`
- full repository gate `143/143`; only the retained unrelated Starlette
  deprecation warning was observed

Core run https://github.com/dev091/Project-Om/actions/runs/35430770478
(job `105864811358`) passed `143/143` at
`2026-09-19T07:59:21.9047247Z`.

Dedicated run https://github.com/dev091/Project-Om/actions/runs/35430770472
(job `105864811380`) passed `102/102` twice:

- `2026-09-19T07:59:23.3494863Z`, 1.707 seconds
- `2026-09-19T07:59:25.5939696Z`, 1.671 seconds

It then failed closed at `2026-09-19T07:59:47.1755562Z`:

`REJECT:CHECKPOINT_INDEX_LEGACY_BASELINE_MISMATCH`

Artifact `10580537399` was 20,825,796 bytes with SHA-256
`2ea997133debf2217b9b670f9a6e4b1258def683cc09de77f88b2b7eaec755c5`.
No receipt or exact-input tar was produced.

### Exact recovery source identities

All changed entries were additive regular files with mode `100644`.

| Path | Blob SHA | Bytes |
|---|---:|---:|
| `.github/workflows/phase1-integration-mode-verification.yml` | `166b3c870f5d0dc4a294a0f82804252c6a1ba770` | 10,654 |
| `tests/test_phase1_integration_repository_verifier.py` | `f1c52ae57561dcfd3a1ca1d14feb4ef47cc2c3aa` | 123,146 |
| `tools/verify_phase1_integration_mode_contract.py` | `100bfdb422865ad4917c0a0af7e8528b79c4fce1` | 162,034 |
| `validation/phase1-integration-mode-contract.json` | `0b30257b2ece77679391b1de84384b8f79a47d9a` | 26,745 |
| `validation/phase1-integration-mode-contract.md` | `dd30e51c6d3d6cc34eeee59772dc38104a392118` | 42,492 |

The six unchanged manifest blobs were
`313c082e32e02303723a046d4b96dfaa5f59cc58`,
`be35deb8913a6d8000a7bb885f1ff5ffdd5c2d2f`,
`7a95accf0bd751aea45b949af051096cc5d50c8a`,
`f8ff9b97a792576e46ebde5a9bd1f3cefe0f459e`,
`bfc825d769ed58c6bf098e85d72d375ec04601b7`, and
`fc16e9c1f2ef6f76a25165aede9e1ffa8dedecb5`.

## Independent lead-assistant reproduction

The lead assistant independently read the complete, non-truncated recursive tree
for the exact operations anchor
`7f9a9960e8b8ee3d71f9ade5e61cb8571c046ac7` and applied the exact repository
`CHECKPOINT_PATH` expression requiring `-pr<digits>-`.

The direct `research/operations/cycles/` tree has:

- 412 direct entries
- 316 regular `100644` blobs
- 95 exact checkpoint-path blobs
- 221 legacy non-checkpoint regular blobs
- 2,753,449 total legacy bytes
- legacy canonical tuple SHA-256:
  `b838508c2dde7a5609b1981183f7d429d56e828eca37340651a5da077033a01a`
- 96 direct tree containers
- container canonical tuple SHA-256:
  `91934911ed60149d175bbb61e406a7da54b89a4d44fd05d0cd2cbe5ae45326e0`

The recovery's container baseline was correct. Its auxiliary local derivation used
a second, too-broad checkpoint regex that omitted mandatory `-pr<digits>-`.
It therefore classified only 67 blobs as legacy and embedded the wrong legacy
count/digest. The exact verifier rejected this mismatch. This is a fail-close
false positive, not trust acceptance.

## Next ready task

Create a fresh main-based successor in a later cycle that:

1. binds exact legacy count `221`, total bytes `2,753,449`, and digest
   `b838508c2dde7a5609b1981183f7d429d56e828eca37340651a5da077033a01a`;
2. derives fixture classification through the imported exact
   `CHECKPOINT_PATH`, never a separately handwritten regex;
3. adds a derivation-parity regression against the authoritative direct-tree
   fixture;
4. retains exact 96-container identity and parent-edge closure;
5. preserves all query, time, byte, output, ancestry and proof-accounting bounds;
   and
6. reproduces PR #156 and PR #157 failures without relabelling either accepted.

No further retry is allowed in Cycle 218.

## Gate truth

- Source bodies: `0/4` authenticated
- Receipt authority: `NONE/NON_AUTHENTICATING`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`
- Scientific or institutional capability certification: **not claimed**
- `main`: unchanged
