# Cycle 205 — PR #135 canonical event-origin and predecessor-continuity review

- Cycle ID: `20260918T221809Z-cycle205-pr135-canonical-event-origin-rejected`
- Lifecycle state: `completed_rejected`
- Overall verdict: `REJECT_BOUNDED_CANONICAL_EVENT_ORIGIN_AND_PREDECESSOR_CONTINUITY`
- Scope: non-authenticating Phase 1 integration-mode evidence contract only
- Source repository: `dev091/Project-Om`
- Candidate: draft PR #135, branch `cycle205-event-origin-provenance-recovery-r1`
- Frozen candidate head: `5a9079bcfac1d89339fea760ad1d7ddc550ac843`
- Candidate tree: `a016b1e020cdeae8fab61c9ae763653f8c2c9c88`
- Sole parent / exact main at publication: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Diff boundary: 11 additive files, `+2489/-0`
- Authority: `NONE / NON_AUTHENTICATING`

## Preflight and ownership

The lead assistant read the required current files and exact branch versions before delegation: `research/SIX-MONTH-EXECUTION-PLAN.md`, `validation/phase1-status.md`, `agents/council.yaml`, `skills/research-council/SKILL.md`, `research/operations/README.md`, PR #2 `AGENTS.md`, PR #2 `skills/workbench/SKILL.md`, and PR #3 `validation/phase1-integration-plan.md`. It inspected current PR #1/#2/#3 heads and the current operations branch rather than an obsolete main copy.

Preflight refs were:

- main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- PR #1 `934fc0194b014b65588191f61ec698ffe1d864d0`
- PR #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- PR #3 `d2800e79b6cea92058e587e860553d44f3442fcf`
- PR #122 `75d1caba89e907d8750914535a0ac458503d2269`
- PR #131 `b48be5dc6c51abf51989d6f0f066cea133c2da18`
- PR #132 `b7423c2a52aa1ec3427b5a2565dacd2d925048b0`
- PR #133 `707742e32cd9749178ad3465035dcfd559fd7149`
- operations `e31e8dd329e501361c63afae5d15dab5f2189c78`

PR #1, #2, #3 and #133 remained open drafts with zero submitted reviews. No active conflicting owner was found for the fresh Cycle 205 paths. `main`, PR #122, PR #131, PR #133, and the operations branch were not modified by implementation work.

## Actual specialist execution

Three task-scoped runtimes were used. CI processes were not counted as specialists.

1. `scientific_computing::computational_scientist`, task `P1-I28`, runtime `/root/cycle205_event_origin_impl`, completed `2026-09-18T22:08:22Z`.
   - Implemented exact publishing-commit checks, checkpoint path/blob/byte binding, sole-parent introduction checks, descendant-substitution rejection, and Cycle 203 PR #132 evidence.
   - Published immutable PR #135 only after the first candidate failure described below.
2. `safety_ethics_governance::skeptic_red_team`, task `P1-I29`, runtime `/root/cycle205_event_origin_safety`, window `2026-09-18T21:55:15Z–22:16:22Z`.
   - Read-only and independent of Metrology; no repository writes, failures, or retries.
   - Verdict: `REJECT_BOUNDED_CANONICAL_EVENT_ORIGIN_AND_PREDECESSOR_CONTINUITY`.
3. `metrology_verification::reproducibility_reviewer`, task `P1-I30`, runtime `/root/cycle205_event_origin_metrology`, window `2026-09-18T21:55:15Z–22:17:17Z`.
   - Read-only and independent of Safety; no repository writes, failures, or retries.
   - Verdict: `REJECT_BOUNDED_PREDECESSOR_NEGATIVE_EVIDENCE_OMISSION` with exact-head reproducibility passing.

## Retained implementation failures

Negative results were retained and not relabeled.

- The first local implementation attempt ran 34 tests with `33 pass / 1 fail`. The stricter introduction rule exposed a root-commit test fixture. One diagnosed local retry passed.
- Draft PR #134 head `21a505fca937e1420d8b4aede3ebb10440aa6f95` ran `34/34 ×2`, then the verifier safely rejected `INTEGRATION_VERIFIER:IDENTITY_MISMATCH` because the contract pinned the predecessor verifier blob.
  - Dedicated run `35399702363`, job `105776548254`
  - Core run `35399702364`, job `105776548496`: `75/75` PASS
  - Artifact `10569228611`, ZIP SHA-256 `82fa6179cf8f1816b51ff2bb063f225616431062a406abd85d4db7ae6e3aa69f`
- One diagnosed fresh candidate retry produced PR #135. There was no unchanged rerun.

## PR #135 implementation and CI evidence

