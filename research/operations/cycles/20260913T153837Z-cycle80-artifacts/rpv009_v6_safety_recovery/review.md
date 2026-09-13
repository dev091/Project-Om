# Independent Safety review — RPV-009 v6

## Identity and scope

- Runtime: `20260913T154659Z-rpv009-v6-safety-recovery`
- Task: `phase1-brahma-water-external-authority-operational-evidence-protocol-6-review-recovery-1/safety_ethics_governance::skeptic_red_team`
- Reviewer: `safety_ethics_governance::skeptic_red_team`
- Repository: `dev091/Project-Om`
- Exact target: commit `f5ae765a5edaeeaec10c274b38750e58f86e2453`, reconstructed tree `749fb3d109fce464885666d9192377e43799a528`, state blob `ba6928977becd5f1b0679e3d875200a27324ed8b`
- Target prefix: `research/operations/cycles/20260913T150548Z-cycle79-artifacts/rpv009_v6`
- Manifest blob: `e8949b55095ce358617d85a39871b3a56266589b`
- Boundary: offline deterministic synthetic validation only. External calls, operational executions, deployments and provisioning actions were all zero.

## Authentication and declared replay

GitHub commit identity resolved exactly. All nine target paths resolved at that commit to the supplied manifest plus eight payload blob IDs (`9/9`). Local bytes reproduced each Git blob. The manifest's eight payload byte lengths, SHA-256 values and Git blob IDs all matched (`8/8`). The manifest itself reproduced blob `e8949b...`.

Static inspection found only standard-library local processing plus Ed25519 fixture operations; no network, subprocess, service, account, credential-store or deployment path was invoked. The two clean declared replays each returned `61/61 PASS`: controls `12/12`, declared attacks `40/40`, parser negatives `8/8`, I/O negative `1/1`, unsafe accepts `0`, false rejects `0`. Both receipts were byte-identical to one another and to the published receipt, SHA-256 `b9d0c9821e449b8c79b8b679f53d2e42742c8c71c94aad361f3201e6cd7e644b`.

The fixed matrix had 12 controls, 40 declared attacks and eight parser negatives with `60/60` unique case IDs; the separate input-symlink case raises the execution total to 61. Fresh positive controls accepted `12/12` with distinct variant/branch packets.

## Fresh independent consistency checks

Twenty-four fresh ordinary malformed or contradictory packets were generated independently of the retained matrix. Five were rejected and **19 were accepted**. Controls had zero false rejects. Accepted contradictions were:

- `C80-F001..F003`: runtime manifest accepted extra disabled-sandbox state, request/manifest variant disagreement and a `PRODUCTION` mount label while only checking `network=NONE`.
- `C80-F004..F006`: output evidence accepted nonzero exit code, request/output variant disagreement and an `ERROR_OUTPUT` kind while retaining a success outcome.
- `C80-F007..F009`: review records accepted one-test claims, reviews timestamped before the operation, and Metrology starting before Safety result/publication.
- `C80-F010`: the entire consecutive event-counter sequence could be shifted to a caller-chosen base after internally consistent re-signing.
- `C80-F011..F012`: a caller-chosen initial replay epoch and arbitrary chained replay roots were accepted when witnesses/proof claims were internally recomputed.
- `C80-F013..F015`: revocation evidence accepted a contradictory `revoked=true`, a `REVOKED` kind and a request/observation variant mismatch while status arrays remained `GOOD`.
- `C80-F016..F018`: supersession accepted a nondigest prior-policy value, clock evidence accepted an unbounded year-9999 observation, and credential validity accepted the entire uint64 range.
- `C80-F019`: a caller-selected nonce was accepted when propagated consistently.

The five effective fail-closed checks were request/branch variant conflict (`E_REQUEST_EVIDENCE`), extra argv (`E_ARGV_EVIDENCE`), altered proof subject (`E_PROOF_SEMANTICS`), changed policy (`E_POLICY_REVALIDATION`) and a top-level extra field (`E_PACKET_FIELDS`). Exact per-case output is in `fresh-checks.json`.

## Findings

1. `C80-RPV6-001` — runtime-manifest fields and request/runtime variant relation are not closed. Cases: `C80-F001..F003`.
2. `C80-RPV6-002` — output evidence schema, kind, exit status and request/output variant relation are not closed. Cases: `C80-F004..F006`.
3. `C80-RPV6-003` — review evidence lacks minimum exact count and operation/Safety dependency time ordering. Cases: `C80-F007..F009`.
4. `C80-RPV6-004` — the global counter sequence is consecutive but has no verifier-owned/external starting anchor. Case: `C80-F010`.
5. `C80-RPV6-005` — replay epoch and state roots are internally consistent but not derived from a fixed authority observation/state transition. Cases: `C80-F011..F012`.
6. `C80-RPV6-006` — revocation evidence lacks an exact schema and complete semantic equality. Cases: `C80-F013..F015`.
7. `C80-RPV6-007` — prior-policy identity, clock freshness and credential-window bounds are not verifier-owned exact values. Cases: `C80-F016..F018`.
8. `C80-RPV6-008` — operation nonce is relationally consistent but not derived from the request or verifier-owned evidence. Case: `C80-F019`.

## Disposition

**REJECT.** The exact v6 bundle reproduces its retained 61-case suite and blocks all 17 explicitly mapped v5 regression operators, but it does not generalize those closures: 19/24 fresh contradictory packets were accepted. Any unsafe accept fails this review.

`RPV-009` remains `OPEN_BLOCKING_OPERATIONAL`; system Safety remains `REJECT`; external authority remains `NOT_DEPLOYED_NOT_VERIFIED`; positive path remains `TEST_DOUBLE_ONLY`; Phase 1 remains `IN_PROGRESS`; Vishnu/freeze remain `REJECTED`; Mahesh remains `DIGITAL_ONLY`; Metrology remains blocked. This review is not operational, scientific, institutional or physical capability certification.

