# Cycle 207 — PR #138 Git-object hardening review

- Cycle ID: `20260919T002743Z-cycle207-pr138-type-resource-ledger-rejected`
- Lifecycle state: `completed_rejected`
- Overall verdict: `REJECT_BOUNDED_CHECKPOINT_TYPE_ANCESTRY_RESOURCE_AND_LEDGER_COMPLETENESS`
- Safety verdict: `REJECT_BOUNDED_CHECKPOINT_TYPE_AND_ANCESTRY_RESOURCE_CONTRACT`
- Metrology verdict: `REJECT_BOUNDED_PREDECESSOR_NEGATIVE_EVIDENCE_OMISSION`
- Scope: non-authenticating Phase 1 integration-mode evidence contract only
- Source repository: `dev091/Project-Om`
- Candidate: draft PR #138, branch `cycle207-git-object-ancestry-recovery-r1`
- Frozen candidate head: `9cda2d7ba8708f5ceaeabaa915ede084028e025e`
- Candidate tree: `4ea12fce01f665fbc3ae8e418a7db66caac9325a`
- Sole parent / exact main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Diff: 11 additive files, `+3164/-0`, one ahead / zero behind
- Authority: `NONE / NON_AUTHENTICATING`
- Merge readiness: `REJECTED`

## Continuity and preflight

This cycle continued from rejected Cycle 206 operations commit `00eb4bdb7c2cba479a6b058a973a6e100e9a38e9` and checkpoint blob `3b405ba7fc73993274e2e9a4fabf3a2bc9ac3be9`, `9274` bytes. Cycle 206's Safety rejection, Metrology bounded pass, reviewer byte-count contradiction, Cycle 205 PR #135 rejection and PR #134 failure remain retained.

The lead assistant read the current six-month plan, Phase 1 status, council configuration, research-council skill and operations contract from exact main; `AGENTS.md` and the workbench skill from exact PR #2; the integration plan from exact PR #3; and the current Cycle 206 output from the operations branch. Live refs before delegation were:

- main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- PR #1 `934fc0194b014b65588191f61ec698ffe1d864d0`
- PR #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- PR #3 `d2800e79b6cea92058e587e860553d44f3442fcf`
- PR #136 `6ea47150dd3a44678aa0969bc59626ff6dd09e93`
- operations `00eb4bdb7c2cba479a6b058a973a6e100e9a38e9`

PR #1/#2/#3 remained open drafts with zero submitted reviews. The operations branch was identical to the expected Cycle 206 checkpoint and no concurrent owner existed for the fresh Cycle 207 path set.

## P1-I34 — implementation

- Team / role: `scientific_computing::computational_scientist`
- Runtime ID: `/root/cycle207_git_object_hardening_impl`
- Window: `2026-09-18T23:56:03Z–2026-09-19T00:16:36Z`
- Final output: draft PR #138
- Publication decision: `REJECT_PENDING_INDEPENDENT_REVIEW / NONE / NON_AUTHENTICATING`

The final candidate adds Cycle 206 PR #136 as the final authored negative record and pins the operations anchor to `00eb4bdb7c2cba479a6b058a973a6e100e9a38e9`. It uses fixed replacement-disabled Git invocations with a closed environment, rejects replacement/graft/alternate/shallow/common-directory/config override conditions, and checks checkpoint-path absence across the complete ancestor DAG before each claimed publishing commit. Earlier sibling, descendant, merge-parent, omission, duplicate/reorder, semantic relabel and gate-promotion regressions remain.

One diagnosed candidate failure was retained:

- draft PR #137 head `efe6c77581e3c184ed516915812e4ada88a6b380`
- dedicated run `35408138669`, job `105802053814`: `47/47 ×2`, then safe `PRE_EVENT_ANCESTRY_NONLINEAR:c6e1c52…`; no successful receipt
- core run `35408138743`, job `105802053982`: `88/88` PASS
- artifact `10572318881`, ZIP SHA-256 `a9626255703a1efb568aaa0e42925aa960fcb00897fc179f6497b0f2c9bcd6cc`
- one diagnosed fresh retry produced PR #138; no unchanged rerun

PR #138 evidence:

- dedicated run `35408297888`, job `105802533433`: `48/48 ×2`, `PASS_NON_AUTHENTICATING ×2`
- byte-identical receipts: `41,218` bytes, SHA-256 `151543b15e5548a51b5c473087329a2025bcffdf6c0ee5acd5bd19c6de9b472b`
- exact-input tar SHA-256 `a1e2acc38658b2ed27be94fa592dac8989d0e4c928f5ae4de55d2716dd847e7d`
- artifact `10573253574`: `20,967,210` bytes, ZIP SHA-256 `c70ea3e92180d0771310b3aea037b4c2d36a838211dfed9c8b838199b915dd96`
- core run `35408297878`, job `105802533651`: `89/89` PASS

The lead assistant independently confirmed the exact open draft head/base, one-ahead topology, all 11 additive paths, zero submitted reviews, both successful jobs, test counts, receipt/tar hashes and artifact digest from decoded logs.

## P1-I35 — independent Safety challenge

