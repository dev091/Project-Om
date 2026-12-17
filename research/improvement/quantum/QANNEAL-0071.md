# QANNEAL-0071

**Decision: REJECT**

Date: 2026-12-17
Kind: optimiser policy -- quantum-inspired (SQA) vs classical (SA, uncoupled replicas) annealing at equal budget
Reason: on the sealed holdout, success lower bound 0.4859 does not clear the baseline's upper bound 0.6703

Baseline `replicas(P=5,sweeps=20,beta=3)` · chosen `sa(sweeps=100,b=0.3->2)` · 62 candidates · budget 6400 spin updates per run · holdout passes: 1

## Plan

- refining around last cycle's top dev entries: sqa(P=4,sweeps=25,beta=3,G=6->0.01), sqa(P=5,sweeps=20,beta=5,G=1->0.01), replicas(P=4,sweeps=25,beta=3)

| | ground state found |
|---|---|
| baseline, dev | 82/160 = 51.25% [43.57%, 58.87%] |
| chosen, dev | 87/160 = 54.37% [46.65%, 61.90%] |
| baseline, **holdout** | 198/320 = 61.88% [56.44%, 67.03%] |
| chosen, **holdout** | 173/320 = 54.06% [48.59%, 59.44%] |
| best quantum-inspired on dev `sqa(P=4,sweeps=25,beta=3,G=12->0.01)`, **holdout** | 184/320 = 57.50% [52.03%, 62.80%] |
| best classical on dev `sa(sweeps=100,b=0.3->2)`, **holdout** | 173/320 = 54.06% [48.59%, 59.44%] |

Quantum-inspired vs classical on the holdout: **no separable difference (intervals overlap)**

Intervals are Wilson, 95%. Evidence grade: Demonstrated on the declared planted benchmark only.

## Limitations

- Planted frustrated-loop instances on one grid size at one budget. A result here says nothing about other instance classes, sizes or budgets.
- SQA here is a classical Monte Carlo algorithm. A win for it is a win for a quantum-inspired classical method on a CPU, not evidence about quantum hardware.
- Candidates come from a rule-based proposer. No model proposed anything.
- One agent designed the benchmark, the grid and the rule; not independent corroboration. Seeds are public so every entry replays.
