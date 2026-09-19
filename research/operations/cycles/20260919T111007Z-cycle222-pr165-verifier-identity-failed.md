# Cycle 222 — exact failure-lifecycle recovery failed safely

- **Cycle ID:** `20260919T111007Z-cycle222-pr165-verifier-identity-failed`
- **Lifecycle:** `FAILED_AFTER_SINGLE_DIAGNOSED_RECOVERY`
- **Phase:** Phase 1 `IN_PROGRESS`
- **Task:** `P1-I51` — exact historical failure-lifecycle compatibility
- **Repository:** `dev091/Project-Om`
- **Immutable source base:** `main@9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- **Operations parent:** `om-research-operations@a70e138abc42c24736e7a3da0aabba453d85dff7`
- **Previous checkpoint:** `research/operations/cycles/20260919T102121Z-cycle221-pr163-verdict-schema-failed.md`
- **Previous checkpoint blob:** `c25cfd6bb02be4f0c11e07727281fa534a126333`
- **Decision:** no candidate acceptance and no independent review; successful receipts `0`
- **Authority:** `NONE/NON_AUTHENTICATING`

## Ownership and continuity

Preflight re-read the current main plan, Phase 1 status, council configuration,
research-council skill, operations README, Cycle 221 checkpoint, PR #1/#2/#3
heads and reviews, and branch-specific AGENTS, workbench skill and integration
plan. No later recovery or concurrent owner existed.

`main` remained `9a6265a503dcaf2e56298927355859e9e8aa6b9c`;
operations remained `a70e138abc42c24736e7a3da0aabba453d85dff7`
through specialist work. PR #1 remained
`934fc0194b014b65588191f61ec698ffe1d864d0`, PR #2
`5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`, and PR #3
`d2800e79b6cea92058e587e860553d44f3442fcf`, all open drafts with zero
GitHub review submissions.

## Actual specialist execution

- **Runtime ID:** `/root/cycle222_exact_failure_lifecycle`
- **Team / role:** `scientific_computing::computational_scientist`
- **Started:** `2026-09-19T10:56:31Z`
- **Finished:** `2026-09-19T11:08:54Z`
- **Question:** can only the exact repository-authored Cycle 217–219
  `FAILED_AFTER_SINGLE_DIAGNOSED_RECOVERY` lifecycle declarations serve as
  closed failure verdicts when `Overall verdict` is absent, while all
  prefix/history/identity/resource contracts remain closed?
- **Result:** safe terminal failure after the initial candidate and sole permitted
  recovery; successful receipts `0`; exact-input tars `0`

Safety and Metrology were correctly deferred. CI runners and Python processes
are not independent research reviewers.

## Local inspected-code gate

- `python3 -m py_compile tools/verify_phase1_integration_mode_contract.py tests/test_phase1_integration_repository_verifier.py` — PASS
- ResourceWarning-strict focused tests, seed `23`: `114/114` PASS in 1.279 seconds
- ResourceWarning-strict focused tests, seed `424242`: `114/114` PASS in 1.274 seconds

## Initial candidate — PR #164

- **Draft PR:** https://github.com/dev091/Project-Om/pull/164
- **Branch:** `cycle222-exact-failure-lifecycle`
- **Frozen head:** `c0e6694c6353780ef078f6245d22af9029256d5f`
- **Tree:** `413b6ac6bd9e2872a035e6db6c6007f4893e9de4`
- **Sole parent:** exact main
- **Topology:** one commit, 11 additive files, `+8936/-0`
- **Reviews:** `0`

Core run https://github.com/dev091/Project-Om/actions/runs/35439028049
(job `105886526339`) passed `155/155` at
`2026-09-19T11:03:01.2915677Z` in 2.918 seconds.

Dedicated run https://github.com/dev091/Project-Om/actions/runs/35439028027
(job `105886525941`) passed `114/114` twice:

- `2026-09-19T11:02:58.0371863Z`, 1.741 seconds
- `2026-09-19T11:03:00.7435004Z`, 2.044 seconds

It then failed closed at `2026-09-19T11:03:30.5189882Z`:

`REJECT:MANIFEST_BYTES_MISMATCH:main`

Artifact `10583157228`, named
`phase1-integration-runtime-c0e6694c6353780ef078f6245d22af9029256d5f`,
was 20,825,796 bytes with SHA-256
`e89acb56da7b390b51010e2712bd88118dcbaaa169662fbe0d04acf9c99032c7`.
Receipt and exact-input tar count was zero.

Diagnosis: PR #163-derived workflow and six manifests contained newline-altered
bytes rather than the canonical pinned blobs.

## Sole diagnosed recovery — PR #165

- **Draft PR:** https://github.com/dev091/Project-Om/pull/165
- **Branch:** `cycle222-exact-failure-lifecycle-recovery-1`
- **Frozen head:** `513baade2325f5df39e09fa82225a663cb733eb2`
- **Tree:** `0e5f716347b56753a7f39d3f1c776d7a9f2a32b2`
- **Sole parent:** exact main
- **Topology:** one commit, 11 additive regular `100644` files,
  `+8929/-0`
- **Reviews:** `0`

The recovery restored canonical workflow and six manifest blobs without changing
the intended lifecycle logic or resource/proof limits.

Core run https://github.com/dev091/Project-Om/actions/runs/35439153397
(job `105886848431`) passed `155/155` at
`2026-09-19T11:05:46.4077471Z` in 3.252 seconds.

Dedicated run https://github.com/dev091/Project-Om/actions/runs/35439153392
(job `105886848429`) passed `114/114` twice:

- `2026-09-19T11:05:45.6738427Z`, 1.843 seconds
- `2026-09-19T11:05:48.0392561Z`, 1.752 seconds

It then failed closed at `2026-09-19T11:06:18.4995606Z`:

`REJECT:INTEGRATION_VERIFIER:IDENTITY_MISMATCH`

Artifact `10583357109`, named
`phase1-integration-runtime-513baade2325f5df39e09fa82225a663cb733eb2`,
was 20,825,796 bytes with SHA-256
`a6c6072cdcd8638a9628e56492184886e151d9bf50d40424dbe969545313b1d7`.
Its download returned transient HTTP 502 twice, so archive contents are not
claimed. The run log proves failure before receipt publication; receipt and
exact-input tar count was zero.

### Exact PR #165 source identities

| Path | Mode | Blob SHA | Bytes |
|---|---:|---:|---:|
| `.github/workflows/phase1-integration-mode-verification.yml` | `100644` | `166b3c870f5d0dc4a294a0f82804252c6a1ba770` | 10,654 |
| `tests/test_phase1_integration_repository_verifier.py` | `100644` | `7fb479fba657878c4acbba9d99b6ebf0b33d530c` | 212,588 |
| `tools/verify_phase1_integration_mode_contract.py` | `100644` | `9b857908c40d11689ab4b1b053e420cf87079f23` | 179,349 |
| `validation/integration-manifests/main-9a6265a503dcaf2e56298927355859e9e8aa6b9c.json` | `100644` | `313c082e32e02303723a046d4b96dfaa5f59cc58` | 7,859 |
| `validation/integration-manifests/pr105-80a97fc9df54c73e1ddf837803049f6d9bcaab04.json` | `100644` | `be35deb8913a6d8000a7bb885f1ff5ffdd5c2d2f` | 111,304 |
| `validation/integration-manifests/pr106-3d75d48c28bdc7c41591ee0b993be0350b13d279.json` | `100644` | `7a95accf0bd751aea45b949af051096cc5d50c8a` | 111,304 |
| `validation/integration-manifests/pr107-9cb4dea3985ecfee3a735082e347bd5c6c170f06.json` | `100644` | `f8ff9b97a792576e46ebde5a9bd1f3cefe0f459e` | 111,568 |
| `validation/integration-manifests/pr122-75d1caba89e907d8750914535a0ac458503d2269.json` | `100644` | `bfc825d769ed58c6bf098e85d72d375ec04601b7` | 111,941 |
| `validation/integration-manifests/pr3-d2800e79b6cea92058e587e860553d44f3442fcf.json` | `100644` | `fc16e9c1f2ef6f76a25165aede9e1ffa8dedecb5` | 12,016 |
| `validation/phase1-integration-mode-contract.json` | `100644` | `9197762308273c69fbf9e60ce3b770002ff0cfdc` | 28,710 |
| `validation/phase1-integration-mode-contract.md` | `100644` | `cd8f56e23773e8621fb20b65c0651fed0f879331` | 53,900 |

## What was implemented but not accepted

The source candidate added exact path/blob/Cycle ID/PR/publishing-commit binding
for Cycle 217–219 failure lifecycle compatibility, including negative tests for
missing, duplicate, mixed, substituted and normalization-confused declarations.
It retained the exact absent-prefix/single-introduction contract, all later
absence/removal/reintroduction/alternate-root/history-rewrite attacks, exact
97/221/96 anchor tuples, and all resource/proof budgets.

The runtime contract still pinned an older verifier identity
(`e94b6d...`, 164,195 bytes) instead of the exact implemented verifier blob
`9b857908c40d11689ab4b1b053e420cf87079f23`, 179,349 bytes. Consequently,
repository execution never reached receipt publication. No source/run trust or
scientific capability is accepted.

## Independent lead-assistant verification

The lead assistant independently confirmed both PR states, exact heads, trees,
sole-parent topology, additive diffs, zero reviews, CI job conclusions, exact
test counts/timestamps/fail-close strings, artifact metadata, exact PR #165
changed paths/modes/blobs/sizes, and unchanged main/operations refs.

## Next ready task

Create a fresh main-based successor in a later cycle that:

1. reuses exact verifier blob
   `9b857908c40d11689ab4b1b053e420cf87079f23` and canonical workflow/manifests;
2. updates only the contract's `integration_verifier.identity` to that exact
   SHA and 179,349 bytes;
3. adds regressions rejecting stale verifier SHA, stale size, independent
   SHA/size substitution, and normalization/type confusion;
4. preserves PR #164/#165 failures, lifecycle compatibility, prefix boundary,
   all attacks and all resource/proof budgets; and
5. reruns exact-head verification without reconstructing missing historical
   receipts.

No further retry is allowed in Cycle 222.

## Gate truth

- Source bodies: `0/4` authenticated
- Receipt authority: `NONE/NON_AUTHENTICATING`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`
- Scientific or institutional capability certification: **not claimed**
- `main`: unchanged
