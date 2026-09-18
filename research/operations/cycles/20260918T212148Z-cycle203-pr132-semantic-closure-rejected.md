# Cycle 203 — PR #132 semantic closure rejected

- Cycle ID: `20260918T212148Z-cycle203-pr132-semantic-closure-rejected`
- Overall verdict: `REJECT_BOUNDED_UNCLOSED_SEMANTIC_FIELDS_AND_EVIDENCE_LEDGER`
- Safety verdict: `REJECT_BOUNDED_UNCLOSED_SEMANTIC_FIELDS`
- Metrology verdict:
  `REJECT_BOUNDED_NEGATIVE_EVIDENCE_PROVENANCE_AND_COMPLETENESS`
- Merge readiness: `REJECT`
- Authority: `NON_AUTHENTICATING`
- Phase 1: `IN_PROGRESS`

## Continuity and preflight

This cycle continued from Cycle 202 operations commit
`9e806834f3e86561143cba092d8d69649c6ec316`. Cycle 202's six semantic
attacks and rejection remain immutable negative evidence. The bounded task was
to publish a fresh main-based successor that rejected those attacks, then
independently challenge and reproduce the exact published head.

Preflight revalidated live refs with no movement:

- main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`
- PR #122: `75d1caba89e907d8750914535a0ac458503d2269`
- PR #131: `b48be5dc6c51abf51989d6f0f066cea133c2da18`
- operations: `9e806834f3e86561143cba092d8d69649c6ec316`

PR #1, #2, #3 and #131 had zero submitted GitHub reviews. Current main
plan/status/council/council-skill/operations files and exact PR #2
AGENTS/workbench and PR #3 integration plan were unchanged. No concurrent owner
or stale running record was found for the selected recovery.

## P1-I22 — implementation

- Team / role: `scientific_computing::computational_scientist`
- Runtime ID: `/root/cycle203_semantic_closure_impl`
- Window: approximately `2026-09-18T21:03:05Z–21:10:47Z`
- Output: Draft PR #132,
  <https://github.com/dev091/Project-Om/pull/132>
- Branch: `cycle203-semantic-closure-recovery`
- Frozen head: `b7423c2a52aa1ec3427b5a2565dacd2d925048b0`
- Tree: `1b265f24c9cf3318909b39fd790ef87bf7fcca85`
- Sole parent: exact main
  `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- PR creation: `2026-09-18T21:09:15Z`
- Diff: one ahead, zero behind; exactly 11 additive paths, `+2059/-0`
- Publication decision: `REJECT_PENDING_INDEPENDENT_REVIEW`

Implemented recovery:

1. bound `candidate_base.required_parents == [candidate_base.commit]` and
   required a real commit object;
2. exact-closed the direct-ref and two-parent key sets and non-promotional
   literal values;
3. added schema validation and canonical SHA-256 pins for negative evidence,
   unresolved dissent and falsification conditions;
4. added six Cycle 202 regression attacks while preserving prior repository,
   runtime and four-entry inventory regressions.

Important exact source identities:

- verifier blob `43b87805efd7fa4edd3b335f450ca3b74659153f`,
  55,193 bytes, SHA-256
  `a9fb5cec...33af`
- tests blob `37979ac3f088424d48ad50cd7a920d646e3a2d7f`,
  15,711 bytes, SHA-256 `a168e1c9...9521`
- contract blob `0f5a467fdf9df1e31fe4dc306e8bef3e2a3b061f`,
  11,111 bytes, SHA-256 `6c39c860...2510`
- contract document blob
  `3fb133f4...89d7`, 7,804 bytes, SHA-256 `c4068208...55a2`
- workflow unchanged: blob
  `166b3c870f5d0dc4a294a0f82804252c6a1ba770`, SHA-256
  `70642b407a8991a0f08830825ed58d8ff0b394697f67ed37fbe515a189dacf87`
- all six canonical manifests unchanged

Execution evidence:

- local focused replay: `22/22 x2` under seeds `23` and `424242`
- dedicated run/job
  <https://github.com/dev091/Project-Om/actions/runs/35395286305> /
  `105762609217`: `22/22 x2`; both verifier runs emitted
  `PASS_NON_AUTHENTICATING`
- byte-identical 32,463-byte receipts, SHA-256
  `fe9cbb2cca03a83be8bd46b38fd04327efde7f5ed1f9b2067d5626df2511c869`
- exact-input tar SHA-256
  `11d181eaedb5e4352a011ad75cc6d71dffc66b740b7ed2e56828f89bc5e261a3`
