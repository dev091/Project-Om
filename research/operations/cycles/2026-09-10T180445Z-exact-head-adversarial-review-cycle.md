# Project Om Cycle 9 — exact-head adversarial review

- Cycle ID: `2026-09-10T180445Z-exact-head-adversarial-review-cycle`
- Started: `2026-09-10T18:04:45Z`
- Finished: `2026-09-10T18:12:59Z`
- Main base: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Operations start commit: `0a850ccf9cd2c117b29197bc5aa8cc9fc3e6a78d`
- Exact reviewed PR head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- Draft PR: https://github.com/dev091/Project-Om/pull/1
- Existing exact-head CI: https://github.com/dev091/Project-Om/actions/runs/34507636029 — `completed/success`
- Execution basis: three actual bounded ChatGPT collaboration-agent roles. These are not permanent processes, uptime claims, or human-expert identities.
- This was a read-only review cycle. No Project-Om source/test file or main branch was changed; no physical execution, paid service, credentials, external message, or deployment occurred.

## Selection and lifecycle

The three tasks share the oldest queued timestamp `2026-09-10T09:41:54.328042+00:00` and were dependency-ready after Cycle 8 published the remediation head.

| Task | Runtime reference | Started | Finished | Terminal execution status | Review disposition |
|---|---|---:|---:|---|---|
| `phase1-initial/ai_for_science::reproducibility_reviewer` | `/root/ai_repro_cycle9` | 18:04:45Z | 18:07:57Z | completed | recorded attacks PASS; broader scope CONDITIONAL |
| `phase1-initial/epistemology_frontier::skeptic_red_team` | `/root/epistemology_skeptic_cycle9` | 18:04:45Z | 18:12:28Z | completed | REJECT |
| `phase1-initial/scientific_computing::skeptic_red_team` | `/root/scicomp_skeptic_cycle9` | 18:04:45Z | 18:10:05Z | completed | REJECT lifecycle/provenance freeze |

A completed role status means the assigned review returned a terminal output, including negative results. It does not mean the reviewed contract passed.

## Synthesis

- AI reproducibility authenticated exact remote/local file bindings and reproduced `AI-CTR-001..012`: all 12 attacks fail closed, both positive controls pass, targeted **46/46 PASS**, full suite **82/82 PASS**, and deterministic replay hashes match. This is a bounded software-behavior PASS, not real-world source authentication.
- Epistemology independently executed 16 additional public-API attacks: **15 unsafe acceptances** and one expected rejection. Critical findings include equivalent-URL/DOI source aliases, non-locator text accepted as a locator, observation+model mixtures promoted as demonstrated, tautological falsification criteria, unsupported critical assumptions, circular contradiction resolution, mutable nested provenance, legacy claim collisions, unvalidated Brahma evidence-state strings, stale/placeholder provenance, and claim-only Brahma pathway/blueprint promotion.
- Scientific Computing reproduced full **82/82 PASS**, targeted **48/48 PASS**, deterministic water output and exact commit/PR/CI binding, but found seven fail-open execution/evidence gaps: duplicate execution references, fabricated terminal summary text, syntactic but unauthenticated commit IDs, duplicate provenance sources, placeholder runtime/backend identities, mutable queued questions, and URL aliases counted as independent evidence.
- Findings overlap; the counts above are per independent review and are not summed as unique defects.
- PR #1 remains open, draft and unmerged at the exact reviewed head. Passing tests show the encoded assertions, while the new adversarial probes demonstrate that the broader contract still fails closed incompletely.

## Gate disposition

- **Bounded `AI-CTR-001..012` regression scope: PASS** by independent reproducibility.
- **Evidence/lifecycle contract freeze: REJECT.**
- **Vishnu: REJECT/not passed.** Determinism is healthy, but provenance identity, evidence origin, consumer binding and the actual Vishnu engine remain incomplete.
- **Mahesh: read-only/software-simulation scope allowed; execution or capability promotion blocked.**
- Phase 1 remains **IN PROGRESS**. No exit gate or merge readiness is promoted in this cycle.
- Scientific/theoretical possibility was not equated with physical feasibility or practical creation.

## Report integrity

- AI reproducibility report SHA-256: `51fff568ec84cca422f5de06201b4fddcaa36bbeedc6323d7b8f0313e92e947f`
- Epistemology skeptic report SHA-256: `41c2b3d99f96d92c1087efc3cc9e5e7bd63b1de63d050eb0400aaf270e72ca9d`
- Scientific Computing skeptic report SHA-256: `71c9e6d2b6c6881e0726a2b769cc9f9afc8fcd62a5a80f50a49ac4184018ff98`

## Highest-value next bounded work

1. Add the decisive Cycle-9 attacks as regression tests.
2. Fail closed on canonical work/source identity rather than raw locators; validate URI syntax/normalization and source origin lineage.
3. Bind promoted pathways/blueprints to an immutable validated evidence package and derive their evidence state instead of trusting caller-supplied labels.
4. Harden lifecycle records with unique execution references, immutable task specification, authenticated code/source/runtime receipts and validated terminal summaries.
5. Re-run the full gate and a new independent exact-head review. Keep PR draft and do not merge or freeze Phase 1 before these pass.

## Full returned role outputs


<!-- REPORT:cycle9/ai_repro_report.md -->
# AI-for-Science reproducibility review — exact-head evidence contract

- Task: `phase1-initial/ai_for_science::reproducibility_reviewer`
- Team / role: `ai_for_science` / `reproducibility_reviewer`
- Question: “Specify evidence-grounded intent interpretation and contradiction handling without fabricated pathways or confidence.”
- Main base: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Exact reviewed draft-PR head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- Execution finished: `2026-09-10T18:06:19Z`
- Environment: Python `3.12.14`; Linux `6.18.35`, x86_64
- Scope: independent read-only software reproducibility review. No repository source/test/state edit, scientific experiment, physical actuation, pathway generation, or creation/feasibility claim.

## Decision

