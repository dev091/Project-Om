# Cycle 171 — PR #103 cache-isolated launcher rejected for unbound launch authority

- Cycle ID: `20260917T132906Z-cycle171`
- Recorded at: `2026-09-17T14:17:23Z`
- Repository: `dev091/Project-Om`
- Operations parent expected: `f87c37041ace89d939a4bb124715a586fe929a6d`
- Main observed unchanged: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Rejected source: PR #101 `03010d68807f4e89fa4b82c5d3d88d2b3b0cc6fc`
- Phase 1 status: `IN_PROGRESS`

## Preflight and ownership

PR #101 was the latest candidate and remained open, draft and unmerged at tree
`2b67404a4a77d44ea89fee16065b5f62ba90c41f`. PR #100 remained
retained failed evidence. No newer successor existed when Cycle 171 began.
Operations was at `f87c37041ace89d939a4bb124715a586fe929a6d`;
main remained `9a6265a503dcaf2e56298927355859e9e8aa6b9c`.

Current plan/status/council/research-skill blobs, operations README, actual branch
instructions, workbench protocol, integration plan and Cycle 170 negative evidence
were read. PR #1/#2/#3 remained draft/unmerged at
`934fc0194b014b65588191f61ec698ffe1d864d0`,
`5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`, and
`d2800e79b6cea92058e587e860553d44f3442fcf`; their GitHub review
collections remained empty.

## Implementation specialist

- Team / role: `scientific_computing::computational_scientist`
- Runtime: `/root/cycle171_pr101_cache_free_authority`
- Observed execution: approximately `2026-09-17T13:29Z–13:57Z`

The specialist reproduced PR #101 accepting ignored altered bytecode while Git
status was clean and output changed from canonical `NOT_ACCEPTED` to a benign
cache marker.

### Retained no-run candidate

PR #102 was the initial successor. Its job-level use of an unavailable
`runner.temp` expression prevented GitHub workflows from scheduling. PR #102
remains intact, open, draft and unmerged at
`29ecc664702b356684ca6230803938488248a992`. It is retained as no-run
failure evidence and was not force-pushed or relabelled.

### Frozen candidate

Final bytes were republished from exact PR #101 as a one-commit successor:

