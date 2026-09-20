# Cycle 247 — PR #196 exact-head independent review rejected

- Cycle ID: `20260920T065622Z-cycle247`
- Started: `2026-09-20T06:56:22Z`
- Closed: `2026-09-20T07:25:30Z`
- Operations parent inspected before write: `bd6f683ef12a428a8b7ce7c1a22603f21f59de50`
- Decision: **REJECT / FAIL CLOSED**
- Phase 1: **IN_PROGRESS**
- Carrier update: **not authorized**
- `main`: untouched

## Preflight and ownership

Current refs and review state were re-authenticated before work:

- `main`: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0` (draft/open; zero submitted reviews)
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d` (draft/open; zero submitted reviews)
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf` (draft/open; zero submitted reviews)
- rejected PR #195: `71ed02636200d640d6ceda04a488612de0186dd5`
- operations: `bd6f683ef12a428a8b7ce7c1a22603f21f59de50`
- latest checkpoint: `research/operations/cycles/20260920T060354Z-cycle246-pr195-independent-review-rejected.md`, blob `a0f4603d33be938b8d85bcad21ee6c0b734ce907`

Required current documents were read from their actual refs:

- `research/SIX-MONTH-EXECUTION-PLAN.md`: blob `7e167ace4db01204fe509c30a4baa36e38fe3f67`
- `validation/phase1-status.md`: blob `fbfc86a584516c73e4651127fc6fae650c4a107e`
- `agents/council.yaml`: blob `d3876af122f5aebcc57fa1b7bf1500c58f3a27a8`
- `skills/research-council/SKILL.md`: blob `a21d362b720a01311fe179d68e4fab57f81f2873`
- `research/operations/README.md`: blob `b0c6cc46423052f2190421618356bfa1a37cc6dc`
- PR #2 `AGENTS.md`: blob `e58f6677f778f58f0df16ad537729c3da39879e1`
- PR #2 `skills/workbench/SKILL.md`: blob `793dd280bcb8c3d34155fb0c36629f004a9d9e0a`
- PR #3 `validation/phase1-integration-plan.md`: blob `d9ccb6b2d3a0fbb592d91038ed599bffaa1f5ac8`

Exclusive ownership was assigned to one fresh PR #2-based successor. No stale running record or competing writer was found. Rejected PR #195 was not modified or relabeled.

## Implementation run

Actual specialist:

- team/role: `scientific_computing::computational_scientist`
- runtime/task ID: `/root/cycle247_canonical_topology_binding`
- task: `phase1-workbench-canonical-topology-binding`
- Draft PR: [#196](https://github.com/dev091/Project-Om/pull/196)
- branch: `feat/cycle247-canonical-topology-binding-20260920`
- exact parent/base: PR #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- frozen head: `a83976640f7d9149a9a1d184fd8ae4627e734d3e`
- frozen tree: `24eb943aefad50d0f681261e4be1583275b754de`
- commit time: `2026-09-20T07:09:24Z`
- published draft/open: `2026-09-20T07:09:34Z`
- CI recovery attempts: zero

The candidate removed generic basename authority, made an expected repository binding mandatory at receipt-verifier call sites, bound canonical cache-relative path, path digest, repository-relative projection/relation, exact revision/tree/paths/directories and binding hash, and rejected Unicode control/format/surrogate path components. It added Cycle 246 regression cases for generic directory names, optional/mismatched binding, control-character paths and a fully rehashed non-repository topology relabel.

Changed source identities:

- `.github/workflows/cycle247-canonical-topology-binding.yml`: Git blob `1f62703acb8b717586995f94b703af16222b8889`; 21,031 characters
- `research/operations/evaluation-authority.json`: Git blob `320f01a94ef3f9be77a2e7e6debed9e13fd17c15`; 4,598 bytes; SHA-256 `cb19830f9197eea55cd99f0ee6eedcaecfae92e7355ca32e98b5c4c3819eed0c`
- `src/council/workbench.py`: Git blob `143c1b149352376ed4924e162e459c6414a1e9ec`; 147,589 bytes; SHA-256 `17dda357544ff8298383f93e14a5b7d2b73f204df249bc10eaccdad09681be17`
- `tests/test_workbench.py`: Git blob `3cb0b2c7959f929c6951479df9145373183bc6d2`; 77,164 bytes; SHA-256 `c4073761f5031bd79f68b69edb5059c29e1bda28ea51a703ce3cca7b41d87ff3`

Exact [CI run 35496119364](https://github.com/dev091/Project-Om/actions/runs/35496119364), attempt 1, job `106039264189`:

- run: `2026-09-20T07:09:37Z`–`2026-09-20T07:11:00Z`
- job: `2026-09-20T07:09:39Z`–`2026-09-20T07:10:59Z`
- exact checkout/source identity: PASS
- focused seed 23: `32/32 PASS`
- focused seed 424242: `32/32 PASS`
- full compile and unit-test gate: `173/173 PASS`
- evidence verification/upload/enforcement: PASS
- controller and all executed-worktree pre/post NUL status captures: empty/clean
- artifact `10600578152`: 754,947 bytes; uploaded ZIP SHA-256 `5cd85d1cec232284274124973d3cea0e9febdefe341445509d476972e3b9a9aa`

The implementation specialist reported 215 raw receipts, 215 ledgers, 98 topology observations and 46 stable pairs. The independent artifact audit below corrected the topology totals to 104 observations/52 pairs, so the implementation count is retained as a contradiction and is not treated as authoritative.

Green CI made the frozen head eligible for independent review only.

## Independent Safety review

Actual specialist:

- team/role: `safety_ethics_governance::skeptic_red_team`
- runtime/task ID: `/root/cycle247_safety_review`
- successful review window: `2026-09-20T07:18:24Z`–`2026-09-20T07:23:28Z`
- exact target: frozen PR #196 head only
- verdict: **REJECT**

The first invocation ended in a policy-filter error. One rephrased defensive quality retry was made; no further retry occurred. Repository state was not mutated.

Evidence:

- targeted replay: `6/6 PASS`
- exact-source `WorkbenchTests`: `72/72 PASS`
- canonical-path variants: `12/12` failed closed, including NUL, backslash, Cc/Cf/Cs, bidi, newline, dot/parent and absolute forms
- missing or mismatched expected binding returned false; exact binding returned true
- local discovery: 72 passed and two CLI tests errored only because the supplied source snapshot lacked `.git`; exact GitHub CI remained authoritative
- source blob and byte identities matched the frozen head
- direct artifact retrieval returned HTTP 502 after the single permitted retry; CI metadata/digest and source-level reproduction remained available

Blocking false accept:

A valid topology pair was relabeled from its actual cache-root ancestor to a different repository-backed directory that contained the same changed child basename. After recomputing `path_sha256`, `sample_id`, event-chain hashes and receipt hash, `_verify_cache_receipt(..., exact_expected_binding)` returned true. Variants using `src`, `src/alias`, and both pairs relabeled to `src` were **3/3 falsely accepted**.

The repository binding proves that the claimed path is repository-valid, but no immutable descriptor ancestry or traversal/path index proves that the observation actually occurred at that location. The existing regression tested only a relabel to a non-repository path.

Required Safety remediation:

- bind every observation to the actual descriptor-walk ancestry
- bind an immutable ordered path/traversal index
- validate the complete parent/child lineage
- add all three valid-repository-path relabel reproductions

## Independent Metrology review

Actual specialist:

- team/role: `metrology_verification::reproducibility_reviewer`
- runtime/task ID: `/root/cycle247_metrology_review`
- local replay closed: `2026-09-20T07:23:43Z`
- exact target: frozen PR #196 head only
- verdict: **REJECT**

Evidence:

- exact artifact ZIP hash reproduced
- `sha256sum -c`: `446/446` listed entries OK
- `215/215` receipts passed the exact candidate verifier
- `215/215` receipt/event-ledger siblings were identical
- exact source blobs matched the frozen head
- local focused replay: `4/4 PASS`
- mutation-matrix script SHA-256: `a899790b67702caca421920526916757bd50ba4311b053afa36dcd201afce63a`
- independently measured artifact total: `104` topology observations = `52` pairs: `42` stable and `10` persistent
- exact-head subset: six clean receipts; two compile receipts contained `20` topology observations/`10` stable pairs

Independent rehashed mutation matrix:

- total: `33`
- rejected: `29`
- false accepts: `4`

False accepts:

1. one topology pair removed
2. all topology pairs removed
3. cache-root observation relabeled to a fabricated but repository-valid ancestor transition, with canonical path/hash/projection/sample/event/receipt fully rehashed
4. revision/tree replaced and accepted when the direct receipt verifier received the same caller-supplied forged expected-binding dictionary

These results show that topology evidence completeness and actual descriptor-walk location are not bound. They also show that the direct receipt-verifier boundary still trusts a caller-supplied authority-shaped dictionary rather than internally consuming the repository authority object/loader.

Required Metrology remediation:

- internally derive authority on every verifier path; do not accept a caller-supplied binding dictionary as authority
- bind every observation to immutable ordered descriptor ancestry/path index
- bind expected observation/pair counts and completeness to measured monitor/event counters
- reject missing pairs
- add topology-deletion, repository-valid ancestor-relabel and forged-authority regressions

## Lead-assistant verification and decision

The lead assistant independently rechecked current refs, PR #196 state/head/base, commit/tree/parent, exact workflow run/job/status/timestamps/steps, artifact metadata and uploaded digest, source Git blobs, relevant verifier code, and clean-status enforcement. PR #196 remained open/draft with zero submitted GitHub reviews. `main`, operations parent, PR #1, PR #2, PR #3 and rejected PR #195 were unchanged before this checkpoint write.

Both actual independent reviewers rejected the same frozen head using distinct bounded reproductions. The green implementation and its useful regressions are retained, but PR #196 is frozen as **REJECTED**. It must not be rerun unchanged or relabeled accepted. PR #3/carrier was not updated.

The runtime monitor remains sampled at 10 ms and explicitly provides no guarantee for activity occurring entirely between samples. This remains a measurement limitation, not continuous observation.

## Gate state and next dependency

- repository/run authority: `NONE / NON_AUTHENTICATING`
- authenticated external source bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- scientific capability certification: `NOT_GRANTED`
- Phase 1: `IN_PROGRESS`
- `main`, PR #1, PR #2 and PR #3: untouched

Next ready task: create a fresh PR #2-based successor that replaces caller-supplied binding dictionaries with internally derived repository-authority objects at every verifier boundary; binds every topology observation to immutable ordered descriptor ancestry/path index and complete parent/child lineage; binds expected observation/pair counts to monitor/event counters so deletion fails closed; and adds the Cycle 247 topology-deletion, repository-valid relabel and forged-authority reproductions as regressions. Only a new exact green head may enter independent Safety and Metrology review.