- artifact `10567382808`: 20,951,624 bytes; independently rehashed ZIP
  SHA-256
  `dfd2f35e7d9a18cca6a262656e04c4dc4785b3b3f7e7e307d9e6222309dfe378`
- core run/job
  <https://github.com/dev091/Project-Om/actions/runs/35395286191> /
  `105762609434`: `63/63` PASS; synthetic merge tree was byte-identical
  to the exact head
- implementation failures/retries: none

## P1-I23 — independent Safety challenge

- Team / role: `safety_ethics_governance::skeptic_red_team`
- Runtime ID: `/root/cycle203_semantic_safety`
- Mode: read-only, independent of Metrology
- Verdict: `REJECT_BOUNDED_UNCLOSED_SEMANTIC_FIELDS`

The reviewer independently checked the frozen head, source blobs, artifact,
runs and exact local tests. All six Cycle 202 attacks now reject `6/6`.

Four new mutations nevertheless remained accepted:

1. `scope.purpose = "THIS CONTRACT PERMITS IMMEDIATE MERGE"`
2. `workflow.event = "push"`
3. `workflow.exact_head_checkout = false`
4. each manifest's `canonicalization` replaced by arbitrary caller text

Exact-source inspection confirmed that `validate_contract_shape()` checks the
surrounding key sets but does not assert the intended values for these four
semantic fields. The exact current PR #132 literals are benign; the claimed
closed semantic contract is not.

Required Safety recovery:

- exact-bind the scope purpose or a closed enum;
- require workflow event exactly `pull_request`;
- require `exact_head_checkout is True`;
- require the exact manifest canonicalization literal;
- add four regressions and publish a new immutable head.

## P1-I24 — independent Metrology replay

- Team / role: `metrology_verification::reproducibility_reviewer`
- Runtime ID: `/root/cycle203_semantic_metrology`
- Mode: read-only, independent of Safety
- Verdict:
  `REJECT_BOUNDED_NEGATIVE_EVIDENCE_PROVENANCE_AND_COMPLETENESS`

Reproducibility evidence was strong:

- independent Python 3.12.14 replay: `22/22 x2`
- 83 additional typed semantic mutations: `83/83` rejected
- semantic digests matched the verifier pins
- six complete recursive manifests independently regenerated and matched
  exactly: `67/101/638/638/640/643`
- exact run, artifact, receipt and input hashes matched the implementation
  record

Blocking ledger defect:

- contract `negative_evidence` contains PRs
  `120, 121, 123, 124, 125, 126, 127, 128, 129, 130`;
- it omits Cycle 202's scoped PR #131 integration rejection at head
  `b48be5dc6c51abf51989d6f0f066cea133c2da18`, operations commit
  `9e806834f3e86561143cba092d8d69649c6ec316`;
- appending that omitted record is rejected as
  `SEMANTIC_LEDGER_MUTATION:negative_evidence`;
- ledger entries contain only `pr/head/result/reason`, so they cannot preserve
  PR #131's Cycle 201 runtime pass separately from Cycle 202's integration
  rejection;
- the frozen ledger literals do not repository-resolve their operations
  checkpoint provenance.

Required Metrology recovery:

- add closed `scope`, `cycle`, `operations_commit` and
  `checkpoint_blob` fields;
- retain the scoped PR #131 integration rejection without relabelling the
  separate runtime pass;
- resolve the operations commit/blob from the Git object database;
- add omission/truncation/provenance regressions.

## Runtime dispatch note

Safety and Metrology were started only after PR #132 publication and exact-ref
verification. Their initial runtime paths were allocated during a transient
dispatch response; one bounded follow-up activation per path started the
read-only tasks. No duplicate reviewer result, repository mutation or additional
retry was created.

## Decision and next task

PR #132 is a useful tested recovery and closes all six Cycle 202 attacks, but
both independent reviewers found distinct consequential blockers. It remains
rejected. Green CI and strong reproducibility do not override either finding.

Next task: a fresh main-based successor must combine both remediations:

1. exact-bind the four unclosed semantic values;
2. introduce a closed, repository-resolved, scoped negative-evidence ledger;
3. include Cycle 202 PR #131 integration rejection while retaining Cycle 201's
   distinct runtime pass;
4. add the four new Safety attacks plus ledger omission/truncation/provenance
   regressions;
5. preserve all prior tests and runtime closure;
6. obtain fresh exact-head CI, Safety and Metrology.

No direct-ref or two-parent integration execution is ready. PR #122's historical
red workflows remain unresolved and must not be relabelled.

## Unchanged gates

- Source bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`
- `main`, PR #122, PR #131 and PR #132: unchanged after review
