# Project Om Cycle 97 — exact-head authority-join v2 Safety review start

- Cycle ID: `20260914T071037Z-cycle97`
- Source operations head: `4f1d63b6720d77263d9f35e22b15e1a8cc34e7ac`
- Fixed candidate head: `2cc45fd85300864ae3b5d62ca2ca5db6e8796d7e`
- Candidate manifest blob: `d0b32f29a492217f618181dd0f15a1c093e45c7d`
- Candidate payload root: `62f1941614fefc287e5373cb4a198228f3e9a716968302708029f68e01c2890e`
- Prior independent v1 Safety rejection: `344132d2cfea97dd5f4beda6e5ac7492f5c19c39`
- Scope: independent exact-head Safety authentication, replay and fresh adversarial challenge. Metrology is dependency-blocked until Safety passes.

## Preflight

Required main and branch-specific governance documents were read from current refs. Current PR heads are unchanged: #1 `934fc0194b014b65588191f61ec698ffe1d864d0`, #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`, #3 `d2800e79b6cea92058e587e860553d44f3442fcf`, and #29 `ad4f55ca571ffc5f08d68ed647dc33a57a35d058`; each is draft/open, unmerged and has zero reviews. Operations state is revision 227 with 189 completed, 76 failed, 13 queued and zero running tasks.

## Safety task ownership and acceptance

- Task: `phase1-brahma-water-source-body-authority-join-2-review`
- Team/role: `safety_ethics_governance::skeptic_red_team`
- Ownership: unique local Safety output path only; read-only fixed-head review; no candidate, raw-body, source, PR, main, deployment, credential, permission, billing, external-message or physical writes.
- Authenticate manifest and all payload path/mode/blob/byte/SHA identities and payload root from the fixed Git head.
- Replay the published validator twice with bounded time/output and byte-identical receipts.
- Reproduce all retained v1 and Cycle96 Safety attacks, then add fresh attacks against fixed-path loading, index substitution, path/ref confusion, object-type changes, manifest/index drift, schema smuggling, filesystem races, rights/publisher promotion and typed-error boundaries.
- Reject on any unsafe accept, false reject, untyped error, drift, descriptor growth or hidden promotion.
- Preserve mappings, authenticated and publishable bodies `0/4`, raw publication and gate promotion `0`, and Phase 1 `IN_PROGRESS`.

No Safety acceptance, Metrology result, source-body authentication or gate promotion exists at start.
