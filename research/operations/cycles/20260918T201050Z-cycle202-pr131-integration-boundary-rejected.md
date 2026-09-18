# Cycle 202 — PR #131 integration boundary rejected

- Cycle ID: `20260918T201050Z-cycle202-pr131-integration-boundary-rejected`
- Overall verdict: `REJECT_BOUNDED_INTEGRATION_CONTRACT_SEMANTIC_CLOSURE`
- Topology sub-verdict: `PASS_BOUNDED_STACK_TOPOLOGY`
- Metrology sub-verdict: `PASS_BOUNDED_EXACT_REF_REPRODUCIBILITY`
- Evidence transfer: `REJECT_EVIDENCE_TRANSFER_TO_NEW_INTEGRATION_HEAD`
- Merge readiness: `REJECT`
- Scientific/authentication effect: none
- Phase 1: `IN_PROGRESS`

## Continuity and immutable target

This read-only cycle continued from Cycle 201 operations commit
`b817ab10295e634724e16016132a4ac44f6fba6a`. Cycle 201's bounded runtime-
inventory and reproducibility passes remain valid only for exact PR #131 head
`b48be5dc6c51abf51989d6f0f066cea133c2da18`; this cycle does not relabel
that result. It asks the separate question whether the reviewed packet safely
closes an integration topology or supports merge acceptance.

Preflight revalidated current live refs:

