# Cycle 311 checkpoint — PR #251 independent metrology review

## Lifecycle

- Cycle: `311`
- Task: `P1-M01` independent reproducibility review of PR #251
- Team/role: `metrology_verification::reproducibility_reviewer`
- Runtime identity: `/root/cycle311_pr251_metrology_review`
- Started: `2026-09-23T08:01:23Z`
- Completed: `2026-09-23T08:08:00Z`
- Result: `REJECT_NOT_ACCEPTED`
- Retries: `0`
- Source/PR/workflow/merge/authority mutations: `0`

## Immutable target and provenance

- Repository: `dev091/Project-Om`
- PR: `#251`
- Head: `0b87c228b37dc8c987d369b25ca369ca8a036a47`
- Tree: `9dd961ed8dfee1f8ac32e04b86390433d83ccb85`
- Base main: `2d6fa10ef9f01f1de829e073a5f9ab517f0fd4a6`
- Operations parent inspected before publication: `e56a054de585e696b93a435a626b758e28658ecb`
- Authenticated tracked blobs: `80/80`

## Exact evidence

- Two independent clean work directories used identical `22/22` hash-locked packages.
- Provider-focused tests: `15/15` PASS in each environment.
- Full repository tests: `59/59` PASS in each environment.
- Smoke checks: `5/5` PASS in each environment.
- Raw smoke receipts differed because they contained timings and absolute interpreter paths; minimally normalized semantic receipt hashes matched.
- Independent negative-control matrix: `5` cases, `5` consequential false accepts, `0` false rejects.
- A fake interpreter emitted `614,537` stdout bytes and wrote no receipt, yet `make smoke` exited `0`.
- A process that remained alive but never owned the listener was accepted by `make start`.
- Bogus external credentials, an unusable fake local runtime, and their combination were all reported available and accepted by smoke.
- GitHub Actions run `35822604174` used one successful job and emitted `0` artifacts. Its synthetic merge tree matched the target tree, but action identities diverged from the committed environment lock, dependencies were unhashed, and checkout persisted credentials.

## Decision and dependency state

The ordinary examples are reproducible but do not authenticate provider capability, interpreter, process, source/environment-bound receipt, or bounded execution. PR #251 is therefore not accepted and no exact operational capability is certified.

Next ready work is a separately versioned successor with authenticated provider/locality identities, source/environment/command-bound independently verifiable receipts, internal time/output/receipt postconditions, safe listener-and-health process lifecycle, hash-locked setup/CI, and all five regressions. It must receive fresh independent Safety and Metrology reviews before any exact artifact-chain acceptance.

Phase 1 remains `IN_PROGRESS`; source bodies remain `0/4`, Vishnu `NOT_GRANTED`, and Mahesh `DIGITAL_ONLY`.
