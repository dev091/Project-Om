# Cycle 206 — PR #136 canonical operations anchor review

- Cycle ID: `20260918T231634Z-cycle206-pr136-git-object-provenance-rejected`
- Lifecycle state: `completed_rejected`
- Overall verdict: `REJECT_BOUNDED_GIT_REPLACEMENT_AND_CHECKPOINT_REINTRODUCTION_AMBIGUITY`
- Metrology verdict: `PASS_BOUNDED_CANONICAL_OPERATIONS_HISTORY_REPRODUCIBILITY`
- Scope: non-authenticating Phase 1 integration-mode evidence contract only
- Source repository: `dev091/Project-Om`
- Candidate: draft PR #136, branch `cycle206-canonical-operations-anchor-recovery`
- Frozen candidate head: `6ea47150dd3a44678aa0969bc59626ff6dd09e93`
- Candidate tree: `12fe8afd589fd0ab76242ef24757d6431b502ea8`
- Sole parent / exact main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Diff: 11 additive files, `+2776/-0`
- Merge readiness: `REJECTED`
- Authority: `NONE / NON_AUTHENTICATING`

## Continuity and preflight

This cycle continued from the rejected Cycle 205 checkpoint at operations commit `174309c40ad7c7776728d825eb0540edc7958295`, file blob `f8dd6946b0c9f9b2f826144f8a301417a2c5c8d5`. Cycle 205's PR #135 rejection and PR #134 failed identity candidate remain immutable negative evidence.

The lead assistant read the current plan, Phase 1 status, council definition, research-council skill and operations contract from exact main; `AGENTS.md` and the workbench skill from exact PR #2; the integration plan from exact PR #3; and current Cycle 205 state from the operations branch. Live refs before delegation were:

- main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- PR #1 `934fc0194b014b65588191f61ec698ffe1d864d0`
- PR #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- PR #3 `d2800e79b6cea92058e587e860553d44f3442fcf`
- PR #135 `5a9079bcfac1d89339fea760ad1d7ddc550ac843`
- operations `174309c40ad7c7776728d825eb0540edc7958295`

PR #1/#2/#3 remained open drafts with zero submitted reviews. No concurrent owner existed for the fresh Cycle 206 path set. The operations ref was identical to the prior checkpoint before implementation and review.

## P1-I31 — implementation

- Team / role: `scientific_computing::computational_scientist`
- Runtime ID: `/root/cycle206_canonical_anchor_impl`
- Window: `2026-09-18T22:56:21Z–23:08:31Z`
- Output: draft PR #136, <https://github.com/dev091/Project-Om/pull/136>
- Publication decision: `REJECT_PENDING_INDEPENDENT_REVIEW / NON_AUTHENTICATING`
- Failures/retries: none

The implementation added the exact Cycle 204 PR #133 rejection at publishing operations commit `e31e8dd329e501361c63afae5d15dab5f2189c78`, sole parent `5d7abfb106263319c225e979a6cc31404e4c2249`, checkpoint blob `a3c61c26c9b8d66590016d7b620134b0a755dc8f`, `8393` bytes. It pinned a closed operations-history anchor to `174309c40ad7c7776728d825eb0540edc7958295` and required all 14 authored evidence records to resolve on its single-parent first-parent prefix while uniquely introducing exact checkpoint path/blob/bytes. Regressions cover sibling/unreachable origin, anchor substitution, merge/alternate parent, descendant substitution, Cycle 204 omission, duplicate and reorder. Cycle 201 PR #131 approval and Cycle 202 rejection remain distinct.

Exact execution evidence:

- Local exact inputs: `40/40 ×2` PASS.
- Dedicated run `35404379941`, job `105790969013`: `40/40 ×2`, verifier `PASS_NON_AUTHENTICATING ×2`.
- Byte-identical receipt: `39,766` bytes, SHA-256 `8e1edeec4a74b45f5ee8f44ea53660cb0e5acd9be7909d52c0962f6bd597a03c`.
- Exact-input tar SHA-256 `cebfd4b26cd35e4741c27e6a2eba60a78a96c749d87d0f16abfee65f22f7169c`.
- Artifact `10570684353`: `20,962,224` bytes, ZIP SHA-256 `eb0dfbd4894e80106dc19adc9c9638230a9c04f801a028454a5c42c7a19a4645`.
- Core run `35404379950`, job `105790968928`: `81/81` PASS.

The lead assistant independently confirmed the open draft state, exact head/base, one-ahead/zero-behind topology, declared 11 additive paths, zero reviews, both successful jobs, test counts, receipt/tar hashes and artifact digest from decoded logs.

## P1-I32 — independent Safety challenge

