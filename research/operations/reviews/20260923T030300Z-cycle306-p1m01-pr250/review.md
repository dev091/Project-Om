# Cycle 306 P1-M01 independent Metrology review — PR #250

- Task: `P1-M01`
- Actual specialist: `metrology_verification::reproducibility_reviewer`
- Runtime: `/root/cycle306_pr250_metrology_review`
- Window: approximately `2026-09-23T03:03Z`–`2026-09-23T03:16:35Z`
- Status: `COMPLETED`
- Verdict: **SOURCE_REPRODUCED / OPERATIONAL_UNVERIFIED / NOT_ACCEPTED**

## Frozen target and provenance

PR #250 remained open, draft and unmerged at
`6d5cdce3922036232f097501217c21991fc7970a`, tree
`ba3a7fca71e2c56abcaec726bd54ef0795d79427`, declared base
`2d6fa10ef9f01f1de829e073a5f9ab517f0fd4a6`.

The branch comparison is diverged: ahead two, behind one, merge base
`3acb4b42bb75648b2ca3e05232813b60fce9846a`. Generic PR CI therefore
evaluated synthetic merge `dd3d830c2675b7d1fda6957010495b917035a808`,
not the frozen head.

Exact changed bytes reconstructed from GitHub:

- workflow blob `f2d5695082133cd839272f14f52597b3a12afc40`, 24,756 bytes,
  SHA-256 `1e36b48ea0750389d14fc5b90544fd9cfe1a1d4742303c6397ec644c7dcc2f40`;
- validator blob `3514d85007a5fb8a0f81ec7fbe4122a3604510da`, 22,157 bytes,
  SHA-256 `d410c1a4fa72484d243dbd56362194f22aef1a693b0923e1a8e2afb98253599c`;
- water-test blob `2dcc2324aa1d626b5657044f6fe1a9e2f95a089d`, 9,201 bytes,
  SHA-256 `f05fa31519c800e31f5509b59a8fdf7cf803b996230f9781bf75ebe885af81c8`.

Supporting exact blobs matched the head: environment lock `2324ae68…`,
requirements `00438e96…`, recorded water `7252f1c1…`, water implementation
`7d6f40f3…`, and receipt verifier `2ab54810…`.

## Locked replay

- Hash-locked offline install: `22/22` wheel artifacts installed with
  `--require-hashes --only-binary=:all:`. Requirements: 2,123 bytes,
  SHA-256 `4b00c4adec661a4916fe212121dbb4013ed439a30c5d06be2052a67f83475913`.
- Exact validator on exact workflow: PASS.
- Dispatcher/finalizer suite on CPython 3.12.14: `29/29` PASS in 90.566 s.
- Committed executable matrix: `83/83` executed and rejected; false
  accepts/rejects/unexecuted `0/0/0`.
- A diagnostic first matrix run outside the locked dependency environment
  produced six harness-level false accepts because valid fixture seeding failed.
  The failure was retained and diagnosed; after exact-lock restoration all six
  cleared.
- Water suite: `13/13` PASS, including stored-manifest binding and byte identity.
  Recorded bytes SHA-256:
  `794304050d5670a5733e35597605799c246e7dae57a53f873760311b59687682`.
- Two independent provenance mutations—recorded `runtime.version` and lock
  `python_version`—were `2/2` rejected.
- Both validator-pin occurrences equal `d410c1a4…`.

The environment lock independently anchors CPython 3.12.14, ubuntu-24.04,
runner identity patterns, 22 wheels and immutable action SHAs. Exact run-step
environment equality is enforced; `PRIOR_JOB_STATUS` is the finalizer's only
scoped addition.

## CI and operational evidence

Run `35802333921` is generic Research-99 CI on synthetic merge
`dd3d830c…`: `44/44` PASS, artifacts `0`. Its workflow uses
`ubuntu-latest`, action tags, floating Python `3.12` and unhashed
`requirements.txt`; it does not create the immutable three-job evidence
chain. Exact frozen-head operational run/jobs/artifacts remain `0/0/0`.

Thus no authenticated snapshot/evidence/verifier artifact, command logs,
environment receipt, final checksum graph or clean-state proof exists. Source
fixes reproduce, but P1-M01 cannot accept the operational claim.

Any head/tree/blob drift invalidates this review. Acceptance requires one exact
authorized three-job run whose workflow SHA and candidate revision equal the
reviewed identities, followed by independent inspection of all three artifacts.
The inherited `2/16` canonical-module tree blocker must also be resolved.
Phase 1 stays `IN_PROGRESS`; source bodies `0/4`; Vishnu `NOT_GRANTED`;
Mahesh `DIGITAL_ONLY`.
