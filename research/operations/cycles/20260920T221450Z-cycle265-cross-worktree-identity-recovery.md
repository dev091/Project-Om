# Cycle 265 — cross-worktree repository identity recovery

- Cycle ID: `20260920T221450Z-cycle265-cross-worktree-identity-recovery`
- Task: `P1-T01`
- Actual specialist: `scientific_computing::computational_scientist`
- Runtime ID: `/root/cycle265_cross_worktree_identity_recovery`
- Source baseline: PR #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- Prior frozen failure: PR #226 `42239a2b128a9ce03e7cb740f848ffe8e5a2ccb1`
- Final status: **BOUNDED CANDIDATE PUBLISHED; INDEPENDENT REVIEWS REQUIRED**

## Ownership and scope

Exclusive ownership was checked before edits. The implementation was rebuilt from the current PR #2 head and did not modify `main`, PR #1, PR #2, PR #3, PR #226, permissions, credentials, billing, deployments, physical equipment, or another repository. No model API was used. PR #227 remains the frozen initial candidate. PR #228 was closed without merge after its branch advanced to a no-op dispatch commit; PR #229 preserves the exact successfully tested recovery commit.

## Implementation

Review target:

- Draft PR: https://github.com/dev091/Project-Om/pull/229
- Frozen head: `bb177013ba9488a53ceeb086f535fc6b1593618c`
- Tree: `6255cc66fe7160d5a69b214d61607c42528759b1`
- Base: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`

The recovery removes the ephemeral absolute checkout locator from canonical repository identity hashing while retaining it as diagnostic-only data. The canonical identity still binds the source revision, tree, exact repository path and directory inventory, file blobs, manifest, workflow and task identities. It adds cross-worktree positive equivalence and fail-closed coverage for foreign revision/tree, inventory omission/substitution, absolute-locator spoof/rebinding, sibling receipt/transcript relabel, and manifest rebinding. Cycle 261–264 protections remain. The exact focused contract remains 27 targets across 6 modules; the Cycle 264 regression was folded into an existing target.

The single diagnosed recovery also bounds legitimate transient Python cache growth: one complete topology rewalk is permitted only when a snapshot has a transient missing/new-path discontinuity; directory/file evolution must retain inode identity, permitted type/mode/owner/link invariants and monotonic supervised growth. Later mutation, shrink, substitution and unobserved growth remain rejecting.

## Initial candidate retained as negative evidence

- Draft PR #227: `0553fc99911106427c63fa382b312264ec5ebbf0`
- Tree: `be2ad5db6ccae304ab76b3e181c20d34a6ffe447`
- Run: https://github.com/dev091/Project-Om/actions/runs/35539554597
- Job: `106154632443`
- Result: focused `45/45` twice; full `207/208`, with `WorkbenchCliPackageTests.test_success_package_contains_full_evaluation_and_exact_ledger_row` failing because the exact post-walk tuple rejected legitimate recursive directory nlink growth.
- Artifact `10613922835`: 650,473 bytes; ZIP SHA-256 `529616e0daad5f2ab53e676be42ed7319ad9b740cd23cf17b65820f48624aaf3`; 419 files; 134 receipts, 134 event ledgers, 134 transcripts.
- Production and authentication gates did not run. This result remains failed and is not relabeled.

## Recovery execution

Repository-owned publication for the frozen recovery head was canonical, recursively sorted, exactly one-newline terminated and read back before the accepted run:

- Authority record commit: `b3ef14dc06f4971b75f22c3cab339bd597b0f862`
- Revision registry commit: `7f1c28786984e27695d982f9ec2f1ee15c8c86c4`
- Readiness commit: `b88dfde209a492334f3c86d274f67e99012e3804`
- Final same-head dispatch readiness: authority `f28f8d7b6ff4261e5e860348eef911215255cb46`, registry `74e8144069ff5476e475f4a6363e4c92262b4125`, readiness `5969f785b1c93d89ad096cddbc3e0f227223d080`.

The first same-head workflow event was retained as a transient negative result:

- Run https://github.com/dev091/Project-Om/actions/runs/35540565203, job `106157319451`
- Created/started `2026-09-20T22:05:08Z`; completed `2026-09-20T22:06:55Z`
- Focused gates passed, but the full suite had the same CLI-package internal-verification failure and production/index stages were skipped.

The one permitted same-head transient replay passed:

- Run: https://github.com/dev091/Project-Om/actions/runs/35540577992
- Job: `106157350910`
- Created/started `2026-09-20T22:05:22Z`; completed `2026-09-20T22:07:07Z`
- Checkout, frozen-head/tree proof, clean status, dependency setup, exact 27-target/6-module agreement, authority/readiness, both focused seeds, full gate, production batch, candidate-index construction, upload and ordered gates all passed.
- Focused seed 23: `45/45` PASS
- Focused seed 424242: `45/45` PASS
- Full seed 17: `208/208` PASS
- Production: `3/3` tasks succeeded; independent model agents started: `0`
- All status captures were clean.

## Retained artifact and external anchor

- Artifact ID: `10614149090`
- Artifact name: `cycle265-cross-worktree-identity-recovery-evidence`
- ZIP size: 818,331 bytes
- Independently calculated ZIP SHA-256: `cd6753cd1b80d24d0eb1fd8968f9b0fe7360cc435a7c77d0dd2bf347df5b8ae4`
- Extracted files: 456
- Checksum manifest: 455/455 entries verified; SHA-256 `7590fea6ac1e1f3774480178498fe5d7fb2ffbd893c7da910290c0190bea8288`
- Receipts/events/transcripts: `139/139/139`
- Candidate index: one candidate-authenticating record, two non-authenticating zero-pair execution records, 10 observations and 5 stable pairs.
- Candidate-index SHA-256: `d155a9c08017ef267a1edd71c23b770407c3c9f8b9bc4590c1817fcd06171225`

Immutable anchor:

- Path: `research/operations/evidence-anchors/by-revision/bb177013ba9488a53ceeb086f535fc6b1593618c.json`
- Anchor publication commit: `67369343cfdb96321975027526bc1069d5b96795`
- Anchor blob: `a4dd47ae5eb39a6fb0b123a1282b6d0d26f4ae4e`
- Repository read-back bytes equal the canonical published bytes.
- The exact `verify_operations_anchored_artifact` verifier returned `True` against the downloaded ZIP/extracted artifact, exact source head/tree, and repository-read-back authority, registry, readiness and anchor Git-object identities.

This is bounded run/source evidence, not scientific capability certification and not institutional authority. Missing source-body evidence remains unverified.

## Gate state and next dependency

The exact frozen head and external artifact anchor are now ready for independent, non-colluding reviews:

1. `P1-S01 safety_ethics_governance::skeptic_red_team`: challenge PR #229 exact head `bb177013ba9488a53ceeb086f535fc6b1593618c`.
2. `P1-M01 metrology_verification::reproducibility_reviewer`: independently replay the same exact head/artifact/anchor.

Neither review was performed by this specialist. P1-T01 remains a review candidate until both independent verdicts are recorded. Vishnu remains `NOT_GRANTED`; Mahesh remains `DIGITAL_ONLY`; Phase 1 remains `IN_PROGRESS`.

Unchanged primary refs observed at cycle close:

- `main`: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`
