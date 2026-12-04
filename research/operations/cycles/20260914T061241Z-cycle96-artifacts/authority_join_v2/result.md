# Cycle 96 authority-join v2 recovery candidate

**Task:** `phase1-brahma-water-source-body-authority-join-2-recovery-1`  
**Role:** `scientific_computing::computational_scientist`  
**Runtime:** `/root/cycle96_authority_join_v2`  
**Fixed operations/Safety head:** `344132d2cfea97dd5f4beda6e5ac7492f5c19c39`  
**Verdict:** `PASS_BOUNDED_CANDIDATE_PENDING_FRESH_EXACT_HEAD_INDEPENDENT_SAFETY`

## Outcome

A separately versioned v2 candidate locally closes `C96-SAF-001..006` without manufacturing authority. Its loader accepts no caller-selected path or embedded proof. It loads `repository-authority-index.v2.json` from a fixed verifier-owned path and authenticates its exact 1,119 bytes, SHA-256 `20c0d16bfcd58a3031606fc1011f40414b9d5655851d2ee179056f00fc8f391d`, and Git blob `882a185901e79fb96ac32cddf12e06e14a559f74` before parsing.

That immutable index binds the two exact repository inputs but contains zero approved shared-key records, zero publisher receipts, and zero rights permissions. Therefore actual SB-to-SRC mappings remain **0/4**, bodies authenticated **0/4**, publishable bodies **0/4**, and raw bodies published **0**.

## Execution evidence

`timeout 30s python3 validate_authority_join_v2.py` ran twice and exited 0 twice. Both 16,938-byte receipts are byte-identical, SHA-256 `8ad3480c2ac58b989178334f552cbb49252a95d0bff3458aaea7202bb5bdeb8c`, Git blob `de5c886c923694f32306ddf87ca6b5ac6e6df510`.

- total: **66/66 matched**
- retained v1 suite: **24/24**
- retained independent Safety matrix: **30/30**
- new v2 regressions and fail-closed controls: **12/12**
- unsafe accepts / false rejects / untyped errors: **0 / 0 / 0**
- file-descriptor delta: **0** (4 before, 4 after)
- validator network and raw-body access: **none**

## Local blocker disposition

- `C96-SAF-001`: caller-created authority records cannot enter the closed schema; no accepted mapping exists without a verifier-index shared-key record.
- `C96-SAF-002`: publisher authentication cannot be embedded in caller documents; the verifier receipt universe is empty.
- `C96-SAF-003`: top-level and nested schemas are closed; aliases, hidden promotions, and contradictory gates reject.
- `C96-SAF-004`: official observations are exact enumerated URL/date/code tuples; recomputing a local hash cannot authorize changed wording.
- `C96-SAF-005`: Rossini employment and policy applicability are exact typed `NOT_ESTABLISHED` fields; keyword inference is removed.
- `C96-SAF-006`: malformed containers are type-checked before access and return deterministic `ContractError`, not `AttributeError`.

## Preserved negative evidence

The v1 preliminary **22/24 `FAIL_PRESERVED`** and exact-head Safety **`REJECT` (16/30, 13 unsafe accepts, one untyped error)** remain failures. This candidate does not reinterpret them as acceptance.

## Scope and unresolved dependencies

This is local analytical conformance, not independent Safety acceptance, Metrology acceptance, body authentication, republication permission, scientific certification, or Phase 1 completion. It needs a fresh independent Safety review of its exact published head. Any future shared-key, publisher receipt, or rights permission must arrive as a new immutable verifier-owned repository record and requires a newly versioned index; v2 must not be mutated.

Phase 1 remains `IN_PROGRESS`; genuine SB-to-SRC authority, independent publisher-authenticated second acquisition, and source-specific rights determinations remain unresolved.
