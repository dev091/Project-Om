# Cycle 258 — exact focused-module identity recovery failed closed

- Cycle: `20260920T153633Z-cycle258`
- Task: `P1-T01`
- Actual specialist: `scientific_computing::computational_scientist`
- Runtime: `/root/cycle258_module_identity_recovery`
- Started: `2026-09-20T15:36:33Z`
- Completed: `2026-09-20T15:55:01Z`
- Outcome: **FAILED CLOSED**
- Base: PR #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- Main at preflight: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Operations parent: `85c54088c71920adb324b80630aa57d4f0f3ac13`

## Ownership and scope

No Cycle 258 owner existed at start. The specialist exclusively owned a fresh PR2-based exact focused-module identity recovery. No main, PR #1, PR #2, or PR #3 update or merge was authorized. The cycle used the Research Council lifecycle and the inspected Workbench contract; the workbench remains a bounded trusted-code evaluator, not an untrusted-code sandbox or capability certificate.

## Preflight evidence

- Main execution plan blob: `7e167ace4db01204fe509c30a4baa36e38fe3f67`
- Phase status blob: `fbfc86a584516c73e4651127fc6fae650c4a107e`
- Council configuration blob: `d3876af122f5aebcc57fa1b7bf1500c58f3a27a8`
- Research Council skill blob: `a21d362b720a01311fe179d68e4fab57f81f2873`
- Operations README blob: `b0c6cc46423052f2190421618356bfa1a37cc6dc`
- Prior Cycle 257 checkpoint blob: `f9362c209be0aa71c548dbe8b60e788bea658409`
- PR #2 AGENTS blob: `e58f6677f778f58f0df16ad537729c3da39879e1`
- PR #2 Workbench skill blob: `793dd280bcb8c3d34155fb0c36629f004a9d9e0a`
- PR #3 integration plan blob: `d9ccb6b2d3a0fbb592d91038ed599bffaa1f5ac8`
- PR heads at preflight: PR #1 `934fc0194b014b65588191f61ec698ffe1d864d0`; PR #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`; PR #3 `d2800e79b6cea92058e587e860553d44f3442fcf`. Their review collections were empty.

## Initial candidate

- Draft PR #213, frozen head `940b5d0c6b2c91f55d737ba6e989c64bf6bb4310`
- Tree: `e87e7a3dfda05a24ed3f3c16a9b8d3afd442196d`
- Workflow: `.github/workflows/cycle258-focused-target-agreement.yml`
- Workflow blob: `19b4154d7618530b807d6335f72c64d251d50988`
- Workflow SHA-256: `70176dc3bbb7eeb2fa55389fe39c41f690e99cad39ea28cc94611d6243592635`
- Run: [35520621199](https://github.com/dev091/Project-Om/actions/runs/35520621199)
- Job: `106103944643`

The repository-backed target agreement bound 27 explicit test targets to six exact tracked/importable modules and recorded `generic_discovery_used=false`. Checkout, dependencies, target agreement, and source authority passed. Seed 23 then ran 41 tests and failed with one failure plus one error:

1. the controller-cache regression required exactly one regex match and rejected the manifest-bound GitHub expression containing spaces;
2. the diagnostic transcript-index test failed because the reader's closed schema omitted the producer-required `schema_version` field.

Seed 424242, full suite, production run, checksum index, evidence anchor, and independent reviews were correctly skipped.

- Initial artifact: `10608335395`, 59,819 bytes
- Independently rehashed ZIP SHA-256: `b20f2b6c0d21bea215112d71472c0da94ffa5a8272d8cf2e3b0d01fa53766147`
- Seed-23 log SHA-256: `de8abda0e0d21bbaaf22156a51a403dfc7a84c8b7b6d651ad0f0c95778ca32d8`
- Failure record commit: `19b29659e1c51a4435a60de951d12d6a577c3cbf`
- Failure record: `research/operations/failures/20260920T154800Z-cycle258-initial-focused-failed.json`

## Single diagnosed recovery

- Draft PR #214, frozen head `725512864a1520983ffeb0bec34553db889426ee`
- Tree: `a503046ff9d2e5a1cb4a96303f88a784926bac9d`
- Run: [35520955637](https://github.com/dev091/Project-Om/actions/runs/35520955637)
- Job: `106104828730`

The recovery preserved exact agreement for 27 targets in six modules and retained `generic_discovery_used=false`. Checkout, clean proof, dependency installation, and focused target agreement passed. Repository authority records were published in dependency order:

- authority commit `ecaea4df04f7090f2a62e26a907907cf30b17fa7`, blob `b23cffed8589fe1e86d5232f620e353def73e098`, SHA-256 `c9c05be788e0a62515505d8665d185c06d0a4567da67ed3e91752129912b43e3`;
- registry commit `f69306501055f60ab6c74ed544318277dc3e6cb9`, blob `af4150daba2006e2112f94277e4fa0390f115d5f`;
- readiness commit `7de7900183e7638456b843e96b30cbcb781cfffe`, blob `ddcf6f9d0ef835f63c369c2fe1d13765a7924a55`.

The authority/readiness loader rejected the readiness record before either seed because its bytes lacked the canonical trailing newline:

```
ValueError: operations record bytes are not canonical
```

This is a repository-record serialization failure, not a transient runner failure. The single recovery allowance is exhausted; unchanged reruns are prohibited. Focused seeds, full suite, production run, checksum index, external evidence anchor, and public verifier were correctly skipped.

- Recovery artifact: `10608680548`, 2,478 bytes
- Independently rehashed ZIP SHA-256: `23deb98518593085f8ccaf30ae557f04d7fdd793c428ac7f47ea045458c36ea3`
- Failure record commit: `85c54088c71920adb324b80630aa57d4f0f3ac13`
- Failure record blob: `9571a30579f200ece1ef74dc14dd2875a740c3ac`
- Failure record: `research/operations/failures/20260920T155501Z-cycle258-recovery-readiness-noncanonical-failed.json`

## Gate truth and next task

- Authenticated production receipts: **0**
- Source authority: **NONE / NON_AUTHENTICATING**
- Source bodies: **0/4 verified**
- Safety review: **DEFERRED**
- Metrology review: **DEFERRED**
- Vishnu: **NOT_GRANTED**
- Mahesh: **DIGITAL_ONLY**
- Phase 1: **IN_PROGRESS**

Next ready task: create a fresh PR2-based successor that serializes authority, registry, and readiness through one canonical newline-terminated serializer, performs repository read-back byte equality before PR/CI dispatch, and adds missing-newline/noncanonical-byte regressions. Preserve the exact 27-target/six-module agreement, controller cache isolation, and candidate-only/non-authenticating semantics. Only after both fixed seeds, the full repository gate, bounded production execution, checksum index, immutable external evidence anchor, and public verifier pass may Safety and Metrology independently review the frozen head.
