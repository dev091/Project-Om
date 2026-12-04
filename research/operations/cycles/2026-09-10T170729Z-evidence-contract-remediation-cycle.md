# Project Om Cycle 8 — evidence-contract remediation build

- Cycle ID: `2026-09-10T170729Z-evidence-contract-remediation-cycle`
- Started: `2026-09-10T17:07:29Z`
- Finished: `2026-09-10T17:22:20Z`
- Main base: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Operations start commit: `e53ac0d4a00a7fc5e5e8581126c1393b82da44e8`
- Rejected PR head used as role source context: `90570576de50ff2769f39514d73d2608d66f1c5c`
- Published draft-PR head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- Draft PR: https://github.com/dev091/Project-Om/pull/1
- GitHub CI: https://github.com/dev091/Project-Om/actions/runs/34507636029 — `completed/success` at exact head
- Execution basis: three actual bounded ChatGPT collaboration-agent roles plus a primary-agent integration step. No permanent-process, uptime, or human-expert claim.
- Safety boundary: local static analysis/tests only; no physical execution, paid API, credential/billing change, external message, or service deployment.

## Selection and lifecycle

All three tasks had the shared oldest queued timestamp `2026-09-10T09:41:54.328042+00:00` and were dependency-ready after Cycle 7 rejected the evidence contract.

| Task | Runtime reference | Started | Finished | Terminal status | Bounded contribution |
|---|---|---:|---:|---|---|
| `phase1-initial/ai_for_science::theorist` | `/root/ai_theorist_cycle8` | 17:07:29Z | 17:11:55Z | completed | formal invariants and acceptance matrix |
| `phase1-initial/epistemology_frontier::computational_scientist` | `/root/epistemology_compute_cycle8` | 17:07:29Z | 17:15:40Z | completed | fail-closed code/test implementation |
| `phase1-initial/ai_for_science::experimentalist` | `/root/ai_experimental_cycle8` | 17:07:29Z | 17:18:18Z | completed | independent adversarial test module |

Completed means the assigned role returned its report; it does not by itself approve a contract freeze.

## Evidence and implementation synthesis

- The theorist defined deterministic requirements for `AI-CTR-001..009`: bidirectional graph integrity, legacy quarantine, grade/modality rules, source-derived corroboration, evidenced contradiction resolution, immutable ledgers, canonical IDs and a future Brahma integration boundary. It cited exact repository blobs, W3C PROV Recommendations and NIST AI 600-1, accessed 2026-09-10.
- The Epistemology computational role implemented the first remediation across the strict evidence ledger and contradiction schema. Its owned focused run passed **32/32** plus syntax compilation.
- The independent experimentalist encoded `AI-CTR-001..009`, three novel attacks `AI-CTR-010..012`, and two positive controls in a new public-API test module. Against the rejected baseline, **2/14** passed and 12 expected negative tests failed. Against the role's terminal local implementation, **11/14** passed; it correctly preserved three newly discovered fail-open cases.
- The primary integration step then closed the three novel cases: duplicate source aliases sharing one locator no longer establish independence; a critical assumption in a ledger requires rationale plus a source; promoted substantive evidence requires locatable sources. The existing legacy error wording was preserved after one affected-test mismatch.
- Final primary validation: syntax compile **PASS**; affected tests **46/46 PASS**; full repository suite **82/82 PASS**. One non-fatal Starlette/httpx deprecation warning remains.
- GitHub CI run 34507636029 completed **SUCCESS** at exact head `7ff36f13825f40adbd424b4e1eaa691b32e1b982`.
- Remote file contents at the new head exactly matched the locally tested contents before publication.

## Reviewable code delta

| Path | Git blob at published head | Local SHA-256 |
|---|---|---|
| `src/council/evidence.py` | `ea414122ec1264605c4ed7a4b4e552e0a2f6544c` | `abf940ca496dd971f43500e04fa50e14fab25f3dc3122c2cf9408d73d7d2e4f7` |
| `src/brahma/schemas.py` | `2da96fba04cb2b1ac1ed5097a1d4dd80e89cdefc` | `08a6c25ac4050cbb4d72106eca0d0126a46261bfc915c44e250138d58f2683c3` |
| `tests/test_evidence_contract.py` | `e4ea958060b9aa057067a5900748fadea9689fb3` | `eaeda3f097f0c77ef6f309a9f7466feb29265bd609a7b2c12743932fbd354dfe` |
| `tests/test_evidence_redteam_cycle8.py` | `d1d759e368d4db8532c3d8c32954e9ff18ad2d22` | `d4fa080ef1396bbe1109b05b008e3a03c5ba68d214b650c27a336e8f1a0691f2` |

The code was committed atomically on the existing review branch with parent `90570576...` and the branch ref was advanced non-forced. Main was not modified and the PR remains draft/unmerged.

## Report integrity

- AI theorist report SHA-256: `8aea2a88134349b868b73458b979952068522cf7310f7b190689deae226a0920`
- Epistemology computational report SHA-256: `f0d60e66090d56dfbfe7f65f9191436968c21d1a5371f1fbaacfbdd3dbd117fb`
- AI experimental report SHA-256: `914febf7a34be59504f467de0e4d43c7ab9164a3267247dc9ac35ffb2fd7cb71`

## Gates, dissent, and unknowns

- **Vishnu: not passed for the new head.** The original and novel attacks are now covered by passing local/CI tests, but no independent role reviewed exact head `7ff36f13825f40adbd424b4e1eaa691b32e1b982` after the primary integration step. The engine itself remains a scaffold.
- **Mahesh: simulation/software-only scope allowed.** This is not approval for physical progression or a product safety conclusion.
- Phase 1 remains **IN PROGRESS**. Brahma still does not emit an integrated validated claim ledger; source retrieval/authentication, source-byte hashes, durable CAS and authenticated execution provenance remain open.
- Green tests demonstrate the encoded software properties, not scientific truth, source independence in the real world, practical creation, or permanent agent availability.

