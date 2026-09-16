# Phase 1 integration and critical-path work packet

## Pinned reviewed inputs

- Unchanged main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`.
- Existing integration branch: `integration/phase1-pr1-pr2-20260911`.
- Previous integration head: `4331fba306b141de4b4ab7ae052e821e52a3dff8`.
- Reviewed PR #1 head: `934fc0194b014b65588191f61ec698ffe1d864d0`.
- Reviewed PR #2 head: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`.
- PR #1 independent review evidence remains on the operations branch at Cycle 46
  commit `db730a26755199f101a7cbab1a0254cf516d37d3`.
- PR #2 independent Metrology evidence is pinned on the operations branch at
  commit `f5f6dcab65370aa655fc77a453642d540d52eb37`.

The integration commit containing this packet must retain the previous PR #3
head as first parent and the exact PR #1 and PR #2 heads as additional parents.
The current PR #1 and PR #2 deltas from main have no overlapping paths. Existing
PR #3-only parallel-executor documentation and tests are retained. The obsolete
PR #1 v1 trust manifest is not retained; the exact reviewed v2 manifest and
loader from PR #1 are used.

## Combined software scope

The candidate includes the complete current PR #1 PNA, source/run trust,
evidence, operations and water-reference changes, plus the complete current PR
#2 repository authority, self-improvement, workbench, evaluation-evidence and
learning-ledger changes. No caller-supplied authentication flag or unverified
source body can establish provenance. Missing source-body evidence stays
explicitly unavailable. Workbench evidence publication remains atomic and
requires the declared evaluation and exact ledger row/head.

The retained PR #3-only parallel executor is a bounded software component. Its
threads, adapters, command processes and CI runners are not independent research
agents and do not establish model execution, scientific correctness, production
readiness or institutional capability.

## Required acceptance evidence

1. Authenticate the exact main, PR #1, PR #2 and prior PR #3 heads, trees, open
   draft PR states, review records and operations evidence revisions.
2. Verify every PR #1 and PR #2 changed-path blob against its reviewed source
   head, with no conflicting changed paths and no omitted source or test.
3. Run focused PNA/source-trust/evidence/operations/water tests and reproduce the
   checked water golden byte-for-byte.
4. Run focused repository-authority/self-improvement/workbench/ledger tests,
   including evidence-package semantic contradictions and failure preservation.
5. Run retained PR #3 integration and parallel-executor tests, startup checks,
   source compilation and the full combined test suite.
6. Inspect the exact published PR #3 head's CI run, job, checkout revision and
   logs. A queued workflow or local-only pass is insufficient.

Any conflict, missing artifact, false acceptance, false rejection, failed test
or non-reproducible output rejects this candidate and must remain recorded.
Historical failed runs and missing bytes are not reconstructed or relabelled.

## Closed gates and boundaries

This deliverable is bounded software integration only. Phase 1 remains
`IN_PROGRESS`; Vishnu/contract freeze remains `REJECTED`; Mahesh remains
`DIGITAL_ONLY`. Green tests cannot certify scientific, institutional,
production or physical capability, cannot demonstrate arbitrary matter
creation, and cannot resolve isotope, energy, solver or source-body unknowns.

No merge to main, source-branch rewrite, forced ref update, deployment, paid
model/API call, credential or permission change, external message or physical
action is authorized by this packet.