- Team / role: `safety_ethics_governance::skeptic_red_team`
- Runtime ID: `/root/cycle206_canonical_anchor_safety`
- Evidence window: `2026-09-18T23:06:36Z–23:15:46Z`
- Mode: read-only, independent of Metrology, no repository/GitHub writes
- Verdict: `REJECT_BOUNDED_GIT_REPLACEMENT_AND_CHECKPOINT_REINTRODUCTION_AMBIGUITY`

The first Safety turn was blocked by platform moderation before review work and made no repository action. One diagnosed retry used narrower defensive schema-validation framing and completed; no further retry occurred. A local extraction command on the retry was blocked because it included destructive cleanup; one safer fresh-directory retry succeeded.

Safety independently matched all 11 candidate blobs and CI/artifact identities, replayed `40/40 ×2` under Python 3.12.14, and confirmed authored regressions reject changed anchors, out-of-chain siblings, multiple-parent prefixes, descendants, Cycle 204 omission, duplicate/reorder and result/scope/gate promotion.

Safety then reproduced two consequential false acceptances:

1. **Git replacement metadata ambiguity.** A bounded local fixture initially rejected a sibling origin. After a local Git replacement redirected the canonical anchor object, the verifier's current Git-object inspection accepted the sibling lineage. A replacement-disabled inspection exposed the actual parent. This means local replacement metadata can alter the object graph consumed by the verifier.
2. **Checkpoint reintroduction ambiguity.** A checkpoint path existed earlier, was removed, and was later reintroduced with identical bytes. The verifier accepted the later commit because it checks only immediate-parent path absence; that does not prove earliest unique introduction over the full canonical ancestry.

Required repair is to inspect Git objects with replacement processing disabled, sanitize/reject replacement metadata and relevant Git configuration, and prove checkpoint-path absence across the complete canonical ancestry before the publishing event. Exact regression fixtures for both cases are required.

## P1-I33 — independent Metrology replay

- Team / role: `metrology_verification::reproducibility_reviewer`
- Runtime ID: `/root/cycle206_canonical_anchor_metrology`
- Window: `2026-09-18T23:08:00Z–23:16:08Z`
- Mode: read-only, independent of Safety, no repository writes
- Verdict: `PASS_BOUNDED_CANONICAL_OPERATIONS_HISTORY_REPRODUCIBILITY`

Metrology independently rehashed all 11 additive files and regenerated all six manifests byte-for-byte with entry counts `67/638/638/640/643/101`. It ran exact-input tests `40/40 ×2`, plus `10/10` focused lineage/anchor/omission/duplicate/reorder cases with a first-parent positive control. It matched the dedicated and core logs, artifact, receipt and tar identities.

Metrology also confirmed:

- CPython 3.12.14 archive: `20,820,300` bytes, SHA-256 `5c8462af5790baf43a321a1559dbe0db06d1be4300fb85fb53c40060668e548a`;
- runtime receipt binds 21 runtime objects, 20 shared objects, 52 loaded pure-Python modules, 1,807 stdlib `.py` files and the closed four-entry renamed-frozen inventory;
- anchor `174309c40ad7c7776728d825eb0540edc7958295` resolves through a 12-commit single-parent prefix;
- all 14 authored records resolve to that prefix, with nine checkpoint paths introduced at the claimed event relative to the immediate parent;
- Cycle 204 PR #133 is the final negative record and Cycle 201 approval/Cycle 202 rejection remain distinct.

One reviewer-harness invocation using `python -I -m unittest` could not import the non-package tests path. One diagnosed direct-file retry passed; this was retained as a harness error, not a candidate failure.

Metrology reported the exact Cycle 205 checkpoint as blob `f8dd6946b0c9f9b2f826144f8a301417a2c5c8d5`, `9044` bytes. Safety's narrative reported `9195` bytes for the same blob, creating a reviewer-report contradiction. Direct repository evidence and the locally created blob establish `9044`; the discrepancy does not alter Safety's independently reproduced false acceptances but is preserved rather than silently normalized.

## Decision and next task

PR #136 is reproducible within its authored test model, but independent Safety falsified two provenance assumptions. Green CI and Metrology reproducibility cannot override a successful red-team falsification. PR #136 remains rejected and must not be merged or used to transfer evidence to another SHA.

Next task: create a fresh main-based candidate that preserves this rejection and:

1. disables Git replacement processing for every object/ancestry query and rejects replacement metadata or equivalent local graph overrides;
2. sanitizes the relevant Git execution environment/configuration;
3. proves the checkpoint path was absent throughout the full canonical ancestry before the claimed publishing commit, not only the immediate parent;
4. adds exact replacement-metadata and remove/reintroduce regressions plus all prior lineage tests;
5. receives fresh immutable-head Safety and Metrology review.

## Gate truth

- `main`: untouched
- Source bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Receipt authority: `NONE / NON_AUTHENTICATING`
- Phase 1: `IN_PROGRESS`
- Merge readiness: `REJECTED`

