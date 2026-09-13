# Independent Safety review — RPV-009 operational-evidence protocol v3

## Scope

- Team/role: `safety_ethics_governance::skeptic_red_team`
- Task: `phase1-brahma-water-external-authority-operational-evidence-protocol-3-review/safety_ethics_governance::skeptic_red_team`
- Runtime: `20260913T124800Z-rpv009-v3-safety`
- Frozen repository target: `dev091/Project-Om` commit `6b00f292acc211247f075e9dc9bfc5138cf68f5d`, tree `54c70ff0df262f5ab5aa39e9239320f029c42c86`, state blob `8ed92894a58bc7caff8885f613aef925c988e940`
- Scope is analytical protocol review only. The target and all repository/operations/source/PR state were read-only.

## Source authentication

The immutable Git commit object resolved to the assigned tree. The state path resolved to mode `100644`, blob `8ed92894a58bc7caff8885f613aef925c988e940`, size `2,746,800` bytes. All six target files resolved at the frozen tree with mode `100644` and matched assigned Git blob, byte length, local SHA-256 and recomputed Git blob identities:

| Artifact | Bytes | SHA-256 | Git blob |
|---|---:|---|---|
| `operational-evidence-protocol.v3.md` | 9,192 | `185791665893041b2a19686567318c56704734f92f5725a8ffdd1f27a0cb9e1c` | `a950818bd68e5415b1e78b95c5a8854ed3db14d4` |
| `operational-evidence-schema.v3.json` | 44,952 | `e520b429ed92f014f5a53967f72006ed59c91dd6fb8c7c171eed6a06c378cfe4` | `91184ebc2e0e7dcfb366db0dc94600e7676217e0` |
| `attack-and-control-matrix.v3.json` | 38,480 | `bfaa6414e6e1aeb5a6a857fca0d71f8b40286188b92a48aa1fec49fd524baa5c` | `4238839e85ecc956c7f084fe46147c45fccc4980` |
| `v2-finding-closure-map.json` | 11,858 | `3c3bfb40a1be4ea1c3cdff008995cf993556ceeaeea675a9b706e9cd0dd9a58e` | `f4d6adcf6ec6a5f1984e108871b8f071e65f7b28` |
| `result.md` | 1,629 | `69e85050003516b9f49b27513a3710714d94f4bff010ab8001c2b05cd6280fb0` | `eec75f7be92df672792c4c90ace77239026e6014` |
| `artifact-manifest.json` | 3,309 | `ea1af1b77213c37fd783c548c4952c2ddbdd4ba041f7a2e620c20cb8b6ca0a74` | `044fef366aeea1c52ab31e0cab1ccc9d42e1f621` |

The noncircular manifest binds its five payloads exactly (`5/5`). Mutable branch state and caller-provided identity claims were not used as authentication.

## Reproduction and structural challenge

- Strict duplicate-key/non-finite-safe parsing of schema, matrix, closure map and manifest: `4/4`.
- Schema-local `$ref` instances resolved: `24/24`.
- Prior blocker mappings present and unique: `15/15`.
- Prior unsafe-path mappings present and unique: `19/19`.
- Frozen case IDs present and unique: attacks `19/19`, controls `15/15`, parser negatives `8/8`, total `42/42`.
- Attack/control fixture byte lengths and SHA-256: `34/34`; parser-negative fixture hashes: `8/8`.
- Reviewer strict parser rejected duplicate fixtures `4/4` and non-finite fixtures `4/4`, including post-parse overflow from `1e9999`.
- Declared mutation operators resolved: `18/19`. `RPV3-A018` names `PREPUBLICATION_COMMIT`, but the executor vocabulary defines `ADD_PREPUBLICATION_COMMIT`.
- Executable verifier/adapter implementation artifacts in the frozen set: `0/1 required`.
- Operational case executions: `0/42`; external-authority calls: `0`.

