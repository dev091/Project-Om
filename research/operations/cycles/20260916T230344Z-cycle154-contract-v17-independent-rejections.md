# Cycle 154 — contract-v17 candidate and independent rejections

Cycle ID: `20260916T230344Z`

## Outcome

Three actual task-scoped collaboration specialists completed:

1. `scientific_computing::computational_scientist` — runtime `/root/cycle154_contract_v17` — published bounded draft PR #79.
2. `safety_ethics_governance::skeptic_red_team` — runtime `/root/cycle154_v17_safety` — independent exact-head **REJECT**.
3. `metrology_verification::reproducibility_reviewer` — runtime `/root/cycle154_v17_metrology` — independent exact-head **REJECT**.

The two reviewers used distinct artifact paths and did not consume one another's conclusions before disposition. Lead-assistant work was limited to preflight, dependency routing, immutable artifact publication/readback, and lifecycle-ledger reconciliation.

## Frozen candidate

- Draft PR: #79, open/unmerged.
- Branch: `feature/phase1-brahma-water-contract-v17-cycle154`.
- Exact head: `8e7383c3c2165bb95c2a6875733a00041e2bcc7c`.
- Tree: `096670ab9a5345d1a3a6371eb109a59f800facd6`.
- Exact parent: rejected PR #78 head `130ab6043774af2dc78c7a7412e5d7c363a358ee`.
- Changed blobs: source `e49c0c09d68ac16cbb1fa21b4799a3bbc013b554`, regression test `256d8ff09f46670e2a04e2a8f3108609d5696dc4`, documentation `f6c535b510991d1abfcb3d191138915f3ba72f5a`.

## Implementer evidence

The implementer reproduced four Cycle 152 unsafe accepts, then added nested exact-dict prevalidation. Post-fix attack replay was 6/6 typed rejects with zero callbacks twice.

- affected tests: 108/108 twice;
- full repository tests: 292/292 twice after retained system-Python failures caused by missing `fastapi` and one diagnosed inspected-environment retry per checkout;
- startup: 3/3 twice;
- compileall: exit 0 twice;
- safe-water: 7,424 bytes, SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`, byte-identical.

Classification remained `BOUNDED_CANDIDATE_PUBLISHED_PENDING_INDEPENDENT_REVIEW`; green implementer tests did not establish acceptance.

## Independent Safety rejection

Fresh 60-case matrix ran twice with byte-identical results. Per run:

- unsafe accepts: 5;
- premature-callback cases: 5;
- caller callbacks: 31;
- untyped errors: 0;
- false rejects: 0;
- valid controls: 7.

Exact built-in dicts containing `str`-subclass schema keys dispatched callbacks during schema comparison and were accepted by `root_preimage()`, `root_sha256()`, the top manifest schema, payload entries, and changed-path entries.

## Independent Metrology rejection

Fresh 38-case matrix ran twice. Per run, both root helpers accepted the same `str`-subclass-key construction, causing 2 unsafe accepts and 2 premature-callback cases; each helper dispatched 19 callbacks. Untyped errors and valid-control drift were zero.

Metrology also reproduced affected 108/108 twice, full 292/292 twice, compileall 0 twice, and the exact 7,424-byte water output. Retained publication replay matched 48/48 payloads and 51/51 changed paths with exact roots. The executable/test snapshot was exact, but 280 immutable historical-evidence blobs were not locally materialized; the complete 402-blob tree was authenticated through repository API. That limitation independently precluded PASS.

## Disposition and gates

PR #79 is **REJECTED** and must not be merged or promoted. The Cycle 152 defect class narrowed, but the fail-closed boundary remains open at schema-key subclasses.

State revision 407 was reconciled at commit `47b47d813b6915b216f726b2206bd8e27f3abad9`:

- completed: 322;
- failed: 105;
- queued: 15;
- running: 0.

Phase 1 remains `IN_PROGRESS`; external source bodies `0/4`; Vishnu `REJECTED`; Mahesh `DIGITAL_ONLY`; authority/promotions `0`; no merge or physical execution.

## Next ready task

`scientific_computing::computational_scientist` should publish a separately versioned contract-v18 candidate that validates every schema key with `type(key) is str` before `set()`, equality, lookup, copying, hashing, or JSON serialization. It must add both independent key-subclass reproductions as regressions, rerun the retained/affected/full gates twice on a complete exact checkout, freeze a new head, and then obtain new independent Safety and Metrology reviews.

## Evidence

- Draft PR #79: https://github.com/dev091/Project-Om/pull/79
- Implementer result: https://github.com/dev091/Project-Om/blob/092962b3d527a0c4cd98887a36f05e94110eebe2/research/operations/cycles/20260916T230344Z-cycle154-artifacts/brahma_contract_v17/result.md
- Safety result: https://github.com/dev091/Project-Om/blob/96f53be4e4a805626d12751561c0e639ba659b9e/research/operations/cycles/20260916T230344Z-cycle154-artifacts/brahma_contract_v17_safety/result.md
- Metrology result: `research/operations/cycles/20260916T230344Z-cycle154-artifacts/brahma_contract_v17_metrology/result.md` on `om-research-operations`.
