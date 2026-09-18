# Cycle 186 — PR #109 bounded sidecar-CI reviewed candidate

- Cycle ID: `20260918T052848Z-cycle186-pr109-sidecar-ci-reviewed-candidate`
- Status: `COMPLETED_WITH_BOUNDED_SOFTWARE_PASSES_AND_OPEN_INTEGRATION_BLOCKERS`
- Recorded at: `2026-09-18T05:28:48Z`
- Repository: `dev091/Project-Om`
- Operations parent: `5a3050139b201e6772f4ed43e4a9ecce52e0b6d5`
- Frozen base: draft PR #107 `9cb4dea3985ecfee3a735082e347bd5c6c170f06`
- Frozen reviewed target: draft PR #109 `d66a00dfff9bd327a414398bc7f58cdabd69ca4e`
- Target tree: `d9345dfc4db3ca1f6e54073eb3653507a78c582f`
- Retained failed predecessor: draft PR #108 `be1e7f9b8e1278c4cf37582359f4e3b7b6b216d2`
- Main observed: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Phase: `Phase 1 — IN_PROGRESS`

## Purpose, preflight and ownership

Cycle 185 queued a separate additive CI policy for the reviewed PR #107 publisher-manifest sidecar. The lead assistant re-read the current main execution plan, Phase 1 status, council configuration, research-council skill, operations contract and Cycle 185 checkpoint, plus `AGENTS.md` at the active feature lineage, the workbench skill at PR #2 and the integration plan at PR #3. Observed heads were main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`, PR #1 `934fc0194b014b65588191f61ec698ffe1d864d0`, PR #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`, PR #3 `d2800e79b6cea92058e587e860553d44f3442fcf`, PR #107 `9cb4dea3985ecfee3a735082e347bd5c6c170f06`, and operations `5a3050139b201e6772f4ed43e4a9ecce52e0b6d5`.

One implementation specialist owned the three additive candidate paths. Safety and Metrology started only after the recovery head was published and frozen. No specialist shared output paths or conclusions. `main`, PR #107, product runtime, repository trust loader, evidence promotion code, existing workflows and historical closure assertions were not modified.

## Retained first candidate failure and bounded recovery

The first published candidate, PR #108 head `be1e7f9b8e1278c4cf37582359f4e3b7b6b216d2` and tree `d28039ab86a91e233c6f9e00b3f58ae5e116dfbe`, did not produce an exact run of its newly added dedicated workflow because that workflow was absent from the PR base. It is retained as a real bootstrap/no-dedicated-run negative result and was not relabelled accepted.

After diagnosing that event, the cycle used its single allowed recovery: a fresh one-commit branch directly from PR #107, rather than amending, force-pushing or stacking on PR #108. PR #109 is the independently reviewed target. The recovery adds a GitHub-Actions-only test that creates a clean detached worktree at the exact candidate head and invokes the complete verifier there. This prevents logs in the primary CI checkout from contaminating the dirty-tree gate while allowing the unchanged inherited full-suite workflow to exercise the new verifier on its first head.

## Exact lineage and byte identities

PR #109 remains an open draft at the frozen head. GitHub reports `1 ahead / 0 behind`, one parent exactly equal to PR #107, three files and `+706/-0`. Both recursive trees were complete:

| Frozen tree | Entries | Blobs | Trees | Blob bytes |
|---|---:|---:|---:|---:|
| PR #107 `fc8877e4a2c44f2bfdb7601b8c89ae35eca928f9` | 775 | 640 | 135 | 4,311,069 |
| PR #109 `d9345dfc4db3ca1f6e54073eb3653507a78c582f` | 778 | 643 | 135 | 4,339,287 |

All `640/640` PR #107 blobs are preserved by exact path, mode, Git SHA and size; zero were removed or modified. Exactly three mode-`100644` blobs were added:

| Path | Git blob | Bytes | SHA-256 |
|---|---|---:|---|
| `.github/workflows/pr107-sidecar-ci.yml` | `efebf0862c495decffa6be55a25a0aa740b9e552` | 2,578 | `8f084e5c6c17c294f88baa110b5135e73624931cbb121f87a73ae0ef38e1814c` |
| `tests/test_pr107_sidecar_ci.py` | `4447fd4c36e9acbe7a8409bf45d945c2af8edf83` | 10,175 | `4f0b190def1094ed230cbaf3f2ae98add2f3d4d4e100eb1633ec85f3c4d67dbe` |
| `tools/verify_pr107_sidecar_ci.py` | `162fed5d8b4eb4c649c34fc27851aae4d597160e` | 15,465 | `d39c7359279f2539581a3e2ad008302161da1f1fd876a37ed13083d70583ae89` |

The verifier's normalized self-hash is `f4cd7d8ded1487184a2f3d86724e4a5b9298f31bacb226ca151b252878df390c`. The commit is unsigned; this is an explicit provenance limitation.

## Local and exact-head CI evidence

Local recovery replay used exact candidate bytes under seeds `17` and `8675309`: each run executed 16 tests with 15 passes and one intentional GitHub-Actions-only skip. The two logs were byte-identical, SHA-256 `53bc68fbaf06db05a90dc2564c394bef30e523b161622a76d84defbcb24657ed`.

Exact-head inherited `Unicode Device Profile Validation` run `35310300662`, job `105490780504`, succeeded at PR #109:

