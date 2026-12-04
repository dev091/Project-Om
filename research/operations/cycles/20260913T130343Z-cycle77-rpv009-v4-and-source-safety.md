# Cycle 77: RPV-009 v4 and source-body v2 independent Safety

## Executed roles

Three actual task-scoped specialist runs completed:

1. `metrology_verification::principal_investigator` — RPV-009 v4 recovery and executable synthetic evaluator.
2. `safety_ethics_governance::skeptic_red_team` — exact-head source-body v2 review.
3. `safety_ethics_governance::skeptic_red_team` — exact-head RPV-009 v4 review.

The lead assistant performed preflight, lifecycle/state publication, artifact identity checks, evaluator inspection, exact replay, failure reproduction and non-forced GitHub writes. Python command processes are not counted as specialists.

## Results

- RPV-009 v4 candidate publication: `788e05bdda28468fa2b8a62598fb9ffa7b213a7e`, tree `216857fe4441b5cdd628297078201773ac00f5f8`, state blob `e15f928942890ba8998dab1af5fb84e2d9f2325c`.
- Candidate bounded result: blockers 12/12 and paths 24/24 mapped; 25/25 operators defined; attacks 24/24 rejected; complete controls 12/12 accepted; parser negatives 8/8 rejected; total 44/44, unsafe accepts 0, false rejects 0. Two lead replays and the bundled receipt were byte-identical. Operational executions 0; external-authority calls 0.
- Source-body v2 Safety: `REJECT`. Exact target identities 3/3, artifacts 6/6, manifest 5/5. Fresh 64-case review found 48 unsafe/ambiguous paths and 15 blockers; v2 evaluator executions 0/66. Bodies acquired/authenticated 0/4; all four remain `UNAVAILABLE_UNVERIFIED`.
- RPV-009 v4 Safety: `REJECT`. Exact target identities 3/3, artifacts 8/8, manifest 7/7. Published baseline plus two replays were 44/44 and byte-identical, but fresh challenge found 23/23 unsafe or ambiguous paths and eight blockers. Controls were only 1/12 unique packets; revocation proof IDs resolved 0/4.
- Lead reproduced the critical empty-matrix defect on the returned evaluator: a fixed-field matrix with zero attacks, controls and parser negatives exited 0 and returned `PASS_BOUNDED_SYNTHETIC_EVALUATOR_PENDING_INDEPENDENT_SAFETY` with total 0.
- Safety also demonstrated output symlink overwrite, manipulated expectation/provenance acceptance, unused contradictory records, unbound result hashes and incomplete replay/revocation/revalidation/review joins. These negative results are retained; they are not relabelled as acceptance.

## Gates and next work

- `RPV-009=OPEN_BLOCKING_OPERATIONAL`; Metrology remains blocked.
- External authority `NOT_DEPLOYED_NOT_VERIFIED`; positive path `TEST_DOUBLE_ONLY`; operational executions 0; source bodies `UNAVAILABLE_UNVERIFIED_4_OF_4`.
- Phase 1 `IN_PROGRESS`; system Safety, Vishnu and freeze `REJECTED`; Mahesh `DIGITAL_ONLY`; no capability certification.
- Next ready tasks: RPV-009 v5 recovery for 8 blockers/23 paths and independent source-body v3 recovery for 15 blockers/48 paths.