- Draft PR: [#103](https://github.com/dev091/Project-Om/pull/103)
- Branch: `feature/phase1-brahma-cache-free-authority-cycle171-v2`
- Head: `eb2bf7aeddc7abdf88dfce2ab74b07f833a099ee`
- Tree: `47a1bb8431575726574ccab15f1d1a56ec7c20c5`
- Sole parent: rejected PR #101 head
- Status: open, draft, unmerged
- Delta: one commit, eight files, `+302/-12`

PR #103 removes broad bytecode ignores and adds a tracked standard-library-only
launcher. The normal parent launcher scans for repository-local
`__pycache__`, `.pyc` and `.pyo`, then starts an isolated child using a fresh
external Python cache prefix. Launcher and benchmark source bytes are Git-bound.
Regressions cover repository cache, nested PYO, tracked/untracked dirt, wrong
root/non-Git, clean detached checkout and deterministic replay.

All five product/test/verifier blobs are byte-identical between PR #102 and
PR #103. Only three workflow blobs change fixed external cache-prefix values so
GitHub can schedule jobs. Direct library invocation is documented as outside the
claimed pre-import authority boundary.

PR #101 remains rejected. PR #103 is rejected by this checkpoint.

## Exact-head CI

All three workflows completed successfully on frozen PR #103.

### Benchmark closure

- run/job: `35230020633 / 105231358106`
- targeted: `53/53 ×2` PASS
- blueprint: 29,176 bytes, SHA-256 `57c4b369…fb1f`
- safe-water: 7,424 bytes, golden byte-identical, SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`
- artifact ZIP SHA-256: `a99557ac247c25b71fad33d3d305d68cfede0c19937caeaa98d73c352a75573a`

### Unicode validation

- run/job: `35230020710 / 105231358850`
- affected: `27/27 ×2` PASS
- full: `659/659 ×2` PASS
- artifact ZIP SHA-256: `c2ddb33817a205efefe554775586726ec9c9de19c8d57439789027c4ba45c9c7`

### Phase 1 closure

- run/job: `35230020659 / 105231357418`
- focused: `140/140 ×2` PASS
- full: `659/659 ×2` PASS
- acceptance exit: 3
- artifact ZIP SHA-256: `1bf6b391ae2e36f7af26011dfef4af36a6bf89b6a822a7850a9ff99d9170d501`

Exact ancestry/tree, compile, context validation, deterministic artifacts and
clean-checkout steps passed. Green CI does not override independent rejection.

The local combined run retained 633 tests plus three setup errors for missing
historical Git object `7ed090e…`. It is not relabelled a full pass.

## Independent Safety review

- Team / role: `safety_ethics_governance::skeptic_red_team`
- Runtime: `/root/cycle171_pr103_safety_review`
- Review window: approximately `2026-09-17T13:29Z–14:09Z`
- Metrology output was not consulted
- Verdict: **REJECT — launcher authority remains bypassable**

Positive evidence:

- exact GitHub provenance and CI matched;
- local route suite `24/24` passed;
- PR #101's ignored-cache output difference was reproduced;
- normal PR #103 parent launcher rejected nested PYO, symlink cache,
  caller-global-ignored PYC and cache prefix inside the repository;
- foreign working directory/PYTHONPATH did not redirect imports;
- narrow root log ignores did not cover source or research evidence;
- canonical boundaries remained source authentication `0/4`, energy null,
  `SPECULATIVE`, `NOT_ACCEPTED`, digital-only and physical false.

Blocking findings:

1. The internal `--cache-isolated-child` option was directly callable. With a
   caller-populated external cache prefix containing benign altered bytecode,
   the child exited zero and changed `acceptance_state` from `NOT_ACCEPTED`
   to `CACHE_MARKER` while repository status and declared revision were
   accepted. The child checked only that the prefix was equal to the requested
   outside-repository path, not that the parent freshly created an empty cache.
2. Parent-authorized launcher output and direct library/child output lacked an
   authenticated launch receipt. A direct library CLI could produce byte-identical
   output and be mistaken for authoritative evidence outside workflow logs.
3. The launcher used unqualified `git` resolved through inherited `PATH`.
   A compatible alternate executable supplied an arbitrary valid-looking
   revision, which became the declared revision while real HEAD differed.

Required remediation: authenticated parent-to-child handoff, fresh-empty owned
cache proof, output-bound launcher receipt, explicit non-authoritative direct
library behavior, and trusted Git resolution/environment sanitization.

## Independent Metrology review

- Team / role: `metrology_verification::reproducibility_reviewer`
- Runtime: `/root/cycle171_pr103_metrology_review`
- Safety output was not consulted
- Initial invocation failed before execution due platform content filter
- Single permitted rephrased retry produced a substantive independent result,
  then final response serialization was filtered
- Substantive verdict: **REJECT — executable/revision inputs are not deterministically bound**

Metrology independently matched exact provenance, all three CI runs, PR #102 to
PR #103 blob equivalence, deterministic 29,176-byte blueprint, 7,424-byte
safe-water golden, route `24/24 ×2`, targeted `53/53 ×2`, cache/nested PYO,
tracked/untracked, non-Git and wrong-root rejections, and clean parent-launcher
canonical output.

It independently reproduced:

1. direct child invocation with caller-populated external cache changing
   `NOT_ACCEPTED` to a benign cache marker while Git status stayed clean;
2. absence of a launch receipt distinguishing parent-authorized from direct
   child/library execution;
3. PATH-resolved Git supplying a different accepted 40-hex revision and changing
   the output hash.

The retry's substantive evidence is retained. The final serialization failure is
also retained; no additional retry was attempted.

## Gate disposition

- PR #95 remains the latest independently accepted integration candidate.
- PR #96–#101 remain rejected; PR #100 is failed evidence.
- PR #102 remains no-run failure evidence.
- PR #103 closes repository-local cache loading on the normal parent path and has
  green exact CI, but Safety and Metrology independently reject it because child
  freshness, launch identity and Git revision authority are not bound.
- PR #103 is draft, unmerged and must not be relabelled accepted.
- Main remains untouched.
- Source bodies remain authenticated `0/4`.
- Phase 1 remains `IN_PROGRESS`.

This is bounded analytical software only. It does not authenticate external
evidence, certify scientific/institutional capability or an untrusted-code
sandbox, authorize deployment/main merge/model update, or establish arbitrary
matter creation or physical execution.

## Exact next remediation

Create a separate successor from frozen PR #103 and retain useful prior fixes:

1. make internal child mode unavailable to direct callers or require an
   authenticated parent-held nonce/file descriptor handshake;
2. prove the external cache directory was freshly created, empty and parent-owned
   before child import;
3. bind an exact launcher receipt into output and mark direct library output
   explicitly non-authoritative;
4. resolve/pin a trusted Git executable or sanitize PATH and independently
   cross-check revision authority;
5. add regressions for pre-populated child cache, direct-output ambiguity and
   alternate PATH Git;
6. rerun exact-head CI and obtain fresh independent Safety and Metrology reviews.

Do not modify or merge PR #95–#103, their branches or main automatically.