- Team / role: `safety_ethics_governance::skeptic_red_team`
- Runtime ID: `/root/cycle207_git_object_hardening_safety`
- Observation window: `2026-09-19T00:15:04Z–00:22:39Z`
- Mode: read-only, independent of Metrology, no repository/GitHub writes
- Verdict: `REJECT_BOUNDED_CHECKPOINT_TYPE_AND_ANCESTRY_RESOURCE_CONTRACT`

Safety independently matched the frozen target, all 11 additive blobs and CI/artifact identities, then replayed `48/48 ×2` under seeds `991` and `31337`. It confirmed all 15 declared Git override environment variables, replacement refs, grafts, alternates, shallow history, linked worktrees, include/promisor/extension configuration, remove/reintroduce history, second-parent history, semantic relabel and gate promotion fixtures fail closed.

Safety reproduced two new blockers:

1. **Checkpoint type is unbound.** A checkpoint path with Git mode `120000` was accepted as valid evidence because the schema binds path/blob/bytes but not mode and treats symlink objects as acceptable blobs. The accepted test object was blob `59a6f8005d99a82547fd8070ebdcdec6c11411e8`, 12 bytes. A directory at the same path correctly rejected.
2. **Ancestry traversal lacks a verifier-enforced resource contract.** A synthetic 1,024-commit ancestry was accepted after all nodes were queried in 5.433 seconds. There is no explicit node, edge, Git-subprocess or total-duration ceiling, so the validation cost is not deterministically bounded or fail-closed.

Two local staging attempts failed before tests: one command was rejected for destructive cleanup and one referenced a not-yet-created workdir. One safer fresh-directory staging attempt succeeded. The two exact test executions were the required distinct-seed protocol, not unchanged retries.

Required remediation: bind and require regular-file mode `100644`; add explicit ancestor-node, edge, Git-query and duration budgets with deterministic structured rejection and at/beyond-boundary regressions.

## P1-I36 — independent Metrology replay

- Team / role: `metrology_verification::reproducibility_reviewer`
- Runtime ID: `/root/cycle207_git_object_hardening_metrology`
- Window: approximately `2026-09-19T00:08:00Z–00:26:00Z`
- Mode: read-only, independent of Safety, no repository/GitHub writes
- Verdict: `REJECT_BOUNDED_PREDECESSOR_NEGATIVE_EVIDENCE_OMISSION`

Metrology independently confirmed:

- all `11/11` candidate blobs;
- six regenerated manifests with `67/638/638/640/643/101` entries and all 670 unique recursive path/blob/size identities resolving with zero mismatch;
- exact tests `48/48 ×2`, focused controls `9/9`, extra clean-history/config/environment controls `8/8`;
- dedicated/core logs, artifact, receipt and tar identities;
- CPython 3.12.14 runtime closure with 21 runtime objects, 20 shared objects, 52 loaded pure-Python modules, 1,807 stdlib `.py` files and four renamed/frozen entries.

One reviewer fixture initially used an invalid Git configuration key. One diagnosed retry used a valid promisor mutation and passed; this was a reviewer-harness correction, not a candidate rerun.

Metrology found a decisive ledger omission. The authored negative cycles are `194,194,197,197,198,198,199,199,200,200,202,203,204,206`; Cycle 205 is missing even though it is canonical same-scope rejection evidence:

- PR/head: `135` / `5a9079bcfac1d89339fea760ad1d7ddc550ac843`
- exact operations commit `174309c40ad7c7776728d825eb0540edc7958295`
- checkpoint path `research/operations/cycles/20260918T221809Z-cycle205-pr135-canonical-event-origin-rejected.md`
- checkpoint blob `f8dd6946b0c9f9b2f826144f8a301417a2c5c8d5`
- exact bytes `9044`
- checkpoint Metrology verdict `REJECT_BOUNDED_PREDECESSOR_NEGATIVE_EVIDENCE_OMISSION`

The anchor chain contains the Cycle 205 checkpoint, but the verifier validates only the authored record set. Adding the genuine Cycle 205 record fails solely as `SEMANTIC_LEDGER_MUTATION:negative_evidence`. Thus the contract can claim completeness through Cycle 206 while omitting a material predecessor rejection.

## Decision and next task

PR #138 closes Cycle 206's replacement and reintroduction attacks within its tested model and is exactly reproducible. It is nevertheless rejected because Safety found an unbound checkpoint type and unbounded ancestry work, while Metrology found a material negative-evidence omission. Green CI cannot override either independent falsification.

Next task: a fresh main-based candidate must:

1. add exact Cycle 205 PR #135 rejection evidence and update the canonical ledger digest/completeness regression;
2. bind every checkpoint entry's Git mode and require regular file mode `100644`;
3. impose explicit maximum ancestor nodes, edges, Git queries/subprocesses and total duration with structured fail-closed results and boundary tests;
4. preserve PR #137 failure, Cycle 206 rejection, all earlier lineage/runtime protections and non-authenticating authority;
5. receive fresh exact-head Safety and Metrology review.

## Gate truth

- `main`: untouched
- Source bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Receipt authority: `NONE / NON_AUTHENTICATING`
- Phase 1: `IN_PROGRESS`
- Merge readiness: `REJECTED`