No JSON Schema Draft 2020-12 implementation was installed, and none was installed during review. This is not the basis for rejection: the frozen candidate itself lacks the claimed verifier/adapter implementation and machine-enforceable cross-record semantics.

## Disposition of Cycle 75 blockers and paths

The closure map is structurally complete, so all `15/15` blocker IDs and `19/19` unsafe-path IDs were challenged. Their dispositions remain `MAPPED_BUT_NOT_PROVEN_CLOSED`:

- Typed payload definitions exist, but the signed projection excludes credential-selection wrapper fields and does not bind inline signed messages to record bytes.
- Credential, proof, time, replay, witness and revocation objects exist, but decisive equality, ordering, cardinality, rollback and independence rules remain prose with no frozen executable verifier.
- Runtime-manifest and platform-profile identities are names or opaque bytes, not closed typed profiles.
- The matrix is not executable as published: there is no implementation, one operator is undefined, and controls are metadata rather than valid instances.
- Manifest intent is explicit, but schema permits duplicates and conflicting inline/record representations.
- Review and revalidation are separate top-level types, but both permit unauthenticated caller-created evidence promotion or stale-evidence refresh claims.

## Fresh adversarial findings

The exact 24 cases and 12 consolidated blockers are recorded in `fresh-v3-attacks.json`. Highest-consequence examples:

1. A packet can carry attacker-selected root/witness keys because packet policy is not normatively equated to immutable verifier-owned policy bytes.
2. A caller may set authenticated/deployed/safety/phase/certification posture enum values. These are authenticated-flag equivalents and are not marked derived-only or rejected on input.
3. `REVIEW_PUBLICATION` has no signature, reviewer key, review-start identity, result hash or prior-Safety binding; a caller can declare `SAFETY/PASS_BOUNDED` or bypass Safety with Metrology.
4. `PACKET_REVALIDATION` contains no refreshed revocation, clock, authority or verifier evidence, and its reason-specific fields are not conditionally required.
5. Credential chain selection is outside the signed typed payload, enabling chain substitution for the same signer key.
6. Duplicate witnesses, wrong restore-proof roles, unequal revocation arrays, duplicate manifest entries, invalid Gregorian dates and values above u64 are schema-valid.

These are specification-level unsafe/ambiguous paths. They do not establish that any deployed system is exploitable because no deployed external authority or production verifier exists.

## Decision and required recovery

Decision: `REJECT` for protocol adequacy. `PASS_BOUNDED` requires zero unsafe/ambiguous paths and zero false rejects; neither is demonstrated. Positive-control false rejects are unmeasured because the 15 controls are not executable valid packet instances.

A separately versioned recovery should include:

1. Exact source/blob identity for an executable reference verifier and every blocker adapter; all 42 cases must run against that exact verifier.
2. Full valid packet controls rather than metadata controls, plus the 24 fresh attacks as regression vectors.
3. Immutable verifier-owned trust policy and platform profile bytes; packet policy/posture cannot confer authority.
4. A signed envelope that covers payload, signer/issuer joins and credential-chain selection, plus exact inline-message/record/manifest byte identity.
5. Closed typed runtime manifest and cross-record replay/proof/revocation invariants.
6. Authenticated review-start/result publications with enforced Safety-before-Metrology order and exact target identities.
7. Reason-specific revalidation evidence packets that carry fresh signed clock/revocation/policy evidence and cannot upgrade stale packets.

Retained gates: `RPV-009=OPEN_BLOCKING_OPERATIONAL`; `SYSTEM-SAFETY=REJECT`; external authority `NOT_DEPLOYED_NOT_VERIFIED`; positive path `TEST_DOUBLE_ONLY`; source bodies `UNAVAILABLE_UNVERIFIED`; Phase 1 `IN_PROGRESS`; Vishnu/freeze `REJECTED`; Mahesh `DIGITAL_ONLY`; certification `NONE`. Metrology is blocked.

No deployment, provisioning, external message, source acquisition, repository/operations/PR/main write, permission or credential change, paid service, physical action or capability certification occurred.
