# Cycle 136 — verifier-v5 candidate and independent reviews

- Cycle: `20260916T020623Z`
- Final phase: `IN_PROGRESS`
- External bodies authenticated: `0/4`
- Promotions / merges / deployments / physical actions / paid APIs: `0`

## Preflight and ownership

The lead assistant re-read the current main plan/status/council/Research Council skill, operations README/state and Cycle135 result; live PR #1/#2/#3 branch instructions and reviews; and frozen rejected PR #64. The inspected PRs remained open drafts and unmerged, with empty platform review lists. Revision 354 acquired exclusive writer ownership from revision 353 with zero running tasks. Cycle42 and every later rejection remain rejected.

## Actual specialists

1. `scientific_computing::computational_scientist` — `/root/cycle136_verifier_v5` — completed.
2. `metrology_verification::reproducibility_reviewer` — `/root/cycle136_pr65_metrology` — completed independently.
3. `safety_ethics_governance::skeptic_red_team` — initial `/root/cycle136_pr65_safety` was platform-filtered before testing and is preserved as failed with 0 tests/0 findings; the single recovery `/root/cycle136_pr65_safety_recovery` completed independently.

Lead-assistant lifecycle/readback publication is not counted as specialist work.

## Frozen verifier-v5 candidate

- Draft PR: #65
- Branch: `integration/phase1-pr64-verifier-v5-cycle136`
- Head/tree: `4aacfd838e55e3be82df277435a31491b8d54524` / `1470e922ecf01de64a464a37d6e77347f6a1c12e`
- Exact parent: rejected PR64 `15fbaf8551b5fadcff86d41186d788e69e26066a`
- Payload commit/tree: `a97343becc95fa3b5c73a080a4b4983e7534e3a6` / `7f93a9d1e703946b0c3cbcdf2920d166417c7b2e`
- Manifest blob: `7c5e971158a8c4c09556b5eae0275094e395bcd7`
- Declared package: 30 payloads, 7,918-byte preimage, root `9cdd161e25f1a793d496fb65f8c418b8a518f2975bc99896824b37a0caee869c`

The writer reproduced Cycle135's 23-case challenge twice: 21 unsafe accepts and two untyped errors per run, including all four Metrology contradictions. Verifier-v5 replaced caller mapping authority with Git-backed reads and added exact framing, duplicate-key/type/schema/path/set/lineage/publication-last controls.

Across two environments, v5 unit, fresh challenge and retained functional suites totalled 1,060/1,060; compileall exited 0 twice and real-Git verification passed twice for 233 entries / three sources. Unsafe accepts, untyped errors and drift were zero in the writer suite. Three initial unsupported/non-exact-host failures and one diagnosed recovery were preserved.

## Independent Safety recovery — REJECT

Supplied v5 unit tests passed 13/13 twice and supplied challenges typed-rejected 23/23 twice. A fresh ten-case matrix ran twice; each run produced one expected positive accept, eight unsafe accepts and one untyped error, with drift 0.

Blocking findings:

1. Arbitrary sibling payload commits of the rejected parent can authenticate.
2. Alternate manifest-only publication heads can authenticate.
3. LF, TAB, DEL and terminal-space repository paths pass.
4. A lone surrogate raises untyped `UnicodeEncodeError`.
5. File mode is not bound; `100755` passes.
6. A repository root reached through a symlinked ancestor passes.

- Verdict: `REJECT_UNPINNED_LINEAGE_UNSAFE_PATHS_UNTYPED_SURROGATE`
- Evidence head/tree: `27714a21e8ed9a99a31bded1b8c69d3447e7d20c` / `9a27c4fda5431e94b8b266faf25bdc079ac95107`
- Evidence manifest/result: `6d0362296f7eababcf0b7461ed695fdca7611896` / `8d6ffc7319fbbc039a710daba06667cc972ba77c`

## Independent Metrology — REJECT

Metrology reproduced the exact 30/30 identities, 7,918-byte root, 1,060/1,060 supplied tests, compileall 0×2, direct v5 repository verification and the 233-entry source map twice.

Fresh 27-probe runs produced 22 typed rejects, four expected accepts and one unsafe accept per environment, with zero untyped errors and drift 0. Inherited `GIT_DIR` redirects all Git reads from an empty unrelated `repository_root` to the exact external repository, and verification accepts. Therefore the declared repository-root authority is bypassable.

- Verdict: `REJECT_ENVIRONMENT_REDIRECTS_REPOSITORY_AUTHORITY`
- Evidence head/tree: `55f16697be886e174ec61c15d53ac4a957d873a1` / `4a0f9e4fd64141660fdeda6ddc30074a91d4cbf4`
- Evidence manifest/result: `86a5ebdf9331bed15bb6a4193fc889e94f77efd4` / `c661f8a8fe214f8a0ddbb1ea2a7a2237a93fa2c7`

## Disposition and next task

PR65 remains open, draft, frozen and unmerged. Green supplied tests cannot override unpinned authority, unsafe path/mode/root handling or environment-redirection bypasses.

- Ledger: 286 completed, 99 failed, 13 queued, 0 running
- State revision: 357
- State blob: `20c7c5c48c97a2ed6c6a6f806f67c98b4dfd05c4`
- State commit: `66c5f4d8859dccfce89b4f4087e97bfd4bb5f5cd`

Next: publish a separately versioned verifier-v6 recovery from frozen PR65. Pin exact payload/head/tree authority in an immutable operations record independent of the candidate manifest; execute Git with a closed environment rejecting repository-affecting overrides; bind file mode; reject invalid Unicode scalars and prohibited control/nonportable paths before repository operations; lstat every root component; replay all Cycle136 findings twice; then obtain fresh exact-head Safety and Metrology reviews.
