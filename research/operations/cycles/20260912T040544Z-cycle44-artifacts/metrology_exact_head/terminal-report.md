# Cycle 44 Metrology exact-head reproducibility review

## Outcome

One actual task-scoped `metrology_verification::reproducibility_reviewer` execution independently reviewed draft PR #1 exact head `8d99f1dbeea805234e55cead1e66442d73bac401`. The bounded PNA repository-trust recovery passes reproducibility: exact code and durable inputs were authenticated, Safety's stored and novel matrices reproduced twice byte-identically, the safe-water output matched its stored golden exactly, and direct-head local software gates passed.

This clears only the bounded PNA Metrology dependency. It does **not** clear overall Vishnu, contract freeze, Mahesh physical progression, or Phase 1. The manifest's stale `authority.code_revision` semantics and the authoritative latest-main/remaining Phase 1 gates stay open. Repository authentication also does not authenticate the unavailable external scientific response bodies.

## Lifecycle and target authentication

- Durable start: operations commit `a1c3ba55c16a6f6a41ead8763e6b73766463edc0`; state blob `ecf6befa19ad51bd5ca8c2ee38f9cf496c4c9786`; receipt blob `7acd3a1c32082fc2710fde47ec170e5ac3a58fea`.
- Actual runtime reference: `/root/c44_metrology_exact_head`; run `20260912T042319Z-metrology-rem2-repro`; started `2026-09-12T04:23:19.295Z`.
- PR #1 remained open, draft, unmerged and unchanged at `8d99f1d...`; base remained `9a6265a...`.
- Eleven critical source/instruction/test files matched their exact remote Git blobs with zero mismatch.
- Cycle 43 implementation terminal (`c506d282...`), run manifest (`d229b951...`), changed-file inventory (`c62db9d...`) and command receipts (`055b1a45...`) matched immutable artifact commit `a1be54b...`. Its transient local `GIT-BLOBS` mirror differed from remote and was not used as authority.
- Durable Cycle 40 harness/source files matched remote blobs `ecd1afc9...` and `a916c0b2...`.
- Safety artifact commit `f568af8...`: **18/18 remote/local Git blobs matched** and **17/17 SHA-256 inventory entries verified**. Safety terminal blob `f93e6ff...` and run-manifest blob `1b4422aa...` matched.

## Independent double replay

- Immutable Cycle 40 matrix, run 1 and run 2: output SHA-256 `70faa3de...`, byte-identical to each other and Safety's stored output. **55/55 expected**: 52 rejects, 3 bounded accepts, 0 unsafe accepts, 0 false rejects.
- Cycle 44 Safety variants, run 1 and run 2: output SHA-256 `ea3c8b2e...`, byte-identical to each other and Safety's stored output. **23/23 expected**: 19 rejects, 4 bounded accepts, 0 unsafe accepts, 0 false rejects, 0 errors.
- Combined: **78/78 expected**, 71 rejects, 7 safe accepts, 0 unsafe accepts, 0 false rejects.

The immutable Cycle 40 receipt contains its historical head `8120f04...` and static `authenticated_files` metadata. It is accepted as a behavioral predecessor matrix, not as proof of current head identity; current identity was independently established through exact remote blobs and the Cycle 44 Safety matrix.

The exact repository-positive control reports provenance `PASS` only for the pinned repository bundle and remains evidence `FRONTIER`, isotope `UNRESOLVED`, nuclide `NOT_EVALUATED`, physical execution false. Legacy and mixed local controls remain provenance `NOT_EVALUATED` and evidence `SPECULATIVE`.

## Water and software gates

- Water evaluator run twice: SHA-256 `9eb47087...`; both outputs byte-identical to the stored golden. Boundary remains source transcription plus analytical accounting only.
- Quantities: 1 mol target; 18.0153 g conventional water mass; system enthalpy change -285.830 kJ; heat to surroundings 285.830 kJ; rounding residual 0.00002 g.
- Unknowns remain explicit: isotope composition, nuclide balance, kinetics/yield/purity, minimum electricity, upstream energy, equipment efficiency and external response-body bytes. Device false; no physical experiment or solver.
- Direct-head compile: PASS; affected tests **16/16 PASS**; full discovery **98/98 PASS**. One Starlette deprecation warning, no failure.
- GitHub run `34668760208`, job `103485943198`: compile and **98/98 tests PASS**. The run is associated with head `8d99f1d...`, while checkout used generated merge ref `bd74fe4...` merging that head into base `9a6265a...`; direct-head local tests provide the complementary exact-head evidence.

## Contradictions and gate judgment

`CON:C44:MANIFEST-CODE-REVISION:002` remains open. Manifest `authority.code_revision` names `8120f04...`, not `8d99f1d...`; the loader checks the field's hex shape but runtime authenticators do not consume it. External lifecycle/Git binding prevents a reproduced public-interface bypass, so bounded PNA behavior passes. However, the name can falsely suggest self-attestation of executing code and should block final contract/schema freeze until renamed to `source_review_revision` or explicitly documented and independently reviewed.

`CON:C44:SOURCE-TRUTH:003` remains a strict boundary. The repository bundle's bytes are authenticated; embedded CIAAW/NIST/W3C response bodies are still `EXPLICITLY_UNAVAILABLE`. No scientific truth claim is accepted.

`CON:C44:PHASE1-STATUS:006` remains gate-blocking. The exact status file is still `IN PROGRESS`, its CI/benchmark/latest-main boxes are unchecked, PR #1 is unmerged, and it lists unfinished evidence-backed adapters, direct claim-ledger integration, stable assumption/contradiction linkage, pathway generation, conservative resource/energy interface and contract freeze.

- Bounded PNA repository trust + Safety + Metrology: **PASS_BOUNDED**.
- Vishnu overall: **REJECT**.
- Contract freeze: **REJECT**.
- Mahesh: **DIGITAL_ONLY_NO_PHYSICAL_PROGRESSION**.
- Phase 1: **IN_PROGRESS**.
- Scientific claims accepted: **none**.

## Falsifiers and next action

Falsifiers include any invalid acceptance, valid-control rejection, replay byte drift, changed exact/durable Git blob, unavailable external body earning provenance `PASS`, water-golden drift, physical/device/energy promotion, moving target, or source substitution.

The next bounded source action is to resolve the manifest-field semantics in a separately versioned reviewable change, then independently challenge/replay the exact changed head. Overall Phase 1 work must also integrate and verify the remaining evidence/pathway/resource-energy interfaces on authoritative code; this review does not merge or promote them.

No source/test edit, merge, deployment, external contact, paid API, credential/billing/permission change or physical action occurred.