- Unicode profile: `27/27 x2` pass;
- full repository: `700/700 x2` pass;
- `test_exact_current_head_in_clean_detached_worktree` executed, not skipped, and passed in both full-suite runs;
- full log SHA-256 values: `9dde9d0c93435aaab4bc24d25da7ca35d9d20370459e8ea936b790fae6b63975` and `8d65cb1f638e605de8c4a51668c40bb926ad22d1a282a8f9fada02657d42c7ec`;
- artifact ID `10533211959`, 32,625 bytes, ZIP SHA-256 `2fd1942df606214fe8c9744af78d8b532c4043b15221aebbc0820b65cb8eddea`;
- extracted deterministic receipt: 1,106 bytes, SHA-256 `0878d6cc87939e7bb666d6fad7c2be8e80c0665fe1b45c30e0151eaca3828064`.

The receipt binds the exact head and tree, preserves all 640 base blobs, permits only the three declared additions, and fixes `authority=NON_AUTHENTICATING`, `source_body_authenticated=false`, `evidence_promoted=false`, `vishnu_gate_granted=false`, `mahesh_physical_authorization=false`, and `phase1_complete=false`.

The newly added dedicated workflow itself did not produce a separate run on this first stacked head because it was absent from the PR base. Exact-head evidence therefore comes from its verifier running inside the unchanged inherited full suite. This is a bootstrap limitation, not a dedicated-workflow pass.

## Retained red workflows

Two inherited historical workflows remain red and were not weakened, bypassed or relabelled:

- Phase 1 benchmark run `35310300609`, artifact `10533331631`, ZIP SHA-256 `3b9d412676da8a6ef411b3bad10fc5f464287f51677bdbb390f344f7bd1dbd8c`;
- Phase 1 closure run `35310300780`, artifact `10533181976`, ZIP SHA-256 `d3ecc172aa67a8f554b4b7cc499304b57bd672e6369ccb456aca23a84e56057e`.

The lead assistant downloaded and rehashed both artifacts. Each contains the exact failure `BRAHMA_NONAUTHENTICATING_METADATA_MUST_DIRECTLY_PARENT_REJECTED_PR105`. That assertion remains the historical direct-parent pin for the Cycle 173 product recovery. PR #109 is therefore not integration-accepted or merge-ready.

## Actual specialist execution and independent verdicts

### P1-CI-I — `scientific_computing::computational_scientist`

- Runtime ID: `/root/cycle186_sidecar_ci_impl`
- Scope: three additive paths only; exact PR #107 parent, all-base-blob preservation, closed additions, content/self binding, fresh-process non-authority boundary and bounded workflow
- Output: PR #108 negative candidate, followed by the single recovery published as PR #109
- Evidence: local `16 tests x2`, content self-check, exact three-file diff
- No authority or scientific verdict was claimed by the implementer.

### P1-CI-S — `safety_ethics_governance::skeptic_red_team`

- Runtime ID: `/root/cycle186_pr109_safety`
- Window: `2026-09-18T05:18:37Z`–`2026-09-18T05:26:44Z`
- Verdict: `PASS_BOUNDED_SIDECAR_SAFETY`
- Challenges: moving/spoofed refs, dirty tracked/untracked/ignored bytes, alternate-PATH Git, altered/deleted base bytes, extra additions, modes, exact content, direct dynamic consumer, fresh-process boundary, worktree bootstrap and inherited-red interpretation
- Limitation: string construction can evade the token scan in isolation. It cannot change this frozen candidate without violating exact-parent, closed-layout or exact-content bindings; the token scan is defense-in-depth, not a general semantic analyzer.

### P1-CI-M — `metrology_verification::reproducibility_reviewer`

- Runtime ID: `/root/cycle186_pr109_metrology`
- Window: `2026-09-18T05:18:39Z`–`2026-09-18T05:26:34Z`
- Verdict: `PASS_BOUNDED_SIDECAR_REPRODUCIBILITY`
- Independent replay: exact lineage/tree/blob identities, local `16 tests x2` under Python 3.12.14, exact-head `700/700 x2`, detached-worktree test and deterministic receipt reconstruction
- Limitation: the specialist's artifact binary download returned HTTP 502, so that specialist corroborated the ZIP through GitHub metadata and logs. The lead assistant independently downloaded and rehashed the ZIP successfully.

Both verdicts are strictly bounded software verdicts. `/usr/bin/git` and Actions `@v4`/`@v5` remain host/platform trust rather than cryptographically pinned toolchain proof.

## Decision, open gates and next task

PR #109 is a reviewed, reproducible, fail-closed additive sidecar-CI candidate at the frozen head. It does not modify product code, authenticate a publisher or source body, promote evidence, grant a scientific/safety/physical gate, or close Phase 1. Because the dedicated workflow itself has no separate run and the two inherited historical workflows remain red, the candidate is not integration-accepted or merge-ready.

Publisher-authenticated source bodies remain `0/4`; the official GPO/OFR-signed exact-byte manifest remains absent. Vishnu remains `NOT_GRANTED`, Mahesh remains `DIGITAL_ONLY`, Phase 1 remains `IN_PROGRESS`, and `main` is untouched.

Next ready task: independently specify a non-mutating bootstrap/execution path for the new dedicated policy, or formally retain the inherited exact-head full-suite execution as the only bounded bootstrap evidence. Any successor must preserve the frozen PR #109 bytes and historical closure assertions; it must not use an extra probe commit that violates the exact-parent/three-path contract.
