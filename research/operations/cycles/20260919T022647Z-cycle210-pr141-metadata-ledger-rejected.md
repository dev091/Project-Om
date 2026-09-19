# Cycle 210 — PR #141 stable Git-directory and predecessor-ledger review

- Cycle ID: `20260919T022647Z-cycle210-pr141-metadata-ledger-rejected`
- Lifecycle state: `completed_rejected`
- Overall verdict: `REJECT_BOUNDED_GIT_METADATA_CHILD_CONTINUITY_AND_REPOSITORY_DERIVED_LEDGER_COMPLETENESS`
- Safety verdict: `REJECT_BOUNDED_GIT_METADATA_CHILD_CONTINUITY_AND_LEDGER_COMPLETENESS`
- Metrology verdict: `REJECT_BOUNDED_REPOSITORY_DERIVED_LEDGER_COMPLETENESS`
- Scope: non-authenticating Phase 1 integration-mode evidence contract only
- Source repository: `dev091/Project-Om`
- Candidate: draft PR #141, branch `cycle210-cycle209-ledger-stable-gitdir`
- Frozen candidate head: `2c3f5171ed4bcbdb64d5e994dac2dbe3763980fb`
- Candidate tree: `b62884ca8b2687335e470662eb3c5f2c4c49d60f`
- Sole parent / exact main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Diff: 11 additive files, `+3947/-0`, one ahead / zero behind
- Authority: `NONE / NON_AUTHENTICATING`
- Merge readiness: `REJECTED`

## Continuity and preflight

This cycle continued from rejected Cycle 209 operations commit
`497d0242c462e080374114dcb1991bc2b9127f0f` and checkpoint blob
`e5222693711f169eaf049da98f473546a4004340`, 9,950 bytes. Cycle 209's
independent Safety and Metrology rejections remain rejected evidence.

The lead assistant read the current six-month plan, Phase 1 status, council
configuration, research-council skill and operations contract from exact main;
`AGENTS.md` and the workbench skill from exact PR #2; the integration plan from
exact PR #3; and the current Cycle 209 checkpoint from `om-research-operations`.
Live refs before delegation were:

- main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- PR #1 `934fc0194b014b65588191f61ec698ffe1d864d0`
- PR #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- PR #3 `d2800e79b6cea92058e587e860553d44f3442fcf`
- PR #140 `cf594ec6e6f867d23bb4b15d487215de5ab495e1`
- operations `497d0242c462e080374114dcb1991bc2b9127f0f`

PR #1, #2, #3 and #140 remained open drafts with zero submitted reviews. The
operations branch was identical to the expected Cycle 209 checkpoint, so no
concurrent owner existed for the fresh Cycle 210 path set.

## P1-I39 — implementation

- Team / role: `scientific_computing::computational_scientist`
- Runtime ID: `/root/cycle210_history_gitdir_impl`
- Window: `2026-09-19T01:56:40Z–approximately 02:19:00Z`
- Lifecycle result: `completed`
- Published output: draft PR #141

The specialist published a fresh main-based candidate with no retry or failed
candidate. It:

- opens the ordinary direct-child `.git` directory and retains its handle for the
  complete verification interval;
- binds device, inode and file type with `fstat`/`lstat` and rechecks identity
  before and after each Git query;
- directs Git subprocesses through `/proc/self/fd/<fd>` with descriptor passing;
- adds a deterministic benign metadata-directory replacement regression;
- advances the canonical operations anchor exactly to Cycle 209 commit
  `497d0242c462e080374114dcb1991bc2b9127f0f`;
- appends exact Cycle 208 / PR #139 and Cycle 209 / PR #140 rejected records;
- binds the final negative record to completeness cycle 209 and the anchor;
- preserves prior replacement, ancestry, mode, resource, topology, runtime and
  provenance controls.

Published and independently read-back evidence:

- draft PR #141: `https://github.com/dev091/Project-Om/pull/141`
- head `2c3f5171ed4bcbdb64d5e994dac2dbe3763980fb`
- tree `b62884ca8b2687335e470662eb3c5f2c4c49d60f`
- sole parent exact main; one commit; 11 additive files; zero reviews
- local seeds 210 and 211: 62/62 PASS twice, zero skips
- dedicated run `35414764485`, job `105821095525`: 62/62 PASS twice
- verifier `PASS_NON_AUTHENTICATING` twice
- byte-identical receipts: 47,043 bytes, SHA-256
  `acb659ff956a5e9dd1b66ca8304bf093d9696a357d123bdd60c2f070424b6c0d`
- exact-input tar SHA-256
  `e33a62c133d7bd4b985f2f8f1f7a846c237c95f06e15c96d9f04348fe1936607`
- artifact `10575806662`: 20,977,042 bytes, ZIP SHA-256
  `fae05b5e2e728c1d3f06bb84fee6ea4e147eaa61a6975a28e66fee0eacbb54c1`
- core run `35414764559`, job `105821095758`: 103/103 PASS

