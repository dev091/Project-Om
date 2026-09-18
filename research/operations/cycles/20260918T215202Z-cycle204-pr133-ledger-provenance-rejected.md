# Cycle 204 — PR #133 scoped evidence ledger rejected

- Cycle ID: `20260918T215202Z-cycle204-pr133-ledger-provenance-rejected`
- Overall verdict: `REJECT_BOUNDED_LEDGER_EVENT_PROVENANCE_AND_COMPLETENESS`
- Safety verdict: `REJECT_BOUNDED_PREDECESSOR_NEGATIVE_EVIDENCE_OMISSION`
- Metrology verdict: `REJECT_BOUNDED_LEDGER_EVENT_PROVENANCE_AND_COMPLETENESS`
- Merge readiness: `REJECT`
- Authority: `NON_AUTHENTICATING`
- Phase 1: `IN_PROGRESS`

## Continuity and preflight

This cycle continued from Cycle 203 operations commit
`5d7abfb106263319c225e979a6cc31404e4c2249` and checkpoint blob
`b8e7b1159ca5387919f5bc1bd472ccfe6feff418`. Cycle 203's rejection remains
immutable negative evidence.

Preflight revalidated live refs before ownership and writes:

- main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`
- PR #122: `75d1caba89e907d8750914535a0ac458503d2269`
- PR #131: `b48be5dc6c51abf51989d6f0f066cea133c2da18`
- PR #132: `b7423c2a52aa1ec3427b5a2565dacd2d925048b0`
- operations: `5d7abfb106263319c225e979a6cc31404e4c2249`

PR #1, #2, #3, #131 and #132 were open drafts with zero submitted GitHub
reviews. The current plan, Phase 1 status, council, research-council skill and
operations contract were read from `main`; AGENTS/workbench instructions were
read from exact PR #2 and the integration plan from exact PR #3. No stale or
concurrent owner existed for the selected recovery.

## P1-I25 — implementation

- Team / role: `scientific_computing::computational_scientist`
- Runtime ID: `/root/cycle204_semantic_ledger_impl`
- Output: Draft PR #133, <https://github.com/dev091/Project-Om/pull/133>
- Branch: `cycle204-scoped-evidence-ledger-recovery`
- Frozen head: `707742e32cd9749178ad3465035dcfd559fd7149`
- Tree: `8c10872be12776c09ba2dced5f128622c64b6260`
- Sole parent: exact main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Publication: `2026-09-18T21:44:10Z`
- Diff: one ahead, zero behind; exactly 11 additive files, `+2339/-0`
- Publication decision: `REJECT_PENDING_INDEPENDENT_REVIEW`

Implemented recovery:

1. exact-bound scope purpose, workflow event `pull_request`,
   `exact_head_checkout=true`, and manifest canonicalization;
2. added a closed scoped-evidence schema with cycle, scope, PR/head,
   result/reason, operations commit and checkpoint path/blob/bytes;
3. repository-resolved evidence heads, operations commits and checkpoint
   objects;
4. retained Cycle 201's PR #131 runtime approval separately from Cycle 202's
   PR #131 integration rejection;
5. added Cycle 203 semantic and ledger omission/truncation/forgery regressions.

Exact changed source identities:

- workflow: blob `166b3c870f5d0dc4a294a0f82804252c6a1ba770`, 10,654 bytes,
  SHA-256 `70642b407a8991a0f08830825ed58d8ff0b394697f67ed37fbe515a189dacf87`
- tests: blob `15b5d9bc19c535e999bd97e159deb268fd7598e4`, 20,132 bytes,
  SHA-256 `9250310b529f13e466e2b39a4b8b3a3074709c7d31579f0a77b2b70a2c02dff5`
- verifier: blob `d0ae04c916c83b746a5643ab9e039301b2dd12db`, 58,877 bytes,
  SHA-256 `a4888bb8dd2ae756f2fadd56e327806768c567325abb793c5659b013522d2dce`
- contract: blob `9a5bc9f81579652aaa837008615d52646d02f432`, 15,796 bytes,
  SHA-256 `fdd14ff64c18aa698d28e770d9e5f8ca688a0b113794b08054d463710346b720`
- contract document: blob `da2869c620d349e5e98aad7bda269f73ca80e73d`, 9,472 bytes,
  SHA-256 `14dae7186f022df481fa5d4cf0cb5cf14d7734a0abfbf836f1a8b7a4370fd0ba`
- all six canonical manifests remained byte-identical to prior reviewed inputs.

Exact-head execution evidence:

- dedicated run/job <https://github.com/dev091/Project-Om/actions/runs/35398244795> /
  `105771926745`: `30/30 x2` PASS under seeds `23` and `424242`;
  verifier emitted `PASS_NON_AUTHENTICATING x2` under seeds `17` and `8675309`
- byte-identical receipts: 37,225 bytes, SHA-256
  `6e6c065ca476a5f5023b99b7a56f2f1e824aa7738dcb1e96ba5db51122999cec`
- exact-input tar SHA-256
  `e06264a248336623d00a4ee3cafeda460a49675081f7b0fff027a9861baea0f2`
- artifact `10569786067`: 20,956,488 bytes, ZIP SHA-256
  `ef9b2c34166a8f5fb1a4cb1bc473d0c4b7a81cc29be7789e51985126a6f723fb`
- core run/job <https://github.com/dev091/Project-Om/actions/runs/35398244886> /
  `105771927072`: `71/71` PASS
- implementation failures/retries: none

## P1-I26 — independent Safety challenge

- Team / role: `safety_ethics_governance::skeptic_red_team`
- Runtime ID: `/root/cycle204_semantic_ledger_safety`
- Window: `2026-09-18T21:35:41Z–21:51:01Z`
- Mode: read-only and independent of Metrology
- Verdict: `REJECT_BOUNDED_PREDECESSOR_NEGATIVE_EVIDENCE_OMISSION`
- Failures/retries/writes: none

Safety independently rehashed the exact source and artifact, replayed
`30/30 x2`, and rejected eight focused mutations covering omission, truncation,
duplicate, reorder, cross-scope relabel, checkpoint alias, forged fields and
runtime-pass relabel (`8/8`). The four Cycle 203 semantic values are now
exact-bound.

Blocking defect: the authored 11-record `negative_evidence` list omits the
immediate Cycle 203 PR #132 rejection even though its repository-backed record
exists:

- PR/head: `132` / `b7423c2a52aa1ec3427b5a2565dacd2d925048b0`
- operations commit: `5d7abfb106263319c225e979a6cc31404e4c2249`
- checkpoint path:
  `research/operations/cycles/20260918T212148Z-cycle203-pr132-semantic-closure-rejected.md`
- blob/bytes: `b8e7b1159ca5387919f5bc1bd472ccfe6feff418` / `8412`
- result: `REJECT_BOUNDED_UNCLOSED_SEMANTIC_FIELDS_AND_EVIDENCE_LEDGER`

Appending this real predecessor record currently fails only because the pinned
semantic digest protects the incomplete authored list. The verifier therefore
proves immutability, not continuity completeness.

## P1-I27 — independent Metrology replay

- Team / role: `metrology_verification::reproducibility_reviewer`
- Runtime ID: `/root/cycle204_semantic_ledger_metrology`
- Window: `2026-09-18T21:35:41Z–21:51:29Z`
- Mode: read-only and independent of Safety
- Verdict: `REJECT_BOUNDED_LEDGER_EVENT_PROVENANCE_AND_COMPLETENESS`
- Failures/retries/writes: none

Metrology independently confirmed exact head/tree/parent and all 11 artifact
blobs. It rehashed the artifact, tar and receipt; replayed `30/30 x2` under
Python 3.12.14 seeds `101` and `20260918`; rejected `20/20 x2` additional typed
mutations under seeds `31337` and `65537`; and regenerated the six complete
manifests exactly as `67/101/638/638/640/643`. Core `71/71` and dedicated jobs
matched the recorded logs.

Blocking defects:

1. Cycle 201 approval records operations commit `5d7abfb...`, but its exact
   publishing event commit is `b817ab10295e634724e16016132a4ac44f6fba6a`.
2. Cycle 202 rejection also records `5d7abfb...`, but its exact publishing event
   commit is `9e806834f3e86561143cba092d8d69649c6ec316`.
3. Cycle 203 PR #132 rejection is omitted entirely.

The later descendant does contain the correct checkpoint blobs, so the current
verifier proves later containment rather than immutable event-origin
provenance. This permits provenance laundering by substituting a descendant
commit that retained the same path/blob.

## Decision and next task

PR #133 is reproducible and closes Cycle 203's four semantic mutations, but
both independent reviews found consequential ledger defects. It remains
rejected. Green CI does not override incomplete continuity or inaccurate event
provenance.

Next task: a fresh main-based successor must:

1. bind every scoped record to its exact publishing operations commit;
2. add the Cycle 203 PR #132 rejection with exact head/path/blob/bytes;
3. verify that each publishing commit introduced the checkpoint, or that the
   path was absent from its first parent, rejecting later-descendant
   substitution;
4. add regressions for current-cycle omission and descendant substitution;
5. preserve the distinct Cycle 201 PR #131 approval and Cycle 202 PR #131
   rejection plus all prior runtime and semantic tests;
6. obtain fresh exact-head CI, Safety and Metrology before any integration-mode
   execution.

PR #122's historical red workflows remain unresolved. No direct-ref or
two-parent integration execution is ready.

## Unchanged gates

- Source bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`
- `main`, PR #122, PR #131, PR #132 and PR #133: unchanged after review
