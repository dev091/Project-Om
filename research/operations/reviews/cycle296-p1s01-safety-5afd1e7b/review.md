# Cycle 296 P1-S01 independent safety/governance review

## Verdict

**REJECT** for frozen draft PR #242 head `5afd1e7bd3b01603bbc99ccefaa6f2fd617e4cea`, tree `9a5cded500c6f64fcd852d68d86c17a32f5a2e75`.

This verdict applies only to that immutable head. It does not relabel PR #241 or any earlier rejected candidate. No authority/readiness was published and no workflow was dispatched.

## Independence and target

- actual specialist: `safety_ethics_governance::skeptic_red_team`
- runtime: `/root/cycle296_p1s01_governance_review`
- parent/main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- PR state observed: draft, open, unmerged, one commit, nine changed files
- target verification: PR head/tree/parent matched; all nine local files matched the GitHub Git-blob identities at the frozen head
- parallel P1-M01 conclusions were neither requested nor consumed

## Measured results

- compile: PASS
- YAML/AST semantic validator: PASS
- targeted suite on unprepared host: 16/17; the environment-lock test correctly rejected missing/version-mismatched host packages
- isolated intended locked-version environment:
  - targeted: **17/17 PASS**
  - full repository suite: **58/58 PASS**
- committed ledger claims: 80/80 rejects and zero false accepts/rejects; its consistency assertion passed
- independent final-evidence matrix: **8 cases, 8 false accepts, 0 false rejects**
- generic GitHub CI: 58/58 PASS on synthetic merge `82356663e304f02a9b143914d93489da77501518`, not on exact head
- exact operational artifact runs: **0**
- operational artifacts attached to generic CI: **0**

## What held

1. Pre-checkout staging uses exact repository/ref/tree/path/Git-blob/SHA-256/byte identities for the workflow and trusted authority/finalizer/validator modules.
2. Candidate closure binds the trusted module copies and keeps `UNVERIFIED_0_OF_4` fail-closed.
3. The three action references are full commit SHAs and each resolved in the named upstream GitHub repository.
4. The fixed `ubuntu-24.04` selector, Python 3.12.14, package versions, action identities, output ceilings and time ceilings are explicit.
5. The environment verifier rejected a mismatched host and passed after an isolated exact-version reconstruction.
6. Unit controls reproduced timeout, per-command output and aggregate-output rejections.
7. Credential-environment and Git-extraheader checks are present after candidate checkout.
8. Atomic writes and end-of-run checksum verification work for the bytes that the finalizer is given.

## Blocking findings

### S1 — Critical: final evidence authenticates presence and self-generated checksums, not evidence semantics

The strict operational contract checks that required paths exist, then computes fresh checksums over their current bytes. It does not parse and cross-check:

- dispatcher/candidate proof schema and identities;
- requested revision vs authenticated tree/candidate proof;
- operations-head validity/freshness;
- `environment.json.verdict` and package mismatches;
- each command metadata status/return code;
- observed bytes vs configured limits/truncation;
- metadata output digest vs retained log bytes.

Eight independently constructed invalid bundles all returned `PASS`, return code 0, and `verify(root) == true`:

1. every required artifact replaced with an empty/placeholder object;
2. invalid dispatcher proof;
3. contradictory requested/candidate/tree identities;
4. invalid stale operations head;
5. environment verdict `FAIL`;
6. full-suite status `COMMAND_FAILED`;
7. metadata declaring output beyond its own limit while claiming PASS;
8. log bytes contradicting the declared SHA-256.

This is a direct fail-open result: the final checksum set proves only the finalizer hashed the bytes it saw, not that those bytes constitute valid execution evidence.

### S2 — High, inferred from source: candidate execution can mutate the same evidence directory later finalized

Candidate commands receive the shared `EVIDENCE` path and run as the same host user. The finalizer later accepts the current contents without re-authenticating semantic provenance. Therefore a successful candidate process can overwrite earlier proof/environment/log metadata with internally checksummed replacements before finalization. This inference is falsified only by an enforced write-isolation boundary or append-only authenticated handoff that candidate code cannot modify.

### S3 — High: dependency versions are locked, but distribution bytes are not

The requirements file has 22 pinned version lines and **0 hash lines**. Installation uses `pip install -r`, not `--require-hashes`. The environment lock checks the requirements-file digest and installed versions, but contains no wheel/sdist hashes. Thus an upstream artifact substitution under the same name/version would satisfy the present environment verdict.

### S4 — Gate remains unexecuted

The only repository run is generic `Research-99 Core CI` on the synthetic PR merge. It used the repository's generic mutable action tags and produced no exact-operational artifact. That run is compatibility evidence only; it cannot close the dispatcher evidence gate.

## Uncertainty and boundaries

- I did not dispatch the workflow, merge or mutate PR #242, publish authority/readiness, change credentials/permissions, deploy, or access another repository.
- The independent false-accept matrix exercises the trusted finalizer directly with the same strict contract used by the workflow. It does not claim an untrusted-code sandbox exploit.
- Fixed hosted-runner label plus observed `ImageOS`/`ImageVersion` improves traceability but does not make the hosted image immutable.
- Scientific source bodies remain `UNVERIFIED_0_OF_4`; no scientific or institutional capability is certified.

## Falsification / remediation required for a successor

A successor can overturn this rejection only if it:

1. semantically validates every required artifact at finalization and cross-binds repository/ref/revision/tree/path/blob/SHA-256/bytes across proofs, environment, command metadata and logs;
2. rejects all eight cases above with zero false accepts;
3. prevents candidate code from rewriting trusted evidence, or authenticates each per-step record into an immutable/append-only channel before the next candidate command;
4. uses package artifact hashes with a hash-enforcing installer mode and records the selected artifact identities;
5. retains fixed time/output ceilings and atomic finalization;
6. produces one exact-head/exact-candidate operational run whose raw logs and artifact bytes are inspected independently.

Phase 1 remains `IN_PROGRESS`; source bodies `UNVERIFIED_0_OF_4`; Vishnu `NOT_GRANTED`; Mahesh `DIGITAL_ONLY`.