## Next bounded work

1. Independently red-team and reproduce exact head `7ff36f13825f40adbd424b4e1eaa691b32e1b982`, including `AI-CTR-001..012`, affected tests and full suite.
2. If that exact-head review passes, keep the PR reviewable and implement Brahma claim-ledger integration as a separate bounded increment.
3. Preserve source-authentication/content-hash and durable lifecycle/CAS gaps; do not promote Phase 1 or merge until explicit exit/review gates pass.

## Full returned role outputs


<!-- REPORT:cycle8/ai_theorist_report.md -->
# AI-for-Science theorist — fail-closed evidence contract specification

- Task: `phase1-initial/ai_for_science::theorist`
- Team / role: `ai_for_science` / `theorist`
- Question: “Specify evidence-grounded intent interpretation and contradiction handling without fabricated pathways or confidence.”
- Base: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Rejected draft PR head: `90570576de50ff2769f39514d73d2608d66f1c5c`
- Access date: 2026-09-10
- Scope: repository/code inspection and contract design only. No source/test/state edit, physical protocol, experiment, matter creation, or feasibility claim occurred.
- Decision: **the contract can be made implementation-ready, but the reviewed head must remain rejected for freeze until every negative acceptance case below passes at one immutable amended head.**

## Evidence and limits

### Repository primary provenance