- **Recorded adversarial acceptance scope: PASS.** At the authenticated exact head, all `AI-CTR-001..012` attacks fail closed and both positive controls pass through the public `SourceRecord`, `ClaimRecord`, `SupportRecord`, `EvidenceRecord`, `ResearchAssumption`, `ContradictionRecord`, and `ClaimLedger` APIs. The canonical 14-case result was reproduced twice identically.
- **Broader claim/source validation: CONDITIONAL.** The code validates graph shape, grade/modality rules, locator presence, exact-locator aliasing, critical-assumption support, contradiction resolution metadata, and immutability. It does not retrieve or authenticate cited content, bind source bytes/revisions, resolve redirects/DOI aliases/common origin groups, prove real-world source independence, or validate scientific truth.
- **Phase 1 contract freeze effect: BLOCKED / REJECT.** `BrahmaResearchBlueprint` has no integrated validated claim-ledger snapshot; `VishnuEngine.verify()` still returns `passed=False` with rules unimplemented. Phase 1 must remain `IN PROGRESS`; this review does not authorize merge or contract freeze.

## Exact-head and local-content authentication

GitHub files were fetched at the immutable reviewed SHA on 2026-09-10. Each returned Git blob identity equals `git hash-object` for the locally executed file.

| Path | GitHub blob = local Git blob | Local SHA-256 |
|---|---|---|
| `src/council/evidence.py` | `ea414122ec1264605c4ed7a4b4e552e0a2f6544c` | `abf940ca496dd971f43500e04fa50e14fab25f3dc3122c2cf9408d73d7d2e4f7` |
| `src/brahma/schemas.py` | `2da96fba04cb2b1ac1ed5097a1d4dd80e89cdefc` | `08a6c25ac4050cbb4d72106eca0d0126a46261bfc915c44e250138d58f2683c3` |
| `src/brahma/core.py` | `23bef99535e01d13688891a01fd5e08d1f65a09b` | `e611e50192e17999b1c07f4fa1fb35f7584913f93c59ea50ea0ac079ac912ba0` |
| `src/vishnu/core.py` | `18f43d9838a0a8ae13485de4e0d700a62706c92d` | `e801da08cfef278f39d4824b7bd3f28b5db0c3ad647822b9455e8b11c3b5e90b` |
| `src/mahesh/core.py` | `abd541ebdd4964977fe8de0205392e26a1fa24de` | `a41299c4421869459f0d8438ee1dbccce361a7296b78dc9b742ac5e39a20479f` |
| `tests/test_evidence_contract.py` | `e4ea958060b9aa057067a5900748fadea9689fb3` | `eaeda3f097f0c77ef6f309a9f7466feb29265bd609a7b2c12743932fbd354dfe` |
| `tests/test_evidence_redteam_cycle8.py` | `d1d759e368d4db8532c3d8c32954e9ff18ad2d22` | `d4fa080ef1396bbe1109b05b008e3a03c5ba68d214b650c27a336e8f1a0691f2` |
| `tests/test_brahma_phase1.py` | `898c86585e71a937ab435c56e8c6844f0391edcc` | `c50c7f5e9b8df70494f97f4b8c651fdf56b54ac7c595a43da479059ebafaffbe` |
| `tests/test_integrity_regressions.py` | `983f822251ce3b548cc322acd2e1892f728ff116` | `55414adf98203a081c06434b74b33af7f159c5f7bdab35e9ba3086ab03f9cee2` |

GitHub reported PR #1 `open`, `draft=true`, `merged=false`, base `main` at `9a6265...`, and head exactly `7ff36f...`. The supplied exact-head CI run is `completed/success`. These records establish code/run provenance, not scientific validity.

## Commands and measured results

All commands ran from `/workspace/scratch/54c3adaf339c/Project-Om` against the authenticated content above.

1. `python -m compileall -q src`
   - **PASS**, exit 0.
2. `python -m unittest tests.test_evidence_contract -v`
   - **19/19 PASS**, exit 0, 0 failures/errors.
3. `python -m unittest tests.test_evidence_redteam_cycle8 -v`
   - **14/14 PASS**, exit 0: 12 attacks plus 2 positive controls.
4. `python -m unittest tests.test_brahma_phase1 tests.test_integrity_regressions -v`
   - **13/13 PASS**, exit 0.
5. `python -m unittest discover -s tests -p 'test_*.py' -v`
   - **82/82 PASS**, exit 0. One non-fatal Starlette/httpx deprecation warning; no test failure.
6. Deterministic public-API test replay used `unittest.TestLoader`/`TestResult` twice for `EvidenceRedTeamCycle8Tests`, canonicalizing test IDs, run count, failures, errors, skips, and success as sorted JSON.
   - Run 1 SHA-256: `3d4774407130f6f31b13156cfac8db041d9618f86af58c3f400060cebe79b7fa`
   - Run 2 SHA-256: `3d4774407130f6f31b13156cfac8db041d9618f86af58c3f400060cebe79b7fa`
   - **IDENTICAL**, each 14 tests, zero failures/errors/skips.
7. Direct gate probes:
   - `BrahmaResearchBlueprint` fields do not include `claim_ledger`; `has_claim_ledger=False`; water plan remains `SPECULATIVE`, with 0 pathways.
   - `VishnuEngine().verify({}, {})` returned `passed=false` and `Verification rules are not yet implemented.`
   - `MaheshEngine().evaluate({"scope":"software-test-only"})` returned `ALLOW_SIMULATION`; this is not permission for physical execution.

## Adversarial disposition

| IDs | Public-API condition | Exact-head result |
|---|---|---|
| `AI-CTR-001..003` | Missing claim backlinks for support, assumption, or contradiction | **PASS — rejected** |
| `AI-CTR-004` | Legacy agent assertion promoted to demonstrated | **PASS — rejected** |
| `AI-CTR-005` | One self-attested support presented as independent | **PASS — rejected/derived false** |
| `AI-CTR-006` | Model output relabelled demonstrated | **PASS — rejected** |
| `AI-CTR-007` | Contradiction resolved without rationale/evidence | **PASS — rejected** |
| `AI-CTR-008` | Post-validation mutation inserts promoted claim | **PASS — mutation blocked** |
| `AI-CTR-009` | Noncanonical trailing-separator ID | **PASS — rejected** |
| `AI-CTR-010` | Duplicate source IDs alias identical locator | **PASS — no independent corroboration** |
| `AI-CTR-011` | Critical assumption lacks rationale/source | **PASS — rejected** |
| `AI-CTR-012` | Locator-less agent assertion used as promoted source report | **PASS — rejected** |
| Positive controls | Complete source graph; explicit modeled output at `FRONTIER` | **PASS — accepted without physical/demonstrated promotion** |