Key read-back blobs were verifier `658c5b9ccee5954c0ed780e2de231f7804536d19`,
tests `866c8f39b685b8ae144c9c9f300a8ce923f2a989`, contract JSON
`8fc9c84ef35aaacf5bb3c040023fc3412e01f3b1`, and contract Markdown
`e1332f1e3a1a8b85564039c0a2fd1ae40cd66efb`.

No force-push, main write, operations write, merge, review submission, deployment,
permission change, paid API call, external message or physical action occurred.

## P1-S39 — independent Safety review

- Team / role: `safety_ethics_governance::skeptic_red_team`
- Runtime ID: `/root/cycle210_stable_gitdir_safety`
- Window: started before `2026-09-19T02:19:00Z`; completed
  `2026-09-19T02:25:47Z`
- Execution mode: read-only; no repository, PR, review or operations writes
- Verdict: `REJECT_BOUNDED_GIT_METADATA_CHILD_CONTINUITY_AND_LEDGER_COMPLETENESS`

The first Safety return was blocked by platform moderation. One allowed retry was
limited to a benign summary of already completed read-only QA; it performed no new
adversarial work or writes.

Safety independently matched the exact target, dedicated/core runs, artifact,
receipt and exact-input tar. Four focused benign local regressions passed 4/4:
stable-handle path replacement, initial graft/alternate rejection, symlink
rejection and normal-directory positive control. Exact Cycle 208/209 records also
matched their operations commits and checkpoint blobs.

Safety found that the retained opened `.git` handle closes directory-path
replacement on the documented GitHub-hosted Linux scope, and descriptor passing is
coherent. It does not, however, freeze or continuously bind all child metadata that
can affect object resolution. Alternates, config, graft and reference metadata are
checked only at selected points rather than byte/identity-bound or revalidated
before and after every later Git query. Stable directory identity therefore does
not establish stable repository-metadata contents for the whole interval.

Safety also agreed the Cycle 208/209 entries are present and repository-backed,
but completeness is still a same-revision authored list plus digest, not an
independently derived operations-history fact.

## P1-M39 — independent Metrology replay

- Team / role: `metrology_verification::reproducibility_reviewer`
- Runtime ID: `/root/cycle210_stable_gitdir_metrology`
- Completion: `2026-09-19T02:24:05Z`
- Execution mode: read-only; no repository, PR, review or operations writes
- Verdict: `REJECT_BOUNDED_REPOSITORY_DERIVED_LEDGER_COMPLETENESS`
- Sub-verdicts: `PASS_BOUNDED_STABLE_GIT_DIRECTORY_IDENTITY_REPRODUCIBILITY`,
  `PASS_BOUNDED_CYCLE208_CYCLE209_RECORD_PROVENANCE`,
  `REJECT_BOUNDED_AUTHORED_TERMINAL_CYCLE_COMPLETENESS`

Metrology independently confirmed:

- all 11 exact-head archived blobs;
- artifact size/digest, identical receipts and exact-input tar;
- six manifests with `67/638/638/640/643/101` entries, 2,727 total and 670
  unique path/mode/blob/size identities;
- runtime closure with 21 loaded objects, 20 shared objects, 52 pure-Python
  modules, 1,807 stdlib Python files, four renamed-frozen entries and pre/post
  source match;
- a fresh exact-byte replay of 62/62 twice under seeds 310 and 311;
- dedicated CI 62/62 twice, core CI 103/103;
- exact Cycle 208 and Cycle 209 record provenance and first-parent prefix
  `497d024 → 2049c0e → 34f5eec`.

Metrology then constructed a bounded synthetic linear operations history with a
declared event, an undeclared but relevant rejection checkpoint in the middle and
a declared anchor event. The omitted commit appeared in the validated first-parent
chain, but `validate_scoped_evidence_provenance()` still accepted the two declared
records and reported `COUNTEREXAMPLE_ACCEPTED` with `resolved_declared_records=2`.

The cause is structural: `record_completeness_through_cycle: 209`, the semantic
ledger digest and final-record-to-anchor equality authenticate only the authored
list. The verifier does not enumerate relevant checkpoint additions on the pinned
canonical prefix and require a bijection with ledger records.

## Decision and next bounded task

PR #141 is mechanically reproducible and closes the Cycle 209 directory-path
replacement and exact Cycle 208/209 provenance defects, but remains rejected. No
merge, retarget, force-push, review submission or main modification occurred.

Create a fresh main-based successor that:

1. performs bounded first-parent enumeration from the pinned operations anchor;
2. derives all in-scope regular checkpoint additions using a closed path/content
   schema and requires exact one-to-one equality with ledger records;
3. rejects the synthetic undeclared-middle-event counterexample;
4. uses an immutable metadata snapshot/isolated object database or binds and
   revalidates every object-resolution-affecting metadata child, including absence
   identities, before and after every Git query;
5. retains all prior attacks, bounds, exact negative evidence and runtime closure.

Then publish a new immutable head and obtain fresh independent Safety and Metrology
reviews.

## Gate truth

- `main`: untouched
- source bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- receipt authority: `NONE / NON_AUTHENTICATING`
- Phase 1: `IN_PROGRESS`
- merge readiness: `REJECTED`
