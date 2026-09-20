# Cycle 246 — PR #195 exact-head independent review rejected

- Cycle ID: `20260920T060354Z-cycle246`
- Started: `2026-09-20T06:03:54Z`
- Closed: `2026-09-20T06:38:30Z`
- Operations parent inspected before write: `6a57022b6f99caa3bf3f45b88efd02ba9814637a`
- Decision: **REJECT / FAIL CLOSED**
- Phase 1: **IN_PROGRESS**
- Carrier update: **not authorized**
- `main`: untouched

## Preflight and ownership

Current source refs inspected before work:

- `main`: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0` (draft/open; zero submitted reviews)
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d` (draft/open; zero submitted reviews)
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf` (draft/open; zero submitted reviews)
- prior operations checkpoint: `6a57022b6f99caa3bf3f45b88efd02ba9814637a`
- prior rejected candidate PR #194: `31075992becc141e1778f9ca63f63cde2a8ace05`

Required documents were read from their actual refs. Relevant blob identities:

- `research/SIX-MONTH-EXECUTION-PLAN.md`: `7e167ace4db01204fe509c30a4baa36e38fe3f67`
- `validation/phase1-status.md`: `fbfc86a584516c73e4651127fc6fae650c4a107e`
- `agents/council.yaml`: `d3876af122f5aebcc57fa1b7bf1500c58f3a27a8`
- `skills/research-council/SKILL.md`: `a21d362b720a01311fe179d68e4fab57f81f2873`
- `research/operations/README.md`: `b0c6cc46423052f2190421618356bfa1a37cc6dc`
- PR #2 `AGENTS.md`: `e58f6677f778f58f0df16ad537729c3da39879e1`
- PR #2 `skills/workbench/SKILL.md`: `793dd280bcb8c3d34155fb0c36629f004a9d9e0a`
- PR #3 `validation/phase1-integration-plan.md`: `d9ccb6b2d3a0fbb592d91038ed599bffaa1f5ac8`

Exclusive ownership was assigned only to the fresh successor branch. No stale running record or competing writer was found for this scope.

## P1-W01 implementation run

Actual specialist:

- team/role: `scientific_computing::computational_scientist`
- runtime/task ID: `/root/cycle246_repository_directory_binding`
- task: `phase1-workbench-bind-repository-directory-provenance`
- started from exact PR #2 head `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- Draft PR: [#195](https://github.com/dev091/Project-Om/pull/195)
- branch: `feat/cycle246-repository-directory-provenance-20260920`
- frozen recovery head: `71ed02636200d640d6ceda04a488612de0186dd5`
- frozen tree: `67634597f90afbd48f8065113dd8006813a52f82`
- lineage: PR #2 -> `81da259f389f353115975e2f10c34aa5c927a688` -> frozen recovery head

The candidate added exact revision/tree/ordered-source-path/directory binding across task receipts, topology events, batch reports, and verification. Exact binding:

- revision: `71ed02636200d640d6ceda04a488612de0186dd5`
- tree: `67634597f90afbd48f8065113dd8006813a52f82`
- binding SHA-256: `490a2a5c11b45d3c65745c153a59d4f964321ad2c0cf8543638a787687e94fc8`
- source paths: `88`
- ordered directories: `22`

Source provenance:

- `src/council/workbench.py`: Git blob `cf688b40a02b236bebb5d63635db9fe562ce0a85`; 140,107 bytes; SHA-256 `dcb0fb92a154de1b6aa7e2bbe594efe641426b75fbc4540e10c4299952cb0273`
- `tests/test_workbench.py`: Git blob `2cef1475026fd5f4605c5ccb97527a97655e12a7`; 72,195 bytes; SHA-256 `809fda6738ba46bd2b0796c8e6f0d4e6436000c6b7546a4f6900a56fd5c6265d`
- `research/operations/evaluation-authority.json`: Git blob `bc27280fcbb5e1d1908e0f925c68f547e1e2e59a`; 4,598 bytes; SHA-256 `71124623d86a4a26ae9a7ec33a6ac0305398ea98511bcd270d36e0ba0dcd40cb`
- dedicated workflow: Git blob `0f87553559ba4afb6e23b084db1fc2c4f97fc8fa`; 20,558 bytes; SHA-256 `b7d443b91e6c8d953eda624a7a56c64d0519add0482a11ccbe114466f7b35204`

One diagnosed recovery was used and both results are retained.

Initial run [35493767328](https://github.com/dev091/Project-Om/actions/runs/35493767328):

- focused seed 23: `29/30`
- focused seed 424242: `29/30`
- full gate: `169/171`
- failure cause: the intra-sample provenance call omitted the new relative-path argument
- artifact `10600171623`: 670,048 bytes; ZIP SHA-256 `8908e1ce8148f5ceeb8a2d7864aeb9904f8b08e33b753b0a4536e822a2388e3`

Recovery run [35494158451](https://github.com/dev091/Project-Om/actions/runs/35494158451), job `106034079441`:

- run window: `2026-09-20T06:24:45Z`–`2026-09-20T06:26:03Z`
- focused seed 23: `30/30 PASS`
- focused seed 424242: `30/30 PASS`
- full gate: `171/171 PASS`
- all checkout-status captures clean
- artifact `10600436827`: 704,878 bytes; ZIP SHA-256 `8385df7c2a8f183c58c8a66ff49589e80f1d2f38e61a4b8333b8f5bebae6aad8`
- raw evidence: 209 receipts, 209 event ledgers, 86 topology events, 40 stable pairs
- exact candidate: 6 successful authenticated clean receipts, 20 topology events, 10 stable pairs

Green tests made the frozen head review-eligible only; they did not establish acceptance or scientific capability.

## P1-S01 independent safety review

Actual specialist:

- team/role: `safety_ethics_governance::skeptic_red_team`
- runtime/task ID: `/root/cycle246_safety_review`
- audit window: `2026-09-20T06:35:27Z`–`2026-09-20T06:37:56Z`
- exact target: frozen PR #195 head only
- verdict: **REJECT**

The first invocation ended with a policy-filter error. One rephrased defensive robustness retry was made; no further retry occurred. The successful review did not mutate repository state.

Independent evidence:

- reconstructed source blobs and byte hashes matched the candidate
- CI logs confirmed `30/30 x2` and `171/171`
- artifact manifest covered 434 entries with zero listed-file mismatches
- selected repository-binding, external-growth, link-count, event-budget, and process-status regressions: `5/5 PASS` in 1.139 seconds
- exact expected binding rejected `9/9` recalculated inconsistent variants
- when expected binding was omitted, `7/9` recalculated inconsistent variants were falsely accepted: stale revision, substituted tree, extra/omitted/substituted directories, a bidi directory, and a newline-control directory

Blocking findings:

1. `_allowed_growth_names` includes broad global basenames such as `src`, `tests`, `lib`, `site-packages`, and `__pycache__`. `allowed_directory()` accepts a basename before consulting exact repository binding. The preserved `cache-auth-growth` fixture merely created `cache/src` and was classified as `supervised_task_cache_growth`. Caller-controlled local task behavior can therefore establish growth provenance without exact source/blob evidence.
2. Raw receipt verification permits `expected_repository_directory_binding=None`; repository authority is therefore optional on that path.
3. Direct tree-property checks accepted directory components containing bidi-format and newline-control characters.

Required safety remediation:

- remove broad basename fallback
- require internally derived repository binding on every verification path
- bind every accepted transition to exact canonical repository-relative prefixes and authenticated source/blob/tree evidence
- reject Unicode control/format path components
- add exact regressions for generic allowed names and control-character tree paths

## P1-M01 independent metrology review

Actual specialist:

- team/role: `metrology_verification::reproducibility_reviewer`
- runtime/task ID: `/root/cycle246_metrology_review`
- completed: `2026-09-20T06:34:46Z`
- exact target: frozen PR #195 head only
- verdict: **REJECT**

The first invocation ended with a policy-filter error. One rephrased data-integrity/reproducibility retry was made; no further retry occurred. The successful review did not mutate repository state or share conclusions with Safety.

Independent evidence:

- `python cycle246_artifact_audit.py`
- `PYTHONHASHSEED=23 python review_exact_artifact_mutation.py`
- `PYTHONHASHSEED=424242 python review_mutations.py`
- exact repository-binding unit test: `1/1 PASS`
- 435 artifact files total: 434 entries covered by `artifact-sha256.txt` plus the index itself
- 209 receipt/event pairs
- zero listed-file hash mismatches
- zero receipt-hash failures
- zero event-chain failures
- zero receipt/event-file mismatches
- all eight checkout/controller NUL captures empty
- exact 88-path/22-directory binding reproduced
- nine omitted/extra/reordered/duplicate/stale revision/tree/count/digest binding mutations rejected

Blocking exact-artifact false accept:

- a valid receipt originally carried ten topology events
- the first stable pair's `detail.path_sha256` was replaced with the SHA-256 of `cache-alias/not-a-repository-location`
- the existing sample IDs, event chain, and receipt hash were recomputed
- exact-head `_verify_cache_receipt(..., expected_binding)` returned `True`

The topology ledger retains only an unconstrained 64-hex path digest. Verification checks digest syntax and pair equality but cannot derive it from a canonical relative path or resolve it against the repository allow-set. Thus a stable pair can be relabeled to a non-repository location while preserving internal hashes.

Required metrology remediation:

- retain a bounded canonical relative path or verifier-resolvable path index in every topology event
- derive and check its digest
- verify directory membership/prefix against the exact 88-path/22-directory repository binding
- add an exact-artifact regression for the relabeling reproduction

## Lead-assistant verification and decision

The lead assistant independently rechecked PR #195 head/base/ref, both workflow runs, job state/timestamps, artifact IDs/sizes, source identities, clean-status evidence, and the unchanged operations parent. PR #195 remained draft/open and had zero submitted GitHub reviews.

Both actual independent reviewers rejected the same frozen head for distinct reproduced false accepts. The green implementation evidence remains useful and is retained, but PR #195 is frozen as **REJECTED**. It must not be relabeled accepted and must not be rerun unchanged. PR #3/carrier was not updated.

The runtime monitor remains sampled at 10 ms and explicitly provides no guarantee for changes occurring entirely between samples. This limitation remains unresolved and must not be presented as continuous observation.

## Gate state and next dependency

- repository/run authority: `NONE / NON_AUTHENTICATING`
- authenticated external source bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- scientific capability certification: `NOT_GRANTED`
- Phase 1: `IN_PROGRESS`
- `main`, PR #1, PR #2, and PR #3: untouched

Next ready task: create a fresh PR #2-based successor that removes generic basename authority, makes repository-derived binding mandatory on every receipt-verification path, stores a canonical bounded relative path or repository-resolvable index in each topology event, verifies it against exact path/directory bindings, rejects Unicode control/format components, and adds the two independent false-accept reproductions as regressions. Only after a new exact head produces complete green evidence may independent Safety and Metrology review start again.
