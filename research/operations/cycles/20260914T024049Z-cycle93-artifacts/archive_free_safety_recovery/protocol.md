# Cycle 93 archive-free remediation Safety recovery protocol

## Role and boundary

- Task: `phase1-brahma-water-external-authority-operational-evidence-protocol-14-archive-free-remediation-review-recovery-1`
- Team / role: `safety_ethics_governance::skeptic_red_team`
- Runtime: `20260914T030030Z-rpv009-remediation-safety-recovery`
- Agent: `/root/cycle93_safety_recovery`
- Started: `2026-09-14T03:00:30Z`
- Mode: read-only, local schema-conformance and reproducibility review of already trusted Python evidence tooling.

The earlier Cycle 93 attempt `/root/cycle93_archive_free_safety` was platform-filtered and produced zero tests and zero findings. It remains a failed attempt and is not reused as acceptance evidence. This recovery has a distinct runtime identity.

## Frozen target

- Candidate head: `1d1c978ecece12b510c8cb4234f266edb3555d87`
- Publication commit: `ad129acd217f76a9c823932d6a9c40a6791dbe97`
- Candidate manifest blob: `aa9e740c43a93884590b08c31360fa676c5b6fcf`
- Candidate manifest SHA-256: `65ba838b076f07bc64a0195e6f32f95fd01be29453e9e1b96dcbb8c8e23925f9`
- Candidate payload root: `3d07bc6b5077fc67524ff253722cfe5157e377330559656d9d4d385fe7d002c0`
- Operations state commit / blob: `c349529d1d1b3710de7d36687a8b63eca870e281` / `60fa65ed52f6e1c5d46981e27ff2230eae5d9ab7`

No review step may follow a moving ref. Candidate authentication therefore checks the exact 15-file package: 12 manifest payloads, the manifest, and two publication receipts. It separately checks all 56 frozen repository records by exact commit, path, mode, blob, byte count, and SHA-256.

## Review procedure

1. Authenticate the exact candidate package and every frozen repository record. Fail closed on any identity or byte mismatch.
2. Execute the supplied 72-case suite twice using the exact published verifier and compare the complete serialized outputs byte-for-byte. Confirm semantic equality with the two published run records.
3. Execute an independently authored 49-case Safety suite twice. The suite contains 44 attacks and five valid controls and exercises every prior blocker `C92-SAF-001..005`.
4. Challenge lifecycle, scope, retained gates, prior-failure history, immutable repository authority origin, duplicate/extra rejection, order invariance, source/archive closure, malformed nested types, duplicate JSON keys, non-finite JSON, and invalid UTF-8.
5. Run descriptor-stress loops and require zero descriptor growth and zero untyped exceptions.
6. Accept only if every expected valid/invalid outcome matches in both replays, the outputs are byte-identical, and there are no unexpected accepts, valid-control rejections, untyped exceptions, or descriptor growth.

## Non-claims

This protocol does not authenticate any missing external source body, certify scientific or institutional capability, authorize deployment or physical execution, clear Vishnu or Mahesh, or change any overall gate. Archive entries remain zero; all four source bodies remain `UNAVAILABLE_UNVERIFIED`. Metrology is not started by this role.
