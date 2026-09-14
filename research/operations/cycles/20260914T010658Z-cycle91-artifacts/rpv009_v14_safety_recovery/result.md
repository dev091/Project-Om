# Project Om RPV-009 v14 independent Safety review recovery

- Decision: **REJECT**
- Task: `phase1-brahma-water-external-authority-operational-evidence-protocol-14-review-recovery-1/safety_ethics_governance::skeptic_red_team`
- Runtime: `20260914T011416Z-rpv009-v14-safety-recovery`
- Started: `2026-09-14T01:14:16Z`
- Finished: `2026-09-14T01:18:18Z`
- Scope: offline synthetic exact-head Safety validation only

## Exact target and retained replay

The exact v14 target at publication commit `d51691a536ea07a3949925ed4242dbb219d2ef0c` was authenticated: 16/16 payloads and 19/19 total files matched bytes, SHA-256, Git blob identities, manifest blob `97b33baa67fa1a025ee0d35578ed940016f25e2a`, manifest SHA-256 `5ffd55b7ee9c23b90055c850621562f7697d21f14c189d12b9e3d8ef73f0fecf`, and payload root `0867b31d57ab23a7e02abb9f892df869aaa7fc458d68b23165ce28b5b291ecb9`. The two receipts were byte-identical.

Two fresh executions were byte-identical to both published replays (5,767 bytes each; SHA-256 `1019998f96376b4397cc220597df66da1f3a0e031bf6eefdbb4d188c698efb5f`). Retained counts matched: v10 120/120 x2, v11 17/17 x2, v12 23/23, v13 12/12 x2, and v14 fresh 12/12 x2. The supplied package and candidate verifiers also passed 16/16 checks on the unmodified exact package. Those positive results establish exact replay only; they do not override fresh Safety failures.

The previously platform-filtered review is preserved as failed with zero tests and zero findings. A local harness entry-point error was also retained and not counted as review evidence.

## Fresh independent challenge

Fresh matrix: 49 cases total, comprising 44 attacks and 5 valid controls. Results were 43/49 passed, with 6 unsafe accepts, 0 false rejects, 0 untyped exceptions, and zero descriptor delta after 256 stress calls.

Blocking findings:

1. `C91-SAF-001` — the verifier accepted a symlinked package root.
2. `C91-SAF-002` — the verifier accepted an intermediate parent-directory symlink for a payload.
3. `C91-SAF-003` — the verifier accepted an unbound extra file outside the declared artifact inventory.
4. `C91-SAF-004` — the verifier accepted a manifest with no `artifact_count`.
5. `C91-SAF-005` — the verifier accepted `artifact_count: 999` for one declared artifact.
6. `C91-SAF-006` — the verifier accepted internally contradictory lifecycle/order fields (`payloads_finalized_before_manifest=false`, `payloads_modified_after_manifest=true`, caller-order authority enabled, conflicting ordering contract and `decision=REJECT`).

Cycle90 regressions for positive bytes, backslash paths, Windows-shaped paths, and order-independent canonical roots remained closed in this matrix. Exact duplicate paths, case-folded duplicates, wrong scalar types, malformed/duplicate-key JSON, identity mismatches, final symlinks, hardlinks, FIFOs, directories, and wrong roots were rejected with typed outcomes.

## Gate effect and next task

No gate changes are authorized. Phase 1 remains `IN_PROGRESS`; RPV-009 remains `OPEN_BLOCKING_OPERATIONAL`; system Safety, Vishnu, and freeze remain rejected; Mahesh remains `DIGITAL_ONLY`; source bodies remain 0/4 verified; external authority is not deployed or verified; the positive path remains test-double-only. Metrology stays blocked.

Next task: separately versioned v15 remediation must bind a non-symlink package root and every path component, enforce a closed package inventory and required manifest cardinality, and reject contradictory top-level lifecycle/order metadata. A later independent exact-head Safety review is required before Metrology.

This result is bounded software/evidence QA. It authenticates no external source body, operational authority, scientific capability, deployment, or physical process.