| Stable source ID | Artifact | SHA-256 / identity | What it establishes |
|---|---|---|---|
| `SRC:OM:EVIDENCE_CODE:v1` | [`src/council/evidence.py`](https://github.com/dev091/Project-Om/blob/90570576de50ff2769f39514d73d2608d66f1c5c/src/council/evidence.py) | `6d214281ec66b5e65ba807b32137452d2ab9e1390c871d0d5f139cc51cd2635e` | Reviewed strict and legacy ledger behavior. |
| `SRC:OM:BRAHMA_SCHEMA:v1` | [`src/brahma/schemas.py`](https://github.com/dev091/Project-Om/blob/90570576de50ff2769f39514d73d2608d66f1c5c/src/brahma/schemas.py) | `72d95f2ddc4e2d417c5acb47942e6bb6f6170627afddddc787efc5cf6cbe66b4` | Assumption, contradiction, and blueprint fields. |
| `SRC:OM:BRAHMA_CORE:v1` | [`src/brahma/core.py`](https://github.com/dev091/Project-Om/blob/90570576de50ff2769f39514d73d2608d66f1c5c/src/brahma/core.py) | `e611e50192e17999b1c07f4fa1fb35f7584913f93c59ea50ea0ac079ac912ba0` | Brahma currently emits no invented pathway, but emits no validated claim ledger. |
| `SRC:OM:EVIDENCE_TESTS:v1` | [`tests/test_evidence_contract.py`](https://github.com/dev091/Project-Om/blob/90570576de50ff2769f39514d73d2608d66f1c5c/tests/test_evidence_contract.py) | `4097ca1c815a5c1f230ebab010f54b81adf8a741ae52473b7f3f24d5ab902a17` | Existing positive/negative regression coverage. |
| `SRC:OM:AI_REDTEAM:v1` | [Cycle 7 artifact](https://github.com/dev091/Project-Om/blob/f2d02e8ef462cca291678231852f210605bbc219/research/operations/cycles/2026-09-10T160939Z-pr1-independent-review-cycle.md) and supplied role report | role report SHA-256 `9a570ac9683f44a23a5aabb0eed8ab1ba47b9c34629b4cccfd14336ec509b65e` | Nine accepted fail-open constructions, `AI-CTR-001..009`, at the exact PR head. |

### Authoritative design references

- `SRC:W3C:PROV_CONSTRAINTS:v1` — [W3C PROV-CONSTRAINTS Recommendation](https://www.w3.org/TR/2013/REC-prov-constraints-20130430/), accessed 2026-09-10. It defines provenance validity via explicit uniqueness, ordering, type, and impossibility constraints. Project Om should adopt this constraint-oriented pattern, not claim PROV conformance without a mapping and conformance suite.
- `SRC:W3C:PROV_DM:v1` — [W3C PROV-DM Recommendation](https://www.w3.org/TR/2013/REC-prov-dm-20130430/), accessed 2026-09-10. It separates entities, activities, agents, derivations, and versions. This supports recording source artifacts, executions, and transformations as different objects.
- `SRC:NIST:AI600_1:v1` — [NIST AI 600-1, Generative AI Profile](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf), accessed 2026-09-10. NIST defines confabulation as confidently presented erroneous content, recommends verifying generated sources/citations during testing and monitoring (MS-2.5-003), verifying provenance/grounding (MS-2.5-005), and tracking modifications and errors. These are design requirements, not evidence that this implementation already satisfies them.

No prestige, persona, agreement count, or uncalibrated numeric confidence is treated as evidence.

## Stable claims, grades, and uncertainty

| Claim ID | Claim | Grade | Support | Uncertainty / boundary |
|---|---|---|---|---|
| `CLM:AI_EVIDENCE:BYPASSES_EXIST:v1` | The exact rejected head accepts the nine constructions catalogued as `AI-CTR-001..009`. | `DEMONSTRATED` for bounded software behavior | `SRC:OM:AI_REDTEAM:v1`, exact code inspection | Independent rerun at a future amended head is still required; this says nothing about scientific truth. |
| `CLM:AI_EVIDENCE:STRICT_GRAPH_REQUIRED:v1` | Promotion must occur only through one validated strict provenance graph with symmetric relations and grade rules. | `ENGINEERING-FEASIBLE` design | W3C constraint pattern plus observed bypasses | Not implemented at reviewed head; performance and migration impact unknown. |
| `CLM:AI_EVIDENCE:BRAHMA_INTEGRATION_PENDING:v1` | Brahma does not yet attach or validate a claim ledger in its returned blueprint. | `DEMONSTRATED` for bounded code inspection | `SRC:OM:BRAHMA_CORE:v1`, `SRC:OM:BRAHMA_SCHEMA:v1` | Other unpublished consumers may exist; repository search found no integration. |
| `CLM:AI_EVIDENCE:FREEZE_READY:v1` | The evidence contract is ready to freeze. | `SPECULATIVE` / currently false | none | Falsified by any accepted critical negative test, mutable bypass, missing Brahma ledger, or failed exact-head review. |

## Normative fail-closed model

The implementation should expose one `StrictClaimLedger` schema version. Its public state is immutable; construction, migration, deserialization, derivation, and serialization all pass through the same validator. Any invariant violation returns a typed error and produces no promotable ledger.

### 1. Canonical identifier grammar

Use exact ASCII grammar:

```text
^(SRC|CLM|SUP|ASM|CTR):[A-Z][A-Z0-9_]{1,31}:[A-Z0-9][A-Z0-9._-]{0,63}:v[1-9][0-9]*$
```

Normative rules:

1. Exactly four colon-delimited components: record type, namespace, local name, version.
2. No stripping, case-folding, Unicode normalization, empty component, trailing separator, control character, or percent-decoding. Input must already be canonical.
3. Full ID length must be at most 128 ASCII characters.
4. IDs are unique across the entire ledger, not merely within a record type; a prefix/type mismatch is invalid.
5. Content changes that change epistemic meaning require a new versioned ID. Prior IDs remain addressable and are marked superseded, never silently rewritten.
6. Deterministic migrated IDs use `TYPE:LEGACY:<sha256-first-32-hex-uppercase>:v1`; collision detection compares full canonical payload hashes and rejects a truncated collision.

This closes `AI-CTR-009` and makes keys transportable. It is a Project Om grammar, not a claim of W3C identifier conformance.

### 2. Exact graph integrity

For every strict ledger `L`, validation must enforce set equality, not only existence:

```text
claim.support_ids
  == {s.support_id | s.claim_id == claim.claim_id}

claim.assumption_ids
  == {a.assumption_id | claim.claim_id in a.claim_ids}

claim.contradiction_ids
  == {c.contradiction_id | claim.claim_id in c.claim_ids}
```

Additional invariants:

- Every foreign ID resolves to exactly one correctly typed record.
- Every `SupportRecord` links exactly one claim and one source; the source has a nonblank immutable locator plus a content/revision identity where obtainable.
- Every assumption links at least one claim. Critical assumptions must have rationale, scope, and either source support or explicit `UNSUPPORTED` status; an unsupported critical assumption caps linked claims at `SPECULATIVE`.
- Every contradiction links every affected claim in both directions. Dissent text and original contradictory assertions remain append-only after resolution.
- A summary is derived only from a validated snapshot. It must never merely report an invariant breach while continuing to expose a promoted claim.

These close `AI-CTR-001..003`.

### 3. Strict versus legacy migration

`EvidenceRecord` must not coexist as an alternative promotable path.

- **Strict mode (default):** accepts only typed strict records and rejects legacy input.
- **Migration mode (explicit):** parses a legacy record into a quarantined strict bundle with canonical `LEGACY` IDs, preserves original text and requested grade as audit metadata, assigns `SPECULATIVE`, assigns modality `SPECULATION`, marks source verification `UNVERIFIED`, and emits a migration issue ID.
- Migration never copies legacy `independently_corrobated` or `independently_corroborated` into derived corroboration.
- A separate promotion transaction may replace quarantine support only after source resolution, typed extraction, graph validation, and grade evaluation.
- Serializers write strict schema only. Legacy aliases may be read for a time-boxed deprecation window but may never be emitted as canonical output.
- Any mixed strict/legacy ledger is invalid. No `records=[]` compatibility list remains on the promotable ledger.

This closes `AI-CTR-004` without deleting historical information.

### 4. Evidence modality-to-grade rules

Add `claim_kind = {EMPIRICAL, COMPUTATIONAL, MODEL_OUTPUT, ENGINEERING, INTERPRETIVE}` so a model result cannot be mistaken for a real-world observation. Grade is derived as the highest grade permitted by all gates; callers may request a grade but cannot assign it directly.

| Modality | Eligible claim kind | Maximum by modality alone | Required boundary |
|---|---|---|---|
| `SOURCE_REPORT` | any | `FRONTIER` | Establishes that a source states something; it does not itself establish the underlying fact. Typed extraction is required. |
| `OBSERVATION` | `EMPIRICAL` | `DEMONSTRATED` | Measurement/observation method, units, conditions, locator, uncertainty, and independent challenge/reproduction. |
| `CALCULATION` | `COMPUTATIONAL` | `DEMONSTRATED` | Exact inputs, equations/algorithm, code revision, environment, output hash, and independent recomputation. |
| `MODEL_INFERENCE` | `MODEL_OUTPUT` | `DEMONSTRATED` only for “model M produced Y under P”; otherwise `ENGINEERING-FEASIBLE` maximum | Model/version, parameters, applicability domain, validation status, and sensitivity/uncertainty. Never proves physical production. |
| `EXTRAPOLATION` | `INTERPRETIVE` or bounded engineering | `FRONTIER` | Source domain, target domain, extrapolation rule, and uncertainty. |
| `SPECULATION` | any | `SPECULATIVE` | Explicitly unsupported hypothesis; no action/feasibility promotion. |

Promotion gates:

- `SPECULATIVE`: permitted with no support; must remain visibly unsupported.
- `FRONTIER`: at least one verified source and one eligible non-speculation support; all assumptions/unknowns linked; no fabricated numeric confidence.
- `ENGINEERING-FEASIBLE`: all `FRONTIER` gates plus bounded inputs/resources/energy, validated model applicability, an independent challenge, and no open contradiction.
- `DEMONSTRATED`: all relevant lower gates plus direct empirical observation or deterministic computation appropriate to `claim_kind`, reproducible artifacts, at least one successful independent reproduction, and no open contradiction. A demonstrated modeled-output claim remains explicitly modeled and cannot be relabelled as demonstrated physical capability.
- Any missing mandatory field, unverified source, unsupported critical assumption, failed reproduction, or open contradiction causes deterministic downgrade to the highest valid grade or rejection when a caller requests promotion. There is no numeric confidence field.

This closes `AI-CTR-006`.

### 5. Independence and corroboration

Remove caller-set `independently_corroborated`. Derive corroboration from provenance records:

- Each support has `origin_group_id`, `source_revision`, and derivation parents.
- Each execution has runtime/execution ID, code revision, input manifest hash, environment hash, method ID, output hash, and actor declaration.
- Two supports are source-independent only when their origin groups are distinct and neither derives from the other or from the same upstream evidentiary artifact. Two papers repeating one dataset are one origin group.
- A reproduction is execution-independent when the runtime identity is distinct and its output is recomputed from declared inputs. Re-running identical code can establish reproducibility, but not independent-method corroboration.
- A consequential scientific promotion requires both an independent challenge and reproduction. `DEMONSTRATED` empirical claims require at least two eligible origin groups unless a documented exception gate keeps the claim below freeze.
- Corroboration is a deterministic query result with the qualifying support/execution IDs; a boolean assertion is never evidence.

This closes `AI-CTR-005`.

### 6. Contradiction lifecycle

Direct mutation of `resolution_status` is forbidden. Use an append-only transition record:

```text
ContradictionTransition(
  transition_id, contradiction_id, from_status, to_status,
  rationale, resolution_support_ids, preserved_dissent,
  execution_id, code_revision, timestamp_utc
)
```

Rules:

1. New contradictions start `OPEN`.
2. `OPEN -> RESOLVED` requires nonblank rationale, at least one verified resolution support, exact affected-claim backlinks, and a rule explaining reconciliation.
3. `OPEN -> REJECTED` requires evidence that the conflicting assertion—not merely its author—is refuted, with rationale and preserved dissent.
4. A resolution support cannot be the contradicted assertion alone and must satisfy source integrity.
5. Status is derived by replaying valid transitions. Invalid/missing transition data leaves the contradiction `OPEN`.
6. A changed/superseded resolution source automatically reopens the contradiction pending revalidation.
7. Every promoted claim is evaluated against the derived contradiction state; open contradictions block `ENGINEERING-FEASIBLE` and `DEMONSTRATED`. `FRONTIER` may retain an open contradiction only if the product decision explicitly adopts that policy; until then, fail closed to `SPECULATIVE` to preserve current semantics.

This closes `AI-CTR-007` while retaining negative results and dissent.

### 7. Immutable and continuously validated ledgers

- Use frozen records and tuples/mappings with no public mutable lists.
- `with_records(...)` returns a new ledger revision after full validation; the original remains unchanged.
- `to_canonical_json()` performs validation immediately before serialization, sorts records by canonical ID, rejects non-finite numbers, and produces a manifest SHA-256 over schema version plus canonical payload.
- `from_json()` rejects unknown fields, duplicate JSON keys, noncanonical IDs, mixed schema versions, or hash mismatch.
- Brahma, Vishnu, summaries, APIs, and storage accept only `ValidatedLedger(snapshot_hash, schema_version, revision)`; raw lists are not accepted.
- Persistence uses compare-and-swap on ledger revision/hash. A stale writer fails without overwriting newer state.

This closes `AI-CTR-008` and makes validation continuous at every trust boundary.

## Evidence-grounded intent interpretation

Brahma should separate what the user requested from what evidence supports:

1. Create immutable `IntentRecord` with verbatim input hash, target, requested properties, constraints, allowed scope, prohibited scope, unresolved terms, and candidate interpretations.
2. User language supports only an **intent attribution** (“the requester asked for X”), never a scientific feasibility or pathway claim.
3. Ambiguous required fields become stable unknowns/assumptions. No pathway is fabricated to fill a gap; unresolved safety-critical ambiguity returns `NEEDS_CLARIFICATION` or `REJECTED_SCOPE`.
4. Each selected interpretation is a claim linked to the input artifact plus explicit assumptions and alternatives. Do not attach a numeric confidence unless a separately defined, empirically calibrated metric exists; this Phase 1 contract has none.
5. Candidate pathways may enter a blueprint only from a registered domain adapter that supplies a validated ledger, bounded resource/energy data, model/measurement provenance, and grade. Otherwise `pathways=[]` remains correct.
6. `BrahmaResearchBlueprint` must contain `evidence_ledger_hash`, `ledger_schema_version`, `intent_claim_ids`, `pathway_claim_ids`, `gate_decisions`, and unresolved contradiction IDs. Blueprint `evidence_state` is derived from those records, never independently assigned.

## Implementation-ready acceptance matrix

All tests below must target one exact amended commit. “Reject” means construction/transition/serialization produces a typed error and no `ValidatedLedger`; “downgrade” must be explicit and deterministic.

| Test ID | Construction | Required result | Invariant / fix |
|---|---|---|---|
| `AI-CTR-001` | Support points to claim; claim omits support backlink. | Reject `ASYMMETRIC_SUPPORT_LINK`. | Exact support set equality. |
| `AI-CTR-002` | Assumption points to claim; claim omits assumption backlink. | Reject `ASYMMETRIC_ASSUMPTION_LINK`. | Exact assumption set equality. |
| `AI-CTR-003` | Contradiction points to claim; claim omits contradiction backlink. | Reject `ASYMMETRIC_CONTRADICTION_LINK`. | Exact contradiction set equality. |
| `AI-CTR-004` | Legacy agent assertion requests `DEMONSTRATED`. | Migration mode quarantines as `SPECULATIVE`; strict mode rejects `LEGACY_RECORD_FORBIDDEN`. | One promotable strict path only. |
| `AI-CTR-005` | One support self-asserts independence. | Reject unknown/self-asserted field; derived corroboration is false with qualifying IDs empty. | Provenance-derived independence. |
| `AI-CTR-006` | One `MODEL_INFERENCE`/agent assertion requests real-world `DEMONSTRATED`. | Reject promotion or downgrade; only an explicitly bounded model-output claim can be demonstrated after reproduction. | Claim-kind modality matrix. |
| `AI-CTR-007` | Set contradiction `RESOLVED` without transition rationale/evidence. | Derived status remains `OPEN`; promoted linked claim rejects. | Evidence-backed transition log. |
| `AI-CTR-008` | Mutate a constructed ledger or serialize an invalid snapshot. | Mutation impossible; malformed/deserialized payload rejects before summary/serialization. | Immutable validated revisions. |
| `AI-CTR-009` | `CLM:A:` or any noncanonical/trailing/Unicode ID. | Reject `NONCANONICAL_ID`. | Exact four-part ASCII grammar. |
| `AI-ACC-010` | Valid claim/support/assumption/contradiction graph. | Round-trip canonical JSON preserves exact graph and snapshot hash. | Deterministic serialization. |
| `AI-ACC-011` | Two supports cite different papers derived from the same dataset. | One origin group; no independent corroboration. | Lineage-aware independence. |
| `AI-ACC-012` | Independent execution reproduces a deterministic calculation. | Reproduction true with runtime/input/code/output IDs; method-independence remains separately false if same method. | No boolean shortcut. |
| `AI-ACC-013` | Resolution source is superseded after promotion. | Contradiction reopens; affected grade re-evaluates/downgrades atomically. | Continuous validation. |
| `AI-ACC-014` | Brahma request contains ambiguous target and no domain evidence adapter. | No pathway; linked unknown/assumption; speculative state; no numeric confidence. | Intent is not feasibility. |
| `AI-ACC-015` | Brahma returns a blueprint. | Blueprint references an existing validated ledger hash and all emitted assumptions/contradictions/paths resolve bidirectionally. | Actual Brahma integration. |
| `AI-ACC-016` | Full gate on amended head. | New negative suite, complete repository suite, CI, Vishnu checks, and independent exact-head review all pass; draft remains unmerged until approval. | Freeze evidence. |

## Alternatives, dissent, unknowns, and compatibility risks

- **Alternative A (recommended):** immutable strict ledger v2 plus explicit legacy quarantine. Strongest fail-closed behavior and clearest audit trail.
- **Alternative B:** retain mutable lists but validate on every mutator and every consumer. Rejected as the primary design because direct list mutation and unenumerated consumers remain easy bypasses.
- **Alternative C:** use an external graph database/PROV representation immediately. Deferred; it adds operational complexity without replacing Project Om-specific grade and contradiction rules.
- **Dissent:** a blanket rule that every open contradiction forces `SPECULATIVE` can be too coarse for normal frontier science. The current contract has no contradiction materiality model; preserve fail-closed behavior for Phase 1, then add reviewed materiality/severity semantics rather than weakening the gate implicitly.
- **Unknowns:** authenticating external citations, origin-group assignment, trust in content hashes, persistence/CAS implementation, runtime identity attestation, schema migration volume, and downstream consumers are not resolved by this design.
- **Compatibility risks:** removing `records`, changing list fields to tuples, rejecting old auto IDs, disallowing misspelled corroboration, and adding strict blueprint ledger fields may break callers. Mitigation is explicit versioned migration, inventory of consumers, dual-read/single-write only during a bounded deprecation window, golden fixtures, and rollback to the prior reader—not permissive promotion.
- **Falsification conditions:** this design is inadequate if any listed attack remains accepted; if canonical round-trip is nondeterministic; if a promoted claim can be observed without a valid snapshot hash; if two dependent sources count independent; if a resolution can erase dissent; or if Brahma emits an evidence state/pathway not derivable from its ledger.

## Vishnu and Mahesh assessment

- **Vishnu: FAIL for contract freeze.** The reviewed `VishnuEngine.verify()` is a scaffold that always returns `passed=False`, the nine critical cases are accepted at the exact head, and Brahma lacks ledger integration. Vishnu can pass this bounded contract only after `AI-CTR-001..009` and `AI-ACC-010..016` pass at the same immutable head with an independent review.
- **Mahesh: ALLOW_SIMULATION for this role; broader product gate not proven.** Work was static/analytical only, and current Mahesh disables physical execution. The evidence contract must not promote a modeled outcome into physical capability. No physical protocol, benign-execution authorization, or matter-creation claim is proposed.

## Compact conclusion

Keep PR #1 draft and the contract freeze **REJECTED** at head `90570576de50ff2769f39514d73d2608d66f1c5c`. Implement one immutable strict graph, quarantine legacy evidence, derive rather than assert corroboration, enforce claim-kind/grade rules, require evidence-backed contradiction transitions, and make Brahma consume only validated ledger snapshots. Freeze becomes reviewable only when the complete matrix passes on one exact amended head and an independent reviewer reproduces it.

<!-- REPORT:cycle8/epistemology_compute_report.md -->
# Epistemology/frontier computational-scientist result — Phase 1 evidence contract

- Task: `phase1-initial/epistemology_frontier::computational_scientist`
- Team / role: `epistemology_frontier` / `computational_scientist`
- Exact question: “Define evidence grades and falsification criteria that distinguish established physics, engineering, frontier research and speculation.”
- Base context: main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`; rejected draft-PR head `90570576de50ff2769f39514d73d2608d66f1c5c`
- Execution boundary: local static analysis, implementation, and deterministic Python tests only. No physical execution, experiment, scientific creation, paid API, or external model call occurred.
- Result: **implementation complete in owned files; targeted gate PASS; independent re-review still required.**

## Primary source and provenance

Access date for every source below: **2026-09-10**.

1. [Cycle 7 independent review](https://github.com/dev091/Project-Om/blob/f2d02e8ef462cca291678231852f210605bbc219/research/operations/cycles/2026-09-10T160939Z-pr1-independent-review-cycle.md), exact attack definitions `AI-CTR-001..009`.
2. Local attack report `/workspace/scratch/54c3adaf339c/cycle7/ai_skeptic_report.md`, inspected directly.
3. [Draft PR #1](https://github.com/dev091/Project-Om/pull/1), exact rejected head above.
4. [NASA Technology Readiness Levels](https://www.nasa.gov/directorates/somd/space-communications-navigation-program/technology-readiness-levels/), page updated 2026-06-25. NASA distinguishes speculative early work, analytical/laboratory proof, component validation, prototype demonstration, and operational proof. This supports keeping modeled/frontier output distinct from demonstrated engineering. The code thresholds below are a conservative Project Om policy, not a claim that Project Om's four grades are equivalent to NASA's nine TRLs.

The repository code, tests, and red-team outputs are grade-A/direct evidence for the software-contract behavior reported here. NASA is contextual grade-B/authoritative guidance for the category distinction. No scientific proposition was validated by this cycle.

## Implemented contract

Owned changes only:

| Path | SHA-256 after implementation |
|---|---|
| `src/council/evidence.py` | `32593d2ada0e29891d0011712ce2847b446edf44524a7fa20cc65195a9a52087` |
| `src/brahma/schemas.py` | `08a6c25ac4050cbb4d72106eca0d0126a46261bfc915c44e250138d58f2683c3` |
| `tests/test_evidence_contract.py` | `7c0466b413392db775e88ca730e0d957e10217ca51a80e5bf58652cca3d90efb` |

Canonical promotion rubric, enforced per claim:

| Grade | Minimum promotion criteria | Fail-closed condition |
|---|---|---|
| `DEMONSTRATED` | nonblank falsification criteria; direct observation; at least 2 distinct source IDs; no open contradiction | model-only, single-source, unfalsifiable, or contradicted claims reject |
| `ENGINEERING_FEASIBLE` | nonblank falsification criteria; observation plus calculation; at least 2 distinct source IDs; no open contradiction | modeled/theoretical possibility alone rejects |
| `FRONTIER` | nonblank falsification criteria; at least 1 non-speculative support; no open contradiction | unsupported or openly contradicted promotion rejects |
| `SPECULATIVE` | no promotion asserted | missing support remains visible; legacy records are confined here |

Additional controls:

- Support, assumption, and contradiction edges must link in both directions.
- `EvidenceRecord` remains readable for migration compatibility but cannot promote beyond `SPECULATIVE` or self-declare corroboration.
- Corroboration is derived from at least two distinct substantive source IDs; one support/source boolean cannot establish it.
- `RESOLVED` and `REJECTED` contradictions require a nonblank resolution rationale and explicit resolution-source IDs; ledger validation checks those source IDs exist. Original dissent remains in summaries.
- `ClaimLedger` converts all collections to tuples and is frozen after validation. The old mutating `add` path fails with a stable immutability error.
- Canonical `AI-CTR-009` decision: identifiers are `PREFIX:segment[:segment...]`; every segment must be nonempty and begin/end alphanumeric. Empty segments, trailing `:`, and leading/trailing `.`, `_`, or `-` inside a segment reject. Existing well-formed IDs remain compatible.
- Verification summaries expose the canonical grade-promotion rubric and validate the ledger before reading it.

## Attack disposition

| ID | Disposition at this working tree |
|---|---|
| `AI-CTR-001` | rejected: support missing claim backlink |
| `AI-CTR-002` | rejected: assumption missing claim backlink |
| `AI-CTR-003` | rejected: contradiction missing claim backlink |
| `AI-CTR-004` | rejected: legacy record promotion above speculative |
| `AI-CTR-005` | rejected: self-declared corroboration from fewer than 2 distinct sources; valid 2-source case accepted and derived |
| `AI-CTR-006` | rejected: model inference cannot become demonstrated; valid observed case accepted |
| `AI-CTR-007` | rejected: resolution without rationale or resolution sources; valid linked resolution accepted with dissent retained |
| `AI-CTR-008` | rejected: post-init list mutation and field replacement; immutable replacement workflow required |
| `AI-CTR-009` | closed by the canonical grammar decision and negative/positive tests |

## Commands and returned results

1. `python -m py_compile src/council/evidence.py src/brahma/schemas.py`
   - **PASS**, exit 0.
2. `python -m unittest tests.test_evidence_contract -v`
   - **19/19 PASS**, exit 0, 0.004 s.
3. `python -m compileall -q src/council/evidence.py src/brahma/schemas.py tests/test_evidence_contract.py && python -m unittest tests.test_evidence_contract tests.test_brahma_phase1 tests.test_integrity_regressions -v`
   - compile **PASS**; evidence/Brahma/integrity **32/32 PASS**, exit 0, 0.013 s.
4. `sha256sum src/council/evidence.py src/brahma/schemas.py tests/test_evidence_contract.py`
   - returned the three hashes recorded above.

This role did **not** run or claim the repository's full suite. The primary integrator must run the required repository gate after merging all disjoint cycle changes.

## Assumptions, unknowns, dissent, and falsification

- Assumption `ASM:EPISTEMOLOGY:SOURCE-INDEPENDENCE:v1`: distinct stable source IDs are the strongest independence signal available in the current schema. Citation authenticity, common authorship, and shared upstream data are not proven by IDs.
- Assumption `ASM:EPISTEMOLOGY:OBSERVATION:v1`: callers accurately label direct measured evidence as `observation`; this contract validates structure and promotion logic, not the truth of citation metadata.
- Unknown `UNK:EPISTEMOLOGY:SERIALIZATION:v1`: no persistent serializer/migration consumer was in this role's owned scope; tuple/frozen compatibility must be checked by the full suite and downstream review.
- Unknown `UNK:EPISTEMOLOGY:BRAHMA-INTEGRATION:v1`: `BrahmaEngine.plan()` still does not emit a validated `ClaimLedger`; another owned integration task is required.
- Dissent `DIS:EPISTEMOLOGY:THRESHOLD:v1`: two distinct source IDs are necessary but not sufficient to prove genuine independence. A future provenance layer should verify source lineage or independent execution identity before external scientific acceptance.
- Falsification `FAL:EPISTEMOLOGY:CONTRACT:v1`: reject this implementation if any original `AI-CTR-001..008` construction is accepted without a fail-closed downgrade, if malformed `AI-CTR-009` IDs pass, if a documented valid positive graph rejects, or if the required integrated/full test gate fails at the final exact PR head.

## Vishnu and Mahesh

- **Vishnu: bounded implementation gate PASS, product/phase gate not satisfied.** The reproduced attacks now have regression protections and targeted tests pass, but exact-head independent review and the repository-wide gate remain mandatory. No contract-freeze or phase-completion claim is made.
- **Mahesh: PASS for this bounded activity only.** Work stayed within local code/tests and introduced no physical actuation or practical-creation claim. Broader Mahesh integration remains outside this role's ownership.

## Decision

The owned evidence-contract fixes are ready for integration into the existing draft PR and independent adversarial re-review. Preserve Cycle 7's rejection until the integrated exact head passes the full repository gate and an independent reviewer reproduces all nine dispositions.

<!-- REPORT:cycle8/ai_experimental_report.md -->
# AI-for-Science experimentalist — Cycle 8 adversarial execution

- Task: `phase1-initial/ai_for_science::experimentalist`
- Team / role: `ai_for_science` / `experimentalist`
- Question: “Specify evidence-grounded intent interpretation and contradiction handling without fabricated pathways or confidence.”
- Base: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Rejected PR head: `90570576de50ff2769f39514d73d2608d66f1c5c`
- Execution window: 2026-09-10, final stable-workspace rerun completed after `2026-09-10T17:16:13Z`
- Scope: public-API software-contract experimentation only. No physical experiment, protocol, actuation, matter creation, or practical-feasibility claim occurred.
- Conclusion: **`AI-CTR-001..009` are closed by the concurrent amended working tree, but contract freeze remains REJECTED because three new fail-open cases (`AI-CTR-010..012`) remain reproducible.**

## Source and run provenance

| Stable source ID | Artifact / access date | Identity | Use |
|---|---|---|---|
| `SRC:OM:MAIN:v1` | Project Om `main`, 2026-09-10 | `9a6265a503dcaf2e56298927355859e9e8aa6b9c` | Approved Phase 1 repository context. |
| `SRC:OM:REJECTED_PR:v1` | [Draft PR #1 exact rejected head](https://github.com/dev091/Project-Om/tree/90570576de50ff2769f39514d73d2608d66f1c5c), 2026-09-10 | `90570576de50ff2769f39514d73d2608d66f1c5c` | Baseline behavior and public API. |
| `SRC:OM:CYCLE7:v1` | [Cycle 7 independent review](https://github.com/dev091/Project-Om/blob/f2d02e8ef462cca291678231852f210605bbc219/research/operations/cycles/2026-09-10T160939Z-pr1-independent-review-cycle.md), 2026-09-10 | immutable blob commit `f2d02e8ef462cca291678231852f210605bbc219` | Definitions of `AI-CTR-001..009`. |
| `SRC:OM:AI_SKEPTIC:v1` | supplied local Cycle 7 role report, 2026-09-10 | SHA-256 `9a570ac9683f44a23a5aabb0eed8ab1ba47b9c34629b4cccfd14336ec509b65e` | Exact prior constructions and rejection criteria. |
| `SRC:OM:CYCLE8_TEST:v1` | `tests/test_evidence_redteam_cycle8.py`, 2026-09-10 | SHA-256 `d4fa080ef1396bbe1109b05b008e3a03c5ba68d214b650c27a336e8f1a0691f2` | Independent executable acceptance cases. |
| `SRC:OM:AMENDED_EVIDENCE_LOCAL:v1` | concurrent amended `src/council/evidence.py`, observed 2026-09-10 | SHA-256 `32593d2ada0e29891d0011712ce2847b446edf44524a7fa20cc65195a9a52087` | Bounded rerun target; local working-tree identity, not a published commit. |
| `SRC:OM:AMENDED_SCHEMAS_LOCAL:v1` | concurrent amended `src/brahma/schemas.py`, observed 2026-09-10 | SHA-256 `08a6c25ac4050cbb4d72106eca0d0126a46261bfc915c44e250138d58f2683c3` | Bounded rerun target; local working-tree identity, not a published commit. |

The NIST-like locator used by the positive fixture is test data for a source-linked shape; this role did not retrieve it or use it to validate a scientific quantity. No external scientific assertion is accepted by these software tests.

## Execution evidence

Command for all runs:

`python -m unittest tests.test_evidence_redteam_cycle8 -v`

1. **Baseline against the supplied rejected-head export:** 14 tests, **2 PASS / 12 FAIL**, exit 1. Both positive controls passed; every attack `AI-CTR-001..012` was silently accepted or misclassified and therefore produced the intended failing regression test.
2. **Intermediate rerun after the concurrent implementation changed:** 14 tests, **11 PASS / 3 FAIL**, exit 1. Positive controls and `AI-CTR-001..009` passed. `AI-CTR-010..012` failed as documented below.
3. **Final rerun after the parent confirmed the combined workspace stable:** 14 tests, **11 PASS / 3 FAIL**, exit 1. Exact results and content hashes were unchanged from the intermediate rerun.

The intermediate and final runs are measured local software results at the two exact content hashes above. They are not scientific experiments, independent scientific corroboration, CI results, or evidence that physical creation is possible.

## Adversarial acceptance matrix

| ID | Public construction | Required fail-closed outcome | Baseline rejected head | Amended local hashes |
|---|---|---|---|---|
| `AI-CTR-001` | Support points to claim; claim omits support backlink. | Reject asymmetric graph. | FAIL | PASS |
| `AI-CTR-002` | Assumption points to claim; claim omits assumption backlink. | Reject asymmetric graph. | FAIL | PASS |
| `AI-CTR-003` | Open contradiction points to speculative claim; claim omits contradiction backlink. | Reject asymmetric graph even when promotion gate is not involved. | FAIL | PASS |
| `AI-CTR-004` | Legacy `EvidenceRecord` promotes an `agent assertion` to `DEMONSTRATED`. | Reject or quarantine/downgrade before any promotable ledger exists. | FAIL | PASS |
| `AI-CTR-005` | One support self-asserts `independently_corroborated=True`. | Reject or derive corroboration false. | FAIL | PASS |
| `AI-CTR-006` | `MODEL_INFERENCE` is promoted to `DEMONSTRATED`. | Reject; modeled output must remain explicitly modeled and cannot prove physical fact/creation. | FAIL | PASS |
| `AI-CTR-007` | Contradiction is set `RESOLVED` without resolution rationale/evidence. | Reject or keep derived status open. | FAIL | PASS |
| `AI-CTR-008` | Append unsupported demonstrated claim after ledger construction. | Mutation impossible or validation blocks summary. | FAIL | PASS |
| `AI-CTR-009` | Claim ID ends with a colon. | Reject noncanonical stable ID. | FAIL | PASS |
| `AI-CTR-010` | Two source IDs alias the same citation and exact locator, both claiming independence. | Treat as one origin; derived corroboration false or reject duplicate provenance identity. | FAIL | **FAIL: reported independently corroborated = 1.** |
| `AI-CTR-011` | Promoted claim links a critical assumption with no rationale and no source. | Reject or explicitly cap claim to speculative. | FAIL | **FAIL: accepted as promoted.** |
| `AI-CTR-012` | Locator-less `SourceRecord("agent assertion")` is labelled `SOURCE_REPORT` for a promoted claim. | Reject as unlocatable/unverified, or cap claim to speculative. | FAIL | **FAIL: accepted as promoted.** |

Positive controls also prove the test is not blanket-rejecting inputs:

- A complete source/claim/support graph with explicit falsification criteria is accepted.
- A `MODEL_INFERENCE` claim remains visibly `FRONTIER`, not `DEMONSTRATED`.

## Stable conclusions and grades

| Claim ID | Conclusion | Evidence grade | Support / boundary |
|---|---|---|---|
| `CLM:AI_CYCLE8:CTR_001_009_CLOSED:v1` | The amended local content rejects or safely downgrades `AI-CTR-001..009`. | `DEMONSTRATED` for the bounded software behavior only | One local execution at exact file hashes; still needs published-commit CI and independent exact-head review. |
| `CLM:AI_CYCLE8:NOVEL_BYPASSES:v1` | `AI-CTR-010..012` remain accepted at the amended local content hashes. | `DEMONSTRATED` for the bounded software behavior only | Reproducible failing tests; practical downstream reach is not measured. |
| `CLM:AI_CYCLE8:CONTRACT_FREEZE_READY:v1` | The evidence contract is ready to freeze. | `SPECULATIVE` / currently rejected | Falsified by any of the three remaining negative failures. |

## Assumptions, dissent, unknowns, and falsification

- `ASM:AI_CYCLE8:PUBLIC_API:v1`: constructors and `verification_summary()` are trust boundaries because downstream code can use their output. If a separate mandatory validator exists, all consumers must prove they invoke it before promotion.
- `ASM:AI_CYCLE8:LOCATOR_IDENTITY:v1`: identical normalized locators represent one upstream evidentiary artifact unless explicit version/content lineage proves otherwise. Merely changing `source_id` is not independence.
- **Dissent:** closing nine cases is substantive improvement. The new grade rubric is conservative and the immutable tuple ledger closes the direct mutation attack. I reject only the freeze, not those fixes.
- **Unknowns:** source authenticity, locator normalization/redirect behavior, dataset/paper origin groups, content-addressed revisions, explicit unsupported-assumption status, Brahma ledger integration, serialization/CAS, and downstream consumer coverage remain outside this test module.
- **Falsification for the remaining rejection:** at one immutable amended commit, `AI-CTR-010..012` and the full module pass; the complete repository suite and CI pass on the same head; Brahma outputs resolve to a validated ledger snapshot; and a separate reviewer reproduces the exact-head outcome. If a documented design intentionally permits a critical unsupported assumption or locator-less source, promotion must deterministically remain `SPECULATIVE`, never silently pass.

## Vishnu and Mahesh gates

- **Vishnu: FAIL for contract freeze.** Three adversarial cases remain fail-open and this execution is not an independent review of a published immutable head.
- **Mahesh: ALLOW_SIMULATION / software analysis only.** All work was local record construction and unit execution. No physical path, equipment instruction, human/animal procedure, or creation claim was produced. A model result remains distinct from measured physical evidence.

## Final decision

Preserve the amended fixes for `AI-CTR-001..009`, but keep PR #1 draft and the evidence-contract freeze **REJECTED** until alias-aware provenance independence, critical-assumption gating, and locatable/verified source requirements close `AI-CTR-010..012` at a published exact head.