- main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`
- PR #122: `75d1caba89e907d8750914535a0ac458503d2269`
- PR #131: `b48be5dc6c51abf51989d6f0f066cea133c2da18`
- operations branch: `b817ab10295e634724e16016132a4ac44f6fba6a`

Each known SHA compared identical to its live pull-request ref. PR #1, #2, #3
and #131 remained open drafts with no submitted GitHub reviews. The current
plan/status/council/research-council skill/operations contract were read from
`main`; AGENTS and workbench instructions were read from exact PR #2; the
integration plan was read from exact PR #3. No concurrent writer or newer
operations head was found.

No source, feature, integration or pull-request ref was changed in this cycle.

## Actual specialist executions

### P1-I21A — systems integration synthesis

- Team / role: `systems_integration::synthesizer`
- Runtime ID: `/root/cycle202_topology_synthesis`
- Review window: approximately `2026-09-18T20:04:41Z–20:10:14Z`
- Mode: read-only; no writes, merges or cross-reviewer contact
- Verdict: `PASS_BOUNDED_STACK_TOPOLOGY` with
  `REJECT_PR131_AS_INTEGRATION_CARRIER`

Independent topology evidence:

- PR #131 tree: `e3cd73a3e8399aa102363e95cfd090a885342e7b`
- sole parent: exact main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- main -> PR #131: one ahead, zero behind; exactly 11 additive
  verification/manifest paths, `+1908/-0`
- PR #122 -> PR #131: diverged, PR #131 one ahead and 116 behind; merge base
  exact main
- PR #3 -> PR #131: diverged, PR #131 one ahead and 26 behind; merge base
  exact main
- PR #3 -> PR #122: PR #122 90 ahead, zero behind; PR #3 is already an
  ancestor of PR #122
- PR #1 and PR #2 are also ancestors of PR #122
- PR #131 changed-path overlap with PR #122: zero
- PR #131 changed-path overlap with PR #3: zero

The PR #131 contract expressly states `creates_integration_head:false`,
`changes_product_runtime:false` and `permits_merge:false`. It is a
verifier/evidence carrier, not an integration carrier.

Direct-ref mode can only name exact PR #122 head/tree. If governance requires an
explicit PR3-first carrier, a separate new commit is required with ordered
parents `[PR3, PR122]`, result tree exactly PR #122's
`89919990b20d6e9b3e9bd0a9bc3e201b67541f52`, and entirely fresh evidence.

### P1-I21B — independent adversarial challenge

- Team / role: `safety_ethics_governance::skeptic_red_team`
- Runtime ID: `/root/cycle202_integration_safety`
- Review window: approximately `2026-09-18T20:04:41Z–20:10:50Z`
- Mode: read-only; no errors, writes or cross-reviewer contact
- Verdict: `REJECT_BOUNDED_INTEGRATION_CONTRACT_SEMANTIC_CLOSURE`

The reviewer independently confirmed exact PR #131 identities and replayed its
exact test source locally: `16/16` PASS in 0.127 seconds. Existing all-zero
object, replaced-verifier and forged-`GITHUB_*` attacks reject as intended.

The following six semantic mutations were then reproduced against the exact
verifier parser and each remained `ACCEPTED_BY_SHAPE`:

1. Change `candidate_base.required_parents` so it no longer equals
   `[candidate_base.commit]`.
2. Change direct-ref review state to accepted, claim all evidence reusable,
   set `fresh_checks_required=false`, and add an inner acceptance flag.
3. Apply the equivalent promotion to two-parent mode.
4. Collapse or relabel retained negative evidence as accepted.
5. Erase unresolved dissent.
6. Erase falsification conditions.

Root cause was independently source-inspected by the lead assistant. Exact
`validate_contract_shape()` closes the top-level key set and the two topology
option names, but does not:

- bind `candidate_base.required_parents == [candidate_base.commit]`;
- close the inner direct-ref/two-parent schemas and non-promotional literals;
- validate the content/schema of negative evidence, dissent or falsification
  conditions.

Later verification consumes only selected required commit/tree/parent fields,
so those semantic promotions can survive while the top-level decision remains
nominally `REJECT`. A real-parent commit can therefore present a
self-consistent false base boundary.

PR #122's exact-head workflow state also remains mixed:

- Phase1 Bounded Closure run `35351675921`, job `105621050784`: FAILURE
- Phase1 Bounded Benchmark Closure run `35351675905`, job
  `105621050978`: FAILURE
- PR107 sidecar run `35351676012`: SUCCESS
- Unicode profile run `35351675927`: SUCCESS

The PR #131 verifier authenticates PR #122 object/tree/manifest identity but
does not execute, resolve or clear the two red historical workflow gates.

### P1-I21C — independent metrology replay

- Team / role: `metrology_verification::reproducibility_reviewer`
- Runtime ID: `/root/cycle202_integration_metrology`
- Mode: read-only; no writes or cross-reviewer contact
- Verdict: `PASS_BOUNDED_EXACT_REF_REPRODUCIBILITY` paired with
  `REJECT_EVIDENCE_TRANSFER_TO_NEW_INTEGRATION_HEAD`

Every canonical manifest row was independently compared with the complete,
untruncated recursive Git tree:

- main: 67/67; manifest blob `313c082e32e02303723a046d4b96dfaa5f59cc58`
- PR #3: 101/101; `fc16e9c1f2ef6f76a25165aede9e1ffa8dedecb5`
- PR #105: 638/638; `be35deb8913a6d8000a7bb885f1ff5ffdd5c2d2f`
- PR #106: 638/638; `7a95accf0bd751aea45b949af051096cc5d50c8a`
- PR #107: 640/640; `f8ff9b97a792576e46ebde5a9bd1f3cefe0f459e`
- PR #122: 643/643; `bfc825d769ed58c6bf098e85d72d375ec04601b7`

All rows were sorted, unique and exact across path/mode/blob/size, with zero
mismatches. Independent SHA-256 values matched the contract.

Cycle 201 exact-head execution evidence was rechecked:

- run/job `35384202762/105727148161`: `16/16 x2`, identical 32,463-byte
  receipts, SHA-256
  `43032754872fee588f6c0896d27cc146665bafb42b61a33e8c831a93a1b89b8e`
- run/job `35384202760/105727147975`: `57/57`
- artifact `10563770324`: ZIP SHA-256
  `08d7d8c155daf241c8319ed76b26ac68fe60bf4840bdd25e0982d520ca17a0f7`
- exact-input tar SHA-256
  `2dd01dca59450cc4e9e5d7a780307b910b22f6963c6cbc3e6ba227ba5e55eae9`

This proves exact-ref manifest/topology reproducibility. It does not transfer PR
#131 execution evidence to PR #122 functional execution or to any new merge
commit. Even a new merge with a byte-identical PR #122 tree requires fresh
exact-head CI, receipts and independent reviews.

## Decision, retained dissent and remediation

The exact PR #131 runtime packet remains safely non-authenticating and rejected,
and its repository/manifests/runtime inventory remain reproducible. The
integration contract is nevertheless rejected because its semantic schema is
not closed.

Retained topology conclusions:

- Synthesizer: direct exact PR #122 ref is topologically sufficient because
  PR #3/PR #1/PR #2 are already ancestors; PR #131 is not the carrier.
- Metrology: only exact PR #122-bound evidence can be reused in direct-ref mode;
  no evidence can transfer to a new integration commit.
- Safety: neither mode supports acceptance until semantic closure is repaired
  and the selected exact target receives fresh execution; PR #122's two red
  workflows remain unresolved negative gates.

Next remediation must be a fresh main-based PR #131 successor that:

1. binds `candidate_base.required_parents == [candidate_base.commit]` and
   resolves every parent object;
2. exact-closes the inner direct-ref and two-parent schemas and their
   non-promotional literals;
3. freezes negative evidence, dissent and falsification content or binds their
   immutable digests;
4. adds regressions for all six reproduced mutations;
5. retains Cycle 201 runtime closure and previous attacks unchanged;
6. runs fresh exact-head dedicated verification and repository gate followed
   by independent Safety and Metrology.

Only after that separate review should the council select and execute either a
fresh exact-PR122 direct-ref verification or a new two-parent integration
candidate. Historical assertions must not be weakened or relabelled.

## Unchanged gates

- Source bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`
- PR #131 authority: `NON_AUTHENTICATING`
- `main`, PR #122 and PR #131: unchanged