## Evidence, claims, and boundaries

Access date for all sources: **2026-09-10**.

- `SRC:OM:PR_HEAD:v1` — [exact code commit](https://github.com/dev091/Project-Om/commit/7ff36f13825f40adbd424b4e1eaa691b32e1b982), authenticated with remote/local Git blobs and local SHA-256 values above.
- `SRC:OM:CYCLE8:v1` — [Cycle 8 build evidence](https://github.com/dev091/Project-Om/blob/085ce213da87e6a71658fd2ad9c7cc25ffb33133/research/operations/cycles/2026-09-10T170729Z-evidence-contract-remediation-cycle.md), Git blob `5d0ab4d7f95c7163b43bd3a1ca2393dd49e07c59`; defines the remediation and freeze conditions.
- `SRC:W3C:PROV_CONSTRAINTS:v1` — [W3C PROV-CONSTRAINTS Recommendation](https://www.w3.org/TR/2013/REC-prov-constraints-20130430/). It defines provenance validity through explicit definitions, inferences, uniqueness, ordering, typing, and impossibility constraints. This supports a fail-closed constraint pattern; Project Om does **not** claim PROV conformance.
- `SRC:NIST:AI600_1:v1` — [NIST AI 600-1 Generative AI Profile](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf), especially MS-2.5-003/005. It calls for verification of generated sources/citations and provenance/grounding. This supports keeping source authentication as an explicit remaining gate; it does not validate this implementation.

Stable findings:

- `CLM:AI_REPRO:CYCLE8_ATTACKS_CLOSED:v1` — all recorded `AI-CTR-001..012` are closed at exact head `7ff36f...`. **Grade: demonstrated for bounded software behavior only**, supported by authenticated code plus two identical executions; falsified by any public construction escaping promotion or any rerun failing at this head.
- `CLM:AI_REPRO:POSITIVE_CONTROLS:v1` — the tested valid strict graph is accepted and modeled output remains explicitly non-demonstrated. **Grade: demonstrated for bounded software behavior only**; no statement about the truth of fixture citations.
- `CLM:AI_REPRO:SOURCE_TRUTH:v1` — the ledger verifies scientific source truth/authenticity. **Grade: speculative / not established.** No content retrieval, cryptographic source-byte binding, DOI/origin lineage, or scientific reproduction is performed by the contract.
- `CLM:AI_REPRO:PHASE1_FREEZE:v1` — Phase 1 is ready to freeze. **Grade: speculative and currently false** because Brahma integration and Vishnu pass are absent.

## Assumptions, unknowns, dissent, and falsification

- `ASM:AI_REPRO:LOCAL_BINDING:v1`: matching Git blobs means the Python files executed locally are byte-identical to files fetched at the reviewed commit. It does not authenticate the Python interpreter or all dependencies.
- `ASM:AI_REPRO:PUBLIC_BOUNDARY:v1`: the public constructors and `verification_summary()` are the relevant current promotion boundary. No other integrated production consumer was found in repository search.
- `UNK:AI_REPRO:SOURCE_AUTH:v1`: locator reachability, response bytes, publisher identity, revisions, redirects, DOI/citation aliases, shared datasets/authors, and retractions are not validated.
- `UNK:AI_REPRO:SERIALIZATION:v1`: deserialization/migration and durable ledger snapshot/CAS behavior were not exposed as an integrated evidence-ledger path.
- `UNK:AI_REPRO:BRAHMA:v1`: Brahma emits no validated claim-ledger snapshot, so end-to-end intent-to-evidence enforcement remains untested.
- **Dissent `DIS:AI_REPRO:INDEPENDENCE:v1`:** exact normalized locator equality is a useful minimum alias check, but two different URLs or citations can still derive from the same upstream evidence. Two locators are not proof of real-world independence.
- **Falsification `FAL:AI_REPRO:BOUNDED_PASS:v1`:** revoke the PASS if any `AI-CTR-001..012` public construction is silently accepted as promotable at `7ff36f...`, either positive control rejects, remote/local Git blobs differ, or the deterministic replay hashes diverge.
- **Falsification `FAL:AI_REPRO:FREEZE:v1`:** Phase 1 freeze remains rejected until Brahma consumes a validated immutable ledger snapshot, source/run provenance requirements are enforced, Vishnu independently passes measurable rules, Mahesh is an enforced gate, the exact resulting head passes affected/full CI, and independent challenge finds no critical fail-open case.

## Vishnu and Mahesh

- **Vishnu:** this independent role supplies a bounded reproducibility PASS for `AI-CTR-001..012`, but the repository's actual Vishnu engine returns fail/unimplemented. Therefore Vishnu is **not passed for Phase 1 or contract freeze**.
- **Mahesh:** **ALLOW_SIMULATION/software analysis only** for this execution. No physical protocol, device, hazardous instruction, human/animal activity, practical creation, or matter/energy creation claim was produced. Broader safety/product approval is not established.

## Next bounded work

Keep PR #1 draft. Integrate a validated immutable claim ledger into `BrahmaResearchBlueprint`, preserve source-authentication/origin-lineage gaps, enforce actual Vishnu and Mahesh gates, then independently re-run the exact amended head before any freeze or merge decision.

<!-- REPORT:cycle9/epistemology_skeptic_report.md -->
# Council role result — Epistemology & Frontier Research / skeptic_red_team

## Lifecycle and decision

- `task_id`: `phase1-initial/epistemology_frontier::skeptic_red_team`
- `team_id`: `epistemology_frontier`
- `role`: `skeptic_red_team`
- Exact question: “Define evidence grades and falsification criteria that distinguish established physics, engineering, frontier research and speculation.”
- Reviewed base: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Reviewed PR head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- Started/finished (UTC): `2026-09-10T18:02:36Z` / `2026-09-10T18:09:53Z`
- Execution boundary: read-only source/test/state review; local analytical execution only; no physical work, no equipment, no external model API, and no creation claim.

**Exact-head bounded evidence contract: REJECT. Phase-1 contract freeze: REJECT.** The earlier AI-CTR-001..012 regressions pass, but 15 of 16 additional public-API attacks were silently accepted in scientifically consequential paths. Most critically, a claim-only Brahma pathway or blueprint can still declare `DEMONSTRATED` without a `ClaimLedger`, and source aliases, untestable falsifiers, unresolved critical assumptions, circular contradiction resolution, and stale/placeholder provenance can pass.

Gate decisions:

- **Vishnu: REJECT.** Test determinism is healthy, but identity, derivation, immutability, consumer binding, and reproducibility are not yet sufficient for a freeze.
- **Mahesh: CONDITIONAL for this read-only/simulation-only review; REJECT/BLOCK for any execution or capability promotion.** The reviewed code performs no physical actuation, but the claim-only consumer bypass means a mandatory fail-closed safety boundary is not established.

## Authentication and tests actually run

GitHub reported PR #1 `open`, `draft=true`, base `9a6265a503dcaf2e56298927355859e9e8aa6b9c`, and exact head `7ff36f13825f40adbd424b4e1eaa691b32e1b982`. Exact-ref file contents were fetched through the authenticated repository connection. Their SHA-256 values matched the local bytes used for execution:

| File | SHA-256 (remote exact ref = local) |
|---|---|
| `src/council/evidence.py` | `abf940ca496dd971f43500e04fa50e14fab25f3dc3122c2cf9408d73d7d2e4f7` |
| `src/brahma/schemas.py` | `08a6c25ac4050cbb4d72106eca0d0126a46261bfc915c44e250138d58f2683c3` |
| `tests/test_evidence_contract.py` | `eaeda3f097f0c77ef6f309a9f7466feb29265bd609a7b2c12743932fbd354dfe` |
| `tests/test_evidence_redteam_cycle8.py` | `d4fa080ef1396bbe1109b05b008e3a03c5ba68d214b650c27a336e8f1a0691f2` |

Executed results:

- `python -m compileall -q src` — **PASS**.
- `python -m unittest tests.test_evidence_contract tests.test_evidence_redteam_cycle8 -v` — **33/33 PASS**.
- `python -m unittest discover -s tests -p 'test_*.py' -v` — **82/82 PASS**; one non-fatal Starlette/httpx deprecation warning.
- New public-API adversarial probes — **16 executed: 15 unsafe acceptances, 1 expected rejection**. These probes were run from stdin and were not added to the repository, consistent with read-only ownership.

Passing repository tests therefore do not establish scientific acceptance: the new cases target semantics not asserted by the current suite.

## Additional adversarial results beyond AI-CTR-001..012

“Accepted” below means the public API returned a valid object/summary instead of failing closed. Synthetic example locators were used only as attack inputs; their content or existence is not asserted.

| Stable attack ID | Concrete public-API attack | Exact-head result | Scientific consequence |
|---|---|---|---|
| `EPI-URL-003` | Two observation `SourceRecord`s for the same citation use RFC-equivalent `http://example.org/%7Epaper` and `HTTP://EXAMPLE.ORG:80/~paper`; both supports self-mark corroborated; claim asks for `DEMONSTRATED`. | **ACCEPTED**, summary says independently corroborated = 1 | URI aliases impersonate independent sources. |
| `EPI-CIT-001` | Identical DOI/citation is registered once through a DOI locator and once through a publisher locator. | **ACCEPTED** as two independent sources | Work identity is not separated from retrieval location. |
| `EPI-LOC-001` | Promoted `FRONTIER` claim cites a source whose nonblank locator is merely `agent assertion`. | **ACCEPTED**; missing/unsupported lists empty | Nonblank is treated as locatable/authenticated provenance. |
| `EPI-MOD-001` | A `DEMONSTRATED` claim has one observation support and one model-inference support at two locators. | **ACCEPTED** and counted corroborated | Model output supplies the second-source count for “demonstrated.” |
| `EPI-FAL-001` | Promoted claim uses `falsification_criteria='Reject if false.'`. | **ACCEPTED** | Presence of text, not an executable decision rule, satisfies falsifiability. |
| `EPI-ASM-001` | Promoted claim links a `critical=True` assumption whose rationale is an agent plausibility judgment and whose source has no locator. | **ACCEPTED** | Critical but untested/unlocatable assumptions do not block promotion. |
| `EPI-CTR-001` | A contradiction is marked resolved using the same sole source as the original claim and rationale “the original claim/source resolves itself.” | **ACCEPTED**; open contradiction list empty | Circular/self-resolution clears the promotion block. |
| `EPI-MUT-001` | `SourceRecord.notes` receives a dict; after ledger validation the caller mutates `{'grade':'primary'}` to `{'grade':'fabricated-after-validation'}`. | **ACCEPTED**; ledger value changes | Frozen dataclasses do not deep-freeze or type-check nested provenance values. |
| `EPI-ENUM-001` | `ClaimRecord(..., grade='DEMONSTRATED')`. | **REJECTED** with unknown-grade `ValueError` | Positive control: claim-grade string coercion is exact and fail-closed. |
| `EPI-ENUM-002` | `CandidatePathway(..., evidence_state='DEMONSTRATED')`; classify it. | **ACCEPTED**, returns demonstrated | Brahma schema accepts an unvalidated plain string in a consequential enum field. |
| `EPI-LEG-001` | A strict `ClaimRecord` and legacy `EvidenceRecord` share the same `claim_id` but different support containers. | **ACCEPTED**, counted as two claim records | Cross-container canonical claim collision is not rejected. |
| `EPI-LEG-002` | Two legacy records have the same auto-generated claim ID but different sources/support IDs. | **ACCEPTED**, counted as two claims | Legacy migration inflates claim counts and permits duplicate logical identity. |
| `EPI-CONS-001` | `CandidatePathway(..., EvidenceState.DEMONSTRATED)` with no ledger, claim, sources, tests, or review receipt; pass to `classify_blueprint`. | **ACCEPTED** as demonstrated | Direct claim-only consumer bypass. |
| `EPI-CONS-002` | Construct `BrahmaResearchBlueprint` with empty evidence-related lists, `DEMONSTRATED`, and fingerprint `not-a-valid-fingerprint`. | **ACCEPTED** | Blueprint can assert capability without evidence or valid provenance. |
| `EPI-PROV-001` | Fingerprint a mutable request, place it in a blueprint, then mutate `required_properties`; stored fingerprint remains stale while recomputation changes. | **ACCEPTED** | Fingerprint is not bound to immutable payload state or revalidated on consumption. |
| `EPI-PROV-002` | `build_provenance_fingerprint(..., code_revision='unknown')`. | **ACCEPTED** and returns a 64-hex digest | A digest can conceal placeholder revision provenance. |

Representative executable reproductions:

```python
from src.council.evidence import *

C = "CLM:C9:TARGET:v1"
s1 = SourceRecord("SRC:C9:A1:v1", "same DOI", "http://example.org/%7Epaper")
s2 = SourceRecord("SRC:C9:A2:v1", "same DOI", "HTTP://EXAMPLE.ORG:80/~paper")
u1 = SupportRecord("SUP:C9:A1:v1", C, s1.source_id, "observation", True)
u2 = SupportRecord("SUP:C9:A2:v1", C, s2.source_id, "observation", True)
c = ClaimRecord(C, "claim", EvidenceGrade.DEMONSTRATED,
                support_ids=(u1.support_id, u2.support_id),
                falsification_criteria="Reject if false.")
print(ClaimLedger(sources=(s1, s2), claims=(c,), supports=(u1, u2))
      .verification_summary()["independently_corroborated"])
# Exact head prints 1; a fail-closed implementation must reject duplicate work identity
# and the non-operational falsifier.
```

```python
from src.brahma.feasibility import classify_blueprint
from src.brahma.schemas import CandidatePathway, EvidenceState

p = CandidatePathway("PATH:C9", "unsupported", "no ledger",
                     EvidenceState.DEMONSTRATED)
print(classify_blueprint([p]))
# Exact head returns EvidenceState.DEMONSTRATED without any evidence package.
```

```python
from src.brahma.provenance import build_provenance_fingerprint
from src.brahma.schemas import BrahmaResearchRequest

r = BrahmaResearchRequest("intent", "target", {"phase": "liquid"})
before = build_provenance_fingerprint(r, code_revision="unknown")
r.required_properties["phase"] = "plasma"
after = build_provenance_fingerprint(r, code_revision="unknown")
assert before != after                 # stored blueprints are not invalidated
```

## Claim-level evidence rubric and promotion contract

This is a proposed fail-closed rubric, not an assertion that the code implements it.

| Grade | Permitted meaning | Minimum promotion evidence | Required falsification record | Automatic blockers |
|---|---|---|---|---|
| **DEMONSTRATED / established physics** | A narrowly scoped empirical or mathematical claim reproduced within declared conditions; never a blanket creation/capability claim. | At least two independent **observational/experimental** evidence packages, or one formal derivation plus independent empirical validation where applicable; canonical work/dataset lineage; immutable source/version/content digest; exact claim-to-support links; exact-head independent challenge and reproducibility receipts. | Observable quantity or theorem predicate, units/domain, boundary conditions, threshold/tolerance, sample/replication rule, analysis version, and explicit reject decision. | Any model-only second leg, unresolved critical assumption, open contradiction/dissent, shared dataset/method lineage masquerading as independence, missing provenance, failed reproduction, or safety gate failure. |
| **ENGINEERING_FEASIBLE** | Established principles plus evidence that a bounded implementation can satisfy specified requirements in a declared environment/scale. It is not proof of production readiness. | Demonstrated underlying physics; quantitative calculation/model; representative test evidence; conservative energy/resource/uncertainty accounting; scaling and boundary assumptions tested; independent verification. NASA TRL may be recorded separately as readiness metadata, not substituted for this grade. | Measurable performance/resource/safety thresholds, environment and scale, uncertainty/tolerance, test protocol and rerun criteria. | No representative test, unknown energy/resource term, unbounded scaling assumption, unresolved contradiction, or advisory-only Vishnu/Mahesh. |
| **FRONTIER** | Evidence-backed but not established: active hypothesis, early result, limited-domain observation, or model with material unknowns. | At least one authenticated non-speculative support; explicit modality; full assumptions/contradictions/unknowns; no implied practical feasibility; independent challenge status visible. | A feasible discriminating observation/computation with inputs, boundary, threshold and expected outcomes; if no feasible discriminator exists, remain speculative. | Fabricated/unlocatable source, tautological falsifier, hidden dissent, or promotion language that implies demonstrated/engineerable capability. |
| **SPECULATIVE** | Conjecture, extrapolation, analogy, unvalidated model, agent proposal, or claim lacking substantive evidence. | No promotion. Preserve missing evidence, competing hypotheses, critical assumptions and dissent. | State what future evidence could discriminate the claim; absence is allowed only if explicitly `UNRESOLVED`. | Any downstream consumer treating the grade as feasibility, fact, or permission to execute. |

Promotion must be monotonic only through new evidence packages and independent gate receipts; agreement, number of agents, duplicate locators, confidence prose, or a passing software test cannot raise a scientific grade. Downgrades must remain possible when a source is invalidated, a reproduction fails, or a contradiction reopens.

## Stable findings, evidence grades, and falsification conditions

| Claim ID | Finding | Grade in this review | Falsification condition |
|---|---|---|---|
| `CLM:EPI:C9:URI_IDENTITY:v1` | Current locator identity permits RFC-normalizable aliases to count as independent evidence. | **DEMONSTRATED** by executable exact-head attack plus RFC 3986 normalization rules. | Reject this finding if an exact-head public-API test canonicalizes the two URIs to one identity and blocks corroboration. |
| `CLM:EPI:C9:CLAIM_ONLY_BYPASS:v1` | Brahma pathway/blueprint APIs accept demonstrated state without a validated claim ledger. | **DEMONSTRATED** by two executable constructor/classifier attacks. | Reject if every consequential consumer requires and validates a bound evidence package and gate receipt, and these attacks fail closed. |
| `CLM:EPI:C9:PROVENANCE_BINDING:v1` | Fingerprints accept placeholder revisions and can become stale after nested request mutation. | **DEMONSTRATED** by exact-head recomputation. | Reject if payloads are recursively immutable/canonical, revisions are validated, fingerprints include/bind the complete payload, and consumers revalidate the binding. |
| `CLM:EPI:C9:PROMOTION_SEMANTICS:v1` | Nonblank locator/falsifier and critical-assumption/circular-resolution checks are insufficient for scientific promotion. | **DEMONSTRATED** for the specific accepted inputs; general remediation remains **ENGINEERING_FEASIBLE** until implemented and challenged. | Reject if regression tests for all IDs above fail closed without suppressing dissent or breaking valid evidence packages. |

## Stable assumptions, contradictions, dissent, and unknowns

- `ASM:EPI:C9:SCOPE:v1` — This review evaluates the in-repository public Python APIs and exact files listed above. It does not establish behavior for unreviewed branches or external consumers.
- `ASM:EPI:C9:INDEPENDENCE:v1` — Independent sources must be distinct by underlying work/dataset/method lineage, not merely `source_id` or locator string. This policy needs an explicit repository contract.
- `CTR:EPI:C9:TESTS_VS_SCIENCE:v1` — **OPEN:** all 82 existing tests pass, while 15 additional scientifically material attacks are accepted. Dissent: green software CI is necessary but not sufficient evidence for scientific contract freeze.
- `CTR:EPI:C9:LITERAL_RUBRIC:v1` — **OPEN:** the current text for `DEMONSTRATED` requires “direct observation” plus two distinct source records, so one observation plus one model technically meets the literal implementation. Dissent: that is too weak for “established physics”; require two independent observational packages or formally specify a narrower exception.
- `CTR:EPI:C9:URL_NORMALIZATION:v1` — **OPEN:** URI equivalence is scheme/protocol-specific. Apply only standards-licensed normalization and preserve raw locator; use DOI/accession/content digest and lineage for scientific work identity.
- Unknown: source content was not dereferenced or authenticated; no claim is made about the synthetic attack URLs.
- Unknown: author, dataset, instrument and method lineage are not represented, so true independence cannot currently be computed.
- Unknown: there is no recorded retraction/invalidation/reopen transition or grade downgrade path.
- Unknown: no physical experiment or practical creation capability was tested; modeled/analytical output remains distinct from physical evidence.

## Required fail-closed remediation and acceptance criteria

1. Introduce an immutable, versioned `EvidencePackage`/claim-ledger reference on every `CandidatePathway` and `BrahmaResearchBlueprint`; derive evidence state from the validated package. Reject caller-supplied promoted state without a validation receipt tied to exact code, manifest and source hashes.
2. Canonicalize locators according to applicable URI rules while preserving the raw value. Add canonical scientific identity fields (`doi`, accession/version, dataset ID, content SHA-256) and an independence/derivation graph; duplicate work or shared lineage cannot count twice.
3. Validate source locator syntax and allowed schemes; require access date, immutable version/content digest where available, source type, and measured/modelled boundary. A locator is identification, not proof of access or authenticity.
4. Replace free-text-only falsification with structured fields: observable/predicate, units/domain, conditions, threshold/tolerance, replication count, method/analysis version and decision rule. Free-text may explain but cannot by itself promote.
5. Give critical assumptions an explicit state and falsification/test link. Any unresolved/unverified critical assumption blocks `DEMONSTRATED` and `ENGINEERING_FEASIBLE` and remains visible in summaries.
6. Require contradiction resolution evidence to be independent of the evidence under dispute; detect reuse/derivation cycles; keep dissent and reopen history immutable. A resolution must not delete the original contradiction state.
7. Deep-freeze or recursively canonicalize all ledger/blueprint/provenance values; reject wrong runtime types. Validate evidence enums in every Brahma schema and reject placeholder/invalid revision and fingerprint values.
8. Detect duplicate canonical claim/source/support IDs across strict and legacy containers. Migrate legacy records once into the strict schema; do not count parallel representations.
9. Add every decisive attack above as a regression test. Then rerun full tests and an independent exact-head challenge. Contract freeze requires **0 unsafe acceptances**, green CI on that exact head, and recorded Vishnu and Mahesh decisions.

Alternative implementation: if full lineage/canonicalization is too large for the next bounded patch, the safe interim is to force all Brahma pathway/blueprint outputs to `SPECULATIVE` unless a strict ledger and independent review receipt are present. This preserves usefulness without promoting unsupported capability.

## Primary standards and repository provenance

Accessed `2026-09-10`:

- Project Om PR #1 exact head and repository files: <https://github.com/dev091/Project-Om/pull/1> and <https://github.com/dev091/Project-Om/commit/7ff36f13825f40adbd424b4e1eaa691b32e1b982>.
- Cycle 8 remediation evidence: <https://github.com/dev091/Project-Om/blob/085ce213da87e6a71658fd2ad9c7cc25ffb33133/research/operations/cycles/2026-09-10T170729Z-evidence-contract-remediation-cycle.md>.
- IETF/RFC Editor, RFC 3986 §§6.2.2–6.2.3: <https://www.rfc-editor.org/rfc/rfc3986.html>. It establishes syntax/scheme normalization such as case, percent-encoding, dot-segments and default-port handling; this directly supports `EPI-URL-003`.
- W3C Recommendation, PROV-DM: <https://www.w3.org/TR/prov-dm/>. It distinguishes entities, activities and derivations and explains that explicit usage/generation paths support provenance analysis and reproducibility; this motivates immutable derivation/binding rather than a detached digest.
- NASA, Technology Readiness Levels: <https://www.nasa.gov/directorates/somd/space-communications-navigation-program/technology-readiness-levels/>. NASA separates early speculative/basic research, analytical/laboratory proof, prototypes and operational demonstration. This is a boundary reference only; TRL is not substituted for claim evidence grade.

No source above establishes Project Om physical creation capability, and this report makes no such inference.

<!-- REPORT:cycle9/scicomp_skeptic_report.md -->
# Scientific Computing skeptic/red-team review — Cycle 9

## Role and immutable review target

- Task ID: `phase1-initial/scientific_computing::skeptic_red_team`
- Team / role: `scientific_computing` / `skeptic_red_team`
- Question: “Implement and validate reproducible execution tracking and deterministic benchmark contracts for the Phase 1 research workflow.”
- Execution window: 2026-09-10T18:02:36Z–2026-09-10T18:09:58Z
- Ownership: read-only review of Project-Om code, tests, PR and state; this report is the only created artifact.
- Base: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Exact reviewed head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`

## Verdict

**Exact-head code scope: REJECT for a Phase-1 execution/provenance contract freeze.**

The exact head has strong deterministic water-output behavior, shallow-to-deep immutable evidence objects, strict output hashing, lifecycle transition checks, and broad regression coverage. However, the public lifecycle module still silently accepts several constructions that can be summarized as completed/running execution without unique or authenticated provenance. The evidence ledger also treats query/fragment aliases of one underlying document as independent sources. These are material fail-open gaps against the stated “no fabricated execution” and independent-evidence requirements.

**Phase-1 freeze impact: BLOCKED.** CI success and 82 passing tests establish regression status only; they do not establish authenticated execution provenance, persistent compare-and-swap, or scientific acceptance.

## Remote identity, parent, tree and PR/CI binding

All remote facts below were fetched through the authenticated GitHub connector on 2026-09-10.

- Git commit endpoint returned head `7ff36f13825f40adbd424b4e1eaa691b32e1b982`, parent `90570576de50ff2769f39514d73d2608d66f1c5c`, tree `4feef2528e218a61ba4780440db6611c8a2fcea2`, timestamp `2026-09-10T17:20:38Z`, and unsigned verification status (`verified=false`, reason `unsigned`). Unsigned is recorded as an unknown trust boundary, not treated as evidence of tampering.
- Recursive tree response: `truncated=false`. Local files matched the following exact Git blob IDs via `git hash-object`:
  - `benchmarks/water_reference.json` → `7d58dd94c81368396115dd7de4c29222291778ca`
  - `research/cycles/2026-09-10-water-reference-output.json` → `0beabb26ad63fc435d2d1ef1edea1a30e2ea2f6b`
  - `src/brahma/schemas.py` → `2da96fba04cb2b1ac1ed5097a1d4dd80e89cdefc`
  - `src/council/evidence.py` → `ea414122ec1264605c4ed7a4b4e552e0a2f6544c`
  - `src/council/operations.py` → `184c49cc8f145f1cb6e4a840a0045b1776751199`
  - `src/simulation/water_reference.py` → `792bbccf85519c75a85c8b999380395acc9ddaa6`
  - `tests/test_evidence_contract.py` → `e4ea958060b9aa057067a5900748fadea9689fb3`
  - `tests/test_evidence_redteam_cycle8.py` → `d1d759e368d4db8532c3d8c32954e9ff18ad2d22`
  - `tests/test_operations.py` → `6df5baf180e8f28da33b30cf7bc0360e728ddb18`
  - `tests/test_water_reference.py` → `0d074260343de0a1f6e1afe35be60fc6809d08e5`
- Base/head comparison: merge base equals base `9a6265…`; head is 10 commits ahead and 0 behind.
- PR #1: `open`, `draft=true`, `merged=false`, `merged_at=null`, base `main` at `9a6265…`, exact head `7ff36f…`, mergeable at observation time.
- Workflow run 34507636029: `Research-99 Core CI`, event `pull_request`, head `7ff36f…`, status `completed`, conclusion `success`, created 2026-09-10T17:20:44Z and updated 2026-09-10T17:20:59Z. Its `core-tests` job and compile/test steps all concluded success.

Remote sources:

- https://github.com/dev091/Project-Om/commit/7ff36f13825f40adbd424b4e1eaa691b32e1b982
- https://github.com/dev091/Project-Om/pull/1
- https://github.com/dev091/Project-Om/actions/runs/34507636029
- https://github.com/dev091/Project-Om/blob/085ce213da87e6a71658fd2ad9c7cc25ffb33133/research/operations/cycles/2026-09-10T170729Z-evidence-contract-remediation-cycle.md

## Independent execution results

### Required repository gate

Exact command:

```bash
python -m compileall -q src && python -m unittest discover -s tests -p 'test_*.py' -v
```

Result: exit 0; compile PASS; **82/82 tests PASS** in 0.406 s. One non-fatal Starlette/httpx deprecation warning was emitted. No test failure was suppressed.

### Targeted evidence/lifecycle suite

Exact command:

```bash
python -m unittest tests.test_operations tests.test_evidence_contract tests.test_evidence_redteam_cycle8 -v
```

Result: exit 0; **48/48 tests PASS** in 0.185 s.

### Deterministic benchmark reproduction

Invocation: two independent `subprocess.run([sys.executable, "-m", "src.simulation.water_reference"], capture_output=True, check=True)` calls, followed by byte, parsed-JSON and checked-golden comparisons.

Measured results:

- both return codes: 0
- byte-identical run outputs: true
- parsed runtime JSON equals checked golden JSON: true
- runtime stdout SHA-256: `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`
- checked golden file SHA-256: `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`
- embedded manifest SHA-256: `6ff6a7af3ad3e07c394ba25b7cfb6d2fd63ba2db4ac13a545b3d3dfcddc65d65`
- runtime field present: false

This demonstrates deterministic analytical software output for these exact inputs. It is not a physical experiment or proof of water creation.

### Lifecycle determinism, immutability and serialization probe

Invocation: an inline Python probe constructed the 104-task initial manifest from `agents/council.yaml`, replayed identical start/result calls, canonicalized with `json.dumps(..., sort_keys=True, separators=(",", ":"))`, and exercised `fastapi.encoders.jsonable_encoder` on a validated `ClaimLedger`.

Measured positive results:

- two identical lifecycle calls from the same snapshot produced equal canonical JSON
- canonical completed-manifest SHA-256: `b9118c32178a8890819b5d6bdc9f8d31fd410f9ced66a8730e49a77871562094`
- input manifest remained unchanged (`queued`, revision 0)
- completed manifest JSON round-trip: true
- `execution_summary` JSON serialization: true
- `ClaimLedger` FastAPI encoder serialization: true
- records and ledger container immutability tests already in the suite passed

Boundary: there is no lifecycle/evidence endpoint in `src/council/api.py`; therefore this validates Python objects and FastAPI encoding behavior, not an externally versioned HTTP response contract.

## Adversarial findings

All attacks used only public constructors/functions and the exact reviewed blobs. “Accepted” means no exception and an apparent lifecycle/evidence status was returned.

### CTR:SCICOMP:C9:001 — duplicate execution reference accepted (critical)

Two different tasks were started with distinct `run_id` values but the same `execution_reference="runtime://duplicate"`. Both became `running`. Only `run_id` uniqueness is enforced. A single runtime reference can therefore be reused to impersonate independent executions.

Falsification condition: reject the second start when its execution reference is already owned by another active/terminal task, or bind a signed executor event ID to exactly one task/run.

### CTR:SCICOMP:C9:002 — fabricated terminal summary accepted (critical)

A copied initial manifest had only `tasks[0]["status"]="completed"` changed; output, timestamps, run ID and provenance remained absent. `execution_summary` returned `completed_task_count=1`. It counts unvalidated task dictionaries and does not call a whole-manifest validator.

Falsification condition: make summary validate every task’s state-dependent required fields, identity, revision and provenance before counting; the attack must raise.

### CTR:SCICOMP:C9:003 — syntactic commit impostor accepted (critical)

A completed result with `provenance.code_revision="0000000000000000000000000000000000000000"` was accepted. The pure module checks only 40 lowercase hexadecimal characters; it cannot verify repository, reachability, tree or signature.

Falsification condition: the persistence/orchestration layer resolves the commit in the authorized repository and records an authenticated repository/commit/tree binding before terminal completion. Local syntax validation alone should be labelled as such.

### CTR:SCICOMP:C9:004 — duplicate provenance sources accepted (high)

A completed result with `sources=["same-source", "same-source"]` was accepted and persisted unchanged. This does not by itself increment a quorum in `operations.py`, but it permits misleading provenance multiplicity.

Falsification condition: canonicalize and reject duplicate source identities, while preserving aliases as explicit relations rather than independent items.

### CTR:SCICOMP:C9:005 — placeholder runtime/backend identity accepted (high)

Public `record_start` accepted `run_id="placeholder"`, `backend="unknown"`, and separately `run_id="pending"`, `backend="none"`. `execution_reference` rejects placeholders, but run and backend fields do not apply the same rule.

Falsification condition: all identity/provenance fields reject placeholder vocabulary and satisfy a documented executor-specific schema.

### CTR:SCICOMP:C9:006 — queued question can be rewritten without binding (high)

Changing a queued task’s question to `fabricated replacement question` before `record_start` was accepted. Team/role/agent identity is checked against the roster, but question and desired outcomes are not bound to the approved backlog or a manifest content hash.

Falsification condition: start verifies a sealed task payload digest or signed/hashed backlog binding.

### CTR:SCICOMP:C9:007 — locator aliases count as independent corroboration (critical scientific-evidence impact)

One underlying URL represented as `https://example.invalid/report?utm_source=a` and `https://example.invalid/report#page=1` was accepted as two distinct observation sources. A `DEMONSTRATED` claim then returned `independently_corroborated=1` and fraction `1.0`. Current identity normalization only trims whitespace and trailing `/`.

Falsification condition: canonical source identity (DOI/accession/content hash plus alias graph) collapses query/fragment/tracking variants, and demonstrated/engineering-feasible promotion requires genuinely independent source records.

## Regression-strength assessment

Strengths: 82 passing tests; 48 directly cover lifecycle/evidence; negative cases cover 12 prior evidence bypasses, malformed IDs, bidirectional links, stale revisions, batch atomicity, output hashing, source tampering, and deterministic golden output. Exact local blobs equal the reviewed remote tree.

Gaps: no tests for duplicate execution references, invalid terminal manifests passed directly to summary, duplicate lifecycle provenance sources, placeholder run/backend values, authenticated commit/tree existence, task payload sealing, URL/DOI alias canonicalization, persistent CAS/restart recovery, concurrent writers, or a versioned lifecycle HTTP endpoint. No property-based/fuzz or process-level crash-recovery test was observed.

## Claim and assumption ledger

- `CLM:SCICOMP:C9:001` — Exact-head benchmark output is deterministic for the checked manifest and current Python environment. Grade: **demonstrated for software reproduction only**. Evidence: two byte-identical executions plus exact golden equality. Falsify by producing unequal bytes/JSON under the declared environment and inputs.
- `CLM:SCICOMP:C9:002` — Lifecycle transformations are deterministic and leave input snapshots unchanged for tested valid calls. Grade: **demonstrated in local memory only**. Falsify with a valid same-input replay that diverges or mutates the input.
- `CLM:SCICOMP:C9:003` — Exact-head lifecycle state is authenticated/persistent/CAS-safe. Grade: **speculative/unsupported and rejected for promotion**. The module docstring explicitly delegates these guarantees to callers, and no such layer was verified.
- `ASM:SCICOMP:C9:001` — Local directory blobs represent the exact head. Resolved for the 10 reviewed files by Git tree/blob equality; unreviewed files were not all individually blob-compared.
- `ASM:SCICOMP:C9:002` — GitHub connector responses accurately reflect remote state at access time. This is an authenticated service observation but not a cryptographic attestation; commit was unsigned.
- `ASM:SCICOMP:C9:003` — `example.invalid` aliases model real-world locator alias behavior. The counting behavior is direct; whether two live URLs resolve to one document requires canonical identity metadata.

## Unknowns and dissent

- Unknown: no production persistence/CAS or authenticated executor adapter was visible in the exact-head diff.
- Unknown: CI success does not reveal external reviewer independence or runtime identity.
- Unknown: behavior under actual concurrent writers, crash between remote file update and branch-ref move, stale-running recovery, and retry lineage.
- Dissent: passing tests are strong regression evidence but insufficient for contract freeze because the uncovered attacks target the exact claims the lifecycle contract is meant to protect.
- Dissent: `execution_summary.status_basis` warns that it is not heartbeat proof; that disclaimer is valuable but does not neutralize acceptance of structurally invalid completed records.

## Vishnu and Mahesh gates

- **Vishnu: REJECT for Phase-1 lifecycle/provenance freeze.** Determinism and arithmetic software checks pass, but identity, source independence and authenticated provenance can still fail open. No theoretical possibility was promoted to physical feasibility.
- **Mahesh: PASS only for this bounded read-only computational review.** No paid service, credential/billing change, external communication, code mutation, physical actuation or creation claim occurred. This is not approval for physical experimentation or deployment.

## Highest-value next work

1. Add a whole-manifest validator and require it inside `execution_summary`, start and result operations.
2. Enforce unique substantive runtime/backend/execution identity and seal the approved task payload.
3. Move commit/tree/source verification and atomic compare-and-swap into a tested persistence adapter; distinguish “syntax valid” from “authenticated.”
4. Canonicalize source identity by DOI/accession/content hash and add the seven attacks above as regression tests.
5. Re-run an independent skeptic/reproducibility review on the resulting exact head; keep PR draft and Phase 1 in progress until then.
