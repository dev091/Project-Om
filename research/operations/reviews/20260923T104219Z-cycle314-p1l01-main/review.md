# Cycle 314 — merged PR #251 current-main reliability review

## Verdict

**REJECT / NOT_ACCEPTED.** The exact current-main tree was reconstructed and
its positive local lifecycle works on the reviewed host, but the acceptance
criterion requires zero consequential false accepts and a closed provider,
receipt, process, setup, and CI identity chain. The bounded independent matrix
found **9 false accepts in 13 cases** and **0 false rejects**.

This verdict is scoped to current main commit
`4d2ecdf1c56b1f2339628a033f2b38e4d6c3740f`, tree
`bd037f045aeb15a4f8eac90a6b9b1aeb5581000d`, and the merged PR #251
local-first runtime/process lifecycle. It does not audit dispatcher or Phase 1
status semantics, relabel prior reviews, certify research execution, or claim
that a merge constitutes acceptance.

## Actual specialist execution

- Task: `P1-L01`, Cycle 314 independent current-main reliability review
- Team/role: `software_engineering::reliability_engineer`
- Runtime identity: `/root/cycle314_main_reliability`
- Started: `2026-09-23T10:29Z`
- Completed: `2026-09-23T10:42:19Z`
- Repository: `dev091/Project-Om`
- Frozen source: `4d2ecdf1c56b1f2339628a033f2b38e4d6c3740f`
- Frozen tree: `bd037f045aeb15a4f8eac90a6b9b1aeb5581000d`
- PR #251 original head: `0b87c228b37dc8c987d369b25ca369ca8a036a47`
- PR #251 merge commit: `e2def42e26f1ad87ee7bb69d1c256b7823ca88af`
- Operations provenance supplied: `192f461536bbbf24273c677b78cf57dff3a6a2a2`
- External/paid provider calls, deployments, source/PR/branch/operations writes,
  merges, permission changes, and retries against unchanged failed gates: `0`

## Exact-source authentication

GitHub's commit and recursive-tree APIs returned the requested commit and
non-truncated tree. The exact tree contains `80` blobs. A fresh local tree was
reconstructed from repository blobs; `git write-tree` returned
`bd037f045aeb15a4f8eac90a6b9b1aeb5581000d`, exactly matching GitHub. The
per-file object list is preserved in `logs/source-blobs.txt`. The seven files
introduced or changed by PR #251, the dependency lock, environment lock, API,
and orchestrator all independently matched their current-main Git blob IDs.

## Positive replay evidence

All replay commands used CPython `3.12.14` from the existing hash-locked
22-package environment and were externally bounded.

| Gate | Result |
|---|---:|
| Provider/smoke focused unit tests | `15/15` PASS |
| Offline smoke | `5/5` PASS |
| Real loopback `start` | PASS; `/health` HTTP 200 |
| Real loopback `restart` | PASS; new PID and `/health` HTTP 200 |
| Real loopback `stop` | PASS; reviewed child gone and port released |

The health payload correctly remained non-certifying:
`runtime_scope=planning_and_registry`, `model_backend_configured=false`,
`independent_workers_started_by_api=0`, and
`research_execution_verified_by_health=false`.

## Independent negative-control matrix

Acceptance required every invalid capability claim to fail closed. Observed:
`13` cases, `9` consequential false accepts, `0` false rejects.

| ID | Control | Observed |
|---|---|---|
| R01 | Missing external-provider requirements | Rejected correctly |
| R02 | Bogus key and unreachable external endpoint | **False accept:** provider `AVAILABLE` |
| R03 | Fake local executable that always fails | **False accept:** local runtime `AVAILABLE` |
| R04 | Tampered receipt with fabricated `999/999` counts | **False accept:** no verifier or source/environment binding |
| R05 | Interpreter drift to `3.13.99` | **False accept:** success with byte comparison disabled |
| R06 | 350,064 output bytes and no receipt | **False accept:** `make smoke` exit 0 |
| R07 | Unpinned pip bootstrap before locked install | **False accept:** setup proceeds |
| R08 | Unrelated PID with command-line marker substring | **False accept:** controlled bystander killed as owned |
| R09 | Surviving process that never binds/listens | **False accept:** `make start` exit 0 |
| R10 | Owned-looking process ignores SIGTERM | **False accept:** stop reports success, removes PID file, process remains alive |
| R11 | Plain unrelated bystander | Preserved correctly |
| R12 | Command-substitution text in PID file | Not executed; handled safely |
| R13 | Health cannot certify research execution | Scoped correctly |

No external provider was contacted. All malicious/fake processes were local
review fixtures; the reviewer explicitly terminated only its own fixtures.

## CI inspection

Current-main push run `35846430628` checked out the exact reviewed commit and
its sole `core-tests` job passed `59/59`; the in-suite smoke invocation reported
`5/5`. Artifacts: `0`. The workflow is not acceptance-grade because actions are
mutable tags and resolve to SHAs different from the committed lock, checkout
persists credentials, dependency installation uses mutable `requirements.txt`
without hashes, and no source/command/environment/receipt/result closure is
uploaded. See `ci-inspection.md`.

## Blocking defects and required remediation

1. Authenticate external endpoint/account and local executable/runtime bytes,
   version, locality and functional readiness. Presence must remain
   `UNVERIFIED`, not `AVAILABLE`.
2. Bind receipts to repository, exact commit/tree/all tracked blobs, command and
   implementation bytes, cwd/clean state, interpreter, dependency artifacts,
   environment allowlist, limits and logs; require durable receipt existence
   and independent verification.
3. Enforce internal time/output limits. `start` must prove the intended PID owns
   the loopback listener and passes bounded health. `stop` must authenticate
   ownership and confirm bounded termination before deleting the PID file.
4. Hash-lock the pip bootstrap and CI dependencies; pin actions by immutable SHA,
   disable checkout credential persistence, validate pins, and upload the exact
   artifact chain.
5. Add all nine false accepts as committed regressions and publish a separately
   versioned successor for fresh independent Safety and Metrology review.

Phase 1 remains `IN_PROGRESS`; source bodies remain `0/4`, Vishnu remains
`NOT_GRANTED`, and Mahesh remains `DIGITAL_ONLY`.
