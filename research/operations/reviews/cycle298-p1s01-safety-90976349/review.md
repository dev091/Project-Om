# Cycle 298 P1-S01 independent safety review

**Verdict: REJECT — exact frozen PR #244 head only.**

Reviewer: actual `safety_ethics_governance::skeptic_red_team`, runtime `/root/cycle298_p1s01_safety_review`. No P1-M01 conclusions were read or used.

## Identity and replay evidence

- Frozen candidate: `909763495323d91e8992952c4dfce37a43831991`; tree `db7b322803c87d18d42f9a4c1b519ac2a9f01d85`; sole parent/main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`.
- All `10/10` changed paths matched connector Git blob, locally reconstructed blob, SHA-256 and byte size.
- Dispatcher validator and compile passed.
- Focused exact-source suite: `20/20` PASS.
- Committed executable attack matrix: `83/83` rejected, false accepts/rejects/unexecuted `0/0/0`.
- Full exact-source suite: `61/61` PASS.
- Cycle 297 S1 no-op metadata, S2 stale self-consistent proof fields and S3 forged dispatcher/module fields now reject in the committed fixtures.

The first system-interpreter run was retained as an environment-negative result because the locked FastAPI dependency was absent. One diagnosed retry used the pre-existing Python 3.12.14 hash-locked environment and produced the counts above.

## Blocking independent findings

The independent `13`-case matrix produced **5 false accepts and 0 false rejects**.

### 1. Canonical argv does not bind the executable or full environment

`bounded_run` invokes unqualified `python`/`sha256sum` through an inherited `PATH` built from `os.environ.copy()`. The evidence records only `LANG`, `LC_ALL`, `PYTHONHASHSEED` and `PYTHONNOUSERSITE`.

An attacker-controlled executable prepended to `PATH` was therefore accepted for the canonical compile argv. The recorded metadata said canonical compile, `cwd=repository-root` and `status=PASS`, while the actual log contained only `ATTACKER-NOOP`. The same case passed from an arbitrary non-repository directory while still recording `repository-root`.

This matters operationally because candidate Python receives GitHub's inherited `GITHUB_PATH` and `GITHUB_ENV` channels and can influence later steps without changing the command-spec digest. The source does not authenticate executable path/bytes, complete environment or actual repository cwd. Thus Cycle 297 S1 is closed only at the metadata-field level, not at actual execution identity.

### 2. “Current ref” reauthentication is only a local snapshot

Three ref-race controls passed with zero remote queries: stale local operations remote-tracking ref, stale local main ref and a moved/unqueried candidate branch. The finalizer calls local `git rev-parse`; it neither re-fetches nor queries an authoritative remote ref at finalization.

An immutable run-start snapshot can be a valid design, but then the snapshot acquisition, remote identity and timing must be explicitly bound and reviewed. The current claim that finalization reloads current refs is stronger than the behavior. This leaves a stale-ref variant of S2/S3 unclosed under the assigned adversarial scope.

### 3. No exact operational artifact

The sole commit-associated run is generic CI `35779523826`, a synthetic-merge compatibility run with zero artifacts. Exact operational dispatcher runs/artifacts remain `0/0`. Green local and generic CI tests cannot validate the end-to-end runner environment, executable identities, ref acquisition, actual logs, byte ceilings or atomic evidence artifact.

## Correct independent rejects

Cycle 297 S1/S2/S3 exact mutations, argv reorder/substitution, timeout substitution, altered log digest and a missing repository readiness object rejected. These are useful retained controls, but they do not offset the false accepts above.

## Falsification / acceptance conditions

A fresh successor must:

1. Use absolute executable paths whose repository/environment identities and bytes are authenticated, or equivalent digest-bound executors.
2. Run each command under a complete allowlisted environment; prevent or authenticate `PATH`, `PYTHONPATH`, `GITHUB_PATH`, `GITHUB_ENV` and related execution channels.
3. Resolve and authenticate the actual cwd as the exact candidate repository root; do not record a symbolic constant.
4. Either re-query authoritative remote refs at finalization or bind an explicit immutable run-start remote-ref acquisition receipt and define/test snapshot semantics against ref races.
5. Retain the 83 committed cases and add all five independent regressions with zero false accepts/rejects.
6. Produce exactly one authorized exact-head bounded artifact and have its downloaded bytes/logs independently inspected.

Until then: acceptance false; review-ready false; no authority/readiness publication.

No dispatch/retry, source/PR mutation, merge, permission/credential change, deployment, external message or physical action occurred. Phase 1 remains `IN_PROGRESS`; source bodies `UNVERIFIED_0_OF_4`; Vishnu `NOT_GRANTED`; Mahesh `DIGITAL_ONLY`.

Execution log: `research/operations/logs/20260922T203634Z-cycle298-p1s01-safety.log.md`.
Machine result: `research/operations/results/20260922T203634Z-cycle298-p1s01-safety-result.json`.
