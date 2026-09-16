# Cycle 144 — Brahma contract-v11 candidate and independent reviews

Cycle ID: `20260916T105539Z`

## Outcome

Three task-scoped collaboration specialists executed against immutable repository targets:

1. `ai_for_science::computational_scientist` completed contract-v11 recovery and published draft PR #73.
2. `safety_ethics_governance::skeptic_red_team` independently reviewed the exact frozen PR #73 head and returned **REJECT**.
3. `metrology_verification::reproducibility_reviewer` independently replayed the exact frozen head and returned **PASS** for bounded publication/reproducibility only.

The Safety rejection controls the gate. PR #73 remains an unmerged draft. No external authority was issued and no promotion occurred.

## Candidate

- PR: https://github.com/dev091/Project-Om/pull/73
- Head: `c3a2fe7577bd9b1f9c0b5cabfe5a58b4eb154ad3`
- Tree: `70e54a628c3bfe0884978b8105c9f13ee3f5577e`
- Payload commit: `1f904dc0d71521d30c829cab1af6739a1e316496`
- Base: exact PR #72 head `a96abaa8d78be778b932f1052919a71ae0663a84`
- Manifest blob: `50e88a758e6646091ea80a7351306f342baf25da`
- Publication root: `efea2034ac45525a16931f033847250573e75b9a1df2aabbee6087945d09babe`, real-LF preimage 4,454 bytes
- Changed-path root: `54303b3b061248ede1072d11755ed77ffc1527e1283fa78a7323e4f39df581c8`, preimage 3,282 bytes

The implementer reproduced PR #72's invalid JSON, literal-LF root and 40/40 payload plus 42/42 changed-path literal-NUL blob mismatches twice before remediation. Server readback for PR #73 was exact for 16/16 payload identities and 18/18 changed paths.

Retained replays ran twice: historical 54/54, implementation 15/15, independent 52/52 and publication 12/12. Tests ran twice: focused 11/11, affected 68/68, startup 3/3, full repository 252/252, compileall errors 0. Safe-water output was byte-identical at 7,424 bytes, SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.

## Independent Safety — REJECT

Safety authenticated the exact target and reproduced all supplied checks, but a fresh deterministic 29-case matrix found 19 unexpected accepts and 19 downstream callbacks per run, with zero false rejects:

- 15 original-path, portable-name, control-character, Unicode normalization/case-fold, metadata-name and collision cases;
- 4 non-exact numeric type cases, including boolean/equality-compatible values.

Evidence:

- Result: https://github.com/dev091/Project-Om/blob/00b176db41400b43cc1172d00090c9f4effc310c/research/operations/cycles/20260916T105539Z-cycle144-artifacts/brahma_contract_v11_safety/result.md
- Head: `00b176db41400b43cc1172d00090c9f4effc310c`
- Manifest blob: `08f03ab39fd12001ece0bfbac05e7502fbfa3933`
- Root: `6e5fe9e6b5c1428c6f816bf820bd0663cd3687ed39379adf5e1e44078df69cd6`

## Independent Metrology — PASS

Metrology independently reproduced canonical JSON, real-NUL Git blob framing, real-LF roots, 16/16 payload identities, 18/18 changed paths and GitHub server tree readback with zero mismatch or drift. Publication probes rejected 16/16 cases twice; retained matrices and all affected/full tests passed twice. One historical-b process exceeded the outer command window; its partial output was preserved and one diagnosed retry completed byte-identically.

Evidence:

- Result: https://github.com/dev091/Project-Om/blob/ead912d7e2faa4c32c174d34a5840e33f7b440bb/research/operations/cycles/20260916T105539Z-cycle144-artifacts/brahma_contract_v11_metrology/result.md
- Head: `ead912d7e2faa4c32c174d34a5840e33f7b440bb`
- Manifest blob: `48a5290116b64e3e07cc54bbca7a0ead62cf63a6`
- Root: `aceb2467f4f3dcd6b7362a504ad999e501b211417bc45da97edd4fd3c069441a`

## Gate and next task

Phase 1 remains **IN_PROGRESS**. External authenticated bodies remain **0/4**; Vishnu remains **REJECTED**; Mahesh remains **DIGITAL_ONLY**; promotions remain **0**. Passing numerical/software checks do not certify scientific or institutional capability.

Next ready dependency task: contract-v12 must validate original path strings before normalization; reject controls, trailing dot/space, reserved portable names and case-insensitive metadata components; enforce NFC plus portable collision uniqueness; and require exact non-boolean integer count/length types before any downstream work. Every fresh Safety finding must become a regression before new exact-head Safety and Metrology reviews.

Ledger after lifecycle closure: **307 completed, 104 failed, 13 queued, 0 running**.