The bounded candidate binds all authored records to their claimed earliest publishing operations commit and verifies exact checkpoint path, blob, and byte count at that commit plus absence from its sole first parent. It includes the Cycle 203 PR #132 rejection at operations commit `5d7abfb106263319c225e979a6cc31404e4c2249`, blob `b8e7b1159ca5387919f5bc1bd472ccfe6feff418`, `8412` bytes. It separately preserves the Cycle 201 PR #131 runtime approval at `b817ab10295e634724e16016132a4ac44f6fba6a` and the Cycle 202 PR #131 integration rejection at `9e806834f3e86561143cba092d8d69649c6ec316`.

Lead-assistant readback confirmed PR #135 was an open draft with exact base/head, `1 ahead / 0 behind`, the declared 11 additive paths, and no submitted reviews.

- Dedicated run `35399949345`, job `105777313037`: SUCCESS on exact head checkout; `34/34 ×2`; verifier `PASS_NON_AUTHENTICATING ×2`.
- Receipt: byte-identical across both seeds, `38,428` bytes, SHA-256 `316fea6f7722356faf2c03f5ea715e1a33ba10f08e37632cecc35f6077e646d3`.
- Exact-input tar SHA-256: `f25697f74174efafc005dce01878a91eb691702fafa1005219fda9ab21d9203e`.
- Artifact `10569233756`: `20,958,673` bytes, ZIP SHA-256 `42612fa3c0588fa8903da305cebf3c85411e6e2525815996bc9d679fb8be959d`.
- Core run `35399949350`, job `105777307877`: `75/75` PASS.

The lead assistant independently fetched both job records, decoded both logs, and matched the exact-head checkout, two `Ran 34 tests` results, two non-authenticating receipts, receipt/tar hashes, artifact identity/digest, and `Ran 75 tests ... OK` core result.

## Independent Safety result

Safety independently replayed `34/34 ×2` and confirmed the exact CI identities. The exact authored contract rejected `14/14` focused mutations, including forged path/blob/bytes/head/scope/cycle/result/reason/operations commit, Cycle 203 omission, duplicate/reorder, cross-scope relabel, and gate promotion. Root, multiple-parent, descendant, and preexisting-path substitutions also failed closed.

Safety nevertheless reproduced two blocking attacks:

1. **Canonical-origin ambiguity.** A temporary Git repository had canonical and sibling commits from the same base, each introducing identical checkpoint bytes. `validate_scoped_evidence_provenance` accepted the unrelated sibling as the claimed event origin. The verifier proves local introduction but does not require the commit to be on a pinned canonical `om-research-operations` first-parent lineage.
2. **Immediate-predecessor omission.** The authored negative ledger stops at Cycle 203 and omits the published Cycle 204 PR #133 rejection. Appending the genuine record fails only with `SEMANTIC_LEDGER_MUTATION:negative_evidence`, so the digest protects an incomplete author-chosen list.

## Independent Metrology result

Metrology independently reproduced:

- `34/34 ×2` with seeds `271828` and `314159`;
- `22/22 ×2` extra attacks rejected with one exact-origin positive control per seed;
- six manifests regenerated exactly with entry counts `67/101/638/638/640/643`;
- all 11 candidate blob identities, artifact/tar hashes, and byte-identical receipts;
- every one of the 13 authored records resolving to the claimed single-parent introducing commit, with exact blob/bytes and the path absent from the parent.

Metrology independently found the same continuity defect. The missing repository-backed event is:

- Cycle 204 PR #133 head `707742e32cd9749178ad3465035dcfd559fd7149`
- exact publishing operations commit `e31e8dd329e501361c63afae5d15dab5f2189c78`
- sole parent `5d7abfb106263319c225e979a6cc31404e4c2249`, where the checkpoint path is absent
- path `research/operations/cycles/20260918T215202Z-cycle204-pr133-ledger-provenance-rejected.md`
- blob `a3c61c26c9b8d66590016d7b620134b0a755dc8f`
- `8393` bytes

## Decision and next remediation

Green execution proves bounded reproducibility of the authored contract, not completeness or canonical operations provenance. PR #135 is therefore rejected for integration acceptance. It must not be merged or used to transfer earlier evidence to another SHA.

The next ready task is a fresh main-based candidate that:

1. adds the exact Cycle 204 PR #133 rejection and preserves the PR #134 failed candidate in the Cycle 205 operations record;
2. pins a closed `operations_history_anchor` to the pre-candidate canonical operations head;
3. requires every event commit to lie on that anchor's first-parent chain as well as uniquely introducing its checkpoint;
4. adds sibling/unreachable-origin, anchor-substitution, alternate-parent, and immediate-predecessor-omission regressions;
5. receives fresh independent Safety and Metrology reviews against the immutable new head.

## Gate truth

- `main`: untouched
- Source-body evidence: `0/4`; external source authentication remains unverified
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Receipt authority: `NONE / NON_AUTHENTICATING`
- Phase 1: `IN_PROGRESS`
- Merge readiness: `REJECTED`

