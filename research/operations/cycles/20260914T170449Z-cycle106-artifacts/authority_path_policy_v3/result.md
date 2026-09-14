# Cycle 106 authority path-policy v3 candidate

## Verdict

PASS_BOUNDED_CANDIDATE_PENDING_FRESH_EXACT_HEAD_INDEPENDENT_SAFETY. This is a bounded implementation candidate, not Safety or
Metrology acceptance and not a gate promotion.

## Exact execution

- source publication commit: bfc6fe879c0f10d22af1e83138739dcfa3021377
- branch: phase1/source-body-authority-path-v3-cycle106
- command: PYTHONDONTWRITEBYTECODE=1 timeout 30s python3 validate_authority_join_path_policy_v3.py
- run 1: 2026-09-14T17:18:26.669924733Z to 2026-09-14T17:18:30.014193554Z, 3341 ms, exit 0
- run 2: 2026-09-14T17:18:30.015288359Z to 2026-09-14T17:18:33.411447923Z, 3393 ms, exit 0
- exact matrix: 601 cases/run x 2 = 1,202 executions
- receipt SHA-256: a4c6ca9ba932227877a6fd292e4131de0685b4cfb0948e6abfc4e906cfd86111 for both runs; byte-identical

## Acceptance evidence

- retained v2 candidate: 500/500 per run
- retained independent Safety matrix: 83/83 per run
- new stable v3 cases: 18/18 per run
- historical trace: 482/486 with reviewed deltas 4/4
- unsafe accepts / false rejects / untyped errors / FD delta / unexpected drift:
  0 / 0 / 0 / 0 / 0
- stdout 216,068 bytes, stderr 0 bytes; both commands completed under the
  30-second and 262,144/65,536-byte bounds
- exact source-checkout repository gate: 41/41 PASS in 0.203 seconds

All six Cycle 105 findings are locally closed through exact immutable commit
binding, exact selection bytes/size/hash and descriptor identity, typed bounded
numeric parsing, and complete Windows-reserved plus U+061C/U+200E/U+200F checks
at the operational record/Git-read boundary. Historical matrices were copied
unchanged and replayed; no prior rejection was relabeled.

## Boundaries

Source bodies remain 0/4 authenticated; raw publication and promotions remain
zero; Phase 1 remains IN_PROGRESS. Fresh independent exact-head Safety review is
the next dependency. Metrology remains blocked until Safety passes.

