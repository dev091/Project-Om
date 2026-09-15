# Reproduce mapping v9 accounting candidate

Use a clean checkout of the exact candidate head on a supported Python 3 host. Set `PYTHONHASHSEED=0`, `LC_ALL=C.UTF-8`, and `TZ=UTC`, then run:

```text
python research/operations/cycles/20260915T090428Z-cycle121-artifacts/source_mapping_v9/run_acceptance.py
```

The runner compiles inspected code, runs the focused mapping suite twice, replays every retained mapping matrix, replays the frozen Cycle 120 Safety matrix twice, runs the reusable Cycle 121 Safety 325-case holdout twice, runs the full repository gate twice, and verifies byte-identical receipt pairs. It also runs the 16-case accounting control twice; those control assertions and the 325-case holdout are reported separately from the candidate aggregate.

The candidate aggregate is derived mechanically from named components and checked before publication:

`2714 + 19*2 + 260*2 + (65-63)*2 = 3276`

The current repository gate must remain 65/65 twice. A hardcoded 3,272 total, a changed component, a missing/extra component, or a wrong numeric type fails closed.

This is mapping-only software evidence. It does not authenticate or publish source bodies and cannot promote Safety, Vishnu, Mahesh, freeze, or Phase 1 gates.
