# Cycle 264 — repository-owned zero-pair eligibility reached production, cross-worktree revalidation failed closed

- **Cycle:** 264
- **Task:** `P1-T01`
- **Actual specialist:** `scientific_computing::computational_scientist`
- **Runtime ID:** `/root/cycle264_zero_pair_eligibility_recovery`
- **Window:** 2026-09-20T20:55:59Z to 2026-09-20T21:24:04Z
- **Outcome:** `FAILED_CLOSED`
- **Base:** PR #2 head `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- **Prior checkpoint:** `63721127b0cb6a52c0428f2c47d0689251ded6be`

## Bounded remediation

The candidate adds schema-2.1 repository-owned execution-task contracts bound into the exact manifest. `compile` is the sole authentication-eligible pair-bearing task. `improvement-tests` and `numerical-example` remain exact-head execution evidence but are explicitly `EXECUTION_NON_AUTHENTICATING` and require zero topology pairs. The candidate index independently binds task identity, command contract, source revision/tree, manifest blob/bytes, filename prefix, receipt, descriptor-event ledger and transcript. Omission, relabel, task substitution, manifest rebinding, zero-pair promotion, foreign-revision and mixed/duplicate-index attacks were added.

## Initial attempt retained

[Draft PR #225](https://github.com/dev091/Project-Om/pull/225) is frozen at `e6f7e745f82378a85fe0e79131f1319d66a538f1` (tree `202d0dbdaea08ef29e0dfec531245846622cce45`). [Run 35538038924](https://github.com/dev091/Project-Om/actions/runs/35538038924), job `106150499377`, passed checkout, dependencies, target/module agreement and repository authority, then failed focused seed 23 because old schema-1.0 fixture transcripts were no longer admitted as diagnostic-only evidence and an empty candidate set was rejected. Artifact `10613299679` is 67,670 bytes, 43 entries (232,323 uncompressed bytes), SHA-256 `e36aeba1409f91b61e52f60281658902cc106dc459099da36a87deb2494c45eb`. PR #225 will not be rerun.

## Single recovery candidate and immutable records

[Draft PR #226](https://github.com/dev091/Project-Om/pull/226) is frozen at `42239a2b128a9ce03e7cb740f848ffe8e5a2ccb1` (tree `6ef287edd76a46e42bb65100df9464c60429f2a7`). Legacy schema-1.0 transcripts are accepted only in the explicitly non-authenticating diagnostic index; schema-2.1 candidate authentication remains strict. An empty candidate corpus returns `UNVERIFIED`.

- manifest blob `632f8516fd033468ea400061b899e465c78454cb`, SHA-256 `f0d054588c9a22e93602e82981379ee27682fabcc4521a930edc19ebe6774e01`, 6,736 bytes
- workflow blob `407ddeff56938c1b47440884bc1300fcacb01377`, SHA-256 `857bb05963f0da12cf36f26930538e9e906bc804762f126e1599154af75ef3f0`, 14,808 bytes
- authority commit `c40ea5aea9bfc1f4169aef663471b5b3d6c76c61`, blob `e74944e832a95b9c4a117fa84074a0c6efe411c8`
- registry commit `585271b36421d1478be102dd1bec5dbc2ff3e982`, blob `e51d253102571cd7a992ee71deaf7df70bda2f76`
- readiness commit `ac1cf2d2752049bd684af1a9d45425635d33dd48`, blob `93703be64b8ec714ae5995bfa7fba9631da87ecf`

All three records were serialized as recursively sorted compact JSON plus exactly one newline, published authority → registry → readiness, and read back from their exact commits before PR dispatch.

## Exact recovery execution evidence

[Run 35538313597](https://github.com/dev091/Project-Om/actions/runs/35538313597), job `106151244776`:

- checkout, dependencies, exact 28-target/six-module agreement and authority/readiness: PASS
- focused seed 23: `46/46` PASS in 9.713 s
- focused seed 424242: `46/46` PASS in 9.090 s
- full repository gate: `209/209` PASS in 46.063 s
- bounded production: `3/3` tasks succeeded; independent model agents started: `0`
- production classification before index revalidation: one `CANDIDATE_AUTHENTICATING` compile transcript with eight stable pairs; two `EXECUTION_NON_AUTHENTICATING` zero-pair transcripts
- all checkout status captures were clean
- retained raw evidence: 139 receipts, 139 event ledgers, 139 transcripts
- artifact `10612978848`: 748,240 bytes, 453 entries (2,554,766 uncompressed bytes), independently rehashed SHA-256 `c17daa477f61a1f50e1b13b174bf8ce9095659ce5fe021e2f01f257b9e5a0d8c`

## Remaining blocker

The candidate-index step failed with `candidate transcript sibling evidence is inconsistent`. Independent replay of every non-Git sibling invariant passed: closed keys, task/process status, task hash, repository classification, task-contract hash, event identity and descriptor-event equality. Cache receipt and transcript recomputation pass when supplied the production receipt's repository binding.

The rejecting difference is `repository_directory_binding.checkout_path`: production receipts bind `/home/runner/work/_temp/cycle264-eligibility-production`, while controller-side index verification recomputes the same exact revision, tree and path/directory inventories from `/home/runner/work/Project-Om/Project-Om`. The absolute checkout locator is included in `binding_sha256`, so equivalent exact-head worktrees cannot revalidate one another.

No candidate/diagnostic checksum index or external immutable evidence anchor was published. Authenticated candidate receipts remain `0`; Safety and Metrology were correctly deferred.

A second acceptance discrepancy is retained: the focused target agreement is 28 targets across six modules because the new Cycle 264 regression was added as a separate explicit target; the requested preserved baseline was 27 targets across six modules. This is not a scientific acceptance pass and must be restored without deleting the regression (for example, by placing the new assertions inside an already selected focused class or otherwise preserving the exact repository-owned target contract).

## Next remediation

Create a fresh PR2-based successor with a canonical repository identity commitment over source revision, source tree, canonical path inventory and directory inventory that excludes the ephemeral absolute `checkout_path`. Preserve the locator separately as non-authoritative diagnostic evidence and require it to be an absolute resolved checkout location at capture time. Add cross-worktree equivalence plus foreign-tree, path substitution and locator-relabel regressions, and restore the exact 27-target/six-module focused contract while retaining Cycle 264 attack coverage. The Cycle 264 retry budget is exhausted; PR #226 will not be rerun unchanged.

Lifecycle records:

- start commit `7b429c9f30d77193ea63c6169563cf99e33abd9e`
- result commit `25f59f3d8136699f635737576f2e29b9c1e6e0c0`
- failure commit `25288933aac59a047653114e73e5c6ac914530f9`

This cycle did not write `main`, PR #1, PR #2 or PR #3. Authority remains `NONE/NON_AUTHENTICATING`; source bodies remain `0/4`; Vishnu is `NOT_GRANTED`; Mahesh is `DIGITAL_ONLY`; Phase 1 remains `IN_PROGRESS`.
