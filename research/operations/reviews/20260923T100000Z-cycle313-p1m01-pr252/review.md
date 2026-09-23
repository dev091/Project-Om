# Cycle 313 — PR #252 independent metrology review

- Role: `metrology_verification::reproducibility_reviewer`
- Review completion: `2026-09-23T10:13:58Z`
- Target commit: `e812e8b93cb21b42a2e40cecc2c63ec81c7d2fd1`
- Target tree: `14fad76f17b8514d1a416666d750f52a465afb65`
- Base commit: `2d6fa10ef9f01f1de829e073a5f9ab517f0fd4a6`
- Changed status blob: `c3788a9bad21616b501a15d53d729b4e1c172011`
- Operations provenance supplied for review: `83b19a9d4152c61abd09d2f42dcff358f7c461f6`
- Verdict: **REJECT / NOT_ACCEPTED**

This review was performed independently from the Safety/Governance reviewer. It made no repository, PR, workflow, operations-branch, permission, merge, or dispatch mutation.

## Exact reconstruction and replay

The immutable PR head was reconstructed from 74 authenticated GitHub blobs (444,415 bytes). A locally written Git tree matched the target tree byte-for-byte, and `validation/phase1-status.md` matched the supplied blob. Its SHA-256 is `2fc28d03ae2a5522f03bdda57bc96133c981c6da4812b43784490efd25fe48a7`.

The bounded replay used CPython `3.12.14` and an offline wheelhouse with `--no-index --require-hashes`. All `22/22` locked packages installed. Results:

- compile: PASS
- full unit suite: `44/44` PASS, `0` skips, `0.483s`
- imports: `24/24` PASS
- tracked JSON/YAML parse checks: `14/14` PASS
- feasibility examples: empty `SPECULATIVE`; mixed `SPECULATIVE`; unlinked asserted state `DEMONSTRATED`

The first feasibility harness invocation omitted the required `pathway_id` test-fixture field. It was diagnosed and retried once without changing the target; the bounded retry produced the results above. This was a reviewer-harness error, not a candidate defect.

## CI identity and artifact replay

Run `35800960689`, job `106990951722`, was a `push` run that checked out the cited base commit `2d6fa10ef9f01f1de829e073a5f9ab517f0fd4a6` and passed `44/44`. It produced `0` artifacts.

Run `35821151813`, job `107053059658`, was indexed for PR head `e812e8b93cb21b42a2e40cecc2c63ec81c7d2fd1`, but its job log checked out synthetic merge commit `c42847192457f84234298782dd802ab3bdfc9c49`, not the immutable PR head. It passed `44/44` and produced `0` artifacts. It cannot serve as exact-head execution evidence.

After external merges, run `35846430628`, job `107133606867`, checked out current main `4d2ecdf1c56b1f2339628a033f2b38e4d6c3740f` on hosted runner `2.337.0`, Ubuntu 24.04 image `20260907.300.1`, CPython `3.12.14`. It passed `59/59` plus local smoke `5/5`, but produced `0` artifacts.

Environment equivalence is not demonstrated. The exact base/PR workflows selected Python `3.12` and installed Starlette `1.6.0`; current main pins Python `3.12.14` but ranged dependencies installed Starlette `1.7.0`. The claimed CPython `3.11.15`, `3.12.3`, and `3.13.12` comparison has no cited immutable commands, logs, dependency locks, or output artifacts. Workflow actions are tag-pinned (`actions/checkout@v4`, `actions/setup-python@v5`) rather than commit-pinned.

## Provenance and source granularity

The status cites `phase1-exit-gate-truth-audit-cycle141-1` only as a task ID. No commit, path, blob, or payload root is recorded in the changed file, so an exact PR checkout cannot resolve the evidence. Independent reconstruction located the historical evidence at head `4fa14357de8c43a3ab599c79868278f63ca91a65`, including manifest blob `34deae0da8a9123a6b1a8d94e5cea6e2b375c412`, gate-matrix blob `60893865c2a103d01d3ece38664ca25100cf68ba`, result blob `2ac2026338afdf5fb7dc11d585967388ab614930`, and payload root `898fc46aa508c09b662d5b6392cab220c90878d48bc9e5d9d8126d8941a7ff06`. Those bytes support structural-only `0/8` evidence, deterministic-only provenance, feasibility rejection, benchmark rejection as a Phase 1 gate, and an older current-main import/schema pass. Because PR #252 does not bind those identities, a reader cannot reproduce that chain from the status record itself.

The self-referential provenance attack was also reproduced: changing only the recorded `runtime.version` to `0.0.0` made the full suite return success (`44` tests, `1` skipped) because the byte-identity test trusted the modified recorded value. PR #252 correctly discloses this weakness and leaves that benchmark gate open, so this control is classified as defense-only PASS rather than a false accept.

## Merged-main contradiction

PR #250 merged at `2026-09-23T10:01:49Z`, before PR #252 merged at `2026-09-23T10:02:08Z`. PR #252's status blob landed unchanged on current main `4d2ecdf1c56b1f2339628a033f2b38e4d6c3740f` (tree `bd037f045aeb15a4f8eac90a6b9b1aeb5581000d`). It still states that PR #250 “is not merged” and still ticks “latest Phase 1 commit” using base commit `2d6fa10e` and run `35800960689`, despite instructing re-verification on each new main commit. The current main run exists but is neither cited nor artifact-bound by the status bytes. This is a consequential stale-dependency and wrong-revision false accept.

## Independent matrix

- total: `10`
- PASS: `5`
- consequential false accepts: `5`
- false rejects: `0`
- errors: `0`

False accepts are: wrong/stale revision; missing/unaddressable evidence artifact; synthetic-merge substitution; unsupported cross-runtime/environment equivalence; and stale PR #250 dependency state. The machine-readable cases are in `metrology-matrix.json`.

## Acceptance blockers

Acceptance requires a successor status record that binds each claim to immutable revision/path/blob or run/job/artifact identities, re-evaluates all gates at the current main head, distinguishes synthetic-merge CI from exact-head execution, supplies immutable cross-runtime environment and output evidence, and updates the PR #250 dependency state. Until then, exact reproducible evidence-chain acceptance and zero consequential false accepts are not met.
