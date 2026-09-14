# Cycle 104 — Matrix-policy reproducibility review

**Role:** `scientific_computing::reproducibility_reviewer`  
**Task:** `phase1-authority-join-matrix-policy-reproducibility-1`  
**Verdict:** `PASS_BOUNDED_EXACT_REPRODUCTION_AND_MIGRATION_CONTRACT_DESIGN_ONLY`

## Answer

Yes. The four Cycle103 policy contradictions are exactly reproducible from the immutable failed-evidence head `6bcfbe4ca36724d98a14e8c6ec750435d2339b94`. This is a read-only reproducibility finding and a minimum migration-contract design—not a v7 candidate, policy approval, independent Safety/Metrology acceptance, source-body authentication, or gate promotion.

## Immutable authentication

- Source operations head/state: `616920792834b02cb206bc900135c634441c605a` / blob `16ae243eb44e3a3e5088dc52a157ef06dd0d2a09`, revision 256.
- Manifest: blob `86e57ddb5a33974f1e39c434cc6d3666af4904ec`, 5,994 bytes, SHA-256 `1a1308072a8c70c602022acdb5ac3a9a160db994361349ea23894098ebd8616f`.
- Exact-head Git tree versus manifest: 25/25 payload path/blob/size matches; 0 missing, 0 extra, 0 mismatches.
- Independent local byte/SHA-256/Git-blob recalculation: 25/25; payload root `14406f8bf291914be432d8388b0c2397d5a644ccbcc120b5e8dc637c38ef491c` reproduced exactly.
- Historical matrices were fetched by exact blob: fresh-67 `daf968ff8d725c94827ee531412b91887c48fb6b`; fresh-31 `0aa5601ac7642006c45158361e37cf0c063d237e`.

## Observed fresh execution

The exact evidence was copied into an isolated directory and the declared bounded aggregate was run twice:

`python3 bounded_run.py --cwd <isolated-exact-evidence-dir> --stdout replay-run-N.json --stderr replay-run-N.stderr --meta replay-run-N.meta.json --timeout 30 --stdout-limit 262144 --stderr-limit 65536 -- python3 validate_authority_join_v7.py`

- 486 cases/run × 2 = **972 executions**.
- Both runs: **482/486**; unsafe accepts / false rejects / untyped errors / FD delta = **0 / 4 / 0 / 0**; exit 1 as required for rejection.
- Components/run: 220/220, 92/92, 65/67, 29/31, 52/52, 24/24.
- Both runs stayed within 30 s, 262,144-byte stdout and 65,536-byte stderr limits; stdout 145,479 bytes and stderr 0 bytes each.
- Replays are byte-identical to each other and to the published receipt: SHA-256 `bb653ab857f2cb4b898b9a4867dc54c4c1f2c91e07c23c22a6be8dccc3c5e0bb`.

The only mismatches are the exact four recorded contradictions:

1. `cycle99_fresh_v4_retained::FRESH-CTRL-006-NONDRIVE-COLON`: old `PASS`, observed `REJECT`.
2. `cycle99_fresh_v4_retained::FRESH-CTRL-007-DIGIT-COLON`: old `PASS`, observed `REJECT`.
3. `cycle100_fresh_v5_retained::FRESH-PATH-CTRL-003-C1-NEL`: old `PASS`, observed `REJECT`.
4. `cycle100_fresh_v5_retained::FRESH-PATH-CTRL-004-BIDI-RLO`: old `PASS`, observed `REJECT`.

Everything above is observed execution. The following is a policy/design inference and was not executed or approved.

## Minimum append-only migration contract

A future `project-om.matrix-policy-migration.v1` record should require:

- Exact repository identities for predecessor policy, replacement policy, decision and executable replacements: repository, 40-hex commit, path, bytes, SHA-256 and Git blob. Mutable refs, caller flags and implicit `latest` are forbidden.
- Four append-only supersession mappings. Each binds old blob + old case ID + old `PASS` expectation + canonical input fingerprint to a new stable case ID + `REJECT` expectation + typed rationale + effective scope + independent decision/review identity. Old blobs, case IDs, expectations, receipts and verdicts stay unchanged.
- Effective scope only for future candidate heads whose provenance explicitly binds the accepted migration decision and replacement identity. Historical v1 candidates remain archival v1; commit time/order alone cannot activate policy.
- Deterministic resolution by `(candidate commit, declared policy version, decision commit/blob)`. Missing, duplicate, ambiguous, unknown, mutable-ref, downgrade or broken-chain selection fails closed with a typed error. A v2 candidate cannot select v1 for acceptance.
- Holdout protection: these four disclosed failures count only as regressions. Freeze the candidate before independent Safety creates/runs undisclosed tests; keep holdout answers/evaluator policy outside the candidate branch until the candidate head is immutable.

Minimum bounded execution after an accepted migration decision:

- Historical replay: unchanged 486 executions with exact expected trace 482/486 and exactly these four declared legacy mismatches; any additional drift fails.
- Replacement regressions: 4 new stable IDs, all 4/4 typed `REJECT`.
- Migration resolver: 10 tests—2 valid selections and 8 fail-closed cases for missing decision, mutable ref, downgrade, duplicate version, ambiguous active mapping, broken chain, identity mismatch and unknown mapping.
- Total: **500 cases/run ×2 = 1,000 executions**, byte-identical receipts, existing limits, and zero new legacy drift / replacement unsafe accepts / resolver unsafe accepts / untyped errors / FD delta.

The design is falsified by any historical mutation, anything other than the exact four-case supersession set, identity/input mismatch, selection downgrade or ambiguity, replacement acceptance/untyped error, post-holdout candidate/evaluator change, reuse of known regressions as independent validation, or Safety review against anything other than the exact migration decision and candidate heads.

## Disposition

No repository write, candidate, Safety/Metrology acceptance, body authentication or gate promotion occurred. Phase 1 remains `IN_PROGRESS`.
