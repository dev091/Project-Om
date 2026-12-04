# Cycle 105 authority path-policy v2 candidate

## Verdict

`PASS_BOUNDED_CANDIDATE_PENDING_FRESH_EXACT_HEAD_INDEPENDENT_SAFETY`. This is a bounded implementation candidate, not Safety or
Metrology acceptance and not a gate promotion.

## Exact execution

- implementation source commit: `b43a1a07e20558de613d6e0bbea15983bd7f7f68`
- execution source head: `434c114f6e28768302d0ca6e0844f9242b7e69c7`
- reviewed policy: commit `cfba07523f4f2efd919858eb71001da12ead9a66`, blob `8a6d6a84bd77aae63ff899a7e862df23e8f1714d`
- command: `PYTHONDONTWRITEBYTECODE=1 timeout 30s python3 validate_authority_join_policy_v2.py`
- run 1: 2026-09-14T16:13:41.775425Z to 2026-09-14T16:13:44.868472Z, 3090.255 ms, exit 0
- run 2: 2026-09-14T16:13:44.869667Z to 2026-09-14T16:13:47.980649Z, 3108.503 ms, exit 0
- exact matrix: 500 cases/run x 2 = 1,000 executions
- receipt SHA-256: `d279306c7037f16dc321b92fd3eef62ea2589d5eaf791fbb0fe16dfe7f4054f7` for both runs; byte-identical

## Acceptance evidence

- immutable legacy replay: **482/486**, with exactly the four reviewed historical mismatches
- separately reported authorized policy deltas: **4/4**
- append-only replacement typed rejects: **4/4**
- resolver/downgrade/identity cases: **10/10**
- policy-adjusted conformance: **500/500** per run
- new legacy drift / unsafe accepts / untyped errors / FD delta: **0 / 0 / 0 / 0**
- stdout/stderr remained within 262,144/65,536 bytes and both commands completed within 30 seconds

The two predecessor matrix blobs remain exact and were not rewritten. The fixed
selection binds the implementation source commit, policy id/epoch/blob, and the
reviewed Cycle 104 decision. Caller-selected versions, mutable refs, downgrade,
unknown higher versions, missing identity, and broken decision chains fail closed.

## Boundaries

Source bodies remain **0/4 authenticated**; raw publication and promotions remain
zero; Phase 1 remains `IN_PROGRESS`. Native Windows/macOS execution was not done.
Length bounds remain review-pending and inactive. Fresh independent exact-head
Safety review is the next dependency; Metrology remains blocked until it passes.
