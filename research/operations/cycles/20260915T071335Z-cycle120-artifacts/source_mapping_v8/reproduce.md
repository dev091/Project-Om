# Reproduce mapping v8 candidate

Use a clean checkout of the exact candidate head on a supported Python 3 host. Set `PYTHONHASHSEED=0`, `LC_ALL=C.UTF-8`, and `TZ=UTC`, then run:

```text
python research/operations/cycles/20260915T071335Z-cycle120-artifacts/source_mapping_v8/run_acceptance.py
```

The runner compiles inspected code, runs the focused mapping suite twice, replays every retained mapping matrix, replays the frozen Cycle 120 Safety matrix twice, runs the full repository gate twice, and verifies byte-identical receipt pairs. Expected current repository gate is 65/65 twice. The corrected historical PR #49 counts remain 63/63 twice, core 2,182 and combined 2,714.

This is mapping-only software evidence. It does not authenticate or publish source bodies and cannot promote Safety, Vishnu, Mahesh, freeze, or Phase 1 gates.
