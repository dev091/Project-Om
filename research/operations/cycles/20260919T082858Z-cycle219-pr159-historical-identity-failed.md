# Cycle 219 — historical legacy/container identity recovery failed safely

- **Cycle ID:** `20260919T082858Z-cycle219-pr159-historical-identity-failed`
- **Lifecycle:** `FAILED_AFTER_SINGLE_DIAGNOSED_RECOVERY`
- **Phase:** Phase 1 `IN_PROGRESS`
- **Task:** `P1-I48` — exact CHECKPOINT_PATH authority and legacy baseline
- **Repository:** `dev091/Project-Om`
- **Immutable source base:** `main@9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- **Operations parent:** `om-research-operations@2d147a1b22c72b63f6fd6be5dc3fd32dbc8cc612`
- **Previous checkpoint:** `research/operations/cycles/20260919T080643Z-cycle218-pr157-legacy-baseline-failed.md`
- **Previous checkpoint blob:** `340884213355fc14b09b8860a42842a6ad2261a5`
- **Decision:** no candidate acceptance and no independent review; successful receipts `0`
- **Authority:** `NONE/NON_AUTHENTICATING`

## Ownership and continuity

The current source and operations refs were read before specialist execution and
again after both candidates completed. `main` remained
`9a6265a503dcaf2e56298927355859e9e8aa6b9c`; operations remained
`2d147a1b22c72b63f6fd6be5dc3fd32dbc8cc612`. Both candidates were fresh-main,
one-commit, additive draft pull requests with zero reviews. PR #156 and PR #157
remain rejected and unchanged.

## Actual specialist execution

- **Runtime ID:** `/root/cycle219_exact_legacy_projection`
- **Team / role:** `scientific_computing::computational_scientist`
- **Started:** `2026-09-19T08:08:38Z`
- **Finished:** `2026-09-19T08:27:20Z`
- **Question:** can one exact repository CHECKPOINT_PATH authority bind the
  canonical legacy baseline while retaining container, ancestry, resource, and
  proof-accounting closure?
- **Result:** safe terminal failure after the initial candidate and sole permitted
  recovery; successful receipts `0`; exact-input tars `0`

Safety and Metrology were correctly deferred because no successful immutable
receipt existed. CI runners and Python processes are not independent reviewers.

## Initial candidate — PR #158

- **Draft PR:** https://github.com/dev091/Project-Om/pull/158
- **Branch:** `cycle219-exact-checkpoint-classification`
- **Frozen head:** `53fc62ee2cc97473bd99d5464efad275ac1e3461`
- **Tree:** `17c1dace8e318ad8bad6dab5bba62b2c1de4091e`
- **Sole parent:** exact main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- **Topology:** one commit, ahead 1 / behind 0
- **Diff:** 11 additive files, `+8075/-0`
- **Reviews:** `0`

Core run https://github.com/dev091/Project-Om/actions/runs/35431690167
(job `105867329865`) passed `147/147` at
`2026-09-19T08:19:46.8700879Z`.

Dedicated run https://github.com/dev091/Project-Om/actions/runs/35431690166
(job `105867329877`) passed `106/106` twice:

- `2026-09-19T08:19:45.2051026Z`, 2.865 seconds
- `2026-09-19T08:19:47.8620191Z`, 2.274 seconds

It then failed closed at `2026-09-19T08:20:00.8902454Z`:

`REJECT:CHECKPOINT_INDEX_CONTAINER_IDENTITY_MISMATCH:research/operations/cycles/20260917T000034Z-cycle155-artifacts`

Artifact `10580573754` was 20,825,796 bytes with SHA-256
`65cd355dfd79534816159751f79b301e88314e3203134ba66f6f97ca01e053eb`.
It contained three pre-verification files and no receipt or exact-input tar.

The exact anchor container baseline was correct, but enforcing the anchor tree OID
on every ancestor rejected legitimate additions within the Cycle 155 artifact
directory.

## Sole diagnosed recovery — PR #159

- **Draft PR:** https://github.com/dev091/Project-Om/pull/159
- **Branch:** `cycle219-exact-checkpoint-classification-recovery`
- **Frozen head:** `d182291b130c1a88bbcb14f3443c8df77bf7ef34`
- **Tree:** `c22ecd9a9c16521974c9e1ab6e0b28e4aac16553`
- **Sole parent:** exact main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- **Topology:** one commit, ahead 1 / behind 0
- **Diff:** 11 additive files, `+8130/-0`
- **Reviews:** `0`

Local inspected-code checks passed:

- `py_compile`
- ResourceWarning-strict focused tests `107/107`, seed `23`
- ResourceWarning-strict focused tests `107/107`, seed `424242`

Core run https://github.com/dev091/Project-Om/actions/runs/35431958159
(job `105868042468`) passed `148/148` at
`2026-09-19T08:25:43.5989326Z`.

Dedicated run https://github.com/dev091/Project-Om/actions/runs/35431958206
(job `105868042697`) passed `107/107` twice:

- `2026-09-19T08:25:42.5664502Z`, 1.553 seconds
- `2026-09-19T08:25:44.6097954Z`, 1.513 seconds

It then failed closed at `2026-09-19T08:26:04.5835447Z`:

`REJECT:CHECKPOINT_INDEX_LEGACY_IDENTITY_MISMATCH:research/operations/cycles/20260913T150548Z-cycle79-safety-rejections-and-rpv009-v6.md`

Artifact `10580898807` was 20,825,796 bytes with SHA-256
`e4102ab5cc55715e6a1228ded6730fa12c3443d59b8af9e3a12689a4256a4426`.
It contained three pre-verification files and no receipt or exact-input tar.

### Exact PR #159 source identities

All changed entries were additive regular files with mode `100644`.

| Path | Blob SHA | Bytes |
|---|---:|---:|
| `.github/workflows/phase1-integration-mode-verification.yml` | `166b3c870f5d0dc4a294a0f82804252c6a1ba770` | 10,654 |
| `tests/test_phase1_integration_repository_verifier.py` | `e84b81baee24661b95505a2d0e8c38a98bfc0eb7` | 196,282 |
| `tools/verify_phase1_integration_mode_contract.py` | `229b7d4e1e5d65094c239eb12e391a80771ca4cf` | 164,728 |
| `validation/phase1-integration-mode-contract.json` | `bb523616ebaac3e0c8c2ce47f20545f2a1e22ff3` | 27,353 |
| `validation/phase1-integration-mode-contract.md` | `48711774f700e0810d594f98063b7f815a98e19d` | 45,591 |

The six unchanged manifest blobs remained
`313c082e32e02303723a046d4b96dfaa5f59cc58`,
`be35deb8913a6d8000a7bb885f1ff5ffdd5c2d2f`,
`7a95accf0bd751aea45b949af051096cc5d50c8a`,
`f8ff9b97a792576e46ebde5a9bd1f3cefe0f459e`,
`bfc825d769ed58c6bf098e85d72d375ec04601b7`, and
`fc16e9c1f2ef6f76a25165aede9e1ffa8dedecb5`.

## What the candidates established

Both source candidates preserved:

- operations anchor through Cycle 218;
- one exact `CHECKPOINT_PATH` classifier with mandatory `-pr<digits>-`;
- legacy anchor baseline: 221 blobs, 2,753,449 bytes, digest
  `b838508c2dde7a5609b1981183f7d429d56e828eca37340651a5da077033a01a`;
- container anchor baseline: 96 trees, digest
  `91934911ed60149d175bbb61e406a7da54b89a4d44fd05d0cd2cbe5ae45326e0`;
- authoritative fixture parity and PR #156/#157 regression tests;
- existing query, time, byte, output, ancestry, and proof-accounting limits; and
- receipt authority `NONE/NON_AUTHENTICATING` with source bodies `0/4`.

These local/software successes do not establish trust acceptance.

## Independent lead-assistant reproduction

The lead assistant independently confirmed the exact heads, trees, sole-parent
topology, additive diffs, zero reviews, CI jobs, artifact metadata, logs, and
unchanged refs.

Repository commit history also independently confirms legitimate historical
evolution:

- the Cycle 79 legacy file was created at
  `4f26cbd1564856995aba5b17ed4d86e1f71412e1` and corrected at
  `267f55f7c527ac19d753ef584a60c0137342b081`;
- the Cycle 155 artifact tree received multiple separately committed children,
  including `e8ae6f1c797f253ec82790f17e4ced86c6f9c425` through
  `c18ebc09a4dcffd47e09357d48e61bbfae4528c6`.

Therefore exact anchor OIDs cannot be imposed on every ancestor for nonsemantic
legacy files or artifact containers. The failures are safe false positives, not
evidence of source/run authentication.

## Next ready task

Create a fresh main-based successor in a later cycle that:

1. retains exact anchor tuples for all 221 legacy files and 96 containers;
2. permits historical OID evolution only as a commit-bound parent-edge event for
   nonsemantic legacy/container entries;
3. requires path, regular/tree mode, object type, ancestry identity, and bounded
   object identities at every observed commit;
4. prohibits removal/reintroduction, type/mode confusion, unknown paths,
   unbound substitution, and history rewriting;
5. keeps semantic exact `CHECKPOINT_PATH` checkpoint blobs byte-immutable under
   the existing earliest-introduction and negative-evidence rules;
6. adds regressions for PR #158 container evolution and PR #159 legacy correction;
   and
7. preserves every existing resource and proof-accounting bound.

No further retry is allowed in Cycle 219.

## Gate truth

- Source bodies: `0/4` authenticated
- Receipt authority: `NONE/NON_AUTHENTICATING`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`
- Scientific or institutional capability certification: **not claimed**
- `main`: unchanged
