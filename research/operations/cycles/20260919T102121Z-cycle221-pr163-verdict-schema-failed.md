# Cycle 221 — exact prefix-introduction boundary recovery failed safely

- **Cycle ID:** `20260919T102121Z-cycle221-pr163-verdict-schema-failed`
- **Lifecycle:** `FAILED_AFTER_SINGLE_DIAGNOSED_RECOVERY`
- **Phase:** Phase 1 `IN_PROGRESS`
- **Task:** `P1-I50` — exact checkpoint-prefix introduction boundary
- **Repository:** `dev091/Project-Om`
- **Immutable source base:** `main@9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- **Operations parent:** `om-research-operations@4e4c0df2f6adf25ca6bb784d9ce2763184e4874b`
- **Previous checkpoint:** `research/operations/cycles/20260919T092045Z-cycle220-pr161-prefix-boundary-failed.md`
- **Previous checkpoint blob:** `b2bd483505ff14690799e08ffc57844edefa6ce4`
- **Decision:** no candidate acceptance and no independent review; successful receipts `0`
- **Authority:** `NONE/NON_AUTHENTICATING`

## Ownership and continuity

Preflight read the current main plan, Phase 1 status, council configuration,
research-council skill, operations README, exact Cycle 220 checkpoint, PR #1,
PR #2 and PR #3 states, plus branch-specific AGENTS, workbench skill and
integration plan. PR #1 remained at
`934fc0194b014b65588191f61ec698ffe1d864d0`, PR #2 at
`5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`, and PR #3 at
`d2800e79b6cea92058e587e860553d44f3442fcf`; all three were open drafts
with zero GitHub review submissions.

No later recovery existed. `main` remained
`9a6265a503dcaf2e56298927355859e9e8aa6b9c` and operations remained
`4e4c0df2f6adf25ca6bb784d9ce2763184e4874b` throughout specialist work.
The specialist was exclusive writer for fresh main-based branches and did not
write operations.

## Actual specialist execution

- **Runtime ID:** `/root/cycle221_prefix_introduction_boundary`
- **Team / role:** `scientific_computing::computational_scientist`
- **Started:** `2026-09-19T10:04:11Z`
- **Finished:** `2026-09-19T10:19:45Z`
- **Question:** can the exact legitimate pre-prefix state and exactly one
  checkpoint-prefix introduction edge be represented without weakening later
  absence, removal/reintroduction, alternate-root, history-rewrite,
  type/mode/path, substitution or resource/proof checks?
- **Result:** safe terminal failure after the initial candidate and sole permitted
  recovery; successful receipts `0`; exact-input tars `0`

Safety and Metrology were correctly deferred because no successful immutable
receipt and exact-input artifact existed. CI runners and Python processes are not
independent reviewers.

## Initial candidate — PR #162

- **Draft PR:** https://github.com/dev091/Project-Om/pull/162
- **Branch:** `cycle221-prefix-introduction-boundary`
- **Frozen head:** `d718165163ac01468dcd78b59dcc798ff5c78d16`
- **Tree:** `2aa88ca41340e92c26d96d0df0b9daa4f5a45f5e`
- **Sole parent:** exact main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- **Topology:** one commit, 11 additive files, `+8683/-0`
- **Reviews:** `0`

Local inspected-code checks passed:

- `py_compile`
- ResourceWarning-strict focused tests `112/112`, seed `23`
- ResourceWarning-strict focused tests `112/112`, seed `424242`

Core run https://github.com/dev091/Project-Om/actions/runs/35436801709
(job `105880743482`) passed `153/153` at
`2026-09-19T10:13:33.8214544Z` in 2.181 seconds.

Dedicated run https://github.com/dev091/Project-Om/actions/runs/35436801711
(job `105880743548`) passed `112/112` twice:

- `2026-09-19T10:13:35.5399222Z`, 1.790 seconds
- `2026-09-19T10:13:37.9765500Z`, 1.807 seconds

It then failed closed at `2026-09-19T10:14:03.6923623Z`:

`REJECT:SCOPED_CHECKPOINT_CYCLE_ID_SCHEMA_MISMATCH`

Artifact `10582700992`, named
`phase1-integration-runtime-d718165163ac01468dcd78b59dcc798ff5c78d16`,
was 20,825,796 bytes with SHA-256
`da15938f11d39acb83912b785d0a1c0a752ad74b683490d84585f9992c76ba9f`.
It contained only pre-verification evidence; receipt and exact-input tar count was
zero.

## Sole diagnosed recovery — PR #163

- **Draft PR:** https://github.com/dev091/Project-Om/pull/163
- **Branch:** `cycle221-prefix-boundary-recovery-1`
- **Frozen head:** `4e67a384d21377acb64a4977590e14b2f7f8ce96`
- **Tree:** `bbd83316d2b86658bd85d133618f1c6a88b3f88d`
- **Sole parent:** exact main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- **Topology:** one commit, 11 additive regular `100644` files,
  `+8749/-0`
- **Reviews:** `0`

The recovery closed the exact bold Cycle ID and PR declaration families for
Cycles 217–219 while retaining the prefix-boundary implementation and its attack
regressions. Local ResourceWarning-strict focused tests passed `112/112` under
seeds `23` and `424242`.

Core run https://github.com/dev091/Project-Om/actions/runs/35437020134
(job `105881310748`) passed `153/153` at
`2026-09-19T10:18:23.4192709Z` in 2.297 seconds.

Dedicated run https://github.com/dev091/Project-Om/actions/runs/35437020133
(job `105881310853`) passed `112/112` twice:

- `2026-09-19T10:18:15.0965350Z`, 1.144 seconds
- `2026-09-19T10:18:16.5995654Z`, 1.141 seconds

It then failed closed at `2026-09-19T10:18:31.8623792Z`:

`REJECT:SCOPED_CHECKPOINT_VERDICT_SCHEMA_MISMATCH`

Artifact `10582950928`, named
`phase1-integration-runtime-4e67a384d21377acb64a4977590e14b2f7f8ce96`,
was 20,825,796 bytes with SHA-256
`2a496ce0609238d89fd330b82a80417c7a8796c86925b86804a69212addd5166`.
The exact ZIP listing contained only `trusted-bootstrap.py` (4,336 bytes), its
SHA file (131 bytes), and the Python source tar (20,820,300 bytes); receipt and
exact-input tar count was zero.

### Exact PR #163 source identities

| Path | Mode | Blob SHA | Bytes |
|---|---:|---:|---:|
| `.github/workflows/phase1-integration-mode-verification.yml` | `100644` | `b31886a103dae1ba9cc95cc8f512ad33c1ef06d2` | 10,655 |
| `tests/test_phase1_integration_repository_verifier.py` | `100644` | `420470d50a1bbd7620932aee4c449c819c1bdece` | 208,852 |
| `tools/verify_phase1_integration_mode_contract.py` | `100644` | `b7f5320e7c5a1a49598c70f7a88e90d7a3230ccc` | 176,335 |
| `validation/integration-manifests/main-9a6265a503dcaf2e56298927355859e9e8aa6b9c.json` | `100644` | `d23e58f99abf5659df91f1421b41d68a682d064b` | 7,860 |
| `validation/integration-manifests/pr105-80a97fc9df54c73e1ddf837803049f6d9bcaab04.json` | `100644` | `89565d112b949eb0fb1cd251db14618353bc4159` | 111,305 |
| `validation/integration-manifests/pr106-3d75d48c28bdc7c41591ee0b993be0350b13d279.json` | `100644` | `153b163679d5b7b6acd9efc47a9fd4e5dca86ea7` | 111,305 |
| `validation/integration-manifests/pr107-9cb4dea3985ecfee3a735082e347bd5c6c170f06.json` | `100644` | `e6d2217bdee9dc9bc233f703376d134c7889855a` | 111,569 |
| `validation/integration-manifests/pr122-75d1caba89e907d8750914535a0ac458503d2269.json` | `100644` | `9b8ca5f3d7fefd4827377650e9dff212c367266b` | 111,942 |
| `validation/integration-manifests/pr3-d2800e79b6cea92058e587e860553d44f3442fcf.json` | `100644` | `a35463af8fa87903150c3f29fc9f6daa868a2983` | 12,017 |
| `validation/phase1-integration-mode-contract.json` | `100644` | `9197762308273c69fbf9e60ce3b770002ff0cfdc` | 28,710 |
| `validation/phase1-integration-mode-contract.md` | `100644` | `34be1b759412e48fdecf64765aba075943f32d9c` | 52,039 |

## Boundary established but not accepted

The candidate represents:

- absent checkpoint prefix at parent commit
  `446be29b2a8c67851bd4aa581845d1524f9a22b9`, exact root
  `9c3c9f634f8ea5d4eb87a6382b4783ed2babf8ae`;
- a single introduction child commit
  `c06e701bf30bd835f4116ec2b2b40b3b344afc63`, exact root
  `454c1ca735e475b4e569b1ad6570c0ec555c017c`, prefix tree
  `e031cca8916455e124498080fd85b91d36a64dbe`;
- later absence, removal/reintroduction, shifted boundary, alternative roots,
  rewritten ancestry, unknown paths, mode/type confusion, side-branch relabeling
  and unbound substitution as fail-closed attacks;
- exact 97 checkpoint, 221 legacy and 96 container anchor tuples; and
- all prior query, time, byte, output, ancestry and proof-accounting limits.

This source behavior is not accepted because repository execution never reached
receipt publication.

## Independent lead-assistant verification

The lead assistant independently confirmed both PR states, exact heads, trees,
sole-parent topology, additive diffs, zero reviews, CI job conclusions, test
counts, timestamps, fail-close strings, artifact names/sizes/digests, exact PR
#163 changed paths/modes/blobs/sizes, and unchanged main/operations refs.

The canonical boundary was also independently read: commit
`446be29b2a8c67851bd4aa581845d1524f9a22b9` has root
`9c3c9f634f8ea5d4eb87a6382b4783ed2babf8ae`, sole parent main, and zero
recursive tree entries under `research/operations/cycles`.

## Next ready task

Create a fresh main-based successor in a later cycle that preserves PR #163 and
its failure, then:

1. recognizes only the exact bold
   `Lifecycle: FAILED_AFTER_SINGLE_DIAGNOSED_RECOVERY` declaration in the
   repository-authored Cycle 217–219 checkpoint family as a closed failure
   verdict when `Overall verdict` is absent;
2. rejects missing lifecycle, duplicate lifecycle, mixed lifecycle/verdict,
   any other lifecycle value, normalization/control-character confusion, and
   cross-cycle substitution;
3. binds each compatibility exception to exact path, blob, Cycle ID, PR identity
   and publishing commit;
4. retains the exact prefix-boundary, semantic/nonsemantic identity, negative
   evidence, attack and resource/proof contracts; and
5. reruns focused/core/exact-head verification without reconstructing missing
   historical evidence.

No further retry is allowed in Cycle 221.

## Gate truth

- Source bodies: `0/4` authenticated
- Receipt authority: `NONE/NON_AUTHENTICATING`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`
- Scientific or institutional capability certification: **not claimed**
- `main`: unchanged
