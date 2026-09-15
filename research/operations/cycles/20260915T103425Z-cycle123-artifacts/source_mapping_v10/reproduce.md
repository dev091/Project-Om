# Reproduce Cycle 123 mapping v10

From an exact checkout of execution commit `8073d27d851ecb11ed48090782c151c89953d7ca` on supported Python 3.12, run:

```bash
PYTHONHASHSEED=0 LC_ALL=C.UTF-8 TZ=UTC python3 research/operations/cycles/20260915T103425Z-cycle123-artifacts/source_mapping_v10/run_acceptance.py
```

The runner applies a 120-second limit to every subprocess, captures combined output, canonicalizes repository/interpreter paths and unittest elapsed time, and requires byte-identical paired receipts. It replays every retained PR #51 suite, the Cycle122 three-finding remediation probe, focused mapping tests and the full repository gate twice.

Expected component arithmetic is `2714 + 19*2 + 260*2 + (71-63)*2 + 20*2 = 3328`. Accounting controls `18*2` and retained Safety controls `325*2` are reported separately, producing 4,014 observed assertions.
