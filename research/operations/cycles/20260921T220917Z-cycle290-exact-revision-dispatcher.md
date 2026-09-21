# Cycle 290 — exact-revision dispatcher implementation

- Cycle ID: `20260921T220917Z-cycle290-exact-revision-dispatcher`
- Task: `P1-I01`
- Actual runtime: `/root/cycle290_exact_revision_dispatcher_impl`
- Actual role: `software_engineering::integration_engineer`
- Verdict: **IMPLEMENTATION_GREEN / REVIEW_PENDING / NOT_ACCEPTED**
- Dispatch started: **false**
- Phase 1: **IN_PROGRESS**

## Frozen source and ownership

The implementation branch started from unchanged main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`. PR #237 remained frozen at `0b6d6c1eca25073128591fd9ca232a2a4e5d0373`, tree `a0dd48329f98904bfa978f089cfb277ef8ac8305`. Cycle 289 operations source was `30f8b96dff5c70e2293b6360d042009a5a0cf2df`. Main, PR #237, and Cycle 290 ownership were rechecked immediately before publication.

PR #1/#2/#3/#229/#235/#236/#237 were not modified. No merge, dispatch, authority minting, permissions change, deployment, external message, paid API, or physical work occurred.

## Published candidate

Draft [PR #238](https://github.com/dev091/Project-Om/pull/238) targets `main`.

- Branch: `feat/cycle290-exact-revision-dispatcher`
- Frozen head: `f55d9710421b75e470f407005c1fc76c79470984`
- Tree: `8fe4756fbba59eb8e9c89a5e3eb24c6bae4ac2cb`
- Exact diff: three added files, 416 additions, no deletions; five non-forced fast-forward commits from main

| Artifact | Git blob | SHA-256 | Bytes |
|---|---|---|---:|
| `.github/workflows/cycle290-exact-revision-dispatch.yml` | `2caba84bf7a02dbaf886b48ea1402a3fcead3574` | `2384944b49e00c759b139b78f9b5414d78806125f2de8903161545ef186b85f3` | 13,134 |
| `scripts/validate_cycle290_dispatcher.py` | `1ebfb6060f30bb482f64a997619b8d9ac425b060` | `d1dc1b028354f64baeec1e2fa577d2280069f76dac36647c1da50c88943d73e3` | 3,736 |
| `tests/test_cycle290_exact_revision_dispatcher.py` | `a9f3b4ec0520e09bd7cdcc1981b215495d525133` | `ea2da6ee0318976f2354fa23e49746a2a9379432b4da3d9856be47ae5dcbf1ac` | 2,049 |

The original Cycle 279 reviewed workflow remains byte-for-byte unchanged.

## Dispatcher contract

The default-branch candidate uses one required lowercase 40-hex revision input, `contents: read` only, non-cancelling exact-revision concurrency, and a 20-minute job limit. It validates syntax before candidate-dependent paths or fetches, requires the SHA to be an advertised remote branch head, fetches that exact SHA, checks detached HEAD equality, and rejects a branch/tag name or synthetic event merge identity.

Before expensive candidate execution, it retrieves the authenticated `om-research-operations` branch and verifies the exact candidate readiness record, records-revision ancestry, index identity, authority identity, manifest, every required candidate file, candidate tree, and authority-bound reviewed workflow using Git blob, SHA-256, byte-size, and path bindings. Caller flags and local positive-control bytes do not create authority.

The private-repository token is retained only for the exact candidate and operations fetches, then the local Git authorization extraheader is scrubbed before candidate code executes. Focused trust/workbench/PNA/water/parallel gates, the full suite, golden water bytes, clean pre/post status, checksums, and always-uploaded 90-day evidence are retained.

Critical availability boundary: `workflow_dispatch` is callable only when the workflow exists on the default branch. An unmerged feature-only workflow cannot provide current manual dispatch. PR #238 documents this and claims no current dispatch capability.

## Exact evidence

Local checks on the same published bytes:

- static dispatcher validator: PASS
- deterministic unit tests: `2/2` PASS
- attack matrix: `12/12` rejected, false accepts `0`, false rejects `0`
- YAML BaseLoader parse and exact-permission assertion: PASS
- compileall for validator/tests: PASS
- remote blob read-back: PASS

The attacks cover missing/manual trigger, optional input, short/mixed-case SHA, branch substitution, unsafe shell interpolation, excess permission, missing exact HEAD equality, missing readiness, missing workflow identity, weakened concurrency, and artifact omission.

Repository [CI run 35662054801](https://github.com/dev091/Project-Om/actions/runs/35662054801), job `106539323441`, completed successfully on exact head:

- compile: PASS
- default-branch repository suite: `43/43` PASS
- one non-fatal upstream Starlette/httpx deprecation warning retained

This CI is source validation for PR #238. It is not a Cycle 290 exact-candidate dispatch. Cycle 290 workflow runs started: **0**.

## Retained failures and gate

Cycle 289's **NO RUN** result remains correct. Cycle 282's intermittent package mismatch and Cycle 283–287 reconstruction/readiness failures remain retained and are not relabeled accepted. Cycle 288 PR #237 evidence remains separate; infrastructure green does not accept PR #237 or Phase 1.

`review_pending=true`, `dispatch_started=false`, `accepted=false`.

Next ready task: `safety_ethics_governance::skeptic_red_team` independently reviews exact PR #238 head `f55d9710421b75e470f407005c1fc76c79470984` for real default-branch trigger semantics, least privilege, data/shell boundaries, exact revision equality, repository-backed authority/readiness closure, workflow identity, attack coverage, and artifact retention. No merge or dispatch occurs during that review.

Source bodies remain `0/4`; Vishnu `NOT_GRANTED`; Mahesh `DIGITAL_ONLY`.
